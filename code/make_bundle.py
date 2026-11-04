"""
make_bundle.py -- generate the round-1 hardware bundle.

Produces bundle/ :
  reference.json        exact classical predictions (both theta arms,
                        scrambled control, mirror ideals, run metadata)
  qasm/*.qasm           OpenQASM 3 export of every circuit (inspectable)
  PREREGISTRATION.md    claims + pass criteria, written before any run
  README_RUN.md         Joey's step-by-step instructions

Circuit inventory (round 1, 12 qubits, g=2, m=1, dt=0.5, string={6,7,8}):
  witness  : all_zeros, walk_0..walk_11                      (13 x 2000 shots)
  cal      : cal_0, cal_1                                    ( 2 x 8000)
  physics  : {A,B}_{str,vac}_n{2,4,6,8,10}                   (20 x 8000)
  mirror   : A_mirror_n{2,4,6,8,10}  (echo of the string circuit) (5 x 8000)
  control  : scram_n10 (depth-matched random angles)         ( 1 x 8000)
Arms: A = paper basin theta=(0.116298, 0.248276)  [reproduction arm]
      B = high-fidelity basin theta=(0.178684, 0.105872)  [improvement arm]
"""

import json
import os
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit.qasm3 import dumps as qasm3_dumps

from fast_engine import Engine
from circuits_v2 import (build_physics, build_mirror, build_scrambled,
                         witness_circuits, readout_cal_circuits)

N, G, M, DT = 12, 2.0, 1.0, 0.5
FLIP = (6, 7, 8)
STEPS = (2, 4, 6, 8, 10)
ARMS = {"A": (0.116298, 0.248276), "B": (0.178684, 0.105872)}
SHOTS = {"witness": 2000, "cal": 8000, "physics": 8000}


def build_all():
    """name -> QuantumCircuit, in fixed submission order per job."""
    circs = {}
    circs.update(witness_circuits(N))                    # job W part 1
    circs.update(readout_cal_circuits(N))                # job W part 2
    for arm, th in ARMS.items():                         # job P
        th = np.array(th)
        for n in STEPS:
            circs[f"{arm}_str_n{n}"] = build_physics(
                N, th, FLIP, n, DT, G, M)
            circs[f"{arm}_vac_n{n}"] = build_physics(
                N, th, (), n, DT, G, M)
    thA = np.array(ARMS["A"])
    for n in STEPS:
        circs[f"A_mirror_n{n}"] = build_mirror(N, thA, FLIP, n, DT, G, M)
    circs["scram_n10"] = build_scrambled(N, 10, DT, seed=1234)
    return circs


JOB_W = (["all_zeros"] + [f"walk_{k}" for k in range(N)] + ["cal_0", "cal_1"])
JOB_P = ([f"{a}_{s}_n{n}" for a in ARMS for s in ("str", "vac")
          for n in STEPS] + [f"A_mirror_n{n}" for n in STEPS] + ["scram_n10"])


def exact_reference():
    ref = {"meta": dict(N=N, g=G, m=M, dt=DT, flip=list(FLIP),
                        steps=list(STEPS), arms=ARMS,
                        conventions=dict(ansatz_par=0, kin_par=1),
                        paper="PRD 111, 054501 / arXiv:2411.05915")}
    for arm, th in ARMS.items():
        eng = Engine(N, G, M, ansatz_par=0, kin_par=1)
        th = np.array(th)
        d = {}
        ps = eng.apply_ansatz(eng.basis_state(FLIP), th)
        pv = eng.apply_ansatz(eng.basis_state(()), th)
        done = 0
        for n in STEPS:
            for _ in range(n - done):
                ps = eng.trotter_step(ps, DT)
                pv = eng.trotter_step(pv, DT)
            done = n
            cs, cv = eng.charge_profile(ps), eng.charge_profile(pv)
            d[str(n)] = dict(string=list(np.round(cs, 6)),
                             vacuum=list(np.round(cv, 6)),
                             subtracted=list(np.round(cs - cv, 6)))
        ref[f"arm_{arm}"] = d
    # scrambled control: its own exact profile is the reference
    sc = build_scrambled(N, 10, DT, seed=1234)
    sc_nom = sc.remove_final_measurements(inplace=False)
    sv = Statevector.from_int(0, 2 ** N).evolve(sc_nom)
    probs = np.abs(sv.data) ** 2
    idx = np.arange(1 << N)
    prof = [float(probs[((idx >> x) & 1) != ((idx >> ((x + 1) % N)) & 1)].sum())
            for x in range(N)]
    ref["scrambled_n10"] = dict(profile=list(np.round(prof, 6)))
    # mirror ideal: the echo inverts the X-prep too -> returns to |0...0>
    ref["mirror_ideal"] = dict(state_bits={str(l): 0 for l in range(N)},
                               return_prob=1.0)
    return ref


