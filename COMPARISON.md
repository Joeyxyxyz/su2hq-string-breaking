# Round 1 against the reference circuits

**Reference.** A. N. Ciavarella, *String breaking in the heavy quark limit with scalable circuits*,
Phys. Rev. D 111, 054501 (2025), arXiv:2411.05915v2, LBNL, run on IBM's `ibm_torino`. The bundle
names this paper as its target ("reproduce the 12-qubit string-breaking dynamics ... Tables I-V
regime").

**How the comparison was made.**
* **Reading the paper.** Two separate Claude Code research passes, run on 2026-11-04 under Joey's
  direction, went through the paper's TeX source and every figure's vector data. A third pass
  reconciled them and audited the bundle's physics. Their notes, scripts and outputs are in
  `notes/research-2026-11-04/`.
* **Published numbers.** Those used here were re-extracted from the hash-pinned arXiv source
  (`reference_paper/`).
* **Physics.** It was rebuilt independently of the bundle's code (`checks/exact_model.py`,
  `checks/paper_compare.py`).

**Verdicts.**
* **Same:** identical to the paper.
* **Equivalent:** different construction, same unitary or cost.
* **Simplification:** less than the paper does, stated as such.
* **Error:** the bundle says or does something that contradicts its stated goal.
* **Addition:** something the paper does not have.

## 1. Side by side

