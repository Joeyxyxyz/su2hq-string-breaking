# Pre-registration, round 1b: the paper's protocol on an IBM Heron device

Status: ADOPTED 2026-11-23 by Joey Messina

Drafted 2026-11-10 from round 1's draft amendment (PREREGISTRATION_AMENDMENT_1.md, items A to D)
and DECISIONS.md items 1 to 9. A draft has no force. It takes effect when it is adopted before any
round-1b data exist: replace the status line above with `Status: ADOPTED <YYYY-MM-DD> by <name>`
and commit this file (the checklist, `candidates/round1b/bundle/README_RUN.md`, step 0). The runner
refuses a real submission until then, and keeps this file's sha256 and commit with the job. Joey
decides what to change before adopting it (DECISIONS.md items 25 to 28).

## 1. What is tested

Round 1b runs the measurement protocol of A. N. Ciavarella, *String breaking in the heavy quark
limit with scalable circuits*, Phys. Rev. D 111, 054501 (2025), arXiv:2411.05915v2, Secs. III–IV,
on one IBM Heron device. The question is whether the device, with the mitigation of Sections 3 and
5, gets the exact profiles of these circuits at the string's sites, x = 5..8, within 0.06 at
t = 1, 2 and 3. That tolerance is the paper's own largest deviation there, 0.039, plus a margin
for this job's shot noise (Section 6).

A PASS or a FAIL is a statement about the device running these circuits. It is not a statement
about continuous-time dynamics: at dt = 0.5 the Trotterized profiles differ from exact time
evolution (Amendment 1, item A4). Nor is it a statement about physics beyond the model of the
paper's Eq. (2).

## 2. Circuits

* **Model.** The paper's qubit Hamiltonian, Eq. (2): a 12-link ring with periodic boundaries,
  g = 2, m = 1. The string is links 6, 7, 8, prepared with X on those qubits.
* **State preparation.** The SC²-VQE ansatz of Eq. (7) with θ = (0.1786877611, 0.1058949898).
  This is the paper's optimum at L = 6, recomputed from Eq. (7) by `checks/paper_compare.py`; it
  is within 4×10⁻⁶ of the values digitized from the paper's Figs. 6–7.
* **Time evolution.** The second-order Trotter formula, Eq. (11), with dt = 0.5. There are
  n = 2, 4, 6, 8, 10, 12 steps, so t = 1 to 6.
* **Measurement.** U†(θ) is applied, then all 12 qubits are measured in Z.
  C_x = P(bit_x ≠ bit_x+1).
* **Reference circuits.** Each circuit has a reference with the same gates in which the first n/2
  Trotter steps run backward (dt → −dt) and the last n/2 forward. Its noiseless output is the
  initial basis state, X_S|0⟩ for the string and |0⟩ for the vacuum. It has the physics circuit's
  two-qubit structure and depth (`results/candidate/candidate_check.json`).
* **The job.** The round-1b job has 26 circuits: the string and vacuum circuits and their
  references at each n, plus cal_0 (all qubits in |0⟩) and cal_1 (all in |1⟩). Each gets 16,000
  shots, twice round 1's 8000 (Section 8 says why). `code/paper_protocol.py` writes them, and
  their OpenQASM 3 files are pinned by sha256; `circuits_sha256` in Section 11 is the hash of that
  list. The witness job is round 1's (15 circuits, unchanged).
* **The exact reference.** `candidates/round1b/bundle/reference.json`, from the statevector engine
  `code/fast_engine.py`. The QASM files reproduce it to 5×10⁻⁷ (`checks/candidate_check.py`).

## 3. Device and execution

* **Backend.** The one named in Section 11, `ibm_marrakesh` (Heron r2) as drafted. The paper used
  `ibm_torino` (Heron r1).
* **Ring.** The 12-qubit cycle that `rings` ranks first on the day's calibration. It ranks rings
  by mean two-qubit error plus half the mean readout error, and puts last any ring with a qubit
  whose readout error is 5% or more. Both jobs use the same ring. Link l goes to ring[l], 1:1. A
  ring chosen by hand (`rings --ring`) is a deviation; the job record keeps how the ring was
  chosen.
* **Software.** qiskit 2.6.1 and qiskit-ibm-runtime 0.51.0, from `env/requirements.lock.txt`. The
  runner refuses a real submission on other versions.
