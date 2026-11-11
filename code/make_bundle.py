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

Usage (refined 2026-11-04): python -I code/make_bundle.py [--out DIR]   (default <repo>/bundle)
The circuits, reference.json and PREREGISTRATION.md are byte-identical to the round-1
bundle as received; README_RUN.md is the Ubuntu version of the checklist (CHANGES.md).
"""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:          # sibling imports also work under `python -I`
    sys.path.insert(0, str(HERE))

from qiskit import QuantumCircuit  # noqa: E402
from qiskit.quantum_info import Statevector  # noqa: E402
from qiskit.qasm3 import dumps as qasm3_dumps  # noqa: E402

from fast_engine import Engine  # noqa: E402
from circuits_v2 import (build_physics, build_mirror, build_scrambled,  # noqa: E402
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

README = """# How to run round 1 (Joey's checklist, Ubuntu)

Run everything from the repository root. No sudo and no system pip: Ubuntu's
python3 has no pip/ensurepip, so the project uses its own venv.

## 0. One-time setup (your machine)
    ./run.sh --setup-only
creates .venv from env/requirements.lock.txt (every wheel hash-pinned).
Below, PY means the venv's interpreter. Set it again in every new terminal:
    PY=.venv/bin/python

Save the account. You type the key yourself at a hidden prompt; it never
goes into a chat, a command line, shell history or this repository.
qiskit-ibm-runtime stores it in plain text in ~/.qiskit/qiskit-ibm.json,
which save-account makes owner-only (0600); when you are finished, delete
that file or revoke the key.
    $PY -I code/run_on_ibm.py save-account
It asks for two strings from https://quantum.cloud.ibm.com :
  - your IBM Cloud API key (Home -> create/manage API key)
  - the CRN of your OPEN-plan instance (Instances -> copy icon on its
    row). Do NOT use a pay-as-you-go instance's CRN.
These menu paths are the bundle's own, as received. This working copy did
not check them, and IBM may have moved them.
save-account pins that CRN in hardware_run/session.json. You can also pin
it per session, before step 1 (--instance takes the CRN; a name is refused):
    $PY -I code/run_on_ibm.py rings --backend ibm_marrakesh --instance "crn:..."

Before any submission the runner prints the backend, ring, pinned and active
instance, the backend's own instance and the instance's plan, then waits for
you to type yes. It refuses in these cases:
  - No CRN is pinned in session.json.
  - The service's active instance is not the pinned CRN, or cannot be read.
  - The backend's own instance, where qiskit-ibm-runtime sends the job, is
    not the pinned CRN, or is not reported.
  - The plan cannot be read: there is none, or it is "unknown", which
    qiskit-ibm-runtime 0.51 reports when its catalog lookup fails.
    --allow-unverified-plan lifts this refusal. Pass it only after checking
    on quantum.cloud.ibm.com that the instance is the Open Plan.
  - The plan is not Open, or the pricing is known and not free.
    --allow-paid-plan lifts this refusal. Never pass it.
  - Standard input is not a terminal: the yes must come from a terminal, not
    a pipe.
Neither flag lifts the other's refusal. There is no flag that skips the
typed yes.

State (session.json, counts, manifest, results, the submitted ISA circuits)
goes to hardware_run/ (override with --workdir). A second submission of a
job that session.json already records is refused. A new attempt goes into a
new --workdir below hardware_run/, for example hardware_run/attempt_2. That
keeps the evidence of the first, and rehearsals are refused there too. Do
not put it under runs/: git ignores that folder, so step 4 could not commit
it. Pass that --workdir to every command of the attempt, and pin the CRN
there with --instance.

If a submission stops with an error or Ctrl-C after you typed yes, the job
may still have reached IBM. session.json then keeps a marker
(job_witness_pending, for example), and the runner refuses that job until
you have looked in your account's job list on quantum.cloud.ibm.com for a
job started at the time its message gives (in UTC and in this computer's
local time). If the job is there, record it and then fetch it:
    $PY -I code/run_on_ibm.py resolve-pending --job witness --id <its id>
