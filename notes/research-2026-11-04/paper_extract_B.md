# Reproducibility extraction, reader B: Ciavarella, "String breaking in the heavy quark limit with scalable circuits"

Scratch root: `/tmp/claude-1000/-run-media-joeyxyxyz-Seagate-Portable-Drive-math-qrh-mnf-addon/85c4595b-ff4a-4c94-98e8-c6ceb1588b0c/scratchpad/research` (written as `<R>` below).

## 0. Provenance and method

Everything fetched is treated as data. Nothing from the web or from any bundle was executed. All computations below are my own pure-Python scripts in `<R>/B_scripts`. I did not open `/home/joeyxyxyz/Downloads/quantum/su2hq_round1_bundle/su2hq_round1`.

Sources fetched (all under `<R>/B_dl` unless noted):

- arXiv abs pages: `abs_B.html` (current), `abs_v1_B.html`, `abs_v2_B.html`. `abs_v3` returns 404, so only v1 and v2 exist.
- PDFs: `pdf_v1_B.pdf` (14 pp.), `pdf_v2_B.pdf` (28 pp.). Text dumps are in `<R>/B_pdf_v1.txt` and `<R>/B_pdf_v2.txt`.
- arXiv HTML: `html_v1_B.html` and `html_v2_B.html`. These were spot-checked and give the same numbers as the TeX source.
- TeX sources (e-print), unpacked to `<R>/B_src_v1/` and `<R>/B_src_v2/`. These were the main basis for exact equations and table entries. The figure PDFs inside them are the original vector graphics, which made exact digitization possible.
- Crossref metadata for DOI 10.1103/PhysRevD.111.054501: `crossref_B.json`.
- eScholarship copy (`escholarship_B.pdf`). It is arXiv v2 with an LBNL cover page (CC BY 4.0, "Peer reviewed"), and its text is identical to arXiv v2.
- The APS journal page (journals.aps.org) returned a Cloudflare challenge (HTTP 403). It was not bypassed, so I never saw the published PRD text.
- The cited ODR reference: TeX source of arXiv:2308.04481 (Farrell, Illa, Ciavarella, Savage, PRX Quantum 5, 020315 (2024)) in `<R>/B_ref_farrell/`.
- A related but uncited public repository, github.com/zhiyaol/string-breaking. Raw notebooks are in `<R>/B_repo_zhiyaol/` and extracted code text in `<R>/B_repo_extract/`. See section 15.

Prompt-injection check: none of the fetched content (paper, HTML, repository notebooks, Crossref, eScholarship) contained instructions addressed to an AI agent. The only instruction-like text came from the WebSearch tool's own output wrapper, a generic request to list sources. Sources are listed in this section and in section 15.

Equation, figure, table and section numbers below are those of the compiled arXiv v2 PDF. I checked them against `pdftotext`: Eqs. (1)-(12) and (A1)-(A9), Figs. 1-16, Tables I-XVIII, Secs. I-V and Apps. A-B. Sections: I Introduction; II Heavy Quark Truncation; III State Preparation and Measurement; IV String Breaking (IV.A Classical Simulation, IV.B Quantum Simulation); V Discussion; App. A Derivation of Heavy Quark Hamiltonian; App. B Tables.

## 1. Citation and versions

- Title, as on arXiv and in the PDF: "String Breaking in the Heavy Quark Limit with Scalable Circuits". Crossref and APS use sentence case: "String breaking in the heavy quark limit with scalable circuits".
- Author: Anthony N. Ciavarella (single author), ORCID 0000-0003-3918-4110, Physics Division, Lawrence Berkeley National Laboratory, Berkeley CA 94720. Email anciavarella@lbl.gov.
- Journal reference, verified via Crossref: Phys. Rev. D 111, 054501 (2025), issue 5, published online 2025-03-03, DOI 10.1103/PhysRevD.111.054501, publisher APS. Crossref lists 98 references; arXiv v2 has 115 bibitems. The PRD version may therefore differ from v2 in its reference list. Funders in Crossref: DOE Office of Science DE-AC02-05CH11231, DE-AC05-00OR22725, HEP KA2401032, and NQISRC Quantum Systems Accelerator.
- arXiv:2411.05915 [quant-ph], cross-listed to hep-lat and hep-ph.
  - v1: Fri 8 Nov 2024 19:00:27 UTC, 544 KB, comment "14 pages, 16 figures", PDF dated Nov 12 2024.
  - v2: Mon 10 Feb 2025 22:00:56 UTC, 485 KB, comment "28 pages, 16 figures", PDF dated Feb 12 2025.
  - The abstract is identical in v1 and v2. The arXiv page shows no journal-ref or DOI field.
- Changes v1 to v2, from a word-level diff of the TeX (`<R>/B_diff_v1_v2_text.txt`). No number in the physics or hardware sections changed. All 20 figure files are byte-identical between versions.
  1. New Appendix A, "Derivation of Heavy Quark Hamiltonian": Eqs. (A1)-(A9) plus a perturbative error estimate of O(1/(g^2 j_max)) or O(1/m).
  2. New Appendix B, "Tables": Tables I-XVIII listing the hardware data and the classical reference values per site. This accounts for the jump from 14 to 28 pages.
  3. Sec. II additions:
     - The heavy-quark truncation is compared to electric-field truncation, with a pointer to App. A for its error.
     - The untruncated curves were computed by integrating out the gauge field as in Atas et al. 2021.
     - Remarks on SRG improvement and the m → 0 continuum limit.
     - The paragraph on gauge-field truncation was rewritten: in 1D the gauge field can be integrated out or truncated; in higher dimensions it must be truncated; electric-basis truncation at j = 1/2.
     - New paragraph: complex-representation groups (U(1), SU(3)) need an orientation, hence qutrits. U(1) at θ = π maps to qubits (Surace et al.) and gives Eq. (2) without the P1 X P1 term. Only real-representation groups such as SU(2) give qubits at nonzero θ.
  4. Sec. III: "state preparation" became "state preparation and measurement" (Jordan-Lee-Preskill remark).
  5. Sec. IV.A, after Fig. 10: the slow dynamics in the string centre is attributed to heavy-mass suppression of the Schwinger mechanism (Lerose 2019, Verdel 2019).
  6. Sec. IV.A, after Fig. 11: a v1 sentence about extracting jet fragmentation functions and cross sections was replaced by a discussion of confinement in spin models (the oscillations relate to the quasiparticle spectrum and should decay at late times on large lattices, Lin & Motrunich 2017).
  7. Sec. IV.B: added the sentence that the vacuum's evolution was subtracted site by site from the string data.
  8. Typo fixes (spatial, vacuum, imperfections, and so on). Removed author comments from the source, which were invisible in the PDF. One of them was a v1 TeX comment that Δt should be at most 1.9 in spatial lattice units.
  9. The v1 source tarball contains five unused PNGs that v2 removed: `VQE_Overlap.png`, `VacTrotterError.png`, `quark_number.png`, `quark_ev.png`, `entropy_ev.png`. They are not part of either PDF. They are draft plots of vacuum overlap vs staggered sites (4-20, 0.99953 to 0.99811), vacuum overlap vs t (Δt ≈ 0.8), chiral condensate vs t, and 16-site heatmaps.
- Published-version differences: unknown. The APS page was not accessible, and the eScholarship deposit is arXiv v2.

## 2. Model

- Gauge group SU(2), 1+1D, one quark flavour, Kogut-Susskind staggered fermions on 2L staggered sites (L physical sites). The fermionic Hamiltonian is Eq. (1):
  - H = H_Kin + H_m + H_E
  - H_Kin = Σ_{x,a,b} (1/2) ψ†_{x,a} U^{ab}_{x,x+1} ψ_{x+1,b} + h.c.
  - H_m = m Σ_{x,a} (−1)^x ψ†_{x,a} ψ_{x,a}
  - H_E = Σ_{x,c} (g²/2) E^c_{x,x+1} E^c_{x,x+1}
  - The lattice spacing is set to 1, and the hopping coefficient is 1/2 with no extra parameter.
- "Heavy quark limit" (Sec. II, App. A): at large m, H is dominated by H_m. Each staggered site is restricted to at most one (anti)quark. App. A states the convention: the first staggered site is l = 0, and the strong-coupling vacuum has even sites empty and odd sites full (n = 2). The truncation removes basis states where even sites hold 2 fermions or odd sites hold 0. Couplings to the removed states are suppressed by 1/m (App. A: corrections are O(1/m), and the electric truncation gives O(1/(g² j_max))). The paper presents this as analogous to electric-field truncation.
- Electric truncation: j_max = 1/2 (Sec. II, App. A).
- With Gauss's law the fermions are integrated out. One qubit per link: qubit l sits on the link to the right of staggered site l. |0⟩ means the link is in R = 0 (unexcited); |1⟩ means R = 1/2. A site carries a quark or antiquark exactly when one of its two neighbouring links is excited (a domain wall).
- Boundary conditions:
  - PBC for the VQE optimization (Sec. III), the 12- and 104-qubit hardware runs (Sec. IV.B), and by construction the dispersion (momentum states).
  - Figs. 8-11 (20 staggered sites): not stated. My cross-checks are consistent with a PBC ring (section 16).
  - Figs. 1-4: not stated. My check (section 16) shows the Fig. 3/4 qubit-model points are exactly OBC with 2L−1 = 7 links on 4 physical sites, outer links treated as unexcited, normalized by 2L = 8. The untruncated lines use the integrated-out-gauge-field method of Atas et al. 2021, which is an OBC method.
- Lattice sizes:
  - Classical:
    - Figs. 1-2: 3 physical sites (6 staggered), full fermion theory vs heavy-quark-projected theory.
    - Figs. 3-4: 4 physical sites (8 staggered), qubit Hamiltonian vs untruncated theory.
    - SC²-VQE: L = 2..10 physical sites, i.e. 4-20 qubits (Figs. 5-7).
    - String breaking: 20 staggered sites, i.e. 20 qubits (Figs. 8-11).
    - Dispersion: 10 physical sites, i.e. 20 qubits (Fig. 13).
    - Classical references for the hardware runs: 12 and 104 staggered sites (Figs. 14, 16; Tables I-XVIII). The method used for the 104-site classical reference is not stated.
  - Hardware (ibm_torino):
    - 12 qubits = 12 staggered sites (PBC), string of length 3 links.
    - 104 qubits = 104 staggered sites (PBC), string of length 41 links.

## 3. Hamiltonian (qubit form, Eq. (2), derived in App. A, Eqs. (A3), (A4), (A7), (A8))

H = H_Kin + H_m + H_E, with

- H_Kin = Σ_l [ (1/√2) P_{0,l} X_{l+1} P_{0,l+2} + (1/(2√2)) P_{1,l} X_{l+1} P_{1,l+2} ]
- H_m = m Σ_l [ P_{0,l} P_{1,l+1} + P_{1,l} P_{0,l+1} ]. App. A says this holds up to an overall constant: the fermionic mass term equals −2mL + m·(number of domain walls).
- H_E = Σ_l (3/8) g² P_{1,l}. This is g²/2 times the j = 1/2 Casimir 3/4.

P_{0,l} and P_{1,l} project qubit l onto |0⟩ and |1⟩, and X is the Pauli X. The sum over l runs over all links, cyclically for PBC.

Coefficients as functions of the couplings:

| Term | Coefficient |
|---|---|
| P0 X P0 hop (both neighbours 0) | 1/√2 (≈ 0.70711), coupling-independent |
| P1 X P1 hop (both neighbours 1) | 1/(2√2) (≈ 0.35355) |
| Electric | (3/8) g² per excited link (= 1.5 at g = 2) |
| Mass/charge | m per domain wall (= 1 at m = 1) |

There is no separate hopping parameter (x or 1/a) and no θ-term.

App. A derivation, (A5)-(A7), on 4 staggered sites with OBC: H_2 = (1/2) Σ_ab (ψ†_{1a} U^{ab}_{12} ψ_{2b} + h.c.), acting on 3 link qubits, gives

- H_2|000⟩ = (1/√2)|010⟩
- H_2|110⟩ = 0
- H_2|011⟩ = 0
- H_2|101⟩ = (1/(2√2))|111⟩

hence H_2 = (1/√2) P_{0,0} X_1 P_{0,2} + (1/(2√2)) P_{1,0} X_1 P_{1,2}. Note that Eq. (A8) omits the Σ_l.

Pauli form (my expansion, not printed in the paper):

- H_Kin = Σ_l [ 3/(8√2) (X_{l+1} + Z_l X_{l+1} Z_{l+2}) + 1/(8√2) (Z_l X_{l+1} + X_{l+1} Z_{l+2}) ]. Numerically 3/(8√2) = 0.2651650 and 1/(8√2) = 0.0883883.
- H_E = Σ_l (3g²/16)(1 − Z_l), i.e. Z coefficient −3g²/16 (−0.75 at g = 2).
- H_m = Σ_l (m/2)(1 − Z_l Z_{l+1}), i.e. ZZ coefficient −m/2.
- The constants N(3g²/16 + m/2) only contribute a global phase. The circuits drop them.

Relation to other groups (Sec. II, v2 only): U(1) at θ = π gives the same form without the P1 X P1 term. SU(2) is distinguished from other groups by the numerical coefficients.

