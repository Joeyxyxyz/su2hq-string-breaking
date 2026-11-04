"""Fig. 10 (lower) check on 20 staggered sites (PBC), length-3 string on links
9,10,11: meson number <O> = (1/2) sum_x walls after U^dag, with/without vacuum
subtraction, exact vs Trotterized (dt=0.5), using the L=10 and L=6 angles."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.sparse.linalg import expm_multiply
from core import Model

N, g, m = 20, 2.0, 1.0
FLIP = (9, 10, 11)
TH = {"L10": (0.1782116568, 0.1003284138), "L6": (0.1786916642, 0.1058969158)}
FIG10 = {0.5: 1.04180, 1.0: 1.15505, 1.5: 1.30888, 2.0: 1.46495, 2.5: 1.58449, 3.0: 1.639330}
t0 = time.time()
M = Model(N, g, m)
H = M.H()
print(f"model built {time.time() - t0:.1f}s, nnz={H.nnz}"); sys.stdout.flush()


def meson(psi, th):
    return M.walls(M.Udag(psi, th)).sum() / 2


for name, th in TH.items():
    ps0, pv0 = M.U(M.basis(FLIP), th), M.U(M.basis(()), th)
    # exact
    ts = sorted(FIG10)
    es = expm_multiply(-1j * H, ps0, start=0, stop=3.0, num=7, endpoint=True)
    ev = expm_multiply(-1j * H, pv0, start=0, stop=3.0, num=7, endpoint=True)
    # trotter
    ps, pv = ps0.copy(), pv0.copy()
    rows = []
    for k, t in enumerate(np.linspace(0, 3.0, 7)):
        if k > 0:
            ps, pv = M.trotter(ps, 0.5), M.trotter(pv, 0.5)
        ex_sub = meson(es[k], th) - meson(ev[k], th) + 0.0
        ex_raw = meson(es[k], th)
        tr_sub = meson(ps, th) - meson(pv, th)
        rows.append((t, FIG10.get(round(t, 1), float('nan')), ex_sub + 0, ex_raw, tr_sub))
    print(f"angles {name} {th}")
    print("   t    Fig10   exact(vac-sub+... see note)  exact(raw)   trotter(vac-sub)")
    for t, f, a, b, c in rows:
        print(f"  {t:3.1f}  {f:.5f}   {a:.5f}   {b:.5f}   {c:.5f}")
    sys.stdout.flush()
print("note: 'vac-sub' = string minus vacuum of (1/2)sum walls; the plotted Fig.10 starts at 1 at t=0,"
      " so a vacuum-subtracted quantity is expected to equal 1 at t=0 only if the vacuum term is subtracted.")
print(f"done {time.time() - t0:.1f}s")
