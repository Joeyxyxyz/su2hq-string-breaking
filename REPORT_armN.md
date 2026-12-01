# SU(2) heavy-quark string breaking, round 2 ("Arm N"): reproduction, checks and refinement

**Note added 2026-12-01.** This report is kept as written between 2026-11-05 and 2026-11-11. Arm N
was not run on hardware in this project, so "No quantum hardware was used" below still holds for
it, and "reproduction" in the title means that the package was regenerated and checked, not that
an experiment was reproduced. The only hardware run in this repository is round 1b's pre-registered
test on `ibm_marrakesh` on 2026-11-23, result FAIL, whose witness job was round 1's
([REPORT_round1b_hardware.md](REPORT_round1b_hardware.md)).

Working copy of 2026-11-05 for the Arm N package received by Joey Messina: five files in
`~/Downloads/quantum/armN`, among them `su2hq_armN_bundle.zip` (sha256 `bafcd07c…`). The package
names no author. The refinements, checks and this report were produced with Claude Code under
Joey's direction. Everything here is classical simulation on a laptop. **No quantum hardware was
used.** Round 1 is reported in REPORT.md; Arm N builds on it and shares its runner, witness job and
angles. Hashes, versions and the run receipt are in `results/`, and `./verify.sh` checks the main
numbers below against the receipt.

## Summary

**What it is.** A pre-registered extension of round 1. The kinetic term's P1 X P1 hopping
(coupling 1/(2√2)) is scaled by (1 − α) for α = 0, 0.25, 0.5, 0.75 and 1. The rest is round 1's
arm-A circuit at t = 1, 2, 3 (2, 4, 6 Trotter steps): 30 circuits of 8000 shots. Its hypothesis,
"MNF nullification", is that the P1 channel is the only way the interior of the string breaks.
Switching it off (α = 1) should therefore suppress the interior charge signal, while the charge at
the string's ends stays put. The pass rule asks for three things:
* the interior signal decreases monotonically in α, within errors;
* at α = 1 it is consistent with 0;
* the boundary signal at α = 1 stays above 0.7.

**What reproduces.** Everything the package computes about itself:
* The package regenerates its 30 circuits, inventory and pre-registration byte for byte.
  `reference_armN.json` agrees to 8.9×10⁻¹⁶.
* The circuits, read back from QASM, reproduce `reference_armN.json`.
* An independent sparse-matrix model reproduces it to 5×10⁻⁷, the file's rounding.
* α changes kinetic rotation angles only. At each t the five α have the same gate counts and
  two-qubit depth (44, 76, 108), and the α = 0 circuits are byte-identical to round 1's arm-A
  circuits.

**What does not.** In order of weight:

1. *No hardware result can bear on the hypothesis.* That the P1 channel is the only interior
   breaking mechanism is a property of the modified Hamiltonian H(α), true by construction: with
   both neighbouring links excited, only P1 X P1 can flip the middle one. The circuits fix H(α),
   and it is computed exactly here. A run therefore measures how faithfully the device executes
   these circuits. It is not a test of MNF, of hadronization, or of SU(2) physics at α ≠ 0.
2. *The pre-registered numbers are not the circuits'.* The table (interior 0.591 → 0.025 at
   t = 3) is continuous-time evolution exp(−iH(α)t), to every printed digit. No code in the
   package computes it. The circuits are Trotterized (dt = 0.5), so a perfect device gives 0.642,
   0.485, 0.303, 0.140, 0.028. At α = 0 the gap, 0.051, is about 9σ of a perfect device's
   8000-shot error (13σ with the pre-registered errors).
3. *The pass rule fails a faithful device and can pass one that is off.* The α = 1 interior of
   the circuits is 0.028, not 0. It is the string circuit's interior charge, about 0.055 from the
   ansatz's P1 Y P1 rotation, minus the vacuum reference's, about 0.027 from its P0 terms; α
   touches neither. A perfect device puts it 12.7–13.8σ from 0 in three rehearsals (9.4–10.9σ with
   errors that keep the D₆/D₇ correlation). The rule passes only when the measured α = 1 interior
   falls within 3σ of 0, well below the circuits' value. A device whose P1 Y P1 rotation is 25%
   short does that (+0.004, 1.8σ) and passes, so a PASS would count against the device, not for
   MNF. The package's `armN.py` tests the α = 1 value against 0.028 instead, at t = 3 only: the code
   does not apply the rule its text states.