* **Transpiler.** Optimization level 1, seed 7. The runner refuses any circuit whose two-qubit
  depth or count differs from 20 + 16n and 120 + 96n.
* **Runtime options.** SamplerV2 with dynamical decoupling (XY4) and Pauli twirling of gates and
  measurements. For 16,000 shots its defaults give 32 randomizations of 500 shots each.
* **Order.** The witness job runs first, then validate, then the round-1b job, which is not
  submitted unless the witness passes.
* **Which job counts.** Only the first round-1b job sent, under this file or any other, can be the
  pre-registered one. A round-1b job is a deviation, reported beside the first with its reason, if
  another round-1b job was sent before it (or at a time not recorded) that `fetch` has not recorded
  as ended without results: one whose results were fetched, one not yet fetched, or a submission
  that may have reached IBM and awaits `resolve-pending`. A job has ended without results when IBM
  reads it as failed or cancelled; once `fetch` has recorded that, it no longer counts, and a new
  attempt may follow it. Every real round-1b job runs in `hardware_run/` or a folder below it,
  where `analyze-round1b` looks for earlier ones; a record there that cannot be read counts as an
  earlier job. The runner reads only this file, so a later job sent under another version of it
  changes this file after the first job was submitted, and a new run of `analyze-round1b` on the
  first job then labels its verdict NOT as pre-registered too (Section 10). Analyse the first job
  and commit its folder, with its `results_round1b.json`, before editing this file; analyse it
  again only at the commit its job record names.

## 4. The witness

This is round 1's control 1, as the refined runner applies it. Every walk_k's most frequent outcome
must decode to link k alone, and all_zeros's to all zeros. The bit order must be the one the
marginal suite verifies. Every link's readout error, from the witness job's cal_0 and cal_1, must
be below 5%.

## 5. Analysis

1. **Decoding.** Outcomes are decoded with the verified bit order.
2. **Readout correction.** For each link, e0 = P(1|0) comes from the round-1b job's cal_0 and
   e1 = P(0|1) from its cal_1. Each pair of links (x, x+1) is corrected by inverting the tensor
   product of their two 2×2 confusion matrices. Negative entries are clipped to 0 and the result
   renormalized. C_x is computed from the corrected pair.
3. **Operator decoherence renormalization (ODR).** It is done per site x, at each n, for the string
   and the vacuum circuits separately. The keep factor keep_x is ⟨Z_x Z_x+1⟩ of the reference
   circuit, readout-corrected as in step 2, divided by its ideal value (±1). The mitigated value is
   ⟨Z_x Z_x+1⟩ = (readout-corrected value) / keep_x, and C_x = (1 − ⟨Z_x Z_x+1⟩)/2. Where
   keep_x < 0.02, negative values included, there is no value.
4. **The profile.** D_x(t) = C_x(string) − C_x(vacuum), after ODR.
5. **Errors.** A joint bootstrap with 200 replicates and seed 20261104. Each replicate resamples
   every circuit's counts multinomially and recomputes everything from them: cal_0 and cal_1
   first, then for each n the string, vacuum, string-reference and vacuum-reference circuits,
   each circuit's outcomes taken in the order of the counts file. The bootstrap treats a
   circuit's 16,000 shots as independent. It does not model variation between twirl
   randomizations beyond that.

The paper does not say which operator it rescaled, or whether ODR comes before the vacuum
subtraction. Steps 3 and 4 are this project's reading of its Ref. [34] (Farrell, Illa, Ciavarella,
Savage, PRX Quantum 5, 020315 (2024)).

## 6. The rule (the only verdict)

At each of t = 1, 2, 3, let δ(t) be the largest |D_x − D_x^exact| over x = 5, 6, 7, 8.

**PASS** if δ(t) ≤ 0.06 at all three times. **FAIL** otherwise. A site without a value (step 3)
counts as a failure.

* **The tolerance.** It is the paper's largest deviation from its own classical column at these
  sites and times, 0.039 at t = 3 and x = 8, plus a margin for this job's shot noise. For the
  faithful device of Section 8 (global depolarizing noise, keep factors 0.80, 0.65 and 0.55), a
  gated point's sampling error at 16,000 shots is 0.007 to 0.013. The FakeMarrakesh rehearsal's
  own bootstrap errors there are 0.005 to 0.013. On that device, one whose mitigated values deviate
  from exact as the paper's do, site by site, passes in 93.5% of simulated runs (Section 8). A
  tolerance of 0.04, the paper's deviation rounded up, would fail such a device in 56% of runs.
