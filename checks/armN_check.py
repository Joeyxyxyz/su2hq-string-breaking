"""armN_check.py -- independent checks of the round-2 (Arm N) bundle.

The model shares no code with fast_engine.py / circuits_v2.py: it is checks/exact_model.py's sparse
Hamiltonian with the P1 X P1 coefficient a1 scaled by (1 - alpha) in the dynamics only; the ansatz
is unchanged, as in the circuits. Trotter steps are applied with sparse matrix exponentials in the
circuits' order, A(h) B(h) D(dt) B(h) A(h) with A = kinetic terms of parity kin_par.

 1. qasm_replay: every bundle_armN/qasm file, read back through Qiskit's QASM 3 importer and
    simulated, reproduces reference_armN.json (the subtracted profile to its 6 decimals, the
    interior and boundary means to 1e-9)
 2. structure: at each n the five alphas' circuits have the same gate counts and 2Q depth, and the
    a000 files are byte-identical to round 1's qasm/A_{str,vac}_n{n}.qasm
 3. model_vs_reference: the independent Trotter model reproduces reference_armN.json
 4. prereg_table: the table parsed from <bundle_armN>/PREREGISTRATION_armN.md (and checked equal to
    make_bundle_armN.PREREG_TABLE_T3, which the runner uses), against continuous-time
    exp(-i H(alpha) t) and against the Trotterized values at t = 3
 5. alpha1_residual: what sets the alpha = 1 interior (ansatz alone, theta1 = 0, no ansatz), and the
    sweep with round 1's arm B (the paper's angles)
 6. perfect_device: counts sampled from the circuits' exact distributions (8000 shots, perfect
    readout) through the runner's own validate and analyze-armN, for several seeds: the
    pre-registered rule as written, armN.py's rule and the draft amendment
 7. selectivity_under_damping: the exact ratio, from the independent model's unrounded profiles, and
    the ratio under damping that does not depend on alpha (global, and per site)
 8. monotone_without_alpha: how often the pre-registered monotonicity test, as armN.py reads it,
    passes for five values with no alpha dependence and equal errors (the rate does not depend on
    the error's size)
 9. interior_correlation: per shot, the correlation of the charge indicators at x = 6 and 7 (and
    5 and 8) in each circuit's exact distribution, and how much an error that treats them as
    independent understates the error of their mean
10. unfaithful_device: a device whose P1 Y P1 rotation is 25% short (theta1 x 0.75). Its exact values
    are judged by the rule as written with the first perfect-device run's errors; then 8000 shots per
    circuit from its exact distributions (independent model) go through the runner's validate and
    analyze-armN, three seeds, against the true circuits' reference: the rule as written and the
    draft amendment's C1

A NaN anywhere in a comparison counts as an infinite difference, so it fails the check.

Usage: python -I checks/armN_check.py <bundle_armN> <round1_bundle> <out_json> [--seeds 3]
"""

import argparse
import contextlib
import io
import json
import re
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import scipy.sparse.linalg as spla
from qiskit import qasm3
from qiskit.quantum_info import Statevector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "code"))
import exact_model as EM  # noqa: E402
from compare_trees import num_diff  # noqa: E402

A0, A1 = 1 / np.sqrt(2), 1 / (2 * np.sqrt(2))
INT, BND = [6, 7], [5, 8]


def replay(path, N):
    qc = qasm3.loads(Path(path).read_text())
    nom = qc.remove_final_measurements(inplace=False)
    p = np.abs(Statevector.from_int(0, 2 ** N).evolve(nom).data) ** 2
    d2 = qc.depth(lambda i: i.operation.num_qubits == 2)
    return p, dict(sorted((k, int(v)) for k, v in qc.count_ops().items())), d2


def profile_of(p, N):
    idx = np.arange(len(p))
    return np.array([p[((idx >> x) & 1) != ((idx >> ((x + 1) % N)) & 1)].sum() for x in range(N)])


