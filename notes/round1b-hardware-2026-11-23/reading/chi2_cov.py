"""Full-covariance chi-square of D_odr - exact per time, from the replicated joint bootstrap."""
import json, sys
import numpy as np
from scipy.stats import chi2
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "/dev/null"]
src = open(sys.argv[0].replace("chi2_cov.py", "reanalyze.py")).read()
src = src.split('report = {}')[0]          # reuse only the estimation and bootstrap part
exec(compile(src, "reanalyze_part", "exec"))
for n in STEPS:
    exact = np.array(ref["arm_P"][str(n)]["subtracted"])
    dev = est[n]["odr"] - exact
    B = np.array([r[n]["odr"] for r in reps])
    cov = np.cov(B.T)
    for sel, lab in ((list(range(12)), "all 12"), ([x for x in range(12) if x != 7], "without x=7"), ([5, 6, 7, 8], "x=5..8"), ([5, 6, 8], "x=5,6,8")):
        c = cov[np.ix_(sel, sel)]
        v = dev[sel]
        x2 = float(v @ np.linalg.solve(c, v))
        print(f"t={n/2:.0f} {lab:12s}: chi2 {x2:6.1f} / {len(sel)}  p={chi2.sf(x2, len(sel)):.2g}")
