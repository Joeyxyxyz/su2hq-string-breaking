# Round 1b on IBM hardware: checklist

Written by code/paper_protocol.py; run.sh writes it again, so change that file, not this one.
Run every command from the repository root, in your own terminal. Each submission prints what it
is about to spend and waits for you to type yes; nothing here runs on IBM without that.
bundle/README_RUN.md, step 0, explains the account, the checks the runner makes before the
prompt, and what to do after an interrupted submission; all of it applies here.

  - Circuits: the witness job is round 1's (15 circuits). The round 1b job has the 26 circuits of
    inventory.json, job_P: string, vacuum and their reference circuits at n = 2, 4, 6, 8, 10, 12
    Trotter steps (t = 1 to 6), with cal_0 and cal_1. They are pinned by
    sha256 in code/paper_protocol.py; the hash of their listing (circuits_sha256) is
    bbad6262f68d2521e7cc06f0020339f92b7201a882ed006efd776e48ff168e05.
  - Angles: theta = (0.1786877611, 0.1058949898), the paper's SC2-VQE optimum at 12
    sites.
  - Shots: in the witness job, 2000 for all_zeros and walk_k and 8000 for cal_0 and
    cal_1; in the round 1b job, 16000 for each of its 24 circuits and 16000 for its cal_0 and
    cal_1. That is 42,000 executions in the witness job and 416,000 in the round 1b job.
  - QPU time by IBM's quick formula (2 s + 0.35 ms per execution, per job): about 17 s and
    148 s. IBM states it for jobs without twirling and dynamical decoupling, which the
    runner enables, so compare it with the witness job's recorded usage. The Open Plan allows
    10 minutes per rolling 28-day window (DECISIONS.md items 9 and 26).

PY below is the venv's interpreter; set it in every new terminal:

    PY=.venv/bin/python
    WD=hardware_run/round1b

WD is this attempt's folder, below hardware_run/: the runner refuses a real round-1b job anywhere
else. A new attempt gets a new one (hardware_run/round1b_2, ...).

## 0. Before any data
- [ ] Read preregistration/PREREGISTRATION_round1b.md and DECISIONS.md items 25 to 28. Any change
      to the pre-registration other than its status line and the backend's name needs
      ./run.sh --with-asis-noise again before you adopt, since ./verify.sh compares the file with
      the copy the run checked; a change of the rule or the shots needs the code changed first.
- [ ] Before you adopt, check on quantum.cloud.ibm.com that your Open-plan instance can use the
      backend the parameter block names (ibm_marrakesh as drafted; REPORT.md open question 5): a
      change after adoption is a deviation.