class Model:
    """H(alpha) and its second-order Trotter step, from exact_model's independent sparse operators."""

    def __init__(self, N, g, m, kin_par):
        self.N, self.g, self.m, self.kin_par = N, g, m, kin_par
        self.D = EM.diag_energy(N, 3 * g * g / 8, m)

    def kin(self, alpha, targets):
        return EM.controlled_flip(self.N, targets, A0, (1 - alpha) * A1, "X").tocsc()

    def trotter(self, psi, alpha, dt, n):
        N, h = self.N, dt / 2.0
        KA = self.kin(alpha, [(l + 1) % N for l in range(self.kin_par, N, 2)])
        KB = self.kin(alpha, [(l + 1) % N for l in range(1 - self.kin_par, N, 2)])
        ph = np.exp(-1j * dt * self.D)
        for _ in range(n):
            psi = spla.expm_multiply(-1j * h * KA, psi)
            psi = spla.expm_multiply(-1j * h * KB, psi)
            psi = ph * psi
            psi = spla.expm_multiply(-1j * h * KB, psi)
            psi = spla.expm_multiply(-1j * h * KA, psi)
        return psi

    def exact(self, psi, alpha, t):
        H = (self.kin(alpha, range(self.N)) + EM.sp.diags(self.D)).tocsc()
        return spla.expm_multiply(-1j * t * H, psi)


def worst_of(*diffs):
    """The largest difference, with any NaN made infinite (max() would drop it)."""
    return max((float("inf") if d != d else float(d)) for d in diffs)


def means(sub):
    return float(np.mean(sub[INT])), float(np.mean(sub[BND]))


def bitstring(basis, N):
    return "".join(str((basis >> l) & 1) for l in reversed(range(N)))


