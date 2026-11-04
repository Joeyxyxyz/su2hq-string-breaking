# SU(2) heavy-quark string breaking, round 1: reproduction, comparison and refinement

Working copy of 2026-11-04 for the round-1 bundle received by Joey Messina
(`su2hq_round1_bundle.zip`, sha256 `8a8e5ba2…`; the bundle names no author). Everything here is
classical simulation on a laptop. **No quantum hardware was used.** Hashes, versions and the run
receipt are in `results/`, and `./verify.sh` re-checks them.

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
* Its circuit depths (44–172 two-qubit layers, mirrors 344) hold on the real Heron r2 coupling
  map.

**What does not.** Three things, in order of weight:

1. *It is not the paper's measurement.* The paper undoes the state preparation, applying U†(θ)
   before measuring. Round 1 does not, so its predicted profiles are not the paper's for either
   arm. Up to 0.04 at the string walls for arm A, and up to 0.17 in the interior for arm B.
2. *The arms are mislabelled.* Arm B, called the "improvement", is the paper's own SC²-VQE optimum
   at 12 sites. Arm A, called the "reproduction", is not a point the paper reports. It is the
   angle pair that best fits the classical-simulation column of the paper's Tables I–V under
   round 1's no-U† protocol. Every starting point tried reaches it, to 3×10⁻⁷ (rms 0.016).
3. *The pre-registered pass rule fails the paper's own published hardware data.* Applied with the
   paper's own error bars, it fails at t = 2 and 3. Because it counts deviations in units of the
   run's statistical error, its strictness depends on the shot count (COMPARISON.md §6).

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

It also stops at t = 5 where the paper goes to t = 13, targets a different device (Heron r2, not
r1) and uses a different readout correction. COMPARISON.md classifies each difference.

**What was done.**
* The bundle runs on Ubuntu without sudo, from one command, with hash-pinned dependencies and
  hashed outputs.
* The runner's hardware path is exercised offline on a fake Heron backend.
* It now has guards against a paid instance and against stale state.
* It evaluates the pre-registered rules where the text is definite: sites x = 5..8, t ≤ 3, 3σ,
  and the witness criterion. Where the text is not definite, it labels the reading it takes:
  * raw or rescaled, taken per time;
  * χ²/dof < 3 for "~ O(1)";
  * the draft amendment's boundary score;
  * the mirror return measured to |0…0⟩, which is what the circuit does, rather than "the string
    basis state" (Amendment 1, A1).
* A candidate "round 1b" with the paper's protocol is prepared.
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

**Claims it makes:** the depths 44/76/108/140/172 and 344, block identities exact to 1e-12,
"paper-parity depth" (428/26 ≈ 16.5 per step), "accuracy to ~204 on the same processor family",
the identity of the two arms, and the shot and QPU budget.

## 2. Reproduction

Commands are in `run.sh`; outputs are in `results/asis/` and `results/refined/`.

| Claim or property | Result |
|---|---|
| The bundle regenerates from its code | **Yes.** 45/45 files byte-identical (qiskit 2.6.1, numpy 2.5.4, CPython 3.14.4) |
| Kinetic and ansatz blocks equal their closed forms | **Yes.** Worst entry difference 3.3×10⁻¹⁶ |
| Full circuit equals the engine (N = 8, 3 steps) | **Yes.** 4.9×10⁻¹⁶ |
| 2Q depths after transpiling to CZ on a 12-ring | **Yes.** 44/76/108/140/172 at t = 1..5; mirror 344; CZ counts 264..1032. The same holds on FakeMarrakesh's real coupling map: every one of the 41 circuits transpiles to its expected cost |
| The shipped QASM reproduces `reference.json` | **Yes.** To the file's 6-decimal rounding (max 4.98×10⁻⁷). Mirrors return to \|0…0⟩ with probability 1. |
| Independent model of Eq. (2) and Eq. (11) reproduces `reference.json` | **Yes.** 4.98×10⁻⁷ (`checks/exact_model.py`, no shared code) |
| Measurement-manifest self-tests | **Yes** |
| `run_on_ibm.py all --synthetic` runs end to end | **Yes**, but the rehearsal is circular. Its noise model, global depolarizing, is exactly the model ODR-lite inverts, so the rescaled columns agree by construction. |
| The install steps of `README_RUN.md` | **No.** Ubuntu 26.04's python3 has no pip and no ensurepip. PEP 668 blocks system installs. `python` does not exist, and the indented heredoc breaks when pasted. Fixed without sudo (`env/bootstrap_venv.sh`). |
| The pre-registered analysis | **Not as written.** The code maximised \|z\| over all 12 sites instead of x = 5..8, never produced a PASS/FAIL, did not compute the "boundary-structure score", and enforced a 15% witness tolerance where the text says 5%. The witness and physics criteria are now evaluated as written, and the two undefined scrambled-control terms get labelled operational definitions. The original numbers are unchanged on identical counts (542/542 fields). |
| "paper-parity depth" and "accuracy to ~204" | **Partly.** Per Trotter step, both circuits cost 16. "428/26 = 16.5" misreads the bookkeeping. The paper gives only totals, which fit 428 = 16 × 26 + 12. On this reconstruction the 12 is U plus U†, which round 1 lacks. The paper's 204 (t ≈ 6) was reached on ibm_torino (Heron r1) with U†, same-depth ODR, layout randomisation and 640,000 shots per time slice. It is not headroom for round 1's protocol. |
| Shot budget "15 × 2000 + 26 × 8000 ~ 240k" | **Slightly off.** 13 × 2000 + 2 × 8000 + 26 × 8000 = 250,000. IBM's quick formula gives about 1.5 min of QPU time, but IBM states it for jobs without advanced error mitigation, and the runner enables twirling and dynamical decoupling. |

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
  * The only minimum of ⟨H⟩ in |θ| ≤ 0.8 is at (0.1775, 0.048). Arm B is near it; arm A is not.
  * (`results/checks/exact_model.json`)