## 4. Parameters, per figure and table

| Item | Couplings and settings |
|---|---|
| Fig. 1, Fig. 2 | 3 physical sites; m ∈ {0.5, 1.0, 1.5, 2.0}; g = 0.1 to 2.0 in steps of 0.1 (20 values for both lines and points). |
| Fig. 3, Fig. 4 | 4 physical sites; g ∈ {1.0, 1.5, 2.0}; m = 0.1 to 2.0 in steps of 0.1 for the lines. The point series also contains m = 2.1, which lies outside the plotted axis range. |
| Figs. 5-7 | g = 2, m = 1, PBC, L = 2..10. |
| Figs. 8-11 | g = 2, m = 1, 20 staggered sites; string length 1 (Figs. 8-9) or 3 (Figs. 10-11); t from 0 to 40, sampled every 0.5 (81 points; digitized). |
| Fig. 12 | Generic θ0, θ1. |
| Fig. 13 | g = 2, m = 1, 10 physical sites; result c ≈ 0.521. |
| Fig. 14 and Tables I-XIII | g = 2, m = 1, PBC, 12 staggered sites, string length 3, Δt = 0.5, t = 1..13. |
| Figs. 15-16 and Tables XIV-XVIII | g = 2, m = 1, PBC, 104 staggered sites, string of 41 links, Δt = 0.5, t = 1..5. |

Only g = 2, m = 1 is used from Sec. III onward.

## 5. State preparation (Sec. III)

- Method: SC²-VQE, "Scalable Circuit Concurrent Variational Quantum Eigensolver". It combines concurrent VQE (Xu et al. 2023) with the scalable-circuit approach of Farrell et al. 2024. One circuit U(θ) prepares the vacuum from |0…0⟩ and the single-meson eigenstates from plane-wave states. The paper does not use ADAPT-VQE here, though it mentions ADAPT-VQE as an alternative.
- Ansatz, Eq. (3), one layer and two parameters:
  - U(θ) = exp( i Σ_{x odd} [θ0 P_{0,x−1} Y_x P_{0,x+1} + θ1 P_{1,x−1} Y_x P_{1,x+1}] ) · exp( i Σ_{x even} [θ0 P_{0,x−1} Y_x P_{0,x+1} + θ1 P_{1,x−1} Y_x P_{1,x+1}] ).
  - The sign is +i. x labels the target qubit. The rightmost factor (even-x targets) acts first.
  - Motivation: a Trotterized first-order Magnus approximation of adiabatic switching from strong coupling, Eqs. (4)-(5), with H_0 = H_E + H_m and V(t) = e^{εt} H_K. Eq. (5) gives |ψ_s⟩ ≈ exp( i Σ_x [ (1/√2)/(3/8 g² + 2m) P0 Y P0 + (1/(2√2))/(3/8 g² − 2m) P1 Y P1 ] ) |s⟩.
  - Eq. (5) evaluated at g = 2, m = 1 (my arithmetic): θ0 ≈ 0.2020 and θ1 ≈ −0.7071. The coefficients in the ansatz are then treated as free parameters.
  - The paper says the ansatz is only expected to work for short correlation lengths. Longer ones would need more Trotter steps, higher Magnus orders, or ADAPT-VQE.
- Parameter labelling: Eq. (3) uses θ0 and θ1, but the text and Figs. 6-7 use θ1 and θ2. My check (section 16) confirms the plotted θ1 multiplies P0 Y P0 (Eq. (3) θ0) and the plotted θ2 multiplies P1 Y P1 (Eq. (3) θ1).
- Initial states:
  - Vacuum: |0⟩, all qubits 0.
  - Mesons: |p⟩ = (1/√(2L)) Σ_x e^{ipx} |x⟩, Eq. (6), where |x⟩ has only qubit x in |1⟩. Here p = 0, ±2π/(2L), ±2·2π/(2L), …, L·2π/(2L), i.e. 2L one-link momenta.
- Objective: optimization is done on classical computers. Instead of the energy, the paper maximizes the average fidelity O(θ) = (1/(2L+1)) [ |⟨Vac|U(θ)|0⟩|² + Σ_p |⟨ψ_p|U(θ)|p⟩|² ], Eq. (7). Here |Vac⟩ and |ψ_p⟩ are exact eigenstates of the full Hamiltonian. Concurrent VQE in general minimizes Σ_i ⟨ψ_i|U† H U|ψ_i⟩.
- Sizes optimized: L = 2..10 physical sites (2L = 4..20 qubits), PBC, g = 2, m = 1.
- Extrapolation:
  - Each θ_i(L) was fitted with an exponential, excluding L = 2.
  - The paper says the L → ∞ limit of the fits agrees with an "effective infinite-volume" θ given by Eq. (8): θ_{i,eff} = [θ_i(L) θ_i(L+3) − θ_i(L+1) θ_i(L+2)] / [θ_i(L+3) + θ_i(L) − θ_i(L+1) − θ_i(L+2)]. This follows Farrell et al.
  - The 104-site run used angles "determined using the extrapolation". Whether that means the fit evaluated at L = 52 or the L → ∞ value is not stated (see section 16).
- Fidelities reported (Fig. 5): O(L) ≈ 0.99874 to 0.99900. The paper says O decreases exponentially in L for L > 2. Digitized values are in section 6. No energies are reported for the variational states.
- Measurement use: applying U†(θ) before measuring maps meson wave packets to computational-basis "lines of 1s" (Jordan-Lee-Preskill style, but variational). Wavepackets are prepared as U(θ) Σ_p φ(p)|p⟩. The string state is Eq. (9): |ψ_S⟩ = U(θ) Π_{x∈S} X_x |0⟩, where S is the set of links between the quark and the antiquark. Long strings are not eigenstates of the Hamiltonian.

## 6. Reported ansatz parameters

The paper prints no optimized θ values in text or tables. They appear only in Figs. 6 and 7.

I digitized the exact plotted coordinates from the original vector PDFs `theta1_G2_M1.pdf`, `theta2_G2_M1.pdf` and `overlap_G2_M1.pdf` (`<R>/B_digitized_csv/`). The digitization precision is about 1e-8. As a check, re-evaluating Eq. (8) on the digitized θ(L) reproduces the plotted black "effective θ" dots to about 1e-8. These are plotted values, not printed numbers.

| L | θ1 (fig.) = coeff. of P0 Y P0 | θ2 (fig.) = coeff. of P1 Y P1 | O(L) (Fig. 5) |
|---|---|---|---|
| 2 | 0.182560268 | 0.125548181 | 0.998740422 |
| 3 | 0.180046188 | 0.110992849 | 0.999002991 |
| 4 | 0.179337789 | 0.109170742 | 0.998942165 |
| 5 | 0.178937002 | 0.107484853 | 0.998893696 |
| 6 | 0.178691664 | 0.105896916 | 0.998853936 |
| 7 | 0.178503136 | 0.104388823 | 0.998818790 |
| 8 | 0.178374450 | 0.102968321 | 0.998787273 |
| 9 | 0.178273599 | 0.101611896 | 0.998757984 |
| 10 | 0.178211657 | 0.100328414 | 0.998730821 |

Exponential-fit curves (purple), plotted at L = 2..10:

| L | θ1 fit | θ2 fit | O fit |
|---|---|---|---|
| 2 | 0.181026837 | 0.112877349 | 0.999065199 |
| 3 | 0.180028568 | 0.110979471 | 0.999000726 |
| 4 | 0.179374756 | 0.109186882 | 0.998944704 |
| 5 | 0.178946544 | 0.107493740 | 0.998896025 |
| 6 | 0.178666089 | 0.105894529 | 0.998853727 |
| 7 | 0.178482406 | 0.104384038 | 0.998816973 |
| 8 | 0.178362103 | 0.102957344 | 0.998785038 |
| 9 | 0.178283312 | 0.101609799 | 0.998757288 |
| 10 | 0.178231707 | 0.100337012 | 0.998733176 |

The fit curves are exactly of the form a + b·e^{−cL}; I derived the parameters, and the residual over L = 2..10 is below 3e-9.

| Quantity | a | b | c | Fit at L = 6 | Fit at L = 52 |
|---|---|---|---|---|---|
| θ1 | 0.178133757 | 0.006744496 | 0.423202562 | 0.178666089 | 0.178133757 |
| θ2 | 0.078667144 | 0.038346924 | 0.057075176 | 0.105894529 | 0.080638586 |
| O | 0.998573341 | 0.000651452 | 0.140505847 | n/a | n/a |

The green horizontal "θ_i Fit" lines are at 0.1781337575 (θ1) and 0.0786672117 (θ2), the L → ∞ asymptotes.

Effective θ from Eq. (8), plotted as black dots at L = 2..7:

| Quantity | L = 2 | L = 3 | L = 4 | L = 5 | L = 6 | L = 7 |
|---|---|---|---|---|---|---|
| θ1,eff | 0.178726645 | 0.178349335 | 0.178117773 | 0.178024513 | 0.178009579 | 0.178060573 |
| θ2,eff | 0.107025308 | 0.083696661 | 0.078127865 | 0.078122396 | 0.076776693 | 0.075600103 |

Angles actually used on hardware (not stated in the paper; inferred in section 16):

- 12 qubits: consistent with the L = 6 optimum (0.178691664, 0.105896916).
- 104 qubits: best matched by θ1 ≈ 0.178134 and θ2 ≈ 0.08064 (fit evaluated at L = 52), rather than the asymptote 0.07867.

## 7. Time evolution (Sec. IV.B, Eq. (11))

- Second-order (symmetric) Trotter formula, Eq. (11): U_Tr(Δt) = e^{−iΔt/2 H_{K,o}} e^{−iΔt/2 H_{K,e}} e^{−iΔt(H_E + H_m)} e^{−iΔt/2 H_{K,e}} e^{−iΔt/2 H_{K,o}}.
  - H_{K,e} = Σ_{l even} [ (1/√2) P_{0,l} X_{l+1} P_{0,l+2} + (1/(2√2)) P_{1,l} X_{l+1} P_{1,l+2} ]. Its targets l+1 are odd qubits.
  - H_{K,o} is the same sum over l odd, with even-qubit targets.
  - In time order: K_o(Δt/2), K_e(Δt/2), E+m(Δt), K_e(Δt/2), K_o(Δt/2).
  - The depth counts imply that adjacent half-steps of consecutive Trotter steps were not merged (section 8).
- Δt = 0.5. The choice is motivated by treating Trotterization as a temporal lattice (Carena et al. 2021).
  - Lattice speed of light: c ≈ 0.521, from the meson dispersion E²(p) = E²(0) + p²c², Eq. (12), with g = 2, m = 1 on 10 physical sites (Fig. 13). Momentum is defined by translation by one physical site (two staggered sites).
  - The paper says Δt = 0.5 is about one quarter of the spatial lattice spacing, chosen so Trotterization is not the dominant error.
  - My arithmetic from the digitized Fig. 13: using the first nonzero momentum p = 2π/10 gives c = 0.52135; using p = 4π/10 gives 0.5133.
- Steps and times:
  - 12 qubits: up to 26 Trotter steps, final t = 13. The tables report t = 1..13, i.e. n = 2, 4, …, 26 steps.
  - 104 qubits: up to 10 Trotter steps, final t = 5. Tables report t = 1..5, i.e. n = 2..10 in steps of 2.
  - Classical Figs. 8-11: t up to 40, output every 0.5. My cross-check (section 16) shows these use exact, non-Trotterized evolution. The Tables' "Classical Simulation" column, by contrast, is the Trotterized Δt = 0.5 circuit.
- Full hardware circuit: X on the string links, then U(θ), then n Trotter steps, then U†(θ), then measurement. The paper describes measuring after undoing U(θ). The CNOT-depth bookkeeping in section 8 is consistent with U(θ) and U†(θ) both being in the circuit.

## 8. Circuit costs

Stated in the paper (Sec. IV.B, Fig. 12):

- e^{−iΔt(H_E + H_m)} decomposes into single Z and nearest-neighbour ZZ rotations, CNOT depth 4, using textbook constructions (Nielsen & Chuang).
- Either circuit of Fig. 12 implements e^{−i(θ0 P_{0,l} X_{l+1} P_{0,l+2} + θ1 P_{1,l} X_{l+1} P_{1,l+2})}. All gates act on target qubit l+1, with controls l and l+2.
  - Upper circuit (Fig. 12 top): H on l+1; e^{−i/4(θ0+θ1)Z}; CNOT(l→l+1); e^{−i/4(θ0−θ1)Z}; CNOT(l+2→l+1); e^{−i/4(θ0+θ1)Z}; CNOT(l→l+1); e^{−i/4(θ0−θ1)Z}; CNOT(l+2→l+1); H.
  - Lower circuit (Fig. 12 bottom): H; CNOT(l→l+1); e^{−i/4(θ0−θ1)Z}; CNOT(l+2→l+1); e^{−i/4(θ0+θ1)Z}; CNOT(l→l+1); e^{−i/4(θ0−θ1)Z}; CNOT(l+2→l+1); e^{−i/4(θ0+θ1)Z}; H.
  - Each circuit has 4 CNOTs and 4 Z-rotations; the rotation e^{−iφZ} equals Rz(2φ).
