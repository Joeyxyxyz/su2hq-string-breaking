# How to run round 1 (Joey's checklist, Ubuntu)

Run everything from the repository root. No sudo and no system pip: Ubuntu's
python3 has no pip/ensurepip, so the project uses its own venv.

## 0. One-time setup (your machine)
    ./run.sh --setup-only
creates .venv from env/requirements.lock.txt (every wheel hash-pinned).
Below, PY means the venv's interpreter:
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
save-account pins that CRN in hardware_run/session.json. You can also pin
it per session:
    $PY -I code/run_on_ibm.py rings --backend ibm_marrakesh --instance "crn:..."

Before any submission the runner prints the backend, ring, pinned and active
instance and the instance's plan, then waits for you to type yes. It refuses
if no CRN is pinned in session.json, if the service would use a different
instance, if the plan reads as anything but the Open Plan, or if the plan
cannot be read. Never pass --allow-paid-plan; pass --allow-unverified-plan
only after checking on quantum.cloud.ibm.com that the instance is the Open
Plan. There is no flag that skips the typed yes.

State (session.json, counts, manifest, results, the submitted ISA circuits)
goes to hardware_run/ (override with --workdir).

## 1. Pick the ring (no QPU time used)
    $PY -I code/run_on_ibm.py rings --backend ibm_marrakesh
Prints the 5 best 12-qubit heavy-hex loops by current calibration (rings
with any qubit at readout error >= 5% are ranked last, since the witness
requires < 5%) and saves the winner to session.json. Override anytime with
    $PY -I code/run_on_ibm.py rings --backend ibm_marrakesh --ring q0,q1,...,q11
(the ring must be a coupled 12-cycle; anything else is refused).

## 2. Witness + calibration job
    $PY -I code/run_on_ibm.py submit-witness
Wait for the job (queue time doesn't burn QPU minutes), then:
    $PY -I code/run_on_ibm.py fetch --job witness
    $PY -I code/run_on_ibm.py validate
If validate prints PASS, the manifest is verified and physics is unlocked.
It checks both the bit order (per-link marginals) and the pre-registered
criterion (every walk_k modal outcome is link k alone; per-link readout
error < 5%). If it FAILS, keep witness_counts.json and witness_report.json
and do not proceed. After this job, session.json records its usage
(job.usage()); compare it with the estimate below before going on.

## 3. Physics job
    $PY -I code/run_on_ibm.py submit-physics
    $PY -I code/run_on_ibm.py fetch --job physics
    $PY -I code/run_on_ibm.py analyze
analyze prints and stores (results.json, block "preregistered") the
PREREGISTRATION.md verdicts, raw and rescaled shown apart, and labels the
two scrambled-control terms the pre-registration leaves undefined.

QPU time: IBM's quick formula, usage ~ 2 s + 0.00035 s x (circuits x shots)
per job, gives about 17 s for the witness job (42,000 executions) and about
75 s for the physics job (208,000). IBM states the formula for jobs without
advanced error mitigation; this runner enables twirling and dynamical
decoupling, so check the witness job's recorded usage. The Open Plan allows
10 minutes per rolling 28-day window.

## 4. Keep the evidentiary chain
Everything is in hardware_run/: session.json (ring, jobs, usage),
witness_counts.json, witness_report.json, manifest_verified.json,
physics_counts.json, results.json, and isa_qasm_witness/ and
isa_qasm_physics/ (the exact circuits submitted). Hash them
(sha256sum into hardware_run/SHA256SUMS) and commit them; whom to share
them with is your decision.

## Offline dress rehearsals (no account needed)
    $PY -I code/run_on_ibm.py all --synthetic --workdir runs/synthetic
Runs the entire flow with simulated counts (readout noise + depth-dependent
global depolarizing). Note: ODR-lite inverts exactly this noise model, so the
rescaled columns agree by construction here.
    $PY -I code/run_on_ibm.py all --fake FakeMarrakesh --workdir runs/fake
Runs the real submission path (ring finder, transpiler, SamplerV2 options)
in qiskit-ibm-runtime local mode on the FakeMarrakesh calibration snapshot,
simulated with qiskit-aer (density matrix, about 80 minutes on 8 cores).
Local mode ignores twirling and dynamical decoupling.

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
- Manual fallback if the runtime API changes (untested): after rings,
      $PY -I code/run_on_ibm.py export-isa
  writes the transpiled circuits of both jobs to hardware_run/isa_qasm_witness/
  and isa_qasm_physics/ (physical qubits; the shipped qasm/ files use virtual
  qubits and a custom rzz gate and cannot run on hardware as they are). Run them
  with 2000 shots for all_zeros and walk_k and 8000 for everything else, merge
  the counts into witness_counts.json and physics_counts.json (each one dict
  keyed by circuit name), then validate and analyze, which read only those
  two files. Run the physics circuits only after validate prints PASS.
