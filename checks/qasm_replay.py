"""qasm_replay.py -- independent end-to-end check of a hardware bundle.

Reads every OpenQASM 3 file in <bundle>/qasm back through Qiskit's QASM 3
importer (not the in-memory circuits that wrote them), simulates the ideal
statevector, and compares with <bundle>/reference.json:

  * {A,B}_{str,vac}_n{n}: charge profile C_x = P(bit_x != bit_{x+1}) and the
    vacuum-subtracted profile, against reference.json (rounded to 6 d.p.);
  * A_mirror_n{n}: ideal return probability to |0...0> must be 1;
  * scram_n10: profile against reference.json["scrambled_n10"];
  * witness/cal circuits: the ideal outcome is the expected basis state.

Usage: python -I checks/qasm_replay.py <bundle_dir> <out_json>
"""

import json
import sys
from pathlib import Path

import numpy as np
from qiskit import qasm3
from qiskit.quantum_info import Statevector


def charge_profile(probs, n):
    idx = np.arange(len(probs))
    return np.array([probs[((idx >> x) & 1) != ((idx >> ((x + 1) % n)) & 1)].sum()
                     for x in range(n)])


def ideal_probs(path):
    qc = qasm3.loads(Path(path).read_text())
    nom = qc.remove_final_measurements(inplace=False)
    return np.abs(Statevector.from_int(0, 2 ** nom.num_qubits).evolve(nom).data) ** 2, nom


def main(bundle, out):
    bundle = Path(bundle)
    ref = json.loads((bundle / "reference.json").read_text())
    N = ref["meta"]["N"]
    steps = ref["meta"]["steps"]
    report = {"bundle": str(bundle), "physics": {}, "mirror": {}, "witness": {}}
    worst = 0.0
    for arm in ref["meta"]["arms"]:
        for n in steps:
            ps, _ = ideal_probs(bundle / "qasm" / f"{arm}_str_n{n}.qasm")
            pv, _ = ideal_probs(bundle / "qasm" / f"{arm}_vac_n{n}.qasm")
            cs, cv = charge_profile(ps, N), charge_profile(pv, N)
            r = ref[f"arm_{arm}"][str(n)]
            d = {
                "string": float(np.max(np.abs(cs - np.array(r["string"])))),
                "vacuum": float(np.max(np.abs(cv - np.array(r["vacuum"])))),
                "subtracted": float(np.max(np.abs((cs - cv) - np.array(r["subtracted"])))),
            }
            worst = max(worst, *d.values())
            report["physics"][f"{arm}_n{n}"] = d
    for n in steps:
        p, _ = ideal_probs(bundle / "qasm" / f"A_mirror_n{n}.qasm")
        report["mirror"][f"A_mirror_n{n}"] = float(p[0])
    ps, _ = ideal_probs(bundle / "qasm" / "scram_n10.qasm")
    sc = charge_profile(ps, N)
    report["scrambled_max_abs_diff"] = float(np.max(np.abs(sc - np.array(ref["scrambled_n10"]["profile"]))))
    names = ["all_zeros", "cal_0", "cal_1"] + [f"walk_{k}" for k in range(N)]
    expect = {"all_zeros": 0, "cal_0": 0, "cal_1": (1 << N) - 1}
    expect.update({f"walk_{k}": 1 << k for k in range(N)})
    for nm in names:
        p, _ = ideal_probs(bundle / "qasm" / f"{nm}.qasm")
        report["witness"][nm] = bool(np.isclose(p[expect[nm]], 1.0))
    # rounding in reference.json is 6 d.p., so agreement to <= 5e-7 (+ fp noise) is exact agreement
    tol = 5.0e-7 + 1e-9
    report["max_abs_diff_physics"] = worst
    report["pass"] = bool(worst <= tol
                          and all(abs(v - 1.0) < 1e-9 for v in report["mirror"].values())
                          and report["scrambled_max_abs_diff"] <= tol
                          and all(report["witness"].values()))
    Path(out).write_text(json.dumps(report, indent=1))
    print(f"QASM replay of {bundle}: max |profile - reference| = {worst:.2e}; "
          f"mirror ideal return = {min(report['mirror'].values()):.12f}..{max(report['mirror'].values()):.12f}; "
          f"scrambled diff = {report['scrambled_max_abs_diff']:.2e}; "
          f"witness/cal ideal outcomes ok = {all(report['witness'].values())}  -> "
          f"{'PASS' if report['pass'] else 'FAIL'}")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
