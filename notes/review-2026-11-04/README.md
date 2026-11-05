# Adversarial review of the write-up, 2026-11-04

The write-up was reviewed adversarially in four rounds before it was called done, following the
standard of Joey's earlier deposits. Every reviewer, verifier and critic was a Claude Code agent
working read-only. None is an independent human reviewer.

## Round 1

Before the write-up was called done, it was reviewed adversarially, following the standard of
Joey's earlier deposits. Four separate Claude Code reviewers each read README.md, REPORT.md,
COMPARISON.md, DECISIONS.md, PREREGISTRATION_AMENDMENT_1.md, CHANGES.md and the generated
checklist. Each worked read-only, with one lens:

* **facts:** every number traced to its source;
* **framing:** overclaiming, simulation against hardware, credit;
* **paper:** every statement about the reference paper checked against its TeX source;
* **usability:** a fresh reader following README, run.sh and verify.sh.

A separate verifier for each lens then tried to refute every finding.

| Lens | Findings | Confirmed | Partly | Refuted |
|---|---|---|---|---|
| facts | 19 | 13 | 5 | 1 |
| framing | 35 | 32 | 3 | 0 |
| paper | 17 | 12 | 5 | 0 |
| usability | 23 | 15 | 8 | 0 |

`review_round1.json` holds every finding, with its quote, evidence and proposed fix, and every
verdict, with its reason. Most confirmed and partly confirmed findings were acted on, using the
verifiers' corrected fixes where they gave one. Round 2 checked all 93 against the text. It
found 17 that were not fully fixed, or whose problem had come back in new text, and acted on them.
Round 3 found some of them still open, among them usability:F09 and usability:F18 (its R2 and R5).

The main corrections were:

* **The pass rule on the paper's own data.** The draft said a device of the paper's quality "with
  80× fewer shots would still fail" round 1's 3σ rule. That inverts the logic: fewer shots give
  larger errors and an easier 3σ test. With the paper's own error bars the rule fails at t = 2 and
  3. With round 1's rescaled (ODR-lite) rehearsal errors the same deviations would sit near |z| ≈ 2.
  Against its raw errors they would fail. Round 1's verifiers computed both, but the documents kept
  only the first until round 2; see below. The documents now recommend an absolute tolerance.
* **The key.** The README said the key "never goes into a file". qiskit-ibm-runtime stores it in
  plain text in `~/.qiskit/qiskit-ibm.json`, which `save-account` makes owner-only. The documents
  now say so.
* **The submission guard.** It was weaker than described. It then required a pinned CRN and
  refused a plan it could not read unless overridden explicitly, and the `--yes` flag was
  removed. Twenty offline tests covered it. Round 2 found that the pinned qiskit-ibm-runtime
  reports an unreadable plan as "unknown", which that guard treated as a paid plan; see below.
* **The manual fallback.** The checklist pointed at QASM files that cannot run on hardware.
  `export-isa` now writes the hardware-ready circuits without submitting.
* **Checkability.** The research notes the documents cite were only in a temporary scratch
  folder. They are now in `notes/research-2026-11-04/`. `CHECKSUMS.sha256` was listed but did not
  exist; `checksums.sh` now writes it after the last commit of a hand-off, and it is then
  committed on its own. `verify.sh` now checks the main verdicts the report states.
* **Reconstructions and inferences.** The depth formula 16n + 12 and its U + U† reading are now
  labelled as reconstructions, since the paper does not say what its totals include. The sampling of the paper's
  classical column is labelled an inference. The "two independent readers" are named as AI
  research passes.
* **Precision.** The arm-A fit's starting points and the second local minimum with U†, the |z|
  bound over 156 values, the Fig. 13 lattice size, the calibration-error inflation by noise model,
  and the timings are now stated exactly.

## Round 2

Round 2 reviewed the documents and the code as they stood after round 1 and a full run (commit
f6f20a6, with results from b89d9c7). Five reviewers each read with one lens:

* **facts** in REPORT.md and README.md;
* **facts** in COMPARISON.md and the draft amendment, against the paper's TeX source and the
  pre-registration;
* **DECISIONS.md, CHANGES.md and the checklist**, against the code and the results;
* **framing, consistency and regression**: every round-1 finding checked against the current text;
* **code** changed since round 1.

Two verifiers per report then handled every finding. One re-derived it from the sources, or for
code reproduced the failure in a scratch replica. The other judged its proposed fix. A completeness
critic looked for what no reviewer covered, for fixes that conflict and for claims resting on
sources the repository does not contain.

| Reviewer | Findings | Re-derived: confirmed / partly / refuted | Fix judged: confirmed / partly |
|---|---|---|---|
| facts, REPORT and README | 14 | 11 / 3 / 0 | 12 / 2 |
| facts, COMPARISON and amendment | 11 | 8 / 3 / 0 | 11 / 0 |
| DECISIONS, CHANGES, checklist | 22 | 20 / 1 / 1 | 19 / 3 |
| framing, consistency, regression | 28 | 24 / 4 / 0 | 27 / 1 |
| code | 20 | 19 / 1 / 0 | 19 / 1 |

The verifiers added 28 findings of their own. The critic added 14. It also listed 17 conflicts
between proposed fixes, and 22 claims that rest on outside sources. A facts sheet decided each conflict
before the fixes were applied, one agent per document. `review_round2.json` holds every report,
every verdict with its reason and evidence, the critic's output and the facts sheet.

