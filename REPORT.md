# SU(2) heavy-quark string breaking, round 1: reproduction, comparison and refinement

**Note added 2026-12-01.** This report is kept as written between 2026-11-04 and 2026-11-11, when
all of its work was classical simulation. Its statements that no quantum hardware was used, that
round 1b is a candidate with a draft pre-registration, and that hardware questions are open
describe that time; "reproduction" in its title means that the bundle was regenerated and
checked, not that the paper's experiment was reproduced. On 2026-11-23 round 1b's pre-registration
was adopted as drafted, in commit
`276e82e` (18:34:29Z by its self-reported commit time). Round 1b, this project's reconstruction of
the paper's measurement protocol, then ran as a pre-registered hardware test on `ibm_marrakesh`
(IBM Quantum, https://quantum.cloud.ibm.com/, 2026), after round 1's witness job, which passed;
IBM created the two jobs about 45 and 49 minutes after that commit. The result is **FAIL**: the
largest deviation of the mitigated profile from exact at x = 5..8 is 0.014, 0.028 and 0.092 at
t = 1, 2, 3, where the rule allows 0.06; at t = 3, site x = 7 reads 0.750 against an exact 0.657.
The FAIL concerns this device, ring and mitigation, not the paper's physics. The pre-registration
is recorded in this repository's git history only and is not publicly time-stamped. The run, its
caveats and how to check it are in [REPORT_round1b_hardware.md](REPORT_round1b_hardware.md). In
this project, round 1's physics job and Arm N never ran on hardware; round 1's 15 witness and
calibration circuits ran unchanged as round 1b's witness job. The refinements, checks and reviews
in this repository, and both post-run checks of the hardware result, were made by Claude Code
agents under Joey's direction; "independent" in this report means separate code, not a separate
party. We acknowledge the use of IBM Quantum services for this work. The views expressed are those
of the authors, and do not reflect the official policy or position of IBM or the IBM Quantum team.

Working copy of 2026-11-04 for the round-1 bundle received by Joey Messina
(`su2hq_round1_bundle.zip`, sha256 `8a8e5ba2…`; the bundle names no author). The refinements,
checks and this report were produced with Claude Code under Joey's direction. Everything here is
classical simulation on a laptop. **No quantum hardware was used.** Hashes, versions and the run
receipt are in `results/`. `./verify.sh` re-derives the listed hashes and checks the main verdicts
and numbers.

## Summary

**What it is.** A pre-registered hardware experiment for IBM Heron. Its stated aim is to reproduce
the 12-qubit string-breaking run of Ciavarella, PRD 111, 054501 (2025), on `ibm_marrakesh`, and
to compare two state-preparation angle sets ("arms"). It consists of:
* 41 circuits (OpenQASM 3);
* their exact predictions;
* a register-integrity witness suite;
* a mitigation scheme ("ODR-lite") and a runner.

**What reproduces.** Everything the bundle computes about itself:
* The bundle regenerates byte for byte from its own code on a pinned 2026 software stack.
* Its circuits, read back from QASM, produce its reference values.
* An independent sparse-matrix model of the paper's Hamiltonian reproduces those values to
  5×10⁻⁷.
* Its circuit depths (44–172 two-qubit layers, mirrors 88–344) hold on ibm_marrakesh's real
  coupling map (Heron r2), from qiskit-ibm-runtime's FakeMarrakesh snapshot.

**What does not.** Three things, in order of weight:

1. *It is not the paper's measurement.* The paper undoes the state preparation, applying U†(θ)
   before measuring. Round 1 does not, so its predicted profiles are not the paper's for either
   arm. They differ by up to 0.04 at the string walls for arm A, and by up to 0.17 in the interior
   for arm B.
2. *The arms are mislabelled.* Arm B, called the "improvement", is the paper's own SC²-VQE optimum
   at 12 sites. Arm A, called the "reproduction", is not a point the paper reports. It is the
   angle pair that best fits the classical-simulation column of the paper's Tables I–V under
   round 1's no-U† protocol. Every starting point tried reaches it, to 3×10⁻⁷ (rms 0.016).
3. *The pre-registered pass rule fails the paper's own published hardware data.* Applied with the
   paper's own error bars, it fails at t = 2 and 3. Because it counts deviations in units of the
   run's statistical error, its strictness depends on the error bars, and so on the shot count and
   the mitigation (COMPARISON.md §6).

The bundle's install steps also could not run on this Ubuntu 26.04 laptop, and parts of its
analysis did not compute what its pre-registration says.

**How it compares.** It shares with the paper the Hamiltonian, lattice, couplings, string, ansatz,
Trotter formula, time step, block-level circuits, CNOT count and two-qubit depth per step. It
differs chiefly in four places:
* the missing U†;
* a cruder error mitigation;
* a fixed qubit layout;
* fewer shots: 8000 per circuit against the paper's 640,000 per time slice, which is 80× fewer if
  that count is per circuit (the paper does not say).

It also stops at t = 5 where the paper goes to t = 13, and uses a different readout correction.
It targets a different device: Heron r2, not r1, according to qiskit-ibm-runtime 0.51.0's
fake-backend configurations. COMPARISON.md classifies each difference.

**What was done.**
* The bundle runs on Ubuntu without sudo, from one command, with hash-pinned dependencies and
  hashed outputs.
* The runner's hardware path is exercised offline on a fake Heron backend.
* Its submission path now refuses an unpinned, mismatched or paid instance, an unreadable plan and
  a confirmation that does not come from a terminal. It records each job's ring, backend, instance
  and circuits (§6).
* It evaluates the pre-registered rules where the text is definite: sites x = 5..8, t ≤ 3, 3σ,
  and the witness criterion. Where the text is not definite, it takes a reading. The runner's
  results label the two scrambled-control readings, and this report states all four:
  * raw or rescaled, taken per time;
  * χ²/dof < 3 for "~ O(1)";
  * the draft amendment's boundary score;
  * the mirror return measured to |0…0⟩, which is what the circuit does, rather than "the string
    basis state" (Amendment 1, A1).
* A candidate "round 1b" with the paper's protocol is prepared. Since 2026-11-10 it has a hardware
  path in the runner, a draft pre-registration and a checklist (§5, §6).
* Every change is listed in CHANGES.md. Proposed corrections to the pre-registration are a draft
  (PREREGISTRATION_AMENDMENT_1.md), and the decisions are Joey's (DECISIONS.md).

## 1. Inventory of the bundle as received

`as-received/` holds it unchanged: the zip, its extracted tree (verified member by member), and two
loose duplicates (byte-identical). The bundle's files are dated 2026-07-21.

| File | Content |
|---|---|
| `fast_engine.py` | Exact gate-level simulator of the qubit model (3-qubit blocks on a statevector) |
| `circuits_v2.py` | Qiskit builders: 4-CX kinetic and ansatz blocks, slot-scheduled layers, Trotter steps with merged half-steps, mirrors, scrambled control, witness and calibration circuits, self-checks |
| `make_bundle.py` | Writes `bundle/`: `reference.json`, 41 QASM files, `PREREGISTRATION.md`, `README_RUN.md`, `inventory.json` |
| `measurement_manifest.py` | Register-integrity rules R1–R4: a clbit→link manifest that must be verified by a witness suite before any physics decoding |
| `run_on_ibm.py` | Ring finder, submit/fetch through qiskit-ibm-runtime SamplerV2, validate, analyze, and a synthetic rehearsal |

The circuits are 13 witness, 2 calibration, 20 physics (2 arms × string and vacuum × t = 1..5),
5 mirrors and 1 scrambled control. That is 250,000 shots in all. No hardware counts were in the
bundle. That round 1 has not been run on hardware is for Joey to confirm.

**Toolchain:** Qiskit, qiskit-ibm-runtime (≥ 0.40) and NumPy; no Aer.

**Claims it makes:** the depths 44/76/108/140/172 and 344 for the t = 5 mirror, block identities
exact to 1e-12, "paper-parity depth" (428/26 ≈ 16.5 per step), "accuracy to ~204 on the same
processor family", the identity of the two arms, and the shot and QPU budget.

## 2. Reproduction

Commands are in `run.sh`; outputs are in `results/asis/`, `results/refined/` and, for the QASM
replay and the independent model, `results/checks/`.

| Claim or property | Result |
|---|---|
| The bundle regenerates from its code | **Yes.** 45/45 files byte-identical (qiskit 2.6.1, numpy 2.5.4, CPython 3.14.4) |
| Kinetic and ansatz blocks equal their closed forms | **Yes.** Worst entry difference 3.3×10⁻¹⁶ |
| Full circuit equals the engine (N = 8, 3 steps) | **Yes.** 4.9×10⁻¹⁶ |
| 2Q depths after transpiling to CZ on a 12-ring | **Yes.** 44/76/108/140/172 at t = 1..5; the t = 5 mirror 344; CZ counts 264..1032. The same holds on FakeMarrakesh's real coupling map: every one of the 41 circuits transpiles to its expected cost |
| The shipped QASM reproduces `reference.json` | **Yes.** To the file's 6-decimal rounding (max 4.98×10⁻⁷). Mirrors return to \|0…0⟩ with probability 1. |
| Independent model of Eq. (2) and Eq. (11) reproduces `reference.json` | **Yes.** 4.98×10⁻⁷ (`checks/exact_model.py`, no shared code) |
| Measurement-manifest self-tests | **Yes** |
| `run_on_ibm.py all --synthetic` runs end to end | **Yes**, but the rehearsal is circular. Its noise model, global depolarizing, is exactly the model ODR-lite inverts, so the rescaled columns agree by construction. |
| The install steps of `README_RUN.md` | **No.** Ubuntu 26.04's python3 has no pip and no ensurepip. PEP 668 blocks system installs. `python` does not exist, and the indented heredoc breaks when pasted. Fixed without sudo (`env/bootstrap_venv.sh`). |
| The pre-registered analysis | **Not as written.** The code maximised \|z\| over all 12 sites instead of x = 5..8, never produced a PASS/FAIL, did not compute the "boundary-structure score", and enforced a 15% witness tolerance where the text says 5%. The witness criterion is now evaluated as written, and the physics criterion where its text is definite (x = 5..8, t ≤ 3, 3σ). Where the text is not definite, a reading is taken: raw or rescaled per time, the mirror return to \|0…0⟩ (Amendment 1, A1), χ²/dof < 3 for "~ O(1)", and the draft amendment's boundary score. The runner's results label the last two. The original numbers are unchanged on identical counts (542/542 fields). |
| "paper-parity depth" and "accuracy to ~204" | **Partly.** Per Trotter step, both circuits cost 16. "428/26 = 16.5" misreads the bookkeeping. The paper states block depths (6 per fused K_o–K_e pair, 4 for E + m) and totals, which fit 428 = 16 × 26 + 12. It does not say whether its totals count U and U†. On this reconstruction the 12 is U plus U†, which round 1 lacks. The paper's 204 (t ≈ 6) was reached on ibm_torino (Heron r1 according to qiskit-ibm-runtime's FakeTorino configuration) with U†, same-depth ODR, layout randomisation and 640,000 shots per time slice. It is not headroom for round 1's protocol. |
| Shot budget "15 × 2000 + 26 × 8000 ~ 240k" | **Slightly off.** 13 × 2000 + 2 × 8000 + 26 × 8000 = 250,000. IBM's quick formula gives about 1.5 min of QPU time, but IBM states it for jobs without advanced error mitigation, and the runner enables twirling and dynamical decoupling. The formula and its caveat are from IBM's guide "Estimate job run time", read on 2026-11-04 and not saved here (URL in `notes/research-2026-11-04/code_audit.md`). |

