# Decisions that need Joey

Each item says what has to be decided, what the evidence is, and what is recommended. Nothing here
has been decided on Joey's behalf. Everything that depends on these decisions has been prepared,
so each choice is one step away.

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
     measurement, the paper's own SC²-VQE angles, and same-depth backward/forward mitigation
     circuits. In exact simulation it reproduces the paper's published classical column to within
     that column's own shot noise.
   * **Recommended:** (c), with a new pre-registration written from Amendment 1. Do it before any
     data exists, as the amendment says. Running (a) first is defensible only as a device test.

2. **Arm labels.** The pre-registration calls arm A the "reproduction" and arm B the "improvement".
   Arm B matches the paper's own optimum at 12 sites. Arm A matches nothing in the paper. It is
   the least-squares fit of round 1's protocol without U† to the paper's Tables I–V, reproduced
   here to 3×10⁻⁷. Its vacuum fidelity is 0.957, against 0.99986 for arm B (REPORT.md §3). **Recommended:** relabel
   them (Amendment 1, item A3), or drop arm A in round 1b.

3. **The pass rule.** "Raw or rescaled within 3σ at x = 5..8, t ≤ 3" has three problems:
   * It gives two chances to pass.
   * Raw cannot pass on any real device. Vacuum subtraction removes the depolarizing offset but
     not the decay itself.
   * It is stricter than the reference achieved. The paper's ibm_torino data, with 80× more shots,
     fail it at t = 2 and 3.

   **Recommended:** pick one primary statistic (the mitigated one). Set the tolerance from the
   paper's achieved accuracy, for example |ΔD| ≤ 0.04 at t ≤ 3. Alternatively keep 3σ but declare
   in advance that a FAIL at paper-level quality is expected. Amendment 1, item C3, gives the options.

4. **The error bars.** The as-received bootstrap holds the readout calibration fixed, so the quoted
   errors are up to about 1.3× too small at the boundary sites. **Recommended:** resample the
   calibration too (implemented as a separate, labelled column) and make that the pre-registered
   error.

5. **The scrambled control.** It labels a 50%-depolarized device "OK" 96% of the time, and a fully
   depolarized one 20% of the time. **Recommended:** keep it only as a null test for spurious
   boundary structure (the score is now defined), and drop its χ² verdict.

6. **Mitigation.** ODR-lite (a double-depth mirror, rescaled by the global return probability)
   versus the paper's operator decoherence renormalization (a same-depth reference, applied per
   site). Results under realistic simulated noise are in REPORT.md §5. **Recommended:** the
   paper's form for round 1b.

7. **Calibration in the physics job.** Readout calibration currently runs in the witness job, with
   the physics job submitted later. **Recommended:** add cal_0 and cal_1 to the physics job as
   well: 16,000 more shots, about 6 s of QPU time.

8. **Backend.** `ibm_marrakesh` (Heron r2, 156 qubits) is the bundle's default. The paper used
   `ibm_torino` (Heron r1, 133 qubits). Which devices the Open Plan offers today needs your account
   (`service.backends()`). **Recommended:** marrakesh is fine for a reproduction "on the same
   processor family". State the device difference in the write-up.

9. **Budget.** Round 1 is 250,000 shots, about 1.5 min of QPU time by IBM's estimate. The Open Plan
   allows 10 min per rolling 28-day window. Round 1b with t = 1..6 is 39 circuits: the same 15 witness and calibration circuits, plus
   24 physics and reference circuits (`candidates/round1b/bundle/inventory.json`). Choose shots per circuit, and whether to add
   twirl repetitions as the paper did (80 twirls × 8000 shots per time slice).

## Account and safety

10. **The IBM key.** You type it yourself into `code/run_on_ibm.py save-account`, at a hidden
    prompt. Do not paste it into chat, a file or a command. I have not handled it and will not.
    Approve each hardware submission explicitly; the runner also waits for a typed `yes`.

## Publication (nothing has been created, pushed or uploaded)

11. **Authorship.** The bundle as received names no author. Its checklist is written to you and
    asks you to send results back. For Zenodo and GitHub, who should be credited for the circuits
    and the pre-registration?
12. **Licence.** Apache-2.0, as in your 2026-10-29 Zenodo record? The paper's tables included under
    `reference_paper/` are CC BY 4.0 and must keep their attribution.
13. **GitHub repository.** This working copy is a local git repository with no remote. Create a
    public repository and push only on your explicit approval. Name suggestion:
    `su2hq-string-breaking`.
14. **Zenodo.** A metadata draft can be written when you decide items 1, 11 and 12. Upload only
    on your approval.

## Housekeeping

15. **Location.** The working copy is at `…/math/quantum/su2hq_round1/`, the default the brief
    suggested. `~/Downloads/quantum/` is untouched and hash-verified. Keep this location, or move
    it?
16. **The two loose copies** of `README_RUN.md` and `run_on_ibm.py` in `~/Downloads/quantum/` are
    byte-identical to the bundle's own. The loose `run_on_ibm.py` cannot run on its own, because
    its sibling modules are missing. Delete them, or leave them?
17. **Later rounds.** `SamplerV2` is deprecated in qiskit-ibm-runtime 0.50+, though it still works
    in the pinned 0.51.0. Migrating to `executor_sampler.Sampler` is a later-round task. The
    photonic and AdS/CFT packages are separate sessions.
