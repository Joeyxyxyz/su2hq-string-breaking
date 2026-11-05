"""
make_bundle_armN.py -- round-2 (Arm N) bundle: MNF nullification of the
string-breaking (P1 hopping) channel, as a pre-registered alpha sweep.

Physics (from NullopMathGuide, guide 0 Def 2.1 + guide 1 Def 2.1):
  The kinetic term splits into two channels by a projector on the control
  pair (l, l+2):
     H_K = (1/sqrt2) P0_l X P0  +  (1/2sqrt2) P1_l X P1
  The P1 channel is the ONLY interior string-fission process (111->101).
  N (the nullification operator) projects it out; the alpha-parameterized
  operator N_alpha scales it by (1-alpha): alpha=0 full physics, alpha=1
  hard nullification. N + R = id with R = the P1 channel.

Pre-registered classical prediction (verified exactly before build):
  interior D_x (x=6,7) peak at t=3 falls 0.591 -> 0.025 as alpha 0 -> 1
  (96% suppression), MONOTONE in alpha, while boundary D_x (x=5,8) stays
  pinned ~0.96. Depolarizing noise cannot produce selective interior
  suppression with pinned boundaries, so the PATTERN discriminates physics
  from decoherence.

Circuits reuse round-1 construction with one scaled Rz angle: depth, CX
count, scheduling identical across alpha (verified). So Arm N runs on the
SAME ring, same witness, as round 1 -- submit right after the round-1
witness passes.

Bundle (12 qubits, g=2, m=1, dt=0.5, string={6,7,8}, theta = paper basin):
  physics : alpha in {0, 0.25, 0.5, 0.75, 1.0} x {str, vac} x n{2,4,6}
            (t=1,2,3 -- the window where the exact effect is largest and
             depth <= 108 keeps hardware error below the 0.57 signal)
  = 30 circuits x 8000 shots ~ 1.5 min QPU.
Witness/cal/mirror/scrambled are shared with round 1 (not re-emitted).
"""

import json
import os
import numpy as np
from qiskit.qasm3 import dumps as qasm3_dumps

from fast_engine import Engine
from circuits_v2 import build_physics

N, G, M, DT = 12, 2.0, 1.0, 0.5
FLIP = (6, 7, 8)
STEPS = (2, 4, 6)                      # t = 1, 2, 3
ALPHAS = (0.0, 0.25, 0.5, 0.75, 1.0)
THETA = (0.116298, 0.248276)           # paper basin (reproduction-consistent)
SHOTS = 8000


def aid(alpha):
    return f"a{int(round(alpha*100)):03d}"


def build_all():
    circs = {}
    th = np.array(THETA)
    for alpha in ALPHAS:
        for n in STEPS:
            circs[f"{aid(alpha)}_str_n{n}"] = build_physics(
                N, th, FLIP, n, DT, G, M, alpha=alpha)
            circs[f"{aid(alpha)}_vac_n{n}"] = build_physics(
                N, th, (), n, DT, G, M, alpha=alpha)
    return circs


JOB_N = [f"{aid(a)}_{s}_n{n}" for a in ALPHAS for s in ("str", "vac")
         for n in STEPS]


def exact_reference():
    th = np.array(THETA)
    ref = {"meta": dict(N=N, g=G, m=M, dt=DT, flip=list(FLIP),
                        steps=list(STEPS), alphas=list(ALPHAS), theta=THETA,
                        conventions=dict(ansatz_par=0, kin_par=1),
                        channel="P1 hopping (1/2sqrt2) scaled by (1-alpha)",
                        source="NullopMathGuide guide0 Def2.1 / guide1 Def2.1")}
    for alpha in ALPHAS:
        eng = Engine(N, G, M, ansatz_par=0, kin_par=1)
        eng.alpha = alpha
        ps = eng.apply_ansatz(eng.basis_state(FLIP), th)
        pv = eng.apply_ansatz(eng.basis_state(()), th)
        d, done = {}, 0
        for n in STEPS:
            for _ in range(n - done):
                ps = eng.trotter_step(ps, DT)
                pv = eng.trotter_step(pv, DT)
            done = n
            cs, cv = eng.charge_profile(ps), eng.charge_profile(pv)
            sub = cs - cv
            d[str(n)] = dict(subtracted=list(np.round(sub, 6)),
                             interior=float(np.mean([sub[6], sub[7]])),
                             boundary=float(np.mean([sub[5], sub[8]])))
        ref[aid(alpha)] = d
    # headline prediction table
    ref["prediction"] = {
        "interior_vs_alpha_t3": {aid(a): ref[aid(a)]["6"]["interior"]
                                 for a in ALPHAS},
        "boundary_vs_alpha_t3": {aid(a): ref[aid(a)]["6"]["boundary"]
                                 for a in ALPHAS},
        "claim": "interior monotone-suppressed to near zero; boundary pinned",
    }
    return ref


