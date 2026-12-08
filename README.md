# Pre-registered IBM hardware test of SU(2) heavy-quark string-breaking circuits (after Ciavarella 2025): FAIL at t = 3

This repository is the record of a pre-registered hardware test that Joey Messina ran on IBM's
`ibm_marrakesh` (IBM Heron r2) on 2026-11-23. Its circuits, called round 1b here, follow the
12-qubit construction of A. N. Ciavarella, *String breaking in the heavy quark limit with scalable
circuits*, Phys. Rev. D 111, 054501 (2025), arXiv:2411.05915: the same Hamiltonian on a 12-link
ring, the same state-preparation ansatz and Trotter steps, measured with a reconstruction of the
paper's measurement protocol. The test failed its one pre-registered rule, at one point. The record
also holds the two circuit bundles that came before it, round 1 and round 2 ("Arm N"). Both were
received as downloads, regenerated from their own code and checked in simulation; neither of their
physics jobs was run on hardware in this project.

> **Result: FAIL, by the pre-registered rule.**
>
> * **Rule.** At each of t = 1, 2 and 3 (2, 4 and 6 Trotter steps), δ(t), the largest
>   |D_x − D_x^exact| over the string's sites x = 5..8, must be at most 0.06. D_x is the
>   probability of a quark or antiquark at site x in the string state minus that in the vacuum,
>   after readout correction and per-site operator decoherence renormalization (ODR); D_x^exact is
>   the circuits' exact value. The tolerance is the paper's own largest deviation there, 0.039,
>   plus a margin for shot noise.
> * **Measured.** δ = 0.014, 0.028 and **0.092** at t = 1, 2, 3. 0.092 > 0.06 at t = 3, at one
>   site: x = 7 reads 0.750 against an exact 0.657.
> * **Verdict.** FAIL, labelled pre-registered by the analysis: the pre-registration and the code
>   were unchanged since submission, the ring was the ranking's first, no earlier round-1b job is
>   recorded in `hardware_run/` (a check of local records only), and no deviations are recorded.
> * **Witness.** Round 1's 15 register-integrity and calibration circuits ran first and passed: each
>   register circuit's most frequent outcome decoded as expected, and the worst readout error
>   measured was 0.0286 (limit 0.05).
> * **Where and when.** `ibm_marrakesh`, 2026-11-23, on the qubit ring [105, 106, 107, 108, 109,
>   118, 129, 128, 127, 126, 125, 117], first in the pre-registered ranking on the day's
>   calibration. Witness job `dc293b5s2omc738bjo7g` (created 19:19:08Z; 42,000 shots) and round-1b
>   job `dc295c5hdvas73blr34g` (created 19:23:28Z; 26 circuits × 16,000 shots). IBM recorded 15 s
>   and 123 s of usage.
> * **Pre-registered** in this repository's git history only: adopted at commit `276e82e`
>   (18:34:29Z; commit times are self-reported), about 45 minutes before the witness job and 49
>   minutes before the round-1b job. It is not publicly time-stamped.
> * **Evidence and report.**
>   [`hardware_run/round1b/results_round1b.json`](hardware_run/round1b/results_round1b.json) and the
>   rest of [`hardware_run/round1b/`](hardware_run/round1b/);
>   [REPORT_round1b_hardware.md](REPORT_round1b_hardware.md).

All code written for this record, its checks and documents, every review and both post-run checks
were made by Claude Code agents (Anthropic) under Joey Messina's direction. Where these files call a
check "independent", that means separate code, not a separate party.

## What ran where

| Round | What it is | Simulation | IBM hardware |
|---|---|---|---|
| 1, received 2026-11-04 | The received bundle: 41 circuits, the physics circuits in two angle sets ("arms"), with its own pre-registration | Exact, synthetic and FakeMarrakesh rehearsals ([REPORT.md](REPORT.md)) | Only its 15 witness and calibration circuits, unchanged, as round 1b's witness job on 2026-11-23. Its 26-circuit physics job was not run |
| 2, "Arm N", received 2026-11-05 | The received package: round 1's arm-A circuits at t = 1, 2, 3 with one hopping term scaled by (1 − α), 30 circuits | Exact, synthetic and FakeMarrakesh rehearsals ([REPORT_armN.md](REPORT_armN.md)) | Not run |
| 1b, this project's own, hardware path since 2026-11-10 | 26 circuits: the paper's angles, U†(θ) before measurement, and same-depth reference circuits for ODR, at t = 1 to 6 | Exact, synthetic and FakeMarrakesh rehearsals ([REPORT.md](REPORT.md) §5) | Run on 2026-11-23: **FAIL** ([REPORT_round1b_hardware.md](REPORT_round1b_hardware.md)) |