def perfect_device(bundle, probs, R, N, seed, shots_n):
    """One rehearsal of a perfect device through the runner: perfect witness and cal counts, then
    8000 shots per Arm N circuit sampled from its exact distribution."""
    rng = np.random.default_rng(seed)
    wd = Path(tempfile.mkdtemp(prefix="armN-perfect-"))
    try:
        (wd / "session.json").write_text(json.dumps(dict(ring=list(range(N)), backend="synthetic")))
        w = {"all_zeros": {bitstring(0, N): R.SHOTS["witness"]},
             "cal_0": {bitstring(0, N): R.SHOTS["cal"]}, "cal_1": {bitstring((1 << N) - 1, N): R.SHOTS["cal"]}}
        w.update({f"walk_{k}": {bitstring(1 << k, N): R.SHOTS["witness"]} for k in range(N)})
        (wd / "witness_counts.json").write_text(json.dumps(w))
        counts = {}
        for nm, p in probs.items():
            draws = rng.multinomial(shots_n, p / p.sum())
            counts[nm] = {bitstring(b, N): int(c) for b, c in enumerate(draws) if c}
        (wd / "armN_counts.json").write_text(json.dumps(counts))
        log = io.StringIO()
        with contextlib.redirect_stdout(log):
            R.main(["validate", "--workdir", str(wd)])
            R.main(["analyze-armN", "--synthetic", "--workdir", str(wd), "--bundle-armN", str(bundle)])
        res = json.loads((wd / "results_armN.json").read_text())
    finally:
        for f in sorted(wd.rglob("*"), reverse=True):
            f.unlink() if f.is_file() else f.rmdir()
        wd.rmdir()
    v = res["preregistered"]["verdict"]
    a0 = res["per_alpha"]["a000"]["t=3.0"]
    gap = res["table_vs_reference"]["a000"]["table_minus_reference"]
    return dict(seed=seed, alpha0_t3_table_gap_z=gap / a0["interior_err"],
                alpha0_t3_table_gap_z_joint_errors=gap / a0["interior_err_joint"],
                as_written=v["overall"], monotone_t3=v["monotone_t3"], monotone_t2=v["monotone_t2"],
                alpha1_interior_z_from_0=v["alpha1_interior_z_from_0"],
                alpha1_interior_z_from_0_joint_errors=res["preregistered"]["verdict_with_joint_errors"][
                    "alpha1_interior_z_from_0"],
                alpha1_consistent_with_0=v["alpha1_interior_consistent_with_0"],
                boundary_gt_0p7=v["alpha1_boundary_gt_0p7"],
                primary_test_1=v["primary_test_1_each_point_within_3sigma"],
                as_written_joint_errors=res["preregistered"]["verdict_with_joint_errors"]["overall"],
                armN_py=res["armN_py_rule_without_odr_lite"]["overall"],
                draft_amendment=res["draft_amendment_1"]["verdict"],
                amendment_fits={t: dict(c=round(f["c"], 4), c_err=round(f["c_err"], 4), p=round(f["p_value"], 3))
                                for t, f in res["draft_amendment_1"]["fits"].items()},
                selectivity_t3=res["selectivity"]["t=3.0"]["ratio"],
                selectivity_t3_68pct=res["selectivity"]["t=3.0"]["ratio_68pct"],
                inverse_selectivity_t3=res["selectivity"]["t=3.0"]["inverse_ratio"],
                inverse_selectivity_t3_68pct=res["selectivity"]["t=3.0"]["inverse_ratio_68pct"],
                interior_err={t: [res["per_alpha"][k][t]["interior_err"] for k in res["per_alpha"]]
                              for t in ("t=2.0", "t=3.0")})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle_armN")
    ap.add_argument("round1_bundle")
    ap.add_argument("out")
    ap.add_argument("--seeds", type=int, default=3)
    a = ap.parse_args()
    t0 = time.time()
    bundle, r1 = Path(a.bundle_armN), Path(a.round1_bundle)
    ref = json.loads((bundle / "reference_armN.json").read_text())
    meta = ref["meta"]
    N, g, m, dt = meta["N"], meta["g"], meta["m"], meta["dt"]
    flip, steps, alphas, theta = tuple(meta["flip"]), meta["steps"], meta["alphas"], meta["theta"]
    kin_par, ans_par = meta["conventions"]["kin_par"], meta["conventions"]["ansatz_par"]
    import make_bundle_armN as MB
    keys = [MB.aid(al) for al in alphas]
    out = {"bundle": str(bundle)}

    # 1 + 2: replay and structure
    probs, rep, struct, worst_sub, worst_mean = {}, {}, {}, 0.0, 0.0
    for k in keys:
        for n in steps:
            ps, ops_s, d2s = replay(bundle / "qasm" / f"{k}_str_n{n}.qasm", N)
            pv, ops_v, d2v = replay(bundle / "qasm" / f"{k}_vac_n{n}.qasm", N)
            probs[f"{k}_str_n{n}"], probs[f"{k}_vac_n{n}"] = ps, pv
            sub = profile_of(ps, N) - profile_of(pv, N)
            r = ref[k][str(n)]
            ds = worst_of(*(num_diff(x, y) for x, y in zip(sub, r["subtracted"])))
            iv, bv = means(sub)
            dm = worst_of(num_diff(iv, r["interior"]), num_diff(bv, r["boundary"]))
            worst_sub, worst_mean = worst_of(worst_sub, ds), worst_of(worst_mean, dm)
            rep[f"{k}_n{n}"] = dict(subtracted=ds, interior_boundary=dm)
            struct.setdefault(str(n), {})[k] = dict(str_ops=ops_s, str_2q_depth=d2s, vac_ops=ops_v, vac_2q_depth=d2v)
    same_structure = all(len({json.dumps(v, sort_keys=True) for v in row.values()}) == 1 for row in struct.values())
    a000_identical = {f"{kind}_n{n}": (bundle / "qasm" / f"a000_{kind}_n{n}.qasm").read_bytes()
                      == (r1 / "qasm" / f"A_{kind}_n{n}.qasm").read_bytes() for kind in ("str", "vac") for n in steps}
    out["qasm_replay"] = dict(per_circuit=rep, max_abs_subtracted=worst_sub, max_abs_interior_boundary=worst_mean,
                              passed=bool(worst_sub <= 5e-7 + 1e-9 and worst_mean <= 1e-9))
    out["structure"] = dict(per_n={n: next(iter(row.values())) for n, row in struct.items()},
                            identical_across_alpha=same_structure, a000_equals_round1_arm_A=a000_identical,
                            passed=bool(same_structure and all(a000_identical.values())))

    # 3 + 4: the independent model, Trotterized and continuous-time
    M = Model(N, g, m, kin_par)
    s0 = EM.ansatz_state(N, theta, flip, ans_par)
    v0 = EM.ansatz_state(N, theta, (), ans_par)
    model, worst_model = {}, 0.0
    cont, subs = {}, {}
    for al, k in zip(alphas, keys):
        qs, qv, done = s0.copy(), v0.copy(), 0
        for n in steps:
            qs, qv = M.trotter(qs, al, dt, n - done), M.trotter(qv, al, dt, n - done)
            done = n
            sub = EM.charge_profile(qs, N) - EM.charge_profile(qv, N)
            subs[(k, n)] = sub
            iv, bv = means(sub)
            r = ref[k][str(n)]
            d = worst_of(num_diff(iv, r["interior"]), num_diff(bv, r["boundary"]),
                         *(num_diff(x, y) for x, y in zip(sub, r["subtracted"])))
            worst_model = worst_of(worst_model, d)
            es, ev = M.exact(s0, al, n * dt), M.exact(v0, al, n * dt)
            sube = EM.charge_profile(es, N) - EM.charge_profile(ev, N)
            ie, be = means(sube)
            model.setdefault(k, {})[f"t={n * dt:.1f}"] = dict(
                trotter_interior=iv, trotter_boundary=bv, max_abs_diff_vs_reference=d,
                continuous_interior=ie, continuous_boundary=be)
            cont[(k, n)] = ie
    out["model_vs_reference"] = dict(per_alpha=model, max_abs_diff=worst_model,
                                     passed=bool(worst_model <= 5e-7 + 1e-9))
    n3 = steps[-1]
    text = (bundle / "PREREGISTRATION_armN.md").read_text()
    table = {MB.aid(float(a_)): float(v_) for a_, v_ in re.findall(r"alpha=([0-9.]+) -> \+([0-9.]+)", text)}
    if table != MB.PREREG_TABLE_T3:
        raise SystemExit(f"PREREGISTRATION_armN.md's table {table} differs from make_bundle_armN.PREREG_TABLE_T3 "
                         f"{MB.PREREG_TABLE_T3}, which the runner uses")
    rows = {k: dict(table=table[k], continuous=round(cont[(k, n3)], 6), trotterized=round(ref[k][str(n3)]["interior"], 6),
                    continuous_rounds_to_table=bool(round(cont[(k, n3)], 3) == table[k]),
                    trotterized_rounds_to_table=bool(round(ref[k][str(n3)]["interior"], 3) == table[k]))
            for k in keys}
    out["prereg_table"] = dict(
        rows=rows,
        table_is_continuous_time=all(r["continuous_rounds_to_table"] for r in rows.values()),
        table_matches_circuits=any(r["trotterized_rounds_to_table"] for r in rows.values()),
        drop_table=table[keys[0]] - table[keys[-1]],
        drop_continuous=cont[(keys[0], n3)] - cont[(keys[-1], n3)],
        drop_trotterized=ref[keys[0]][str(n3)]["interior"] - ref[keys[-1]][str(n3)]["interior"])

    # 5: what sets the alpha = 1 interior
    def sweep_t3(th, flip_=flip, ansatz=True, al_list=alphas):
        res = {}
        for al in al_list:
            ps = EM.ansatz_state(N, th, flip_, ans_par) if ansatz else EM.ansatz_state(N, (0.0, 0.0), flip_, ans_par)
            pv = EM.ansatz_state(N, th, (), ans_par) if ansatz else EM.ansatz_state(N, (0.0, 0.0), (), ans_par)
            ps, pv = M.trotter(ps, al, dt, n3), M.trotter(pv, al, dt, n3)
            res[MB.aid(al)] = round(means(EM.charge_profile(ps, N) - EM.charge_profile(pv, N))[0], 6)
        return res
    t0_int = means(EM.charge_profile(s0, N) - EM.charge_profile(v0, N))[0]
    import make_bundle as R1
    s1, v1 = M.trotter(s0.copy(), 1.0, dt, n3), M.trotter(v0.copy(), 1.0, dt, n3)
    out["alpha1_residual"] = dict(
        interior_after_ansatz_t0=round(t0_int, 6),
        alpha1_t3_string=round(float(np.mean(EM.charge_profile(s1, N)[INT])), 6),
        alpha1_t3_vacuum=round(float(np.mean(EM.charge_profile(v1, N)[INT])), 6),
        alpha1_t3_theta1_zero=sweep_t3((theta[0], 0.0), al_list=[1.0])["a100"],
        alpha1_t3_no_ansatz=sweep_t3(theta, ansatz=False, al_list=[1.0])["a100"],
        sweep_t3_with_round1_arm_B=sweep_t3(R1.ARMS["B"]),
        note="alpha enters only the Trotter P1 X P1 angle; the alpha=1 interior is the string circuit's interior "
             "charge (from the ansatz's P1 Y P1 rotation) minus the vacuum reference's (from its P0 terms); "
             "with theta1 = 0 it would be negative")

    # 6: a perfect device through the runner's own analysis
    import run_on_ibm as R
    per = [perfect_device(bundle, probs, R, N, 20261105 + i, R.SHOTS_N) for i in range(a.seeds)]
    out["perfect_device"] = dict(
        runs=per, n=len(per),
        as_written_pass=sum(r["as_written"] == "PASS" for r in per),
        armN_py_pass=sum(r["armN_py"] == "PASS" for r in per),
        draft_amendment_pass=sum(r["draft_amendment"] == "PASS" for r in per))

    # 10: a device whose P1 Y P1 rotation is 25% short, judged by the rule as written
    th_short = (theta[0], 0.75 * theta[1])
    vals = {}
    for n in (steps[-2], steps[-1]):
        row = []
        for al in alphas:
            ps = M.trotter(EM.ansatz_state(N, th_short, flip, ans_par), al, dt, n)
            pv = M.trotter(EM.ansatz_state(N, th_short, (), ans_par), al, dt, n)
            row.append(means(EM.charge_profile(ps, N) - EM.charge_profile(pv, N)))
        vals[f"t={n * dt:.1f}"] = row
    err = per[0]["interior_err"]

    def mono(t):
        v_, e_ = np.array([x[0] for x in vals[t]]), np.array(err[t])
        return bool(np.all(np.diff(v_) <= e_[1:] + e_[:-1]))
    i1, b1 = vals["t=3.0"][-1]
    out["unfaithful_device"] = dict(
        theta=list(th_short), interior={t: [round(x[0], 5) for x in r] for t, r in vals.items()},
        boundary_t3_alpha1=round(b1, 5), alpha1_interior_z_from_0=round(i1 / err["t=3.0"][-1], 2),
        monotone_t3=mono("t=3.0"), monotone_t2=mono("t=2.0"),
        as_written="PASS" if (mono("t=3.0") and mono("t=2.0") and abs(i1) < 3 * err["t=3.0"][-1] and b1 > 0.7)
        else "PARTIAL/AMBIGUOUS",
        note="exact values of the mis-set device, with the first perfect-device run's pre-registered errors")
    probs_short = {}
    for al, k in zip(alphas, keys):
        for n in steps:
            for kind, fl in (("str", flip), ("vac", ())):
                psi = M.trotter(EM.ansatz_state(N, th_short, fl, ans_par), al, dt, n)
                probs_short[f"{k}_{kind}_n{n}"] = np.abs(psi) ** 2
    mis = [perfect_device(bundle, probs_short, R, N, 20261205 + i, R.SHOTS_N) for i in range(a.seeds)]
    out["unfaithful_device"]["through_runner"] = [
        dict(seed=r["seed"], as_written=r["as_written"], alpha1_interior_z_from_0=r["alpha1_interior_z_from_0"],
             draft_amendment=r["draft_amendment"], fits=r["amendment_fits"]) for r in mis]
    out["unfaithful_device"]["through_runner_as_written_pass"] = sum(r["as_written"] == "PASS" for r in mis)
    out["unfaithful_device"]["through_runner_draft_amendment_pass"] = sum(r["draft_amendment"] == "PASS" for r in mis)

    # 7: selectivity under damping that does not depend on alpha
    sel = {}
    rng = np.random.default_rng(7)
    for n in steps:
        d0, d1 = subs[(keys[0], n)], subs[(keys[-1], n)]

        def ratio(c):
            i0, b0 = means(c * d0)
            i1, b1 = means(c * d1)
            return (i0 - i1) / (b0 - b1)
        site = [rng.uniform(0.4, 0.9, N) for _ in range(3)]
        sel[f"t={n * dt:.1f}"] = dict(
            exact=ratio(np.ones(N)),
            global_damping={str(f): ratio(np.full(N, f)) for f in (0.9, 0.6, 0.35)},
            per_site_damping=[dict(c5_c8=[round(c[5], 3), round(c[6], 3), round(c[7], 3), round(c[8], 3)],
                                   ratio=ratio(c), exact_times_c67_over_c58=ratio(np.ones(N)) * (c[6] + c[7]) / (c[5] + c[8]))
                              for c in site])
    out["selectivity_under_damping"] = sel

    # 8: the monotonicity test on a device whose output does not depend on alpha
    dead = np.random.default_rng(11).standard_normal((200000, len(alphas)))
    out["monotone_without_alpha"] = dict(
        trials=dead.shape[0], pass_fraction=float(np.all(np.diff(dead, axis=1) <= 2.0, axis=1).mean()),
        rule="no step rises by more than the sum of its two errors (armN.py); five values, equal errors")

    # 9: per-shot correlation of neighbouring charge indicators, from the exact distributions
    idx = np.arange(1 << N)
    ind = {x: (((idx >> x) & 1) != ((idx >> ((x + 1) % N)) & 1)).astype(float) for x in range(N)}

    def corr_and_factor(p, x, y):
        mx, my = p @ ind[x], p @ ind[y]
        vx, vy = mx - mx ** 2, my - my ** 2
        cov = p @ (ind[x] * ind[y]) - mx * my
        return cov / np.sqrt(vx * vy), np.sqrt(1 + 2 * cov / (vx + vy))
    cor = {}
    for nm, p in probs.items():
        ci, fi = corr_and_factor(p, *INT)
        cb, fb = corr_and_factor(p, *BND)
        cor[nm] = dict(corr_6_7=float(ci), factor_interior=float(fi), corr_5_8=float(cb), factor_boundary=float(fb))
    kinds = {kind: [v for k, v in cor.items() if f"_{kind}_" in k] for kind in ("str", "vac")}
    out["interior_correlation"] = dict(
        per_circuit=cor,
        range={kind: dict(corr_6_7=[min(r["corr_6_7"] for r in rows), max(r["corr_6_7"] for r in rows)],
                          corr_5_8=[min(r["corr_5_8"] for r in rows), max(r["corr_5_8"] for r in rows)])
               for kind, rows in kinds.items()},
        note="factor = sd of (C6 + C7)/2 per shot over the sd that treats C6 and C7 as independent; the "
             "error of the vacuum-subtracted interior combines a string and a vacuum circuit")
    out["passed"] = bool(out["qasm_replay"]["passed"] and out["structure"]["passed"]
                         and out["model_vs_reference"]["passed"])
    out["elapsed_s"] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps(out, indent=1))

    print(f"Arm N QASM replay: max |subtracted - reference| {worst_sub:.1e}, interior/boundary {worst_mean:.1e}; "
          f"structure identical across alpha: {same_structure}; a000 = round 1's A_* QASM: "
          f"{all(a000_identical.values())}")
    print(f"independent model (exact_model.py operators) vs reference_armN.json: max |diff| {worst_model:.1e}")
    print(" t=3 interior   table   continuous  Trotterized (= circuits)")
    for k, r in rows.items():
        print(f"   {k}        {r['table']:.3f}   {r['continuous']:.4f}      {r['trotterized']:.4f}")
    p = out["prereg_table"]
    print(f" the table is continuous-time: {p['table_is_continuous_time']}; it matches the circuits: "
          f"{p['table_matches_circuits']} (drop: table {p['drop_table']:.3f}, continuous {p['drop_continuous']:.4f}, "
          f"Trotterized {p['drop_trotterized']:.4f})")
    q = out["alpha1_residual"]
    print(f" alpha=1 residual at t=3: {ref[keys[-1]][str(n3)]['interior']:.4f} (string {q['alpha1_t3_string']:.4f} "
          f"minus vacuum {q['alpha1_t3_vacuum']:.4f}); after the ansatz alone (t=0) "
          f"{q['interior_after_ansatz_t0']:.4f}; with theta1=0 {q['alpha1_t3_theta1_zero']:.4f}; without the ansatz "
          f"{q['alpha1_t3_no_ansatz']:.4f}; with round 1's arm B: {q['sweep_t3_with_round1_arm_B']}")
    pd = out["perfect_device"]
    for r in per:
        ci = r["selectivity_t3_68pct"]
        ii = r["inverse_selectivity_t3_68pct"] or [float("nan"), float("nan")]
        print(f" perfect device, seed {r['seed']}: as written {r['as_written']} (alpha=1 interior "
              f"{r['alpha1_interior_z_from_0']:+.1f} sigma from 0, {r['alpha1_interior_z_from_0_joint_errors']:+.1f} "
              f"with joint errors; table at alpha=0 {r['alpha0_t3_table_gap_z']:+.1f} sigma from the circuits, "
              f"{r['alpha0_t3_table_gap_z_joint_errors']:+.1f} with joint errors), armN.py's rule {r['armN_py']}, "
              f"draft amendment {r['draft_amendment']}; selectivity t=3 {r['selectivity_t3']:+.1f} ("
              + ("unbounded" if ci is None else f"68%: {ci[0]:+.1f} to {ci[1]:+.1f}")
              + f"), inverse {r['inverse_selectivity_t3']:+.4f} (68%: {ii[0]:+.4f} to {ii[1]:+.4f})")
    print(f" perfect device: pre-registered rule as written passes {pd['as_written_pass']}/{pd['n']}, armN.py's "
          f"{pd['armN_py_pass']}/{pd['n']}, the draft amendment {pd['draft_amendment_pass']}/{pd['n']}")
    for t, s_ in sel.items():
        print(f" selectivity {t}: exact {s_['exact']:+.1f}; global damping "
              + ", ".join(f"f={f}: {v:+.1f}" for f, v in s_["global_damping"].items())
              + "; per site " + ", ".join(f"{d['ratio']:+.1f} (exact x (c6+c7)/(c5+c8) = "
                                          f"{d['exact_times_c67_over_c58']:+.1f})" for d in s_["per_site_damping"]))
    u = out["unfaithful_device"]
    print(f" a device with theta1 x 0.75: alpha=1 interior {u['interior']['t=3.0'][-1]:+.4f} "
          f"({u['alpha1_interior_z_from_0']:+.1f} sigma from 0), boundary {u['boundary_t3_alpha1']:.3f}, monotone "
          f"{u['monotone_t3']} (t=2: {u['monotone_t2']}) -> rule as written: {u['as_written']}; through the runner, "
          f"{a.seeds} runs: rule as written passes {u['through_runner_as_written_pass']}, the draft amendment "
          f"{u['through_runner_draft_amendment_pass']} ("
          + "; ".join(f"c={r['fits']['t=3.0']['c']} p={r['fits']['t=3.0']['p']} at t=3" for r in u["through_runner"]) + ")")
    rg = out["interior_correlation"]["range"]
    print(f" per-shot correlation of the charges at x=6 and 7: string {rg['str']['corr_6_7'][0]:+.2f} to "
          f"{rg['str']['corr_6_7'][1]:+.2f}, vacuum {rg['vac']['corr_6_7'][0]:+.2f} to {rg['vac']['corr_6_7'][1]:+.2f}")
    print(f" monotonicity test, as armN.py reads it, on five values with no alpha dependence: passes "
          f"{out['monotone_without_alpha']['pass_fraction']:.3f} of {out['monotone_without_alpha']['trials']} trials")
    print(f" elapsed {out['elapsed_s']} s -> {'PASS' if out['passed'] else 'FAIL'} (replay, structure, model)")
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
