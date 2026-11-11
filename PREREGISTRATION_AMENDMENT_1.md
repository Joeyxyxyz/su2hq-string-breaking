# Pre-registration, round 1: amendment 1 (DRAFT, not adopted)

Drafted 2026-11-04. The bundle contains no hardware counts; that round 1 has not been run on
hardware is for Joey to confirm, since amending a pre-registration is legitimate only before data
exists. `bundle/PREREGISTRATION.md`
is unchanged, and byte-identical to the bundle as received. Nothing below takes effect unless Joey
adopts it. Items are independent, so any subset can be adopted. Adopted text should go into a new file,
`preregistration/PREREGISTRATION_v1.1.md` at the repository root, committed with its date and hash.
It must not go in `bundle/`, which `run.sh` regenerates. The original stays as it is.
Evidence for each item is cited from `results/` (`run.sh`) and from the reference paper,
A. N. Ciavarella, PRD 111, 054501 (2025), arXiv:2411.05915v2.

## A. Corrections of fact (the experiment does not change)

**A1. Mirror target.**
* *Now:* "return probability to the string basis state".
* *Problem:* the mirror circuit undoes the X preparation as well, so its ideal output is |0…0⟩.
  The code is right and the text is not (`results/checks/qasm_replay.json`: P(0…0) = 1).
* *Proposed:* "return probability to |0…0⟩".

**A2. Shot budget.**
* *Now:* "15 x 2000 + 26 x 8000 shots ~ 240k shots, est. 2-3 min QPU on the open plan (10 min
  available)".
* *Correct figure:* 13 × 2000 + 2 × 8000 + 26 × 8000 = 250,000 shots. IBM's quick formula
  (2 s + 0.35 ms per execution, per job) gives about 17 s for the witness job and 75 s for the physics job, about 1.5 min of QPU time. IBM
  gives the formula for jobs without advanced error mitigation, and the runner enables twirling and
  dynamical decoupling. The Open Plan allows 10 min per rolling 28-day window. These three
  statements are from IBM's guides "Estimate job run time" and "Max execution time", as read on
  2026-11-04. The guides are not saved here. Their URLs are in
  `notes/research-2026-11-04/code_audit.md`.

**A3. The arms.**
* *Now:* arm A is the "reproduction ... basin consistent with the paper's published dynamics and
  its Fig. 5 fidelity decay"; arm B is the "improvement candidate".
* *Problem:*
  * The paper's Fig. 5 is the average fidelity of its SC²-VQE optimum against lattice size,
    falling slowly from 0.99900 (L = 3) to 0.99885 (L = 6), digitized values. Arm A is not
    consistent with it: arm A's average fidelity falls from 0.988 (L = 2) to 0.960 (L = 6). The
    paper prints no angles; it plots its optimum in Figs. 6–7.
  * Arm B, θ = (0.178684, 0.105872), is that optimum at L = 6 (12 sites). It agrees with the
    figures, and with the optimum recomputed from the paper's Eq. (7), to better than 3×10⁻⁵
    (`results/checks/paper_compare.json`, `sc2vqe`).
  * Arm A, θ = (0.116298, 0.248276), is not a value the paper reports. Its vacuum fidelity at 12
    sites is 0.957, against 0.99986 for arm B, and it is not an energy minimum
    (`results/checks/exact_model.json`).
  * Arm A is the angle pair that best fits (least squares, rms 0.016) the classical-simulation
    column of the paper's Tables I–V under round 1's measurement, which has no U†(θ). All four
    starts tried reach it, to 3×10⁻⁷ (`results/checks/arm_a_origin.json`).
  * Arm B's average fidelity is not "non-decaying". In the paper's metric it is 0.99869 (L = 2),
    0.99899 (L = 3), then down to 0.99885 at L = 6, as the paper's own optimum (Fig. 5) is.
* *Proposed:* arm B, "the paper's SC²-VQE angles at 12 sites"; arm A, "the angles that best fit
  (rms 0.016) the classical column of the paper's Tables I–V under round 1's protocol (no U†)".

