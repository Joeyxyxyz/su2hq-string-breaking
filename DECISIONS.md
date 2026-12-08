# Decisions that need Joey

**Note added 2026-12-01.** This is the project's historical decision log, addressed to its owner,
Joey Messina; it is not a set of current instructions. Each item keeps the text it had when it
was written, between 2026-11-04 and 2026-11-11; dated **Outcome** paragraphs, added later, record
what was decided. Round 1b's pre-registration was adopted as drafted on 2026-11-23 (items 1 and
25–28), and its pre-registered hardware test ran on `ibm_marrakesh` the same day, with the result
FAIL ([REPORT_round1b_hardware.md](REPORT_round1b_hardware.md)). Items 12 and 13, and the route of
item 14, were decided on 2026-12-01, and item 11 on 2026-12-08. The other items have no recorded
outcome.

Each item says what has to be decided, what the evidence is, and what is recommended. Nothing here
has been decided on Joey's behalf. What each choice still needs is stated with it:
* round 1 as pre-registered can be run now;
* Amendment 1 is drafted text;
* round 1b has its hardware path in the runner, a draft pre-registration and a checklist; a real
  submission waits until you adopt the draft (items 25–28);
* Arm N (round 2, items 18–24) can be run now through the guarded runner, and its amendment is
  drafted text.

## Before any hardware run

