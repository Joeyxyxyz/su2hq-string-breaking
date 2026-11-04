# Round 1 against the reference circuits

**Reference.** A. N. Ciavarella, *String breaking in the heavy quark limit with scalable circuits*,
Phys. Rev. D 111, 054501 (2025), arXiv:2411.05915v2, LBNL, run on IBM's `ibm_torino`. The bundle
names this paper as its target ("reproduce the 12-qubit string-breaking dynamics ... Tables I-V
regime").

**How the comparison was made.**
* **Reading the paper.** Two independent readers went through the paper's TeX source, and every
  figure's vector data, on 2026-11-04. Their notes are in the session's research folder.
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
| Theory | SU(2), 1+1D, staggered quarks, heavy-quark truncation plus j ≤ 1/2; Eq. (2): H = Σ[(1/√2)P0XP0 + (1/(2√2))P1XP1] + m Σ(P0P1+P1P0) + (3/8)g² Σ P1 | The same operator, term by term (`fast_engine.py`) | **Same.** An independent sparse build reproduces `reference.json` to 5×10⁻⁷. Its meson gap at 12 sites, 3.744983, matches the paper's Fig. 13 value (10 sites), 3.744983. |
| Lattice | 12 links on a ring (PBC); 104 in the large run | 12 links on a heavy-hex 12-cycle (PBC) | **Same** |
| Couplings | g = 2, m = 1 | g = 2, m = 1 | **Same** |
| String | links 6, 7, 8 (walls at x = 5, 8) | links 6, 7, 8 | **Same** |
| Ansatz | Eq. (3): two layers, even links first, exp(+i Σ[θ₀P0YP0 + θ₁P1YP1]), 2 parameters | The same (`ansatz_layer`, `par_first=0`) | **Same** |
| Angles | SC²-VQE maximises the average fidelity of the vacuum and 2L single-meson states (Eq. 7). At L = 6 (12 sites) the optimum is θ ≈ (0.17869, 0.10590). The paper only plots it (Figs. 6–7). | Arm A (0.116298, 0.248276) and arm B (0.178684, 0.105872) | Arm B is the paper's point (Δ < 3×10⁻⁵). Arm A is not in the paper. Labelling A "reproduction" and B "improvement" is an **error** (§2). |
| Trotter | Eq. (11), second order: K_o(dt/2) K_e(dt/2) (E+m)(dt) K_e K_o, K_o first, dt = 0.5 | Eq. (11), K_o first, dt = 0.5. Adjacent half-steps of consecutive steps are merged, which is exact. | **Equivalent:** the same unitary per step, verified. |
| Measurement | U†(θ) is applied before measuring, so the dressed vacuum maps back to about \|0…0⟩ and dressed mesons to localized excitations. The 16n + 12 depth includes U and U†. | **No U†(θ).** Bits are measured in the strong-coupling basis right after the Trotter steps. | **Error**, relative to reproducing the paper (§3) |
| Observable | Vacuum-subtracted ⟨P0,xP1,x+1 + P1,xP0,x+1⟩ per site; meson number ½Σ_x | The same operator and subtraction, measured without U† | The same definition in a different frame, so the numbers differ (§3) |
| Times | t = 1..13 (n = 2..26 steps); "accurate up to about t = 6" | t = 1..5 (n = 2..10) | Shorter (**simplification**) |
| Gate set | CNOT and 1-qubit rotations. Each kinetic term is a 4-CNOT block with all targets on the middle qubit (Fig. 12). Diagonal part: Z and ZZ rotations, CNOT depth 4. | The same 4-CX Gray-code block (`_ladder`) and the same diagonal layer (Rz, RZZ = CX·Rz·CX), transpiled to CZ, RZ, SX, X | **Same** block design |
| 2Q depth | 16n + 12, including U and U†: 204 at n = 12, 428 at n = 26 (172 at n = 10 for 104 qubits) | 12 + 16n **without** U†: 44, 76, 108, 140, 172 at n = 2..10. Verified after transpiling 1:1 onto the ring, also on FakeMarrakesh's coupling map. | The same number at each n, from different bookkeeping (§4). Round 1 spends the paper's budget without the un-preparation. |
| 2Q count | N(8n + 6), e.g. 8944 at N = 104, n = 10 | N(8n + 6): 264..1032 CZ on 12 qubits | **Same** |
| Device | `ibm_torino`, IBM Heron r1, 133 qubits | `ibm_marrakesh` by default, Heron r2, 156 qubits | Same family, different device |
| Layout | Random site-to-qubit assignment per circuit, keeping ring connectivity | One best-calibrated 12-cycle; a ring with any qubit at readout error ≥ 5% is ranked last | **Simplification:** device-specific errors are not averaged out |
| Twirling, shots | Pauli twirling, 80 twirls × 8000 shots per time slice | SamplerV2 gate and measurement twirling (randomizations "auto"), 8000 shots per circuit | **Simplification:** about 80× fewer shots per time point |
| Readout | TREX | Measurement twirling plus tensored pair inversion from cal_0/cal_1 | Comparable |
| Dynamical decoupling | XY4 | XY4 | **Same** |
| Mitigation | ODR. The reference circuit runs the first half of the steps backward and the second half forward: the same depth, with a known output. The rescaling is per observable (Ref. 34 of the paper). | "ODR-lite": a mirror runs all n steps forward and then their inverse (double depth). Every site of both arms is rescaled by √P(0…0) of the arm-A string mirror, floored at 0.05. | **Simplification.** Biased under local noise (§5, REPORT.md §5). |
| Controls | — | Witness suite (register and bit-order proof), mirrors, scrambled control | **Addition.** The witness suite is a real gain in rigour. The scrambled control is weak (REPORT.md §3). |
| Success claim | "Accurate up to about t = 6 (CNOT depth 204)" (12 qubits) | Pre-registered: within 3σ at x = 5..8 for every t ≤ 3, raw or rescaled | The paper's own data fail this rule at t = 2 and 3 (§6) |

## 2. The angles

The paper prints no angles. It plots its SC²-VQE optimum against lattice size in Figs. 6–7, and the
average fidelity in Fig. 5. Fig. 5 is fidelity against size, not a decay in time.

`checks/paper_compare.py` maximises Eq. (7) itself at L = 2..6, using exact vacuum and
single-meson eigenstates of Eq. (2). It recovers the paper's points to within 1×10⁻⁵ in θ (worst 9.2×10⁻⁶) and 2×10⁻⁷ in O(L), consistent
with the precision of reading values off a plot. At L = 6, four different starting points, arm A
among them, converge to the same optimum θ* = (0.17868776, 0.10589499), where O = 0.9988539
(`results/checks/paper_compare.json`, `sc2vqe`).

* **Arm B.** Arm B's (0.178684, 0.105872) is that optimum at L = 6, to within 3×10⁻⁵.
* **Arm A.** Arm A's (0.116298, 0.248276) is not near any point the paper reports:
  * It is not an energy minimum of Eq. (2). The only minimum of ⟨H⟩ in |θ| ≤ 0.8 is at
    (0.1775, 0.048).
  * Its vacuum fidelity at 12 sites is 0.957, against 0.99986 for arm B.
  * In the paper's own metric its average fidelity is 0.960 at L = 6, falling from 0.988 at
    L = 2. Arm B's is 0.9988539, within 2×10⁻¹⁰ of the optimum.
  * Its θ₁ = 0.248 is large where the paper's is ≈ 0.106. P1YP1 acts only where both neighbours
    are excited, which in the vacuum is rare and inside the string is everywhere. So θ₁ barely
    changes the vacuum energy but strongly dresses the string.

Where arm A comes from is now established. A least-squares fit of round 1's protocol (no U†) to
the paper's Tables I–V converges to (0.116298, 0.248276), arm A's exact digits, to 3×10⁻⁷. It does
so from all four starting points tried, arm B among them, with rms 0.016. The same fit in the
paper's frame (with U†) lands at (0.178388, 0.105618), rms 0.0020, next to arm B and the paper's
optimum (`results/checks/arm_a_origin.json`). An independent audit made the same fit and got the
same point.

Arm A therefore compensates, in its angles, for the missing un-preparation step. It is not a
state-preparation optimum.

The pre-registration also says arm B has a "non-decaying average overlap". In the paper's metric,
arm B's average fidelity is 0.99869, 0.99899, 0.99894, 0.99889 and 0.99885 for L = 2..6. It
decays slowly with size, as the paper's own optimum does (Fig. 5).

## 3. The measurement protocol

The paper measures after U†(θ). Both readers found this independently. It is consistent with the
paper's CNOT bookkeeping (16n + 12 = U + n steps + U†, which reproduces 204, 428, 172 and 8944
exactly) and with its description of measurement as "done variationally". Round 1 omits U†.