* **The paper's own optimisation, redone.** Maximising the paper's average fidelity (Eq. 7), with
  exact vacuum and single-meson eigenstates at L = 2..6, recovers the paper's plotted optimum
  (Figs. 5–7) to within 1×10⁻⁵ in θ and 2×10⁻⁷ in O.
  * At L = 6, every starting point, arm A included, converges to θ* = (0.17868776, 0.10589499).
  * Arm B scores O = 0.9988539, essentially the optimum.
  * Arm A scores 0.960, and its score falls with L: 0.988 at L = 2.
* **The scrambled control.**
  * Its exact profile is about 0.5 at every site, the value of a maximally mixed state.
  * With the runner's own analysis and its "OK if χ²/dof < 3" rule, 8000 shots and 1% readout
    error, it labels devices OK at these rates (`results/checks/scrambled_power.json`):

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
    L = 2..6, while Fig. 5's optimum stays at 0.9987–0.9990;
  * the mirror target;
  * the shot arithmetic.
* **The pass rule on the paper's own data:** with the paper's error bars it gives PASS at t = 1
  (max |z| 2.4) and FAIL at t = 2 (7.0) and t = 3 (4.9). Both failures are at site x = 8, where the
  paper's largest deviation for t ≤ 3 is 0.039.

![Vacuum-subtracted charge profile at t = 1, 2, 3](results/figures/fig1_profiles.png)

*Figure 1.* Vacuum-subtracted charge profile at t = 1, 2, 3 for four series:
* the paper's published classical column (points);
* the paper's protocol simulated exactly with the paper's angles (blue);
* round 1's arm A (orange) and arm B (aqua), both without U†.

![Meson number against time](results/figures/fig2_meson_number.png)

*Figure 2.* Meson number ½ Σ_x D_x against t. The paper's ibm_torino points carry the table
errors added in quadrature, which ignores correlations between sites.

## 5. Rehearsal on a fake Heron r2 noise model (simulation, not a hardware prediction)

**Set-up.**
* **Path:** the runner's own submission path, run in qiskit-ibm-runtime's local mode on
  `FakeMarrakesh`. That is IBM's calibration snapshot of `ibm_marrakesh`, dated 2025-02-26, shipped
  with qiskit-ibm-runtime 0.51.0.
* **Ring:** the runner chose `[11, 12, 13, 14, 15, 19, 35, 34, 33, 32, 31, 18]` (mean CZ error
  0.0020, mean readout error 0.0076).
* **Circuits:** transpiled as the runner does, to 2Q depths 44..172, and the mirrors to 344.
* **Simulation:** exact density matrices with qiskit-aer 0.18.2, sampling seed 20261104, at the
  pre-registered shot counts.

**What the noise model leaves out.** Local mode ignores twirling and dynamical decoupling. The
noise model comes from the snapshot: gate depolarizing, thermal relaxation during gates, and
readout error. It has no crosstalk, leakage, drift or idle-qubit decay. This is a plausibility
check of the analysis on realistic local noise, not a prediction of today's device.

**Round 1.** The refined runner (`run_on_ibm.py all --fake FakeMarrakesh`) produced the numbers
below. With `./run.sh --with-asis-noise`, as in the recorded run, the as-received runner
(`checks/noise_rehearsal.py`) also runs on the same seeds. `results/noise/asis_vs_refined.json`
records whether their counts are byte-identical.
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
  t = 1, √P_return is 0.63, while the per-site decay factors at x = 5..8 are 0.78–0.89. This is the
  failure mode predicted for ODR-lite under local noise. The synthetic rehearsal could not show it,
  because its noise model is the one ODR-lite inverts exactly.
* **Per-site rescaling helps.** Taking each site's decay from the same mirror circuits gives
  deviations 2–4× smaller than raw and 5–9× smaller than ODR-lite. It is still 6–14σ from exact.
* **The scrambled control reports "INVESTIGATE".** Its χ²/dof is 4.6, although the analysis chain
  is correct; that is the value expected for a decohered device. Its boundary score is
  0.0002 ± 0.0048: no spurious string structure, so the null test does its job.

**Round 1b (candidate).** This uses the same fake backend, ring, transpiler settings and seed,
with two changes from round 1 (`results/candidate/fake_marrakesh_rehearsal.json`):
* the paper's protocol: U† before measurement, and the paper's angles;
* paper-style ODR: same-depth backward/forward reference circuits, with per-site rescaling of
  Z_x Z_x+1.