**A4. What agreement means.**
* *Problem:* each arm is compared with its own Trotterized exact reference. That is the right
  target for a device test. At dt = 0.5, though, the Trotterized profiles differ from exact
  continuous-time evolution by up to 0.15 (`results/checks/exact_model.json`).
* *Proposed:* "agreement tests the device on these circuits; it is not a statement about the
  continuum-time dynamics".

## B. Terms the pre-registration uses but does not define

**B1. "raw or rescaled".**
* *Problem:* vacuum subtraction removes depolarizing noise's additive offset but leaves its
  multiplicative decay. Raw agreement within 3σ at the boundary sites would need the observable's
  fidelity to be about 0.98–0.99 after 264–648 CZ. The rehearsal's raw errors give about 0.98. The
  smaller errors of a run near agreement give about 0.99. Raw is therefore not expected to pass on
  current devices, which is an inference: the FakeMarrakesh rehearsal has 0.78–0.89 per site at t = 1.
  "Either" also gives two chances.
* *Proposed:* the mitigated column is the test statistic, and raw is reported descriptively.

**B2. The scrambled "boundary-structure score |D-like contrast|".**
* *Proposed definition:* B is the mean residual (measured minus exact) at x = 5 and 8, minus the
  mean residual at x ∈ {0, 1, 2, 3, 10, 11}, with σ from the same bootstrap. It passes if
  |B| ≤ 3σ. This is what the refined runner computes, labelled as defined only here.

**B3. "chi^2/dof vs its exact profile ~ O(1)".**
* *Proposed:* drop the verdict (see C2). Otherwise define it as < 3, the threshold the
  as-received runner printed.

**B4. Error bars.**
* *Problem:* the "multinomial bootstrap" as implemented resamples only the physics counts. Holding
  the readout calibration fixed understates the errors at high-contrast sites, by an amount that
  depends on the readout error. It is ×1.27–1.34 at x = 5, t = 1 in the synthetic rehearsal (2%
  readout error). On the FakeMarrakesh rehearsal it is at most ×1.11 at the boundary sites.
* *Proposed:* resample cal_0 and cal_1 in every replicate. The refined runner reports this as the
  `err_with_calibration` column.

## C. Criteria that cannot do what they are meant to

**C1. The witness criterion.**
* *Now:* "modal outcome decodes to link k alone; per-link readout error < 5%".
* *Problem:* the as-received code checked only per-link marginals at a 15% tolerance.
* *Fix:* the refined runner now enforces the pre-registered text. Adopting this item confirms it.

**C2. The scrambled control's power.**
* *Problem:* its exact profile is about 0.5 at every site, and so is a fully depolarized
  device's. In simulation, with a re-implementation of the runner's analysis, the χ² < 3 rule
  labels a 50%-depolarized device OK in 96% of trials and a fully depolarized one in 20%
  (`results/checks/scrambled_power.json`).
* *Proposed:* use it only as the null test B2. Do not read it as evidence that the analysis chain
  works.

**C3. The 3σ rule at x = 5..8 for t ≤ 3.**
* *Problem:* applied to the paper's own published, mitigated ibm_torino data (80 twirls × 8000
  shots per time slice), this rule passes at t = 1 and fails at t = 2 and t = 3. In both failures
  the site is x = 8, at −7.0σ and −4.9σ (`results/checks/paper_compare.json`, `prereg_on_paper`).
* *Why it matters:* the rule measures deviations in units of the run's own statistical error, so
  its strictness depends on the error bars. The paper's error bars at x = 5..8 for t ≤ 3 are
  0.004–0.012. Round 1's raw 8000-shot errors in the FakeMarrakesh rehearsal are about the same
  size, 0.004–0.007. With the paper's error bars the paper's own data fail. Against round 1's raw
  errors the paper's deviations at x = 8 (0.028 at t = 2, 0.039 at t = 3) would fail too,
  at |z| 4.5 and 5.4 (arm A). Round 1's rescaled (ODR-lite) errors are 1.6–2.9 times its raw ones
  at t = 1..3, because ODR-lite divides by √P_return (C4). Against those, deviations of the
  paper's size (≤ 0.039) would sit near |z| ≈ 2 and could pass. A device with a better mirror
  return would have smaller rescaled errors. A 3σ rule does not say whether a run reproduces the
  reference.