1. **Which experiment goes on the QPU.**
   * (a) **Round 1 exactly as pre-registered** (`bundle/`). It is a valid hardware test of its own
     circuits. It is not a reproduction of the paper's measurement: it omits U†(θ) (COMPARISON.md §3).
     On the paper's own published data its pass rule already fails at t = 2 and 3.
     On the FakeMarrakesh noise model it fails for both arms at every t ≤ 3, and its mitigation
     (ODR-lite) overshoots to values above 1 (REPORT.md §5).
   * (b) **Round 1 with Amendment 1's items A to C** (`PREREGISTRATION_AMENDMENT_1.md`). Same
     circuits, with corrected text and defined criteria. The runner does not yet compute C3's
     alternatives (the 0.04 tolerance, the meson number). Round 1's physics job does not yet
     include cal_0 and cal_1 (item 7). Amendment 1's items D1 to D5 change the circuits. Option (c)
     implements D1 to D4, but not D5.
   * (c) **Candidate round 1b** (`candidates/round1b/`). The paper's protocol: U†(θ) before
     measurement, the paper's own SC²-VQE angles, same-depth backward/forward mitigation circuits,
     and the readout calibration inside the physics job. The pre-registration put forward-backward
     ODR out of scope for round 1 ("round 2 if needed"). Round 1b has one arm, runs to t = 6 and
     has no scrambled control.
     * In exact simulation, over t = 1..6, it reproduces the paper's published classical column to
       max 0.0070 (rms 0.0019; `results/candidate/candidate_check.json`). That is consistent with
       the column being a sample of about 1.3×10⁴ shots per circuit, which is an inference.
     * Its rehearsal on the FakeMarrakesh noise model used paper-style ODR, with no twirling,
       dynamical decoupling, TREX or layout randomisation. At x = 5..8 it is 0.022 and
       0.033 off at t = 1 and 2, against the paper's 0.014 and 0.028 on hardware. At t = 3 it
       fails both the 3σ rule and the 0.04 tolerance, at one site: x = 7 is 0.060 off (0.080 in the
       runner's own 16,000-shot rehearsal, item 27). The paper's per-circuit layout randomisation
       might help there (REPORT.md §5). It is not implemented.
     * Its hardware path is built: `submit-round1b`, `fetch --job round1b` and `analyze-round1b`,
       after round 1's witness job. The draft pre-registration is
       `preregistration/PREREGISTRATION_round1b.md`, written from Amendment 1, and the checklist
       `candidates/round1b/bundle/README_RUN.md` (items 25–28). A null test as in item 5 would
       need a scrambled circuit added first.
   * **Recommended:** (c). Adopt its draft pre-registration before any data exist (item 25), then
     follow the checklist. Running (a) first is defensible only as a device test.

   **Outcome (2026-11-23):** (c). Round 1b's pre-registration was adopted as drafted (items 25–28)
   and committed at `276e82e`. Round 1's witness job ran unchanged on `ibm_marrakesh` and passed,
   and the round-1b job followed on the same ring. Its pre-registered result is FAIL: 0.092 > 0.06
   at t = 3, site x = 7 (item 28; [REPORT_round1b_hardware.md](REPORT_round1b_hardware.md)).
   Neither (a) nor (b) was run: in this project round 1's physics job and Arm N never went to
   hardware, and round 1's 15 witness and calibration circuits ran only as round 1b's witness job.

2. **Arm labels.** The pre-registration calls arm A the "reproduction" and arm B the "improvement".
   Arm B matches the paper's own optimum at 12 sites. Arm A is not a point the paper reports. It
   is the angle pair that best fits the classical-simulation column of the paper's Tables I–V under
   round 1's protocol without U† (rms 0.016, reproduced here to 3×10⁻⁷), so it compensates for
   the missing U†. Its vacuum fidelity is 0.957, against 0.99986 for arm B (REPORT.md §3).

   **Recommended:** relabel them (Amendment 1, item A3). Round 1b already has no arm A: it uses only
   the paper's angles.

3. **The pass rule.** "Raw or rescaled within 3σ at x = 5..8, t ≤ 3" has three problems:
   * It gives two chances to pass.
   * Raw is not expected to pass on current devices. This is an inference: vacuum subtraction
     removes the depolarizing offset but not the decay. Raw agreement within 3σ at the boundary
     sites would need an observable fidelity of about 0.98–0.99. In the FakeMarrakesh rehearsal it
     is 0.78–0.89 per site at t = 1.
   * Its strictness depends on the error bars, because it measures deviations in units of the
     run's own error. With the paper's own error bars (0.004–0.012 at x = 5..8, t ≤ 3), the
     paper's ibm_torino data fail it at t = 2 and 3. In the FakeMarrakesh rehearsal, round 1's raw
     8000-shot errors are about the same size (0.004–0.007). Against them the paper's deviations at
     t = 2 and 3 would also fail (|z| 4.5 and 5.4 at x = 8, arm A). Round 1's rescaled (ODR-lite)
     errors are 1.6–2.9 times the raw ones at t = 1..3, because ODR-lite divides by √P_return.
     Against those, deviations of the paper's size (≤ 0.039) could pass.

   **Recommended:** pick one primary statistic, the mitigated one. Use an absolute tolerance set
   from the reference's achieved accuracy, e.g. |D − D_ref| ≤ 0.04 at x = 5..8 for t ≤ 3. That is
   the paper's largest deviation from its own classical column there, 0.039, rounded up. In the
   round-1b rehearsal on FakeMarrakesh this tolerance holds at t ≤ 2. It fails at t = 3, where one
   site, x = 7, is 0.060 off. For round 1 the same tolerance fails at every t ≤ 3 in its own
   FakeMarrakesh rehearsal: ODR-lite is 0.40–1.09 off, and the exploratory per-site rescaling
   0.047–0.20 (REPORT.md §5). Amendment 1, item C3, gives the options. For round 1b, whose shot
   noise is known in advance, item 28 weighs 0.04 against 0.06.

4. **The error bars.** The as-received bootstrap holds the readout calibration fixed, which
   understates the errors at the boundary sites. How much depends on the readout error:
   * ×1.27–1.34 at x = 5, t = 1 in the synthetic rehearsal, with 2% readout error;
   * at most ×1.11 at the boundary sites, and ×1.20 at any site, on the FakeMarrakesh rehearsal.

   **Recommended:** resample the calibration too (implemented as a
   separate, labelled column) and make that the pre-registered error.

5. **The scrambled control.** In simulation, under global depolarizing noise, it labels a
   50%-depolarized device "OK" 96% of the time, and a fully depolarized one 20% of the time.

   **Recommended:** keep it only as a null test for spurious boundary structure (the score is now
   defined), and drop its χ² verdict.

6. **Mitigation.** ODR-lite (a double-depth mirror; every site is divided by the square root of
   the mirror's global return probability) versus the paper's operator decoherence renormalization
   (a same-depth reference circuit). The per-site rescaling of Z_x Z_x+1 used for round 1b is this
   project's reading of the paper's Ref. [34] in arXiv v2 (Farrell, Illa, Ciavarella, Savage, PRX
   Quantum 5, 020315 (2024)). The paper does not say which operator it rescaled. Results on the
   FakeMarrakesh noise model are in REPORT.md §5.

   **Recommended:** the paper's form for round 1b.

7. **Calibration in the physics job.** Readout calibration currently runs in the witness job, with
   the physics job submitted later.

   **Recommended:** add cal_0 and cal_1 to the physics job as well: 16,000 more shots, about 6 s of
   QPU time by IBM's quick formula (item 9). Round 1b already does this.

8. **Backend.** `ibm_marrakesh` (Heron r2, 156 qubits) is the bundle's default. The paper used
   `ibm_torino` (Heron r1, 133 qubits). The revisions and qubit counts come from
   qiskit-ibm-runtime 0.51.0's FakeMarrakesh and FakeTorino configurations. The paper says only
   "Heron". Which devices the Open Plan offers today needs your account. To list them, after
   save-account:
   `.venv/bin/python -I -c "from qiskit_ibm_runtime import QiskitRuntimeService as S; print(sorted(b.name for b in S().backends()))"`

   **Recommended:** marrakesh is fine for a reproduction "on the same processor family". State the
   device difference in the write-up.

9. **Budget.**
   * **Round 1** is 250,000 shots. IBM's quick formula (2 s + 0.35 ms per execution, per job)
     gives about 17 s for the witness job and 75 s for the physics job.
   * **The formula's caveat.** IBM states it for jobs without advanced error mitigation, and the
     runner enables twirling and dynamical decoupling, so read the witness job's recorded usage
     before going on. A recorded usage of 0 may mean that IBM has not finished counting. `fetch` then says to
     run it again in a few minutes.
   * **The allowance.** The Open Plan allows 10 min per rolling 28-day window.
   * **Sources.** The formula, its caveat and the allowance are from IBM's guides "Estimate job run
     time" and "Max execution time", as read on 2026-11-04. They are not saved here. The URLs are
     in `notes/research-2026-11-04/code_audit.md`.
   * **Round 1b** with t = 1..6 has 39 distinct circuits: the same 13 witness and 2 calibration
     circuits, plus 24 physics and reference circuits. Its own job repeats cal_0 and cal_1, so
     it has 26 circuits (`candidates/round1b/bundle/inventory.json`).
   * **To choose:** shots per circuit, and whether to add twirl repetitions as the paper did (80
     twirls × 8000 shots per time slice). At that count the quick formula gives about 22 min for
     round 1b's six time slices, if the 640,000 shots cover a whole slice. If they are per circuit,
     it gives about 90 min. Either exceeds the Open Plan's 10 min. At 8000 shots per circuit,
     round 1b would cost what round 1 does: about 17 s for the witness job and 75 s for its own job.
     The draft pre-registration sets 16,000 (item 26): about 148 s for its own job.

## Account and safety

10. **The IBM key.** You type it yourself into `code/run_on_ibm.py save-account`, at a hidden
    prompt. Do not paste it into chat, a file or a command.
    Claude Code, which prepared this working copy, has not handled it. Approve each hardware
    submission explicitly; the runner also waits for `yes` from a terminal, and no flag skips that.

## Publication (written before any release; outcomes of 2026-12-01 added)

When items 11–14 were written, nothing had been created, pushed or uploaded, and that was still so
on 2026-12-01, when Joey decided items 12 and 13 and the route of item 14: the GitHub repository is
to be `Joeyxyxyz/su2hq-string-breaking`, and the Zenodo deposit a `git archive` of a tag of it,
uploaded by Joey, not a zip of the working folder. Item 11 was answered on 2026-12-08.

11. **Authorship.** The bundle as received names no author. Its checklist is written to you and
    asks you to send results back. For Zenodo and GitHub, who should be credited for the circuits
    and the pre-registration?

    **Outcome (2026-12-08).** Joey Messina made them with Claude (Anthropic), an AI assistant;
    Anthropic's terms assign to the user any rights Anthropic has in its outputs. Confirmed by Joey
    Messina on 2026-12-08.
    The licence of item 12 therefore extends to the received material. Before that answer, checked on
    2026-12-01, no received file or zip member names an author or carries a copyright or licence
    line. The received files also mention earlier work, the "2025 runs" on IBM hardware and a
    retired "1.5-2.5 GeV" claim, answered on the same date:
    They were Joey Messina's own experiments on IBM Quantum hardware in 2025, a project carried out
    by Joey Messina with Grok (xAI); Claude (Anthropic) audited the work near its end, before the
    first Zenodo upload in July 2025. They are reported in Zenodo records 10.5281/zenodo.15763702
    (July 2025; IBM Quantum Classic, 3 to 127 qubits; mass gaps given as 0.5-2.3 GeV) and
    10.5281/zenodo.17370031 (October 2025; IBM Brisbane, 127 qubits; glueball masses given as
    1.85-2.30 GeV). The "1.5-2.5 GeV" claim refers to those physical-unit masses, which were read
    from measured bitstrings; the Arm N pre-registration retires it. Confirmed by Joey Messina on
    2026-12-08.

12. **Licence.** For the refinements, checks and documents: Apache-2.0? It can cover `as-received/`, the five modules in `code/` and
    `bundle/` only if you wrote them or have their author's permission (item 11). The paper's
    tables in `reference_paper/` and the digitized figure values stay CC BY 4.0, with attribution.
    That is the licence of the arXiv v2 listing, whose abstract page is saved in
    `notes/research-2026-11-04/literature_metadata/`. Crossref lists the APS default licence for
    the journal version, so everything reproduced here comes from the arXiv v2 source.

    **Outcome (2026-12-01):** Apache-2.0 for the code and documents authored for this record
    (`LICENSE`; it also covers `notes/`, apart from the literature metadata of NOTICE section 2, and
    the data in `results/` and `hardware_run/`). The paper's tables and digitized values, and every
    copy of them in this repository, stay CC BY 4.0 with attribution; `NOTICE` lists each of those
    paths. `CITATION.cff` says how to cite the record. Whether the licence can also cover
    `as-received/` and the material taken from it (the received parts of `code/`, and `bundle/` and
    `bundle_armN/`) waited on item 11; on 2026-12-08 it was settled: Apache-2.0 covers them too
    (NOTICE section 3). On 2026-12-01 the owner confirmed that Apache-2.0 also covers
    `notes/`, apart from that literature metadata, and the data in `results/` and `hardware_run/`.
    The owner also chose to remove from
    `notes/research-2026-11-04/literature_metadata/insp_cites_2411.05915.json` and its `.txt`
    rendering the 23 INSPIRE abstracts that INSPIRE's CC0 waiver does not cover (NOTICE 2b; they
    remain in the history, item 13), and to keep the saved arXiv abstract page as the evidence of
    the v2 licence (NOTICE 2d).

13. **GitHub repository.** This working copy is a local git repository with no remote. Create a
    public repository and push only on your explicit approval. Name suggestion:
    `su2hq-string-breaking`. The deposit would be every tracked file, including `results/`,
    `bundle/`, `candidates/` and `notes/`. It excludes `.venv/`, `.cache/` and `runs/`, which are
    git-ignored. It would also publish the personal and account details below. Decide before
    pushing which to publish and which to redact.
    * **Your Linux user name and local paths.** They are in the first line of
      `as-received/SHA256SUMS`, in the research notes (`notes/research-2026-11-04/`) and in the
      review record (`notes/review-2026-11-04/`). The Arm N review record
      (`notes/review-2026-11-05/`) has its local paths shortened to placeholders. Some of those paths also name another project's
      folder.
    * **Two IBM instance names.** The bundle as received names two instances that its checklist
      calls yours, and the review record quotes them. The Arm N zip carries the same round-1 files,
      so it names them too. They cannot be removed from `as-received/` without breaking
      `as-received/SHA256SUMS`.
    * **Your CRN.** `hardware_run/` is not git-ignored. Once committed, it puts `session.json` and
      the CRN pinned there into the deposit. The CRN is also recorded with each job. A CRN identifies
      your IBM Cloud account and instance. Decide on the CRN before you hash `hardware_run/`,
      because editing `session.json` afterwards breaks its hash.
    * **The git history.** A push publishes every commit, not only the current files. Every
      commit names you, with your e-mail address, as author and committer. Older commits also hold
      this machine's paths, user name included: `env/pip-freeze.txt` before bb3a70a, the `results/`
      of b7b363c, and the `.venv` and `.cache` symlinks of e10b149. Older versions of `code/` name
      the two instances. Redacting a file now does not remove its older versions. Rewriting the
      history changes the commit hashes. The documents cite some of them, such as `c9c3d2d`.
      `./verify.sh` compares the tree with the commit that `results/RUN_RECEIPT.json` records, so
      a clone of the rewritten history fails it until a new run. Decide on the history before the
      first push.

    **Outcome (2026-12-01):**
    * **The CRN.** `hardware_run/` was hashed and committed with the CRN on 2026-11-23, before the
      CRN had been decided: in `36f84db`, with `CHECKSUMS.sha256` updated in `7655793`. On
      2026-12-01, before any push, those two commits were re-made as `0ea5593` and `7814579`, with
      the CRN's three occurrences in `hardware_run/round1b/session.json` replaced by a placeholder.
      `hardware_run/SHA256SUMS` is unchanged and still lists the original file's sha256.
      `hardware_run/REDACTIONS.json` declares that one mismatch and records the original file's
      sha256, size, git blob and commit, with a sha256 commitment to the CRN; `./verify.sh` accepts
      that mismatch and no other. The original commits are kept offline, outside this repository.
    * **The history.** Kept as it is, because the hardware job record and the run receipt name
      `276e82e` and `2f37282`, which a rewrite would change. So a push publishes everything listed
      above except the CRN, in the current files or in the history: the e-mail address as the
      author of every commit up to `7814579`, the user name and local paths and the two instance
      names; it also publishes, in the commits `d26c2f8` to `1380285`, the 23 INSPIRE abstracts
      removed from the current files on 2026-12-01 (item 12). Commits from `102942c` on use a
      GitHub noreply address.
    * **The repository.** `Joeyxyxyz/su2hq-string-breaking` on GitHub. It had not been created on
      2026-12-01; it is created and pushed only on Joey's approval.

14. **Zenodo.** A metadata draft can be written when you decide items 1, 11 and 12. Upload only
    on your approval.

    **Outcome (2026-12-01):** the deposit will be the `git archive` zip of the tag `v1.0.0`
    (version 1.0.0, as in `CITATION.cff`), with a git bundle of its history if Joey chooses, the
    resource type Dataset and the licence Apache-2.0, and CC BY 4.0 for the paper's tables where the
    form allows. The upload is Joey's; on 2026-12-01 nothing was tagged or uploaded yet.

## Housekeeping

15. **Location.** The working copy is at `…/math/quantum/su2hq_round1/`, a sibling of your math
    work on the external drive. This work has not changed `~/Downloads/quantum/`. As of 2026-11-05
    its round-1 zip is no longer there; `as-received/` keeps the copy received, and every other
    file there still matches its hash. Keep this location, or move it?
16. **The two loose copies** of `README_RUN.md` and `run_on_ibm.py` in `~/Downloads/quantum/` are
    byte-identical to the bundle's own. The loose `run_on_ibm.py` cannot run on its own, because
    its sibling modules are missing. Delete them, or leave them?
17. **Later rounds.** `SamplerV2` is deprecated in qiskit-ibm-runtime 0.50+, though it still works
    in the pinned 0.51.0. Migrating to `executor_sampler.Sampler` is a later-round task.

## Round 2 (Arm N)

REPORT_armN.md has the evidence; `PREREGISTRATION_armN_AMENDMENT_1.md` is the draft the items
refer to.

18. **Whether Arm N goes on the QPU, and how.**
    * (a) **As pre-registered.** As written, its pass rule fails a faithful device: a perfect one
      puts the α = 1 interior 12.7–13.8σ from the required 0. It can pass only a device that misses
      the circuits' α = 1 value, such as one whose P1 Y P1 rotation is 25% short, so a PASS would
      count against the device. Its code, `armN.py`, applies a different rule and turns ODR-lite
      on when round 1's `physics_counts.json` is in the folder. Its verdict then depends on files,
      not on the device (REPORT_armN.md §4).
    * (b) **With the draft amendment adopted first.** Same circuits and job. The primary test asks
      whether the device follows the commanded α-dependence (an affine fit at t = 2 and 3). A
      perfect device passes it in 3 of 3 rehearsals, and the FakeMarrakesh snapshot passes it with
      damping c = 0.63–0.69. It tests the α-dependence only: a device with a mis-set state
      preparation can pass it too (REPORT_armN.md §4). It is a device test, about 86 s of QPU time
      by IBM's quick formula, after a validated witness job.
    * (c) **Not at all.** No hardware outcome can confirm or refute the MNF hypothesis as stated
      (item 21), so the run adds only a device benchmark.

    **Recommended:** (b) if a device benchmark of the α-sweep is wanted, otherwise (c). Not (a).
    Whatever is chosen, submit it from your own terminal, in the `--workdir` of a validated witness
    job: round 1's, or a new attempt's (REPORT_armN.md §7).

19. **The numbers and the rule (amendment A2, B, C).** The table in PREREGISTRATION_armN.md is
    continuous-time; the circuits give 0.642, 0.485, 0.303, 0.140, 0.028 at t = 3. "Consistent with
    0" at α = 1 fails a perfect device and passes a mis-set one. "Monotone within errors" passes
    70.5% of the time for a device with no α dependence. The boundary floor of 0.7 is a
    device-quality threshold.

    **Recommended:** adopt A2, B1, B2, C1 and C2 together (they are one package; the amendment
    says which items stand alone), with C3, before any data exist.

20. **Calibration and the α = 0 circuits (amendment D1, D2).** Arm N's readout correction uses the
    witness job's cal_0 and cal_1, which may be hours or days older. `results_armN.json` records
    the calibration's age from the two jobs' start times once both are fetched, and otherwise
    only the time between their submissions, which leaves out each job's queue wait. Adding cal_0
    and cal_1 to the Arm N job costs about 6 s; the runner does not do it yet. The six α = 0
    circuits repeat round 1's arm-A circuits; dropping them saves about 17 s.

    **Recommended:** submit Arm N right after the witness job, and keep the α = 0 circuits as a
    same-job anchor. Adding the calibration is better still, but it changes the job: say if you want
    it implemented.

21. **What the hypothesis can claim.** "The P1 channel is the sole interior string-fission
    mechanism" is true of H(α) by construction, and the circuits fix H(α). The α = 1 interior
    (0.028) is the string circuit's interior charge from the ansatz's P1 Y P1 rotation (0.055)
    minus the vacuum reference's (0.027), and α touches neither. Even with that rotation removed it
    would be −0.027, not 0, so "consistent with 0" is not repaired by also nullifying the ansatz.
    The "NullopMathGuide" definitions the pre-registration cites are not in the package.

    **Recommended:** describe Arm N as a device test of an α-modified circuit family, not as
    evidence for MNF, hadronization or SU(2) physics at α ≠ 0. For a deposit, cite or include the
    NullopMathGuide definitions.

22. **The angles.** "Paper basin" is round 1's arm A (item 2). If Arm N should say anything about
    the paper's experiment, it needs U†(θ) and the paper's angles: round 1b's protocol (item 1c).
    With the paper's angles and no U†, the α = 1 interior at t = 3 is −0.049.

    **Recommended:** relabel θ as round 1's arm A (amendment A1). A paper-protocol Arm N would be
    a new experiment; it can be built on your word.

23. **Mitigation.** `armN.py` applied ODR-lite whenever a round-1 `physics_counts.json` was in the
    folder, which the pre-registration does not mention. Round 1 found ODR-lite biased (REPORT.md
    §5). The refined analysis never applies it.

    **Recommended:** no mitigation for Arm N unless it is pre-registered with its own circuits
    (amendment C4).

24. **The Arm N downloads.** The five files in `~/Downloads/quantum/armN/` are byte-identical to
    `as-received/downloads_quantum/armN/`. The loose `armN.py` and `make_bundle_armN.py` cannot run on
    their own: their sibling modules are only in the zip. Unpacked into a folder that holds round 1's
    `manifest_verified.json` (round 1's `--workdir`, where the package's README sends them),
    `armN.py submit` would send the job without the submission guard, and `python armN.py` with no
    arguments would overwrite `armN_counts.json` with synthetic counts. Delete them, or leave them?

## Round 1b (the paper's protocol)

`preregistration/PREREGISTRATION_round1b.md` is the draft the items refer to; REPORT.md §5 has the
rehearsals and `results/candidate/round1b_check.json` the simulations quoted here. The simulated
"faithful device" has noise that the analysis removes exactly: global depolarizing noise with keep
factors between the lowest and the median of the FakeMarrakesh rehearsals' (0.80, 0.65, 0.55 at
t = 1, 2, 3), and link-dependent readout errors. It is not the FakeMarrakesh noise model, whose
site-dependent noise the analysis does not remove exactly.