If it is not, drop the marker with --none in place of --id, and submit
again. Run one runner command at a time in a --workdir. If IBM ends a job
without results (cancelled, an error, a time limit), fetch records its
status and error; a new attempt then goes into a new --workdir, as above.
If fetch stops with NOT FETCHED instead (the connection dropped, or the job
has not run yet), nothing was recorded: run it again.

## 1. Pick the ring (no QPU time used)
    $PY -I code/run_on_ibm.py rings --backend ibm_marrakesh
Prints the 5 best 12-qubit heavy-hex loops by current calibration (rings
with any qubit at readout error >= 5% are ranked last, since the witness
requires < 5%) and saves the winner to session.json. To choose another
ring, do it before submit-witness:
    $PY -I code/run_on_ibm.py rings --backend ibm_marrakesh --ring q0,q1,...,q11
rings checks that ring against the backend's coupling map at once and
refuses anything but a coupled 12-cycle. Neither the ring nor the backend
can change after the witness job: rings then refuses, and validate and
submit-physics refuse a witness job from another ring or backend. A new
ring or backend needs a new witness job, fetch and validate, in a new
--workdir (step 0).

## 2. Witness + calibration job
    $PY -I code/run_on_ibm.py submit-witness
The bundle as received says queue time uses no QPU minutes. This working
copy did not check that. Wait for the job, then:
    $PY -I code/run_on_ibm.py fetch --job witness
    $PY -I code/run_on_ibm.py validate
If validate prints PASS, the manifest is verified and physics is unlocked.
It checks both the bit order (per-link marginals) and the pre-registered
criterion (every walk_k modal outcome is link k alone; per-link readout
error < 5%). It also requires the modal outcome of all_zeros to be all
zeros, which the pre-registration does not state. If it FAILS, keep
witness_counts.json and witness_report.json and do not proceed. After this
job, session.json records its usage (job.usage()). If it reads 0, fetch says
that IBM may not have finished counting: run fetch --job witness again in a
few minutes. Compare the usage with the estimate below before going on.

## 3. Physics job
    $PY -I code/run_on_ibm.py submit-physics
Wait for the job, then:
    $PY -I code/run_on_ibm.py fetch --job physics
    $PY -I code/run_on_ibm.py analyze
analyze prints and stores (results.json, block "preregistered") the
PREREGISTRATION.md verdicts, raw and rescaled shown apart, and labels the
two scrambled-control terms the pre-registration leaves undefined. As after
the witness job, a recorded usage of 0 may mean that IBM has not finished
counting: run fetch --job physics again in a few minutes.

QPU time: IBM's quick formula, usage ~ 2 s + 0.00035 s x (circuits x shots)
per job, gives about 17 s for the witness job (42,000 executions) and about
75 s for the physics job (208,000). IBM states the formula for jobs without
advanced error mitigation; this runner enables twirling and dynamical
decoupling, so check the witness job's recorded usage. The Open Plan allows
10 minutes per rolling 28-day window. The formula, its caveat and the
allowance are from IBM's guides "Estimate job run time" and "Max execution
time", as read on 2026-11-04. They are not saved here; the URLs are in
notes/research-2026-11-04/code_audit.md. Check them again before running.

## 4. Keep the evidentiary chain
Everything is in hardware_run/: session.json (the ring, and for each job its
id, ring, backend, instance, usage and the sha256 of every ISA file sent),
witness_counts.json, witness_report.json, manifest_verified.json,
physics_counts.json, results.json, and isa_qasm_witness/ and
isa_qasm_physics/ (the exact circuits submitted). session.json also holds
your instance's CRN, pinned and recorded with each job, which identifies
your IBM Cloud account and instance. Decide whether to publish it before
you hash the folder (DECISIONS.md item 13). To hash every file in
hardware_run/, from the repository root:
    (cd hardware_run && find . -type f ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS)
Then commit them; whom to share them with is your decision. Do the same for
the folder of any new attempt. Then run ./checksums.sh and commit
CHECKSUMS.sha256 on its own; otherwise ./verify.sh step 1 fails.