* **One tolerance for three times.** The paper's own δ is 0.014 at t = 1 and 0.028 at t = 2, so
  0.06 allows about 4 times the paper's deviation at t = 1 and twice it at t = 2. A device 3 times
  as far off as the paper at t = 1 still passes in about 93% of runs. Tolerances per time (the
  paper's δ(t) plus each time's noise margin) would be stricter early; they are not drafted.
* **The paper's data.** Against its own classical column, the paper's ibm_torino data have
  δ = 0.014, 0.028 and 0.039, within the rule. Against this project's exact values they have
  0.011, 0.026 and 0.039.
* **Point estimates.** The rule applies to the point estimates. Unlike round 1's 3σ rule, it does
  not get stricter as the error bars shrink (Amendment 1, item C3).
* **The exact values** at the gated sites, from `reference.json`:

| t | x = 5 | x = 6 | x = 7 | x = 8 |
|---|---|---|---|---|
| 1.0 | +0.984 | +0.132 | +0.132 | +0.984 |
| 2.0 | +0.986 | +0.445 | +0.445 | +0.986 |
| 3.0 | +0.998 | +0.657 | +0.657 | +0.998 |

## 7. Reported, without a verdict

* **The raw profile:** D before ODR, readout-corrected.
* **The stricter reading:** whether δ(t) ≤ 0.04 at t = 1, 2, 3.
* **The 3σ reading:** whether |D − D^exact| ≤ 3σ at x = 5..8, with the joint-bootstrap errors.
* **The meson number:** O(t) = ½ Σ_x D_x against its exact value, as the paper reports it.
* **Later times:** δ and O at t = 4, 5, 6.
* **Diagnostics:**
  * the keep factors;
  * the reflection asymmetries D_6 − D_7 and D_5 − D_8, which are exactly 0 for the exact profile;
  * δ of the mirror-averaged profile, each D_x averaged with D_13−x. It stands in for the paper's
    layout randomisation on one fixed ring.
* **The paper's data:** its ibm_torino deviations, for comparison.

## 8. What the result can show

* **PASS:** every gated point estimate is within 0.06 of exact. In simulation (below), a device
  as accurate as the paper's passes in 93.5% of runs, but so does one 1.5 times as far off in 49%,
  and one with every Trotter angle 10% short in 58%. A PASS therefore says the device is not
  clearly less accurate than the paper's run was. It does not show that it is as accurate.
* **FAIL:** at least one gated point is more than 0.06 off. A device as accurate as the paper's
  does this in 6.5% of simulated runs. A FAIL is therefore evidence that the device, run on
  one fixed ring with this mitigation, is less accurate here than the paper's layout-randomised
  run was. It can come from site-dependent noise on that ring rather than from the device as a
  whole. The mirror-averaged δ and the reflection asymmetries of Section 7 show only the part of
  such noise that is odd under the string's reflection. δ(t) and Section 7 show where.
