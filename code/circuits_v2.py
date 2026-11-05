"""
circuits_v2.py -- depth-optimized hardware circuits at paper-parity depth.

Block identity (exact):
  al P0_a X_b P0_c + be P1_a X_b P1_c
    = X_b [ tb/2 (1 + Z_a Z_c) + d/2 (Z_a + Z_c) ],  tb=(al+be)/2, d=(al-be)/2.
With H_b conjugation (X_b -> Z_b), exp(-iG) is four Z-string rotations on
one Gray-code CX ladder targeting b -- 4 CX per block, no outer CNOT pair
(the v1 construction wasted two). Ladder frames: {} -> {a} -> {a,c} -> {c}.

Scheduling: within one kinetic sublattice, slot k of every block's ladder
uses disjoint ring pairs, so all blocks share the same 4 time slots:
sublattice 2Q-depth = 4. Diagonal layer: parallel RZZ even bonds then odd
bonds, 2Q-depth 4. Interior steps merge trailing/leading same-parity
half-layers (exp(-ih H)exp(-ih H) = exp(-i2h H), exact), giving ~16 per
interior step -- the paper's 428/26 = 16.5.

Ansatz layer (Eq. 3) = same ladder conjugated by S_b H_b (Y = S X S^dag),
sign flipped (exp(+iG)).

IMPORTANT for transpilation: circuits are already ring-native and
slot-scheduled; transpile with optimization_level=1 and a 1:1 layout only.
Mirror circuits carry barriers so the echo halves cannot be cancelled.
"""

import sys
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector

if str(Path(__file__).resolve().parent) not in sys.path:   # works under `python -I` too
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from fast_engine import kin_gate, ansatz_gate, AL, BE  # noqa: E402


# ------------------------------------------------------------------ blocks

def _ladder(qc, a, b, c, tbar, delta, sign):
    """Product of exp(sign*i*c_S * Z_S) over S in {b},{ab},{abc},{bc} with
    c = tbar/2, delta/2, tbar/2, delta/2. Rz(phi)=exp(-i phi Z/2) so
    phi = -sign*2c."""
    s = -sign
    qc.rz(s * tbar, b)
    qc.cx(a, b)
    qc.rz(s * delta, b)
    qc.cx(c, b)
    qc.rz(s * tbar, b)
    qc.cx(a, b)
    qc.rz(s * delta, b)
    qc.cx(c, b)


def kin_block(qc, a, b, c, phi_al, phi_be):
    """exp(-i [phi_al P0_a X_b P0_c + phi_be P1_a X_b P1_c])  (4 CX)."""
    tbar, delta = (phi_al + phi_be) / 2.0, (phi_al - phi_be) / 2.0
    qc.h(b)
    _ladder(qc, a, b, c, tbar, delta, sign=-1.0)
    qc.h(b)


def ansatz_block(qc, a, b, c, th0, th1):
    """exp(+i [th0 P0_a Y_b P0_c + th1 P1_a Y_b P1_c])  (4 CX)."""
    tbar, delta = (th0 + th1) / 2.0, (th0 - th1) / 2.0
    qc.sdg(b)
    qc.h(b)
    _ladder(qc, a, b, c, tbar, delta, sign=+1.0)
    qc.h(b)
    qc.s(b)


# ------------------------------------------------------------------ layers

def kin_sublayer(qc, N, parity, tau, alpha=0.0):
    """exp(-i tau H_K,parity), emitted SLOT-WISE across blocks so each of
    the 4 ladder slots is one parallel layer of disjoint CX pairs
    (cross-block operations on shared wires are controls only, which
    commute; per-block gate order is preserved). 2Q-depth = 4.

    Arm N: alpha scales the P1 hopping channel by (1-alpha). The circuit
    STRUCTURE is identical for any alpha (only an Rz angle changes), so
    depth, CX count, and scheduling are unchanged from round 1."""
    pa, pb = tau * AL, tau * (1.0 - alpha) * BE
    tbar, delta = (pa + pb) / 2.0, (pa - pb) / 2.0
    Ls = list(range(parity, N, 2))
    Bs = [(l + 1) % N for l in Ls]
    Cs = [(l + 2) % N for l in Ls]
    for b in Bs:
        qc.h(b)
    for b in Bs:
        qc.rz(tbar, b)
    for a, b in zip(Ls, Bs):
        qc.cx(a, b)
    for b in Bs:
        qc.rz(delta, b)
    for c, b in zip(Cs, Bs):
        qc.cx(c, b)
    for b in Bs:
        qc.rz(tbar, b)
    for a, b in zip(Ls, Bs):
        qc.cx(a, b)
    for b in Bs:
        qc.rz(delta, b)
    for c, b in zip(Cs, Bs):
        qc.cx(c, b)
    for b in Bs:
        qc.h(b)


