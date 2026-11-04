"""Cross-check bundle/reference.json against an independent noiseless
simulation of the bundle's QASM files (parsed as data by qasmtool.py).
Usage: python3 -I check_reference.py <bundle_dir>"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qasmtool as qt  # noqa: E402

bd = sys.argv[1]
ref = json.load(open(os.path.join(bd, "reference.json"), encoding="ascii"))
qd = os.path.join(bd, "qasm")


def prof(name):
    ops, meas = qt.parse(os.path.join(qd, name + ".qasm"))
    assert all(c == q for c, q in meas) and len(meas) == qt.N
    pr = qt.probs_of(qt.simulate(ops))
    return qt.charge_profile(pr), pr


worst = 0.0
t0 = time.time()
for arm in ("A", "B"):
    for n in (2, 4, 6, 8, 10):
        cs, _ = prof(f"{arm}_str_n{n}")
        cv, _ = prof(f"{arm}_vac_n{n}")
        r = ref[f"arm_{arm}"][str(n)]
        d_s = max(abs(a - b) for a, b in zip(cs, r["string"]))
        d_v = max(abs(a - b) for a, b in zip(cv, r["vacuum"]))
        d_d = max(abs((a - b) - c) for a, b, c in zip(cs, cv, r["subtracted"]))
        worst = max(worst, d_s, d_v, d_d)
        print(f"arm {arm} n={n:2d}: max|dev| string={d_s:.2e} vac={d_v:.2e} "
              f"sub={d_d:.2e}  D5={cs[5]-cv[5]:.6f} D6={cs[6]-cv[6]:.6f} "
              f"D7={cs[7]-cv[7]:.6f} D8={cs[8]-cv[8]:.6f}", flush=True)
sc, _ = prof("scram_n10")
d_sc = max(abs(a - b) for a, b in zip(sc, ref["scrambled_n10"]["profile"]))
worst = max(worst, d_sc)
print(f"scram_n10: max|dev|={d_sc:.2e}  profile=" +
      " ".join(f"{v:.4f}" for v in sc), flush=True)
for n in (2, 4, 6, 8, 10):
    _, pr = prof(f"A_mirror_n{n}")
    print(f"A_mirror_n{n}: ideal P(all-zeros)={pr[0]:.9f}  "
          f"P(string 6,7,8 state)={pr[(1<<6)|(1<<7)|(1<<8)]:.3e}", flush=True)
print(f"WORST deviation vs reference.json: {worst:.2e}  "
      f"(reference rounded to 1e-6)   elapsed {time.time()-t0:.0f}s")