No hardware run of round 1's physics job or of Arm N is recorded anywhere in this repository; the
received code mentions earlier IBM runs of 2025 (see [Provenance](#provenance)).

**Arm N** was not run. Its hypothesis, which the received package calls "MNF nullification", holds by
construction of its modified Hamiltonian H(α), so nothing here tests or supports MNF. The package
does not define MNF; it cites "NullopMathGuide" definitions that it does not include
([REPORT_armN.md](REPORT_armN.md), Summary and §3).

## How to read the FAIL

* **What it is about.** The FAIL concerns this device, this ring and this mitigation running these
  circuits, not the paper's physics. Nor is it a statement about continuous-time dynamics: at
  dt = 0.5 the Trotterized profiles differ from exact time evolution. It is a device test, not a
  reproduction or replication of the paper's result, and not an observation of string breaking. In
  the pre-registration's own simulations (§8), a device as accurate as the paper's run fails this
  rule in 6.5% of runs, and a FAIL can come from site-dependent noise on one ring rather than from
  the device as a whole.
* **How round 1b differs from the paper's protocol.** It is a reconstruction of that protocol:
  * every circuit ran on one fixed ring, where the paper randomised the site-to-qubit layout per
    circuit;
  * 32 twirl randomizations of 500 shots per circuit (the runtime's defaults), where the paper used
    80 twirls × 8000 shots per time slice;
  * readout correction by inverting the tensor product of each link pair's 2×2 confusion matrices,
    where the paper used TREX;
  * ODR per site on Z_x Z_x+1, this project's reading of the paper's Ref. [34] (Farrell, Illa,
    Ciavarella and Savage, PRX Quantum 5, 020315 (2024)); the paper does not say which operator it
    rescaled;
  * the state-preparation angles recomputed from the paper's Eq. (7), since the paper only plots
    them (they agree with the values digitized from its Figs. 6–7 to 4×10⁻⁶);
  * t = 1 to 6, where the paper goes to t = 13;
  * `ibm_marrakesh` (Heron r2), where the paper used `ibm_torino` (Heron r1).
* **Where the excess enters.** Not at readout: the x = 7 deviation is 0.0915 with the witness job's
  readout calibration and 0.0930 with no readout correction, against 0.0924 as analysed. It enters
  at ODR: site 7's keep factors are 10–13% below site 6's. Site 7 is read from qubits 128 and 127.
* **Error bars and σ.** The pre-registered joint bootstrap treats each circuit's 16,000 shots as
  independent samples and leaves out the variance between twirl randomizations, so its errors are
  probably too small. With x = 7 left out, the profile's full-covariance χ² is 22.4, 28.8 and 27.0
  on 11 degrees of freedom at t = 1, 2, 3 (p = 0.02, 0.003, 0.005). Rescaled by √(χ²/dof), the
  x = 7 deviation is about 3.7σ; the |z| of 5.76 in `results_round1b.json` uses the unscaled
  errors. The verdict does not depend on the errors: the rule is on point estimates.
* **Two diagnostics, reported without a verdict.** Neither changes nor softens the FAIL.
  * *Mirror averaging* (each D_x averaged with D_13−x, a stand-in for layout randomisation) gives
    δ = 0.011, 0.015 and 0.058. It removes only the part of the excess that is odd under the
    string's reflection. At t = 3, x = 6 is 0.024 and x = 7 is 0.092 above exact: an even part of
    about 0.058, which averaging keeps, and an odd part of about 0.034. Being under 0.06 by 0.0016
    is not evidence of accuracy.
  * *The meson number* is close to exact at t = 3 (1.667 against 1.672) only because sites 5..8
    add +0.051 and the other sites −0.055. It is off by 0.063 at t = 2 and by 0.077 at t = 5.
* **The rehearsal used another ring.** In simulation, the FakeMarrakesh noise model run through the
  runner at 16,000 shots was also off at t = 3, x = 7, by 0.080; an 8000-shot sample of the same
  model was 0.0597 off, just inside 0.06 ([REPORT.md](REPORT.md) §5, DECISIONS.md item 27). Its
  ring, [11, 12, 13, 14, 15, 19, 35, 34, 33, 32, 31, 18], shares no qubit with the hardware ring: it
  anticipated the circuit position, not these qubits. Its excess was mostly odd
  (D_6 − D_7 = −0.094); the hardware's is mostly even, which nothing here anticipated or explains.
* **A checklist gap, not a deviation.** Step 2 of the round-1b checklist asks that the first-ranked
  ring's worst backend-reported readout error be below 0.05. On 2026-11-23 every candidate ring was
  at or above it (0.0608, 0.0608, 0.117, 0.0509 and 0.133; the chosen ring 0.0608), and the run
  went ahead. The pre-registration (§3) only ranks such rings last, so this is not a deviation from
  it. The witness job then measured at most 0.0286 on the chosen ring.
* **Next to the paper's run.** The paper's `ibm_torino` data deviate from its classical column by
  up to 0.014, 0.028 and 0.039 at t = 1, 2, 3. The per-time maxima here are of similar size at
  t = 1 and 2 but differ site by site (at t = 1 the sign is opposite at every gated site), and at
  t = 3 this run's is 2.4 times the paper's. Device, ring and mitigation differ; this is no claim
  that the two runs agree, nor that either is better.
* **The analysis was checked twice.** Two recomputations of the verdict from the raw counts,
  written from the pre-registration (pure Python, and numpy), give the values of
  `results_round1b.json` to machine precision (largest difference 7.8×10⁻¹⁶). An adversarial
  reading confirmed the FAIL and corrected the first, unreviewed reading of the result. Both were
  made by Claude Code agents
  ([`notes/round1b-hardware-2026-11-23/`](notes/round1b-hardware-2026-11-23/)).

## The pre-registration

[`preregistration/PREREGISTRATION_round1b.md`](preregistration/PREREGISTRATION_round1b.md) fixes the
circuits (by hash), the angles, the shots, the backend, how the ring is chosen, the analysis and the
one rule above, and lists what is reported without a verdict.

* **Adopted** at commit `276e82e` on 2026-11-23 at 18:34:29Z, by a change to its status line alone;
  the rest of its text has been unchanged since `2f37282` (2026-11-11). That is about 45 minutes
  before IBM's creation time of the witness job (19:19:08Z) and 49 minutes before that of the
  round-1b job (19:23:28Z). The file, the code and the exact reference are unchanged since.
* **In this repository's git history only.** It was not deposited anywhere public before the run,
  so it is not publicly time-stamped, and git's commit times are self-reported. The job record,
  `hardware_run/round1b/session.json`, keeps the file's sha256 and commit next to IBM's job IDs and
  creation times.
* **The redaction weakens that record.** Since the CRN was redacted (see [Redaction](#redaction)),
  only someone given the CRN can check IBM's times in `session.json` against the hash taken when
  the evidence was collected. The witness job's ID is also in `manifest_verified.json`, and the
  round-1b job's in `results_round1b.json`; both files are unchanged.

## Documents

* **The hardware run:** [REPORT_round1b_hardware.md](REPORT_round1b_hardware.md), with its evidence in
  [`hardware_run/round1b/`](hardware_run/round1b/) and the post-run checks in
  [`notes/round1b-hardware-2026-11-23/`](notes/round1b-hardware-2026-11-23/).
* **Round 1b's adopted pre-registration:**
  [preregistration/PREREGISTRATION_round1b.md](preregistration/PREREGISTRATION_round1b.md); its
  hardware checklist: [candidates/round1b/bundle/README_RUN.md](candidates/round1b/bundle/README_RUN.md).
* **Rounds 1 and 1b in simulation, and what is open:** [REPORT.md](REPORT.md).
* **Round 2 ("Arm N") in simulation:** [REPORT_armN.md](REPORT_armN.md).
* **Round 1 side by side with the paper's circuits:** [COMPARISON.md](COMPARISON.md).
* **Every change to the bundles as received:** [CHANGES.md](CHANGES.md).
* **The decision log:** [DECISIONS.md](DECISIONS.md), written to the owner while the work was
  prepared. It is kept as a historical record, not as current instructions.
* **Proposed corrections to the received pre-registrations, drafts not adopted:**
  [PREREGISTRATION_AMENDMENT_1.md](PREREGISTRATION_AMENDMENT_1.md) for round 1, from which round 1b's
  pre-registration was drafted, and
  [PREREGISTRATION_armN_AMENDMENT_1.md](PREREGISTRATION_armN_AMENDMENT_1.md) for Arm N.

## Verify

Clone with full history (a plain `git clone`): `verify.sh` compares the code with the commit that
the run receipt names, `2f37282`, and the hardware evidence names the adoption commit, `276e82e`.

```bash
git clone https://github.com/Joeyxyxyz/su2hq-string-breaking.git
cd su2hq-string-breaking
./verify.sh
```

`verify.sh` re-derives every listed hash and checks the record against itself. It runs no
simulation, and goes online only with `--network`. It needs only `sha256sum`, the system's
`python3` and `git`, and `curl` for `--network`. It covers:

* **Hashes:** every file in `CHECKSUMS.sha256`; the received files against `as-received/SHA256SUMS`,
  and both zips against their pinned sha256; `results/` against `results/SHA256SUMS`.
* **The simulations:** `bundle/` and `bundle_armN/` against the received bundles, round 1b's
  circuits against the pre-registration's `circuits_sha256`, and the main verdicts and numbers that
  REPORT.md and REPORT_armN.md state, read from `results/RUN_RECEIPT.json`. These come from
  `./run.sh --with-asis-noise` at commit `2f37282` (2026-11-11), before the hardware run.
* **The hardware run:** a step for `hardware_run/`. It checks every file against
  `hardware_run/SHA256SUMS`, accepting only the one mismatch that `hardware_run/REDACTIONS.json`
  declares, and that no file is unlisted. It cross-checks `session.json` against the other evidence
  files and against the pre-registration and code hashes recorded at submission. It re-derives the
  verdict from the profiles stored in `results_round1b.json` by the pre-registered rule, and
  recomputes it from the raw counts with the standard-library script in
  `notes/round1b-hardware-2026-11-23/recompute/`, whose output must be the committed `purepy.json`.
  The fields that only `session.json` holds are checked against the redacted file's pinned sha256
  only, not against the list taken when the evidence was collected (see [Redaction](#redaction)).

`verify.sh` also fails if the recorded run started or ended with uncommitted changes in the code
paths, or if any of them was committed during it. The code paths are what produces `results/`:
`code/`, `checks/`, `env/`, `run.sh`, `as-received/` and the paper's tables in `reference_paper/`.
`preregistration/` is read by the run but is not a code path, so adopting the round-1b
pre-registration did not make `results/` stale; `verify.sh` checks that the file is the one the run
read, apart from its status line and the backend's name in its parameter block. It also fails if the
code paths now differ from the receipt's commit, untracked files included. The checklists
`bundle/README_RUN.md` and `candidates/round1b/bundle/README_RUN.md` are written by
`code/make_bundle.py` and `code/paper_protocol.py`, so an edit to either also needs a new run.

That comparison, step 1's check that `CHECKSUMS.sha256` lists every tracked file, and step 6's check
of the pre-registration commit `276e82e` need this folder to be the top of its own git repository,
as in a clone. In a downloaded archive (the GitHub ZIP, or the git archive deposited on Zenodo),
`verify.sh` prints all three as `info` and does not fail. In a shallow clone (`git clone --depth 1`)
the commits `2f37282` and `276e82e` are missing, and `verify.sh` reports the two checks that need
them as `info`, with the hint `git fetch --unshallow`. With a receipt that recorded no commit, it
skips step 5's code checks (at the start, during and since the run) and prints one `info` line;
steps 1 and 6 still make theirs. A receipt from `./run.sh` or `./run.sh --quick` lacks some
rehearsal verdicts, and `./verify.sh` fails on it unless given `--allow-partial`.
`./verify.sh --network` also re-downloads the paper's arXiv source and re-extracts its tables.

### Checking the hardware result by hand

```bash
(cd hardware_run && sha256sum -c SHA256SUMS)  # 46 OK; round1b/session.json FAILED (the declared redaction)
sha256sum hardware_run/round1b/session.json   # 3737e2b6...: the redacted sha256 in REDACTIONS.json

d="$(mktemp -d)"
cp hardware_run/round1b/{round1b_counts,manifest_verified,results_round1b}.json \
   candidates/round1b/bundle/reference.json "$d"/
python3 -I -B notes/round1b-hardware-2026-11-23/recompute/recompute_purepy.py "$d" "$d/out.json"
cmp "$d/out.json" notes/round1b-hardware-2026-11-23/recompute/purepy.json && echo identical
```

The recomputation needs only the Python standard library and takes under a second. It prints each
time's values at x = 5..8, δ(t) and `VERDICT (recomputed): FAIL   reported: FAIL`, and its output is
byte for byte the committed `purepy.json`. `recompute/crosscheck_numpy.py` is the second
implementation; it needs numpy.

## Run the simulations

```bash
./run.sh
```

This runs every stage except the as-received runner's noisy rehearsal. It takes about 3 hours
15 minutes on 8 cores, most of it noisy density-matrix simulation. `./run.sh --quick` skips the
noisy rehearsals, and so Figure 3 and Figure 4's FakeMarrakesh series and round 1b's FakeMarrakesh
numbers, and takes about 25 minutes. `./run.sh --with-asis-noise` adds about 47 minutes. That
option also runs the as-received runner through the same fake-backend rehearsal, and requires
byte-identical counts. `run.sh` refuses `--with-asis-noise` together with `--quick`, which skips
the noisy rehearsals. The `results/` in this repository come from `./run.sh --with-asis-noise` at
commit `2f37282`, on 2026-11-11.

These times come from the run that made `results/`: `./run.sh --with-asis-noise` took 4 hours
4 minutes on an idle machine with 8 cores (`results/RUN_RECEIPT.json` gives each stage's seconds).
The other two are that run less what they skip: the as-received runner's rehearsal (47 minutes),
and for `--quick` the noise stage and the candidate stage's 8000-shot FakeMarrakesh rehearsal
(3 hours 39 minutes together).

Each run records in `results/RUN_RECEIPT.json` the command and each stage's time. It also records
the commit, and whether the code had uncommitted changes, at the start and at the end of the run.
It does so only when this folder is the top of its own git repository. Otherwise these entries
read `none` or `unknown`.

`run.sh` needs Ubuntu 26.04 on x86_64 with its stock `python3` (3.14), and network access to PyPI.
It needs no sudo and no IBM account, and it sends nothing to IBM. It rewrites `results/` and
regenerates `bundle/`, `bundle_armN/` and `candidates/round1b/bundle/` in place; it does not touch
`hardware_run/`.

## Layout

| Path | What it is |
|---|---|
| `REPORT_round1b_hardware.md` | The report of the hardware run of 2026-11-23: set-up, rule, results, verdict and caveats |
| `hardware_run/` | The evidence of that run, written by the runner and committed in `0ea5593`. `round1b/` holds `session.json` (the ranking of candidate rings and the ring chosen; for each job its ID, backend, IBM's timestamps and usage, and the sha256 of every circuit sent; for round 1b the pre-registration's sha256 and commit and the code's hashes), `witness_counts.json`, `witness_report.json`, `manifest_verified.json`, `round1b_counts.json`, `results_round1b.json` (the verdict as `analyze-round1b` wrote it) and the 41 transpiled circuits sent (`isa_qasm_witness/`, `isa_qasm_round1b/`). `SHA256SUMS` lists these 47 files as hashed when the evidence was collected, and is never regenerated. The runner refuses rehearsals in this folder and below it |
| `hardware_run/REDACTIONS.json` | The one redaction, made on 2026-12-01: the IBM Cloud service-instance CRN in `round1b/session.json`, three times, replaced by a placeholder. It records the original file's sha256 (the one `SHA256SUMS` lists), size, git blob and commit, the redacted file's sha256, and a sha256 commitment to the CRN |
| `notes/round1b-hardware-2026-11-23/` | The two post-run checks of the hardware result, read-only, by Claude Code agents: a recomputation of the verdict from the raw counts in two implementations (`recompute/`: pure Python, and numpy), and an adversarial reading with corrections to the first, unreviewed reading of the result (`reading/`). `check-2026-11-23.json` holds both in full. Its local scratch paths were replaced by `<scratch>` before it was committed (`102942c`) |
| `preregistration/` | `PREREGISTRATION_round1b.md`, round 1b's pre-registration: adopted on 2026-11-23 at commit `276e82e`, its text unchanged since `2f37282` apart from the status line |
| `as-received/` | The bundle exactly as received from `~/Downloads/quantum` (zip, extracted tree, two loose copies), and in `armN/` the five files of round 2 as received from `~/Downloads/quantum/armN`. Read-only, with `SHA256SUMS`. `./run.sh` stops before running any of it if a file does not match `SHA256SUMS` or is not listed in it |
| `code/` | The five round-1 modules, four of them refined and `measurement_manifest.py` byte-identical (`git diff c9c3d2d -- code/` shows every change; Arm N's α is taken over from its package), `paper_protocol.py`, which writes round 1b's circuits, and `make_bundle_armN.py`, round 2's bundle. The runner, `run_on_ibm.py`, also runs round 2's job and round 1b's; the jobs of 2026-11-23 were sent with it at commit `276e82e` |
| `bundle/` | The round-1 hardware bundle, regenerated. Circuits, `reference.json` and `PREREGISTRATION.md` are byte-identical to the received ones; `README_RUN.md` is the Ubuntu checklist |
| `bundle_armN/` | Round 2's bundle, regenerated. Circuits, inventory and `PREREGISTRATION_armN.md` are byte-identical to the received ones, and `reference_armN.json` equals the received one to rounding; `README_armN.md` describes the real commands |
| `candidates/round1b/bundle/` | **Round 1b**: round 1's model with a reconstruction of the paper's measurement protocol and the paper's angles, and same-depth mitigation circuits for paper-style ODR. It has one arm, runs to t = 6, carries the readout calibration in its own job, and has no scrambled control. `README_RUN.md` is its hardware checklist, written by `code/paper_protocol.py`. The folder's name dates from before the pre-registration was adopted |
| `checks/` | Checks written separately from the physics modules, also by Claude Code agents; none shares code with them except where noted |
| `reference_paper/` | The paper's published tables, extracted from its hash-pinned arXiv v2 source. They carry the CC BY 4.0 licence of the arXiv v2 listing, with the evidence in `SOURCE.md` |
| `results/` | Everything `run.sh` produced, all of it simulation: logs, JSON, `figures/`, `RUN_RECEIPT.json` and `SHA256SUMS` |
| `notes/research-2026-11-04/` | The working notes, scripts and outputs of the research passes (Claude Code agents: paper readings, audits, survey, digitized figure values) that the documents cite. Its arXiv abstract page in `literature_metadata/` was saved later, in review round 2. `literature_metadata/` holds third-party API responses and arXiv's abstract page, under their own terms, and the record's own query scripts (NOTICE, section 2); 23 INSPIRE abstracts were removed from `insp_cites_2411.05915.json` and its `.txt` rendering on 2026-12-01 |
| `notes/review-2026-11-04/` | The record of the adversarial review of round 1's write-up by Claude Code agents: every finding, verdict and fix, one file per round (`review_round1.json` to `review_round4.json`), the guard-test mutation harness `guard_mutations.py` with its results in `guard_mutations.json`, and a summary in `README.md` |
| `notes/review-2026-11-05/` | The record of the adversarial review of the Arm N work by Claude Code agents: each round's findings and verdicts (`review_armN_round1.json`, `review_armN_round2.json`; local paths shortened to placeholders), the guard-test mutation harness `guard_mutations_armN.py` with its results in `guard_mutations_armN.json`, and a summary in `README.md` |
| `notes/review-2026-11-10/` | The record of the four review rounds of round 1b's hardware path by Claude Code agents (`review_round1b_round1.json` to `review_round1b_round4.json`), and the mutation test of 175 of the runner's checks: round 1's submission guard and other checks, the Arm N review's and round 1b's (`guard_mutations.py`, results in `guard_mutations.json`), with a summary in `README.md` |
| `env/` | The hash-pinned lock (47 wheels), the bootstrap that needs no sudo, and the installed set |
| `CHECKSUMS.sha256` | sha256 of every git-tracked file outside `results/` except itself, and of `results/SHA256SUMS`, which covers the rest of `results/`. `./checksums.sh` writes it after the last commit of a hand-off, on a clean tree. Then commit `CHECKSUMS.sha256` on its own. `./verify.sh` step 1 fails until it exists and is current. |
| `LICENSE`, `NOTICE` | Apache-2.0 for what was authored for this record; the third-party and received material, with its licence or status |
| `CITATION.cff` | How to cite this record |
| `.gitattributes` | Turns off line-ending conversion, so that the hash lists verify and the scripts run in any checkout |

## Running on IBM hardware

`run.sh` and `verify.sh` never contact IBM. The hardware commands are in `code/run_on_ibm.py`, and
the checklists say how to use them: `bundle/README_RUN.md` for round 1, `bundle_armN/README_armN.md`
for Arm N and `candidates/round1b/bundle/README_RUN.md` for round 1b. They were written to the
owner, and they stay as the run left them. Before using them:

* **Round 1b's pre-registered job has run.** Under its pre-registration (§3), only the first
  round-1b job sent can be the pre-registered one; a later round-1b job is a deviation, reported
  beside the first. Do not edit `preregistration/PREREGISTRATION_round1b.md`: analysed again after
  an edit, the 2026-11-23 job is labelled NOT as pre-registered.
* **Leave `hardware_run/` as it is.** `analyze-round1b` rewrites `results_round1b.json` in the
  folder it analyses; to re-derive the verdict, use the recomputation above. Never regenerate
  `hardware_run/SHA256SUMS`, the list taken when the evidence was collected. The hashing command in
  step 4 of `bundle/README_RUN.md` re-hashes the whole folder, so do not run it as written. A new
  attempt goes in a new folder below `hardware_run/`, with a `SHA256SUMS` of its own; `verify.sh`
  needs a matching change first, because its hardware step fails on any file there that
  `hardware_run/SHA256SUMS` does not list.
* **The key.** You type the IBM API key into the hidden `save-account` prompt. It never goes into a
  chat, a command line, shell history or this repository. qiskit-ibm-runtime keeps it in plain text
  in `~/.qiskit/qiskit-ibm.json`, which `save-account` makes owner-only. Delete that file, or revoke
  the key, when finished.
* **The instance.**
  * Before every hardware submission the runner shows the backend, ring, pinned and active
    instance, the backend's own instance and the plan. It then waits for an answer from a
    terminal, and submits only on `yes`. Spaces or tabs around it are ignored, and any other answer
    cancels. Piped input is refused; the check is only that standard input is a terminal. No flag
    skips the prompt.
  * It refuses if no CRN is pinned in `session.json`. `save-account` pins the CRN typed, and
    `--instance crn:...` pins one.
  * It refuses if the service's active instance is not the pinned CRN, or cannot be read. It also
    refuses if the backend's own instance, where qiskit-ibm-runtime 0.51.0 sends the job, is not
    the pinned CRN or is not reported.
  * It refuses a plan it cannot read: no plan, or `unknown`, which qiskit-ibm-runtime 0.51.0
    reports when its catalog lookup fails. `--allow-unverified-plan` lifts this refusal and no
    other. Pass it only after checking the plan by hand.
  * It refuses a plan that is not Open, or pricing that is known and not free.
    `--allow-paid-plan` lifts this refusal and no other; the checklists are written for the Open
    Plan.
  * If a submission stops with an error or Ctrl-C after the `yes`, the job may still have reached
    IBM. `session.json` then keeps a `job_<job>_pending` marker, and the runner refuses that job
    until IBM's job list has been checked. Its message gives the time in UTC and local time.
    `resolve-pending --job <job> --id <id>` then records the job found there, and `--none` removes
    the marker. Run one runner command at a time in a `--workdir`.

## Provenance

* **Round 1 input:** `as-received/downloads_quantum/su2hq_round1_bundle.zip`, sha256
  `8a8e5ba25df07500b9f90cebfd1c724132b46b63a03b1a91b798e7fc063d4fa4`, received 2026-11-04. That
  date is the modification time of the zip and the two loose copies in `~/Downloads/quantum`,
  which git does not keep. The bundle's files are dated 2026-07-21.
* **Round 2 input:** `as-received/downloads_quantum/armN/su2hq_armN_bundle.zip`, sha256
  `bafcd07cd46a4ae445b4c33b9afc6ac0ca136fdd1ba74980b5da072763a3d3da`, and four loose files, received
  on 2026-11-05. Their modification times in `~/Downloads/quantum/armN` read 2026-11-04 20:21 local
  time.
* **Who or what produced them:** see [Credits and authorship](#credits-and-authorship).
* **Earlier IBM runs named in the received code.** `code/measurement_manifest.py`, kept
  byte-identical, says it grew out of "2025 runs" on IBM hardware, and the Arm N pre-registration
  sets aside a "2025 bitstring-era" claim of "1.5-2.5 GeV" and a retired mean-bitstring
  extraction. No data from those runs is in this record, and nothing here uses or supports that
  claim.
  They were Joey Messina's own experiments on IBM Quantum hardware in 2025, a project carried out
  by Joey Messina with Grok (xAI); Claude (Anthropic) audited the work near its end, before the
  first Zenodo upload in July 2025. They are reported in Zenodo records 10.5281/zenodo.15763702
  (July 2025; IBM Quantum Classic, 3 to 127 qubits; mass gaps given as 0.5-2.3 GeV) and
  10.5281/zenodo.17370031 (October 2025; IBM Brisbane, 127 qubits; glueball masses given as
  1.85-2.30 GeV). The "1.5-2.5 GeV" claim refers to those physical-unit masses, which were read
  from measured bitstrings; the Arm N pre-registration retires it. Confirmed by Joey Messina on
  2026-12-08.
* **The hardware run:** both jobs went to `ibm_marrakesh` through IBM Quantum Platform, with
  qiskit-ibm-runtime 0.51.0's SamplerV2 and the pre-registered options: dynamical decoupling (XY4),
  Pauli twirling of gates and measurements, and transpilation at optimization level 1 with seed 7.
  IBM plan: the Open Plan (IBM Quantum's free plan), confirmed by Joey Messina on 2026-12-08; `session.json` does not record it.
* **Environment:** CPython 3.14.4 (Ubuntu 26.04), numpy 2.5.4, scipy 1.18.1, qiskit 2.6.1,
  qiskit-aer 0.18.2, qiskit-ibm-runtime 0.51.0, matplotlib 3.11.2 (`env/pip-freeze.txt`). Every
  wheel is listed by sha256 in `env/requirements.lock.txt`. The runner refuses a real submission on
  other versions of qiskit and qiskit-ibm-runtime.

## Redaction

One value was redacted for privacy before publication: the IBM Cloud service-instance CRN, three
times in `hardware_run/round1b/session.json`. It identifies the IBM Cloud account and instance; it
is not a credential. On 2026-12-01 it was replaced byte for byte by a placeholder, and the two
commits that had added the evidence were re-made: `0ea5593` replaces `36f84db` (the evidence, with
the new `hardware_run/REDACTIONS.json`) and `7814579` replaces `7655793` (the checksums). The
originals are kept offline by the owner.

* `hardware_run/SHA256SUMS` is the list taken when the evidence was collected and was not changed,
  so its line for `round1b/session.json` gives the original file's sha256, `edc9cc20…`. That is the
  one declared mismatch. `hardware_run/REDACTIONS.json` records it, with the original's size, git
  blob and commit, the redacted file's sha256 (`3737e2b6…`), the placeholder and a sha256
  commitment to the CRN.
* The fields that only `session.json` holds are therefore no longer bound in public to a hash taken
  when the evidence was collected: the ranking of the candidate rings, IBM's job timestamps, usage
  and metrics, and the submission and fetch times. Anyone given the CRN in confidence can put it
  back in place of the placeholder and check that the file's sha256 is `edc9cc20…` again.
* The rest of the git history is published as it was made: the hardware evidence names commit
  `276e82e`, and the run receipt names `2f37282`. Nothing else was redacted for privacy, so the
  record keeps: the owner's e-mail address, as author of the commits up to `7814579` and in one
  review record; a user name and local paths in `as-received/SHA256SUMS`, some research notes and
  review records, and older commits; and two IBM instance names in the received files and three
  review records (DECISIONS.md, item 13).
* **Removed for licensing.** On 2026-12-01 the 23 abstracts in
  `notes/research-2026-11-04/literature_metadata/insp_cites_2411.05915.json` and its `.txt`
  rendering that INSPIRE's CC0 waiver does not cover were replaced by notes naming their source and
  INSPIRE record (NOTICE, section 2b). The saved files, with those abstracts, remain in the git
  history, in the commits `d26c2f8` to `1380285`; an archive of the files, such as the zip deposited
  on Zenodo, does not hold them, but a clone or a git bundle of the history does.

## Credits and authorship

* **Joey Messina** directed the work, made the decisions recorded in DECISIONS.md, adopted the
  round-1b pre-registration and ran the hardware test on 2026-11-23.
* **The round-1 bundle and the Arm N package** were received as downloads on 2026-11-04 and
  2026-11-05. Neither names an author or carries a copyright or licence line.
  Joey Messina made them with Claude (Anthropic), an AI assistant; Anthropic's terms assign to the
  user any rights Anthropic has in its outputs. Confirmed by Joey Messina on 2026-12-08. They are kept
  unchanged in `as-received/`; CHANGES.md lists every change made here to their code, and
  `git diff c9c3d2d -- code/` shows each line.
* **The earlier IBM hardware runs of 2025** that the received code cites are described under
  [Provenance](#provenance).
* **Claude Code (Anthropic).** All code written for this record (the refinements of the received
  code, round 1b's circuits and hardware path, the checks, `run.sh`, `verify.sh` and
  `checksums.sh`), the documents and research notes, every review in `notes/` and both post-run
  checks were made by Claude Code agents under Joey Messina's direction. "Independent" in these
  files means separate code, not a separate party; none of the reviews is by an independent human
  reviewer.
* **A. N. Ciavarella:** the reference experiment and its published data are Ciavarella's and are
  credited as such.
* **IBM Quantum** provided the processor (see [Acknowledgement](#acknowledgement)); the circuits
  were built and sent with **Qiskit** and qiskit-ibm-runtime (see [How to cite](#how-to-cite)).

## Licence

* **Apache-2.0** ([LICENSE](LICENSE)) for the code and documents authored for this record, and for
  `notes/` and the data in `results/` and `hardware_run/`, except the material NOTICE lists (the
  items below, and the quotations of NOTICE section 4); LICENSE states its scope.
* **CC BY 4.0** (https://creativecommons.org/licenses/by/4.0/) stays on the paper's published tables
  and digitized figure values, and on every copy of them here, with attribution to A. N. Ciavarella,
  *String breaking in the heavy quark limit with scalable circuits*, arXiv:2411.05915v2. The main
  copy is `reference_paper/`, whose `SOURCE.md` gives the evidence for that licence;
  [NOTICE](NOTICE) lists every path.
* **Literature metadata.** The arXiv, INSPIRE and Crossref responses and arXiv's abstract page for
  v2 in `notes/research-2026-11-04/literature_metadata/` keep their own terms, which NOTICE
  section 2 gives; the Apache-2.0 grant does not cover them.
* **The received material.** The round-1 bundle and the Arm N package as received (`as-received/`),
  and the files here that keep their text, are also under Apache-2.0: Joey Messina made them with
  Claude (see [Credits and authorship](#credits-and-authorship)). NOTICE section 3 lists those
  files.

## Acknowledgement

We acknowledge the use of IBM Quantum services for this work. The views expressed are those of the
authors, and do not reflect the official policy or position of IBM or the IBM Quantum team.

Both jobs ran on the IBM Quantum processor `ibm_marrakesh` on 2026-11-23. Platform: IBM Quantum,
https://quantum.cloud.ibm.com/, 2026.

The literature survey used arXiv's API: Thank you to arXiv for use of its open access
interoperability.

## How to cite

* **This record:** Joseph L Messina, *A pre-registered hardware test of SU(2) heavy-quark
  string-breaking circuits on ibm_marrakesh (result: FAIL)* (2026), version 1.0.0, Zenodo,
  doi:10.5281/zenodo.24987650 (https://doi.org/10.5281/zenodo.24987650); source at
  https://github.com/Joeyxyxyz/su2hq-string-breaking.
  [CITATION.cff](CITATION.cff) has the full metadata; GitHub shows it under "Cite this repository".
* **The reference experiment:** A. N. Ciavarella, *String breaking in the heavy quark limit with
  scalable circuits*, Phys. Rev. D 111, 054501 (2025), doi:10.1103/PhysRevD.111.054501,
  arXiv:2411.05915. Reuse of the tables in `reference_paper/` keeps their CC BY 4.0 attribution.
* **IBM Quantum:** IBM Quantum, https://quantum.cloud.ibm.com/, 2026.
* **Qiskit**, from its `CITATION.bib`:

```bibtex
@misc{qiskit2024,
      title={Quantum computing with {Q}iskit},
      author={Javadi-Abhari, Ali and Treinish, Matthew and Krsulich, Kevin and Wood, Christopher J. and Lishman, Jake and Gacon, Julien and Martiel, Simon and Nation, Paul D. and Bishop, Lev S. and Cross, Andrew W. and Johnson, Blake R. and Gambetta, Jay M.},
      year={2024},
      doi={10.48550/arXiv.2405.08810},
      eprint={2405.08810},
      archivePrefix={arXiv},
      primaryClass={quant-ph}
}
```