4. *The selectivity control cannot separate physics from noise.* Global damping leaves the ratio
   (interior drop)/(boundary drop) unchanged. Damping that varies by site but not with α rescales
   it by a constant, (c₆+c₇)/(c₅+c₈). Noise of that kind cannot create the ratio or remove it. The
   exact ratio at t = 3 is −45, not "≫ 1", because the boundary rises slightly with α. In both
   rehearsals the boundary drop at t = 3 is within 2σ of 0. Following the draft amendment's C3, the
   ratio then gets no interval, because a 95% interval would be unbounded.
5. *The analysis depends on which files are in the folder.* `armN.py` applies ODR-lite whenever a
   round-1 `physics_counts.json` lies beside its inputs, as it would in round 1's `--workdir` once
   the physics job is fetched. On the same synthetic counts it prints PARTIAL/INVESTIGATE without
   that file and PASS with it. With the file, the boundary values it reports are 1.08–1.10, above
   the possible maximum of 1.
6. *The package cannot submit safely.* The README's commands do not exist, and the runner in
   the zip is round 1's as received, without the submission guard. `armN.py submit` sends the 30
   circuits with no instance pin, no plan check and no typed confirmation. A second submission
   overwrites the first job's record, and `python armN.py` with no arguments writes synthetic counts
   over `armN_counts.json`.
7. *The angles are mislabelled.* "Paper basin" is round 1's arm A. With the paper's angles (round
   1's arm B), the same sweep ends at −0.049, not near 0.

**What was done.**
* The five files are kept in `as-received/downloads_quantum/armN/` with their sha256. The zip
  is unpacked by `checks/extract_zip.py`, which refuses unsafe members.
* α is added to `code/circuits_v2.py` and `code/fast_engine.py` exactly as in the package. Its
  default is 0, and round 1 regenerates as before.
* `code/make_bundle_armN.py` writes `bundle_armN/`. Its circuits, inventory and pre-registration
  are byte-identical to the shipped ones, and its reference equals the shipped one to 8.9×10⁻¹⁶.
  Its `README_armN.md` is rewritten.
* The guarded round-1 runner gains `submit-armN`, `fetch --job armN`, `export-isa --job armN`,
  `analyze-armN` and `all-armN`. They have the same submission guard and the same R2 and R3. The
  Arm N job is tied to the witness job's ring and backend, and each circuit must export to the
  sha256 of the bundle as received. A second Arm N job is refused once `session.json` records the
  first, including when the first was recorded while the second waited at its prompt.
* Protections added to the shared runner on the way, for round 1's jobs too:
  * A real submission now leaves a marker before it is sent. If it is interrupted after the typed
    yes, the same job is refused until someone has looked for it in IBM's job list.
    `resolve-pending` then records the job found there, or removes the marker, so `session.json` is
    never edited by hand.
  * `fetch` no longer overwrites a job that another command recorded while it waited for results.
  * `fetch` refuses results that do not fit the record (number of circuits, shots), as when a job id
    was typed for the wrong job.
  * `fetch` records a job that ended without results, with its status and error.
* `analyze-armN`:
  * evaluates the pre-registered rule as written;
  * applies `armN.py`'s own rule too, without its ODR-lite. On the same counts, in a folder without
    `physics_counts.json`, it reproduces `armN.py`'s numbers and verdict exactly (90 numbers, max
    difference 8.9×10⁻¹⁶);
  * never applies ODR-lite;
  * adds errors that keep the D₆/D₇ correlation, the selectivity ratio and its inverse with
    intervals, the age of the readout calibration, and the statistics of a draft amendment.
