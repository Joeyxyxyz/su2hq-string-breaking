"""arm_a_origin.py -- where do round 1's arm A angles come from?

The pre-registration calls arm A, theta = (0.116298, 0.248276), "the basin consistent with the
paper's published dynamics". The paper prints no angles. This fits theta = (theta_0, theta_1) by
least squares to the paper's published "Classical Simulation" column, Tables I-V
(t = 1..5, 12 sites, 60 numbers), in two measurement frames:

  * round 1's frame:  X_S, U(theta), n Trotter steps (Eq. 11, dt = 0.5), measure      (no U_dag)
  * the paper's frame: the same, with U_dag(theta) applied before measuring

starting from four different points in each frame. If the round-1-frame fit lands on arm A from
every start, arm A is what one gets by fitting the paper's published curves with a simulation
that omits U_dag, not a state-preparation optimum.

Built on checks/exact_model.py and checks/paper_compare.py (independent of the bundle's engine).

Usage: python -I checks/arm_a_origin.py <bundle_dir> <out_json>
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exact_model import charge_profile  # noqa: E402
from paper_compare import apply_U, basis, trotter_unitary, TABLES  # noqa: E402

N, FLIP, STEPS = 12, (6, 7, 8), (2, 4, 6, 8, 10)


def profiles(th, U, undo):
    ps, pv = apply_U(basis(N, FLIP), N, th), apply_U(basis(N, ()), N, th)
    out, done = [], 0
    for n in STEPS:
        for _ in range(n - done):
            ps, pv = U @ ps, U @ pv
        done = n
        qs, qv = (apply_U(ps, N, th, dagger=True), apply_U(pv, N, th, dagger=True)) if undo else (ps, pv)
        out.append(charge_profile(qs, N) - charge_profile(qv, N))
    return np.concatenate(out)


def main(bundle, out):
    t0 = time.time()
    ref = json.loads((Path(bundle) / "reference.json").read_text())
    arms = {k: tuple(v) for k, v in ref["meta"]["arms"].items()}
    tab = json.loads(TABLES.read_text())["twelve_sites"]
    target = np.concatenate([[r["classical"] for r in tab[f"{n * 0.5:.1f}"]] for n in STEPS])
    U = trotter_unitary(N, first_targets_even=True)
    starts = [(0.18, 0.11), arms["A"], (0.15, 0.20), (0.10, 0.30)]
    res = {"target": "Tables I-V classical column (60 values)", "starts": [list(s) for s in starts],
           "arms": {k: list(v) for k, v in arms.items()}, "frames": {}}
    for frame, undo in (("round1_no_Udag", False), ("paper_with_Udag", True)):
        fits = []
        for s in starts:
            f = lambda th: float(np.sqrt(np.mean((profiles(th, U, undo) - target) ** 2)))
            r = minimize(f, x0=list(s), method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-10, maxiter=600))
            fits.append(dict(start=list(s), theta=[float(r.x[0]), float(r.x[1])], rms=float(r.fun)))
            print(f" {frame:16s} start {tuple(round(x, 4) for x in s)} -> theta ({r.x[0]:.6f}, {r.x[1]:.6f}), "
                  f"rms {r.fun:.4f}", flush=True)
        best = min(fits, key=lambda d: d["rms"])
        res["frames"][frame] = dict(fits=fits, best=best,
                                    best_minus_armA=[best["theta"][0] - arms["A"][0], best["theta"][1] - arms["A"][1]],
                                    best_minus_armB=[best["theta"][0] - arms["B"][0], best["theta"][1] - arms["B"][1]],
                                    spread_over_starts=float(max(np.hypot(d["theta"][0] - best["theta"][0],
                                                                          d["theta"][1] - best["theta"][1]) for d in fits)))
    r1 = res["frames"]["round1_no_Udag"]
    res["arm_A_is_the_round1_frame_fit"] = bool(max(abs(x) for x in r1["best_minus_armA"]) < 1e-4
                                                and r1["spread_over_starts"] < 1e-3)
    res["elapsed_s"] = round(time.time() - t0, 1)
    Path(out).write_text(json.dumps(res, indent=1))
    for fr, v in res["frames"].items():
        print(f"{fr}: best theta ({v['best']['theta'][0]:.6f}, {v['best']['theta'][1]:.6f}), rms {v['best']['rms']:.4f}; "
              f"minus arm A {[f'{x:.1e}' for x in v['best_minus_armA']]}; minus arm B {[f'{x:.1e}' for x in v['best_minus_armB']]}; "
              f"spread over starts {v['spread_over_starts']:.1e}")
    print(f"arm A is the round-1-frame fit to the paper's Tables I-V: {res['arm_A_is_the_round1_frame_fit']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
