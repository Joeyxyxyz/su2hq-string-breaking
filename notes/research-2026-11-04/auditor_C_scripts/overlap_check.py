"""Average fidelity O(theta), Eq. (7) of arXiv:2411.05915 v2, from scratch:
exact vacuum and single-meson eigenstates of Eq. (2) (PBC, g=2, m=1) in
one-link-translation momentum sectors; ansatz Eq. (3)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import minimize
from core import Model

g, m = 2.0, 1.0
FIG5 = {2: 0.998740422, 3: 0.999002991, 4: 0.998942165, 5: 0.998893696, 6: 0.998853936,
        7: 0.998818790, 8: 0.998787273, 9: 0.998757984, 10: 0.998730821}
FIG6 = {2: 0.1825602678, 3: 0.1800461883, 4: 0.1793377892, 5: 0.1789370025, 6: 0.1786916642,
        7: 0.1785031356, 8: 0.1783744498, 9: 0.1782735994, 10: 0.1782116568}
FIG7 = {2: 0.1255481813, 3: 0.1109928487, 4: 0.1091707418, 5: 0.1074848529, 6: 0.1058969158,
        7: 0.1043888232, 8: 0.1029683210, 9: 0.1016118959, 10: 0.1003284138}
ARM_A, ARM_B = (0.116298, 0.248276), (0.178684, 0.105872)


class Overlap:
    def __init__(self, L):
        N = 2 * L
        self.N = N
        self.M = Model(N, g, m)
        H = self.M.H().toarray()
        dim = 1 << N
        full = dim - 1

        def T(s):
            return ((s << 1) | (s >> (N - 1))) & full
        seen = np.zeros(dim, bool)
        reps = []
        for s in range(dim):
            if seen[s]:
                continue
            orb = [s]
            t = T(s)
            while t != s:
                orb.append(t); t = T(t)
            for o in orb:
                seen[o] = True
            reps.append(orb)          # orb[j] = T^j s
        self.sectors = {}
        for k in range(N):
            p = 2 * np.pi * k / N
            cols = []
            for orb in reps:
                d = len(orb)
                if abs(np.exp(1j * p * d) - 1) > 1e-9:
                    continue
                v = np.zeros(dim, complex)
                for j, o in enumerate(orb):
                    v[o] += np.exp(1j * p * j)
                cols.append(v / np.sqrt(d))
            V = np.array(cols).T
            Hp = V.conj().T @ (H @ V)
            w, c = np.linalg.eigh(Hp)
            # keep the two lowest states of each sector only
            self.sectors[k] = (p, w[:2], V @ c[:, :2])
            del V
        p0, w0, v0 = self.sectors[0]
        self.vac = v0[:, 0]
        self.E0 = w0[0]
        self.mesons, self.Emes = {}, {}
        for k, (p, w, vv) in self.sectors.items():
            i = 1 if k == 0 else 0
            self.mesons[k] = vv[:, i]
            self.Emes[k] = w[i] - self.E0
        # plane-wave initial states |p> = (2L)^-1/2 sum_x e^{ipx} |x>
        self.pw = {}
        for k in range(N):
            p = 2 * np.pi * k / N
            v = np.zeros(dim, complex)
            for x in range(N):
                v[1 << x] = np.exp(1j * p * x) / np.sqrt(N)
            self.pw[k] = v
        self.zero = self.M.basis(())

    def O(self, th):
        tot = abs(np.vdot(self.vac, self.M.U(self.zero, th))) ** 2
        for k in range(self.N):
            tot += abs(np.vdot(self.mesons[k], self.M.U(self.pw[k], th))) ** 2
        return tot / (self.N + 1)

    def parts(self, th):
        v = abs(np.vdot(self.vac, self.M.U(self.zero, th))) ** 2
        ms = [abs(np.vdot(self.mesons[k], self.M.U(self.pw[k], th))) ** 2 for k in range(self.N)]
        return v, ms


out = {}
for L in (2, 3, 4, 5, 6):
    ov = Overlap(L)
    th_fig = (FIG6[L], FIG7[L])
    O_fig = ov.O(th_fig)
    r = minimize(lambda t: -ov.O(t), x0=np.array(th_fig), method="Nelder-Mead",
                 options=dict(xatol=1e-10, fatol=1e-14, maxiter=4000))
    rA = minimize(lambda t: -ov.O(t), x0=np.array(ARM_A), method="Nelder-Mead",
                  options=dict(xatol=1e-10, fatol=1e-14, maxiter=4000))
    OA, OB = ov.O(ARM_A), ov.O(ARM_B)
    vA, mA = ov.parts(ARM_A); vB, mB = ov.parts(ARM_B)
    print(f"L={L} (N={2 * L}): Fig5={FIG5[L]:.9f}  O(fig6/7 angles)={O_fig:.9f}  diff={O_fig - FIG5[L]:+.1e}")
    print(f"      optimum from fig start: th=({r.x[0]:.9f}, {r.x[1]:.9f}) O={-r.fun:.9f}"
          f"   [fig: ({FIG6[L]:.9f}, {FIG7[L]:.9f})]")
    print(f"      optimum from armA start: th=({rA.x[0]:.6f}, {rA.x[1]:.6f}) O={-rA.fun:.9f}")
    print(f"      O(armA)={OA:.6f} [vac {vA:.6f}, min meson {min(mA):.6f}]   O(armB)={OB:.9f} [vac {vB:.6f}, min meson {min(mB):.6f}]")
    if L == 5:
        print("      meson energies above vacuum (k:E):", {k: round(e, 6) for k, e in ov.Emes.items()})
    out[L] = dict(O_fig=O_fig, opt=list(r.x), O_opt=-r.fun, optA=list(rA.x), O_optA=-rA.fun, OA=OA, OB=OB)
json.dump(out, open("overlap_check.json", "w"), indent=1)

# landscape at L=6 (12 qubits): local maxima on a grid
ov = Overlap(6)
grid = np.round(np.arange(-0.60, 0.6001, 0.02), 4)
Z = np.array([[ov.O((a, b)) for b in grid] for a in grid])
np.save("O_landscape_L6.npy", Z)
loc = []
for i in range(1, len(grid) - 1):
    for j in range(1, len(grid) - 1):
        if Z[i, j] >= Z[i - 1:i + 2, j - 1:j + 2].max():
            loc.append((Z[i, j], grid[i], grid[j]))
loc.sort(reverse=True)
print("\nL=6 grid local maxima of O over th0,th1 in [-0.6,0.6] (step 0.02):")
for z, a, b in loc[:8]:
    rr = minimize(lambda t: -ov.O(t), x0=np.array([a, b]), method="Nelder-Mead",
                  options=dict(xatol=1e-9, fatol=1e-13, maxiter=3000))
    print(f"   grid ({a:+.2f},{b:+.2f}) O={z:.6f} -> refined ({rr.x[0]:+.6f},{rr.x[1]:+.6f}) O={-rr.fun:.9f}")
iA = (np.abs(grid - 0.12).argmin(), np.abs(grid - 0.24).argmin())
print(f"O at grid point nearest arm A (0.12,0.24): {Z[iA]:.6f}; O(armA) exact {ov.O(ARM_A):.6f}")