def _ansatz_sublayer(qc, N, par, th):
    """Slot-wise exp(+i sum_{x%2==par} th0 P0YP0 + th1 P1YP1). Y = S X S^dag,
    sign=+1 -> Rz angles negated relative to the kinetic ladder."""
    tbar, delta = (th[0] + th[1]) / 2.0, (th[0] - th[1]) / 2.0
    Xs = list(range(par, N, 2))
    As = [(x - 1) % N for x in Xs]
    Cs = [(x + 1) % N for x in Xs]
    for b in Xs:
        qc.sdg(b)
        qc.h(b)
    for b in Xs:
        qc.rz(-tbar, b)
    for a, b in zip(As, Xs):
        qc.cx(a, b)
    for b in Xs:
        qc.rz(-delta, b)
    for c, b in zip(Cs, Xs):
        qc.cx(c, b)
    for b in Xs:
        qc.rz(-tbar, b)
    for a, b in zip(As, Xs):
        qc.cx(a, b)
    for b in Xs:
        qc.rz(-delta, b)
    for c, b in zip(Cs, Xs):
        qc.cx(c, b)
    for b in Xs:
        qc.h(b)
        qc.s(b)


def diag_layer(qc, N, dt, g, m):
    """exp(-i dt (H_E + H_m)) up to global phase.
    P1_l -> Z coeff -(3/16)g^2 : Rz(-dt*3/8*g^2).
    bond -> ZZ coeff -m/2      : RZZ(-dt*m), even bonds then odd."""
    for l in range(N):
        qc.rz(-dt * (3.0 / 8.0) * g * g, l)
    for start in (0, 1):
        for l in range(start, N, 2):
            qc.rzz(-dt * m, l, (l + 1) % N)


def ansatz_layer(qc, N, th, par_first=0):
    _ansatz_sublayer(qc, N, par_first, th)
    _ansatz_sublayer(qc, N, 1 - par_first, th)


def trotter_steps(qc, N, n_steps, dt, g, m, kin_par=1, alpha=0.0):
    """Second-order Eq. 11 with exact interior half-layer merging.
    Sequence: A(h) [B(h) D(dt) B(h) A(2h)]*(n-1) B(h) D(dt) B(h) A(h),
    A = parity kin_par (outermost, applied first), h = dt/2."""
    if n_steps == 0:
        return
    A, B = kin_par, 1 - kin_par
    h = dt / 2.0
    kin_sublayer(qc, N, A, h, alpha)
    for s in range(n_steps):
        kin_sublayer(qc, N, B, h, alpha)
        diag_layer(qc, N, dt, g, m)
        kin_sublayer(qc, N, B, h, alpha)
        kin_sublayer(qc, N, A, 2 * h if s < n_steps - 1 else h, alpha)


# ---------------------------------------------------------------- builders

def _measure_ring(qc, N):
    qc.measure(range(N), range(N))


def build_physics(N, th, flipped, n_steps, dt, g, m,
                  ansatz_par=0, kin_par=1, measure=True, alpha=0.0):
    tag = f"a{int(round(alpha*100)):03d}_" if alpha else ""
    qc = QuantumCircuit(N, N if measure else 0,
                        name=f"phys_{tag}f{''.join(map(str,flipped)) or 'vac'}_n{n_steps}")
    for l in flipped:
        qc.x(l)
    ansatz_layer(qc, N, th, par_first=ansatz_par)
    trotter_steps(qc, N, n_steps, dt, g, m, kin_par=kin_par, alpha=alpha)
    if measure:
        _measure_ring(qc, N)
    return qc


def build_mirror(N, th, flipped, n_steps, dt, g, m,
                 ansatz_par=0, kin_par=1):
    """Echo: forward then exact inverse; barriers prevent cancellation.
    Ideal outcome: the initial computational basis state with prob 1."""
    fwd = build_physics(N, th, flipped, n_steps, dt, g, m,
                        ansatz_par, kin_par, measure=False)
    qc = QuantumCircuit(N, N, name=f"mirror_n{n_steps}")
    qc.compose(fwd, inplace=True)
    qc.barrier()
    qc.compose(fwd.inverse(), inplace=True)
    _measure_ring(qc, N)
    return qc