| t | 2Q depth | raw | paper-style ODR (max \|z\|) | paper's ibm_torino (published) |
|---|---|---|---|---|
| 1 | 52 | 0.23 | 0.022 (2.5) | 0.014 |
| 2 | 84 | 0.36 | 0.033 (2.6) | 0.028 |
| 3 | 116 | 0.47 | 0.060 (4.0) | 0.039 |
| 4 | 148 | 0.54 | 0.097 (5.5) | 0.046 |
| 5 | 180 | 0.62 | 0.059 (2.1) | 0.086 |
| 6 | 212 | 0.67 | 0.073 (3.1) | 0.114 |

* **Mitigation brings it to the paper's scale.** The paper's mitigation cuts the deviation 10–20×
  from raw, to the same size as the paper's published hardware deviations. This is on a simulated
  noise model, without twirling, dynamical decoupling or layout randomisation.
* **It passes at t ≤ 2 and fails at t = 3.** At t ≤ 2 it is within both the pre-registered 3σ (with
  its own 8000-shot errors) and the proposed 0.04 tolerance. At t = 3 it fails both, at one site:
  x = 7, 0.060 off (about 4σ).
* **The remaining error is not symmetric.** At t = 3, x = 6 reads 0.627 and x = 7 reads 0.717,
  against an exact 0.657 for both. Site-dependent noise on one fixed ring breaks the reflection
  symmetry. The paper randomised the site-to-qubit assignment per circuit, which averages this
  out. Averaging the mirror sites x = 6, 7 here gives 0.672, 0.015 off. Neither is implemented
  (open question 6).
* **The meson number.** With ODR it tracks the exact value within 0.06 for t ≤ 5, and is 0.11 low
  at t = 6.

**Reading.** On this simulated noise model, round 1 as pre-registered fails its own criterion,
and its pre-registered mitigation makes the numbers worse, not better. Round 1b, with the paper's
protocol and mitigation, reaches the paper's level of agreement for t ≤ 2. At t = 3 it misses at
one site, where the paper's layout randomisation would probably help. The last column of the
table is real hardware data from a different protocol and device. It is there for scale only.

![Rehearsal accuracy at x = 5..8](results/figures/fig3_rehearsal.png)

*Figure 3.* Largest deviation from exact at x = 5..8 on the FakeMarrakesh snapshot, simulation
only. Round 1 is shown raw, with ODR-lite and with per-site rescaling; round 1b with paper-style ODR.
The paper's published ibm_torino deviations are drawn for scale.

## 6. Refinements

See CHANGES.md. Physics and circuits are unchanged. The bundle regenerates byte-identically except
its README. In outline:

* **Ubuntu and reproducibility:** venv without sudo, hash-pinned wheels, one-command `run.sh`,
  `verify.sh`, paths independent of the current directory.
* **The hardware path:**
  * `--fake` local rehearsal through the real submission code;
  * a guard against paid plans and unpinned or mismatched instances;
  * ring and transpiled-depth assertions;
  * ISA circuits kept;
  * stale-manifest protection;
  * a hidden-prompt `save-account`.

  Twenty offline tests cover:
  * the plan and instance guard, with a stubbed typed confirmation;
  * the ring and depth checks;
  * the manifest and rehearsal protections;
  * `export-isa`, which writes the ISA circuits without submitting.

  save-account itself is not exercised.
* **The analysis:**
  * the pre-registered verdicts, as written where the text is definite;
  * the witness criterion as written;
  * the defined scrambled boundary score;
  * error bars that include calibration uncertainty, labelled not pre-registered;
  * per-site mirror rescaling, labelled exploratory;
  * input hashes.

## 7. Open questions

1. How well does ODR-lite, or the paper's ODR, work on the real device's noise? Only hardware can
   answer this; the rehearsal gives a model-dependent expectation.
2. Which angles did the paper load on hardware? It does not say. The L = 6 optimum reproduces its
   classical column, which is strong but indirect evidence.
3. Was the paper's classical column sampled? Its residuals against an exact simulation are
   consistent with about 10⁴ shots per circuit, but the paper does not say.
4. Can depth go below 16 per step? Combining round 1's half-step merging with the paper's CNOT
   cancellation suggests about 14. This was not implemented or verified.
5. Does the Open Plan currently offer `ibm_marrakesh` or `ibm_torino`? This needs Joey's account.
6. Would per-circuit layout randomisation, the paper's technique, or reflection-symmetry averaging
   remove the site asymmetry seen in the round-1b rehearsal at t ≥ 3? Neither is implemented.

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
| PREDICTED (simulation only) | On the FakeMarrakesh snapshot, round 1 fails its pre-registered rule for both arms at every t ≤ 3. ODR-lite overshoots, giving values up to 3.0 where the maximum is 1. Round 1b, with the paper's protocol and ODR, is within 0.022 and 0.033 at t = 1 and 2, and 0.060 off at t = 3 (one site). |
| OPEN | Everything that needs hardware. |