* The offline guard tests grow from 55 to 98. A mutation test disables each of the 43 checks that
  the Arm N commands and the new protections rely on, one at a time, and requires a named case to
  fail. All 43 are caught (`notes/review-2026-11-05/guard_mutations_armN.json`).
* Added: independent checks (`checks/armN_check.py`), synthetic and FakeMarrakesh rehearsals,
  Figure 4, and a draft amendment (`PREREGISTRATION_armN_AMENDMENT_1.md`). The decisions are
  Joey's (DECISIONS.md items 18–24).

**Recommendation (Joey decides; DECISIONS.md item 18).** Do not run Arm N as pre-registered.
Under its own text it fails a faithful device, a perfect one included, and can pass only a device
that misses the circuits' α = 1 value. Under its code it can report PASS because of which files are
in the folder. If an α-sweep device test is wanted, adopt the draft amendment first, before any
data exist, and run Arm N right after round 1's witness job (about 86 s of QPU time by IBM's quick
formula). Either way, do not present the result as evidence for MNF.

## 1. Inventory of the package as received

`as-received/downloads_quantum/armN/` holds the five files received, copied with `cp -a` on
2026-11-05. `as-received/SHA256SUMS` lists their hashes, and `./run.sh` stops if any differs.

| File | Bytes | sha256 | What it is |
|---|---|---|---|
| `su2hq_armN_bundle.zip` | 70,218 | `bafcd07c…` | The package: 45 members, 42 files (below) |
| `armN.py` | 7,822 | `c19ab99a…` | submit, fetch, analyze and rehearse; byte-identical to the zip's copy |
| `make_bundle_armN.py` | 8,271 | `142ce7b5…` | Builds `bundle_armN/`; byte-identical to the zip's copy |
| `PREREGISTRATION_armN.md` | 2,504 | `941023b2…` | The pre-registration; byte-identical to `bundle_armN/`'s copy |
| `README_armN.md` | 870 | `d59b3038…` | How to run; byte-identical to `bundle_armN/`'s copy |

The zip holds:
* `armN.py` and `make_bundle_armN.py`;
* `run_on_ibm.py`, `make_bundle.py` and `measurement_manifest.py`, byte-identical to round 1's as
  received: the runner is round 1's, without the submission guard;
* `circuits_v2.py` and `fast_engine.py`, which are round 1's with α added (§2);
* `su2hq_model.py`, a continuous-time model of the paper's Hamiltonian that has no α and that no
  Arm N module imports;
* `bundle_armN/`: 30 OpenQASM 3 files, `reference_armN.json`, `inventory_armN.json`,
  `PREREGISTRATION_armN.md` and `README_armN.md`.

`./run.sh` unpacks the zip with `checks/extract_zip.py` into `runs/asis_armN/`. That script refuses:
* absolute names, `..`, backslashes and NULs;
* two names for the same path once normalised, and a file that another member uses as a folder;
* links, special files and encrypted members.

It lets zipfile check every CRC. The member list is `results/armN/zip_members.json`. The zip itself
contains no hardware counts.

As of 2026-11-05, round 1's zip is no longer in `~/Downloads/quantum`; this work did not remove it,
and the copy in `as-received/` is the one received on 2026-11-04.

## 2. Reproduction

* **The changes.** α enters three places, and the refined code takes them over verbatim, so that
  the circuits stay the pre-registered ones:
  * `kin_sublayer` scales the P1 angle: `pb = tau * (1 - alpha) * BE`;
  * `trotter_steps` and `build_physics` pass α on, and `build_physics` adds `a050_` and the like to
    the circuit's name;
  * the engine's `trotter_step` uses `(1 - alpha) * BE`.

  With α = 0 the arithmetic is unchanged. Round 1's bundle regenerates as before: 44 of 45 files
  byte for byte, with `README_RUN.md` rewritten on purpose. Its synthetic analysis gives the same
  numbers (`results/refined/`).
