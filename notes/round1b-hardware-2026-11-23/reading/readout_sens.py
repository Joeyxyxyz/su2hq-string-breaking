"""Sensitivity of D_7 (and the gate) to the readout correction: round-1b cal, witness cal, none."""
import sys
import numpy as np
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "/dev/null"]
src = open(sys.argv[0].replace("readout_sens.py", "reanalyze.py")).read().split("# the joint bootstrap")[0]
exec(compile(src, "reanalyze_part", "exec"))
cw = {nm: decode(wc[nm]) for nm in ("cal_0", "cal_1")}
we0, we1 = readout(cw["cal_0"], cw["cal_1"])
for lab, (a, b) in (("round-1b cal (as analysed)", (e0, e1)), ("witness cal", (we0, we1)), ("no correction", (np.zeros(N), np.zeros(N)))):
    es = estimates(nominal, a, b)
    row = []
    for n in (2, 4, 6):
        exact = np.array(ref["arm_P"][str(n)]["subtracted"])
        dv = es[n]["odr"] - exact
        row.append(f"t={n//2}: dev x5..8 {np.round(dv[5:9], 4)} delta {np.abs(dv[5:9]).max():.4f}")
    print(f"{lab}:\n   " + "\n   ".join(row))
