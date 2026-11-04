# How to run round 1 (Joey's checklist)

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
