# Review of round 1b's hardware path, 2026-11-10 and 2026-11-11

Round 1b's hardware path (CHANGES.md §5) was reviewed twice before its first final run, as the Arm N
work was (`notes/review-2026-11-05/`). The documents were then checked against that run's results
(round 3), and the changes this led to were reviewed in turn (round 4), before a new final run. Every reviewer and verifier was a Claude Code agent working
read-only on a scratch copy of the repository. None is an independent human reviewer. Local paths
in the records are shortened to placeholders: `<clone>` is that scratch copy, `<scratch>` its
scratch folder, `<repo>` this repository and `~` the home folder.

## Round 1

Two reviewers each took one lens: the submission path, the pre-registration gate, the guard cases
and the mutation harness (safety), and `analyze-round1b` with `checks/round1b_check.py` against the
draft pre-registration (analysis). Each finding came with its own reproduction; no third agent
verified them, and every one was acted on. `review_round1b_round1.json` holds them with their
resolutions.

| | Findings | Errors | Imprecise | Minor |
|---|---|---|---|---|
| safety | 16 | 1 | 6 | 9 |
| analysis | 15 | 2 | 3 | 10 |

The main corrections:
* **The gate trusted `git status`.** With an assume-unchanged bit, an ignored file, a symbolic link
  or a `GIT_DIR`, an adopted file that was never committed passed. It now compares the file's bytes
  with HEAD's.
* **The rule's meaning was overstated.** At 16,000 shots a device as accurate as the paper's passes
  the drafted 0.04 rule only about half the time. The draft's rule became 0.06, with 0.04 reported
  beside it, and the pass rates of both, and of an alternative, are now computed and quoted
  (DECISIONS.md item 28).
* **The label trusted the file alone.** A change of the runner's rule or code after submission kept
  the label "pre-registered". The job record now keeps the code's hashes, and the analysis compares
  them.
* **Smaller items.** These included the job sent against the file's shots, the software version, the
  date and name on the status line, CRLF and encodings, NaN errors, a signed keep floor, and
  asymmetric readout errors in the checks.

## Round 2

A workflow of nine agents: four reviewers (safety, analysis, documents, pipeline), one adversarial
verifier per reviewer, told to refute each finding, and a completeness critic.
`review_round1b_round2.json` holds every finding, verdict and resolution.

| | Findings | Errors | Imprecise | Minor | Confirmed | Partly | Refuted |
|---|---|---|---|---|---|---|---|
| reviewers and verifiers | 49 | 9 | 20 | 20 | 42 | 7 | 0 |
| critic | 9 | | 3 | 6 | | | |

Several findings were made by more than one lens; about 33 distinct issues. All were acted on, one
in part (P4). The main ones:
* **The gate could never pass in the real layout** (found by the safety verifier). Run from
  `preregistration/`, git read the file's top-level path relative to that folder, so a committed file
  read as never committed. Every guard fixture had sat at the top of its repository. git now runs from
  the top level, and the fixtures sit in `preregistration/`.
* **The code was not part of the gate.** Only the pre-registration had to be committed, and the
  hashes left out `measurement_manifest.py`. Now every module under `code/`, the reference and the
  tables must be committed unchanged, and all are hashed.
* **The guard tests would have failed once the file was adopted.** Their fixtures replaced the
  draft's own text. They are now built by position, from the runner's parameters.
* **Stale text.** The earlier FakeMarrakesh sample passes the 0.06 rule (0.0597), which the documents
  had called a failure.
* **A preflight.** `check-round1b` runs the gate before any QPU time is spent.
* **Smaller items.** These included which job counts when there are several, a hand-chosen ring,
  `resolve-pending --id ''`, git replace objects, status lines in other markup, the UTC date,
  double rounding in `verify.sh`, and the checklist's instructions.

## Round 3

On 2026-11-11, after the final run of bac12b5, a workflow of nine agents checked the documents
against that run's results and the code: four reviewers (the numbers, the pre-registration and the
checklist, the new text, the claims against the code), one adversarial verifier per reviewer, and a
completeness critic. `review_round1b_round3.json` holds every finding, verdict and resolution.

| | Findings | Errors | Imprecise | Minor | Confirmed | Partly | Refuted |
|---|---|---|---|---|---|---|---|
| numbers | 7 | 3 | 1 | 3 | 7 | | |
| pre-registration and checklist | 7 | 2 | 1 | 4 | 6 | 1 | |
| new text | 6 | | 2 | 4 | 6 | | |
| claims against the code | 11 | 2 | 6 | 3 | 9 | 2 | |
| critic | 9 gaps, 4 findings | | | | | | |

Several findings were made by more than one lens. All but one were acted on; the one left (the
hand-off commit and `CHECKSUMS.sha256` come before Joey starts) needed no change. Some needed code,
and so a new final run:
* **`fetch` recorded a broken wait as a failed job.** A dropped connection while a job was queued
  made `fetch` record it as ended without results, and advise a new attempt. It now records a job
  as ended only when IBM reads it as failed or cancelled; otherwise it stops with NOT FETCHED and
  records nothing.
* **The first-job rule saw only jobs under the same file.** A later job sent under an edited file
  was labelled pre-registered. Any earlier round-1b job under `hardware_run/`, sent under any
  pre-registration, that is not recorded as ended without results now makes a job a deviation, and
  a real round-1b job must go below `hardware_run/`.