## 3. Independent checks of the physics

* **Trotter error.**
  * At dt = 0.5 the Trotterized vacuum-subtracted profiles differ from exact continuous-time
    evolution by up to 0.15 (t = 4–5).
  * At x = 6, t = 5 the Trotterized value is 0.306 against an exact 0.154 (arm A).
  * The bundle, like the paper, compares the hardware with the Trotterized circuit. That is the
    right target for testing a device; it is not a statement about continuum dynamics.
* **The arms.**
  * Vacuum fidelity per site is constant in N, as expected for a product-like ansatz: 0.99631 for
    arm A and 0.99999 for arm B.
  * The total is 0.957 (A) and 0.99986 (B) at 12 sites, and 0.943 and 0.99981 at 16.
  * The energy density error is 1.6×10⁻² (A) against 5.8×10⁻⁵ (B).
  * The only minimum of ⟨H⟩ in |θ| ≤ 0.8 is at (0.1775, 0.048). At 12 sites, arm B's energy is
    2.1×10⁻⁴ above it, although its second angle is 0.06 larger. Arm A's is 0.19 above it.
  * (`results/checks/exact_model.json`)
* **The paper's own optimisation, redone.** Maximising the paper's average fidelity (Eq. 7), with
  exact vacuum and single-meson eigenstates at L = 2..6, recovers the paper's plotted optimum (digitized)
  (Figs. 5–7) to within 1×10⁻⁵ in θ and 2×10⁻⁷ in O.
  * At L = 6, every starting point, arm A included, converges to θ* = (0.17868776, 0.10589499).
  * Arm B scores O = 0.9988539, essentially the optimum.
  * Arm A scores 0.960, and its score falls with L: 0.988 at L = 2.
