# Physics audit: su2hq round-1 bundle vs Ciavarella, arXiv:2411.05915 (PRD 111, 054501)

Auditor C, 2026-11-04. The bundle was treated as read-only and none of its code was executed. All numbers
below come from my own code (`research/C_scripts/`, outputs in `research/C_out/`), run with the
scratchpad venv's numpy/scipy under `python -I`. The bundle's QASM files were read as data by a
whitelist parser that uses float() on angles and never eval. The paper text is the arXiv v2 LaTeX,
downloaded again by me (`research/C_dl/`). Its tarball SHA-256 values (v2 131cd01d…, v1 a93c8287…)
match the copies both readers used.

Nothing I read addresses an AI agent: not the bundle, not the paper source, and not the two
notebooks of the related GitHub repository.

## 0. Bottom line

* **The bundle reproduces the paper's physics up to the moment of measurement.** The Hamiltonian
  (Eq. 2), the periodic 12-ring, the ansatz operators, sign and layer order (Eq. 3), the
  second-order Trotter step (Eq. 11, Δt = 0.5), g = 2, m = 1, the 3-link string on links 6, 7, 8,
  and the time slices t = 1..5 all match. My own implementation of the paper agrees with every
  bundle physics QASM to overlap 1.000000000000.
* **It does not apply U†(θ) before measuring.** The paper measures its observable after undoing the
  state-preparation circuit (Sec. III, main.tex l.130; Sec. IV.A, l.172). The bundle's circuits and
  its reference.json stop after the Trotter steps (circuits_v2.py:171-181,
  make_bundle.py:72-83, fast_engine.py:140-151). The QASM confirms this: each file has 12 `s` and
  12 `sdg`, which is one ansatz pass and no inverse.
* **Arm A, θ = (0.116298, 0.248276), is not a value from the paper.** A least-squares fit of the
  no-U† simulation to the paper's Table I-V "Classical Simulation" column returns exactly
  (0.116298, 0.248276) from every starting point I tried. Arm A is therefore a compensating fit for
  the missing U†. In the paper's own frame it misfits Tables I-V (RMS 0.062), and its average
  fidelity, O = 0.960 at L = 6, is far below Fig. 5's 0.99885.
* **Arm B, θ = (0.178684, 0.105872), is the paper's own L = 6 SC²-VQE optimum** to within 2.5e-5.
  The digitized Fig. 6/7 values are (0.1786917, 0.1058969); my re-optimisation gives
  (0.1786878, 0.1058950). With U† applied, arm B reproduces Tables I-XIII at the noise floor of
  that column (RMS 0.0020). The paper reports one optimum and says nothing about a second basin; my
  scan of O(θ) at L = 6 finds a single maximum. The labels are therefore inverted: B is the
  reproduction arm, and A is an artefact.
* **"ODR-lite" is not the paper's ODR and is biased high.** It divides by the square root of a
  global return probability measured on a mirror circuit of double depth. In a toy model with local
  Pauli noise it over-corrects D_x by a factor of 1.6-3.8.
* **The depth numbers are right but are partly misinterpreted.** The bundle's 44/76/108/140/172
  equal the paper's 16n+12 bookkeeping. However, the paper's +12 is U plus U† (derived, not stated
  in the paper), while the bundle's +12 is U plus one extra half-layer, with no U†. The phrase "428/26 = 16.5" misreads the paper, whose
  Trotter step is exactly 16. "Accuracy to ~204" was achieved with far heavier mitigation, and even
  then the paper's own tables fail a 3σ test at x = 8 for t = 2 and t = 3.

For Joey's goal: before any QPU time is spent, add U†(θ) before measurement and make arm B, or the
L = 6 optimum, the reproduction arm. Arm A should be dropped or relabelled.

Adding U† changes the 2Q depth as follows:
* In the bundle's own construction it becomes 52/84/116/148/180.
* If the circuit is built the paper's way (the Fig. 12 CNOT cancellation, with steps not merged), it
  stays at 44/76/108/140/172 with U and U† both included.

No IBM credentials are needed for any of these fixes.

---------------------------------------------------------------------------------------------------

## 1. Reconciliation of reader A vs reader B

The two readers agree on every equation (Eqs. 1-3, 5, 7-12, A2-A9), every coefficient, every
quoted depth or count (204, 428, 172, 8944), Δt, the shot counts, and the cost model
depth = 16n+12 and CNOT = N(8n+6). I checked the model against all four quoted numbers.