- [ ] Adopt the pre-registration. On its third line, replace `Status: DRAFT` with
      `Status: ADOPTED <YYYY-MM-DD> by <your name>`, with today's date (on this computer or in UTC)
      and a name without < or >. If you use another backend, change the backend line of its
      parameter block too, and use that backend wherever this checklist names ibm_marrakesh.
      Then commit it:

          git add preregistration/PREREGISTRATION_round1b.md
          git commit -m "Adopt the round 1b pre-registration"
          git status

      git status must then show no changed file. submit-round1b refuses a real submission until
      the file says ADOPTED on its third line, is committed in this repository exactly as it is,
      names the backend you use, and carries this runner's parameters and circuits hash; until every
      module code/*.py, the exact reference and the paper's tables are committed unchanged; until
      the software is the pinned one (run from .venv); and in any folder but hardware_run/ or one
      below it. The job record keeps the file's sha256 and commit, and the hashes of the code.
- [ ] Keep ./verify.sh passing: run ./checksums.sh and commit CHECKSUMS.sha256 on its own.
- [ ] Check the gate before any QPU time is used (it submits nothing and contacts nothing):

          $PY -I code/run_on_ibm.py check-round1b --backend ibm_marrakesh --workdir $WD

      Use the backend the pre-registration names. It must print READY; otherwise it lists what
      would stop the submission, a folder outside hardware_run/ included.
- [ ] Optional: deposit the adopted file somewhere public (Zenodo, OSF) before submitting, for a
      timestamp that does not depend on this computer.

## 1. Account (once)
- [ ] `$PY -I code/run_on_ibm.py save-account --workdir $WD`
      Type the API key at the hidden prompt, then the CRN of your Open-plan instance.

## 2. Ring (no QPU time)
- [ ] `$PY -I code/run_on_ibm.py rings --backend ibm_marrakesh --workdir $WD`
      Use the backend that the pre-registration names. It prints each ring's worst readout error:
      the first ring's must be below 0.05. Keep the ring it chooses; a ring chosen by hand
      (--ring) is a deviation from the pre-registration, and the analysis labels it so.
- [ ] `$PY -I code/run_on_ibm.py export-isa --job round1b --workdir $WD`
      No QPU time: it first runs submit-round1b's gate again, now with this folder and the backend
      rings used, which must be the one the pre-registration names. Then it transpiles the round-1b
      job for this ring, and refuses if a circuit differs from its pin or has another two-qubit
      depth or count than expected. All of this comes before the witness job uses any QPU time.

## 3. Witness job
- [ ] `$PY -I code/run_on_ibm.py submit-witness --workdir $WD`
      Before typing yes, check: the backend the pre-registration names, which step 2 used, and
      the ring of step 2; pinned = active = backend instance; plan Open; 15 circuits, 42000 shots.
      If the plan reads unknown, check on
      quantum.cloud.ibm.com that the instance is the Open Plan, and run the command again with
      --allow-unverified-plan.
- [ ] `$PY -I code/run_on_ibm.py fetch --job witness --workdir $WD`
      It waits for the job (on the Open Plan, possibly hours) and records its usage. If it stops
      with NOT FETCHED, nothing was recorded: run it again.
- [ ] `$PY -I code/run_on_ibm.py validate --workdir $WD`
      It must print WITNESS PASS. If it prints FAIL, stop: keep the folder, and do not submit
      round 1b.

## 4. Round 1b job
- [ ] `$PY -I code/run_on_ibm.py submit-round1b --workdir $WD`
      Check: 26 circuits, 416000 shots, max 2Q depth 212, the same backend and ring.
- [ ] `$PY -I code/run_on_ibm.py fetch --job round1b --workdir $WD`
- [ ] `$PY -I code/run_on_ibm.py analyze-round1b --workdir $WD`
      It prints the verdict and writes results_round1b.json. The verdict is the pre-registered
      one only if the pre-registration was adopted when the job was submitted, neither it, the
      runner's parameters nor the analysis code has changed since, the ring is the one rings
      chose, and no round-1b job sent before it is left that is not recorded as ended without
      results. results_round1b.json says which (changed_since_submission, deviations), and names
      the commit to check out if something changed.

## If something goes wrong
  - A submission stopped by an error or Ctrl-C after you typed yes may still have reached IBM.
    The runner then refuses that job and says where to look; afterwards run
    `$PY -I code/run_on_ibm.py resolve-pending --job round1b --id <the job's id> --workdir $WD`
    (or `--none` if your job list shows no such job). If fetch then refuses the results as not
    this job's, the id was wrong: run resolve-pending again with the right one. The same holds for
    --job witness.
  - fetch records a job only once IBM reads it as ended. If it stops with NOT FETCHED (the
    connection dropped, or the job has not run yet), nothing is recorded: run it again. A job that
    IBM reads as failed or cancelled is recorded as ended without results. A new attempt then goes
    in a new folder below hardware_run/: run save-account there (or pass --instance "crn:..." with
    its first command), then go on from step 2 and let rings choose the ring. Only the first
    round-1b job sent can count as the pre-registered one: analyze-round1b labels a round-1b job a
    deviation if another one sent before it, under any pre-registration, is not recorded as ended
    without results. So before a new attempt, run fetch in the old folder until it has recorded
    the job as ended.
  - A recorded usage of 0 may mean that IBM has not finished counting: fetch again later.

## Keep
$WD holds the evidence: session.json (each job's id, ring, backend, instance, the sha256 of every
ISA circuit sent, and for round 1b the pre-registration's sha256 and commit), witness_counts.json,
witness_report.json, manifest_verified.json, round1b_counts.json, results_round1b.json, and
isa_qasm_witness/ and isa_qasm_round1b/. session.json names your instance's CRN; decide whether to
publish it (DECISIONS.md item 13). Hash and commit the folder as in bundle/README_RUN.md, step 4.
Do that, with results_round1b.json, before you edit the pre-registration for another attempt: an
analysis after the edit labels this job NOT as pre-registered too, and analysing it again needs the
commit its job record names. Nothing here pushes or uploads anything.

## Offline rehearsals (no account needed)
    $PY -I code/run_on_ibm.py all-round1b --synthetic --workdir runs/synthetic_round1b
    $PY -I code/run_on_ibm.py all-round1b --fake FakeMarrakesh --workdir runs/fake_round1b
The second runs the real submission path on the FakeMarrakesh calibration snapshot, witness job
included (density matrix, local mode, about an hour on 8 cores). Local mode ignores twirling and
dynamical decoupling. Neither needs the pre-registration adopted; their results say they are
rehearsals, and do not depend on what hardware_run/ holds.