PREREG = """# Pre-registration -- Round 2 (Arm N: MNF nullification sweep)

Written and verified classically BEFORE any hardware run. Builds on the
round-1 reproduction; submit on the SAME ring after the round-1 witness
passes (circuits are depth- and structure-identical to round 1, verified).

## Hypothesis (MNF, formalized)
The kinetic Hamiltonian's P1 hopping channel (coupling 1/2sqrt2) is the
sole interior string-fission mechanism. The nullification operator N
(NullopMathGuide guide 0, Def 2.1: Hermitian idempotent projector) applied
to the control-pair |1><1| subspace removes it; the alpha-parameterized
operator (guide 1, Def 2.1) scales it by (1-alpha). N + R = id, R = P1
channel carries hadronization.

## Pre-registered prediction (from the exact engine, in reference.json)
Interior charge signal D = mean(D_6, D_7), string vs vacuum, theta = paper
basin, at t=3:
  alpha=0.00 -> +0.591   (full physics)
  alpha=0.25 -> +0.450
  alpha=0.50 -> +0.284
  alpha=0.75 -> +0.131
  alpha=1.00 -> +0.025   (hard nullification, 96% suppressed)
Boundary D = mean(D_5, D_8) stays ~0.95-0.97 for ALL alpha.

## Primary test
1. Monotonicity: readout-corrected interior D(alpha) decreases monotonically
   in alpha at t=3 (and t=2), each point within 3 sigma of its own exact
   reference (bootstrap errors, 200 resamples, same pipeline as round 1).
2. Selectivity (the discriminating control): boundary D stays pinned while
   interior collapses. A flat depolarizing channel suppresses BOTH equally;
   the interior-only collapse with pinned boundaries is the physics
   signature noise cannot mimic. Report the ratio
   (interior drop)/(boundary drop) -- predicted >> 1.
3. Effect size: interior drop alpha=0 -> alpha=1 predicted 0.57, vs ~0.01
   noise floor at 8000 shots -> target ~50 sigma separation.

## Pass criteria
- PASS if interior D(alpha) is monotone decreasing within errors AND the
  alpha=1 interior is consistent with 0 (|D| < 3 sigma) AND boundary D at
  alpha=1 remains > 0.7. Partial/ambiguous otherwise; report, don't claim.
- Depth/CX identical across alpha is pre-verified, so a positive result
  CANNOT be a depth artifact.

## Out of scope for round 2
Any absolute mass/GeV number; the 2025 bitstring-era "1.5-2.5 GeV" claim
is NOT imported. This measures a dimensionless suppression curve only.
alpha extrapolation to 100+ qubits (round 3). Nothing here depends on the
retired mean-bitstring extraction.

## Budget
30 circuits x 8000 shots ~ 1.5 min QPU, same ring/witness as round 1.
"""

README = """# Arm N (round 2) -- how to run

PREREQ: round-1 witness has PASSED on your chosen ring (manifest_verified
.json exists). Arm N reuses that exact ring and manifest -- no new witness
needed, because every Arm-N circuit has identical qubits/depth/CX to a
round-1 physics circuit (only one rotation angle differs).

    # same session.json / manifest from round 1 must be present
    python run_on_ibm.py submit-armN        # ~1.5 min QPU, 30 circuits
    python run_on_ibm.py fetch --job armN
    python run_on_ibm.py analyze-armN

analyze-armN prints the interior-vs-alpha suppression curve against the
pre-registered exact values, the boundary-pinning check, and the
selectivity ratio, and writes results_armN.json.

Offline rehearsal (no QPU): python run_on_ibm.py armN --synthetic

Send back: session.json, manifest_verified.json, armN_counts.json,
results_armN.json.
"""


def main():
    os.makedirs("bundle_armN/qasm", exist_ok=True)
    circs = build_all()
    for name, qc in circs.items():
        with open(f"bundle_armN/qasm/{name}.qasm", "w") as f:
            f.write(qasm3_dumps(qc))
    json.dump(exact_reference(), open("bundle_armN/reference_armN.json", "w"),
              indent=1)
    json.dump(dict(job_N=JOB_N, shots=SHOTS, alphas=list(ALPHAS),
                   steps=list(STEPS)),
              open("bundle_armN/inventory_armN.json", "w"), indent=1)
    open("bundle_armN/PREREGISTRATION_armN.md", "w").write(PREREG)
    open("bundle_armN/README_armN.md", "w").write(README)
    print(f"Arm N bundle: {len(circs)} circuits, job_N={len(JOB_N)}")


if __name__ == "__main__":
    main()