Test: simulate both protocols exactly and compare with the paper's published "Classical
Simulation" column, Tables I–XIII (t = 1..13, 156 numbers).

The last two columns treat the published column as if it were sampled. The first is the χ²/dof
the residuals would have at 8000 shots per circuit; the second is the shot count at which they
would have χ²/dof = 1.

| Protocol and angles | max \|Δ\| | rms | χ²/dof at 8000 shots | ML shots |
|---|---|---|---|---|
| Paper's protocol (U†), paper's angles at 12 sites (Figs. 6–7) | 0.0070 | 0.0021 | 0.61 | 13,073 |
| Paper's protocol, round-1 arm B angles | 0.0070 | 0.0021 | 0.61 | 13,079 |
| Paper's protocol, infinite-volume angles (fit, Figs. 6–7) | 0.0490 | 0.0112 | 5.56 | 1,437 |
| Paper's protocol, other Trotter order (K_e first) | 0.0304 | 0.0074 | 2.94 | 2,724 |
| Paper's protocol, exact evolution instead of Trotter | 0.0965 | 0.0306 | 296.10 | 26 |
| Paper's protocol, round-1 arm A angles | 0.1991 | 0.0574 | 188.86 | 42 |
| Round 1 (no U†), arm A | 0.0708 | 0.0280 | 53.29 | 150 |
| Round 1 (no U†), arm B | 0.1707 | 0.0417 | 80.74 | 99 |