- The upper circuit is used for the even sublattice and the lower for the odd one. Flipping the first CNOT of the lower circuit with Hadamard conjugation cancels it against the last CNOT of the upper circuit. As a result e^{−iΔt/2 H_{K,o}} e^{−iΔt/2 H_{K,e}} has CNOT depth 6.
- The same design implements the state-preparation unitary of Eq. (3) after conjugation with S gates (S X S† = Y). Because Eq. (3) has e^{+iθ…}, the angles enter with opposite sign. This is my note.
- Quoted totals:
  - 12-qubit run: up to 26 Trotter steps, reaching CNOT depth 428. Accurate up to about t = 6, which corresponds to CNOT depth 204. Qualitative features survive up to about t = 13, CNOT depth 428.
  - 104-qubit run: up to 10 Trotter steps, maximum CNOT depth 172, total 8944 CNOT gates.
  - These are logical CNOT counts and depths. No transpiled or native-gate (CZ on Heron) depths or counts are reported.
- What "428" means: the CNOT depth of the deepest 12-qubit circuit, n = 26 second-order Trotter steps (t = 13), including the state-preparation and un-preparation circuits (inference below).

Inferred bookkeeping (my reconstruction; it reproduces all four quoted numbers exactly). For a ring of N qubits and n Trotter steps:

| Block | CNOTs | CNOT depth |
|---|---|---|
| Kinetic pair (K_o K_e) or U(θ) | 3N | 6 |
| E+m | 2N (ZZ on N bonds) | 4 |
| One Trotter step | 8N | 16 |
| Full circuit U(θ) + n steps + U†(θ) | (8n + 6)N | 16n + 12 |

- Check against the paper: N = 12, n = 26 gives depth 428; n = 12 (t = 6) gives depth 204; N = 104, n = 10 gives depth 172 and 86 × 104 = 8944 CNOTs.
- Implied: no merging of consecutive K_o half-steps, and no extra cancellation between U(θ) and the first step.
- Per PXP gate, the average is 3 CNOTs after cancellation.
- Other implied counts:
  - N = 12, n = 26: 2568 CNOTs. N = 12, n = 12: 1224.
  - N = 104 at t = 1..5 (n = 2..10): 2288, 3952, 5616, 7280, 8944 CNOTs; depths 44, 76, 108, 140, 172.
  - N = 12 at t = 1..13: depth 16·(2t) + 12, i.e. 44, 76, …, 428.
- The ODR mitigation circuits have the same structure, presumably the same depth (not stated).
- Gate angles at Δt = 0.5 (my arithmetic):
  - Kinetic half-step: θ0 = 0.25/√2 = 0.1767767 and θ1 = 0.25/(2√2) = 0.0883883. Hence e^{−i/4(θ0+θ1)Z} = e^{−i·0.0662913 Z} and e^{−i/4(θ0−θ1)Z} = e^{−i·0.0220971 Z}.
  - E+m step at g = 2, m = 1: e^{+i·0.375 Z_l} per qubit and e^{+i·0.25 Z_l Z_{l+1}} per bond, up to a global phase.

## 9. Hardware

- Device: ibm_torino, IBM Heron processor, cited as "IBM Quantum Experience, ibm_torino v1.0.2" (2023). Qiskit is cited as Aleksandrowicz et al. 2019, with no version given. The device's total qubit count (133) is not stated in the paper; that figure is my general knowledge.
- 12-qubit run: 12 qubits on a ring (12 staggered sites, PBC; the specific physical qubits are not given). The qubit-to-site assignment was randomized for each circuit submitted, keeping the nearest-neighbour ring connectivity.
- 104-qubit run: 104 qubits forming a closed loop on the heavy-hex lattice (Fig. 15).
  - Fig. 15 shows 104 green squares (used) and 23 grey circles (unused). I counted these from the vector graphic. The drawing appears cropped and does not show all of torino's qubits.
  - Whether the per-circuit randomized assignment also applied to the 104 run is not stated.
- Shots: each time slice used 80 twirls with 8000 shots per twirl, i.e. 640,000 shots per circuit per time slice. This is stated in the 12-qubit paragraph; for the 104-qubit run, the paper only says the same Trotterized circuit was used.
- Circuits per time slice: string circuit and vacuum circuit, each with ODR reference circuits (implied).
  - Time slices: 13 for 12 qubits, 5 for 104 qubits.
  - Exact circuit counts, run dates and calibration data are not given.

## 10. Error mitigation (Sec. IV.B), in the order the paper lists it

1. Dynamical decoupling with the XY4 sequence (Viola et al. 1999).
2. Randomized assignment of lattice sites to qubits for each submitted circuit, preserving nearest-neighbour connectivity.
3. Pauli twirling, to convert noise into Pauli channels: 80 twirls per time slice, 8000 shots each (Urbanek et al. 2021; Rahman et al. 2022).
4. TREX (twirled readout error extinction, van den Berg, Minev & Temme 2022) for measurement errors.
5. Operator Decoherence Renormalization (ODR), following Farrell et al. 2024 (PRX Quantum 5, 020315).
   - Reference (mitigation) circuit: backward time evolution for the first half of the Trotter steps, then forward evolution for the second half. Because the step is a symmetric second-order formula, U_Tr(−Δt) = U_Tr(Δt)^{−1}, so the reference circuit is noiselessly the identity on the prepared state and its ideal output is known. In the tables n is always even, so the half-split is well defined.
   - The paper gives no rescaling formula; it cites Farrell et al. In that reference, for a Pauli-string observable under twirled Pauli noise, ⟨O⟩_meas = (1 − η_O) ⟨O⟩_pred. η_O is estimated per operator from a mitigation circuit with the same structure and a known noiseless result, and ⟨O⟩_mitigated = ⟨O⟩_meas / (1 − η_O).
   - Here the observable P0P1 + P1P0 equals (1 − Z_x Z_{x+1})/2. The reference circuit's ideal ⟨Z_x Z_{x+1}⟩ is ±1 at every site, so applying ODR to the ZZ correlator would be well defined. That is my reading; the paper does not specify it.
6. Vacuum subtraction: for each site, the vacuum circuit's evolved expectation, under the same Trotterized circuit, is subtracted from the string circuit's. App. B says the tables list these differences.
7. Error bars: statistical bootstrap (Fig. 14 caption).

Unexplained feature of the published data:

- From t = 3 to t = 8 in Tables III-VIII, 3-6 of the 12 hardware entries, all far from the string, are printed as exactly 0.0 or −0.0, with quoted uncertainties of 0.006-0.019. Table XVIII has 24 such entries out of 104.
- For data with σ ≈ 0.01, values this close to zero would be rare by chance. This hints at an undisclosed post-processing step such as clipping. Not described in the paper.

## 11. Observables

- P_{1,x}: link x is excited (flux j = 1/2). Shown in Fig. 8 (heatmap) and Fig. 9 (Σ_x P_{1,x}).
- P_{0,x} P_{1,x+1} + P_{1,x} P_{0,x+1}: domain wall between links x and x+1, i.e. a quark or antiquark at the staggered site between them in the strong-coupling picture.
  - After U†(θ) is undone, a qubit in |1⟩ with both neighbours in |0⟩ indicates a meson at that qubit. Half the domain-wall count tracks meson number and position.
  - P_1 alone cannot do this when several mesons are present.
  - Shown in Fig. 10 (top heatmap), Figs. 14 and 16 (heatmaps), and Tables I-XVIII.
- Meson number: Ô = (1/2) Σ_x (P_{0,x} P_{1,x+1} + P_{1,x} P_{0,x+1}), i.e. the number of 01/10 patterns in the bit string divided by 2. Shown in Fig. 9 purple, Fig. 10 bottom, the Fig. 14 bottom panel (axis label missing the 1/2) and the Fig. 16 bottom panel.
- P(n), the probability of n mesons: from the moments ⟨ψ|Ô^k|ψ⟩, with 1 = Σ_{n=1}^{N_max} P(n) and ⟨Ô^k⟩ = Σ_{n=1}^{N_max} n^k P(n) (Eq. (10)).
  - N_max is set by energy: the length-3 string has energy between 2 and 3 meson masses (the text reuses the symbol m for the meson mass), so N_max = 2.
  - This gives P(2) = ⟨Ô⟩ − 1 and P(1) = 2 − ⟨Ô⟩, which I verified on the digitized curves. Shown in Fig. 11.
  - The paper motivates this local-observable route by noting that the global meson count is noise-sensitive, while local observables have good mitigation methods.
- Vacuum subtraction:
  - Hardware and Tables: explicitly stated.
  - Classical Figs. 8-11: not stated, but my cross-check shows the plotted values are vacuum-subtracted.
- All observables are measured after applying U†(θ). This follows the text for the variational measurement. For Figs. 8-11 and the tables it is confirmed by t = 0 values of exactly 1 and by my cross-checks.

## 12. Tables (App. B; v2 only; not present in v1)

- Common caption (paraphrased): per-site expectation of P_{0,x} P_{1,x+1} + P_{1,x} P_{0,x+1} at time t, as displayed in Fig. 14 (12 sites) or Fig. 16 (104 sites).
- Columns: x | Classical Simulation | ibm_torino (value ± bootstrap error).
- App. B states that all values are string-state minus vacuum-state expectations, with both evolved by the Trotterized circuit.
- Tables I-XIII: 12 sites, t = 1.0, 2.0, …, 13.0, x = 0..11. The string occupies links {6, 7, 8}, so the domain walls are at x = 5 and x = 8.
- Tables XIV-XVIII: 104 sites, t = 1.0, …, 5.0, x = 0..103, as longtables. The string occupies links 30..70 (41 links), so the domain walls are at x = 29 and x = 70.
- Full contents: Appendix T at the end of this file. CSVs are in `<R>/B_tables/`; compact strings are in `<R>/B_tables/compact_tables.txt`.

Half-sums (meson number) of each column (my arithmetic on the printed entries):

| Table | t | Classical Σ/2 | ibm_torino Σ/2 |
|---|---|---|---|
| I | 1 | 1.1071 | 1.0980 |
| II | 2 | 1.4223 | 1.4150 |
| III | 3 | 1.6759 | 1.6390 |
| IV | 4 | 1.5620 | 1.5470 |
| V | 5 | 1.3496 | 1.3305 |
| VI | 6 | 1.1596 | 1.1320 |
| VII | 7 | 1.1048 | 1.2485 |
| VIII | 8 | 1.3135 | 1.3885 |
| IX | 9 | 1.4900 | 1.4380 |
| X | 10 | 1.4880 | 1.2560 |
| XI | 11 | 1.4441 | 1.0555 |
| XII | 12 | 1.2985 | 1.2170 |
| XIII | 13 | 1.2392 | 1.3925 |
| XIV | 1 | 5.5501 | 5.0860 |
| XV | 2 | 13.5583 | 13.5615 |
| XVI | 3 | 14.9897 | 15.3990 |
| XVII | 4 | 8.5931 | 11.4110 |
| XVIII | 5 | 3.5679 | 7.2150 |

These match the lower panels of Figs. 14 and 16. The classical lines in those panels equal these half-sums exactly. The plotted hardware points differ from the half-sums of the rounded entries by up to 0.008 (12 sites, t = 9-10).

## 13. Figures

Here "dig." means digitized exactly from the vector PDF. The data are in `<R>/B_digitized_csv/`.

- **Fig. 1** (`heavy_trunc_el.pdf`): vacuum electric energy H_E/(2L) vs g (0.1 to 2.0), for m = 2.0 (orange crosses), 1.5 (teal circles), 1.0 (purple triangles) and 0.5 (green squares), on 3 physical sites.
  - Lines: untruncated Hamiltonian (1). Points: heavy-quark projection (states with multiple (anti)quarks per site removed).
  - Agreement at large m and deviations at small m. Example at g = 2.0, m = 0.5: line 0.07875 vs point 0.06467 (dig.).
- **Fig. 2** (`heavy_trunc_chi.pdf`): vacuum mass term, plotted as H_m/(2mL) + 1, vs g; same masses and lattice.
  - Example at g = 0.1, m = 0.5: line 0.3242 vs point 0.2116.
- **Fig. 3** (`electric_trunc.pdf`): H_E/(2L) vs m (0.1 to 2.0), for g = 2.0, 1.5 and 1.0, on 4 physical sites. Lines: untruncated (1). Points: qubit Hamiltonian (2).
  - Example at m = 0.1, g = 2: 0.1467 (line) vs 0.1027 (point). At m = 2.0, g = 2: 0.02029 vs 0.01918.
- **Fig. 4** (`chi_trunc.pdf`): H_m/(2mL) + 1 vs m, same settings. For the qubit model this equals ⟨number of domain walls⟩/(2L).
- **Fig. 5** (`overlap_G2_M1.pdf`): average fidelity O(L) of the concurrent-VQE states vs L = 2..10 at g = 2, m = 1. Teal: data. Purple: exponential fit excluding L = 2.
  - The caption calls the fit line "orange", but it is purple in the figure.
  - Values are in section 6 (dig.). This is the paper's only fidelity/overlap figure; it is versus lattice size, not time or depth.
  - No figure in the paper shows fidelity decay versus time or circuit depth. The unused v1 source PNGs `VacTrotterError.png` and `VQE_Overlap.png` are not part of the paper.
