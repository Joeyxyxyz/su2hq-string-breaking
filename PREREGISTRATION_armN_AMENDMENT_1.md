# Pre-registration, round 2 (Arm N): amendment 1 (DRAFT, not adopted)

Drafted 2026-11-05. The package as received contains no hardware counts. Whether Arm N has run on
hardware is for Joey to confirm, since amending a pre-registration is legitimate only before data
exist. `bundle_armN/PREREGISTRATION_armN.md` is unchanged and byte-identical to the one received.
Nothing below takes effect unless Joey adopts it. Adopted text goes into a new file,
`preregistration/PREREGISTRATION_armN_v1.1.md` at the repository root, committed with its date and
hash. It must not go in `bundle_armN/`, which `run.sh` regenerates. Evidence is cited from
`results/` (`run.sh`); REPORT_armN.md has the details.

**What can be adopted on its own.**
* A1, A4, A5 and C4 can each be adopted alone. A3 needs A2: its 0.028 is A2's value for α = 1.
* A2, B1, B2, C1 and C2 form one package. C1 uses A2's values and B1's covariance, and replaces
  B2's test. C2 is safe only together with C1: without C1 it leaves a rule that 70.5% of devices
  with no α dependence pass, or no rule at all.
* C3 is report-only.
* D1 to D3 change the job.

`code/run_on_ibm.py analyze-armN` computes:
* the original rule as written, with the pre-registered errors and, for comparison, with B1's joint
  errors;
* the package's `armN.py` rule without its ODR-lite (C3);
* the full package A2 + B1 + B2 + C1 + C2, under `draft_amendment_1`, labelled as not pre-registered.

It computes no other subset, and it does not implement D1.

## A. Corrections of fact (the experiment does not change)

**A1. The angles.**
* *Now:* "theta = paper basin", (0.116298, 0.248276).
* *Problem:* that is round 1's arm A: the least-squares fit of the no-U† simulation to the
  classical column of the paper's Tables I–V, not a point the paper reports. The paper's own
  SC²-VQE optimum at 12 sites is round 1's arm B, (0.178684, 0.105872). Arm N's α = 0 circuits are
  byte-identical to round 1's arm-A circuits (`results/armN/armN_check.json`, `structure`).
* *Proposed:* "theta = round 1's arm A".

**A2. The prediction table.**
* *Now:* interior D at t = 3 of +0.591, +0.450, +0.284, +0.131, +0.025 for α = 0, 0.25, 0.5,
  0.75, 1, "from the exact engine, in reference.json".
* *Problem:* those are continuous-time values, exp(−iH(α)t), to every printed digit (0.5905,
  0.4502, 0.2839, 0.1309, 0.0248). The circuits are Trotterized (dt = 0.5), and the bundle's
  `reference_armN.json` holds what they produce. A perfect device gives that, not the table. At
  α = 0 the gap, 0.051, is 9.2–9.5σ of a perfect device's 8000-shot error in three rehearsals with
  the errors of B1 (13.1–13.8σ with the pre-registered ones; `perfect_device`). No code in the
  package computes the table: `fast_engine.py` is Trotterized, and `su2hq_model.py`, the only
  continuous-time code, has no α (`prereg_table`).
* *Proposed:* the circuits' values, from `bundle_armN/reference_armN.json`:

  | α | 0 | 0.25 | 0.5 | 0.75 | 1 |
  |---|---|---|---|---|---|
  | interior, t = 1 | +0.159 | +0.109 | +0.068 | +0.038 | +0.019 |
  | interior, t = 2 | +0.450 | +0.310 | +0.184 | +0.085 | +0.022 |
  | interior, t = 3 | +0.642 | +0.485 | +0.303 | +0.140 | +0.028 |
  | boundary, t = 3 | +0.957 | +0.962 | +0.967 | +0.970 | +0.971 |

  Interior drop from α = 0 to 1 at t = 3: 0.614, not 0.57. The continuous-time numbers may be
  quoted as context, labelled as such.