* **The scrambled control.**
  * Its exact profile is about 0.5 at every site, the value of a maximally mixed state.
  * With a re-implementation of the runner's analysis and its "OK if χ²/dof < 3" rule, 8000 shots
    and 1% readout error, it labels devices OK at these rates (`results/checks/scrambled_power.json`,
    100 trials each):

    | Depolarizing fraction | Labelled OK |
    |---|---|
    | 0.5 | 96% |
    | 0.75 | 76% |
    | 1.0 (fully depolarized) | 20% |
  * These rates come from simulation under global depolarizing noise.
  * It does catch gross mislabelling: arm A's t = 1 string circuit analysed as the scrambled one
    gives χ²/dof in the tens of thousands. It cannot show that the analysis chain works.

## 4. Comparison with the reference experiment

See COMPARISON.md. In brief:

* **Same:** theory, lattice, couplings and string; ansatz, Trotter formula and time step; block
  circuits; CNOT count and 2Q depth per n. The meson gap at 12 sites, 3.744983, matches E(p = 0)
  digitized from the paper's Fig. 13 (10 physical = 20 staggered sites; the gap has converged in
  size).
* **Different:** round 1 omits U†(θ) before measurement.
  * The paper's protocol with the paper's angles, simulated exactly, reproduces all 156 values of
    the paper's published classical column (Tables I–XIII): max deviation 0.0070, rms 0.0021.
  * The residuals are consistent with that column being itself a finite-shot simulation of about
    1.3×10⁴ shots per circuit. This is an inference; the paper does not say.
  * Round 1's references do not reproduce the column. Over round 1's own times, t = 1..5, arm A is
    off by up to 0.041 (rms 0.016) and arm B by up to 0.171 (rms 0.045).
  * Extended to t = 13 with the same protocol, the gaps are 0.071 for arm A and 0.171 for arm B.
  * Swapping in the infinite-volume angles, the other Trotter order or exact evolution makes the
    fit 4–14 times worse.
