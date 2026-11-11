# How to run round 1 (Joey's checklist, Ubuntu)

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