25. **Adopt the round 1b pre-registration, or change it first.** The draft fixes the circuits (by
    hash), the paper's angles, readout correction from the job's own calibration, per-site ODR from
    the same-depth reference circuits, and one rule: at t = 1, 2 and 3, every |D_x − D_x^exact| at
    x = 5..8 is at most 0.06 (item 28). The raw values, the stricter 0.04 reading, the 3σ reading,
    the meson number, the mirror-averaged profile and t = 4..6 are reported without a verdict.
    * **What `submit-round1b` requires before a real submission.**
      * The file reads `Status: ADOPTED <date> by <name>` on its third line.
      * It is committed in this repository, byte for byte as it is, and so is every module
        `code/*.py`, the exact reference and the paper's tables.
      * The job's folder is `hardware_run/` or a folder below it.
      * It names the backend the job goes to and carries the runner's parameters.
      * The software is the pinned one.
    * **`check-round1b --workdir`** runs these checks on their own, before any QPU time is used
      (checklist step 0). `export-isa --job round1b` runs them again in step 2, with the folder and
      the backend `rings` chose, still before the witness job.
    * **What the job record keeps.** The file's sha256 and commit, the hashes of the code, and how
      the ring was chosen.
    * **The label.** `analyze-round1b` labels its verdict "NOT as pre-registered" if the file, the
      runner's parameters or the code changed after submission. It does the same if the ring was
      chosen by hand, or if another round-1b job sent earlier, under any pre-registration, is not
      recorded as ended without results: only the first round-1b job sent can count. It looks in
      `hardware_run/` and every folder below it for a job whose results were fetched, one never
      fetched, and a submission that may have reached IBM; a `session.json` it cannot read, or a
      folder it cannot list, counts as such a job. A rehearsal's analysis does not look there.
      Editing the file for a later attempt labels the first job NOT as pre-registered too, when it
      is analysed again: analyse it and commit its folder first.
    * **Changes.** Changing the rule or the shots means changing the runner too. It also means
      updating `verify.sh`'s expected numbers and the documents, and a new
      `./run.sh --with-asis-noise`, all before adoption; that can be done on your word. Changing
      the backend's name needs none of that: `verify.sh` accepts the file with another backend's
      name (one word, as `ibm_fez`) when nothing else but its status line differs from the copy
      the run checked.

    **Recommended:** adopt it with your choices on items 26 to 28, before any round-1b data exist.
    The checklist's step 0 has the commands.

    **Outcome (2026-11-23):** adopted as drafted, with the drafted choices of items 26 to 28. Only
    the status line changed. It reads `Status: ADOPTED 2026-11-23 by Joey Messina`, and the rest of
    the text has been fixed since `2f37282` (2026-11-11). The adoption commit, `276e82e`, has the
    commit time 18:34:29Z, which is self-reported: git takes it from the committer's clock. IBM
    created the witness job at 19:19:08Z and the round-1b job at 19:23:28Z, about 45 and 49 minutes
    later. The pre-registration is recorded in this repository's git history only, and is not
    publicly time-stamped. The job record keeps the file's sha256 and commit, the code's hashes and
    how the ring was chosen, and `analyze-round1b` labelled the verdict pre-registered, with no
    deviation and no earlier round-1b job in `hardware_run/` (it reads local records only). The
    verdict is FAIL (item 28). After the run, two re-implementations of the analysis, written by
    Claude Code agents, gave the same numbers from the raw counts
    (`notes/round1b-hardware-2026-11-23/`); "independent" there means separate code, not a separate
    party.

