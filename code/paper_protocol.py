"""
paper_protocol.py -- CANDIDATE "round 1b" circuits that follow the reference paper's protocol.

Not the pre-registered round-1 experiment (that is bundle/, unchanged). This is an option for
Joey: see DECISIONS.md and the draft PREREGISTRATION_AMENDMENT_1.md.

Reference: A. N. Ciavarella, PRD 111, 054501 (2025), arXiv:2411.05915v2, Secs. III-IV.
Same as round 1: the qubit Hamiltonian (Eq. 2), the 12-link ring (PBC), g = 2, m = 1, the
second-order Trotter formula (Eq. 11) with dt = 0.5, the string on links 6, 7, 8, and the
gate-level blocks of circuits_v2.py.
Different from round 1:
  1. U_dag(theta) is applied before measurement. The paper measures P0,x P1,x+1 + P1,x P0,x+1
     after undoing the state preparation (Sec. III, "measurement ... done variationally");
     its quoted CNOT depths (204, 428, 172) fit 16 n + 12, i.e. U and U_dag at depth 6 each
     plus 16 per step (a reconstruction: the paper states block depths but does not say what its
     totals include). Round 1 measures
     without U_dag.
  2. theta = the paper's own SC^2-VQE optimum at L = 6 (12 sites; Figs. 6-7), as recomputed from
     Eq. (7) by checks/paper_compare.py, not the round-1 arm A angles.
  3. Error-mitigation reference circuits as the paper describes them (Sec. IV.B, Ref. [34]):
     the Trotter steps run backward for the first half and forward for the second half, the same
     depth as the physics circuit, with a known noiseless output (the initial basis state). Round 1's
     mirror is forward-then-inverse, twice the depth.

Usage: python -I code/paper_protocol.py [--out DIR]   (default <repo>/candidates/round1b/bundle)
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from qiskit import QuantumCircuit  # noqa: E402
from qiskit.qasm3 import dumps as qasm3_dumps  # noqa: E402

from fast_engine import Engine  # noqa: E402
from circuits_v2 import (ansatz_layer, _ansatz_sublayer, trotter_steps,  # noqa: E402
                         witness_circuits, readout_cal_circuits)

N, G, M, DT = 12, 2.0, 1.0, 0.5
FLIP = (6, 7, 8)
STEPS = (2, 4, 6, 8, 10, 12)              # t = 1..6; the paper reports accuracy up to t = 6
# SC^2-VQE optimum of the paper's Eq. (7) at L = 6 (12 sites), g = 2, m = 1, PBC, recomputed by
# checks/paper_compare.py (section sc2vqe; four starting points converge to it within 4e-8) and
# fixed here to 10 decimals so the circuits are byte-stable across machines. theta_0 multiplies
# P0 Y P0, theta_1 multiplies P1 Y P1 (the paper's theta_1, theta_2). The paper's Figs. 6-7
# (digitized) give (0.1786916642, 0.1058969158), 3.9e-6 and 1.9e-6 away; the round-1 arm B,
# (0.178684, 0.105872), is 3.8e-6 and 2.3e-5 away. checks/candidate_check.py re-checks this.
THETA_PAPER_L6 = (0.1786877611, 0.1058949898)
SHOTS = {"witness": 2000, "cal": 8000, "physics": 8000}


def ansatz_layer_dagger(qc, n, th, par_first=0):
    """Exact inverse of circuits_v2.ansatz_layer: undo the last sublayer first, angles negated
    (the terms inside one sublayer commute, so negating the angles inverts it exactly)."""
    neg = (-th[0], -th[1])
    _ansatz_sublayer(qc, n, 1 - par_first, neg)
    _ansatz_sublayer(qc, n, par_first, neg)


def build_physics_pp(n, th, flipped, n_steps, measure=True):
    qc = QuantumCircuit(n, n if measure else 0,
                        name=f"pp_f{''.join(map(str, flipped)) or 'vac'}_n{n_steps}")
    for l in flipped:
        qc.x(l)
    ansatz_layer(qc, n, th, par_first=0)
    trotter_steps(qc, n, n_steps, DT, G, M, kin_par=1)
    ansatz_layer_dagger(qc, n, th, par_first=0)
    if measure:
        qc.measure(range(n), range(n))
    return qc


def signed_trotter_steps(qc, n, signs, kin_par=1):
    """Second-order steps U(s_i * dt) for s_i in signs, with the same exact half-step merging
    as circuits_v2.trotter_steps: A(s_0 h) [B D B A((s_i + s_i+1) h)] ... B D B A(s_last h).
    With all signs +1 this is gate-for-gate trotter_steps. At a -1 -> +1 junction the merged
    layer is A(0): the same CX skeleton with zero angles (an identity), so a backward/forward
    reference circuit has exactly the physics circuit's two-qubit structure and depth."""
    from circuits_v2 import kin_sublayer, diag_layer
    A, B = kin_par, 1 - kin_par
    h = DT / 2.0
    kin_sublayer(qc, n, A, signs[0] * h)
    for i, s in enumerate(signs):
        kin_sublayer(qc, n, B, s * h)
        diag_layer(qc, n, s * DT, G, M)
        kin_sublayer(qc, n, B, s * h)
        nxt = signs[i + 1] if i + 1 < len(signs) else 0
        kin_sublayer(qc, n, A, (s + nxt) * h if i + 1 < len(signs) else s * h)