| | Paper (12-qubit run) | Round 1 (`bundle/`) | Verdict |
|---|---|---|---|
| Theory | SU(2), 1+1D, staggered quarks, heavy-quark truncation plus j ≤ 1/2; Eq. (2): H = Σ[(1/√2)P0XP0 + (1/(2√2))P1XP1] + m Σ(P0P1+P1P0) + (3/8)g² Σ P1 | The same operator, term by term (`fast_engine.py`) | **Same.** An independent sparse build reproduces `reference.json` to 5×10⁻⁷. Its meson gap at 12 sites, 3.744983, matches E(p = 0) digitized from the paper's Fig. 13 (10 physical = 20 staggered sites), 3.744983. The gap has converged in size. |
| Lattice | 12 links on a ring (PBC); 104 in the large run | 12 links on a heavy-hex 12-cycle (PBC) | **Same** |
| Couplings | g = 2, m = 1 | g = 2, m = 1 | **Same** |
| String | links 6, 7, 8 (walls at x = 5, 8) | links 6, 7, 8 | **Same** |
| Ansatz | Eq. (3): two layers, even links first, exp(+i Σ[θ₀P0YP0 + θ₁P1YP1]), 2 parameters | The same (`ansatz_layer`, `par_first=0`) | **Same** |
| Angles | SC²-VQE maximises the average fidelity of the vacuum and 2L single-meson states (Eq. 7). At L = 6 (12 sites) the digitized optimum is θ ≈ (0.17869, 0.10590). The paper only plots it (Figs. 6–7). θ₀ and θ₁ here are Eq. (3)'s coefficients of P0YP0 and P1YP1; Figs. 6–7 call them θ₁ and θ₂. The paper does not state the correspondence; recomputing Eq. (7) fixes it. | Arm A (0.116298, 0.248276) and arm B (0.178684, 0.105872) | Arm B is the paper's point (Δ < 3×10⁻⁵). Arm A is not in the paper. Labelling A "reproduction" and B "improvement" is an **error** (§2). |
| Trotter | Eq. (11), second order: K_o(dt/2) K_e(dt/2) (E+m)(dt) K_e K_o, K_o first, dt = 0.5 | Eq. (11), K_o first, dt = 0.5. Adjacent half-steps of consecutive steps are merged, which is exact. | **Equivalent:** the same unitary per step, verified. |
| Measurement | U†(θ) is applied before measuring, so the dressed vacuum maps back to about \|0…0⟩ and dressed mesons to localized excitations. The paper's quoted depths fit 16n + 12, which on reconstruction counts U and U†. | **No U†(θ).** Bits are measured in the strong-coupling basis right after the Trotter steps. | **Error**, relative to reproducing the paper (§3) |
| Observable | Vacuum-subtracted ⟨P0,xP1,x+1 + P1,xP0,x+1⟩ per site; meson number ½Σ_x | The same operator and subtraction, measured without U† | The same definition in a different frame, so the numbers differ (§3) |
| Times | t = 1..13 (n = 2..26 steps); accurate up to about t = 6, by the paper's own account | t = 1..5 (n = 2..10) | Shorter (**simplification**) |
| Gate set | CNOT and 1-qubit rotations. Each kinetic term is a 4-CNOT block with all targets on the middle qubit (Fig. 12). Diagonal part: Z and ZZ rotations, CNOT depth 4. | The same 4-CX Gray-code block (`_ladder`) and the same diagonal layer (Rz, RZZ = CX·Rz·CX), transpiled to CZ, RZ, SX, X | **Same** block design |
| 2Q depth | Quoted: 204 at n = 12 and 428 at n = 26 (12 qubits), 172 at n = 10 (104 qubits). The paper states block depths of 6 per fused K_o–K_e pair and 4 for E + m, with U built the same way. It does not say whether its totals count U and U†. Reconstructed here: the totals fit 16n + 12, i.e. U (6) + 16 per step + U† (6). | 12 + 16n **without** U†: 44, 76, 108, 140, 172 at n = 2..10. Verified after transpiling 1:1 onto the ring, also on FakeMarrakesh's coupling map. | The same number at each n, from different bookkeeping (§4). On the reconstruction, round 1 spends the paper's budget without the un-preparation. |
| 2Q count | Quoted: 8944 at N = 104, n = 10. Reconstructed: N(8n + 6). | N(8n + 6): 264..1032 CZ on 12 qubits | **Same**, on the reconstruction |
| Device | `ibm_torino`; the paper says only "IBM's Heron" | `ibm_marrakesh` by default | Same family, different device. The FakeTorino and FakeMarrakesh configurations in qiskit-ibm-runtime 0.51.0 give Heron r1 with 133 qubits and Heron r2 with 156. |
| Layout | Random site-to-qubit assignment per circuit, keeping ring connectivity | One best-calibrated 12-cycle. The refined runner also ranks last any ring with a qubit at readout error ≥ 5%. | **Simplification:** device-specific errors are not averaged out |
| Twirling, shots | Pauli twirling, 80 twirls × 8000 shots per time slice (640,000; the paper does not say whether per circuit) | SamplerV2 gate and measurement twirling (randomizations "auto"), 8000 shots per circuit | **Simplification:** 80× fewer shots per circuit if the paper's count is per circuit |
| Readout | TREX | Measurement twirling plus tensored pair inversion from cal_0/cal_1 | Comparable |
| Dynamical decoupling | XY4 | XY4 | **Same** |
| Mitigation | ODR. The reference circuit runs the first half of the steps backward and the second half forward: the same depth, with a known output. The rescaling is per observable, as in Farrell, Illa, Ciavarella, Savage, PRX Quantum 5, 020315 (2024) (Ref. [34] of arXiv v2); the paper does not say which operator it rescaled. | "ODR-lite": a mirror runs all n steps forward and then their inverse (double depth). Every site of both arms is rescaled by √P(0…0) of the arm-A string mirror, floored at 0.05. | **Simplification.** Biased under local noise (§5, REPORT.md §5). |
| Controls | none | Witness suite (register and bit-order proof), mirrors, scrambled control | **Addition.** The witness suite is a real gain in rigour. The scrambled control is weak (REPORT.md §3). |
| Success claim | Accurate up to about t = 6 (CNOT depth 204), by the paper's own account (12 qubits) | Pre-registered: within 3σ at x = 5..8 for every t ≤ 3, raw or rescaled | The paper's own data fail this rule at t = 2 and 3 (§6) |

## 2. The angles

The paper prints no angles. It plots its SC²-VQE optimum against lattice size in Figs. 6–7, and the
average fidelity in Fig. 5. That fidelity falls slowly with size: 0.99900 at L = 3 and 0.99885 at
L = 6 (digitized).

`checks/paper_compare.py` maximises Eq. (7) itself at L = 2..6, using exact vacuum and
single-meson eigenstates of Eq. (2). It recovers the paper's points to within 1×10⁻⁵ in θ (worst 9.2×10⁻⁶) and 2×10⁻⁷ in O(L). The θ
residual reflects how flat O is near its maximum: at L = 6, O at the paper's plotted θ is within
2×10⁻¹⁰ of the recomputed optimum. The digitized values themselves are good to about 10⁻⁸, the
residual of reader A's fit to the axis ticks (`notes/research-2026-11-04/figdata_section.md`).
The 2×10⁻⁷ residual in O is the same at the paper's own plotted θ, so neither the angles nor the
digitization explains it. It points to a small difference in how O is evaluated, which the paper
does not specify in enough detail to pin down. At L = 6, four different starting points, arm A
among them, converge to the same optimum θ* = (0.17868776, 0.10589499), where O = 0.9988539
(`results/checks/paper_compare.json`, `sc2vqe`).