26. **Shots.** The job's shots set how well the rule tells devices apart.
    * At 8000 shots per circuit, a device as accurate as the paper's passes the drafted rule in
      87% of simulated runs; at 16,000 in 93.5%.
    * A faithful device passes in every run at either count. A device 1.5 times as far off as the
      paper passes in 49% at either count.
    * By IBM's quick formula the round-1b job costs about 75 s at 8000 shots, 148 s at 16,000 and
      293 s at 32,000. The witness job adds 17 s.

    **Recommended:** 16,000, as drafted: about 2.7 min of the Open Plan's 10 min per 28 days, with
    both jobs.

    **Outcome (2026-11-23):** 16,000, as drafted. IBM recorded 15 s of QPU time for the witness job
    and 123 s for the round-1b job; the quick formula gave 17 s and 148 s. The job record does not
    say which plan the instance is on: the Open Plan (IBM Quantum's free plan), confirmed by Joey
    Messina on 2026-12-08.

27. **Backend, and what round 1b leaves out.** The draft names `ibm_marrakesh` (Heron r2); the
    paper used `ibm_torino` (Heron r1). Item 8's command lists what your account offers once
    `save-account` has run (checklist step 1); before adopting, the instance's page on
    quantum.cloud.ibm.com shows which backends it can use. Round 1b
    has no layout randomisation (the paper randomised the site-to-qubit map per circuit) and no
    null test; each needs new circuits and a new draft.
    * **The FakeMarrakesh snapshot sits near the tolerance at t = 3, at one site, x = 7.**
      * Through the runner at 16,000 shots it is 0.080 off and fails the drafted rule.
      * An earlier 8000-shot sample of the same noise model is 0.0597 off. It passes the drafted
        rule, failing only the 0.04 and 3σ readings.
      * The two differ by shot noise alone.
    * **The 16,000-shot sample is not left/right symmetric,** as the exact profile is: at t = 3,
      D_6 − D_7 = −0.094 ± 0.011. Site-dependent noise on the one ring is the likely cause.
    * **The mirror average.** Averaging each site with its mirror image (x with 13 − x) gives δ =
      0.015, 0.012 and 0.033 at t = 1, 2, 3. The analysis reports that average without a verdict.

    **Recommended:** `ibm_marrakesh`, or `ibm_torino` if it is offered and you prefer the paper's
    device: edit the backend line before adopting, and use that backend in every command of the
    checklist. Run without layout randomisation, and keep the
    rule per site as drafted. Gating on the mirror average instead is defensible, as a stand-in for
    layout randomisation, but it hides exactly the asymmetry that the per-site ODR fails to
    correct; it can be switched on your word, before adoption.

    **Outcome (2026-11-23):** `ibm_marrakesh`, as drafted, with no layout randomisation and the
    rule per site; the mirror average was not gated.
    * **The ring** was the ranking's first: qubits [105, 106, 107, 108, 109, 118, 129, 128, 127,
      126, 125, 117]. The checklist's step 2 asks for a first ring whose worst readout error, as the
      backend reports it, is below 0.05. The chosen ring's was 0.0608, and all five candidates that
      day were at or above 0.05. The pre-registration only ranks such rings last, so this is a gap
      in following the checklist, not a deviation from the pre-registration. The witness measured
      at most 0.0286 on this ring.
    * **The rehearsal.** The FakeMarrakesh rehearsals ran on another ring, [11, 12, 13, 14, 15, 19,
      35, 34, 33, 32, 31, 18], which shares no qubit with this one. They anticipated the circuit
      position of the failure, x = 7 at t = 3, not these qubits. Their excess was mostly odd under
      the string's reflection. On hardware, x = 6 and 7 are +0.024 and +0.092 off at t = 3: the
      excess is mostly even, which nothing here anticipated or explains.
    * **The mirror average,** an ungated diagnostic, is 0.011, 0.015 and 0.058 at t = 1, 2, 3. It
      removes only the odd part, and is not evidence of accuracy.
    * **Other differences from the paper's protocol:** 32 randomizations of 500 shots per circuit
      against 80 twirls × 8000 shots per time slice; tensored pair readout inversion against TREX;
      per-site ODR on Z_x Z_x+1, this project's reading of the paper's Ref. [34]; angles recomputed
      from Eq. (7), since the paper does not print them; times up to t = 6, where the paper goes to
      t = 13; and Heron r2 against the paper's `ibm_torino` (Heron r1).