Only the paper's protocol with the paper's 12-site angles fits, and arm B's angles fit equally
well. This also settles three details the paper leaves implicit:
* the 12-site classical column used the L = 6 angles, not the infinite-volume ones;
* it used the Trotterized evolution, not exact evolution;
* it used Eq. (11)'s order, with K_o acting first.

The paper's protocol with the paper's angles reproduces the published column to within that
column's own scatter. The residuals are not symmetric about the string centre, which an exact
symmetric circuit cannot produce. They are statistically what about 1.3×10⁴ samples per circuit
would give (χ²/dof = 1 at that count, and every |z| < 1.9 at 8000 shots). The inference is that
the published classical column was itself a finite-shot simulation. The paper does not say this.

Round 1's references, for either arm, are not the paper's numbers. Without U† the vacuum carries
a bare charge density of 0.037 per site and the boundary values sit near 0.96, against the
paper's ≈ 0.99.

`candidates/round1b/` is the experiment with the paper's protocol: U†, the paper's angles, and
the paper-style mitigation circuits. Its circuits, read back from their QASM, reproduce its
reference values, and its reference values reproduce the paper's classical column as above
(`results/candidate/candidate_check.json`).

## 4. Depth: the same number from different constructions

Both cost 16 two-qubit layers per Trotter step, by different routes:

* **The paper** fuses each K_o–K_e pair of half-steps with one CNOT cancellation (depth 6), runs
  each step as K_oK_e · D · K_eK_o (6 + 4 + 6), and adds U and U† at depth 6 each: 16n + 12.
* **Round 1** merges the trailing and leading half-steps of consecutive steps (exact, since they
  are the same operator). It does not use the cancellation, and it has a 4-deep first half-step
  and an 8-deep U: 12 + 16n, with no U†.

Round 1b keeps round 1's construction and adds U† (8 deep), giving 20 + 16n
(`results/candidate/candidate_check.json`). Combining both tricks would give about 14 per step;
this was not implemented (REPORT.md, open questions).

## 5. Mitigation