* **Regeneration.** `make_bundle_armN.py` as received, run unmodified in `runs/asis_armN/`,
  reproduces 33 of the 34 shipped files byte for byte here. The 34th, `reference_armN.json`, agrees
  numerically to 8.9×10⁻¹⁶ (`results/armN/asis_bundle_vs_shipped.json`). Its unrounded means differ
  in the last bits, presumably from the floating-point library. On another floating-point path it
  may come out byte-identical, and `verify.sh` accepts either. `code/make_bundle_armN.py` gives the
  same circuits, inventory, pre-registration and reference, plus a rewritten README
  (`results/armN/bundle_vs_shipped.json`).
* **The circuits against their reference.** All 30 QASM files, read back and simulated, give
  `reference_armN.json`: the subtracted profiles to its 6 decimals, and the interior and boundary
  means to 5×10⁻¹⁴ (`results/armN/armN_check.json`, `qasm_replay`).
* **An independent model.** `checks/exact_model.py`'s sparse operators, with a₁ scaled by (1 − α)
  in the dynamics only, reproduce the reference to 5×10⁻⁷ (`model_vs_reference`). They share no
  code with `fast_engine.py` or `circuits_v2.py`.
* **Structure.** At each n the five α have identical gate counts and pre-transpilation two-qubit
  depth. On FakeMarrakesh's coupling map all 30 circuits transpile to round 1's physics cost:
  two-qubit depth 44, 76 and 108, with 264, 456 and 648 two-qubit gates. The runner asserts this
  before any submission. The six α = 0 circuits are byte-identical to round 1's
  `A_{str,vac}_n{2,4,6}`.

## 3. What the hypothesis is, and what a run can test

The kinetic term acts on each link b with its two neighbours a and c as controls:
(1/√2) P0_a X_b P0_c + (1/(2√2)) P1_a X_b P1_c. In the bare string (links 6, 7, 8 excited), link 7
has both neighbours excited, so only the P1 term can flip it. Links 6 and 8 have one excited
neighbour each, so neither term acts on them. Scaling the P1 term by (1 − α) therefore removes, at
α = 1, the only process that breaks the bare string's interior. That is what the pre-registration
calls the "sole interior string-fission mechanism", and it holds by construction of H(α).

The prepared state is not the bare string, and α does not touch the state preparation
(`alpha1_residual`). The ansatz applies θ₀ P0 Y P0 + θ₁ P1 Y P1 rotations on every link:
* After the ansatz alone, at t = 0, the interior is 0.034.
* At α = 1, t = 3, it is 0.028: the string circuit's interior charge, 0.055, from the P1 Y P1
  rotation, minus the vacuum reference's, 0.027, from its P0 terms.
* With θ₁ = 0 it would be −0.027, and with no ansatz −0.006. So "consistent with 0" fails whether
  or not the nullification also acts on the ansatz.
* With round 1's arm B, the paper's angles, the same sweep at t = 3 gives 0.489, 0.331, 0.162,
  0.024 and −0.049.

So what the circuits do is fixed before any run, and computed exactly here. A run can show:
* how strongly the device damps each site at two-qubit depths 44, 76 and 108;
* whether its output follows the commanded P1 angle.

That is a device test of an α-modified circuit family. Any agreement with `reference_armN.json` is
predetermined, and any deviation can only be put down to the device. The pre-registration cites
"NullopMathGuide" definitions, which the package does not include (DECISIONS.md item 21).

## 4. The pre-registration against the circuits

**The table.** Interior mean(D₆, D₇) at t = 3 (`prereg_table`; the table is parsed from
`PREREGISTRATION_armN.md` itself):

| α | 0 | 0.25 | 0.5 | 0.75 | 1 | drop |
|---|---|---|---|---|---|---|
| PREREGISTRATION_armN.md | 0.591 | 0.450 | 0.284 | 0.131 | 0.025 | 0.57 |
| continuous time, exp(−iH(α)t) | 0.5905 | 0.4502 | 0.2839 | 0.1309 | 0.0248 | 0.566 |
| the circuits (Trotterized, = `reference_armN.json`) | 0.6421 | 0.4846 | 0.3034 | 0.1396 | 0.0278 | 0.614 |