* **Arm B.** Arm B's (0.178684, 0.105872) is that optimum at L = 6, to within 3×10⁻⁵.
* **Arm A.** Arm A's (0.116298, 0.248276) is not near any point the paper reports:
  * It is not an energy minimum of Eq. (2). The only minimum of ⟨H⟩ in |θ| ≤ 0.8 is at
    (0.1775, 0.048).
  * Its vacuum fidelity at 12 sites is 0.957, against 0.99986 for arm B.
  * In the paper's own metric its average fidelity is 0.960 at L = 6, falling from 0.988 at
    L = 2. Arm B's is 0.9988539, within 2×10⁻¹⁰ of the optimum.
  * Its P1YP1 angle θ₁ = 0.248 is large where the paper's (Fig. 7's θ₂, digitized) is ≈ 0.106. P1YP1 acts only where both neighbours
    are excited, which in the vacuum is rare and inside the string is everywhere. So θ₁ barely
    changes the vacuum energy but strongly dresses the string.

Where arm A comes from is now established. A least-squares fit of round 1's protocol (no U†) to
the classical-simulation column of the paper's Tables I–V converges to (0.116298, 0.248276), arm
A's exact digits, to 3×10⁻⁷, at rms 0.016. It does so from all four starting points tried:
(0.18, 0.11) near arm B, arm A itself, (0.15, 0.20) and (0.10, 0.30).

The same fit in the paper's frame (with U†) reaches (0.178388, 0.105618), rms 0.0020, next to
arm B and the paper's optimum, from two of the four starts. The other two stop at a worse local
minimum, (0.081, 0.107), rms 0.0036 (`results/checks/arm_a_origin.json`). The audit pass in
`notes/research-2026-11-04/` made the same fit separately and got the same point.

Arm A therefore compensates, in its angles, for the missing un-preparation step. It is not a
state-preparation optimum.

The pre-registration also says arm B has a "non-decaying average overlap". In the paper's metric,
arm B's average fidelity is 0.99869, 0.99899, 0.99894, 0.99889 and 0.99885 for L = 2..6. It rises
from L = 2 to 3 and then decays slowly, as the paper's own optimum does (Fig. 5).

## 3. The measurement protocol

The paper measures after U†(θ); both research passes found this in its text. It is also
consistent with the paper's numbers, on the reconstruction of §4: 16n + 12 = U + n steps + U†
reproduces the quoted depths 204, 428 and 172, and N(8n + 6) the count 8944. It also fits the
paper's description of measurement as done variationally. Round 1 omits U†.

Test: simulate both protocols exactly and compare with the paper's published "Classical
Simulation" column, Tables I–XIII (t = 1..13, 156 numbers).

The last two columns treat the published column as if it were sampled. The first is the χ²/dof
the residuals would have at 8000 shots per circuit, allowing for the 4-decimal rounding of the
published values. The second is the shot count at which they would have χ²/dof = 1, without that
allowance.

| Protocol and angles | max \|Δ\| | rms | χ²/dof at 8000 shots | ML shots |
|---|---|---|---|---|
| Paper's protocol (U†), paper's angles at 12 sites (Figs. 6–7) | 0.0070 | 0.0021 | 0.61 | 13,073 |
| Paper's protocol, round-1 arm B angles | 0.0070 | 0.0021 | 0.61 | 13,079 |
| Paper's protocol, infinite-volume angles (fit, Figs. 6–7) | 0.0490 | 0.0112 | 5.56 | 1,437 |
| Paper's protocol, the paper's angles at L = 5 (Figs. 6–7) | 0.0082 | 0.0023 | 0.65 | 12,389 |
| Paper's protocol, the paper's angles at L = 7 (Figs. 6–7) | 0.0064 | 0.0020 | 0.61 | 13,093 |
| Paper's protocol, other Trotter order (K_e first) | 0.0304 | 0.0074 | 2.94 | 2,724 |
| Paper's protocol, exact evolution instead of Trotter | 0.0965 | 0.0306 | 296.10 | 26 |
| Paper's protocol, round-1 arm A angles | 0.1991 | 0.0574 | 188.86 | 42 |
| Round 1 (no U†), arm A | 0.0708 | 0.0280 | 53.29 | 150 |
| Round 1 (no U†), arm B | 0.1707 | 0.0417 | 80.74 | 99 |

