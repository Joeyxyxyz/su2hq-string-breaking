# Decisions that need Joey

Each item says what has to be decided, what the evidence is, and what is recommended. Nothing here
has been decided on Joey's behalf. What each choice still needs is stated with it:
* round 1 as pre-registered can be run now;
* Amendment 1 is drafted text;
* round 1b has circuits, exact references and a fake-backend rehearsal, but no hardware runner,
  pre-registration or checklist yet.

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
       fails both the 3σ rule and the 0.04 tolerance, at one site: x = 7 is 0.060 off. The paper's
       per-circuit layout randomisation might help there (REPORT.md §5). It is not implemented.
     * Still to write: its hardware path in the runner, its pre-registration and its checklist. A
       null test as in item 5 would need a scrambled circuit added first.
   * **Recommended:** (c), with a new pre-registration written from Amendment 1. Do it before any
     data exists, as the amendment says. Running (a) first is defensible only as a device test.
     The work for (c) is a self-contained follow-up, which can be started on your word.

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
   0.047–0.20 (REPORT.md §5). Amendment 1, item C3, gives the options.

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
     circuits, plus 24 physics and reference circuits. Its physics job repeats cal_0 and cal_1, so
     it has 26 circuits (`candidates/round1b/bundle/inventory.json`).
   * **To choose:** shots per circuit, and whether to add twirl repetitions as the paper did (80
     twirls × 8000 shots per time slice). At that count the quick formula gives about 22 min for
     round 1b's six time slices, if the 640,000 shots cover a whole slice. If they are per circuit,
     it gives about 90 min. Either exceeds the Open Plan's 10 min. At 8000 shots per circuit,
     round 1b costs what round 1 does: about 17 s for the witness job and 75 s for the physics job.

## Account and safety

10. **The IBM key.** You type it yourself into `code/run_on_ibm.py save-account`, at a hidden
    prompt. Do not paste it into chat, a file or a command.
    Claude Code, which prepared this working copy, has not handled it. Approve each hardware
    submission explicitly; the runner also waits for `yes` from a terminal, and no flag skips that.

## Publication (nothing has been created, pushed or uploaded)

11. **Authorship.** The bundle as received names no author. Its checklist is written to you and
    asks you to send results back. For Zenodo and GitHub, who should be credited for the circuits
    and the pre-registration?
12. **Licence.** For the refinements, checks and documents: Apache-2.0? It can cover `as-received/`, the five modules in `code/` and
    `bundle/` only if you wrote them or have their author's permission (item 11). The paper's
    tables in `reference_paper/` and the digitized figure values stay CC BY 4.0, with attribution.
    That is the licence of the arXiv v2 listing, whose abstract page is saved in
    `notes/research-2026-11-04/literature_metadata/`. Crossref lists the APS default licence for
    the journal version, so everything reproduced here comes from the arXiv v2 source.
13. **GitHub repository.** This working copy is a local git repository with no remote. Create a
    public repository and push only on your explicit approval. Name suggestion:
    `su2hq-string-breaking`. The deposit would be every tracked file, including `results/`,
    `bundle/`, `candidates/` and `notes/`. It excludes `.venv/`, `.cache/` and `runs/`, which are
    git-ignored. It would also publish the personal and account details below. Decide before
    pushing which to publish and which to redact.
    * **Your Linux user name and local paths.** They are in the first line of
      `as-received/SHA256SUMS`, in the research notes (`notes/research-2026-11-04/`) and in the
      review record (`notes/review-2026-11-04/`). Some of those paths also name another project's
      folder.
    * **Two IBM instance names.** The bundle as received names two instances that its checklist
      calls yours, and the review record quotes them. They cannot be removed from `as-received/`
      without breaking `as-received/SHA256SUMS`.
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
14. **Zenodo.** A metadata draft can be written when you decide items 1, 11 and 12. Upload only
    on your approval.

## Housekeeping

15. **Location.** The working copy is at `…/math/quantum/su2hq_round1/`, a sibling of your math
    work on the external drive. `~/Downloads/quantum/` is untouched and hash-verified. Keep this
    location, or move it?
16. **The two loose copies** of `README_RUN.md` and `run_on_ibm.py` in `~/Downloads/quantum/` are
    byte-identical to the bundle's own. The loose `run_on_ibm.py` cannot run on its own, because
    its sibling modules are missing. Delete them, or leave them?
17. **Later rounds.** `SamplerV2` is deprecated in qiskit-ibm-runtime 0.50+, though it still works
    in the pinned 0.51.0. Migrating to `executor_sampler.Sampler` is a later-round task.