## Offline dress rehearsals (no account needed)
    $PY -I code/run_on_ibm.py all --synthetic --workdir runs/synthetic
Runs the entire flow with simulated counts (readout noise + depth-dependent
global depolarizing). Note: ODR-lite inverts exactly this noise model, so the
rescaled columns agree by construction here.
    $PY -I code/run_on_ibm.py all --fake FakeMarrakesh --workdir runs/fake
Runs the real submission path (ring finder, transpiler, SamplerV2 options)
in qiskit-ibm-runtime local mode on the FakeMarrakesh calibration snapshot,
simulated with qiskit-aer (density matrix, about 55 minutes on 8 cores).
Local mode ignores twirling and dynamical decoupling. As on hardware, each
job is submitted once per folder: to run a rehearsal again, delete its
folder first or pass a new --workdir.

## Notes
- All circuits are ring-native and pre-scheduled; the runner transpiles at
  optimization_level=1 with a 1:1 layout onto the chosen physical ring and
  refuses any circuit whose 2Q depth or count changed. Do not raise the
  optimization level (higher levels re-synthesize two-qubit blocks).
- 2Q depths: t=1..5 -> 44/76/108/140/172; mirror at t=5 -> 344 (expected
  to decay; that's its job). The paper's accurate results up to CNOT depth
  204 (t ~ 6, ibm_torino) were obtained with U-dagger before measurement,
  same-depth ODR, layout randomisation and 640,000 shots per time slice;
  they are not headroom for this protocol (REPORT.md section 2).
- Manual fallback if the SamplerV2 submission fails (untested). A failure
  after your yes leaves a pending marker (step 0): first look for the job in
  your job list, and run circuits by hand only if there is none. After rings,
      $PY -I code/run_on_ibm.py export-isa
  writes the transpiled circuits of both jobs to hardware_run/isa_qasm_witness/
  and isa_qasm_physics/ (physical qubits; the shipped qasm/ files use virtual
  qubits and a custom rzz gate and cannot run on hardware as they are). It
  needs the saved account and the network, like rings, because it transpiles
  against the live backend. So it does not help when the service cannot be
  reached. It never rewrites the folder of a job that session.json records:
  if the witness job went through, isa_qasm_witness/ keeps the circuits that
  ran. Circuits you run by hand are not recorded in session.json: keep your
  own record of each job's id, backend and ring. Run the exported circuits
  with 2000 shots for all_zeros and walk_k and 8000 for everything else,
  merge the counts into witness_counts.json and physics_counts.json (each
  one dict keyed by circuit name), then validate and analyze. They take the
  counts only from those two files; analyze also reads
  manifest_verified.json, which validate writes, and bundle/reference.json.
  Run the physics circuits only after validate prints PASS. Once the witness
  circuits have run, do not run rings or export-isa again in this --workdir:
  with no job recorded, rings refuses another ring or backend only once
  witness_counts.json is there. A witness run this way records no job id, so
  submit-physics then refuses (R2): run the physics circuits by hand as
  well.
"""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "bundle"))
    out = Path(ap.parse_args(argv).out)
    (out / "qasm").mkdir(parents=True, exist_ok=True)
    circs = build_all()
    for name, qc in circs.items():
        with open(out / "qasm" / f"{name}.qasm", "w") as f:
            f.write(qasm3_dumps(qc))
    ref = exact_reference()
    with open(out / "reference.json", "w") as f:
        json.dump(ref, f, indent=1)
    with open(out / "PREREGISTRATION.md", "w") as f:
        f.write(PREREG)
    with open(out / "README_RUN.md", "w") as f:
        f.write(README)
    with open(out / "inventory.json", "w") as f:
        json.dump(dict(job_W=JOB_W, job_P=JOB_P, shots=SHOTS), f, indent=1)
    print(f"bundle written to {out}: {len(circs)} circuits, "
          f"job_W={len(JOB_W)}, job_P={len(JOB_P)}")


if __name__ == "__main__":
    main()