* **Simplified:** mitigation (a global double-depth mirror against the paper's same-depth,
  per-observable ODR), a fixed layout against randomized, and 8000 shots per circuit against the
  paper's 640,000 per time slice.
* **Wrong in the pre-registration:**
  * the arm labels;
  * arm A's consistency with Fig. 5: its average fidelity falls from 0.988 to 0.960 over
    L = 2..6, while Fig. 5's optimum stays at 0.9987–0.9990 (digitized);
  * the mirror target;
  * the shot arithmetic.
* **The pass rule on the paper's own data:** with the paper's error bars it gives PASS at t = 1
  (max |z| 2.4) and FAIL at t = 2 (7.0) and t = 3 (4.9). Both failures are at site x = 8, where the
  paper's largest deviation for t ≤ 3 is 0.039.

![Vacuum-subtracted charge profile at t = 1, 2, 3](results/figures/fig1_profiles.png)

*Figure 1.* Vacuum-subtracted charge profile at t = 1, 2, 3 for four series:
* the paper's published classical column (points);
* the paper's protocol simulated exactly with the paper's angles (blue);
* round 1's arm A (orange) and arm B (green), both without U†.

![Meson number against time](results/figures/fig2_meson_number.png)

*Figure 2.* Meson number ½ Σ_x D_x against t. The paper's ibm_torino points carry the table
errors added in quadrature, which ignores correlations between sites. The paper's own Fig. 14
plots bootstrap errors for the same quantity. Digitized, they are 0.7 to 3.4 times the bars drawn
here, and larger at 10 of the 13 times (`notes/research-2026-11-04/reader_B_digitized/`).

## 5. Rehearsal on a fake Heron r2 noise model (simulation, not a hardware prediction)

**Note added 2026-12-01.** This section is simulation only and is kept as written before round 1b
ran on `ibm_marrakesh` on 2026-11-23; the hardware result is in
[REPORT_round1b_hardware.md](REPORT_round1b_hardware.md). The rehearsals below ran on another ring,
which shares no qubit with the hardware ring, so they anticipated the circuit position where the
run failed (x = 7 at t = 3), not these qubits. As in the rehearsals, t = 1 and 2 were within the
rule on hardware (0.014 and 0.028). Several expectations stated below did not hold:
* **The size of the t = 3 excess.** 0.092 on hardware, well over the tolerance of 0.06; the two
  rehearsal samples (0.060 and 0.080) sat near it.
* **Its shape.** On hardware x = 6 and 7 are +0.024 and +0.092 off at t = 3, so the excess is
  mostly even under the string's reflection. The rehearsal's was mostly odd, the part this section
  puts down to site-dependent noise on one ring. The even part is not explained.
* **The mirror average.** On hardware it removes 46% and 37% of the deviation at t = 2 and 3, not
  more than half, and is still 0.058 off at t = 3.
* **The meson number.** On hardware it is 0.063 off at t = 2 and 0.077 off at t = 5. Its agreement
  at t = 3 (1.667 against 1.672) is a cancellation: the string sites x = 5..8 add +0.051 and the
  other sites −0.055.
* **The scale of the paper's deviations.** The hardware's largest deviations are 1.05, 1.01 and
  2.4 times the paper's at t = 1, 2, 3: not within a factor of 2 at t = 3.

The mirror average and the meson number are diagnostics, reported without a verdict.

**Set-up.**
* **Path:** the runner's own submission path, run in qiskit-ibm-runtime's local mode on
  `FakeMarrakesh`. That is IBM's calibration snapshot of `ibm_marrakesh`, dated 2025-02-26, shipped
  with qiskit-ibm-runtime 0.51.0.
* **Ring:** the runner chose `[11, 12, 13, 14, 15, 19, 35, 34, 33, 32, 31, 18]` (mean CZ error
  0.0020, mean readout error 0.0076).
* **Circuits:** transpiled as the runner does, to 2Q depths 44..172, and the mirrors to twice that
  (88..344).
* **Simulation:** exact density matrices with qiskit-aer 0.18.2, sampling seed 20261104, at the
  bundle's shot counts: 2000 for each witness circuit and 8000 for every other circuit, 250,000 in
  all.