Only the paper's protocol fits: with its finite-size angles near the L = 6 optimum, or arm B's,
which are the same. The L = 5, 6 and 7 angles fit about equally well. The infinite-volume
extrapolation fits five times worse in rms.

The fit also confirms what the paper states: Trotterized evolution (Appendix B), and Eq. (11)'s
order with K_o acting first. It favours, but does not single out, the one detail the paper leaves
implicit: the 12-site column used finite-size angles near the L = 6 optimum.

The paper's protocol with the paper's angles reproduces the published column to max 0.0070 and
rms 0.0021. The residuals are not symmetric about the string centre, which an exact, symmetric
circuit cannot produce. They are statistically what about 1.3×10⁴ samples per circuit would give:
χ²/dof = 1 at that count, and at 8000 shots the largest |z| is 2.2 over the 156 values (1.9 for
t ≤ 6). The inference is that the published classical column was itself a finite-shot simulation.
The paper does not say this.

Round 1's references, for either arm, are not the paper's numbers. Without U†, arm A's vacuum
carries a bare charge density of 0.027–0.039 per site over t = 1..5 (arm B 0.016–0.059). Its
boundary values sit near 0.96, against the paper's ≈ 0.99.

`candidates/round1b/` is the experiment with the paper's protocol: U†, the paper's angles, and
the paper-style mitigation circuits. Its circuits, read back from their QASM, reproduce its
reference values. Its reference values reproduce the paper's classical column over t = 1..6 to
max 0.0070, rms 0.0019 (`results/candidate/candidate_check.json`).

## 4. Depth: the same number from different constructions

Both cost 16 two-qubit layers per Trotter step, by different routes:

* **The paper** fuses each K_o–K_e pair of half-steps with one CNOT cancellation (depth 6, stated
  in the paper). On this reconstruction it runs each step as K_oK_e · D · K_eK_o (6 + 4 + 6) and
  adds U and U† at depth 6 each: 16n + 12, which matches every quoted total.
* **Round 1** merges the trailing and leading half-steps of consecutive steps (exact, since they
  are the same operator). It does not use the cancellation, and it has a 4-deep first half-step
  and an 8-deep U: 12 + 16n, with no U†.

Round 1b keeps round 1's construction and adds U† (8 deep), giving 20 + 16n
(`results/candidate/candidate_check.json`). Combining both tricks might give about 14 per step.
That is an estimate. It was not implemented or verified (REPORT.md, open questions).

## 5. Mitigation

The paper's ODR reference circuit has the physics circuit's own structure and depth, with a known
output. Each observable is rescaled by its own measured decay. Round 1's mirror doubles the depth
and uses one global number, the square root of the 12-qubit return probability, for every site
of both arms. √P_return equals the decay of a local observable only under global depolarizing
noise, which is exactly the model of the bundle's `--synthetic` rehearsal. The fake-backend
comparison is in REPORT.md §5.

## 6. The success criterion against the reference's own data

The bundle's pre-registered rule is |z| ≤ 3 at x = 5..8 for t ≤ 3. Here it is applied to the
paper's published ibm_torino numbers (Tables I–III), using the paper's own error bars and the
paper's classical column as the reference:

| t | max \|z\| at x = 5..8 | verdict | worst site |
|---|---|---|---|
| 1 | 2.4 | PASS | x = 6: 0.124 ± 0.005 vs 0.1358 |
| 2 | 7.0 | FAIL | x = 8: 0.960 ± 0.004 vs 0.9881 |
| 3 | 4.9 | FAIL | x = 8: 0.959 ± 0.008 vs 0.9981 |

The largest deviation at those sites for t ≤ 3 is 0.039 (`results/checks/paper_compare.json`,
`prereg_on_paper`). Against the exact simulation of the paper's protocol instead of the published
classical column, the max |z| is 1.9, 6.6 and 4.9 at t = 1, 2, 3: the same verdicts.

What this does and does not show:
* **It counts in units of the run's own error.** The rule measures deviations in units of the
  run's statistical error. The paper's error bars come from its bootstrap over 640,000 shots per
  time slice. At x = 5..8 for t ≤ 3 they are 0.004–0.012. Against them the paper's own data fail.
  Round 1's raw 8000-shot errors at those sites in the FakeMarrakesh rehearsal are about the same
  size, 0.004–0.007.