* *Options:*
  * Keep the rule, and state what it tests: agreement within the run's own statistical error.
  * Use an absolute tolerance from the reference's achieved accuracy:
    |D_meas − D_ref| ≤ 0.04 at x = 5..8 for t ≤ 3. That is the paper's largest deviation from its
    own classical column at those sites and times, 0.039, rounded up.
  * Use the meson number O(t) = ½ Σ_x D_x, as the paper reports.

**C4. ODR-lite.**
* *Problem:* round 1 rescales every site by the square root of a double-depth mirror's global
  return probability, a 12-body quantity. Under local noise, a 2-site observable decays more
  slowly than the global return probability, so the rescaled values overshoot. On the
  FakeMarrakesh noise model, rescaled boundary values reach 1.2 to 3.0, where the maximum is 1, and the
  deviation from exact is 2–3.5× that of the raw values (REPORT.md §5).
* *Proposed:* per-site rescaling. Either use the mirror's own per-site ⟨Z_x Z_x+1⟩ (implemented as
  an exploratory column), or adopt the paper's same-depth backward/forward reference (D2).

## D. Protocol changes (these change the experiment; see `candidates/round1b/`)

*Note of 2026-11-10:* round 1b's hardware path has since been written, with its own draft
pre-registration, `preregistration/PREREGISTRATION_round1b.md`, which takes D1 to D4 from here.
`analyze-round1b` reports the reflection average of D5 without a verdict; layout randomisation is
still not implemented. The text below is as of 2026-11-04.

The pre-registration lists "Pauli-twirled ODR with forward-backward reference" as out of scope for
round 1, "round 2 if needed". D2 brings forward-backward ODR in; whether it is also Pauli-twirled
depends on round 1b's hardware path, which is not written yet. Adopting D2 changes the experiment's stated scope,
not only its protocol. Round 1b, in `candidates/round1b/`, has one arm and no scrambled control. A
pre-registration of round 1b that keeps the null test B2 would need a scrambled circuit added first.

**D1.** Apply U†(θ) before measurement, with the paper's θ at L = 6. This is the paper's
measurement protocol. Its quoted depths (204, 428, 172) fit 16n + 12. The paper states block depths
but does not say whether its totals count U and U†. On this project's reconstruction
(COMPARISON.md §4) the 12 is U and U† at depth 6 each. Round 1 reaches the same 16n + 12 without U†.

**D2.** Mitigation reference circuits as in the paper: backward Trotter steps for the first half,
forward for the second, at the same depth as the physics circuit. The paper does not say which
operator it rescaled. Here Z_x Z_x+1 is rescaled per site, following the per-operator ODR of its
Ref. [34] in arXiv v2 (Farrell, Illa, Ciavarella, Savage, PRX Quantum 5, 020315 (2024)).

**D3.** Readout calibration circuits in the physics job too. This is implemented in
`candidates/round1b/` (cal_0 and cal_1 are in its physics job).

**D4.** Times t = 1..6, to the paper's stated accuracy limit (CNOT depth 204 in the paper; 2Q
depth after transpilation is in `results/candidate/candidate_check.json`).

**D5.** Per-circuit randomisation of the site-to-qubit assignment, keeping ring connectivity, as
the paper does. On one fixed ring, that means its rotations and reflections. The alternative is
averaging over the reflection-related sites. In the round-1b rehearsal the remaining error at t = 3
is mostly a left/right asymmetry, most likely from site-dependent noise (REPORT.md §5). Neither is
implemented. The runner and the round-1b rehearsal both use one fixed ring, and REPORT.md §5
averages x = 6 and 7 by hand.