**The noise model.** Local mode ignores twirling and dynamical decoupling. The
noise model is the one qiskit-ibm-runtime 0.51.0 builds from the snapshot: gate depolarizing,
thermal relaxation during gates, and readout error. It adds relaxation only on explicit delays,
which these circuits do not contain. It has no crosstalk, leakage or drift. This is a plausibility
check of the analysis on realistic local noise, not a prediction of today's device.

**Round 1.** The refined runner (`run_on_ibm.py all --fake FakeMarrakesh`) produced the numbers
below. With `./run.sh --with-asis-noise`, as in the recorded run, the as-received runner also runs
through the same fake-backend rehearsal, on the same seeds. `checks/noise_rehearsal.py` drives it
and replaces only its backend and job lookup. Their witness and physics counts are byte-identical,
and the two analyses agree exactly on all 542 fields the as-received one writes
(`results/noise/asis_vs_refined.json`).
* **Witness.** PASS, including the pre-registered criterion: every modal outcome is correct and
  the worst readout error is 2.8%.
* **Mirror return** (readout-corrected), t = 1..5: 0.40, 0.21, 0.12, 0.070, 0.042.
* **Pre-registered verdict.** **FAIL** for both arms at every t ≤ 3, raw and rescaled alike.

Largest deviation from the exact reference at the pre-registered sites x = 5..8, given as
arm A / arm B. For scale, the last column is the paper's mitigated ibm_torino data against its own
classical column, at the same sites.

| t | raw | ODR-lite (pre-registered) | per-site mirror (exploratory) | paper's ibm_torino (published) |
|---|---|---|---|---|
| 1 | 0.20 / 0.19 | 0.40 / 0.40 | 0.047 / 0.049 | 0.014 |
| 2 | 0.32 / 0.33 | 0.75 / 0.76 | 0.097 / 0.081 | 0.028 |
| 3 | 0.42 / 0.39 | 1.09 / 1.08 | 0.20 / 0.19 | 0.039 |
| 4 | 0.51 / 0.51 | 1.50 / 1.51 | 0.20 / 0.20 | 0.046 |
| 5 | 0.58 / 0.58 | 1.95 / 2.01 | 0.23 / 0.21 | 0.086 |

* **ODR-lite overshoots.** Rescaled boundary values come out at 1.2 to 3.0, where the physical
  maximum is 1. The 12-qubit return probability decays much faster than a 2-site observable: at
  t = 1, √P_return is 0.63, while the per-site decay factors at x = 5..8 are 0.78–0.89. The audit
  passes predicted this failure mode from a toy model with local two-qubit noise
  (`notes/research-2026-11-04/physics_audit.md`, §2(j); `code_audit.md`, A1). The synthetic
  rehearsal could not show it,
  because its noise model is the one ODR-lite inverts exactly.
* **Per-site rescaling helps.** Taking each site's decay from the same mirror circuits gives
  deviations 2–4× smaller than raw and 5–9× smaller than ODR-lite. It is still 6–14σ from exact.
* **The scrambled control reports "INVESTIGATE".** Its χ²/dof is 4.6, although the analysis chain
  is correct; that is the value expected for a decohered device. Its boundary score is
  0.0002 ± 0.0048: no spurious string structure, so the null test does its job.

**Round 1b (candidate).** This uses the same fake backend, ring, transpiler settings and seed.
It differs from round 1 in four ways (`results/candidate/fake_marrakesh_rehearsal.json`; the circuits
are listed in `candidates/round1b/bundle/inventory.json`):
* the paper's protocol: U† before measurement, and the paper's angles;
* paper-style ODR: same-depth backward/forward reference circuits, with per-site rescaling of
  Z_x Z_x+1;
* one arm, times t = 1..6, and the readout calibration in the physics job;
* no scrambled control.

| t | 2Q depth | raw | paper-style ODR (max \|z\|) | paper's ibm_torino (published) |
|---|---|---|---|---|
| 1 | 52 | 0.23 | 0.022 (2.5) | 0.014 |
| 2 | 84 | 0.36 | 0.033 (2.6) | 0.028 |
| 3 | 116 | 0.47 | 0.060 (4.0) | 0.039 |
| 4 | 148 | 0.54 | 0.097 (5.5) | 0.046 |
| 5 | 180 | 0.62 | 0.059 (2.1) | 0.086 |
| 6 | 212 | 0.67 | 0.073 (3.1) | 0.114 |

* **Paper-style ODR brings it to the paper's scale.** It cuts the largest deviation 8–11× from raw
  at t ≤ 3 (6–11× over t = 1..6), to within about a factor of 2 of the paper's published hardware
  deviations. This is on a simulated noise model, without twirling, dynamical decoupling, TREX
  (twirled readout error extinction) or layout randomisation.