* **What "as accurate as the paper's" means here.** The simulated device's mitigated values
  deviate from exact by the paper's published ibm_torino deviations from its classical column,
  site by site, taken as exact. The 93.5% hinges on one point, t = 3 and x = 8 (−0.039, with the
  paper's own error 0.008). Moved by that error either way, the rate is 82% to 99%. A device with
  the paper's δ(t) at every gated site passes in 84%.
* **What ODR cannot see.** Errors that cancel in the backward/forward structure of the reference
  circuit pass through ODR uncorrected. They include coherent errors in U(θ) and any error that is
  odd under dt → −dt. ODR also mis-corrects noise that acts differently on the physics and the
  reference circuits. In the FakeMarrakesh rehearsals, x = 6 and 7 agree before ODR and differ
  after it.
* **In simulation** (16,000 shots unless stated; `results/candidate/round1b_check.json`, except for
  the FakeMarrakesh item):
  * A perfect device passes in 20 of 20 runs.
  * **A faithful device.** Its noise is one the analysis removes exactly: global depolarizing, with
    keep factors 0.80, 0.65 and 0.55 at t = 1, 2, 3, between the lowest and the median of the
    FakeMarrakesh rehearsals' at x = 5..8. Readout errors are 0.40–0.95% for 0 and 1.5–3.7% for 1,
    by link. It passes in 400 of 400 runs.
  * **The same device, with fixed deviations added.** With the paper's ibm_torino deviations from
    its classical column added at x = 5..8, it passes in 93.5% of runs (87% at 8000 shots, which is
    why the job has 16,000). With 1.5 times those deviations it passes in 49%.
  * **Every Trotter angle short.** With every angle 10% short and no other noise, computed from
    exact outcome probabilities (no sampling), δ = 0.021, 0.051 and 0.044 at t = 1, 2, 3: within
    the rule. With the faithful device's noise, at 16,000 shots, it passes in 115 of 200 runs; 5%
    short passes in 198 of 200 runs, and 15% short (δ = 0.031, 0.080, 0.072 without noise or
    sampling) in none. ODR cannot see this error, because the reference circuit still returns to
    its initial state.
  * **The FakeMarrakesh snapshot of 2025-02-26 lies near the tolerance at t = 3.** Through the
    runner at 16,000 shots, δ = 0.023, 0.030 and 0.080, the last at x = 7 (7.6σ): it fails at
    t = 3. An earlier 8000-shot sample of the same noise model gave 0.022, 0.033 and 0.0597: it
    passes the rule, and fails only the 0.04 and 3σ readings. The two samples differ by shot noise
    alone (at most 2.1 combined standard errors). In the 16,000-shot sample the measured profile
    breaks the exact profile's reflection symmetry: at t = 3, D_6 − D_7 = −0.094 ± 0.011. Its
    mirror-averaged profile's δ is 0.015, 0.012 and 0.033. Sources:
    `results/noise/fake_marrakesh_round1b_results_round1b.json` (16,000 shots),
    `results/candidate/fake_marrakesh_rehearsal.json` (8000 shots) and
    `results/noise/fake_marrakesh_round1b_vs_candidate.json` (the two compared).

## 9. Budget

The witness job has 42,000 executions and the round-1b job 416,000. IBM's quick formula, 2 s plus
0.35 ms per execution for each job, gives about 17 s and 148 s. IBM states that formula for jobs
without twirling or dynamical decoupling, and this runner enables both. The Open Plan allows
10 minutes per rolling 28-day window (DECISIONS.md items 9 and 26).

## 10. Not included, and deviations

* **No null test.** There is no scrambled control; one would need a scrambled circuit added first
  (DECISIONS.md item 5).
* **No layout randomisation.** The paper randomised the site-to-qubit assignment per circuit
  (Amendment 1, item D5). Here every circuit runs on one fixed ring; the mirror-averaged δ of
  Section 7 is reported in its place, without a verdict.
* **No noise allowance.** The rule uses point estimates and one fixed tolerance. DECISIONS.md
  item 28 has the alternatives.
* **One arm.** Only the paper's angles are run.
* **No ODR-lite.** Round 1's mitigation is not used.
* **Fewer twirls than the paper.** The paper used 80 twirls × 8000 shots per time slice; here each
  circuit gets 32 randomizations of 500 shots.
* **Deviations.** Any change after adoption is a deviation. It is reported, with its reason, in a
  new file. `analyze-round1b` labels its verdict "NOT as pre-registered" in four cases:
  * after the job was submitted, this file changed;
  * the runner's parameters no longer equal Section 11;
  * any module under `code/`, the exact reference or the paper's tables changed;
  * the ring was chosen by hand, or another round-1b job sent before it, under any pre-registration,
    is not recorded as ended without results (Section 3).

## 11. Parameters

The runner reads this block. It refuses a real submission unless every line except `backend`
equals what it implements, and unless `backend` names the backend the job goes to.

```round1b-parameters
circuits_sha256: bbad6262f68d2521e7cc06f0020339f92b7201a882ed006efd776e48ff168e05
theta: 0.1786877611 0.1058949898
steps: 2 4 6 8 10 12
shots_physics: 16000
shots_cal: 16000
backend: ibm_marrakesh
readout: cal_0 cal_1 of the round 1b job, tensored pair inversion
mitigation: odr per site on Z_x Z_x+1, same-depth reference circuits, no value where keep < 0.02
gate: max |D_odr - D_exact| over x = 5 6 7 8 <= 0.06 at n = 2 4 6
bootstrap: joint, 200 replicates, seed 20261104
software: qiskit 2.6.1, qiskit-ibm-runtime 0.51.0
```
