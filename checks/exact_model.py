"""exact_model.py -- independent exact treatment of the bundle's SU(2) heavy-quark ring.

Shares no code with fast_engine.py / circuits_v2.py. The Hamiltonian is built
directly as a sparse matrix from the operator form the bundle states
(link qubit l: bit 0 = j=0, bit 1 = j=1/2; charge at site x iff bit_x != bit_{x+1}):

  H = sum_l  cE * n_l                                   (electric, cE = 3 g^2 / 8)
    + sum_x  m  * [n_x XOR n_{x+1}]                     (charge / mass)
    + sum_b  ( a0 * P0_{b-1} X_b P0_{b+1} + a1 * P1_{b-1} X_b P1_{b+1} )   (kinetic)

with a0 = 1/sqrt(2), a1 = 1/(2 sqrt(2)) in the bundle, periodic in l mod N.
Coefficients are command-line parameters so other conventions can be plugged in.

Checks (written to one JSON file):
 1. trotter_vs_reference: the bundle's second-order Trotter sequence rebuilt from
    independent matrices reproduces bundle/reference.json (string, vacuum, subtracted);
 2. trotter_vs_exact: the same Trotterized profiles against exact exp(-iHt);
 3. ansatz_vs_N: vacuum fidelity |<E0|U(theta)|0>|^2, fidelity per site and energy
    density error for both arms, N = 4..Nmax (even N);
 4. landscape: <H>(theta) on a grid at N=12 and N=4, local minima and where the
    two arms sit.

Usage: python -I checks/exact_model.py <reference.json> <out.json> [--nmax 16]
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.linalg import eigh


def bits(N):
    s = np.arange(1 << N)
    return [(s >> l) & 1 for l in range(N)]


def diag_energy(N, cE, m):
    b = bits(N)
    E = np.zeros(1 << N)
    for l in range(N):
        E += cE * b[l] + m * (b[l] != b[(l + 1) % N])
    return E


def controlled_flip(N, targets, a0, a1, pauli="X"):
    """sum_{b in targets} a0 P0_{b-1} P_b P0_{b+1} + a1 P1_{b-1} P_b P1_{b+1}, P = X or Y."""
    dim = 1 << N
    b = bits(N)
    s = np.arange(dim)
    rows, cols, vals = [], [], []
    for t in targets:
        lft, rgt = b[(t - 1) % N], b[(t + 1) % N]
        for ctrl, coef in ((0, a0), (1, a1)):
            if coef == 0:
                continue
            sel = (lft == ctrl) & (rgt == ctrl)
            src = s[sel]
            dst = src ^ (1 << t)
            if pauli == "X":
                v = np.full(src.shape, coef, dtype=complex)
            else:  # Y|0> = i|1>, Y|1> = -i|0>  ->  <dst|Y|src> = i if src bit 0 else -i
                v = np.where(b[t][src] == 0, 1j, -1j) * coef
            rows.append(dst)
            cols.append(src)
            vals.append(v)
    if not rows:
        return sp.csr_matrix((dim, dim), dtype=complex)
    return sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                         shape=(dim, dim))


def hamiltonian(N, g, m, a0, a1):
    cE = 3.0 * g * g / 8.0
    HK = controlled_flip(N, range(N), a0, a1, "X")
    HD = sp.diags(diag_energy(N, cE, m))
    return (HK + HD).tocsr()


_GEN = {}


def _generators(N, par):
    """(G0, G1) with G(th) = th0*G0 + th1*G1 for the ansatz terms on links of parity par."""
    key = (N, par)
    if key not in _GEN:
        _GEN[key] = (controlled_flip(N, range(par, N, 2), 1.0, 0.0, "Y"),
                     controlled_flip(N, range(par, N, 2), 0.0, 1.0, "Y"))
    return _GEN[key]


def ansatz_state(N, th, flipped=(), par_first=0):
    psi = np.zeros(1 << N, dtype=complex)
    psi[sum(1 << l for l in flipped)] = 1.0
    for par in (par_first, 1 - par_first):
        G0, G1 = _generators(N, par)
        psi = spla.expm_multiply(1j * (th[0] * G0 + th[1] * G1), psi)   # exp(+i G)
    return psi


def charge_profile(psi, N):
    p = np.abs(psi) ** 2
    b = bits(N)
    return np.array([p[b[x] != b[(x + 1) % N]].sum() for x in range(N)])


def trotter_sequence(N, g, m, a0, a1, dt, kin_par=1):
    """Unitary for one second-order step A(h) B(h) D(dt) B(h) A(h), A = kinetic
    terms whose control-left index l has parity kin_par (targets l+1)."""
    h = dt / 2.0
    tA = [(l + 1) % N for l in range(kin_par, N, 2)]
    tB = [(l + 1) % N for l in range(1 - kin_par, N, 2)]
    from scipy.linalg import expm
    KA = controlled_flip(N, tA, a0, a1, "X").toarray()
    KB = controlled_flip(N, tB, a0, a1, "X").toarray()
    UA, UB = expm(-1j * h * KA), expm(-1j * h * KB)
    D = np.exp(-1j * dt * diag_energy(N, 3 * g * g / 8, m))
    # apply right-to-left: first A, then B, then D, then B, then A
    return UA @ UB @ (D[:, None] * (UB @ UA))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reference")
    ap.add_argument("out")
    ap.add_argument("--nmax", type=int, default=16)
    ap.add_argument("--a0", type=float, default=1 / np.sqrt(2))
    ap.add_argument("--a1", type=float, default=1 / (2 * np.sqrt(2)))
    args = ap.parse_args()
    t0 = time.time()
    ref = json.loads(Path(args.reference).read_text())
    meta = ref["meta"]
    N, g, m, dt = meta["N"], meta["g"], meta["m"], meta["dt"]
    flip, steps, arms = tuple(meta["flip"]), meta["steps"], meta["arms"]
    a0, a1 = args.a0, args.a1
    out = {"model": dict(N=N, g=g, m=m, dt=dt, a0=a0, a1=a1, cE=3 * g * g / 8, flip=list(flip),
                         pbc=True, steps=steps, arms=arms)}

    # ---- exact spectrum at N
    H = hamiltonian(N, g, m, a0, a1)
    w, V = eigh(H.toarray())
    out["spectrum_N12"] = dict(E0=float(w[0]), E1=float(w[1]), E2=float(w[2]), gap=float(w[1] - w[0]))
    e0 = V[:, 0]

    # ---- 1 + 2: Trotter vs reference and vs exact
    U = trotter_sequence(N, g, m, a0, a1, dt, kin_par=meta["conventions"]["kin_par"])
    tr = {}
    worst_ref = 0.0
    for arm, th in arms.items():
        ps = ansatz_state(N, th, flip, meta["conventions"]["ansatz_par"])
        pv = ansatz_state(N, th, (), meta["conventions"]["ansatz_par"])
        cs0, cv0 = charge_profile(ps, N), charge_profile(pv, N)
        ps_ex = V.conj().T @ ps
        pv_ex = V.conj().T @ pv
        done, qs, qv = 0, ps.copy(), pv.copy()
        rows = {"t0_subtracted": (cs0 - cv0).round(6).tolist(),
                "vacuum_fidelity_with_E0": float(abs(np.vdot(e0, pv)) ** 2),
                "string_energy_minus_vac": float(np.real(np.vdot(ps, H @ ps) - np.vdot(pv, H @ pv)))}
        for n in steps:
            for _ in range(n - done):
                qs, qv = U @ qs, U @ qv
            done = n
            t = n * dt
            es = V @ (np.exp(-1j * w * t) * ps_ex)
            ev = V @ (np.exp(-1j * w * t) * pv_ex)
            sub_tr = charge_profile(qs, N) - charge_profile(qv, N)
            sub_ex = charge_profile(es, N) - charge_profile(ev, N)
            r = ref[f"arm_{arm}"][str(n)]
            d_ref = max(np.max(np.abs(charge_profile(qs, N) - np.array(r["string"]))),
                        np.max(np.abs(charge_profile(qv, N) - np.array(r["vacuum"]))),
                        np.max(np.abs(sub_tr - np.array(r["subtracted"]))))
            worst_ref = max(worst_ref, d_ref)
            rows[str(n)] = dict(
                t=t,
                subtracted_trotter=sub_tr.round(6).tolist(),
                subtracted_exact=sub_ex.round(6).tolist(),
                max_abs_trotter_minus_exact=float(np.max(np.abs(sub_tr - sub_ex))),
                interior_x6_trotter=float(sub_tr[6]), interior_x6_exact=float(sub_ex[6]),
                state_fidelity_trotter_vs_exact_string=float(abs(np.vdot(es, qs)) ** 2),
                max_abs_diff_vs_reference=float(d_ref))
        tr[arm] = rows
    out["dynamics"] = tr
    out["trotter_reproduces_reference_max_abs_diff"] = float(worst_ref)

    # ---- 3: ansatz quality vs N
    avn = {}
    for Nn in range(4, args.nmax + 1, 2):
        Hn = hamiltonian(Nn, g, m, a0, a1)
        if Nn <= 12:
            wn, Vn = eigh(Hn.toarray())
            E0n, g0 = wn[0], Vn[:, 0]
            gap = wn[1] - wn[0]
        else:
            # a fixed start vector: without one ARPACK starts from OS entropy and the last digits move
            v0 = np.random.default_rng(0).standard_normal(Hn.shape[0])
            vals, vecs = spla.eigsh(Hn, k=3, which="SA", tol=1e-10, v0=v0)
            o = np.argsort(vals)
            E0n, g0, gap = vals[o[0]], vecs[:, o[0]], vals[o[1]] - vals[o[0]]
        row = {"E0": float(E0n), "E0_per_site": float(E0n / Nn), "gap": float(gap)}
        for arm, th in arms.items():
            pv = ansatz_state(Nn, th)
            F = abs(np.vdot(g0, pv)) ** 2
            E = float(np.real(np.vdot(pv, Hn @ pv)))
            row[arm] = dict(fidelity=float(F), fidelity_per_site=float(F ** (1.0 / Nn)),
                            energy=E, energy_density_error=float((E - E0n) / Nn))
        avn[str(Nn)] = row
    out["ansatz_vs_N"] = avn

    # ---- 4: VQE landscape <H>(theta) for N=12 and N=4
    land = {}
    for Nn in (4, N):
        Hn = hamiltonian(Nn, g, m, a0, a1)
        grid = np.linspace(-0.8, 0.8, 81)
        Egrid = np.empty((grid.size, grid.size))
        for i, t0_ in enumerate(grid):
            for j, t1_ in enumerate(grid):
                pv = ansatz_state(Nn, (t0_, t1_))
                Egrid[i, j] = np.real(np.vdot(pv, Hn @ pv))
        mins = []
        for i in range(1, grid.size - 1):
            for j in range(1, grid.size - 1):
                c = Egrid[i, j]
                if c <= Egrid[i - 1:i + 2, j - 1:j + 2].min():
                    mins.append((float(grid[i]), float(grid[j]), float(c)))
        from scipy.optimize import minimize
        refined = []
        for (a, b_, _) in mins:
            r = minimize(lambda th: np.real(np.vdot(ansatz_state(Nn, th), Hn @ ansatz_state(Nn, th))),
                         x0=[a, b_], method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-12, maxiter=4000))
            refined.append(dict(theta=[float(r.x[0]), float(r.x[1])], energy=float(r.fun)))
        armE = {arm: float(np.real(np.vdot(ansatz_state(Nn, th), Hn @ ansatz_state(Nn, th))))
                for arm, th in arms.items()}
        land[str(Nn)] = dict(grid_minima=mins, refined_minima=refined, arm_energies=armE,
                             E_at_theta0=float(Egrid[40, 40]))
    out["landscape"] = land
    out["elapsed_s"] = round(time.time() - t0, 1)
    Path(args.out).write_text(json.dumps(out, indent=1))

    print(f"exact model (N={N}, g={g}, m={m}, a0={a0:.6f}, a1={a1:.6f}): E0={w[0]:.6f}, gap={w[1]-w[0]:.6f}")
    print(f" independent Trotter vs reference.json: max |diff| = {worst_ref:.2e}")
    for arm in arms:
        print(f" arm {arm}: vacuum fidelity with E0 (N={N}) = {tr[arm]['vacuum_fidelity_with_E0']:.6f}")
        for n in steps:
            r = tr[arm][str(n)]
            print(f"   t={r['t']:.1f}: max|Trotter-exact| subtracted = {r['max_abs_trotter_minus_exact']:.4f}; "
                  f"x=6 Trotter {r['interior_x6_trotter']:.4f} vs exact {r['interior_x6_exact']:.4f}; "
                  f"string-state fidelity Trotter vs exact = {r['state_fidelity_trotter_vs_exact_string']:.4f}")
    print(" ansatz vacuum fidelity vs N (A | B):")
    for Nn, row in avn.items():
        print(f"   N={Nn:>2}: F_A={row['A']['fidelity']:.5f} (per site {row['A']['fidelity_per_site']:.5f}, "
              f"dE/N={row['A']['energy_density_error']:.2e}) | F_B={row['B']['fidelity']:.5f} "
              f"(per site {row['B']['fidelity_per_site']:.5f}, dE/N={row['B']['energy_density_error']:.2e})")
    for Nn, l in land.items():
        print(f" landscape N={Nn}: refined minima {[(round(r['theta'][0],6), round(r['theta'][1],6), round(r['energy'],6)) for r in l['refined_minima']]}; arm energies {l['arm_energies']}")
    print(f" elapsed {out['elapsed_s']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