* **Within 0.04 and 3σ at t ≤ 2, not at t = 3.** At t ≤ 2 it is within 0.04, the tolerance
  Amendment 1 proposed, and within 3σ of exact with its own 8000-shot ODR errors. The 3σ pass does not mean it is
  closer to exact than the paper's data. At t = 2 its largest deviation, 0.033 at x = 7, has an ODR
  error of 0.013 (z 2.6). The paper's largest deviation at t = 2 is smaller, 0.028 at x = 8. Its
  error there is 0.004, so it fails the same rule (|z| 7.0). At t = 3 round 1b fails both, at one
  site: x = 7, 0.0597 off (about 4σ). The draft pre-registration's rule, 0.06, it passes at every
  t ≤ 3 (below).
* **The remaining error is not symmetric.** At t = 3, x = 6 reads 0.627 and x = 7 reads 0.717,
  against an exact 0.657 for both. Before ODR the two sites agree, at 0.437 and 0.438, so the
  difference enters through the per-site ODR factors. Site-dependent noise on this one ring is the
  most likely cause. No run here isolates it. The paper randomised the site-to-qubit assignment
  per circuit, which would average site-dependent noise. Averaging the reflection-related sites x = 6
  and 7 here gives 0.672, 0.015 off. Since 2026-11-10, `analyze-round1b` reports that mirror
  average, without a verdict. Layout randomisation is neither implemented nor simulated (open
  question 6).
* **The meson number.** With ODR it tracks the exact value within 0.06 for t ≤ 5, and is 0.11 low
  at t = 6.

**Round 1b through the runner (2026-11-10).** `all-round1b --fake FakeMarrakesh` sends the same
circuits through the real submission path, witness job included, at the draft pre-registration's
16,000 shots (`results/noise/fake_marrakesh_round1b_results_round1b.json`). It is a second sample of
the same noise model:

| t | 16,000 shots: paper-style ODR, max \|dev\| at x = 5..8 (max \|z\|) | 16,000 shots: mirror-averaged | 8000 shots (the sample above) |
|---|---|---|---|
| 1 | 0.023 (3.7) | 0.015 | 0.022 |
| 2 | 0.030 (3.6) | 0.012 | 0.033 |
| 3 | 0.080 (7.6) | 0.033 | 0.0597 |

* **The two samples agree within their errors.** At x = 5..8, over t = 1..6, they differ by at most
  2.1 combined standard errors.
* **The draft's rule (0.06).** The 16,000-shot sample passes at t = 1 and 2 and fails at t = 3, at
  x = 7 (0.737 against an exact 0.657). The 8000-shot sample passes it: its t = 3 deviation,
  0.0597, is just within 0.06, and it fails only the 0.04 and 3σ readings. So this noise model
  sits near the tolerance at t = 3, and shot noise decides which side a sample falls on.
* **The asymmetry is clearer.** In the 16,000-shot sample, at t = 3, D_6 − D_7 = −0.094 ± 0.011,
  where the exact profile has 0. Averaging each site with its mirror image, x with 13 − x, removes
  more than half of the deviation at t = 2 and 3, and a third of it at t = 1 (third column). The analysis reports that average without a verdict
  (DECISIONS.md item 27).
* **Two analyses, one answer.** On the same counts, `analyze-round1b` and
  `checks/candidate_rehearsal.py` give the same profiles, errors, keep factors and meson numbers
  (difference 0.0). Both use the runner's readout inversion, so that part is shared code.
* **The synthetic rehearsal passes.** Its noise is global depolarizing, which ODR removes exactly:
  δ = 0.004, 0.004 and 0.009.

**Reading.** On this simulated noise model, round 1 as pre-registered fails its own criterion,
and its pre-registered mitigation makes the numbers worse, not better. Round 1b, with the paper's
protocol and paper-style ODR, has largest deviations 1.6 and 1.2 times the paper's published ones
at t = 1 and 2 at 8000 shots, and 1.7 and 1.1 times at 16,000. At t = 3 it is off at one site by
0.0597 (8000 shots) and 0.080 (16,000 shots),
around the draft's tolerance of 0.06; the paper's layout randomisation might help there (open
question 6). The last column of the first two tables is real hardware data, from another device
(ibm_torino) with the paper's own mitigation (layout randomisation, TREX, 640,000 shots per time
slice), and for round 1 from a different protocol. It is there for scale only.

![Rehearsal accuracy at x = 5..8](results/figures/fig3_rehearsal.png)

*Figure 3.* Largest deviation from exact at x = 5..8 on the FakeMarrakesh snapshot, simulation
only, for arm A (left) and arm B (right). Round 1 is shown raw (orange), with ODR-lite (green) and
with per-site rescaling (yellow, dashed). Round 1b with paper-style ODR (blue; the 8000-shot sample
of the second table) is the same in both panels. Here the colours mark the method, not the arm as in Figures 1 and 2. For scale, the black
points are the paper's published ibm_torino data against its own classical column: real hardware,
not simulation.

## 6. Refinements

See CHANGES.md. Physics and circuits are unchanged. The bundle regenerates byte-identically except
its README. In outline:

* **Ubuntu and reproducibility:** venv without sudo, hash-pinned wheels, one-command `run.sh`,
  `verify.sh`, paths independent of the current directory.
