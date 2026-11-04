"""Which boundary condition reproduces the Eq.(2) points of Figs. 3-4?
4 physical sites = 8 staggered sites. OBC: 7 link qubits + unexcited virtual
outer links; PBC: 8 link qubits on a ring. Normalisation 2L = 8."""
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.sparse.linalg import eigsh
from core import Model


def vac_obs(g, m, obc):
    Nq = 7 if obc else 8
    M = Model(Nq, g, m, obc=obc)
    H = M.H().toarray()
    w, v = np.linalg.eigh(H)
    p = np.abs(v[:, 0]) ** 2
    nP1 = sum(p[M.b[l] == 1].sum() for l in range(Nq))
    if obc:
        walls = p[M.b[0] != 0].sum() + sum(p[M.b[l] != M.b[l + 1]].sum() for l in range(Nq - 1)) + p[M.b[Nq - 1] != 0].sum()
    else:
        walls = sum(p[M.b[l] != M.b[(l + 1) % Nq]].sum() for l in range(Nq))
    return 0.375 * g * g * nP1 / 8, walls / 8


def markers(fn):
    ser = {}
    for r in csv.DictReader(open(fn)):
        if r["kind"] == "marker":
            ser.setdefault(r["colour"], []).append((float(r["x"]), float(r["y"])))
    return ser


fig3 = markers(sys.argv[1]); fig4 = markers(sys.argv[2])
for figname, ser, idx in (("Fig.3 <H_E>/(2L)", fig3, 0), ("Fig.4 <H_m>/(2mL)+1", fig4, 1)):
    print(figname)
    for colour, pts in ser.items():
        best = None
        for g in (1.0, 1.5, 2.0):
            for obc in (True, False):
                d = max(abs(vac_obs(g, m, obc)[idx] - y) for m, y in pts if m <= 2.0001)
                if best is None or d < best[0]:
                    best = (d, g, obc)
        others = {(g, obc): max(abs(vac_obs(g, m, obc)[idx] - y) for m, y in pts if m <= 2.0001)
                  for g in (best[1],) for obc in (True, False)}
        print(f"  series {colour:7s}: best g={best[1]} {'OBC-7' if best[2] else 'PBC-8'} max|dev|={best[0]:.2e};"
              f"  same g: OBC-7 {others[(best[1], True)]:.2e}, PBC-8 {others[(best[1], False)]:.2e}")
print("g=2,m=1 OBC-7:", vac_obs(2.0, 1.0, True), " PBC-8:", vac_obs(2.0, 1.0, False))