The boundary, mean(D₅, D₈), rises from 0.957 to 0.971, within the stated "~0.95–0.97".
`armN.py` compares the data with the circuits' values, so the published prediction and the
executed test disagree. Figure 4 (`results/figures/fig4_armN.png`) shows both curves.

**How the rule is read.** The "Pass criteria" name no time. `analyze-armN` takes monotonicity at
t = 3 and at t = 2, as "Primary test" 1 does ("at t=3 (and t=2)"). It takes the two α = 1 criteria
at t = 3, where the table is stated. Primary test 1 also asks for "each point within 3 sigma of its
own exact reference". The "Pass criteria" that define PASS do not repeat it, so it is reported
(`primary_test_1_each_point_within_3sigma`) but not gated. It fails at t = 2 and 3 in both
rehearsals.

**The rule on a perfect device.** `checks/armN_check.py` samples 8000 shots per circuit from the
circuits' exact distributions, with perfect readout. It runs them through the runner's own
`validate` and `analyze-armN`, for three seeds (`perfect_device`):
* *As written:* it passes in none of the three. The α = 1 interior is 12.7–13.8σ from 0 with the
  pre-registered errors, and 9.4–10.9σ with errors that keep the D₆/D₇ correlation.
* *As `armN.py` applies it* (α = 1 against 0.028, at t = 3 only): it passes in all three.
* *The draft amendment's rule* (PREREGISTRATION_armN_AMENDMENT_1.md, C1): it passes in all three.

**The rule on a device that is off.** The rule as written passes whenever the measured α = 1
interior falls within 3σ of 0, the curve is monotone and the boundary stays above 0.7. Damping with
a downward fluctuation can do that. So can a mis-set rotation: with the P1 Y P1 angle 25% short
(θ₁ × 0.75), the exact α = 1 interior at t = 3 is +0.004, 1.8σ from 0 with a perfect device's
errors. The boundary is 0.972 and both curves are monotone, so the rule passes
(`unfaithful_device`). With 8000 shots per circuit through the runner's own analysis, it passes in
2 of 3 runs. A PASS under the rule as written would therefore count against the device.

The draft amendment's C1 does not catch this device either: it passes in 2 of the same 3 runs. The
mis-set curve is close to an affine map of the exact one (c ≈ 0.93–0.95, with a negative offset b).
C1 tests the α-dependence, not the state preparation, and its offset is reported, not gated.

**Monotonicity.** `armN.py` reads "monotone decreasing within errors" as: no step in α rises by
more than the sum of its two errors. For five values with no α dependence at all, that passes
70.5% of the time, whatever the error size (`monotone_without_alpha`).

**Errors.** The pre-registered errors come from round 1's bootstrap, per site, with the readout
calibration held fixed. `armN.py` then combines D₆ and D₇ as if independent. Per shot, though, the
charges at x = 6 and 7 are correlated: +0.84 to +0.97 in the string circuits and +0.50 to +0.52
in the vacuum ones (`interior_correlation`). `analyze-armN` therefore adds a joint bootstrap. Each
replicate resamples the string, vacuum and calibration counts and forms the means inside the
replicate. Its errors are recorded beside the pre-registered ones
(`joint_over_preregistered_errors`):
* *Synthetic rehearsal:* interior errors 1.2–1.5 times the pre-registered ones, boundary errors
  1.2–1.4 times.
* *FakeMarrakesh:* 1.0–1.3 and 0.9–1.2 times.

**Selectivity.** The exact ratios of interior drop to boundary drop (α = 0 → 1) are −1378, −43.7
and −45.0 at t = 1, 2 and 3. At t = 1 the boundary drop is only 1.0×10⁻⁴, so that ratio is
ill-conditioned. The ratio responds to damping as follows (`selectivity_under_damping`):
* Global damping by any factor leaves it unchanged.
* Per-site damping c_x multiplies it by (c₆+c₇)/(c₅+c₈), exactly. The circuits are
  mirror-symmetric about link 7, so D₆ = D₇ and D₅ = D₈ at every α. This assumes damping that acts
  alike on the string and vacuum circuits.

