# su2hq rounds 1 and 2: SU(2) heavy-quark string-breaking bundles for IBM Heron, reproduced and checked in simulation

This is the round-1 hardware bundle received by Joey Messina; the bundle names no author. It is
designed to reproduce the 12-qubit string-breaking experiment of A. N. Ciavarella, *String breaking
in the heavy quark limit with scalable circuits*, Phys. Rev. D 111, 054501 (2025),
arXiv:2411.05915. Here it is reproduced, checked against that paper, refined for Ubuntu, and made
to run from one command. **Nothing has been run on quantum hardware.** Every result here comes from
exact or noisy *simulation* on a laptop.

* **What was found, and what is open:** [REPORT.md](REPORT.md)
* **Side by side with the paper's circuits:** [COMPARISON.md](COMPARISON.md)
* **Decisions only Joey can make:** [DECISIONS.md](DECISIONS.md)
* **Every change to the bundle as received:** [CHANGES.md](CHANGES.md)
* **Proposed corrections to the pre-registration, a draft:** [PREREGISTRATION_AMENDMENT_1.md](PREREGISTRATION_AMENDMENT_1.md)

Round 2, "Arm N", was received on 2026-11-05. It sweeps a scaling α of one hopping term on round 1's
circuits, and is handled the same way:
* **What was found:** [REPORT_armN.md](REPORT_armN.md)
* **Proposed corrections to its pre-registration, a draft:** [PREREGISTRATION_armN_AMENDMENT_1.md](PREREGISTRATION_armN_AMENDMENT_1.md)
* **Decisions:** [DECISIONS.md](DECISIONS.md), items 18–24

## Run it

```bash
./run.sh
```

This runs every stage except the as-received runner's noisy rehearsal. It takes about 2 hours
10 minutes on 8 cores, most of it noisy density-matrix simulation. `./run.sh --quick` skips the
noisy rehearsals, and so Figure 3 and Figure 4's FakeMarrakesh series, and takes about 20 minutes.
`./run.sh --with-asis-noise` adds about 40 minutes: the run that made `results/` took 2 hours
53 minutes in all, and the other two figures are worked out from its stage times. That option
also runs the as-received runner through the same fake-backend rehearsal, and requires
byte-identical counts. `run.sh` refuses `--with-asis-noise` together with `--quick`, which skips
the noisy rehearsals. The `results/` in this copy come from `./run.sh --with-asis-noise`.

Each run records in `results/RUN_RECEIPT.json` the command and each stage's time. It also records
the commit, and whether the code had uncommitted changes, at the start and at the end of the run.
It does so only when this folder is the top of its own git repository. Otherwise these entries
read `none` or `unknown`.

`run.sh` needs Ubuntu 26.04 on x86_64 with its stock `python3` (3.14), and network access to PyPI.
It needs no sudo and no IBM account, and it sends nothing to IBM.

```bash
./verify.sh
```

`verify.sh` re-derives every listed hash and checks the main verdicts and numbers that REPORT.md
and REPORT_armN.md state. It needs only `sha256sum`, the system's `python3` and `git`, and `curl` for `--network`.
It fails if the recorded run started or ended with uncommitted changes in the code paths, or if
any of them was committed during it. The code paths are what produces `results/`: `code/`,
`checks/`, `env/`, `run.sh`, `as-received/` and the paper's tables in `reference_paper/`. It also
fails if they now differ from the receipt's commit, untracked files included. That comparison, and
step 1's check that `CHECKSUMS.sha256` lists every tracked file, need this folder to be the top of
its own git repository, as in a clone. In a downloaded archive, `verify.sh` prints them as `info`
and does not fail. With a receipt that recorded no commit, it skips all of these code checks and
prints one `info` line. The checklist `bundle/README_RUN.md` is written by `code/make_bundle.py`,
so an edit to it also needs a new run. A receipt from
`./run.sh` or `./run.sh --quick` lacks some rehearsal verdicts, and `./verify.sh` fails on it
unless given `--allow-partial`. `./verify.sh --network` also re-downloads the paper's arXiv source
and re-extracts its tables.