* **Round 1's rescaled errors are larger.** Round 1 would be judged with its own errors. In the
  FakeMarrakesh rehearsal, arm A's rescaled (ODR-lite) error at x = 8 is 0.0135 at t = 2 and 0.021
  at t = 3, mainly because ODR-lite divides by √P_return. Arm B's are similar, 0.014 and 0.019.
  Against those errors the paper's deviations, 0.028 and 0.039, would give |z| ≈ 2 and could pass.
  Against arm A's raw errors there, 0.0062 and 0.0073, they would give |z| 4.5 and 5.4 and fail.
* **So it is not a reproduction test.** A 3σ rule therefore does not say whether a run reproduces
  the reference; its strictness depends on the shot count and the mitigation.
* **The recommendation.** An absolute tolerance set from the reference's achieved accuracy
  (DECISIONS.md item 3; Amendment 1, C3) is the cleaner test.

## 7. Other institutional experiments (context)

A research pass (`notes/research-2026-11-04/survey.md`) checked every paper citing the reference: 56 records on INSPIRE and 39 on
Semantic Scholar, plus arXiv searches as of 2026-11-04. The INSPIRE and arXiv responses are saved.
Semantic Scholar was read through WebFetch, and its response is not saved. The pass found
**no independent reproduction** of these heavy-quark SU(2) circuits.

The closest comparators are below, each relevant for a different reason. Their authors, titles and
journal references were checked against the saved arXiv and INSPIRE metadata. Their devices,
depths and mitigation come from the survey's reading of each paper's text, which is not kept here.

| Work | Platform | Why it matters here |
|---|---|---|
| Li, Illa, Savage, arXiv:2512.05210 | ibm_pittsburgh (Heron) | SU(2) 1+1D with explicit heavy quarks; ODR with forward/backward references; transpiled depth 398 |
| Ilčić et al., arXiv:2602.18080 | ibm_boston (Heron, 156 qubits) | SU(2) 1+1D, LSH formulation, with an analogous meson-minus-vacuum subtraction; coherent signal to 2Q depth about 324 with readout mitigation only |
| Ciavarella, de Putter, Younis, Rrapaj, arXiv:2608.28752 | ibm_boston (Heron r3) | Same author; the target's mitigation plus ZNE, symmetry averaging and ancilla post-selection; adjoint string breaking in pure SU(2) gauge theory, 2+1D; quantitative at 2Q depth 146–218 |
| Cobos et al., arXiv:2507.08088 | ibm_marrakesh, ibm_kingston | Same device as round 1; ODR calibrated with mirror circuits; Z2, not SU(2) |
| Froland & Grabowska, arXiv:2606.14842 | ibm_marrakesh | The only SU(2) lattice-gauge run found on round 1's backend; renormalizes bitstring distributions (BSDR) |
| Chen et al., JHEP 10 (2026) 137, arXiv:2603.23948 | Five Heron devices | SU(2) j = 1/2 with forward/backward ODR; agreement up to about 101 qubits on SWAP-free layouts |
| Farrell, Illa, Ciavarella, Savage, PRX Quantum 5, 020315 (2024), arXiv:2308.04481 | ibm_brisbane, ibm_cusco | Origin of ODR and of the scalable-circuit state preparation that SC²-VQE extends |
| Rahman, Lewis, Mendicelli, Powell, PRD 106, 074502 (2022), arXiv:2205.09247 | ibm_lagos | Origin of the forward/backward "self-mitigation" reference that ODR and the mirrors descend from |

**Related public code.**
* **The repository.** `github.com/zhiyaol/string-breaking` describes itself as a simulation of this
  model with SC²-VQE under Ciavarella's guidance. GitHub's API gave it no licence, created
  2024-04-25 and last pushed 2025-02-26, as read on 2026-11-04
  (`notes/research-2026-11-04/physics_audit.md`, R10). Neither the page nor the API response is
  kept here. The paper does not cite it, though its acknowledgements thank Zhiyao Li.
* **How it differs.** A research pass (reader B) read it. Its parameters differ from the paper's 12-qubit
  run (angles [0.1781, 0.10], dt = 0.7, ibm_kyoto). It is therefore context, not the paper's code.
* **Use here.** Nothing from it was used or run, and it carries no licence for reuse.

The full survey, with qubit counts, depths and mitigation for each, is in
`notes/research-2026-11-04/survey.md`. The arXiv and INSPIRE responses behind its citation checks
are in `notes/research-2026-11-04/literature_metadata/`.