PREREG = """# Pre-registered analysis -- round 1 (written before any hardware run)

Target: reproduce the 12-qubit string-breaking dynamics of Ciavarella,
PRD 111, 054501 (Tables I-V regime) on an IBM Heron r2 device, and compare
two variational state-preparation points.

## Arms
- Arm A (reproduction): theta = (0.116298, 0.248276) -- the basin consistent
  with the paper's published dynamics and its Fig. 5 fidelity decay.
- Arm B (improvement candidate): theta = (0.178684, 0.105872) -- higher,
  non-decaying average overlap in classical SC2-VQE. Pre-registered
  prediction: Arm B's exact curves (in reference.json) differ from Arm A's;
  hardware must track each arm's OWN exact reference.

## Primary observable
Vacuum-subtracted charge profile D_x(t) = <C_x>_string - <C_x>_vacuum,
C_x = P(bit_x != bit_{x+1}), after per-pair tensored readout correction
from cal_0/cal_1, errors by multinomial bootstrap (200 resamples).

## Controls and gates (in order)
1. Witness suite (R3) passes on-device before physics submission: every
   walk_k modal outcome decodes to link k alone; per-link readout error
   < 5%. Physics decoding is REFUSED without a verified manifest (R2).
2. Mirror circuits A_mirror_n: return probability to the string basis
   state, per depth. No hard threshold; used as the decay calibration and
   for the ODR-lite rescaled columns (divide subtracted profile by
   sqrt(P_return(n)), floored at 0.05).
3. Scrambled control scram_n10: must match ITS OWN exact profile within
   errors and show no Arm-A-like boundary structure. Any "string physics"
   appearing here falsifies the analysis chain.

## Pass criteria (round 1)
- Witness: PASS as defined above, else stop.
- t <= 3 (2Q depth <= 108): raw or rescaled D_x agrees with the arm's exact
  reference within 3 sigma at the boundary sites (x=5,8) and interior
  (x=6,7).
- t = 4,5: report agreement level; decay expected; no pass/fail claimed.
- Scrambled: chi^2/dof vs its exact profile ~ O(1); boundary-structure
  score |D-like contrast| consistent with 0 within 3 sigma.

## Explicitly out of scope for round 1
Pauli-twirled ODR with forward-backward reference (round 2 if needed);
any claim about the nullification operator; any claim beyond 12 qubits.

## Budget
15 x 2000 + 26 x 8000 shots ~ 240k shots, est. 2-3 min QPU on the open
plan (10 min available).
"""

README = """# How to run round 1 (Joey's checklist)

## 0. One-time setup (your machine)  [verified against 2026 docs]
    pip install -U qiskit "qiskit-ibm-runtime>=0.40" numpy

Grab two strings from https://quantum.cloud.ibm.com :
  - your IBM Cloud API key (Home -> create/manage API key)
  - the CRN of your OPEN instance "preContinua3" (Instances -> copy icon
    on its row). Do NOT use the Continum2t (paygo) CRN.

    python - <<'PY'
    from qiskit_ibm_runtime import QiskitRuntimeService
    QiskitRuntimeService.save_account(
        channel="ibm_quantum_platform",
        token="YOUR_IBM_CLOUD_API_KEY",
        instance="crn:...preContinua3-CRN...",
        set_as_default=True, overwrite=True)
    PY

Note: with no instance set, the service auto-discovers and prioritizes
free instances -- but we pin the open CRN explicitly so the paygo
instance can never be touched. You can also pin per-session:
    python run_on_ibm.py rings --backend ibm_marrakesh --instance "crn:..."

## 1. Pick the ring (no QPU time used)
    python run_on_ibm.py rings --backend ibm_marrakesh
Prints the 5 best 12-qubit heavy-hex loops by current calibration and
saves the winner to session.json. Override anytime with
    python run_on_ibm.py rings --backend ibm_marrakesh --ring q0,q1,...,q11

## 2. Witness + calibration job  (~30 s QPU)
    python run_on_ibm.py submit-witness
Wait for the job (queue time doesn't burn QPU minutes), then:
    python run_on_ibm.py fetch --job witness
    python run_on_ibm.py validate
If validate prints PASS, the manifest is verified and physics is unlocked.
If it FAILS, send me witness_counts.json -- do not proceed.

## 3. Physics job  (~2 min QPU)
    python run_on_ibm.py submit-physics
    python run_on_ibm.py fetch --job physics
    python run_on_ibm.py analyze

## 4. Send me
    session.json, manifest_verified.json, witness_counts.json,
    physics_counts.json, results.json
(That's the whole evidentiary chain: ring choice, register proof, raw
counts, analysis.)

## Offline dress rehearsal (no account needed)
    python run_on_ibm.py all --synthetic
Runs the entire flow with simulated counts (readout noise + depth-dependent
depolarizing) so you can see every artifact before touching the QPU.

## Notes
- All circuits are ring-native and pre-scheduled; the runner transpiles at
  optimization_level=1 with a 1:1 layout onto the chosen physical ring.
  Do not raise the optimization level (it would cancel the mirror echo).
- 2Q depths: t=1..5 -> 44/76/108/140/172 (paper demonstrated accuracy to
  ~204 on the same processor family). Mirror at t=5 -> 344 (expected to
  decay; that's its job).
- If the runtime API errors on submission (IBM renames things), the
  fallback is manual: QASM files for every circuit are in qasm/ -- run
  them from the dashboard with 8000 shots, export counts JSON per circuit,
  and name the files as in JOB_W / JOB_P order; validate/analyze work on
  the JSON files alone.
"""


def main():
    os.makedirs("bundle/qasm", exist_ok=True)
    circs = build_all()
    for name, qc in circs.items():
        with open(f"bundle/qasm/{name}.qasm", "w") as f:
            f.write(qasm3_dumps(qc))
    ref = exact_reference()
    with open("bundle/reference.json", "w") as f:
        json.dump(ref, f, indent=1)
    with open("bundle/PREREGISTRATION.md", "w") as f:
        f.write(PREREG)
    with open("bundle/README_RUN.md", "w") as f:
        f.write(README)
    with open("bundle/inventory.json", "w") as f:
        json.dump(dict(job_W=JOB_W, job_P=JOB_P, shots=SHOTS), f, indent=1)
    print(f"bundle written: {len(circs)} circuits, "
          f"job_W={len(JOB_W)}, job_P={len(JOB_P)}")


if __name__ == "__main__":
    main()
