"""candidate_check.py -- noiseless checks of the CANDIDATE round-1b bundle (paper protocol).

  1. QASM replay: every P_str / P_vac circuit, read back from its OpenQASM 3 file, reproduces
     the candidate reference.json; every P_ref circuit returns its initial basis state with prob. 1
  2. angles: the bundle's theta equals the SC2-VQE optimum recomputed from Eq. (7) of the paper
     (paper_compare.json, L = 6) to 1e-6, and is compared with the digitized Figs. 6-7 values
  3. the candidate's exact predictions against the paper's published "Classical Simulation" column
     (Tables I-VI), with the same shot-noise consistency test as paper_compare
  4. cost: 2Q depth and 2Q count after transpiling 1:1 onto the best FakeMarrakesh ring (the runner's
     settings), against the paper's 16 n + 12

Usage: python -I checks/candidate_check.py <candidate_bundle> <paper_compare.json> <out_json>
"""

import json
import sys
from pathlib import Path

import numpy as np
from qiskit import qasm3, transpile
from qiskit.quantum_info import Statevector

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "code"))


def main(bundle, pc_path, out):
    bundle = Path(bundle)
    ref = json.loads((bundle / "reference.json").read_text())
    pc = json.loads(Path(pc_path).read_text())
    tab = json.loads((REPO / "reference_paper" / "ciavarella2025_appendixB_tables.json").read_text())["twelve_sites"]
    N, steps, th = ref["meta"]["N"], ref["meta"]["steps"], ref["meta"]["theta"]
    idx = np.arange(1 << N)

    def probs(name):
        qc = qasm3.loads((bundle / "qasm" / f"{name}.qasm").read_text()).remove_final_measurements(inplace=False)
        return np.abs(Statevector.from_int(0, 2 ** N).evolve(qc).data) ** 2

    prof = lambda p: np.array([p[((idx >> x) & 1) != ((idx >> ((x + 1) % N)) & 1)].sum() for x in range(N)])
    rep = {"theta": th, "replay": {}, "vs_paper": {}, "cost": {}}
    worst = 0.0
    dev, var1 = [], []
    for n in steps:
        cs, cv = prof(probs(f"P_str_n{n}")), prof(probs(f"P_vac_n{n}"))
        r = ref["arm_P"][str(n)]
        d = max(np.max(np.abs(cs - np.array(r["string"]))), np.max(np.abs(cv - np.array(r["vacuum"]))),
                np.max(np.abs((cs - cv) - np.array(r["subtracted"]))))
        worst = max(worst, d)
        ret_s = probs(f"P_ref_str_n{n}")[sum(1 << l for l in ref["meta"]["flip"])]
        ret_v = probs(f"P_ref_vac_n{n}")[0]
        rep["replay"][str(n)] = dict(max_abs_vs_reference=float(d), ref_string_return=float(ret_s),
                                     ref_vacuum_return=float(ret_v))
        paper = np.array([x["classical"] for x in tab[f"{n * 0.5:.1f}"]])
        dd = (cs - cv) - paper
        dev.append(dd)
        var1.append(cs * (1 - cs) + cv * (1 - cv))
        rep["vs_paper"][f"{n * 0.5:.1f}"] = dict(max_abs=float(np.max(np.abs(dd))),
                                                 meson_number_candidate=float((cs - cv).sum() / 2),
                                                 meson_number_paper_classical=float(paper.sum() / 2))
    dev, var1 = np.concatenate(dev), np.maximum(np.concatenate(var1), 1e-12)
    rep["vs_paper_all"] = dict(max_abs=float(np.max(np.abs(dev))), rms=float(np.sqrt(np.mean(dev ** 2))),
                               ml_shots_if_sampled=float(dev.size / np.sum(dev ** 2 / var1)),
                               chi2_per_dof_at_8000_shots=float(np.mean(dev ** 2 / (var1 / 8000 + 1e-8 / 12))))
    rep["replay_max_abs"] = float(worst)
    rep["replay_pass"] = bool(worst <= 5e-7 + 1e-9 and all(
        abs(v["ref_string_return"] - 1) < 1e-9 and abs(v["ref_vacuum_return"] - 1) < 1e-9 for v in rep["replay"].values()))
    star = pc["sc2vqe"]["6"]["best"]["theta"]
    rep["theta_vs_recomputed_optimum"] = [th[0] - star[0], th[1] - star[1]]
    rep["theta_vs_digitized_fig6_7"] = [th[0] - 0.1786916642, th[1] - 0.1058969158]
    rep["theta_pass"] = bool(max(abs(x) for x in rep["theta_vs_recomputed_optimum"]) < 1e-6)
    import run_on_ibm as R
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
    import paper_protocol as PP
    be = FakeMarrakesh()
    ring = R.find_rings(be)[0][0][3]
    circs = PP.build_all(tuple(th))
    for n in steps:
        row = {}
        for k in ("str", "ref_str"):
            tq = transpile(circs[f"P_{k}_n{n}"], backend=be, initial_layout=ring, optimization_level=1, seed_transpiler=7)
            row[k] = dict(depth_2q=tq.depth(lambda i: i.operation.num_qubits == 2),
                          count_2q=sum(1 for i in tq.data if i.operation.num_qubits == 2))
        row["reference_same_2q_structure_as_physics"] = row["ref_str"] == row["str"]
        row["paper_cnot_depth_16n_plus_12"] = 16 * n + 12
        row["round1_depth_12_plus_16n_without_Udag"] = 12 + 16 * n
        rep["cost"][str(n)] = row
    Path(out).write_text(json.dumps(rep, indent=1))
    print(f"candidate replay: max |QASM - reference| = {worst:.2e}, reference circuits return prob 1: "
          f"{rep['replay_pass']}; theta - recomputed optimum = {rep['theta_vs_recomputed_optimum']} "
          f"({'ok' if rep['theta_pass'] else 'MISMATCH'})")
    print(f"candidate vs paper classical column t=1..{steps[-1] // 2}: max |diff| {rep['vs_paper_all']['max_abs']:.4f}, "
          f"rms {rep['vs_paper_all']['rms']:.4f}, ML shots if the paper column was sampled "
          f"{rep['vs_paper_all']['ml_shots_if_sampled']:.0f}, chi2/dof at 8000 shots {rep['vs_paper_all']['chi2_per_dof_at_8000_shots']:.2f}")
    for n, row in rep["cost"].items():
        print(f"  n={n:>2}: candidate 2Q depth {row['str']['depth_2q']} (count {row['str']['count_2q']}), reference circuit "
              f"{row['ref_str']['depth_2q']}; paper 16n+12 = {row['paper_cnot_depth_16n_plus_12']}; round 1 "
              f"(no U_dag) {row['round1_depth_12_plus_16n_without_Udag']}")
    rep["reference_depth_pass"] = all(r["reference_same_2q_structure_as_physics"] for r in rep["cost"].values())
    Path(out).write_text(json.dumps(rep, indent=1))
    print(f"reference circuits have the physics circuits' 2Q depth and count at every n: {rep['reference_depth_pass']}")
    return 0 if (rep["replay_pass"] and rep["theta_pass"] and rep["reference_depth_pass"]) else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