def build_reference_pp(n, th, flipped, n_steps, measure=True):
    """Paper-style mitigation circuit: n/2 steps with -dt, then n/2 steps with +dt. For the
    symmetric second-order formula U(-dt) = U(dt)^-1, so the noiseless output is X_S|0>;
    the two-qubit structure and depth equal the physics circuit's (checks/candidate_check.py)."""
    assert n_steps % 2 == 0
    qc = QuantumCircuit(n, n if measure else 0,
                        name=f"ref_f{''.join(map(str, flipped)) or 'vac'}_n{n_steps}")
    for l in flipped:
        qc.x(l)
    ansatz_layer(qc, n, th, par_first=0)
    signed_trotter_steps(qc, n, [-1] * (n_steps // 2) + [1] * (n_steps // 2), kin_par=1)
    ansatz_layer_dagger(qc, n, th, par_first=0)
    if measure:
        qc.measure(range(n), range(n))
    return qc


def build_all(th):
    circs = {}
    circs.update(witness_circuits(N))
    circs.update(readout_cal_circuits(N))
    for n in STEPS:
        circs[f"P_str_n{n}"] = build_physics_pp(N, th, FLIP, n)
        circs[f"P_vac_n{n}"] = build_physics_pp(N, th, (), n)
        circs[f"P_ref_str_n{n}"] = build_reference_pp(N, th, FLIP, n)
        circs[f"P_ref_vac_n{n}"] = build_reference_pp(N, th, (), n)
    return circs


def exact_reference(th):
    eng = Engine(N, G, M, ansatz_par=0, kin_par=1)
    th = np.array(th)
    out = {"meta": dict(N=N, g=G, m=M, dt=DT, flip=list(FLIP), steps=list(STEPS), theta=list(th),
                        protocol="X_S, U(theta), n Trotter steps (Eq. 11), U_dag(theta), measure",
                        paper="PRD 111, 054501 / arXiv:2411.05915v2", status="CANDIDATE, not pre-registered")}
    ps = eng.apply_ansatz(eng.basis_state(FLIP), th)
    pv = eng.apply_ansatz(eng.basis_state(()), th)
    done = 0
    rows = {}
    for n in STEPS:
        for _ in range(n - done):
            ps = eng.trotter_step(ps, DT)
            pv = eng.trotter_step(pv, DT)
        done = n
        us = eng.apply_ansatz(ps.copy(), th, dagger=True)
        uv = eng.apply_ansatz(pv.copy(), th, dagger=True)
        cs, cv = eng.charge_profile(us), eng.charge_profile(uv)
        rows[str(n)] = dict(string=list(np.round(cs, 6)), vacuum=list(np.round(cv, 6)),
                            subtracted=list(np.round(cs - cv, 6)),
                            meson_number=round(float((cs - cv).sum() / 2), 6))
    out["arm_P"] = rows
    out["reference_circuits_ideal"] = dict(string_bits=[int(l in FLIP) for l in range(N)],
                                          vacuum_bits=[0] * N)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "candidates" / "round1b" / "bundle"))
    ap.add_argument("--theta-from", default=None,
                    help="paper_compare.json: use its recomputed SC2-VQE optimum at L = 6")
    a = ap.parse_args(argv)
    th = THETA_PAPER_L6
    src = "SC2-VQE optimum of Eq. (7) at L = 6, recomputed (checks/paper_compare.py), fixed to 10 decimals"
    if a.theta_from:
        pc = json.loads(Path(a.theta_from).read_text())
        th = tuple(pc["sc2vqe"]["6"]["best"]["theta"])
        src = f"SC2-VQE optimum recomputed from Eq. (7) ({a.theta_from})"
    out = Path(a.out)
    (out / "qasm").mkdir(parents=True, exist_ok=True)
    circs = build_all(th)
    for name, qc in circs.items():
        (out / "qasm" / f"{name}.qasm").write_text(qasm3_dumps(qc))
    ref = exact_reference(th)
    ref["meta"]["theta_source"] = src
    (out / "reference.json").write_text(json.dumps(ref, indent=1))
    job_w = ["all_zeros"] + [f"walk_{k}" for k in range(N)] + ["cal_0", "cal_1"]
    job_p = [f"P_{s}_n{n}" for s in ("str", "vac", "ref_str", "ref_vac") for n in STEPS] + ["cal_0", "cal_1"]
    (out / "inventory.json").write_text(json.dumps(dict(job_W=job_w, job_P=job_p, shots=SHOTS,
                                                        status="CANDIDATE, not pre-registered"), indent=1))
    print(f"candidate round-1b bundle written to {out}: {len(circs)} circuits, theta={th} ({src})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