- **Fig. 6** (`theta1_G2_M1.pdf`): optimal θ1 vs L. Teal: SC²-VQE values. Purple: exponential fit. Green: L → ∞ fit value. Black: effective θ1 from Eq. (8), L = 2..7. Values in section 6.
- **Fig. 7** (`theta2_G2_M1.pdf`): the same for θ2.
- **Fig. 8** (`string1_P1Ev.pdf`): heatmap of P_{1,x} vs x (0-20, 20 qubits) and t (0-40, 81 rows), string of length 1 (link 10), 20 staggered sites, g = 2, m = 1. Colormap: rainbow, 0 to 1.
  - Shows excitations propagating out from the centre.
  - Carries a small "C" (classical) badge icon.
- **Fig. 9** (`string1_TotalP1Ev.pdf`): Σ_x ⟨P_{1,x}⟩ (teal) and Σ_x ⟨P0P1 + P1P0⟩/2 (purple) vs t (0-40, Δt_out = 0.5) for the length-1 string.
  - The y range is 1.0000-1.0023 (dig.: max 1.002256 at t = 8.0 for ΣP1; max 1.000544 at t = 5.5 for the half-sum). The paper reads this as one meson and no string breaking.
  - The text says the domain-wall sum fluctuates around two, but the figure plots half that sum (about 1).
  - The caption has "and and" and omits the /2.
- **Fig. 10** (`string3_p1p0.pdf` + `string3_TotalP1Ev.pdf`):
  - Top: heatmap of P0P1 + P1P0 vs x (0-20) and t (0-40), length-3 string (links 9-11, walls at x = 8 and 11).
  - Bottom: Σ_x ⟨P0P1 + P1P0⟩/2 vs t (dig.). It is 1 at t = 0, peaks at 1.639330 at t = 3.0, and settles to oscillations around 1.38 (mean over t ≥ 30: 1.3756; t = 40: 1.3907).
- **Fig. 11** (`prob_plot.pdf`): P(1) (teal) and P(2) (purple) vs t (0-40) for the length-3 string on 20 sites (dig.).
  - P(1) reaches a minimum of 0.360670 at t = 3.0; at t = 40, P(1) = 0.609295 and P(2) = 0.390705.
  - Late-time means (t ≥ 30): 0.6244 and 0.3756.
- **Fig. 12** (`PXPCircuit1.pdf`, `PXPCircuit2.pdf`): the two 3-qubit circuits of section 8. The caption exponent lacks parentheses.
- **Fig. 13** (`meson_dispersion.pdf`): meson dispersion E(p) vs p on 10 physical sites, g = 2, m = 1 (dig.):

  | p | E(p) |
  |---|---|
  | ±π | 4.01508221 |
  | ±4π/5 | 3.93640864 |
  | ±3π/5 | 3.86183384 |
  | ±2π/5 | 3.80012290 |
  | ±π/5 | 3.75928187 |
  | 0 | 3.74498272 |

  - Gives c ≈ 0.521.
  - My check (section 16): E(p) is the meson energy above the vacuum, and p is the two-site (physical) momentum.
- **Fig. 14** (`quark_evolution_ibm_L12.pdf` + `meson_number_ibm_L12.pdf`), 12 staggered sites:
  - Top panel: classical (Trotterized) heatmap of P0P1 + P1P0 vs x and t. Centre panel: error-mitigated ibm_torino heatmap. Both share a colorbar from about −0.008 to 1.0.
  - Plotting detail: the heatmaps contain 13 time slices (t = 1..13) stretched over the axis range 0-12. The row drawn at the top therefore shows t = 1, not t = 0.
  - Bottom panel: meson number (1/2)Σ_x of vacuum-subtracted values vs t = 0..13. The axis label omits the 1/2.
  - Bottom-panel values (dig.):

    | t | Classical | ibm_torino |
    |---|---|---|
    | 0 | 1 | 1 (unmeasured initial value) |
    | 1 | 1.1071 | 1.0984 ± 0.0167 |
    | 2 | 1.4223 | 1.4135 ± 0.0180 |
    | 3 | 1.6759 | 1.6391 ± 0.0121 |
    | 4 | 1.5620 | 1.5455 ± 0.0261 |
    | 5 | 1.3496 | 1.3298 ± 0.0128 |
    | 6 | 1.1596 | 1.1335 ± 0.0238 |
    | 7 | 1.1048 | 1.2495 ± 0.0260 |
    | 8 | 1.3135 | 1.3879 ± 0.0282 |
    | 9 | 1.4900 | 1.4303 ± 0.2633 |
    | 10 | 1.4880 | 1.2635 ± 0.5500 |
    | 11 | 1.4441 | 1.0518 ± 0.5937 |
    | 12 | 1.2985 | 1.2175 ± 0.1804 |
    | 13 | 1.2392 | 1.3920 ± 0.1170 |

  - Error bars come from a statistical bootstrap.
- **Fig. 15** (`torino_lattice_circuit.pdf`): map of ibm_torino qubits. The 104 used qubits are green squares joined by light-blue couplers into a closed loop; 23 unused qubits are grey circles.
- **Fig. 16** (`quark_evolution_ibm_L104.pdf` + `meson_number_ibm_L104.pdf`), 104 staggered sites, 41-link string:
  - Top: classical heatmap. Centre: ibm_torino heatmap. Five rows, t = 1..5; row [k, k+1) shows t = k+1.
  - Bottom panel: (1/2)Σ_x vs t = 0..5 (dig.):

    | t | Classical | ibm_torino |
    |---|---|---|
    | 0 | 1 | 1 |
    | 1 | 5.5501 | 5.0906 ± 0.2701 |
    | 2 | 13.5583 | 13.5635 ± 0.3328 |
    | 3 | 14.9897 | 15.3989 ± 0.2411 |
    | 4 | 8.5931 | 11.4145 ± 0.1366 |
    | 5 | 3.5679 | 7.2196 ± 0.1157 |

  - The caption does not mention how the error bars were computed.

## 14. Maximum depth at which hardware agrees with classical