The ratio therefore measures the commanded circuits, not "the physics signature noise cannot
mimic". At 8000 shots its denominator is small:
* *Perfect device:* the boundary drop at t = 3 is a few σ, and the 68% intervals lie between −57
  and −36 in three runs.
* *Both rehearsals:* it is within 2σ of 0. Following C3, `analyze-armN` then gives the forward ratio
  no interval, because a 95% interval would be unbounded. It also reports the inverse ratio,
  (boundary drop)/(interior drop), with an interval whenever the interior drop is at least 2σ
  from 0, as it is on any device that follows the circuits. The exact inverse at t = 3 is −0.022.
* *Synthetic, t = 1:* the forward ratio is positive, +12.5, against an exact −1378.

**ODR-lite.** `armN.py` divides values and errors by √P_return of round 1's mirror circuits if, and
only if, `physics_counts.json` is in the folder. That is not in the pre-registration. `run.sh` runs
`armN.py` as received on the synthetic rehearsal's counts twice (`results/armN/asis_armN_py_*`):
* *Alone:* PARTIAL/INVESTIGATE.
* *With round 1's synthetic `physics_counts.json` beside the counts:* PASS. Its boundary values are
  then 1.08–1.10 (1.09–1.10 at t = 3). Its log puts the α = 0 interior at t = 3 11.7σ above the
  circuits' value.

Round 1 found ODR-lite biased on the FakeMarrakesh noise model (REPORT.md §5). `analyze-armN` never
applies it.

## 5. Rehearsals (simulation, not a hardware prediction)

**Synthetic** (`results/armN/results_armN_synthetic.json`): ideal circuits, global depolarizing
noise growing with depth, and 2% readout flips. On the same counts, `analyze-armN` and `armN.py`
as received agree on every number (`results/armN/synthetic_asis_vs_refined.json`).
* *Rule as written:* PARTIAL/AMBIGUOUS. The α = 1 interior, 0.014, is 3.2σ from 0. With the joint
  errors it is 2.6σ, and the rule passes. Damping alone would leave about 0.023: the synthetic model
  scales the circuits' 0.028 by e^(−0.002·96) = 0.83 at this depth, which is about 4σ from 0. A
  downward fluctuation did the rest.
* *`armN.py`'s rule:* PARTIAL/INVESTIGATE. The α = 1 value, 0.014, is 3.1σ from 0.028.
* *The draft amendment's fit:* c = 0.87 ± 0.02 at t = 2 and 0.84 ± 0.01 at t = 3, with p = 0.63
  and 0.46: PASS. Global depolarizing noise is the affine damping that this fit models.
* *Selectivity at t = 3:* the boundary drop is 0.7σ, so the forward ratio (−107) gets no interval;
  its 16th to 84th percentiles, −178 and +102, have opposite signs. The inverse is −0.009 (68%:
  −0.023 to +0.001), against an exact −0.022.

**FakeMarrakesh** (`results/noise/fake_marrakesh_armN_*`). The real submission path ran on
qiskit-ibm-runtime's FakeMarrakesh calibration snapshot (2025-02-26), density matrix, local mode:
the ring finder, transpiler, witness job, `validate`, the Arm N job and `analyze-armN`. Local mode
ignores twirling and dynamical decoupling. The ring is round 1's, the witness passes (worst readout
error 0.028), and the Arm N job took about half an hour here. Readout-corrected values, with joint-bootstrap
errors of 0.004–0.006:

| α | 0 | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|
| interior, t = 1 (exact) | 0.162 (0.159) | 0.115 (0.109) | 0.082 (0.068) | 0.058 (0.038) | 0.040 (0.019) |
| interior, t = 2 (exact) | 0.354 (0.450) | 0.263 (0.310) | 0.166 (0.184) | 0.108 (0.085) | 0.056 (0.022) |
| interior, t = 3 (exact) | 0.450 (0.642) | 0.357 (0.485) | 0.241 (0.303) | 0.142 (0.140) | 0.060 (0.028) |
| boundary, t = 3 (exact) | 0.625 (0.957) | 0.636 (0.962) | 0.641 (0.967) | 0.654 (0.970) | 0.635 (0.971) |

