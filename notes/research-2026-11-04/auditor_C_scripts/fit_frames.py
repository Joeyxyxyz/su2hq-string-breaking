"""Where does arm A come from?  Least-squares fit of the ansatz angles to the
paper's Table I-V 'Classical Simulation' column in two measurement frames:
(a) paper frame: U^dag(theta) applied before measuring walls;
(b) bundle frame: walls measured directly after Trotter evolution."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import minimize
from core import string_profiles

tabs = json.load(open(sys.argv[1]))
t12 = {x['t']: np.array([float(r[1]) for r in x['rows']]) for x in tabs if x['fig'] == 'quarksIBM12'}
N, g, m, dt, FLIP = 12, 2.0, 1.0, 0.5, (6, 7, 8)
steps = [2, 4, 6, 8, 10]


def resid(th, undo, sites):
    prof = string_profiles(N, g, m, th, FLIP, dt, steps, undo=undo)
    d = np.concatenate([(prof[2 * int(t)] - t12[t])[sites] for t in (1.0, 2.0, 3.0, 4.0, 5.0)])
    return float(np.sqrt(np.mean(d ** 2)))


starts = [(0.18, 0.10), (0.116298, 0.248276), (0.10, 0.30), (0.25, 0.05), (0.05, 0.15)]
for label, sites in (("all 12 sites", slice(None)), ("x=5..8 only", slice(5, 9)), ("x=6,7 only", slice(6, 8))):
    for undo in (True, False):
        best = []
        for s0 in starts:
            r = minimize(lambda t: resid(t, undo, sites), x0=np.array(s0), method="Nelder-Mead",
                         options=dict(xatol=1e-7, fatol=1e-10, maxiter=600))
            best.append((r.fun, tuple(np.round(r.x, 6)), s0))
        best.sort()
        frame = "paper frame (U^dag)" if undo else "bundle frame (no U^dag)"
        print(f"[{label:12s}] {frame:24s}: best RMS={best[0][0]:.5f} at th={best[0][1]}  "
              f"| other minima: " + "; ".join(f"{b[1]} RMS={b[0]:.4f}" for b in best[1:]))
    sys.stdout.flush()
for th in ((0.116298, 0.248276), (0.178684, 0.105872), (0.1786916642, 0.1058969158)):
    print(f"th={th}: RMS all sites paper-frame={resid(th, True, slice(None)):.5f}  bundle-frame={resid(th, False, slice(None)):.5f}"
          f" | x=6,7 paper={resid(th, True, slice(6, 8)):.5f} bundle={resid(th, False, slice(6, 8)):.5f}")