The paper's ODR reference circuit has the physics circuit's own structure and depth, with a known
output. Each observable is rescaled by its own measured decay. Round 1's mirror doubles the depth
and uses one global number, the 12-qubit return probability, for every site of both arms.
√P_return equals the decay of a local observable only under global depolarizing noise, which is
exactly the model of the bundle's `--synthetic` rehearsal. The fake-backend comparison is in
REPORT.md §5.

## 6. The success criterion against the reference's own data

The bundle's pre-registered rule is |z| ≤ 3 at x = 5..8 for t ≤ 3. Applied to the paper's
published ibm_torino numbers (Tables I–III, with the paper's own error bars):

| t | max \|z\| at x = 5..8 | verdict | worst site |
|---|---|---|---|
| 1 | 2.4 | PASS | x = 6: 0.124 ± 0.005 vs 0.1358 |
| 2 | 7.0 | FAIL | x = 8: 0.960 ± 0.004 vs 0.9881 |
| 3 | 4.9 | FAIL | x = 8: 0.959 ± 0.008 vs 0.9981 |

The largest deviation at those sites for t ≤ 3 is 0.039. A device that matches the published
experiment, with 80× fewer shots, would still fail round 1's rule. That rule tests something
stricter than reproduction.

## 7. Other institutional experiments (context)

A literature pass checked every paper citing the reference: 56 records on INSPIRE and 39 on
Semantic Scholar, plus arXiv searches as of 2026-11-04. It found **no independent reproduction**
of these heavy-quark SU(2) circuits. The closest comparators below were checked against arXiv
metadata, and each is relevant for a different reason:

| Work | Platform | Why it matters here |
|---|---|---|
| Li, Illa, Savage, arXiv:2512.05210 | ibm_pittsburgh (Heron) | SU(2) 1+1D with explicit heavy quarks; ODR with forward/backward references; transpiled depth 398 |
| Ilčić et al., arXiv:2602.18080 | ibm_boston (Heron, 156 qubits) | SU(2) 1+1D with the same string-minus-vacuum protocol; coherent signal to 2Q depth about 324 with readout mitigation only |
| Ciavarella, de Putter, Younis, Rrapaj, arXiv:2608.28752 | ibm_boston (Heron r3) | Same author and mitigation stack; SU(2) string breaking in 2+1D; quantitative at 2Q depth 146–218 |
| Cobos et al., arXiv:2507.08088 | ibm_marrakesh, ibm_kingston | Same device as round 1; ODR calibrated with mirror circuits; Z2, not SU(2) |
| Froland & Grabowska, arXiv:2606.14842 | ibm_marrakesh | The only SU(2) lattice-gauge run found on round 1's backend; renormalizes bitstring distributions (BSDR) |
| Chen et al., JHEP 10 (2026) 137, arXiv:2603.23948 | Five Heron devices | SU(2) j = 1/2 with forward/backward ODR; agreement up to about 101 qubits on SWAP-free layouts |
| Farrell, Illa, Ciavarella, Savage, PRX Quantum 5, 020315 (2024), arXiv:2308.04481 | ibm_brisbane, ibm_cusco | Origin of ODR and of the scalable-circuit state preparation that SC²-VQE extends |
| Rahman, Lewis, Mendicelli, Powell, PRD 106, 074502 (2022), arXiv:2205.09247 | ibm_lagos | Origin of the forward/backward "self-mitigation" reference that ODR and the mirrors descend from |

**Related public code.**
* **The repository.** `github.com/zhiyaol/string-breaking` describes itself as a simulation of this
  model with SC²-VQE "under the guidance of Dr. Anthony Ciavarella". GitHub's API gives it no
  licence, created 2024-04-25 and last pushed 2025-02-26. The paper does not cite it, though its
  acknowledgements thank Zhiyao Li.
* **How it differs.** The research pass read it. Its parameters differ from the paper's 12-qubit
  run (angles [0.1781, 0.10], dt = 0.7, ibm_kyoto). It is therefore context, not the paper's code.
* **Use here.** Nothing from it was used or run, and it carries no licence for reuse.

The full survey, with qubit counts, depths and mitigation for each, is kept with the session's
research notes.