28. **The tolerance.** The paper's own data deviate from its classical column by up to 0.039 at
    these sites and times. On the faithful device this job's shot noise adds 0.007–0.013 per point
    at 16,000 shots. The FakeMarrakesh rehearsal's bootstrap errors there are 0.005–0.013.
    Pass rates at 16,000 shots for the drafted tolerance and two alternatives:

    | device | ≤ 0.06 (drafted) | ≤ 0.04 | ≤ 0.04 + 2σ |
    |---|---|---|---|
    | faithful, exact on average | 100% | 99% | 100% |
    | as far off as the paper's data | 93.5% | 44% | 98% |
    | 1.5 times as far off | 49% | 3.5% | 69% |

    * **What "as far off as the paper's data" means.** The faithful device's mitigated values carry
      the paper's published deviations from its classical column, site by site, taken as exact.
      The 93.5% hinges on one point, t = 3 and x = 8 (−0.039; the paper's own error there is 0.008).
      Moved by that error either way, the rate is 82% to 99%. A device with the paper's δ(t) at
      every gated site passes in 84%.
    * **0.06 (drafted).** A FAIL is evidence that the device, run on one fixed ring with this
      mitigation, is less accurate than the paper's layout-randomised run. It can come from
      site-dependent noise on that ring. A PASS does not show the device is as accurate. One
      tolerance gates three times: at t = 1 and 2, where the paper's δ is 0.014 and 0.028, 0.06
      allows about 4 times and twice the paper's deviation. A device 3 times as far off as the
      paper at t = 1 still passes in 93% of runs. Tolerances per time would be stricter early.
    * **0.04.** A PASS is strong evidence of accuracy at the paper's level or better, but a device
      exactly as accurate as the paper's fails more often than not.
    * **0.04 + 2σ** (each point's own bootstrap error σ). It is the most lenient, and its
      strictness depends on the error bars again: a noisier device gets more slack.

    **Recommended:** 0.06 for a test that a reproduction should pass, and 0.04 reported beside it,
    as drafted. Choose 0.04 as the rule if a PASS should mean "at least as accurate as the paper".

    **Outcome (2026-11-23):** 0.06 as the rule, with 0.04 reported beside it, as drafted. On
    hardware δ = 0.014, 0.028 and 0.092 at t = 1, 2, 3, so the result is FAIL by the absolute rule:
    0.092 > 0.06 at t = 3, where site x = 7 reads 0.750 against an exact 0.657. The 0.04 reading
    fails at t = 3 only. As this item says, a FAIL is evidence that the device, on one fixed ring
    with this mitigation, was less accurate here than the paper's layout-randomised run. The FAIL
    concerns this device, ring and mitigation, not the paper's physics. Against the paper's
    `ibm_torino` data, the largest deviation per time is of similar size at t = 1 and 2 (0.014 and
    0.028 in both), though not site by site, and 2.4 times the paper's at t = 3 (0.092 against
    0.039), on a different device and ring and with different mitigation.