* **The hardware path:**
  * `--fake` local rehearsal through the real submission code;
  * a submission guard for real hardware (below);
  * the ring checked against the backend's coupling map as soon as it is set, and every circuit's
    transpiled cost asserted;
  * the ISA circuits written before the prompt, and the job's record in `session.json` holding its
    ring, backend, instance and the sha256 of every ISA file sent;
  * `export-isa`, which writes the ISA circuits of both jobs without submitting, and never rewrites
    those of a job already recorded;
  * a second submission of a recorded job refused, in rehearsals too: a new attempt needs a new
    `--workdir`. Synthetic counts never replace a recorded job's, a local `--fake` job is recorded
    only once its counts are written, and `--fake` must name the backend that `rings` recorded;
  * stale-manifest protection: a failed witness retires the verified manifest. Once a witness job is
    recorded, or witness counts or a verified manifest are in the folder, `rings` refuses to change
    the ring or backend. `validate` and `submit-physics` refuse a witness job from another ring or
    backend, and `validate` does not rewrite the manifest a physics job was submitted on. `analyze`
    refuses without a verified manifest;
  * `--instance` taking only a CRN, and rehearsals refused in `hardware_run/` and below;
  * `fetch` recording each job's metrics, usage and timestamps, and saying when a usage of 0 may
    mean IBM has not finished counting;
  * a hidden-prompt `save-account`.

  The guard refuses a submission:
  * unless a CRN is pinned, and both the service's active instance and the backend's own instance,
    where the job is sent, can be read and equal it;
  * if the plan cannot be read (including the "unknown" that qiskit-ibm-runtime 0.51 reports when
    its catalog lookup fails), unless `--allow-unverified-plan` is given after checking the plan by
    hand;
  * if the plan is not Open or the pricing is known and not free, unless `--allow-paid-plan`, which must never
    be passed for this experiment;
  * unless the "yes" comes from a terminal. Piped input is refused; the check is only that standard
    input is a terminal. No flag skips the prompt.

  Neither plan flag lifts the other's refusal.

  Fifty-five offline tests (`checks/runner_guards_test.py`; 98 with Arm N's, REPORT_armN.md §6, and
  232 with round 1b's, below) cover:
  * each refusal of the guard;
  * the ring and transpiled-cost checks;
  * the refusals in `hardware_run/`;
  * the manifest protections: R2, R3, and a failed witness retiring the manifest;
  * `export-isa`;
  * the record of a local fake-backend submission: the ring, backend and ISA sha256 are recorded,
    with an instance field (empty on a fake backend); a second submission is refused, real or
    `--fake`; `export-isa` leaves the submitted circuits alone and refuses another `--fake` backend;
    `rings` keeps the ranking and refuses a ring or backend change after the witness job, and after
    witness counts with no job; `validate` and `submit-physics` each refuse a hand-edited ring and
    a hand-edited backend; synthetic counts never replace a recorded job's; an interrupted local job
    is not recorded; `validate` keeps the manifest of a submitted physics job; and `fetch` refuses a
    local job without counts.

  The tests block socket connections, sends and name lookups, and their IBM service is a stub that
  fails loudly if reached. Each refusal case checks which refusal fired. save-account itself is not exercised.

  Added on 2026-11-05 with Arm N, for round 1's jobs too (CHANGES.md §4):
  * a real submission interrupted after the typed yes leaves a marker that blocks a second one until
    IBM's job list has been checked, and `resolve-pending` then records the job or removes the
    marker;
  * a second command waiting at its prompt sends nothing once the job is recorded;
  * `fetch` no longer erases a job recorded while it waited, refuses results that do not fit the
    record, and records a job that ended without results.
* **Round 1b's hardware path (2026-11-10; CHANGES.md §5):**
  * `submit-round1b`, `fetch --job round1b`, `analyze-round1b` and `all-round1b`, after round 1's
    witness job, with every refusal and protection of the other jobs;
  * its 26 circuits pinned by sha256, and the job's own readout calibration;
  * a real submission refused until `preregistration/PREREGISTRATION_round1b.md` is adopted. It
    must be committed in this repository byte for byte, with every module `code/*.py`, the exact
    reference and the paper's tables, carry the runner's parameters, name the backend, and the
    installed software must be the pinned one. `check-round1b` runs these checks on their own,
    before any QPU time is used (checklist step 0), and `export-isa --job round1b` runs them again
    with the backend `rings` chose, still before the witness job; `submit-witness` does not run
    them. The file is
    read again after the typed yes. The job record keeps its sha256 and commit, the code's hashes
    and how the ring was chosen. The analysis labels its verdict by them, and by whether another
    round-1b job sent earlier, under any pre-registration, is not recorded as ended without
    results;
  * a real round-1b job only in `hardware_run/` or a folder below it, where the analysis looks for
    earlier ones (a record there that cannot be read counts as one);
  * for every job (since 2026-11-11), `fetch` records a job as ended without results only when IBM
    reads it as failed or cancelled, and records IBM's reason. A wait for results that breaks
    off, through a dropped connection for instance, records nothing, and so does an id IBM does
    not return; `resolve-pending --id` corrects an id it recorded that `fetch` never fetched;
  * an analysis that gives the same profiles, errors, keep factors and meson numbers as
    `checks/candidate_rehearsal.py`'s on the same counts;
  * a mutation test that disables, one at a time, 175 of the runner's checks (round 1's submission
    guard and other checks, the Arm N review's and round 1b's): on this code the unmutated test
    file passes all 232 cases, and each of the 175 mutations is caught by a named failing case, 21
    of them message checks (`notes/review-2026-11-10/`).