**A3. What α = 1 removes.**
* *Now:* "hard nullification, 96% suppressed".
* *Problem:* α enters only the Trotter P1 X P1 angle. The state preparation is unchanged. At
  α = 1, t = 3, the interior is 0.028 (`alpha1_residual`). It is the string circuit's interior
  charge, 0.055, from the ansatz's P1 Y P1 rotation, minus the vacuum reference's, 0.027, from its
  P0 terms. With θ₁ = 0 it would be −0.027, and with no ansatz −0.006, so the α = 1 value is not 0
  whether or not the nullification also acts on the ansatz.
* *Proposed:* "α = 1 removes the P1 X P1 term from the dynamics. The state preparation is
  unchanged; at t = 3 the circuits' α = 1 interior is 0.028, the difference between the string
  circuit's interior charge and the vacuum reference's."

**A4. What a run can show.**
* *Now:* the hypothesis that the P1 channel "is the sole interior string-fission mechanism", and
  selectivity as "the physics signature noise cannot mimic".
* *Problem:* the first is a property of H(α), true by construction. With both neighbouring links
  excited, only P1 X P1 can flip the middle link. It is fixed in the circuits and computed
  exactly here, so no hardware outcome can confirm or refute it. A run measures how faithfully the
  device executes the α-modified circuits. On the second: global damping leaves (interior
  drop)/(boundary drop) unchanged, and damping that varies by site but not with α rescales it by
  (c₆+c₇)/(c₅+c₈). Noise of that kind, acting alike on the string and vacuum circuits, can neither
  create the ratio nor remove it (`selectivity_under_damping`). The exact ratio at t = 3 is −45,
  not "≫ 1": the boundary rises slightly with α.
* *Proposed:* "Arm N tests whether the device follows the commanded α-dependence of these
  circuits. It is not a test of MNF, of hadronization, or of SU(2) physics at α ≠ 0." Drop the
  selectivity claim; keep the ratio as a reported number (C3).

**A5. The budget.**
* *Now:* "30 circuits x 8000 shots ~ 1.5 min QPU, same ring/witness as round 1".
* *Correct figure:* 30 × 8000 = 240,000 executions, about 86 s by IBM's quick formula (2 s +
  0.35 ms per execution, per job). The analysis needs the round-1 witness job first (42,000
  executions, about 17 s), which brings the total to about 1.7 min. The formula's caveat is round
  1's (DECISIONS.md item 9): IBM states it for jobs without twirling and dynamical decoupling,
  which the runner enables.

## B. Terms the pre-registration uses but does not define

**B1. "Bootstrap errors, 200 resamples, same pipeline as round 1."** Round 1's bootstrap
resamples each circuit's counts with the readout calibration held fixed. It gives per-site errors,
and the package adds D₆ and D₇ as if independent. They are not: both depend on link 7, and per shot
their correlation is +0.84 to +0.97 in the string circuits and +0.50 to +0.52 in the vacuum ones.
D₅ and D₈ share no link; their correlation is at most +0.14 (`interior_correlation`). *Proposed:* a
joint bootstrap, 200 resamples. Each replicate resamples the string, vacuum and calibration counts
together and forms the interior and boundary means inside the replicate (`interior_err_joint` in
`results_armN.json`). Because it also resamples the readout calibration, which round 1's bootstrap
holds fixed, the boundary errors grow too (1.2–1.4 times in the synthetic rehearsal).

**B2. "Monotone decreasing within errors."** The package's code reads it as "no step in α rises
by more than the sum of its two errors". That test passes 70.5% of the time for five values with
no α dependence at all, at any error size (`monotone_without_alpha`). *Proposed:* replaced by C1.

## C. Criteria

**C1. Primary test: does the device follow the commanded α-dependence?**
* At t = 2 and at t = 3 separately, fit interior_measured(α) = c · interior_exact(α) + b over the
  five α. Use generalized least squares with the joint bootstrap's covariance across α; the
  exact values are those of A2.
* PASS if, at both times, c exceeds 5 standard errors and the fit's χ² (3 degrees of freedom)
  has p ≥ 0.01.
