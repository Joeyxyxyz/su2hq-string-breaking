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
   * (b) **Round 1 with Amendment 1** (`PREREGISTRATION_AMENDMENT_1.md`). Same circuits, with
     corrected text and defined criteria.
   * (c) **Candidate round 1b** (`candidates/round1b/`). The paper's protocol: U†(θ) before
     measurement, the paper's own SC²-VQE angles, same-depth backward/forward mitigation circuits,
     and the readout calibration inside the physics job.
     * In exact simulation it reproduces the paper's published classical column to max 0.0070
       (rms 0.0021). That is consistent with the column being a ~10⁴-shot sample, which is an
       inference.
     * On the FakeMarrakesh noise model, with the paper's mitigation, it is within 0.022 and
       0.033 of exact at t = 1 and 2, the paper's own level. At t = 3 it is 0.060 off at one
       site, where the paper's per-circuit layout randomisation would probably help (REPORT.md
       §5). That randomisation is not implemented.
     * Still to write: its hardware path in the runner, its pre-registration and its checklist.
   * **Recommended:** (c), with a new pre-registration written from Amendment 1. Do it before any
     data exists, as the amendment says. Running (a) first is defensible only as a device test.
     The work for (c) is a self-contained follow-up, which can be started on your word.

2. **Arm labels.** The pre-registration calls arm A the "reproduction" and arm B the "improvement".
   Arm B matches the paper's own optimum at 12 sites. Arm A is not a point the paper reports. It
   is the angle pair that best fits the classical-simulation column of the paper's Tables I–V under
   round 1's protocol without U† (rms 0.016, reproduced here to 3×10⁻⁷), so it compensates for
   the missing U†. Its vacuum fidelity is 0.957, against 0.99986 for arm B (REPORT.md §3).

   **Recommended:** relabel them (Amendment 1, item A3), or drop arm A in round 1b.

3. **The pass rule.** "Raw or rescaled within 3σ at x = 5..8, t ≤ 3" has three problems:
   * It gives two chances to pass.
   * Raw is not expected to pass on current devices. This is an inference: vacuum subtraction
     removes the depolarizing offset but not the decay. Raw agreement would need an observable
     fidelity ≥ 0.99, against 0.78–0.89 per site at t = 1 in the FakeMarrakesh rehearsal.
   * Its strictness depends on the shot count, because it measures deviations in units of the
     run's own error. With the paper's own error bars, the paper's ibm_torino data fail it at t = 2
     and 3. With round 1's larger 8000-shot errors, deviations of the paper's size (≤ 0.039) could
     pass.

   **Recommended:** pick one primary statistic, the mitigated one. Use an absolute tolerance set
   from the reference's achieved accuracy, e.g. |D − D_ref| ≤ 0.04 at x = 5..8 for t ≤ 3. That is
   the paper's largest deviation from its own classical column there. In the round-1b rehearsal on
   FakeMarrakesh this tolerance holds at t ≤ 2 and fails at t = 3, by 0.060 at one site.
   Amendment 1, item C3, gives the options.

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

6. **Mitigation.** ODR-lite (a double-depth mirror, rescaled by the global return probability)
   versus the paper's operator decoherence renormalization (a same-depth reference circuit). The
   per-site rescaling of Z_x Z_x+1 used for round 1b is this project's reading of the paper's
   Ref. [34]; the paper does not say which operator it rescaled. Results under realistic simulated
   noise are in REPORT.md §5.

   **Recommended:** the paper's form for round 1b.

7. **Calibration in the physics job.** Readout calibration currently runs in the witness job, with
   the physics job submitted later.

   **Recommended:** add cal_0 and cal_1 to the physics job as well: 16,000 more shots, about 6 s of
   QPU time. Round 1b already does this.

8. **Backend.** `ibm_marrakesh` (Heron r2, 156 qubits) is the bundle's default. The paper used
   `ibm_torino` (Heron r1, 133 qubits). Which devices the Open Plan offers today needs your
   account. To list them, after save-account:
   `.venv/bin/python -I -c "from qiskit_ibm_runtime import QiskitRuntimeService as S; print(sorted(b.name for b in S().backends()))"`

   **Recommended:** marrakesh is fine for a reproduction "on the same processor family". State the
   device difference in the write-up.

9. **Budget.**
   * **Round 1** is 250,000 shots. IBM's quick formula (2 s + 0.35 ms per execution, per job)
     gives about 17 s for the witness job and 75 s for the physics job.
   * **The formula's caveat.** IBM states it for jobs without advanced error mitigation, and the
     runner enables twirling and dynamical decoupling, so read the witness job's recorded usage
     before going on.
   * **The allowance.** The Open Plan allows 10 min per rolling 28-day window.
   * **Round 1b** with t = 1..6 has 39 distinct circuits: the same 13 witness and 2 calibration
     circuits, plus 24 physics and reference circuits. Its physics job repeats cal_0 and cal_1, so
     it has 26 circuits (`candidates/round1b/bundle/inventory.json`).
   * **To choose:** shots per circuit, and whether to add twirl repetitions as the paper did (80
     twirls × 8000 shots per time slice).

## Account and safety

10. **The IBM key.** You type it yourself into `code/run_on_ibm.py save-account`, at a hidden
    prompt. Do not paste it into chat, a file or a command.
    Claude Code, which prepared this working copy, has not handled it. Approve each hardware
    submission explicitly; the runner also waits for a typed `yes`, and no flag skips that.

## Publication (nothing has been created, pushed or uploaded)

11. **Authorship.** The bundle as received names no author. Its checklist is written to you and
    asks you to send results back. For Zenodo and GitHub, who should be credited for the circuits
    and the pre-registration?
12. **Licence.** For the refinements, checks and documents: Apache-2.0, as in your 2026-10-29 Zenodo
    record? It can cover `as-received/`, the five modules in `code/` and `bundle/` only if you wrote
    them or have their author's permission (item 11). The paper's tables in `reference_paper/` and
    the digitized figure values stay CC BY 4.0, with attribution.
13. **GitHub repository.** This working copy is a local git repository with no remote. Create a
    public repository and push only on your explicit approval. Name suggestion:
    `su2hq-string-breaking`. The deposit would be every tracked file, including `results/`,
    `bundle/`, `candidates/` and `notes/`. It excludes `.venv/`, `.cache/` and `runs/`, which are
    git-ignored.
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
    in the pinned 0.51.0. Migrating to `executor_sampler.Sampler` is a later-round task. Your
    photonic and AdS/CFT packages are out of scope here.
