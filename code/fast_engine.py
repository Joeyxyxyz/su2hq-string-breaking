"""Gate-level simulator for the SU(2) heavy-quark model.

Within each parity layer of both the ansatz (Eq. 3) and the Trotter kinetic
split (Eq. 11), terms overlap only on qubits where BOTH act diagonally
(projectors), so they commute exactly. Each layer therefore factorizes into
independent 3-qubit gates with closed-form matrices:

  kinetic term on (a,b,c), angle phi:  exp(-i phi [al P0_a X_b P0_c + be P1_a X_b P1_c])
     block (00): rotation about X by 2*phi*al ; block (11): by 2*phi*be ; else identity.
  ansatz  term on (a,b,c), angles th:  exp(+i [th0 P0_a Y_b P0_c + th1 P1_a Y_b P1_c])
     block (00): exp(+i th0 Y) ; block (11): exp(+i th1 Y) ; else identity.

The diagonal part H_E + H_m exponentiates to a precomputed phase vector.
This is simultaneously (a) a fast exact simulator and (b) the literal gate
list for the hardware circuits of Phase 1.
"""

import numpy as np

AL = 1.0 / np.sqrt(2.0)
BE = 1.0 / (2.0 * np.sqrt(2.0))


def _gate_indices(N, qubits):
    """Index table: rows = configurations of the other N-3 qubits,
    cols = 8 basis patterns of (a,b,c) with a the low bit of the pattern."""
    a, b, c = qubits
    rest = [q for q in range(N) if q not in qubits]
    n_rest = 1 << (N - 3)
    idx = np.zeros((n_rest, 8), dtype=np.int64)
    for r in range(n_rest):
        base = 0
        for i, q in enumerate(rest):
            if (r >> i) & 1:
                base |= 1 << q
        for pat in range(8):
            s = base
            if pat & 1:
                s |= 1 << a
            if pat & 2:
                s |= 1 << b
            if pat & 4:
                s |= 1 << c
            idx[r, pat] = s
    return idx


def apply_gate(psi, U8, idx):
    block = psi[idx]              # (n_rest, 8)
    psi[idx] = block @ U8.T
    return psi


def kin_gate(phi_al, phi_be):
    """8x8 for exp(-i [phi_al P0_a X_b P0_c + phi_be P1_a X_b P1_c]).
    Pattern bit0=a, bit1=b, bit2=c."""
    U = np.eye(8, dtype=complex)
    for (aa, cc, phi) in ((0, 0, phi_al), (1, 1, phi_be)):
        i0 = aa | (0 << 1) | (cc << 2)
        i1 = aa | (1 << 1) | (cc << 2)
        Ux = np.array([[np.cos(phi), -1j * np.sin(phi)],
                       [-1j * np.sin(phi), np.cos(phi)]])
        U[np.ix_([i0, i1], [i0, i1])] = Ux
    return U


def ansatz_gate(th0, th1):
    """8x8 for exp(+i [th0 P0_a Y_b P0_c + th1 P1_a Y_b P1_c])."""
    U = np.eye(8, dtype=complex)
    for (aa, cc, th) in ((0, 0, th0), (1, 1, th1)):
        i0 = aa | (0 << 1) | (cc << 2)
        i1 = aa | (1 << 1) | (cc << 2)
        # exp(i th Y) = [[cos th, sin th], [-sin th, cos th]] in |0>,|1> basis
        Uy = np.array([[np.cos(th), np.sin(th)],
                       [-np.sin(th), np.cos(th)]], dtype=complex)
        U[np.ix_([i0, i1], [i0, i1])] = Uy
    return U


class Engine:
    def __init__(self, N, g, m, ansatz_par=0, kin_par=0):
        self.N, self.g, self.m = N, g, m
        self.ansatz_par, self.kin_par = ansatz_par, kin_par
        # gate index tables
        self.kin_idx = {l: _gate_indices(N, (l, (l + 1) % N, (l + 2) % N))
                        for l in range(N)}
        self.ans_idx = {x: _gate_indices(N, ((x - 1) % N, x, (x + 1) % N))
                        for x in range(N)}
        # diagonal energies of H_E + H_m
        s = np.arange(1 << N)
        E = np.zeros(1 << N)
        for l in range(N):
            bl = (s >> l) & 1
            bl1 = (s >> ((l + 1) % N)) & 1
            E += m * (bl != bl1) + (3.0 / 8.0) * g * g * bl
        self.Ediag = E

    def apply_ansatz(self, psi, th, dagger=False):
        th = (-th[0], -th[1]) if dagger else th
        Ug = ansatz_gate(*th)
        layers = [[x for x in range(self.N) if x % 2 == self.ansatz_par],
                  [x for x in range(self.N) if x % 2 != self.ansatz_par]]
        if dagger:
            layers = layers[::-1]
        for layer in layers:
            for x in layer:
                psi = apply_gate(psi, Ug, self.ans_idx[x])
        return psi

    def trotter_step(self, psi, dt):
        # Arm N: self.alpha scales the P1 hopping channel by (1-alpha).
        # alpha=0 -> full physics; alpha=1 -> P1 channel nullified (MNF N on
        # the control-pair |1><1| subspace). Default 0 keeps round-1 behavior.
        be = (1.0 - getattr(self, "alpha", 0.0)) * BE
        Uhalf = kin_gate(dt / 2 * AL, dt / 2 * be)
        A = [l for l in range(self.N) if l % 2 == self.kin_par]   # outer
        B = [l for l in range(self.N) if l % 2 != self.kin_par]   # inner
        for l in A:
            psi = apply_gate(psi, Uhalf, self.kin_idx[l])
        for l in B:
            psi = apply_gate(psi, Uhalf, self.kin_idx[l])
        psi = psi * np.exp(-1j * dt * self.Ediag)
        for l in B:
            psi = apply_gate(psi, Uhalf, self.kin_idx[l])
        for l in A:
            psi = apply_gate(psi, Uhalf, self.kin_idx[l])
        return psi

    def basis_state(self, flipped=()):
        psi = np.zeros(1 << self.N, dtype=complex)
        psi[sum(1 << l for l in flipped)] = 1.0
        return psi

    def charge_profile(self, psi):
        probs = np.abs(psi) ** 2
        idx = np.arange(len(probs))
        out = np.zeros(self.N)
        for x in range(self.N):
            bx = (idx >> x) & 1
            bx1 = (idx >> ((x + 1) % self.N)) & 1
            out[x] = probs[bx != bx1].sum()
        return out

    def dynamics(self, th, flipped, times, dt):
        ps = self.apply_ansatz(self.basis_state(flipped), th)
        pv = self.apply_ansatz(self.basis_state(()), th)
        out, done = {}, 0
        for t in sorted(times):
            n = int(round(t / dt))
            for _ in range(n - done):
                ps = self.trotter_step(ps, dt)
                pv = self.trotter_step(pv, dt)
            done = n
            out[t] = self.charge_profile(ps) - self.charge_profile(pv)
        return out