* **Adopting with another backend broke `verify.sh`.** The file's hash is also recorded with the
  backend's name blanked, and the checklist uses the pre-registration's backend in every command.
* **The checklist** transpiles the round-1b job against the live backend (`export-isa --job
  round1b`) before the witness job, and says where to check which backends the instance can use.
* **Numbers.** The budget of both jobs is about 2.7 minutes, not 2.8; the 8000-shot FakeMarrakesh
  sample passes the 0.06 rule (0.0597) and fails only the 0.04 and 3σ readings; Figure 3 plots the
  8000-shot sample.

## Round 4

The changes of round 3 were reviewed the same day, before the new final run, by a workflow of nine
agents: four reviewers (the runner; the checks, `verify.sh` and the checklist; the guard cases and
the mutation entries; the documents), one adversarial verifier per reviewer, told to refute each
finding, and a completeness critic. `review_round1b_round4.json` holds every finding, verdict and
resolution.

| | Findings | Errors | Imprecise | Minor | Confirmed | Partly | Refuted |
|---|---|---|---|---|---|---|---|
| runner | 5 | 1 | 1 | 3 | 4 | 1 | |
| checks, `verify.sh` and checklist | 7 | | 2 | 5 | 7 | | |
| guard cases and mutation entries | 8 | | 4 | 4 | 8 | | |
| documents | 9 | 1 | 2 | 6 | 6 | 3 | |
| critic | 5 gaps, 2 findings | | | | | | |

Three lenses found the same main defect (runner-1, checks_verify_checklist-1, docs-3). All were
acted on:
* **The folder and the backend were checked only after the witness job.** `check-round1b` did not
  see the folder, and nothing before the witness job compared the session's backend with the
  pre-registration's. The folder is now part of the gate, so `check-round1b --workdir` reports it,
  and `export-isa --job round1b` runs the whole gate with this folder and the backend `rings` chose
  before it transpiles, still before the witness job.
* **The first-job rule failed open.** A `session.json` that could not be read, or a folder that
  could not be listed, was skipped, so a later job could be labelled pre-registered. Both now count
  as earlier jobs. A rehearsal's analysis no longer looks in `hardware_run/`.
* **A wrong id from `resolve-pending` could not be corrected,** and counted as an earlier job for
  good. `resolve-pending --id` now corrects an id it recorded that `fetch` never fetched, and keeps
  the id it replaces; `fetch` says how, and an id IBM does not return stops it with NOT FETCHED.
* **`fetch`** records IBM's reason for a failed job, and its NOT FETCHED message says that a new
  attempt waits until the job is recorded as ended.
* **`verify.sh`** read a CRLF copy of the file as its LF original and accepted any text on the
  backend line. It now reads the bytes, as the runner does, and blanks only a one-word name.
* **Guard cases that a mutant passed:** a job IBM reads as ERROR, jobs without a recorded time, the
  analysed folder inside `hardware_run/`, `hardware_run/` itself, deviations reported as changes,
  and the time of a recovered job. 22 cases were added (232 in all) and 20 mutation entries (175).
* **Text.** Section 3 of the pre-registration states the rule the code applies (the first job sent
  can count, not the first with results) and what a later edit of the file does to the first
  job's label; Section 8 says which values are exact; the checklist's steps 0, 2 and 4 say what
  the code checks.

Round 4 also changed the gendered pronouns for Joey in the older records
(`notes/review-2026-11-04/review_round1.json`, `notes/review-2026-11-05/review_armN_round1.json`
and `review_armN_round2.json`) to they/them, as round 3 had found; nothing else in them changed.

## The mutation test of the guard cases

`guard_mutations.py` first runs `checks/runner_guards_test.py` on an unmutated copy of the code,
where every case must pass. Then it disables, one at a time, each of 175 checks of the runner, in a
copy of the code, and runs the test file against it. Each mutation must make a named case fail; a
crash of the test file does not count. The entries are round 1's submission guard and other
checks that still apply (27, from `notes/review-2026-11-04/`), the Arm N review's 43 with their
strings updated, and round 1b's 105 (12 of them from round 3, 20 from round 4). Entries marked
"message:" are those whose mutant is still refused, by another check or an exception: the failing
case then shows the message, not that the check is needed. `guard_mutations.json` holds the last run, on the final code and test file, whose
sha256 are in `guard_mutations_inputs.sha256`.

In the last run, on the code and test file of this hand-off (commit 2f37282), the unmutated copy
passed all 232 cases, and all 175 mutations were caught by a named failing case, 21 of them
message checks. It took 2 hours 16 minutes with eight workers, after the final run, on an
otherwise idle machine. Four cases catch the entry that keeps rehearsals out of `hardware_run/`'s
subfolders.

The 143-entry run after round 2, on bac12b5's code and test file, passed all 195 cases and
caught all 143 entries by a named failing case, 18 of them message checks; it took four hours
with three workers, on the same cores as the final run. An earlier run, on intermediate code, missed one
entry: with the check that keeps rehearsals out of `hardware_run/`'s subfolders disabled, the test
file ran past the harness's 30-minute limit and reported no failing case. The test file was then
made faster, and in the 143-entry run four cases caught that entry.
