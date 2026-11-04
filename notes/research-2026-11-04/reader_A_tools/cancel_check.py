"""Could Qiskit's level-1 passes (Optimize1qGatesDecomposition + InverseCancellation)
remove any 2Q gate?  After CX->CZ translation (CX(c,t) = H_t CZ H_t), two CZs on
the same pair cancel only if the 1q gates between them on BOTH qubits multiply to
identity (up to phase).  We scan consecutive 2Q gates on the same unordered pair
(no other 2Q gate on either wire in between).  RZZ = CX rz CX is expanded.
Barriers block (as in Qiskit).  Usage: python3 -I cancel_check.py <qasm...>"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qasmtool as qt  # noqa: E402

R = 1 / math.sqrt(2)
H = ((R, R), (R, -R))
X = ((0, 1), (1, 0))
S = ((1, 0), (0, 1j))
SDG = ((1, 0), (0, -1j))
I2 = ((1, 0), (0, 1))


def mm(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(2)) for j in range(2))
                 for i in range(2))


def rz(t):
    return ((cmath.exp(-0.5j * t), 0), (0, cmath.exp(0.5j * t)))


def is_identity(u, tol=1e-9):
    if abs(u[0][1]) > tol or abs(u[1][0]) > tol:
        return False
    return abs(u[0][0] - u[1][1]) < tol


def expand(ops):
    out = []
    for name, qs, ang in ops:
        if name == "rzz":
            a, b = qs
            out += [("cx", (a, b), None), ("rz", (b,), ang), ("cx", (a, b), None)]
        else:
            out.append((name, qs, ang))
    return out


for path in sys.argv[1:]:
    ops, _ = qt.parse(path)
    ops = expand(ops)
    # per-qubit pending 1q product since last 2Q gate, and the last 2Q gate id
    pend = {q: I2 for q in range(qt.N)}
    last = {q: None for q in range(qt.N)}   # (gate_index, pair, role) role: 'c'/'t'
    found = 0
    for k, (name, qs, ang) in enumerate(ops):
        if name == "barrier":
            for q in qs:
                last[q] = None
                pend[q] = I2
            continue
        if name == "cx":
            c, t = qs
            # this CX as CZ: H_t before and after on target
            pre = {c: I2, t: H}
            ok_pair = (last[c] is not None and last[t] is not None
                       and last[c][0] == last[t][0])
            if ok_pair:
                # 1q product between the two CZs on each wire (time order: right-mult)
                prev_post = last[c][2]  # dict of post-H for previous gate
                uc = mm(pre[c], mm(pend[c], prev_post[c]))
                ut = mm(pre[t], mm(pend[t], prev_post[t]))
                if is_identity(uc) and is_identity(ut):
                    found += 1
            post = {c: I2, t: H}
            gid = k
            last[c] = (gid, (c, t), post)
            last[t] = (gid, (c, t), post)
            pend[c] = I2
            pend[t] = I2
            continue
        q = qs[0]
        g = {"h": H, "x": X, "s": S, "sdg": SDG}.get(name)
        if name == "rz":
            g = rz(ang)
        pend[q] = mm(g, pend[q])
    print(f"{os.path.basename(path):20s} cancellable adjacent CZ pairs: {found}")