- 12 qubits (paper's statement): with mitigation, the hardware accurately follows the string-breaking dynamics up to about t = 6, which corresponds to CNOT depth 204, i.e. n = 12 Trotter steps. Beyond that, up to about t = 13 (CNOT depth 428, n = 26), some qualitative features remain but quantitative accuracy is lost. The paper adds that this is enough to see the initial oscillations in meson number but not asymptotic observables.
  - Digitized pulls (hardware − classical)/σ for t = 1..8: −0.5, −0.5, −3.1, −0.6, −1.5, −1.1, +5.6, +2.6.
- 104 qubits (paper's statement): the initial oscillations are accurately reproduced, but late or asymptotic times cannot be reached. No numerical threshold is given. The maximum depth run was 172 (n = 10, t = 5, 8944 CNOTs).
  - From Fig. 16 (dig.), the hardware is within about 1.7σ of classical through t = 3 (n = 6; inferred CNOT depth 108, 5616 CNOTs). It deviates strongly at t = 4 (+20σ) and t = 5 (+32σ).

## 15. Code and data availability

- The arXiv v1/v2 TeX and PDFs contain no data- or code-availability statement and no repository link. Data are provided only as App. B Tables I-XVIII (v2). Whether the PRD version adds a statement is unknown; the APS page was inaccessible.
- A web search, plus the GitHub API search for "ciavarella" users and string-breaking repositories, found no official repository. The GitHub user "aciavarella" is an unrelated Angular developer.
- Related public repository, not cited by the paper: https://github.com/zhiyaol/string-breaking. Zhiyao Li is thanked in the paper's acknowledgements.
  - Description: quantum simulation of the 1+1D SU(2) heavy-quark-limit model using scalable concurrent VQE, under A. Ciavarella's guidance.
  - Created 2024-04-25; last push 2025-02-26; 31 commits; no licence; Qiskit 1.2.0.
  - Commit messages include "Concurrent VQE for 6 qubits agreeing with Anthony's results" and "Downloaded Anthony's data". The data files themselves are not in the repository; the notebooks read local Dropbox HDF5 files.
  - Files: README.md, .gitignore (`/12Sites_String3`), .vscode/settings.json, SetUp.ipynb, ConcurrentVQE.ipynb, QCsim.ipynb, Flow.ipynb, test.ipynb, and `Archived/` (QiskitVQE, ScipyVQE, VQE_for_EvolvedState, VQE_for_VacuumPrep, VQE_v2, older_code notebooks, plus .ipynb_checkpoints). Nothing was executed.
  - Circuit and Hamiltonian definitions, read as text:
    - SetUp: Hkin = Σ_i [(√2/2) P0_i X_{i+1} P0_{i+2} + (1/(2√2)) P1_i X_{i+1} P1_{i+2}] (periodic, mod nq); Hm = m Σ (P0 P1 + P1 P0); He = (3g²/8) Σ P1; g = 2, m = 1, nQ = 20. This matches Eq. (2).
    - ConcurrentVQE: PYP(angle1, angle2) applies expm(−i·angle·P Y P) layers, first with targets on even qubits (controls odd), then targets on odd qubits. The cost is 1 − (vacuum fidelity + Σ_p meson fidelities), unnormalized, with p = 2π(k+1)/nQ − π. The optimized angles are negative because of the e^{−i·angle} convention (6/8/10/12/14 qubits): θ1 = −0.18010458, −0.17939733, −0.17898116, −0.17871452, −0.17853036 and θ2 = −0.10601949, −0.10569892, −0.10476864, −0.10364305, −0.10245756.
    - These student values do not match the paper's figures (they differ by about 5e-5 in θ1 and up to about 5e-3 in θ2). Different cost-function variants are noted in the code.
    - QCsim:
      - `activate(nl)`: X on nl central qubits.
      - `true_vac(angles)`: U(θ) built from S†·H basis change, Rz((a0 ± a1)/2) and CNOTs, with the Fig. 12-style cancellations. Its first block targets odd qubits.
      - `exp_hkin_even/odd(t)`: the same Fig. 12 pattern with angles (1/√2, 1/(2√2))·t.
      - `exp_hm`: CX-Rz(−m t)-CX on all bonds.
      - `exp_he`: Rz(−3 t g²/8) on every qubit.
      - `trotter_step(dt)`: K_odd(dt/2), K_even(dt/2), H_m, H_E, K_even(dt/2), K_odd(dt/2).
      - `inv_vac`: U(θ)^{−1}.
      - The notebook uses Δt = 0.7, angles [0.1781, 0.10] read off "Anthony's plot", Sampler twirling with 40 randomizations × 1000 shots, XY4 DD, and a test on the simulator/ibm_kyoto.
    - It contains no ibm_torino runs and no ODR. Treat it as context, not as the paper's code.

## 16. Auditor cross-checks (my own computations; not claims of the paper)

Scripts are in `<R>/B_scripts`, pure Python 3, run with `-I`. Nothing from the web was executed.

1. **Hamiltonian and ansatz conventions** (`check_overlap.py`). I built Eq. (2) on a ring of 2L qubits, the ansatz Eq. (3) and the objective Eq. (7), with exact eigenstates. At the digitized optimal angles, O(L = 2) = 0.998740255 (figure 0.998740422) and O(L = 3) = 0.999002811 (figure 0.999002991), agreement to about 2e-7.
   - This holds only with the e^{+iθ…} sign and the mapping plotted θ1 → P0 Y P0, θ2 → P1 Y P1.
   - The swapped mapping gives O = 0.9909 / 0.9788. The opposite sign gives 0.74 / 0.60.
   - The order of the even and odd layers does not affect O.
2. **Boundary conditions of Figs. 3-4** (`check_vacuum_obs.py`, `check_vacuum_obc.py`). Vacuum ⟨H_E⟩/(2L) and ⟨#walls⟩/(2L) for the qubit model on 4 physical sites:
   - OBC with 2L−1 = 7 link qubits (outer links unexcited, walls counted on all 8 sites) reproduces the plotted points to 6 digits at all five test points: (g, m) = (2, 1), (1, 1), (1.5, 0.5), (2, 0.1), (1, 2). For example, 0.040752 / 0.054330 at (2, 1).
   - An 8-qubit PBC ring does not (it gives 0.045416 at (2, 1)).
3. **Meaning of Fig. 13** (`check_overlap.py` spectra). With 1-link momentum p₁:
   - N = 6: meson energy above the vacuum at p₁ = π is 2.97213809 + 0.77284178 = 3.74498, matching E(0) = 3.74498.
   - N = 4: p₁ = π/2 gives 3.5 + 0.51526 = 4.01526, matching E(±π) = 4.01508.
   - So E(p) = E_meson − E_vac, with physical momentum p = 2p₁ mod 2π. The plotted lower band has its minimum at p₁ = π.
4. **Table "Classical Simulation" column, 12 sites** (`check_L12*.py`). A noiseless statevector of X_{6,7,8}, then U(θ), then n second-order Trotter steps (Δt = 0.5, Eq. (11) ordering), then U†(θ), minus the same circuit with no string:
   - With the L = 6 optimum angles it matches Tables I-XIII with RMS 0.0021 and max deviation 0.007 over all 156 entries.
   - Alternatives fit worse: asymptotic angles RMS 0.011, fit at L = 52 0.010, L = 10 optimum 0.0028, L = 3 optimum 0.0031.
   - Exact (non-Trotter) evolution deviates by up to 0.035.
   - So the classical column is the Trotterized circuit. The small asymmetries in it (x = 5 vs 8 at t = 1: 0.9861 vs 0.9821) are impossible for this reflection-symmetric circuit, which suggests sampling noise in the paper's classical simulation.
   - Side finding: under the Δt = 0.5 Trotter circuit the vacuum is not stationary in the U†-rotated frame (Σ walls/2 ≈ 0.08-0.10 at t = 0.5-1 on 12 qubits). Vacuum subtraction removes this.
5. **Angles used for the 104-site run** (`check_interior.py`). The interior of the 41-link string, with the light cone inside the string, is equivalent to a fully excited ring; this is converged for N ≥ 10 to 1e-4.
   - Table interior means (x = 32-66; classical column; standard deviation 0.004-0.008, again a sign of sampling noise):

     | t | Table mean (even x / odd x) | Fit at L = 52 (θ2 = 0.080639) | Asymptote (θ2 = 0.078667) | L = 10 optimum |
     |---|---|---|---|---|
     | 1 | 0.2348 / 0.2341 | 0.2333 | 0.2328 | 0.2369 |
     | 2 | 0.6409 / 0.6414 | 0.6406 | 0.6389 | 0.6548 |
     | 3 | 0.7072 / 0.7080 | 0.7075 | 0.7048 | 0.7314 |
     | 4 | 0.3801 / 0.3817 | 0.3787 | 0.3762 | 0.4028 |
     | 5 | 0.1260 / 0.1277 | 0.1266 | 0.1251 | 0.1426 |

   - So the run most likely used the exponential fit evaluated at L = 52 (θ1 ≈ 0.178134, θ2 ≈ 0.08064). The preference over the asymptote is about 2-3 standard errors, so this is a moderate-confidence inference.
6. **Classical Figs. 9-11 are exact time evolution** (`check_fig10.py`, `check_fig9.py`). On a 12-qubit ring, exact (Taylor) evolution with the L = 10 angles, observables after U†(θ), and vacuum subtraction reproduces:
   - Fig. 10's ⟨Ô⟩ at t = 0.5, 1, …, 3: 1.04180, 1.15505, 1.30888, 1.46495, 1.58449, 1.63933. All match.
   - Fig. 9's Σ P1 and Σ walls/2 at t = 0.5-1.5 to 8 digits (for example 1.00011096 and 1.00015963).
   - Trotterized Δt = 0.5 evolution gives visibly different values (for example 1.111 at t = 1 vs 1.155 exact).
   - So the 20-site classical figures use exact evolution, vacuum subtraction and θ(L = 10) (not stated in the paper). The Trotter error of Δt = 0.5 on ⟨Ô⟩ is about 0.04 at early times.
7. **CNOT bookkeeping**: the formula in section 8 reproduces 428, 204, 172 and 8944 exactly.

## 17. Inconsistencies and typos noticed

- Parameter naming: θ0/θ1 in Eq. (3), but θ1/θ2 in the text and Figs. 6-7.
- The Fig. 5 caption says the fit is orange; it is purple.
- The Fig. 12 caption exponent is missing parentheses.
- Fig. 14 bottom: axis label and caption have no 1/2, but the plotted values are halved. The Fig. 16 label has the 1/2.
- Fig. 9: the text says the domain-wall sum fluctuates around 2, while the figure plots sum/2 around 1. The caption has "and and".
- Eq. (A8) has no Σ_l. Eq. (A9) writes |ψ⟩_T, and the sentence introducing it is garbled.
- "m" is reused for the meson mass in Sec. IV.A.
- The acknowledgements say "the authors" although there is a single author.
- Heatmap time axes do not align with the physical times of their rows (sections 13 and 14).
- The Fig. 3/4 point series includes m = 2.1, beyond the axis range.
- Hardware "0.0/−0.0" pattern in the tables (section 10).
- The boundary conditions for Figs. 1-4 and 8-11 are not stated.

## 18. Unresolved

- The published PRD text could not be read (APS Cloudflare block). Differences from arXiv v2, including the reference count of 98 vs 115, any Data Availability statement and any erratum, are unknown.
- The exact θ values used on hardware are not stated. My inferences: L = 6 optimum for 12 qubits; fit at L = 52 (θ2 ≈ 0.0806) for 104 qubits.
- The ODR rescaling formula and the operator it is applied to (projector vs ZZ Pauli) are not given. Also not stated: whether the vacuum circuits had their own ODR reference circuits, and how the bootstrap was done (resampled units, number of resamples).
- Shots and twirls for the 104-qubit run and for the mitigation and vacuum circuits are not explicitly stated (80 × 8000 is stated for the 12-qubit run).
- Not given: the physical qubits used for the 12-qubit run; whether layout randomization applied to the 104 run; run dates; calibration data; Qiskit or Runtime versions and primitive (Sampler or Estimator); transpiled depths and native CZ counts.
- The method for the 104-site classical simulation (MPS, light-cone exact, or another) is not stated. Its values show about 0.005 scatter consistent with sampling.
- Boundary conditions for Figs. 1-2 and 8-11 are not stated (inferred as described above).
- The origin of the exactly-0.0 hardware entries is unexplained.
- Whether the quoted CNOT depths include U(θ) and U†(θ): inferred yes from the 16n + 12 formula; the paper is not explicit.
- How c ≈ 0.521 was extracted (single smallest momentum or a fit) is not stated. The smallest momentum gives 0.52135.
- The functional form of the "exponential fit" is not stated. The plotted curves are a + b·e^{−cL}.
- Which eigenstate counts as |ψ_p⟩ (the single-meson state) in each momentum sector is not spelled out. I used the lowest non-vacuum state with weight in that sector, which reproduces Fig. 5.
- No public code or data repository for the paper itself was found.

---

# Appendix T: Full table contents (App. B of arXiv v2)

These are reproduced exactly from the TeX source. Format: x | Classical Simulation | ibm_torino.

## TABLE I: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 1.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0001 | 0.004 ± 0.004 |
| 1 | -0.0004 | 0.014 ± 0.004 |
| 2 | -0.0017 | 0.011 ± 0.005 |
| 3 | -0.0059 | 0.002 ± 0.005 |
| 4 | -0.0096 | -0.007 ± 0.005 |
| 5 | 0.9861 | 0.98 ± 0.004 |
| 6 | 0.1358 | 0.124 ± 0.005 |
| 7 | 0.1347 | 0.121 ± 0.006 |
| 8 | 0.9821 | 0.976 ± 0.004 |
| 9 | -0.0085 | -0.016 ± 0.004 |
| 10 | 0.0004 | -0.01 ± 0.005 |
| 11 | 0.0011 | -0.003 ± 0.004 |

## TABLE II: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 2.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0001 | 0.001 ± 0.006 |
| 1 | -0.0003 | -0.008 ± 0.004 |
| 2 | 0.0003 | -0.003 ± 0.003 |
| 3 | -0.002 | 0.007 ± 0.006 |
| 4 | -0.0027 | -0.013 ± 0.006 |
| 5 | 0.9865 | 0.975 ± 0.006 |
| 6 | 0.439 | 0.456 ± 0.009 |
| 7 | 0.4398 | 0.439 ± 0.007 |
| 8 | 0.9881 | 0.96 ± 0.004 |
| 9 | -0.0033 | -0.008 ± 0.005 |
| 10 | -0.0023 | 0.014 ± 0.005 |
| 11 | 0.0016 | 0.01 ± 0.005 |

## TABLE III: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 3.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0001 | 0.001 ± 0.004 |
| 1 | -0.0001 | -0.0 ± 0.006 |
| 2 | 0.0005 | -0.001 ± 0.005 |
| 3 | 0.0009 | -0.0 ± 0.006 |
| 4 | 0.0166 | -0.0 ± 0.008 |
| 5 | 0.9984 | 0.986 ± 0.006 |
| 6 | 0.6597 | 0.669 ± 0.012 |
| 7 | 0.6598 | 0.663 ± 0.007 |
| 8 | 0.9981 | 0.959 ± 0.008 |
| 9 | 0.0169 | 0.0 ± 0.005 |
| 10 | 0.0009 | 0.0 ± 0.004 |
| 11 | 0.0 | 0.001 ± 0.005 |

## TABLE IV: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 4.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0026 | -0.001 ± 0.008 |
| 1 | -0.0015 | -0.004 ± 0.01 |
| 2 | -0.0005 | 0.0 ± 0.009 |
| 3 | -0.0019 | -0.0 ± 0.01 |
| 4 | 0.0226 | -0.0 ± 0.011 |
| 5 | 0.9782 | 0.954 ± 0.009 |
| 6 | 0.5672 | 0.596 ± 0.013 |
| 7 | 0.5683 | 0.614 ± 0.01 |
| 8 | 0.9782 | 0.948 ± 0.016 |
| 9 | 0.019 | -0.022 ± 0.009 |
| 10 | -0.0029 | 0.007 ± 0.012 |
| 11 | -0.0001 | 0.002 ± 0.009 |

## TABLE V: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 5.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0003 | -0.002 ± 0.011 |
| 1 | 0.0019 | -0.0 ± 0.009 |
| 2 | -0.0002 | -0.0 ± 0.009 |
| 3 | 0.0007 | -0.0 ± 0.009 |
| 4 | 0.046 | -0.0 ± 0.014 |
| 5 | 0.9886 | 0.951 ± 0.008 |
| 6 | 0.3149 | 0.383 ± 0.009 |
| 7 | 0.3069 | 0.393 ± 0.01 |
| 8 | 0.9866 | 0.936 ± 0.009 |
| 9 | 0.0522 | -0.001 ± 0.01 |
| 10 | 0.0026 | 0.001 ± 0.011 |
| 11 | -0.0007 | -0.0 ± 0.011 |

## TABLE VI: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 6.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0004 | -0.0 ± 0.01 |
| 1 | 0.0003 | 0.0 ± 0.014 |
| 2 | 0.0003 | -0.003 ± 0.013 |
| 3 | 0.0051 | 0.0 ± 0.016 |
| 4 | 0.0641 | 0.001 ± 0.013 |
| 5 | 0.9875 | 0.922 ± 0.009 |
| 6 | 0.1018 | 0.216 ± 0.012 |
| 7 | 0.0983 | 0.197 ± 0.015 |
| 8 | 0.986 | 0.931 ± 0.019 |
| 9 | 0.0677 | -0.0 ± 0.012 |
| 10 | 0.007 | -0.0 ± 0.015 |
| 11 | 0.0007 | -0.0 ± 0.008 |

## TABLE VII: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 7.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0029 | -0.001 ± 0.012 |
| 1 | 0.0 | 0.0 ± 0.014 |
| 2 | 0.0038 | -0.0 ± 0.018 |
| 3 | 0.0107 | 0.001 ± 0.015 |
| 4 | 0.0584 | 0.0 ± 0.018 |
| 5 | 0.9611 | 0.947 ± 0.012 |
| 6 | 0.0721 | 0.295 ± 0.015 |
| 7 | 0.0718 | 0.315 ± 0.011 |
| 8 | 0.9617 | 0.94 ± 0.018 |
| 9 | 0.0607 | -0.0 ± 0.014 |
| 10 | 0.0059 | 0.0 ± 0.019 |
| 11 | 0.0005 | -0.0 ± 0.017 |

## TABLE VIII: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 8.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0008 | 0.0 ± 0.017 |
| 1 | -0.0003 | -0.0 ± 0.018 |
| 2 | 0.0014 | 0.0 ± 0.024 |
| 3 | 0.0148 | 0.001 ± 0.02 |
| 4 | 0.0772 | -0.007 ± 0.015 |
| 5 | 0.9674 | 0.938 ± 0.016 |
| 6 | 0.2567 | 0.474 ± 0.019 |
| 7 | 0.257 | 0.474 ± 0.02 |
| 8 | 0.967 | 0.897 ± 0.016 |
| 9 | 0.075 | 0.0 ± 0.021 |
| 10 | 0.012 | 0.0 ± 0.017 |
| 11 | -0.0004 | 0.0 ± 0.019 |

## TABLE IX: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 9.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0008 | 0.036 ± 0.162 |
| 1 | 0.0004 | 0.005 ± 0.031 |
| 2 | 0.0021 | 0.001 ± 0.146 |
| 3 | 0.0189 | 0.0 ± 0.047 |
| 4 | 0.0927 | -0.005 ± 0.04 |
| 5 | 0.9569 | 0.806 ± 0.027 |
| 6 | 0.4175 | 0.632 ± 0.047 |
| 7 | 0.4173 | 0.578 ± 0.035 |
| 8 | 0.9553 | 0.886 ± 0.055 |
| 9 | 0.0934 | -0.0 ± 0.118 |
| 10 | 0.0216 | 0.016 ± 0.139 |
| 11 | 0.0031 | -0.079 ± 0.07 |

## TABLE X: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 10.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0022 | 0.019 ± 0.24 |
| 1 | 0.0047 | -0.027 ± 0.099 |
| 2 | 0.0037 | -0.009 ± 0.156 |
| 3 | 0.0226 | 0.06 ± 0.137 |
| 4 | 0.1016 | 0.11 ± 0.024 |
| 5 | 0.9353 | 0.754 ± 0.042 |
| 6 | 0.4249 | 0.536 ± 0.113 |
| 7 | 0.4242 | 0.422 ± 0.08 |
| 8 | 0.9341 | 0.501 ± 0.287 |
| 9 | 0.1 | 0.008 ± 0.091 |
| 10 | 0.0215 | 0.129 ± 0.267 |
| 11 | 0.0012 | 0.009 ± 0.37 |

## TABLE XI: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 11.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0008 | -0.161 ± 0.141 |
| 1 | -0.0004 | 0.073 ± 0.119 |
| 2 | 0.004 | 0.017 ± 0.129 |
| 3 | 0.0375 | 0.0 ± 0.219 |
| 4 | 0.1421 | 0.016 ± 0.101 |
| 5 | 0.939 | 0.893 ± 0.178 |
| 6 | 0.3249 | 0.494 ± 0.042 |
| 7 | 0.3256 | 0.284 ± 0.286 |
| 8 | 0.9379 | 0.584 ± 0.075 |
| 9 | 0.1387 | -0.001 ± 0.041 |
| 10 | 0.036 | 0.009 ± 0.365 |
| 11 | 0.0037 | -0.097 ± 0.05 |

## TABLE XII: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 12.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0018 | -0.108 ± 0.034 |
| 1 | 0.0018 | 0.005 ± 0.023 |
| 2 | 0.0068 | 0.0 ± 0.038 |
| 3 | 0.0444 | 0.001 ± 0.019 |
| 4 | 0.1437 | 0.006 ± 0.025 |
| 5 | 0.914 | 0.758 ± 0.018 |
| 6 | 0.1838 | 0.499 ± 0.037 |
| 7 | 0.1841 | 0.499 ± 0.022 |
| 8 | 0.9198 | 0.792 ± 0.033 |
| 9 | 0.1469 | 0.0 ± 0.028 |
| 10 | 0.0426 | 0.004 ± 0.045 |
| 11 | 0.0073 | -0.022 ± 0.035 |

## TABLE XIII: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 13.0, as in Fig. 14 (12 staggered sites). 12 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0007 | -0.021 ± 0.046 |
| 1 | -0.0015 | -0.0 ± 0.04 |
| 2 | 0.0094 | -0.002 ± 0.038 |
| 3 | 0.0558 | 0.011 ± 0.033 |
| 4 | 0.1479 | 0.004 ± 0.025 |
| 5 | 0.8858 | 0.859 ± 0.032 |
| 6 | 0.1364 | 0.47 ± 0.039 |
| 7 | 0.1387 | 0.583 ± 0.028 |
| 8 | 0.8898 | 0.817 ± 0.036 |
| 9 | 0.1488 | 0.002 ± 0.053 |
| 10 | 0.0564 | -0.0 ± 0.026 |
| 11 | 0.0116 | 0.062 ± 0.032 |

## TABLE XIV: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 1.0, as in Fig. 16 (104 staggered sites). 104 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0007 | 0.048 ± 0.007 |
| 1 | 0.0016 | -0.007 ± 0.01 |
| 2 | 0.0006 | -0.017 ± 0.006 |
| 3 | -0.001 | -0.009 ± 0.008 |
| 4 | 0.0013 | 0.011 ± 0.008 |
| 5 | 0.0029 | 0.009 ± 0.003 |
| 6 | 0.0004 | 0.001 ± 0.01 |
| 7 | -0.0007 | -0.062 ± 0.04 |
| 8 | 0.0001 | -0.054 ± 0.004 |
| 9 | -0.0002 | 0.065 ± 0.061 |
| 10 | -0.001 | 0.094 ± 0.008 |
| 11 | -0.0029 | 0.005 ± 0.005 |
| 12 | -0.0033 | 0.006 ± 0.006 |
| 13 | -0.0007 | 0.012 ± 0.005 |
| 14 | -0.0028 | -0.0 ± 0.004 |
| 15 | -0.0036 | 0.012 ± 0.006 |
| 16 | -0.0002 | 0.001 ± 0.008 |
| 17 | 0.001 | 0.001 ± 0.007 |
| 18 | 0.0014 | 0.001 ± 0.006 |
| 19 | 0.0018 | 0.006 ± 0.004 |
| 20 | 0.0004 | -0.01 ± 0.006 |
| 21 | -0.0007 | -0.012 ± 0.005 |
| 22 | -0.0012 | 0.008 ± 0.004 |
| 23 | -0.003 | -0.006 ± 0.007 |
| 24 | -0.0016 | -0.014 ± 0.007 |
| 25 | 0.0005 | -0.055 ± 0.058 |
| 26 | 0.0008 | -0.049 ± 0.006 |
| 27 | -0.003 | -0.062 ± 0.052 |
| 28 | -0.0106 | -0.072 ± 0.007 |
| 29 | 0.9832 | 0.97 ± 0.01 |
| 30 | 0.1198 | 0.112 ± 0.015 |
| 31 | 0.2491 | 0.167 ± 0.06 |
| 32 | 0.2366 | -0.013 ± 0.053 |
| 33 | 0.2324 | 0.036 ± 0.066 |
| 34 | 0.232 | 0.131 ± 0.013 |
| 35 | 0.2273 | 0.186 ± 0.009 |
| 36 | 0.23 | 0.174 ± 0.04 |
| 37 | 0.2332 | 0.168 ± 0.011 |
| 38 | 0.2331 | 0.256 ± 0.056 |
| 39 | 0.236 | 0.252 ± 0.012 |
| 40 | 0.2358 | 0.213 ± 0.015 |
| 41 | 0.2309 | 0.233 ± 0.032 |
| 42 | 0.2277 | 0.237 ± 0.048 |
| 43 | 0.226 | 0.326 ± 0.072 |
| 44 | 0.2356 | 0.276 ± 0.009 |
| 45 | 0.2388 | 0.194 ± 0.041 |
| 46 | 0.2349 | 0.191 ± 0.013 |
| 47 | 0.2369 | 0.247 ± 0.065 |
| 48 | 0.2351 | 0.222 ± 0.011 |
| 49 | 0.2374 | 0.223 ± 0.07 |
| 50 | 0.235 | 0.213 ± 0.036 |
| 51 | 0.2357 | 0.232 ± 0.043 |
| 52 | 0.2363 | 0.235 ± 0.034 |
| 53 | 0.2379 | 0.16 ± 0.013 |
| 54 | 0.2444 | 0.208 ± 0.041 |
| 55 | 0.2349 | 0.206 ± 0.01 |
| 56 | 0.2295 | 0.196 ± 0.058 |
| 57 | 0.2285 | 0.19 ± 0.011 |
| 58 | 0.2298 | 0.209 ± 0.009 |
| 59 | 0.2414 | 0.235 ± 0.012 |
| 60 | 0.242 | 0.285 ± 0.045 |
| 61 | 0.2342 | 0.295 ± 0.01 |
| 62 | 0.2342 | 0.212 ± 0.009 |
| 63 | 0.234 | 0.193 ± 0.018 |
| 64 | 0.2334 | 0.241 ± 0.014 |
| 65 | 0.2347 | 0.244 ± 0.009 |
| 66 | 0.2404 | 0.259 ± 0.011 |
| 67 | 0.2367 | 0.265 ± 0.009 |
| 68 | 0.2415 | 0.189 ± 0.035 |
| 69 | 0.1207 | 0.064 ± 0.005 |
| 70 | 0.9837 | 0.994 ± 0.006 |
| 71 | -0.0074 | -0.004 ± 0.004 |
| 72 | -0.0036 | -0.011 ± 0.007 |
| 73 | -0.0009 | 0.006 ± 0.034 |
| 74 | -0.0001 | -0.0 ± 0.046 |
| 75 | -0.0015 | -0.036 ± 0.004 |
| 76 | -0.0001 | 0.004 ± 0.004 |
| 77 | -0.0004 | 0.003 ± 0.009 |
| 78 | 0.0008 | 0.003 ± 0.004 |
| 79 | 0.0006 | -0.028 ± 0.005 |
| 80 | 0.0012 | 0.002 ± 0.01 |
| 81 | 0.0029 | -0.001 ± 0.005 |
| 82 | -0.0001 | -0.002 ± 0.007 |
| 83 | -0.0007 | -0.054 ± 0.047 |
| 84 | 0.0017 | -0.064 ± 0.005 |
| 85 | 0.001 | 0.042 ± 0.054 |
| 86 | -0.0002 | 0.065 ± 0.008 |
| 87 | -0.0005 | 0.025 ± 0.05 |
| 88 | -0.0007 | 0.019 ± 0.006 |
| 89 | -0.0014 | -0.057 ± 0.05 |
| 90 | -0.0002 | -0.061 ± 0.006 |
| 91 | 0.0008 | 0.009 ± 0.011 |
| 92 | -0.0001 | 0.037 ± 0.05 |
| 93 | -0.0022 | 0.133 ± 0.068 |
| 94 | -0.0019 | 0.094 ± 0.004 |
| 95 | 0.0003 | -0.0 ± 0.006 |
| 96 | 0.0 | 0.003 ± 0.06 |
| 97 | 0.0019 | -0.003 ± 0.012 |
| 98 | 0.0025 | 0.054 ± 0.047 |
| 99 | -0.0022 | 0.058 ± 0.008 |
| 100 | -0.003 | -0.013 ± 0.061 |
| 101 | 0.0 | -0.009 ± 0.006 |
| 102 | -0.0019 | -0.021 ± 0.04 |
| 103 | -0.0021 | 0.002 ± 0.05 |

## TABLE XV: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 2.0, as in Fig. 16 (104 staggered sites). 104 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0013 | -0.003 ± 0.007 |
| 1 | 0.0002 | 0.022 ± 0.016 |
| 2 | 0.0004 | 0.018 ± 0.01 |
| 3 | -0.0001 | -0.016 ± 0.01 |
| 4 | 0.0001 | -0.035 ± 0.031 |
| 5 | 0.0003 | -0.055 ± 0.051 |
| 6 | 0.0029 | 0.002 ± 0.01 |
| 7 | 0.0026 | 0.018 ± 0.014 |
| 8 | 0.0011 | -0.044 ± 0.013 |
| 9 | -0.0008 | 0.01 ± 0.015 |
| 10 | -0.0015 | -0.015 ± 0.024 |
| 11 | -0.0013 | -0.005 ± 0.015 |
| 12 | -0.0026 | 0.05 ± 0.066 |
| 13 | -0.0011 | 0.047 ± 0.017 |
| 14 | 0.0013 | -0.015 ± 0.061 |
| 15 | -0.0003 | -0.004 ± 0.013 |
| 16 | -0.0005 | 0.015 ± 0.01 |
| 17 | 0.0009 | 0.004 ± 0.009 |
| 18 | 0.0017 | -0.024 ± 0.009 |
| 19 | 0.0015 | -0.021 ± 0.006 |
| 20 | 0.0009 | -0.04 ± 0.013 |
| 21 | 0.0011 | -0.053 ± 0.052 |
| 22 | 0.0005 | -0.018 ± 0.009 |
| 23 | 0.0004 | 0.008 ± 0.028 |
| 24 | -0.0003 | -0.011 ± 0.051 |
| 25 | 0.001 | -0.028 ± 0.017 |
| 26 | 0.0007 | 0.072 ± 0.04 |
| 27 | -0.0011 | 0.062 ± 0.01 |
| 28 | -0.0026 | -0.001 ± 0.009 |
| 29 | 0.9857 | 0.98 ± 0.008 |
| 30 | 0.3587 | 0.377 ± 0.011 |
| 31 | 0.6821 | 0.662 ± 0.02 |
| 32 | 0.6297 | 0.653 ± 0.061 |
| 33 | 0.634 | 0.687 ± 0.062 |
| 34 | 0.644 | 0.616 ± 0.074 |
| 35 | 0.6415 | 0.525 ± 0.048 |
| 36 | 0.6405 | 0.53 ± 0.02 |
| 37 | 0.6445 | 0.633 ± 0.024 |
| 38 | 0.6347 | 0.668 ± 0.014 |
| 39 | 0.6418 | 0.629 ± 0.015 |
| 40 | 0.6421 | 0.649 ± 0.016 |
| 41 | 0.6402 | 0.682 ± 0.014 |
| 42 | 0.6396 | 0.648 ± 0.008 |
| 43 | 0.6423 | 0.573 ± 0.022 |
| 44 | 0.6467 | 0.504 ± 0.083 |
| 45 | 0.6449 | 0.484 ± 0.025 |
| 46 | 0.6388 | 0.754 ± 0.049 |
| 47 | 0.6336 | 0.818 ± 0.022 |
| 48 | 0.6401 | 0.638 ± 0.022 |
| 49 | 0.6374 | 0.614 ± 0.039 |
| 50 | 0.64 | 0.663 ± 0.022 |
| 51 | 0.6445 | 0.593 ± 0.015 |
| 52 | 0.638 | 0.66 ± 0.045 |
| 53 | 0.6432 | 0.638 ± 0.024 |
| 54 | 0.6466 | 0.63 ± 0.069 |
| 55 | 0.643 | 0.629 ± 0.022 |
| 56 | 0.6431 | 0.638 ± 0.042 |
| 57 | 0.6425 | 0.638 ± 0.013 |
| 58 | 0.6431 | 0.666 ± 0.022 |
| 59 | 0.6369 | 0.702 ± 0.024 |
| 60 | 0.6423 | 0.679 ± 0.022 |
| 61 | 0.6414 | 0.654 ± 0.019 |
| 62 | 0.6406 | 0.624 ± 0.014 |
| 63 | 0.6444 | 0.631 ± 0.011 |
| 64 | 0.6456 | 0.611 ± 0.015 |
| 65 | 0.648 | 0.633 ± 0.041 |
| 66 | 0.6413 | 0.692 ± 0.057 |
| 67 | 0.6327 | 0.71 ± 0.073 |
| 68 | 0.6828 | 0.801 ± 0.063 |
| 69 | 0.3604 | 0.282 ± 0.03 |
| 70 | 0.9874 | 0.902 ± 0.024 |
| 71 | -0.0003 | 0.026 ± 0.009 |
| 72 | 0.0007 | 0.005 ± 0.01 |
| 73 | -0.0019 | 0.003 ± 0.01 |
| 74 | -0.0027 | -0.009 ± 0.008 |
| 75 | -0.0012 | -0.02 ± 0.01 |
| 76 | -0.001 | -0.021 ± 0.01 |
| 77 | -0.0011 | -0.005 ± 0.072 |
| 78 | -0.0003 | 0.014 ± 0.011 |
| 79 | 0.0016 | -0.053 ± 0.056 |
| 80 | 0.002 | -0.079 ± 0.011 |
| 81 | 0.0005 | -0.016 ± 0.006 |
| 82 | 0.0009 | 0.006 ± 0.007 |
| 83 | 0.0019 | -0.005 ± 0.012 |
| 84 | 0.0001 | 0.005 ± 0.01 |
| 85 | -0.0002 | -0.017 ± 0.068 |
| 86 | -0.0001 | -0.018 ± 0.054 |
| 87 | -0.0018 | 0.098 ± 0.025 |
| 88 | 0.0016 | 0.042 ± 0.076 |
| 89 | 0.0013 | 0.04 ± 0.013 |
| 90 | -0.0034 | -0.008 ± 0.005 |
| 91 | -0.0025 | -0.014 ± 0.013 |
| 92 | -0.0004 | -0.008 ± 0.011 |
| 93 | -0.0016 | -0.004 ± 0.011 |
| 94 | -0.0026 | 0.068 ± 0.1 |
| 95 | -0.002 | 0.077 ± 0.012 |
| 96 | -0.0004 | 0.066 ± 0.043 |
| 97 | -0.0005 | 0.03 ± 0.019 |
| 98 | -0.0004 | -0.034 ± 0.008 |
| 99 | -0.0001 | -0.005 ± 0.013 |
| 100 | 0.0002 | -0.013 ± 0.016 |
| 101 | -0.0011 | 0.009 ± 0.016 |
| 102 | -0.0024 | 0.024 ± 0.011 |
| 103 | -0.001 | -0.001 ± 0.009 |

## TABLE XVI: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 3.0, as in Fig. 16 (104 staggered sites). 104 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0013 | 0.0 ± 0.025 |
| 1 | 0.0004 | 0.001 ± 0.017 |
| 2 | 0.0002 | 0.059 ± 0.064 |
| 3 | 0.0005 | 0.057 ± 0.021 |
| 4 | 0.0003 | 0.001 ± 0.01 |
| 5 | -0.0001 | -0.013 ± 0.072 |
| 6 | -0.0002 | -0.04 ± 0.051 |
| 7 | 0.0 | 0.03 ± 0.034 |
| 8 | 0.0003 | 0.001 ± 0.057 |
| 9 | 0.0 | -0.022 ± 0.049 |
| 10 | 0.0001 | -0.01 ± 0.016 |
| 11 | 0.0004 | -0.018 ± 0.021 |
| 12 | 0.0005 | 0.007 ± 0.009 |
| 13 | 0.0006 | 0.002 ± 0.017 |
| 14 | 0.0003 | 0.024 ± 0.051 |
| 15 | 0.0004 | 0.004 ± 0.029 |
| 16 | 0.0001 | -0.003 ± 0.042 |
| 17 | 0.0 | 0.028 ± 0.009 |
| 18 | 0.0 | -0.0 ± 0.013 |
| 19 | -0.0003 | 0.001 ± 0.01 |
| 20 | 0.0002 | -0.008 ± 0.012 |
| 21 | -0.0001 | 0.018 ± 0.049 |
| 22 | -0.0001 | 0.037 ± 0.017 |
| 23 | -0.0003 | -0.021 ± 0.05 |
| 24 | -0.0003 | -0.028 ± 0.014 |
| 25 | 0.0006 | 0.002 ± 0.01 |
| 26 | 0.0008 | 0.0 ± 0.003 |
| 27 | 0.0007 | -0.015 ± 0.042 |
| 28 | 0.0148 | -0.032 ± 0.011 |
| 29 | 0.9991 | 0.923 ± 0.011 |
| 30 | 0.4492 | 0.485 ± 0.019 |
| 31 | 0.8023 | 0.878 ± 0.024 |
| 32 | 0.6948 | 0.788 ± 0.014 |
| 33 | 0.7111 | 0.798 ± 0.017 |
| 34 | 0.71 | 0.735 ± 0.05 |
| 35 | 0.7116 | 0.807 ± 0.033 |
| 36 | 0.7058 | 0.778 ± 0.085 |
| 37 | 0.7096 | 0.696 ± 0.018 |
| 38 | 0.7104 | 0.723 ± 0.021 |
| 39 | 0.7066 | 0.747 ± 0.019 |
| 40 | 0.7142 | 0.753 ± 0.015 |
| 41 | 0.7076 | 0.735 ± 0.019 |
| 42 | 0.7122 | 0.762 ± 0.052 |
| 43 | 0.7155 | 0.674 ± 0.025 |
| 44 | 0.7087 | 0.759 ± 0.06 |
| 45 | 0.7075 | 0.791 ± 0.022 |
| 46 | 0.7136 | 0.702 ± 0.023 |
| 47 | 0.719 | 0.741 ± 0.028 |
| 48 | 0.7136 | 0.667 ± 0.085 |
| 49 | 0.7116 | 0.641 ± 0.06 |
| 50 | 0.705 | 0.608 ± 0.026 |
| 51 | 0.7089 | 0.65 ± 0.048 |
| 52 | 0.7096 | 0.674 ± 0.026 |
| 53 | 0.7009 | 0.703 ± 0.069 |
| 54 | 0.7056 | 0.724 ± 0.03 |
| 55 | 0.6979 | 0.71 ± 0.044 |
| 56 | 0.6934 | 0.608 ± 0.016 |
| 57 | 0.7038 | 0.731 ± 0.02 |
| 58 | 0.7046 | 0.788 ± 0.037 |
| 59 | 0.7033 | 0.719 ± 0.02 |
| 60 | 0.711 | 0.734 ± 0.016 |
| 61 | 0.7081 | 0.729 ± 0.016 |
| 62 | 0.7039 | 0.712 ± 0.048 |
| 63 | 0.6975 | 0.756 ± 0.021 |
| 64 | 0.6994 | 0.694 ± 0.023 |
| 65 | 0.7156 | 0.756 ± 0.078 |
| 66 | 0.714 | 0.736 ± 0.034 |
| 67 | 0.6869 | 0.801 ± 0.05 |
| 68 | 0.7941 | 0.931 ± 0.017 |
| 69 | 0.4501 | 0.523 ± 0.026 |
| 70 | 0.9984 | 0.92 ± 0.01 |
| 71 | 0.0128 | 0.0 ± 0.011 |
| 72 | 0.0013 | -0.009 ± 0.017 |
| 73 | 0.0003 | -0.046 ± 0.013 |
| 74 | 0.0 | 0.02 ± 0.034 |
| 75 | 0.0004 | 0.027 ± 0.016 |
| 76 | 0.0007 | 0.049 ± 0.058 |
| 77 | -0.0004 | 0.078 ± 0.017 |
| 78 | -0.0006 | -0.002 ± 0.025 |
| 79 | -0.0005 | -0.005 ± 0.011 |
| 80 | -0.0001 | 0.005 ± 0.028 |
| 81 | 0.0005 | 0.028 ± 0.011 |
| 82 | 0.0001 | 0.013 ± 0.018 |
| 83 | -0.0001 | -0.001 ± 0.016 |
| 84 | 0.0002 | -0.014 ± 0.015 |
| 85 | 0.0002 | 0.023 ± 0.06 |
| 86 | 0.0001 | 0.044 ± 0.008 |
| 87 | 0.0001 | -0.0 ± 0.013 |
| 88 | -0.0003 | -0.012 ± 0.008 |
| 89 | -0.0004 | -0.001 ± 0.017 |
| 90 | -0.0001 | -0.002 ± 0.017 |
| 91 | -0.0002 | 0.011 ± 0.024 |
| 92 | -0.0005 | -0.012 ± 0.018 |
| 93 | -0.0006 | -0.017 ± 0.01 |
| 94 | -0.0003 | 0.007 ± 0.021 |
| 95 | 0.0001 | 0.018 ± 0.023 |
| 96 | 0.0 | -0.008 ± 0.044 |
| 97 | -0.0002 | -0.102 ± 0.085 |
| 98 | 0.0001 | -0.066 ± 0.019 |
| 99 | -0.0004 | -0.026 ± 0.026 |
| 100 | -0.0005 | -0.024 ± 0.009 |
| 101 | -0.0001 | -0.004 ± 0.01 |
| 102 | -0.0002 | -0.015 ± 0.009 |
| 103 | 0.0009 | -0.011 ± 0.02 |

## TABLE XVII: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 4.0, as in Fig. 16 (104 staggered sites). 104 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0004 | 0.001 ± 0.014 |
| 1 | -0.0011 | -0.003 ± 0.013 |
| 2 | 0.0016 | -0.009 ± 0.013 |
| 3 | -0.0005 | 0.003 ± 0.018 |
| 4 | -0.0033 | -0.011 ± 0.02 |
| 5 | -0.0021 | -0.014 ± 0.019 |
| 6 | 0.001 | -0.002 ± 0.012 |
| 7 | 0.0 | -0.002 ± 0.014 |
| 8 | -0.0009 | 0.001 ± 0.008 |
| 9 | -0.0022 | 0.0 ± 0.017 |
| 10 | -0.0036 | -0.033 ± 0.015 |
| 11 | 0.0015 | -0.023 ± 0.011 |
| 12 | 0.0014 | 0.01 ± 0.012 |
| 13 | -0.0005 | 0.001 ± 0.011 |
| 14 | 0.0009 | -0.005 ± 0.012 |
| 15 | 0.0015 | -0.005 ± 0.014 |
| 16 | 0.0 | -0.003 ± 0.012 |
| 17 | 0.0 | -0.007 ± 0.016 |
| 18 | 0.0008 | 0.009 ± 0.013 |
| 19 | -0.0019 | -0.009 ± 0.017 |
| 20 | -0.005 | -0.015 ± 0.015 |
| 21 | -0.0035 | -0.012 ± 0.012 |
| 22 | 0.0004 | 0.009 ± 0.011 |
| 23 | -0.0015 | -0.005 ± 0.016 |
| 24 | -0.0017 | 0.007 ± 0.016 |
| 25 | -0.0004 | 0.01 ± 0.02 |
| 26 | -0.0037 | -0.001 ± 0.009 |
| 27 | -0.0042 | -0.017 ± 0.014 |
| 28 | 0.014 | -0.003 ± 0.014 |
| 29 | 0.9788 | 0.973 ± 0.013 |
| 30 | 0.2886 | 0.462 ± 0.016 |
| 31 | 0.4824 | 0.609 ± 0.014 |
| 32 | 0.3511 | 0.516 ± 0.012 |
| 33 | 0.3848 | 0.528 ± 0.014 |
| 34 | 0.3829 | 0.534 ± 0.014 |
| 35 | 0.3852 | 0.496 ± 0.016 |
| 36 | 0.3849 | 0.504 ± 0.017 |
| 37 | 0.3832 | 0.534 ± 0.014 |
| 38 | 0.3836 | 0.534 ± 0.011 |
| 39 | 0.3842 | 0.552 ± 0.017 |
| 40 | 0.3771 | 0.493 ± 0.018 |
| 41 | 0.3793 | 0.495 ± 0.013 |
| 42 | 0.3896 | 0.53 ± 0.015 |
| 43 | 0.3835 | 0.495 ± 0.018 |
| 44 | 0.3817 | 0.551 ± 0.018 |
| 45 | 0.3807 | 0.535 ± 0.013 |
| 46 | 0.3756 | 0.553 ± 0.016 |
| 47 | 0.3817 | 0.552 ± 0.014 |
| 48 | 0.377 | 0.543 ± 0.017 |
| 49 | 0.3744 | 0.537 ± 0.017 |
| 50 | 0.3808 | 0.534 ± 0.012 |
| 51 | 0.3841 | 0.537 ± 0.013 |
| 52 | 0.3888 | 0.544 ± 0.012 |
| 53 | 0.38 | 0.506 ± 0.012 |
| 54 | 0.3777 | 0.497 ± 0.018 |
| 55 | 0.3816 | 0.546 ± 0.016 |
| 56 | 0.3789 | 0.507 ± 0.016 |
| 57 | 0.3803 | 0.507 ± 0.014 |
| 58 | 0.3807 | 0.537 ± 0.014 |
| 59 | 0.3763 | 0.524 ± 0.011 |
| 60 | 0.3808 | 0.544 ± 0.014 |
| 61 | 0.3844 | 0.509 ± 0.014 |
| 62 | 0.3846 | 0.542 ± 0.015 |
| 63 | 0.3844 | 0.514 ± 0.016 |
| 64 | 0.3841 | 0.543 ± 0.013 |
| 65 | 0.3813 | 0.547 ± 0.016 |
| 66 | 0.3827 | 0.542 ± 0.014 |
| 67 | 0.3488 | 0.513 ± 0.015 |
| 68 | 0.4799 | 0.605 ± 0.019 |
| 69 | 0.2884 | 0.426 ± 0.014 |
| 70 | 0.9803 | 0.95 ± 0.012 |
| 71 | 0.0151 | -0.007 ± 0.011 |
| 72 | -0.0041 | -0.008 ± 0.011 |
| 73 | 0.0004 | -0.002 ± 0.015 |
| 74 | 0.0004 | -0.007 ± 0.012 |
| 75 | -0.0003 | -0.005 ± 0.014 |
| 76 | -0.0003 | 0.0 ± 0.012 |
| 77 | -0.0026 | -0.001 ± 0.012 |
| 78 | -0.0017 | -0.001 ± 0.012 |
| 79 | 0.0001 | 0.007 ± 0.013 |
| 80 | 0.0001 | -0.001 ± 0.011 |
| 81 | 0.0004 | -0.0 ± 0.013 |
| 82 | 0.001 | -0.005 ± 0.015 |
| 83 | 0.0024 | 0.01 ± 0.023 |
| 84 | 0.0028 | -0.038 ± 0.018 |
| 85 | 0.001 | 0.006 ± 0.013 |
| 86 | -0.0036 | -0.003 ± 0.015 |
| 87 | -0.0033 | -0.009 ± 0.017 |
| 88 | -0.0006 | 0.0 ± 0.014 |
| 89 | -0.0016 | -0.006 ± 0.019 |
| 90 | -0.0008 | -0.002 ± 0.013 |
| 91 | -0.0003 | -0.001 ± 0.016 |
| 92 | 0.0002 | 0.001 ± 0.016 |
| 93 | 0.0019 | 0.001 ± 0.016 |
| 94 | 0.0005 | 0.004 ± 0.013 |
| 95 | 0.0009 | 0.018 ± 0.013 |
| 96 | -0.0001 | 0.003 ± 0.012 |
| 97 | -0.0026 | -0.002 ± 0.012 |
| 98 | 0.0001 | -0.004 ± 0.014 |
| 99 | 0.0026 | -0.0 ± 0.014 |
| 100 | 0.0036 | -0.001 ± 0.014 |
| 101 | 0.0041 | -0.007 ± 0.015 |
| 102 | 0.0027 | -0.001 ± 0.016 |
| 103 | 0.002 | 0.011 ± 0.016 |

## TABLE XVIII: per-site expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 5.0, as in Fig. 16 (104 staggered sites). 104 rows.

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0007 | -0.007 ± 0.015 |
| 1 | 0.0004 | 0.002 ± 0.02 |
| 2 | -0.001 | 0.0 ± 0.011 |
| 3 | -0.0001 | -0.006 ± 0.023 |
| 4 | 0.0019 | -0.002 ± 0.01 |
| 5 | 0.0005 | 0.0 ± 0.017 |
| 6 | 0.0004 | 0.003 ± 0.015 |
| 7 | -0.0001 | 0.0 ± 0.018 |
| 8 | -0.0012 | 0.0 ± 0.016 |
| 9 | -0.0005 | 0.013 ± 0.016 |
| 10 | 0.0007 | -0.003 ± 0.016 |
| 11 | 0.0003 | 0.004 ± 0.026 |
| 12 | -0.0007 | -0.0 ± 0.019 |
| 13 | -0.0007 | -0.001 ± 0.017 |
| 14 | -0.0001 | 0.001 ± 0.013 |
| 15 | 0.0008 | -0.011 ± 0.019 |
| 16 | -0.0005 | 0.036 ± 0.02 |
| 17 | -0.0013 | 0.0 ± 0.014 |
| 18 | 0.0004 | -0.0 ± 0.021 |
| 19 | 0.0013 | -0.001 ± 0.025 |
| 20 | -0.0004 | -0.0 ± 0.015 |
| 21 | -0.0015 | -0.0 ± 0.02 |
| 22 | -0.0003 | 0.0 ± 0.014 |
| 23 | 0.0004 | -0.001 ± 0.029 |
| 24 | -0.0001 | -0.0 ± 0.018 |
| 25 | 0.0002 | 0.0 ± 0.031 |
| 26 | -0.0002 | 0.003 ± 0.014 |
| 27 | 0.0007 | -0.001 ± 0.017 |
| 28 | 0.0349 | -0.0 ± 0.022 |
| 29 | 0.9885 | 0.951 ± 0.018 |
| 30 | 0.112 | 0.336 ± 0.017 |
| 31 | 0.1765 | 0.359 ± 0.019 |
| 32 | 0.1004 | 0.269 ± 0.019 |
| 33 | 0.1384 | 0.319 ± 0.019 |
| 34 | 0.1248 | 0.254 ± 0.017 |
| 35 | 0.1312 | 0.345 ± 0.017 |
| 36 | 0.1302 | 0.288 ± 0.024 |
| 37 | 0.1289 | 0.271 ± 0.018 |
| 38 | 0.1292 | 0.324 ± 0.013 |
| 39 | 0.1296 | 0.315 ± 0.015 |
| 40 | 0.1298 | 0.297 ± 0.016 |
| 41 | 0.1256 | 0.306 ± 0.017 |
| 42 | 0.1264 | 0.332 ± 0.014 |
| 43 | 0.1309 | 0.338 ± 0.019 |
| 44 | 0.1268 | 0.312 ± 0.016 |
| 45 | 0.1246 | 0.348 ± 0.017 |
| 46 | 0.1232 | 0.349 ± 0.015 |
| 47 | 0.1257 | 0.327 ± 0.017 |
| 48 | 0.1241 | 0.312 ± 0.017 |
| 49 | 0.121 | 0.287 ± 0.021 |
| 50 | 0.1237 | 0.313 ± 0.017 |
| 51 | 0.1231 | 0.284 ± 0.019 |
| 52 | 0.1229 | 0.31 ± 0.014 |
| 53 | 0.1231 | 0.302 ± 0.021 |
| 54 | 0.1246 | 0.305 ± 0.013 |
| 55 | 0.1255 | 0.335 ± 0.023 |
| 56 | 0.126 | 0.344 ± 0.021 |
| 57 | 0.127 | 0.309 ± 0.015 |
| 58 | 0.1267 | 0.343 ± 0.013 |
| 59 | 0.1289 | 0.287 ± 0.022 |
| 60 | 0.1322 | 0.319 ± 0.016 |
| 61 | 0.1329 | 0.334 ± 0.023 |
| 62 | 0.1279 | 0.265 ± 0.015 |
| 63 | 0.1303 | 0.312 ± 0.02 |
| 64 | 0.1296 | 0.332 ± 0.011 |
| 65 | 0.1236 | 0.333 ± 0.016 |
| 66 | 0.1386 | 0.31 ± 0.026 |
| 67 | 0.1009 | 0.272 ± 0.018 |
| 68 | 0.17 | 0.349 ± 0.022 |
| 69 | 0.1028 | 0.278 ± 0.016 |
| 70 | 0.9896 | 0.909 ± 0.016 |
| 71 | 0.0359 | -0.004 ± 0.019 |
| 72 | 0.0017 | 0.001 ± 0.016 |
| 73 | -0.0019 | 0.0 ± 0.017 |
| 74 | -0.0027 | 0.0 ± 0.019 |
| 75 | -0.0007 | -0.003 ± 0.023 |
| 76 | 0.0029 | 0.002 ± 0.018 |
| 77 | 0.0011 | -0.003 ± 0.023 |
| 78 | -0.0005 | -0.002 ± 0.018 |
| 79 | -0.0018 | -0.004 ± 0.024 |
| 80 | -0.0008 | 0.0 ± 0.02 |
| 81 | 0.0009 | 0.005 ± 0.016 |
| 82 | 0.0 | 0.004 ± 0.018 |
| 83 | 0.0001 | -0.001 ± 0.014 |
| 84 | -0.0004 | -0.001 ± 0.016 |
| 85 | -0.0005 | 0.0 ± 0.019 |
| 86 | 0.0005 | -0.0 ± 0.018 |
| 87 | 0.0001 | -0.0 ± 0.019 |
| 88 | 0.0006 | 0.001 ± 0.013 |
| 89 | 0.0012 | 0.001 ± 0.015 |
| 90 | -0.001 | 0.006 ± 0.015 |
| 91 | -0.0006 | 0.001 ± 0.015 |
| 92 | 0.0018 | 0.001 ± 0.018 |
| 93 | 0.0 | -0.0 ± 0.013 |
| 94 | -0.0029 | 0.007 ± 0.016 |
| 95 | -0.0014 | 0.013 ± 0.02 |
| 96 | -0.0015 | 0.002 ± 0.02 |
| 97 | -0.0026 | -0.0 ± 0.018 |
| 98 | -0.0016 | 0.004 ± 0.012 |
| 99 | 0.0001 | -0.0 ± 0.018 |
| 100 | -0.0005 | -0.0 ± 0.014 |
| 101 | -0.0013 | -0.002 ± 0.016 |
| 102 | 0.0005 | -0.0 ± 0.011 |
| 103 | -0.0001 | -0.011 ± 0.014 |


# Appendix D: Digitized figure data (files)

All files are in `<R>/B_digitized_csv/`, with columns series, kind, colour, x, y. They were extracted from the vector PDFs in the arXiv source. For Figs. 14 and 16 lower panels, the error-bar segments are listed as kind=errorbar.

- `Fig1_heavy_trunc_el_digitized.csv`
- `Fig2_heavy_trunc_chi_digitized.csv`
- `Fig3_electric_trunc_digitized.csv`
- `Fig4_chi_trunc_digitized.csv`
- `Fig5_overlap_G2_M1_digitized.csv`
- `Fig6_theta1_G2_M1_digitized.csv`
- `Fig7_theta2_G2_M1_digitized.csv`
- `Fig9_string1_TotalP1Ev_digitized.csv`: 81 points per series, t = 0..40.
- `Fig10lower_string3_TotalP1Ev_digitized.csv`: 81 points.
- `Fig11_prob_plot_digitized.csv`: 81 points per series.
- `Fig13_meson_dispersion_digitized.csv`
- `Fig14lower_meson_number_ibm_L12_digitized.csv`
- `Fig16lower_meson_number_ibm_L104_digitized.csv`

The heatmaps (Figs. 8, 10 top, 14, 16) are embedded raster images. Grid structure determined from pixel bands:

- Figs. 8 and 10: 20 columns × 81 rows (t = 0, 0.5, ..., 40).
- Fig. 14: 12 columns × 13 rows (t = 1..13 drawn over the axis range 0-12).
- Fig. 16: 104 columns × 5 rows (t = 1..5 over 0-5).

# Appendix F: Scratch file inventory (reader B)

- `<R>/B_dl/`: downloaded pages, PDFs, sources, Crossref JSON and GitHub API JSON.
- `<R>/B_src_v1/` and `<R>/B_src_v2/`: unpacked arXiv TeX sources.
- `<R>/B_pdf_v1.txt`, `<R>/B_pdf_v2.txt`, `<R>/B_escholarship.txt`: pdftotext dumps.
- `<R>/B_diff_v1_v2_text.txt`: word diff of the v1 and v2 TeX.
- `<R>/B_tables/`: per-table CSVs, `all_tables.json`, `compact_tables.txt`.
- `<R>/B_digitized/` and `<R>/B_digitized_csv/`: figure digitization.
- `<R>/B_scripts/`: my scripts (`mplpdf_digitize.py`, `parse_tables.py`, `check_overlap.py`, `check_vacuum_obs.py`, `check_vacuum_obc.py`, `check_L12.py`, `check_L12_all.py`, `check_L12_angles.py`, `check_interior.py`, `check_fig9.py`, `check_fig10.py`, `img_bands.py`, `nb_extract.py`, `worddiff.py`, `export_digitized.py`).
- `<R>/B_ref_farrell/`: ODR reference TeX (arXiv:2308.04481).
- `<R>/B_repo_zhiyaol/` and `<R>/B_repo_extract/`: related-repository notebooks and their extracted code text.

Reader B did not read or modify any other file in `<R>`, including other readers' files.
