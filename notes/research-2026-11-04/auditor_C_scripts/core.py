"""Independent re-implementation (auditor C) of the qubit model of
Ciavarella, arXiv:2411.05915 v2, Eq. (2), ansatz Eq. (3), Trotter Eq. (11).
Written from the paper only; nothing is imported from the audited bundle.

Conventions: basis index s, bit l of s = qubit (link) l; 1 = excited link.
PBC ring of N = 2L links unless obc=True (then N links with virtual
unexcited links beyond both ends).
"""
import numpy as np
import scipy.sparse as sp

A0 = 1.0 / np.sqrt(2.0)        # coefficient of P0 X P0
A1 = 1.0 / (2.0 * np.sqrt(2.0))  # coefficient of P1 X P1


class Model:
    def __init__(self, N, g, m, obc=False):
        self.N, self.g, self.m, self.obc = N, g, m, obc
        s = np.arange(1 << N, dtype=np.int64)
        self.b = np.array([(s >> l) & 1 for l in range(N)], dtype=np.int8)
        E = np.zeros(1 << N)
        for l in range(N):
            E += 0.375 * g * g * self.b[l]
        if obc:
            # walls: left boundary, interior bonds, right boundary
            E += m * (self.b[0] != 0)
            for l in range(N - 1):
                E += m * (self.b[l] != self.b[l + 1])
            E += m * (self.b[N - 1] != 0)
        else:
            for l in range(N):
                E += m * (self.b[l] != self.b[(l + 1) % N])
        self.Ediag = E
        # index of states with bit t == 0, per target
        self.s0 = {t: s[((s >> t) & 1) == 0] for t in range(N)}

    # -- control masks (virtual link = 0 outside an OBC chain)
    def _ctrl(self, q, idx):
        if self.obc and (q < 0 or q >= self.N):
            return np.zeros(len(idx), dtype=np.int8)
        return self.b[q % self.N][idx]

    def ctrl_rot(self, psi, t, cl, cr, a00, a11, kind):
        """kind 'X': exp(-i[a00 P0 X P0 + a11 P1 X P1]) on (cl,t,cr)
           kind 'Y': exp(+i[a00 P0 Y P0 + a11 P1 Y P1])"""
        i0 = self.s0[t]
        i1 = i0 | (1 << t)
        bl, br = self._ctrl(cl, i0), self._ctrl(cr, i0)
        for (val, ang) in ((0, a00), (1, a11)):
            msk = (bl == val) & (br == val)
            j0, j1 = i0[msk], i1[msk]
            p0, p1 = psi[j0].copy(), psi[j1].copy()
            c, s_ = np.cos(ang), np.sin(ang)
            if kind == 'X':
                psi[j0] = c * p0 - 1j * s_ * p1
                psi[j1] = -1j * s_ * p0 + c * p1
            else:  # exp(+i ang Y) = [[c, s],[-s, c]]
                psi[j0] = c * p0 + s_ * p1
                psi[j1] = -s_ * p0 + c * p1
        return psi

    # ---- ansatz Eq. (3): even-x layer acts first, then odd-x layer
    def U(self, psi, th, first_parity=0, sign=+1):
        psi = psi.copy()
        th0, th1 = sign * th[0], sign * th[1]
        for par in (first_parity, 1 - first_parity):
            for x in range(par, self.N, 2):
                psi = self.ctrl_rot(psi, x, x - 1, x + 1, th0, th1, 'Y')
        return psi

    def Udag(self, psi, th, first_parity=0, sign=+1):
        psi = psi.copy()
        th0, th1 = -sign * th[0], -sign * th[1]
        for par in (1 - first_parity, first_parity):
            for x in range(par, self.N, 2):
                psi = self.ctrl_rot(psi, x, x - 1, x + 1, th0, th1, 'Y')
        return psi

    # ---- kinetic sublattice exp(-i tau H_K,par): terms with l of parity par
    def K(self, psi, par, tau):
        # term index l = t-1 has parity par; X acts on target t = l+1
        for t in range(self.N):
            if (t - 1) % 2 != par:
                continue
            psi = self.ctrl_rot(psi, t, t - 1, t + 1, tau * A0, tau * A1, 'X')
        return psi

    # ---- second-order Trotter step, Eq. (11)
    def trotter(self, psi, dt, outer=1):
        inner = 1 - outer
        psi = psi.copy()
        psi = self.K(psi, outer, dt / 2)
        psi = self.K(psi, inner, dt / 2)
        psi = psi * np.exp(-1j * dt * self.Ediag)
        psi = self.K(psi, inner, dt / 2)
        psi = self.K(psi, outer, dt / 2)
        return psi

    # ---- sparse Hamiltonian (for exact evolution / eigenstates)
    def H(self):
        N = self.N
        dim = 1 << N
        rows, cols, vals = [], [], []
        s = np.arange(dim, dtype=np.int64)
        targets = range(N)
        for t in targets:
            cl, cr = t - 1, t + 1
            bl = self._ctrl(cl, s)
            br = self._ctrl(cr, s)
            flip = s ^ (1 << t)
            m00 = (bl == 0) & (br == 0)
            m11 = (bl == 1) & (br == 1)
            rows += [s[m00], s[m11]]
            cols += [flip[m00], flip[m11]]
            vals += [np.full(m00.sum(), A0), np.full(m11.sum(), A1)]
        rows.append(s); cols.append(s); vals.append(self.Ediag)
        return sp.csr_matrix((np.concatenate(vals),
                              (np.concatenate(rows), np.concatenate(cols))),
                             shape=(dim, dim))

    # ---- observables
    def walls(self, psi):
        p = np.abs(psi) ** 2
        out = np.zeros(self.N)
        for x in range(self.N):
            out[x] = p[self.b[x] != self.b[(x + 1) % self.N]].sum()
        return out

    def basis(self, flipped=()):
        psi = np.zeros(1 << self.N, dtype=complex)
        psi[sum(1 << l for l in flipped)] = 1.0
        return psi


def string_profiles(N, g, m, th, flip, dt, steps, undo=True,
                    first_parity=0, sign=+1, outer=1, exact=False):
    """Vacuum-subtracted wall profile at each step count in `steps`."""
    M = Model(N, g, m)
    ps = M.U(M.basis(flip), th, first_parity, sign)
    pv = M.U(M.basis(()), th, first_parity, sign)
    out = {}
    if exact:
        from scipy.sparse.linalg import expm_multiply
        H = M.H()
    done = 0
    for n in sorted(steps):
        if exact:
            tt = (n - done) * dt
            ps = expm_multiply(-1j * tt * H, ps)
            pv = expm_multiply(-1j * tt * H, pv)
        else:
            for _ in range(n - done):
                ps = M.trotter(ps, dt, outer)
                pv = M.trotter(pv, dt, outer)
        done = n
        if undo:
            fs, fv = M.Udag(ps, th, first_parity, sign), M.Udag(pv, th, first_parity, sign)
        else:
            fs, fv = ps, pv
        out[n] = M.walls(fs) - M.walls(fv)
    return out