* *Meaning:* the measured interior follows the exact α-curve up to an affine map. A device that
  ignores α gives c ≈ 0. Only the part of an α-dependent effect that is not an affine function of
  interior_exact(α) reaches χ². Because interior_exact is nearly linear in α, an effect linear in α
  is absorbed into c and b. In a worked example from the review (`notes/review-2026-11-05/`), adding
  0.1·α moves c from 0.85 to 0.69 at t = 3 and leaves χ² near 1. C1 tests agreement with the
  commanded curve up to an affine map, nothing more.
* *What it does not test:* the state preparation. A device whose P1 Y P1 rotation is 25% short
  passes C1 in 2 of 3 runs (`unfaithful_device`), because its curve is close to an affine map of
  the exact one (c ≈ 0.93–0.95, negative b). The offset b is reported, not gated. A real device's
  noise also adds an offset: b ≈ +0.045 on the FakeMarrakesh snapshot.
* *Rehearsals:* it passes in all of them.
  * A perfect device passes in 3 of 3 runs (`perfect_device`).
  * The synthetic device passes with c = 0.87 and 0.84.
  * The FakeMarrakesh snapshot passes with c = 0.694 ± 0.016 at t = 2 and 0.633 ± 0.012 at t = 3,
    an offset b ≈ +0.045, and p = 0.37 and 0.39 (`results/RUN_RECEIPT.json`).

**C2. Dropped.**
* "The α = 1 interior is consistent with 0". The circuits' own value is 0.028 (A3). A perfect
  device puts it 12.7–13.8σ from 0 in three rehearsals, and 9.4–10.9σ with the joint errors of B1
  (`perfect_device`). The criterion passes only a device that misses that value: one whose P1 Y P1
  rotation is 25% short passes (`unfaithful_device`). The package's code instead tests the value
  against 0.028, at t = 3 only, so the code and the text already disagree.
* "Boundary D at α = 1 remains > 0.7". This is a device-quality threshold with no bearing on α.
  The FakeMarrakesh rehearsal reads 0.635 there.

**C3. Report only, never a verdict.**
* Every point's |D − exact|, interior and boundary, against 0.04, round 1's proposed tolerance
  (DECISIONS.md item 3).
* The selectivity, signed. The forward ratio (interior drop)/(boundary drop) has a pole where the
  boundary drop is near 0, as it is at 8000 shots. So report it as a point value, with a 68%
  bootstrap interval only when the boundary drop is at least 2σ from 0 (a 95% interval is otherwise
  unbounded). Report the inverse ratio, (boundary drop)/(interior drop), the same way, with an
  interval when the interior drop is at least 2σ from 0. Label both as not separating physics from
  noise (A4).
* The verdict of the original rule as written, and that of the package's `armN.py` rule, for
  comparison.

**C4. No mitigation unless pre-registered with its own circuits.** The package's `armN.py`
applied ODR-lite whenever a round-1 `physics_counts.json` was in the folder. That is not in the
pre-registration, and the verdict changed with the files present (REPORT_armN.md §4). Round 1
found ODR-lite biased (REPORT.md §5). The refined analysis never applies it.

## D. Protocol changes (these change the job; each is Joey's choice)

**D1. Calibration in the Arm N job.** The readout correction comes from the witness job's cal_0
and cal_1, which may be hours or days older. Adding them to the Arm N job costs 16,000 shots,
about 6 s by the quick formula, as in round 1's DECISIONS.md item 7. The runner does not implement
this yet.

**D2. The six α = 0 circuits.** They are byte-identical to round 1's arm-A circuits at
n = 2, 4, 6. Keeping them gives a same-job anchor for the fit; dropping them saves 48,000
executions, about 17 s. *Proposed:* keep them.

**D3. If Arm N should say anything about the paper's experiment.** It would need U†(θ) before
measurement and the paper's angles, which is round 1b's protocol. With the paper's angles and no U†,
the α = 1 interior at t = 3 is −0.049 (`alpha1_residual`, `sweep_t3_with_round1_arm_B`).