* *Rule as written:* PARTIAL/AMBIGUOUS. The α = 1 interior, 0.060, is 12.4σ from 0, and the boundary
  there, 0.635, is below 0.7. The same counts' α = 0 values match round 1's FakeMarrakesh rehearsal
  of the identical circuits: 0.450 against 0.443 for the interior, and 0.625 against 0.626 for the
  boundary at t = 3.
* *`armN.py`'s rule:* PARTIAL/INVESTIGATE. The α = 1 value is 0.060 against the circuits' 0.028.
* *The draft amendment's fit:* PASS.
  * t = 2: c = 0.694 ± 0.016, b = +0.043 ± 0.004, p = 0.37.
  * t = 3: c = 0.633 ± 0.012, b = +0.047 ± 0.005, p = 0.39.

  Here the noise does not only damp: it adds interior charge, so the α = 1 value lies above the
  circuits' value rather than nearer 0. Decay of the string's excited links would create exactly
  such charge, which is an inference from the model, not something checked separately here. The
  affine fit absorbs the offset, so the rule tests the α-dependence and not the offset. Primary
  test 1's per-point 3σ clause fails at t = 2 and 3 (largest |z| 19.8 and 39.2).
* *Selectivity at t = 3:* the boundary drop is 1.5σ, below C3's 2σ threshold, so the forward ratio
  (−39.5) gets no interval. Its 16th to 84th percentiles, −74 and −22, are bounded but wide. The
  inverse is −0.025 (68%: −0.040 to −0.009), against an exact −0.022. At t = 2 the boundary drop is
  4.1σ and the forward ratio is −12.9 (68%: −17.3 to −10.8), against an exact −43.7.

Figure 4 shows these values against the circuits' and the continuous-time curves.

## 6. Refinements

See CHANGES.md §4. In outline:
* The package as received is kept read-only with hashes, and unpacked with checks.
* α is ported verbatim, and round 1 is unchanged.
* `bundle_armN/` is regenerated, with a README that describes the real commands.
* The runner's Arm N commands use round 1's submission guard, R2 and R3, and the witness's ring and
  backend. A second Arm N job is refused once one is recorded, also when it was recorded while the
  prompt waited. Circuits are pinned by sha256: the bytes of qiskit 2.6.1's OpenQASM 3 exporter,
  and under another qiskit the refusal says so. Each job record holds the ISA hashes.
* For round 1's jobs too:
  * session.json is written atomically, and a job recorded by another command is never overwritten;
  * a real submission interrupted after the typed yes leaves a marker that blocks a second one, and
    `resolve-pending` records the job found in IBM's list or removes the marker;
  * `fetch` updates only its own job's record after its wait, refuses results that do not fit the
    record, and records a job that ended without results.
* `analyze-armN`:
  * reports the rule as written and `armN.py`'s rule side by side, without ODR-lite;
  * adds joint-bootstrap errors, the selectivity ratio and its inverse, and the calibration's age;
  * computes the draft amendment's statistics.
* There are 43 more offline guard tests, for 98 in all. A mutation test disables each of the 43
  checks the Arm N commands and the new protections rely on, one at a time, and requires a named
  case to fail (`notes/review-2026-11-05/guard_mutations_armN.json`). The cases are:
  * the Arm N real path reaching the guard;
  * circuit pins in the submission and synthetic paths, and under another qiskit;
  * R2, R3 and unverified manifests;
  * ring and backend binding, both halves;
  * no second job, no synthetic overwrite;
  * the pending marker: written only after the yes and only on the real path, refused, cleared, and
    resolved with `resolve-pending`;
  * a second command waiting at its prompt, and a job recorded during a submission;
  * `fetch` keeping a job recorded during its wait, refusing another job's results, and recording a
    failed job;
  * `validate` keeping the manifest of an Arm N job;
  * `export-isa --job armN`;
  * Arm N rehearsals refused in `hardware_run/`.