## Layout

| Path | What it is |
|---|---|
| `as-received/` | The bundle exactly as received from `~/Downloads/quantum` (zip, extracted tree, two loose copies), and in `armN/` the five files of round 2 as received from `~/Downloads/quantum/armN`. Read-only, with `SHA256SUMS`. `./run.sh` stops before running any of it if a file does not match `SHA256SUMS` or is not listed in it |
| `code/` | The five round-1 modules (refined; `git diff c9c3d2d -- code/` shows every change), `paper_protocol.py`, the candidate round-1b circuits, and `make_bundle_armN.py`, round 2's bundle. The runner also runs round 2's job |
| `bundle/` | The round-1 hardware bundle, regenerated. Circuits, `reference.json` and `PREREGISTRATION.md` are byte-identical to the shipped ones; `README_RUN.md` is the Ubuntu checklist |
| `bundle_armN/` | Round 2's bundle, regenerated. Circuits, inventory and `PREREGISTRATION_armN.md` are byte-identical to the shipped ones, and `reference_armN.json` equals the shipped one to rounding; `README_armN.md` describes the real commands |
| `candidates/round1b/bundle/` | **Candidate, not pre-registered:** round 1 redone with the paper's measurement protocol and angles, and same-depth mitigation circuits for paper-style ODR. It has one arm, runs to t = 6, carries the readout calibration in its physics job, and has no scrambled control |
| `checks/` | Independent checks; none shares code with the physics modules except where noted |
| `reference_paper/` | The paper's published tables, extracted from its hash-pinned arXiv v2 source. They carry the CC BY 4.0 licence of the arXiv v2 listing, with the evidence in `SOURCE.md` |
| `results/` | Everything `run.sh` produced: logs, JSON, `figures/`, `RUN_RECEIPT.json` and `SHA256SUMS` |
| `notes/research-2026-11-04/` | The working notes, scripts and outputs of the research passes (paper readings, audits, survey, digitized figure values) that the documents cite. Its arXiv abstract page in `literature_metadata/` was saved later, in review round 2 |
| `notes/review-2026-11-04/` | The record of the adversarial review of this working copy: every finding, verdict and fix, one file per round (`review_round1.json` to `review_round4.json`), the guard-test mutation harness `guard_mutations.py` with its results in `guard_mutations.json`, and a summary in `README.md` |
| `notes/review-2026-11-05/` | The record of the adversarial review of the Arm N work: each round's findings and verdicts (`review_armN_round1.json`, `review_armN_round2.json`; local paths shortened to placeholders), the guard-test mutation harness `guard_mutations_armN.py` with its results in `guard_mutations_armN.json`, and a summary in `README.md` |
| `env/` | The hash-pinned lock (47 wheels), the bootstrap that needs no sudo, and the installed set |
| `hardware_run/` | Created by the runner when Joey runs on IBM hardware: the evidentiary chain. Rehearsals are refused there and in any folder below it. It is not git-ignored, so committing it puts `session.json`, with the pinned CRN, into the deposit (DECISIONS.md, item 13) |
| `CHECKSUMS.sha256` | sha256 of every git-tracked file outside `results/` except itself, and of `results/SHA256SUMS`, which covers the rest of `results/`. `./checksums.sh` writes it after the last commit of a hand-off, on a clean tree. Then commit `CHECKSUMS.sha256` on its own. `./verify.sh` step 1 fails until it exists and is current. |

## Running on IBM hardware (Joey, when he decides to)

Follow `bundle/README_RUN.md`, and for round 2 `bundle_armN/README_armN.md` (DECISIONS.md item 18
comes first). Joey runs these steps himself:

* **The key:** Joey types the IBM API key into the hidden `save-account` prompt himself. It never
  goes into a chat, a command line, shell history or this repository. qiskit-ibm-runtime keeps it
  in plain text in `~/.qiskit/qiskit-ibm.json`, which `save-account` makes owner-only. Delete that
  file, or revoke the key, when finished.
* **The instance:**
  * Before every hardware submission the runner shows the backend, ring, pinned and active
    instance, the backend's own instance and the plan. It then waits for an answer from a terminal, and submits only on
    `yes`. Spaces or tabs around it are ignored, and any other answer cancels. Piped input is
    refused; the check is only that standard input is a terminal. No flag skips the prompt.
  * It refuses if no CRN is pinned in `session.json`. `save-account` pins the CRN typed, and
    `--instance crn:...` pins one.
  * It refuses if the service's active instance is not the pinned CRN, or cannot be read. It also
    refuses if the backend's own instance, where qiskit-ibm-runtime 0.51.0 sends the job, is not
    the pinned CRN or is not reported.
  * It refuses a plan it cannot read: no plan, or `unknown`, which qiskit-ibm-runtime 0.51.0
    reports when its catalog lookup fails. `--allow-unverified-plan` lifts this refusal and no
    other. Pass it only after checking the plan by hand.
  * It refuses a plan that is not Open, or pricing that is known and not free. `--allow-paid-plan` lifts this
    refusal and no other. Never pass it for this experiment.
  * If a submission stops with an error or Ctrl-C after the `yes`, the job may still have reached
    IBM. `session.json` then keeps a `job_<job>_pending` marker, and the runner refuses that job
    until IBM's job list has been checked. Its message gives the time in UTC and local time.
    `resolve-pending --job <job> --id <id>` then records the job found there, and `--none` removes
    the marker. Run one runner command at a time in a `--workdir`.
* **Which experiment:** DECISIONS.md says what must be decided first, including which experiment
  to run.

## Provenance

* **Input:** `as-received/downloads_quantum/su2hq_round1_bundle.zip`, sha256
  `8a8e5ba25df07500b9f90cebfd1c724132b46b63a03b1a91b798e7fc063d4fa4`, received 2026-11-04. That
  date is the modification time of the zip and the two loose copies in `~/Downloads/quantum`,
  which git does not keep. The bundle's files are dated 2026-07-21.
* **Round 2 input:** `as-received/downloads_quantum/armN/su2hq_armN_bundle.zip`, sha256
  `bafcd07cd46a4ae445b4c33b9afc6ac0ca136fdd1ba74980b5da072763a3d3da`, and four loose files, received
  on 2026-11-05. Their modification times in `~/Downloads/quantum/armN` read 2026-11-04 20:21 local
  time.
* **Environment:** CPython 3.14.4 (Ubuntu 26.04), numpy 2.5.4, scipy 1.18.1, qiskit 2.6.1,
  qiskit-aer 0.18.2, qiskit-ibm-runtime 0.51.0, matplotlib 3.11.2. Every wheel is listed by
  sha256 in `env/requirements.lock.txt`.
* **Licence:** none chosen yet; this is Joey's decision (DECISIONS.md, item 12). The paper's tables
  in `reference_paper/` are reproduced under CC BY 4.0, the licence of the paper's arXiv v2
  listing. That listing's abstract page is saved as
  `notes/research-2026-11-04/literature_metadata/arxiv_abs_2411.05915v2.html`, and
  `reference_paper/SOURCE.md` gives the rest of the evidence. The tables keep their attribution
  whatever is chosen.
* **Authorship:** the bundle as received names no author. Its checklist is addressed to Joey
  and asks him to send the results back, so who wrote the circuits and the pre-registration is
  for Joey to state (DECISIONS.md). The refinements, checks and write-up of 2026-11-04 and
  2026-11-05 were produced with Claude Code under Joey's direction. The reference experiment and its data are
  Ciavarella's and are credited as such.