**Tables.** The tables were compared entry by entry in compare_tables.out. All 2028 numbers in
Tables I-XVIII (classical value, hardware value and error for each row) are string-identical in A,
in B and in the v2 LaTeX. There is no table disagreement.

The points where the readers do disagree, and how each was settled:

| # | Topic | A | B | Resolution (evidence) |
|---|---|---|---|---|
| R1 | v2 bibliography size | 114 references | 115 bibitems | Both are right. v2 main.bbl has 115 `\bibitem` entries. One of them, `Note1`, is the REVTeX footnote on the staggered-mass phase; it is entry #114, so it is printed as [114]. That leaves 114 literature references. v1 has 107 and no footnote. |
| R2 | Figure files identical v1→v2 | "16 figure files" | "20 figure files" | B is right on the count. The 16 figures use 20 PDF files: Figs. 10, 12, 14 and 16 have two each. All 20 have identical SHA-256 in v1 and v2. |
| R3 | v1-only draft files | names | content descriptions | They are consistent. VQE_Overlap.png shows vacuum overlap vs size (4-20 sites). VacTrotterError.png shows vacuum overlap vs t. quark_number.png shows the chiral condensate vs t. entropy_ev.png and quark_ev.png are 16-site x-t heatmaps. PXPCircuit.tex is also v1-only; A noted it and B omitted it. |
| R4 | Boundary conditions of Figs. 3-4 | not stated | OBC, 7 links | The paper does not state them. In fig34_bc.out, OBC with 7 link qubits plus unexcited virtual outer links, normalised by 2L = 8, reproduces every digitized Eq. (2) point of Figs. 3 and 4 for g = 1, 1.5 and 2 to ≤5e-7. PBC with 8 links misses by 2e-3 to 1.1e-2. At g = 2, m = 1 the OBC values are 0.0407522 and 0.0543300. B's inference holds. |
| R5 | Figs. 8-11: evolution type, angles, subtraction | not stated | exact, L = 10 angles, vacuum-subtracted | The paper does not state these. In fig10_check.out (20 sites, PBC, links 9-11), exact evolution with the L = 10 optimum and vacuum subtraction reproduces the digitized Fig. 10 meson number at t = 0.5…3.0 to all 5 digits (1.04180, 1.15505, 1.30888, 1.46495, 1.58449, 1.63933). Without subtraction the values are off by up to 7e-4. Trotterized evolution (Δt = 0.5) is off by up to 0.044. Boundary conditions: the paper does not state them, PBC reproduces the figure, and I did not test OBC. B is confirmed. B's example "1.111 vs 1.155 at t = 1" is my 20-site Trotterized 1.11114 vs exact 1.15505. |
| R6 | Fig. 6/7 labels θ1, θ2 vs Eq. (3) θ0, θ1 | "likely" | "confirmed" | Confirmed. With the Fig. 6 value on P0YP0 and the Fig. 7 value on P1YP1, my O(θ) reproduces Fig. 5 at L = 2..6 to ≤1.8e-7. Re-optimisation returns the plotted optima to ≤1e-5 (overlap_check.out). |
| R7 | Angles behind the 12-qubit classical column | "presumably L = 6" | "L = 6, RMS 0.0021" | The paper does not say. In tables_check.out the RMS against Tables I-V (and I-XIII) is: L = 6, 0.0020 (0.0021); L = 7, 0.0021 (0.0020); L = 5, 0.0022 (0.0023); L = 10, 0.0033; L→∞ fit, 0.0135; fit evaluated at L = 52, 0.0125. A free fit gives (0.17839, 0.10562) with RMS 0.00202 (fit_frames.out). So the angles are the finite-L optimum near L ≈ 6, not the extrapolation. |
| R8 | Is the "Classical Simulation" column exact or Trotterized? | not stated | noiseless Trotterized, with sampling noise | Trotterized: RMS 0.0020, against 0.024-0.031 for exact evolution. App. B also says "evolved in time using Trotterization". It is not an exact expectation value. The circuit is reflection-symmetric under x↔13−x, yet the column shows \|v6−v7\| up to 0.008 and \|v5−v8\| up to 0.0058. B's sampling-noise reading is supported. |
| R9 | 12-qubit meson-number pull at t = 3 | 3.0σ | −3.1σ | From the digitized Fig. 14, (1.6391 − 1.6759)/0.0121 = −3.04σ. A's rounding is correct. |
| R10 | Public code | none found | github.com/zhiyaol/string-breaking | B is right. The GitHub API shows the repository was created 2024-04-25, last pushed 2025-02-26, and has no licence. Its description says it simulates this model under Ciavarella's guidance, and Zhiyao Li is thanked in the paper (main.tex l.282). Its code has `angles_from_vqe = [0.1781, 0.10]`, `del_t = 0.7`, 40 randomisations × 1000 shots, and an `ibm_kyoto` backend appears in an output. It is related to the paper but is not the paper's code, and the paper does not cite it. |
| R11 | Hardware entries printed exactly 0.0 or −0.0 | not noted | noted | The counts are: Tables III-VIII, 5/3/5/6/6/6 of 12; IX, 2; XI, 1; XII, 2; XIII, 2; XIV, 3/104; XVI, 5/104; XVII, 5/104; XVIII, 24/104. B is correct. The cause is undisclosed, possibly clipping before subtraction. |
| R12 | Fig. 13: meaning of E and p | values only | E above the vacuum; p is the two-site momentum | Confirmed. My L = 5 spectrum gives a lowest meson at one-link momentum π with E = 3.744983 (Fig. 13's E(0)). It gives 3.800123 and 3.936409 at two-site momenta ±2π/5 and ±4π/5, matching B's 3.80012 and 3.93641. c = 0.52135 from E(π/5) matches the paper's c ≈ 0.521. |
| R13 | Which angles the 104-qubit run used (L→∞ vs L = 52) | open | L = 52 favoured at 2-3σ | Not checked: it would need a 104-site simulation. It stays unresolved. The paper only says "the extrapolation" (l.265). |

## 2. Verdicts on the bundle

### (a) Hamiltonian: exact match
* **Paper, Eq. (2):** H = Σ_l [(1/√2) P0_l X_{l+1} P0_{l+2} + (1/(2√2)) P1_l X_{l+1} P1_{l+2}]
  + m Σ_l (P0_l P1_{l+1} + P1_l P0_{l+1}) + Σ_l (3/8) g² P1_l.
  * There are no P0XP1 terms, because H_2\|110⟩ = H_2\|011⟩ = 0 (App. A, Eqs. A5-A8).
  * The electric coefficient (3/8)g² is (g²/2) × 3/4.
  * The mass term is m per domain wall; it equals Eq. (1)'s mass term plus 2mL.
* **Bundle:**
  * fast_engine.py:20-21 sets AL = 1/√2 and BE = 1/(2√2).
  * kin_gate (54-64) acts only on control patterns (0,0) and (1,1).
  * Ediag (line 95) is `m*(b_l != b_{l+1}) + (3/8) g² b_l` on the ring.
  * circuits_v2.py:138 uses Rz(−Δt·3g²/8) = e^{+iΔt(3g²/16)Z}, and line 141 uses RZZ(−Δt·m) = e^{+iΔt(m/2)ZZ}. Together these are exactly e^{−iΔt(H_E+H_m)} up to a global phase.
* **Verification:**
  * selftest_core.out shows my sparse H equals a dense Eq. (2) exactly.
  * The Pauli forms both readers quote (kinetic term 3/(8√2)[X + ZXZ] + 1/(8√2)[ZX + XZ]; at g = 2, m = 1, E+m = const − (3/4)ΣZ − (1/2)ΣZZ) check out exactly.
  * qasm_check.out shows every physics QASM equals my Eq. (2)/(3)/(11) evolution with overlap 1.000000000000.

### (b) Boundary conditions: match
* **Paper:** PBC for SC²-VQE (l.132) and for both hardware runs (l.248 "and PBC"; l.265 for 104 sites).
  * The 4-site OBC lattice in App. A is used only to fix the coefficients.
  * Figs. 3-4 are OBC (R4).
* **Bundle:** a periodic 12-ring.
  * Every index is taken mod N (fast_engine 85-88 and 94; circuits_v2 77-79, 107-108 and 141). The bond (11, 0) is included in H_m and in the observable.
  * The ring is a 12-cycle of the heavy-hex map (run_on_ibm.py find_rings), which is a natural fit for PBC.

### (c) Ansatz: operators, sign, order and layers match, but the inverse is never applied
* **Paper, Eq. (3):** U(θ) = exp(i Σ_{x odd}[θ0 P0YP0 + θ1 P1YP1]) · exp(i Σ_{x even}[…]).
  * The sign is +i and the even layer acts first.
  * There is one layer per sublattice and two parameters in all.
  * The circuit is the Fig. 12 design conjugated with S.
* **Bundle:**
  * ansatz_gate (fast_engine 67-77) is e^{+iθY}.
  * The even layer goes first (ansatz_par = 0, lines 101-102; ansatz_layer, circuits_v2 144-146).
  * The S-conjugated ladder is at circuits_v2 109-130.
* **Sensitivity check against Tables I-V, with U† applied (tables_check.out):**

  | Convention | RMS |
  |---|---|
  | Paper's conventions | 0.0020 |
  | Odd layer first | 0.0032 |
  | Sign −i | 0.278 |

  The bundle has the right convention.
* **Divergence:** the paper applies U†(θ) before measuring (l.130 and l.172). The bundle never does (circuits_v2.py:171-181; make_bundle.py:72-83). This is an error; see finding F1.
  * The paper's depth figures point the same way [derived]. Its described construction gives depth 16n+6 without U† and 16n+12 with it, and only 16n+12 reproduces 204, 428 and 172.

### (d) Arm A θ = (0.116298, 0.248276): fitted by the bundle author, not reported by the paper
* **What the paper reports:** no numerical θ anywhere in the text or tables. The values appear only as plotted points, all at g = 2, m = 1, PBC, L = 2..10:
  * Fig. 6 (P0YP0, Eq. 3's θ0): 0.18256, 0.18005, 0.17934, 0.17894, **0.17869 (L = 6)**, 0.17850, 0.17837, 0.17827, 0.17821.
  * Fig. 7 (P1YP1, Eq. 3's θ1): 0.12555, 0.11099, 0.10917, 0.10748, **0.10590 (L = 6)**, 0.10439, 0.10297, 0.10161, 0.10033.
  * Exponential fits with L→∞ limits 0.178134 and 0.078667, and θ_eff from Eq. (8).
  * The average fidelity in Fig. 5 is 0.99874 at L = 2, peaks at 0.99900 at L = 3, and falls to 0.99873 at L = 10.
* **Where arm A comes from (fit_frames.out):** fitting the Table I-V classical column with the bundle's no-U† simulation converges to (0.116298, 0.248276) from all five starting points, with RMS 0.0160. The same fit in the paper's frame converges to (0.17839, 0.10562) with RMS 0.0020.
* **Arm A in the paper's frame:**
  * It misfits the tables: RMS 0.062, maximum 0.199.
  * O(θ_A) falls from 0.9880 (L = 2) through 0.9815, 0.9744 and 0.9674 to 0.9603 (L = 6). Fig. 5's values are 0.99874-0.99900, so arm A is not "consistent with Fig. 5".
  * Nelder-Mead started at arm A climbs to the single optimum, so arm A is not a basin of the paper's objective.
* **Classification:** error. It is a compensating fit for F1.

### (e) Arm B θ = (0.178684, 0.105872): this is the paper's solution
* It is within 2.5e-5 of the L = 6 optimum (digitized (0.1786917, 0.1058969); my re-optimisation (0.1786878, 0.1058950)).
* With U† applied it reproduces Tables I-XIII (RMS 0.0020/0.0021).
* O(θ_B) at L = 6 is 0.998853859, which is Fig. 5's value.
* Held fixed across L, O(θ_B) is 0.998694, 0.998994, 0.998939, 0.998893 and 0.998854 for L = 2..6. It decays just like Fig. 5, so it is not "non-decaying".
* **Second basin:** the paper says nothing about one, nor about the optimizer or the initial guess. It reports one optimum per L, varying smoothly and exponentially in L. My grid scan of O(θ) over [−0.6, 0.6]² at L = 6 has exactly one local maximum.
* **Classification:** labelling error. B is the reproduction arm, not an "improvement candidate".

### (f) Trotter: exact match
* **Paper, Eq. (11):** K_o(Δt/2) K_e(Δt/2) (E+m)(Δt) K_e(Δt/2) K_o(Δt/2), with Δt = 0.5. H_K,e sums over even l (X on odd qubits); H_K,o sums over odd l.
* **Bundle:** kin_par = 1, so odd-l sublayers are outermost (fast_engine 110-123; circuits_v2 149-162). Adjacent K_o halves are merged into A(2h) (line 162), which is exact because the operators are identical.
* The unitary is identical to U_Tr(0.5)^n (overlap 1). Steps 2, 4, 6, 8, 10 correspond to t = 1..5.
* A Trotter order with the even sublattice outermost would fit worse (RMS 0.0060).

### (g) Observable: the same operator, measured in the wrong frame
* **Paper:** ⟨P0,xP1,x+1 + P1,xP0,x+1⟩ measured after U†(θ), so that isolated 1s mark mesons. The string-circuit value minus the vacuum-circuit value is taken site by site (l.248, l.337). Meson number = half the sum.
* **Bundle:** C_x = P(bit_x ≠ bit_{x+1}) = (1 − ⟨Z_xZ_{x+1}⟩)/2. This is the same operator with the same string-minus-vacuum subtraction (run_on_ibm.py:262; fast_engine.py:130-138), but it is evaluated on U_Tr^n U(θ) X_S\|0⟩ with no U†.
* It is therefore not the paper's observable. In the bundle's frame:
  * Even the paper's angles miss Tables I-V (RMS 0.045, maximum 0.171).
  * The vacuum itself carries 0.016-0.059 walls per bond (reference.json).
  * At t = 1, the paper frame gives x = 5 → 0.9836 against the table's 0.9861. The bundle's arm A gives 0.9585 and arm B gives 0.9725.
* **Classification:** error (F1).

### (h) Regime: N, g, m, Δt, PBC and the string are exactly the paper's 12-qubit run; the angles and frame are not
* **Paper's 12-qubit ibm_torino run:**
  * 12 staggered sites, PBC, g = 2, m = 1.
  * Second-order Trotter with Δt = 0.5.
  * A length-3 string in the centre. The walls sit at bonds x = 5 and 8, so the string occupies links 6, 7 and 8.
  * Up to 26 steps (t = 13).
* **Tables I-V** (Appendix B, which exists only in v2) hold, for t = 1, 2, 3, 4, 5 (n = 2, 4, 6, 8, 10) and each bond x = 0..11, the vacuum-subtracted ⟨P0P1+P1P0⟩ in two columns:
  * "Classical Simulation": the noiseless Trotterized circuit with angles near the L = 6 optimum, after U†. It carries sampling noise of about 0.002-0.008.
  * "ibm_torino": the error-mitigated mean ± bootstrap error.
* **Bundle:** STEPS = (2, 4, 6, 8, 10) and FLIP = (6, 7, 8) (make_bundle.py:32-35). The configuration matches.
* **Divergences:** arm A's angles (d) and the missing U† (g).

### (i) Circuit cost: the numbers are right, but two of the claims misread the paper
* **"4 CX per kinetic block":** true. The paper's Fig. 12 blocks also use 4 CNOTs each. The paper, however, cancels one CNOT per even/odd block pair by H-conjugation, giving depth 6 per K_o·K_e pair (stated, l.224) and 3N CNOTs [derived]. The bundle does not use this cancellation, so its pair costs depth 8.
* **"2Q depth 16 per interior step vs the paper's 428/26 = 16.5":**
  * The bundle's interior step is 16 = 4 + 4 + 4 + 4 (B(h), D, B(h), A(2h)).
  * The paper's step is also exactly 16 = 6 + 4 + 6.
  * 428 = 16·26 + 12, where the 12 is U (6) plus U† (6). "16.5" is a misreading. This is minor.
* **"Total 2Q depths 44..172 for t = 1..5":** verified from the QASM (ASAP layering, with RZZ counted as 2 CX).
  * Depths: 44/76/108/140/172. CX counts: 264/456/648/840/1032 = N(8n+6). Mirrors: 88-344. scram_n10: 172.
  * These numbers are identical to the paper's 16n+12 bookkeeping, which reproduces 204, 428, 172 and 8944. The content differs: the paper's +12 is U (6) plus U† (6) [derived], while the bundle's +12 is U (8) plus an extra outer half-sublayer (4), with no U†.
  * Adding U† gives 52/84/116/148/180 in the bundle's construction. Built the paper's way (Fig. 12 cancellation, steps not merged), a faithful circuit with U and U† has depth 44/76/108/140/172 and N(8n+6) CX.
* **"Paper demonstrated accuracy to ~204 on the same processor family":**
  * The paper does say the 12-qubit run is accurate to about t = 6 at CNOT depth 204 (l.248), on ibm_torino (Heron r1). The bundle targets ibm_marrakesh (Heron r2) by default (run_on_ibm.py:318).
  * The paper's 204 includes U† and needed 80 × 8000 shots per slice, TREX, ODR and layout randomisation.
  * Even so, the paper's tables show multi-σ site deviations at t ≤ 3: Table II x = 8 is 0.960 ± 0.004 vs 0.9881 (−7.0σ), and Table III x = 8 is 0.959 ± 0.008 vs 0.9981 (−4.9σ).
  * The claim is overstated if it is read as headroom for the bundle's 3σ criterion.

### (j) Mitigation: the paper's stack vs the bundle's
| Item | Paper (l.248; ODR per Ref. [34] App.) | Bundle | Class |
|---|---|---|---|
| Dynamical decoupling | XY4 | XY4 (run_on_ibm.py:144-145) | same |
| Layout | site→qubit assignment randomised per circuit | one fixed best ring | simplification |
| Twirling and shots | Pauli twirling, 80 twirls × 8000 shots per time slice | runtime gate + measurement twirling (default randomisations), 8000 shots per circuit | simplification |
| Readout | TREX | measurement twirling + tensored per-pair inversion from cal_0/cal_1 | equivalent in spirit |
| ODR | per Pauli operator: ⟨O⟩_meas = (1−η_O)⟨O⟩_pred, with η_O from a reference circuit of the **same structure and depth** (backward n/2 steps, then forward n/2) whose ideal value is known | "ODR-lite": divide the subtracted profile by max(0.05, √P_return), where P_return is the all-zeros probability of a forward+inverse mirror of **double depth**; one global factor for all sites, derived from arm A and applied to both arms | **error (biased)**; true ODR deferred (PREREG:41-43) |
| Vacuum subtraction | yes | yes | same |
| Errors | bootstrap | multinomial bootstrap ×200 | same |

**Toy model of ODR-lite** (odr_lite_noise_p0.003.out). I ran the bundle's own QASM with a
stochastic two-qubit Pauli error of probability p = 0.003 after every CX, 200 trajectories per
circuit:

| n | √P_return | Actual D_x attenuation (x = 5..8) | ODR-lite over-correction |
|---|---|---|---|
| 2 | 0.51 | about 0.82 | ×1.6-2.6 |
| 6 | 0.28 | about 0.60 | ×2.1-2.3 |
| 10 | 0.155 | about 0.37-0.58 | ×2.4-3.8 |

The bundle's synthetic rehearsal uses global depolarising noise (run_on_ibm.py:172-199). Under that
model √P_return equals the forward fidelity by construction, so the rehearsal cannot reveal this
bias. An earlier code audit in research/code_audit.md (finding A1) independently got the same
numbers.

## 3. Findings (classified)

| ID | Class | Where | Finding |
|---|---|---|---|
| F1 | **error** | circuits_v2.py:171-181; fast_engine.py:140-151; make_bundle.py:63-83 | U†(θ) is missing before measurement, so the measured "charge profile" is not the paper's observable and cannot be compared with Tables I-V. |
| F2 | **error** | make_bundle.py:17,35; PREREGISTRATION.md:8-9 | Arm A is the no-U† least-squares fit to Tables I-V, not a paper value or a basin. In the paper's frame: RMS 0.062 and O = 0.960 at L = 6. |
| F3 | **error** | make_bundle.py:18; PREREGISTRATION.md:10-13 | Arm B is the paper's L = 6 optimum. Calling it an "improvement" with "non-decaying overlap" is false (its O(L) is Fig. 5). |
| F4 | **error (methodology)** | run_on_ibm.py:269-289; PREREGISTRATION.md:24-27 | ODR-lite uses a global, double-depth return probability under a square root. It over-corrects by about 2-4× under local noise and is not ODR. |
| F5 | **error (methodology)** | PREREGISTRATION.md:34-36 | "Raw **or** rescaled within 3σ at x = 5..8" gives two chances at a pass, and the two estimators are biased in opposite directions. The paper's own mitigated data would fail this criterion at t = 2 and t = 3 (x = 8: −7.0σ and −4.9σ). |
| F6 | error (doc) | circuits_v2.py:14-16 | "the paper's 428/26 = 16.5": the paper's step is exactly 16, and 428 = 16·26 + 12, where the 12 is U plus U†. |
| F7 | overstated (doc) | README_RUN.md:59-61; make_bundle.py:207-209 | "Accuracy to ~204 on the same processor family": that figure was on Heron r1 (torino), included U†, and used much heavier mitigation. The bundle uses Heron r2 (marrakesh). |
| F8 | deliberate simplification | run_on_ibm.py:106-114, 138-149 | One fixed ring with no per-circuit layout randomisation, and 8000 shots per circuit instead of 640k per slice. |
| F9 | deliberate simplification | run_on_ibm.py:204-248 | TREX is replaced by measurement twirling plus tensored pair inversion. The clipping in `_pair_correct` adds a small bias near 0. |
| F10 | deliberate simplification | make_bundle.py:34 | Only t ≤ 5 is run (the paper went to t = 13). |
| F11 | improvement | circuits_v2.py:149-162 | Merging adjacent K_o halves is exact. It is depth-neutral relative to the paper's CNOT cancellation, and combining the two could lower depth further. |
| F12 | improvement | measurement_manifest.py; circuits_v2.py:198-260; PREREGISTRATION.md | Register-witness suite, depth-matched scrambled control, preregistration, exact references, and depth-matched mirrors. The paper has none of these. |
| F13 | doc | PREREGISTRATION.md:24-25 vs run_on_ibm.py:269-270 | The mirror returns to \|0…0⟩, not the "string basis state". The code is right. |
| F14 | doc | PREREGISTRATION.md:45-47 | The budget is 13×2000 + 2×8000 + 26×8000 = 250k shots, not "15×2000 + 26×8000 ≈ 240k". |
| F15 | methodology | run_on_ibm.py:172-199 | The synthetic rehearsal uses global depolarising noise, which makes ODR-lite exact by construction. |
| OK | ok | (a), (b), (f), (h) | The Hamiltonian, PBC ring, Trotter step, couplings, Δt, string placement and time slices are exactly the paper's. |

## 4. Minimal corrections (all offline)

1. **Add the inverse ansatz.** Append `ansatz_layer` with −θ, applying the odd sublayer then the even
   one, before `_measure_ring` in `build_physics`. Mirror this in `Engine.dynamics` and
   `exact_reference` (`apply_ansatz(..., dagger=True)` already exists at fast_engine.py:98-108).
   After this, my simulation with arm B reproduces Tables I-V to RMS 0.0020.
2. **Fix the arms.** Use the L = 6 optimum (0.178688, 0.105895), or arm B, as the reproduction arm.
   Drop arm A, or keep it only as an explicitly labelled "wrong-frame fit" control.
3. **Replace ODR-lite with the paper's reference.** Build X_S, U, U_Tr(−Δt)^{n/2}, U_Tr(+Δt)^{n/2},
   U†, which has the same depth as the physics circuit and ideal walls exactly at x = 5 and 8. Rescale
   per site on Z_xZ_{x+1} (ideal ±1), or report raw values only.
4. **Rewrite the pass criteria.** Use one estimator, and set the tolerance from the paper's achieved
   deviations rather than a strict 3σ at the walls.

## 5. Still unresolved

* Which angles the 104-qubit run used (L→∞ or the fit at L = 52) (R13).
* The paper's ODR operator (ZZ or the projector) and the order of ODR vs subtraction.
* The cause of the exact 0.0 entries in the tables.
* Twirl and shot counts for the reference and vacuum circuits.
* The 104-site classical method.
* Whether the PRD version of record differs from v2: Crossref lists 98 references, against v2's 115 entries.

## 6. Files

* Scripts: research/C_scripts/{core.py, selftest_core.py, tables_check.py, qasm_check.py, overlap_check.py,
  fit_frames.py, fig34_bc.py, fig10_check.py, odr_lite_noise.py, compare_tables.py}
* Outputs: research/C_out/*.out, tables_from_tex.json, overlap_check.json, O_landscape_L6.npy,
  odr_lite_noise_p0.003.json; reader transcriptions as compared: C_out/{A,B}_prompt_tables.txt
* Sources: research/C_dl/{v1,v2}/ (arXiv e-prints), research/C_dl/gh/ (zhiyaol repo metadata and notebooks)