The main corrections were:

* **The 3σ rule and the shot count, again.** The round-1 correction had not reached every
  passage. Round 1's raw 8000-shot errors are about the size of the paper's error bars. Only
  ODR-lite's division by √P_return makes them larger. The amendment, DECISIONS and COMPARISON now
  say so with the same numbers. REPORT's summary points to COMPARISON §6.
* **The submission guard.** The guard treated the "unknown" plan of qiskit-ibm-runtime 0.51 as a
  paid plan, so the only way forward was the flag that turns the paid check off. It now treats it
  as unreadable. It also requires the backend's own instance to be the pinned one, refuses an
  active instance it cannot read, and takes the "yes" only from a terminal.
* **The evidentiary chain.** A ring changed after the witness job went unnoticed, and a second
  submission replaced the first job's record. The ring is now tied to the witness job, a second
  real submission is refused, and each job records the sha256 of the circuits it sent.
* **run.sh and verify.sh.** run.sh stopped silently without git, and ran on when `as-received/`
  failed its check. verify.sh passed stale or partial results. Both are fixed, and checksums.sh
  can no longer hash standard input.
* **Reproducibility.** One check's eigensolver started from OS entropy, so its N = 14 and 16
  digits moved between runs. The logs carried this machine's paths, and the package check depended
  on where the repository lives. All three are fixed.
* **Overstatement.** Round 1b's mitigation gain is 8–11× at t ≤ 3, not 10–20×. Its deviations
  are within about a factor of 2 of the paper's, not "the same size". Its t = 3 result is stated as
  a failure, and the cause of its asymmetry as likely, not established.
* **Outside sources.** Claims that rest on IBM's guides, on qiskit-ibm-runtime's device
  configurations, on unsaved web pages or on file times are now labelled. The arXiv listing's
  licence line is saved in `notes/research-2026-11-04/literature_metadata/`.

## Round 3

Round 3 reviewed the corrected documents and the final code with five lenses: consistency across
the documents, the facts in every passage changed in round 2, the code against what the documents
say it does, the correctness of the final code, and framing, style and regression against round 2.
One verifier per lens re-derived every finding.

| Lens | Findings | Confirmed / partly / refuted |
|---|---|---|
| consistency | 8 | 7 / 0 / 1 |
| facts | 5 | 5 / 0 / 0 |
| code against the documents | 16 | 16 / 0 / 0 |
| final code | 8 | 8 / 0 / 0 |
| framing, style, regression | 14 | 11 / 1 / 2 |

The main corrections were:

* **The ring and the backend.** The witness job was tied to its ring but not to its backend, so a
  physics job could run on another device. A ring change after the physics job also broke
  `analyze`. Now `rings` refuses to change either once a witness job is recorded, and `validate` and
  `submit-physics` check both.
* **The tests.** The `--yes` case could not fail, and neither trigger of the paid-plan refusal had a
  case of its own. The `--yes` case now checks argparse's refusal, and each trigger has its own case
  (completed in round 4). The tests also block `connect_ex`, `sendto`, `sendmsg` and the name
  lookups, besides `connect` and `create_connection`.
* **Provenance.** Each job records the instance it was sent to. The code paths of the receipt are
  now exactly what produces `results/`, so an edit to `reference_paper/SOURCE.md` no longer counts
  as a code change. The checklist still does: it is written by `code/make_bundle.py`.
* **Precision.** verify.sh checks the main numbers, not all of them, and the documents now say so.
  Ratios and deviations that a rounded bound misstated are now given as values.

`review_round3.json` holds every finding and verdict.

## Round 4

Round 4 was a targeted pass over round 3's fixes and the runner's last changes, with three lenses:
the documents against the final code (following the checklist through a failed witness, a new
attempt and the manual fallback), whether every confirmed round-3 finding had been applied, and the
runner's state machine. One verifier per lens re-derived every finding.

| Lens | Findings | Confirmed / partly / refuted |
|---|---|---|
| documents against the code | 10 | 9 / 1 / 0 |
| round-3 fixes applied | 20 | 20 / 0 / 0 |
| the runner's state machine | 10 | 8 / 2 / 0 |

The main corrections were:

* **Witness counts without a job.** The new binding of ring and backend held only for a recorded
  witness job. Counts run by hand, as in the manual fallback, left `rings` free to change the ring.
  It now refuses once witness counts or a verified manifest are in the folder.
* **The state machine.** Synthetic counts could replace a recorded job's. A `--fake` backend other
  than the one `rings` recorded was accepted. An interrupted local job stayed recorded with no
  counts, and `validate` could rewrite the manifest after the physics job. All four are refused or
  fixed.
* **The tests.** Each half of the ring and backend checks, the plan trigger of the paid-plan
  refusal, the kept ring ranking and the new refusals each have a case: 55 in all.
* **Unapplied round-3 fixes.** Twenty passages that round 3 had confirmed, but that were not or not
  fully applied, are corrected.

After round 4's code changes, the guard tests were mutation-tested in a scratch copy of the
repository. Each of 40 checks in the runner was disabled or reduced in turn, including each half
of the ring and backend checks, and every one of those changes made a named test case fail. The
harness and its results are `guard_mutations.py` and `guard_mutations.json`.

`review_round4.json` holds every finding and verdict.