* `run.sh` gains an `armN` stage and an Arm N fake-backend rehearsal. `verify.sh` checks the Arm N
  verdicts and main numbers against the receipt.

## 7. Go / no-go, and the commands

* **As pre-registered: no-go.** The rule as written fails a faithful device and can pass one that
  is off (§4). The code as received can print PASS depending on the files in the folder (§4).
* **With the draft amendment adopted first: a legitimate test of how the device follows the
  commanded α-dependence,** at about 86 s of QPU time by IBM's quick formula, after a witness job
  (about 17 s). It does not test the state preparation (§4), and it says nothing about MNF (§3).

If Joey decides to run it, these are the steps, from the repository root and in the `--workdir`
of a validated witness job: round 1's, or a new attempt's. They need Joey's saved account (README_RUN.md
step 0); Joey types the key. Run one runner command at a time in that folder.

```bash
.venv/bin/python -I code/run_on_ibm.py submit-armN
```

```bash
.venv/bin/python -I code/run_on_ibm.py fetch --job armN
```

```bash
.venv/bin/python -I code/run_on_ibm.py analyze-armN
```

`submit-armN` shows the backend, ring, instances and plan, then waits for `yes` typed at the
terminal. Without a verified manifest from that folder's own witness job, it refuses. If it stops
with an error or Ctrl-C after the yes, it leaves a marker and refuses to submit again. Its message
gives the start time in UTC and local time, and says to check IBM's job list and then run
`resolve-pending`. If IBM ends the job without results, `fetch` records that, and a new attempt goes
in a new `--workdir`. For Arm N that folder first needs `rings` with the recorded backend and ring,
a new witness job, `fetch --job witness` and `validate`.

## 8. Claim register

| Status | Claim |
|---|---|
| VERIFIED | The Arm N circuits implement round 1's arm-A circuits with the P1 X P1 Trotter angle scaled by (1 − α); `reference_armN.json` is their exact Trotterized prediction (QASM replay; independent model to 5×10⁻⁷). |
| VERIFIED | The α = 0 circuits are byte-identical to round 1's `A_{str,vac}_n{2,4,6}`; gate counts and two-qubit depth do not depend on α. |
| VERIFIED | PREREGISTRATION_armN.md's table is continuous-time evolution, not the circuits' values; at α = 0 it is about 9σ (13σ with the pre-registered errors) from what a perfect device measures at 8000 shots. |
| VERIFIED | As written, the pass rule fails a perfect device (α = 1 interior 12.7–13.8σ from 0) and passes a device whose P1 Y P1 rotation is 25% short (exactly, and in 2 of 3 runs through the runner); `armN.py` applies a different rule. The draft amendment's C1 also passes that device in 2 of 3 runs: it tests the α-dependence, not the state preparation. |
| VERIFIED | Damping that does not depend on α cannot create or remove the selectivity ratio; the exact ratio is negative (−45 at t = 3). |
| VERIFIED | On identical counts, `armN.py`'s verdict depends on whether a round-1 `physics_counts.json` is in the folder (ODR-lite). |
| VERIFIED | The refined `analyze-armN` reproduces `armN.py`'s numbers and verdict on the same counts, in a folder without `physics_counts.json`. |
| INFERRED | No hardware outcome can confirm or refute the MNF hypothesis as stated: it is a property of H(α), which the circuits fix. |
| SIMULATED (FakeMarrakesh noise model; not a hardware prediction) | The rule as written reports PARTIAL/AMBIGUOUS: the α = 1 interior is 0.060, 12.4σ from 0, and the boundary 0.635 < 0.7. The draft amendment's affine fit passes at t = 2 and 3, with c = 0.69 and 0.63 and an offset b ≈ +0.045. |
| OPEN | Everything that needs hardware. |