* **The analysis:**
  * the pre-registered verdicts, as written where the text is definite;
  * the witness criterion as written;
  * the defined scrambled boundary score;
  * error bars that include calibration uncertainty, labelled not pre-registered;
  * per-site mirror rescaling, labelled exploratory;
  * input hashes.

## 7. Open questions

1. How well does ODR-lite, or paper-style ODR, work on the real device's noise? Only hardware can
   answer this; the rehearsal gives a model-dependent expectation.
2. Which angles did the paper load for its 12-qubit hardware run? It does not say. For the 104-site
   run it used the extrapolated angles. Finite-size angles near the L = 6 optimum reproduce its
   12-site classical column, and the L = 5, 6 and 7 angles fit about equally well. That is indirect
   evidence, and it does not single out L = 6.
3. Was the paper's classical column sampled? Its residuals against an exact simulation are
   consistent with about 1.3×10⁴ shots per circuit, but the paper does not say.
4. Can depth go below 16 per step? Combining round 1's half-step merging with the paper's CNOT
   cancellation suggests about 14. This was not implemented or verified.
5. Does the Open Plan currently offer `ibm_marrakesh` or `ibm_torino`? This needs Joey's account.
6. Would per-circuit layout randomisation, the paper's technique, or reflection-symmetry averaging
   remove the site asymmetry seen in the round-1b rehearsals? There x = 7 reads high from t = 1 and
   is 0.060–0.080 off at t = 3. Layout randomisation is not implemented. Reflection averaging is
   reported by `analyze-round1b`, without a verdict; on the 16,000-shot sample it brings t = 3 to
   0.033.

## 8. Claim register

| Status | Claim |
|---|---|
| VERIFIED | The bundle's circuits implement Eq. (2) with the second-order Trotter formula Eq. (11) at dt = 0.5 on a 12-link ring. Its reference values are their exact Trotterized predictions. |
| VERIFIED | Arm B is the paper's SC²-VQE optimum at 12 sites to within 3×10⁻⁵. |
| VERIFIED | Round 1 omits U†(θ) before measurement. The paper's protocol with the paper's angles reproduces all 156 values of the paper's published classical column to max 0.0070 (rms 0.0021); round 1's references do not (up to 0.041 for arm A and 0.171 for arm B over t = 1..5). |
| VERIFIED | The pre-registered pass rule, with the paper's own error bars, fails on the paper's own published hardware data at t = 2 and 3. |
| VERIFIED (in simulation) | Under global depolarizing noise, the scrambled control's χ² rule cannot distinguish a working device from a heavily depolarized one. It does catch gross mislabelling. |
| VERIFIED | Arm A is the least-squares fit, without U†, to the classical-simulation column of the paper's Tables I–V. All four starts tried reach (0.116298, 0.248276) to 3×10⁻⁷, at rms 0.016. With U†, the best fit, reached from two of the four starts, is (0.178388, 0.105618) at rms 0.0020, next to arm B. The other two starts stop at a worse local minimum, (0.081, 0.107), rms 0.0036 (`results/checks/arm_a_origin.json`). |
| INFERRED | The paper's classical column is a finite-shot simulation of about 1.3×10⁴ shots per circuit. Its residuals against the exact protocol have χ²/dof = 1 at that count; the paper does not say. |
| SIMULATED (FakeMarrakesh noise model; not a hardware prediction) | On the FakeMarrakesh snapshot, round 1 fails its pre-registered rule for both arms at every t ≤ 3. ODR-lite overshoots, giving values up to 3.0 where the maximum is 1. Round 1b, with the paper's protocol and paper-style ODR, is 0.022 and 0.033 off at t = 1 and 2. At t = 3 it fails both the 3σ rule and the proposed 0.04 tolerance, at one site (x = 7, 0.060 off). It passes the draft's 0.06 rule (0.0597). Through the runner at 16,000 shots, a second sample, it is 0.023, 0.030 and 0.080 off (x = 7), and fails that rule at t = 3. |
| OPEN | Everything that needs hardware. |
| HARDWARE (2026-11-23; row added 2026-12-01) | Round 1b's pre-registered test on `ibm_marrakesh`: FAIL at t = 3, x = 7 (0.092 > 0.06; 0.750 against an exact 0.657). The OPEN row above predates it. See [REPORT_round1b_hardware.md](REPORT_round1b_hardware.md). |
