# Arm N (round 2) -- how to run it with this working copy

Read REPORT_armN.md and the Arm N items of DECISIONS.md first. In short:
  - theta = (0.116298, 0.248276) is round 1's arm A, not the paper's
    basin, and Arm N measures without U-dagger, as round 1 does.
  - The prediction table in PREREGISTRATION_armN.md (0.591 ... 0.025) is
    continuous-time evolution. The circuits are Trotterized (dt = 0.5): a
    perfect device gives reference_armN.json, 0.642 ... 0.028 at t = 3.
  - As written, the pass rule fails on a perfect device: at 8000 shots
    the alpha = 1 interior (0.028) is 9.4 to 10.9 sigma from 0 with errors
    that keep the D6/D7 correlation (12.7 to 13.8 with the pre-registered
    ones). It can pass only a device that misses that value.
    PREREGISTRATION_armN_AMENDMENT_1.md is a draft correction. It counts
    only if you adopt it before any Arm N data exist.
  - H(alpha) is fixed in the circuits and computed exactly here, so no
    hardware result bears on the MNF hypothesis. A run measures how
    faithfully the device executes these circuits.

## Prerequisite
A witness job, round 1's or a new attempt's, has passed validate in the same
--workdir (manifest_verified.json is there). Arm N runs on that ring and
backend and is readout-corrected with that job's cal_0 and cal_1, so submit
it soon after the witness job; results_armN.json records how long after.
README_RUN.md step 0 applies unchanged: the pinned CRN, the Open-plan check
and the yes typed at a terminal guard this job too.

## Run
    PY=.venv/bin/python
    $PY -I code/run_on_ibm.py submit-armN
    $PY -I code/run_on_ibm.py fetch --job armN
    $PY -I code/run_on_ibm.py analyze-armN
submit-armN refuses where submit-physics does (no verified manifest, a
witness job from another ring or backend, a manifest that is not from this
session's own witness job). It also refuses a second Arm N job once
session.json records one, and any circuit whose OpenQASM 3 export differs
from the bundle as received. If it stops with an error or Ctrl-C after you
typed yes, the job may still have reached IBM: it then refuses to submit
again until you have looked in your account's job list, and its message
says how (resolve-pending --job armN --id <the job's id>, or --none).
Run one runner command at a time in the --workdir. If IBM ends the Arm N
job without results, fetch records that; a new attempt goes in a new
--workdir, which first needs rings with the recorded --backend and --ring,
then submit-witness, fetch --job witness and validate. If fetch stops with
NOT FETCHED (the connection dropped, or the job has not run yet), nothing
was recorded: run it again.

analyze-armN writes results_armN.json: the pre-registered verdicts,
evaluated as written; armN.py's own rule, without the ODR-lite it applies
when physics_counts.json is in the folder; the selectivity ratio and its
inverse with bootstrap intervals; the age of the readout calibration; and
the statistics of the draft amendment. It never applies ODR-lite.

QPU time by IBM's quick formula (README_RUN.md, step 3): about 86 s for
the 30 circuits x 8000 shots, after the witness job's 17 s.

## Offline rehearsals (no account needed)
    $PY -I code/run_on_ibm.py all-armN --synthetic --workdir runs/synthetic_armN
    $PY -I code/run_on_ibm.py all-armN --fake FakeMarrakesh --workdir runs/fake_armN
The second runs the real submission path on the FakeMarrakesh calibration
snapshot (density matrix, local mode), witness job included.

## Keep
In the --workdir: session.json (job_armN with its id, ring, backend,
instance and the sha256 of each ISA file sent), armN_counts.json,
results_armN.json and isa_qasm_armN/, with the witness files the analysis
reads (witness_counts.json, manifest_verified.json). Hash and commit them
as in README_RUN.md step 4.