def build_scrambled(N, n_steps, dt, seed=1234):
    """Depth-matched control: identical gate skeleton, random angles.
    Its own exact simulation is the reference; string-vs-vacuum structure
    must be absent."""
    rng = np.random.default_rng(seed)
    qc = QuantumCircuit(N, N, name=f"scram_n{n_steps}")

    def sub(par):
        Ls = list(range(par, N, 2))
        Bs = [(l + 1) % N for l in Ls]
        Cs = [(l + 2) % N for l in Ls]
        for b in Bs:
            qc.h(b)
        for slot in range(4):
            for b in Bs:
                qc.rz(rng.uniform(-np.pi, np.pi), b)
            src_q = Ls if slot % 2 == 0 else Cs
            for a, b in zip(src_q, Bs):
                qc.cx(a, b)
        for b in Bs:
            qc.h(b)

    sub(0)
    sub(1)
    sub(1)  # stands in for the ansatz double-pass
    for s in range(n_steps):
        sub(1)
        for l in range(N):
            qc.rz(rng.uniform(-np.pi, np.pi), l)
        for start in (0, 1):
            for l in range(start, N, 2):
                qc.rzz(rng.uniform(-np.pi, np.pi), l, (l + 1) % N)
        sub(1)
        sub(0)
    _measure_ring(qc, N)
    return qc


def witness_circuits(N):
    """R3 witness suite: all_zeros + single-X walk over every link."""
    out = {}
    qc = QuantumCircuit(N, N, name="all_zeros")
    _measure_ring(qc, N)
    out["all_zeros"] = qc
    for k in range(N):
        qc = QuantumCircuit(N, N, name=f"walk_{k}")
        qc.x(k)
        _measure_ring(qc, N)
        out[f"walk_{k}"] = qc
    return out


def readout_cal_circuits(N):
    out = {}
    qc = QuantumCircuit(N, N, name="cal_0")
    _measure_ring(qc, N)
    out["cal_0"] = qc
    qc = QuantumCircuit(N, N, name="cal_1")
    for l in range(N):
        qc.x(l)
    _measure_ring(qc, N)
    out["cal_1"] = qc
    return out


# ------------------------------------------------------------ verification

def verify_blocks():
    worst = 0.0
    for al, be in ((0.3, -0.7), (0.11, 0.24), (1.2, 0.05)):
        qc = QuantumCircuit(3)
        kin_block(qc, 0, 1, 2, al, be)
        worst = max(worst, float(np.max(np.abs(
            Operator(qc).data - kin_gate(al, be)))))
        qa = QuantumCircuit(3)
        ansatz_block(qa, 0, 1, 2, al, be)
        worst = max(worst, float(np.max(np.abs(
            Operator(qa).data - ansatz_gate(al, be)))))
    print(f"v2 block verification: worst |U_circ - U_engine| = {worst:.2e} "
          f"({'PASS' if worst < 1e-12 else 'FAIL'})")
    return worst


def verify_full(N=8, n_steps=3):
    from fast_engine import Engine
    th = np.array([0.116298, 0.248276])
    g, m, dt = 2.0, 1.0, 0.5
    flipped = (3, 4, 5)
    qc = build_physics(N, th, flipped, n_steps, dt, g, m, measure=False)
    sv = Statevector.from_int(0, 2 ** N).evolve(qc).data
    eng = Engine(N, g, m, ansatz_par=0, kin_par=1)
    psi = eng.apply_ansatz(eng.basis_state(flipped), th)
    for _ in range(n_steps):
        psi = eng.trotter_step(psi, dt)
    k = int(np.argmax(np.abs(psi)))
    sv = sv * (psi[k] / sv[k])
    diff = float(np.max(np.abs(sv - psi)))
    print(f"v2 full-circuit verification (N={N}, {n_steps} steps, merged): "
          f"max diff = {diff:.2e} ({'PASS' if diff < 1e-10 else 'FAIL'})")
    return diff


if __name__ == "__main__":
    verify_blocks()
    verify_full()
    # honest depth on the heavy-hex 12-ring, CZ basis, preserve scheduling
    from qiskit import transpile
    from qiskit.transpiler import CouplingMap
    edges = [(i, (i + 1) % 12) for i in range(12)]
    cmap = CouplingMap(edges + [(b, a) for a, b in edges])
    th = np.array([0.116298, 0.248276])
    for steps, t in ((2, 1.0), (4, 2.0), (6, 3.0), (8, 4.0), (10, 5.0)):
        qc = build_physics(12, th, (6, 7, 8), steps, 0.5, 2.0, 1.0)
        tq = transpile(qc, coupling_map=cmap,
                       basis_gates=['cz', 'rz', 'sx', 'x'],
                       optimization_level=1, seed_transpiler=42)
        d2 = tq.depth(lambda inst: inst.operation.num_qubits == 2)
        print(f" t={t}: {steps:2d} steps -> CZ={tq.count_ops().get('cz',0):4d},"
              f" 2Q-depth={d2:3d}, total depth={tq.depth()}")
    mq = transpile(build_mirror(12, th, (6, 7, 8), 10, 0.5, 2.0, 1.0),
                   coupling_map=cmap, basis_gates=['cz', 'rz', 'sx', 'x'],
                   optimization_level=1, seed_transpiler=42)
    print(f" mirror n=10: CZ={mq.count_ops().get('cz',0)}, "
          f"2Q-depth={mq.depth(lambda i: i.operation.num_qubits==2)}")
