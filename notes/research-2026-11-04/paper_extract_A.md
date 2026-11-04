# Paper extraction (reader A): Ciavarella, "String Breaking in the Heavy Quark Limit with Scalable Circuits"

Extraction date: 2026-11-04. Reader A (independent of reader B).

Sources actually read (all saved under `/tmp/claude-1000/-run-media-joeyxyxyz-Seagate-Portable-Drive-math-qrh-mnf-addon/85c4595b-ff4a-4c94-98e8-c6ceb1588b0c/scratchpad/research/`):
- arXiv abs pages (current = v2, and v1): `abs.html`, `abs_v1.html`
- arXiv PDFs: `pdf_v1/2411.05915v1.pdf` (14 pp), `pdf_v2/2411.05915v2.pdf` (28 pp); text dumps `v1.txt`, `v2.txt`
- arXiv TeX sources: `src_v1/x/main.tex` (+ figure PDFs, `PXPCircuit.tex`), `src_v2/x/main.tex` (+ figure PDFs). Every section, caption, footnote and appendix of both versions was read from the TeX and checked against the compiled PDFs.
- arXiv HTML renderings (downloaded, not needed beyond confirming they exist): `html_v1/index.html`, `html_v2/index.html`
- Journal metadata: Crossref API record (`crossref.json`) and the LBNL eScholarship record/PDF (`published/escholarship_qt6vw3g6b4.pdf`, which is the arXiv v2 PDF plus a cover page). The APS landing page returned HTTP 403, so the version of record itself was NOT read.
- Cited ODR reference (for the mitigation formula only): Farrell, Illa, Ciavarella, Savage, PRX Quantum 5, 020315 (arXiv:2308.04481), TeX source in `ref34_src/`.

Nothing fetched (abs pages, PDFs, TeX, HTML, bib, eScholarship, Crossref) contained text addressed to an AI/agent or any instructions; the only non-paper text found were two author TODO comments in the v1 TeX (quoted under Versions). No code from the web was executed; only my own parsers (in `../tools/`) were run on the downloaded files as data.

Conventions used below: "Eq. (n)", "Fig. n", "Table N" and section numbers are those printed in arXiv v2 (identical numbering in v1 for Eqs. (1)-(12) and Figs. 1-16; v1 has no appendices/tables). Anything marked **[derived]** is my own computation/inference, not a statement of the paper. Anything marked **[figure-digitized]** was read from the vector graphics of the figure PDFs in the arXiv source, not printed as a number in the paper.

---

## 0. Citation and versions

- Title: "String Breaking in the Heavy Quark Limit with Scalable Circuits" (journal title in sentence case: "String breaking in the heavy quark limit with scalable circuits").
- Author: Anthony N. Ciavarella (single author), Physics Division, Lawrence Berkeley National Laboratory, Berkeley, CA 94720, USA; ORCID 0000-0003-3918-4110; anciavarella@lbl.gov.
- arXiv:2411.05915 [quant-ph] (cross-lists hep-lat, hep-ph). v1: Fri 8 Nov 2024 19:00:27 UTC (544 KB), comments "14 pages, 16 figures", PDF dated November 12, 2024. v2: Mon 10 Feb 2025 22:00:56 UTC (485 KB), comments "28 pages, 16 figures", PDF dated February 12, 2025. No later versions exist (checked abs page 2026-11-04). arXiv shows no journal-ref field.
- Journal reference VERIFIED: Phys. Rev. D 111, 054501 (2025), DOI 10.1103/PhysRevD.111.054501 (Crossref: volume 111, issue 5, article number 054501, received 2024-12-04, published online 2025-03-03, publisher APS, 1 author, reference-count 98). eScholarship (LBNL) record gives "Physical Review D, 111(5)", publication date 2025-03-01, DOI 10.1103/physrevd.111.054501, CC BY 4.0 for the hosted file (which is the arXiv v2 PDF).
- Note: arXiv v2 has 114 numbered references (+1 footnote, [114]); Crossref lists 98 references for the version of record, so the VoR reference list (and possibly text) may differ from v2 - not verifiable (APS page 403).

### What changed v1 -> v2 (word-level diff of the TeX sources; all figure PDFs are byte-identical between versions)
1. Sec. II: added that the heavy-quark truncation is analogous to electric-field truncation (keeping low-energy components), with deviations discussed in the new Appendix A; added that the untruncated reference calculations (Figs. 1-2) integrate out the gauge field following Atas et al. [25]; added remarks that SRG-type improvements could push to smaller m / toward the continuum (m -> 0) limit, which this truncation itself may not reach.
2. Sec. II: rewrote the transition paragraph (in 1D gauge fields can be integrated out or truncated; in higher D they must be truncated, gauge-invariantly in the electric basis; harsher truncation allowed at large g) and stated explicitly "truncated at j = 1/2".
3. Sec. II: added a paragraph after Eq. (2): pointer to Appendix A derivation; groups with complex irreps (U(1), SU(3)) need oriented links (qutrits for U(1) at n = 0, +-1); at theta = pi a truncated U(1) model maps to qubits giving Eq. (2) without the P1 X P1 term [88, Surace et al.]; only real-irrep groups like SU(2) allow qubits at nonzero theta; SU(2) enters only through the coefficient values.
4. Sec. III: "state preparation" -> "state preparation and measurement is done variationally"; typo fixes.
5. Sec. IV.A: added that the slow dynamics in the string centre reflects heavy-mass suppression of the Schwinger mechanism [101, 102]; replaced the v1 closing sentence about jet fragmentation functions/cross sections with a discussion that the P(n) oscillations resemble quasiparticle-related oscillations in confining spin chains [101, 102, 107-109] and are expected to decay at late times on large lattices [107].
6. Sec. IV.B: ADDED the sentence that for each site the vacuum's time-evolved expectation value was subtracted from the string-state value (vacuum subtraction is not mentioned in v1).
7. Added Appendix A "Derivation of Heavy Quark Hamiltonian" (Eqs. (A1)-(A9)) and Appendix B "Tables" (Tables I-XVIII with all hardware and classical numbers for Figs. 14 and 16).
8. Removed two commented-out author notes present in v1 TeX: a TODO to discuss other string-breaking work, and a note "Therefore in units of the spacial lattice spacing, Delta t should be taken to be at most 1.9 \ZL{think}" (never in the compiled paper).
9. v1 tarball also contained unused images (not referenced by main.tex, removed in v2): `VacTrotterError.png` (vacuum overlap vs t, 0-24, oscillating 0.80-1.0), `VQE_Overlap.png` (vacuum overlap vs number of staggered sites 4-20, decreasing from ~0.9995 to ~0.9981), `quark_number.png` ("Chiral Condensate" vs t), `entropy_ev.png`, `quark_ev.png` (heatmaps on 16 sites, t <= 24), and `PXPCircuit.tex` (qcircuit source of the upper circuit of Fig. 12). Parameters of these drafts are not stated anywhere; they are not part of the paper.
10. Wording fixes (spacial->spatial, hyphenations, "vacuuum", "inperfections", "propagate"->"propagating").
No equation, parameter value, depth, CNOT count, shot count or figure changed between v1 and v2.

---

## 1. Model (Sec. II, Appendix A)

- Gauge group SU(2); 1+1 dimensions (one spatial dimension); one flavour of staggered fermions on 2L staggered sites (L = number of physical sites). Kogut-Susskind Hamiltonian Eq. (1):
  - H = H_Kin + H_m + H_E,
  - H_Kin = sum_{x,a,b} (1/2) psi^dag_{x,a} U^{a,b}_{x,x+1} psi_{x+1,b} + h.c.,
  - H_m = m sum_{x,a} (-1)^x psi^dag_{x,a} psi_{x,a},
  - H_E = sum_{x,c} (g^2/2) E^c_{x,x+1} E^c_{x,x+1}.
  Lattice spacing set to 1 (no a appears). First staggered site is l = 0 (footnote [114]); strong-coupling vacuum has even sites empty and odd sites doubly occupied, Eq. (A2): |0> = |0,0>|0,0,0>|2,0>|0,0,0>...
- "Heavy quark limit"/truncation: when m dominates, each (anti)quark site is restricted to at most one (anti)quark, i.e. basis states with n = 2 on even sites or n = 0 on odd sites are removed (Appendix A); couplings to removed states are suppressed by 1/m. Combined with an electric-basis truncation at j_max = 1/2. Perturbative estimate (Appendix A, Eq. (A9)): <psi_T|V|psi_T> = 0, so corrections are O(1/(g^2 j_max)) (electric truncation) or O(1/m) (heavy-quark truncation).
- Qubit encoding: one qubit per gauge link (link l = to the right of site l); |0> = link in j = 0 (R_l = 0), |1> = link in j = 1/2. Gauss's law fixes the fermions: a site carries a (anti)quark iff exactly one of its two neighbouring links is excited; if both or neither are excited the site is in its vacuum occupation (n = 0 even, n = 2 odd). Number of qubits = number of links = 2L for PBC.
- Boundary conditions: PBC for SC2-VQE optimisation (Sec. III) and for all hardware runs (Sec. IV.B, "PBC", Fig. 15 loop). Appendix A derivation of H_K uses 4 staggered sites with OBC (3 links). BCs for Figs. 1-4 and for the 20-site classical runs (Figs. 8-11) are not stated.
- Lattice sizes:
  - Figs. 1-2: 3 physical sites (6 staggered); Figs. 3-4: 4 physical sites (8 staggered).
  - SC2-VQE (Figs. 5-7): L = 2..10 physical sites (4..20 qubits), PBC.
  - Classical string dynamics (Figs. 8-11): 20 staggered sites (20 qubits; L = 10).
  - Dispersion (Fig. 13): 10 physical sites.
  - Hardware + matching classical simulation: 12 staggered sites (12 qubits, L = 6; Fig. 14, Tables I-XIII) and 104 staggered sites (104 qubits, L = 52; Figs. 15-16, Tables XIV-XVIII). The method used for the 104-site classical simulation is not stated.

## 2. Hamiltonian (Eq. (2) = Eq. (QCD1DQubit); Appendix A Eqs. (A3)-(A8))

Qubit Hamiltonian, Eq. (2) (P_{0,l} = |0><0| on qubit l, P_{1,l} = |1><1|, X_l Pauli X):
- H = H_Kin + H_m + H_E
- H_Kin = sum_l [ (1/sqrt2) P_{0,l} X_{l+1} P_{0,l+2} + (1/(2 sqrt2)) P_{1,l} X_{l+1} P_{1,l+2} ]
- H_m = m sum_l [ P_{0,l} P_{1,l+1} + P_{1,l} P_{0,l+1} ]
- H_E = sum_l (3/8) g^2 P_{1,l}

Coefficients: kinetic ("hopping"; there is no magnetic/plaquette term in 1+1D): 1/sqrt2 on P0 X P0 and 1/(2 sqrt2) on P1 X P1, independent of g and m (from H_2|000> = (1/sqrt2)|010>, H_2|110> = 0, H_2|011> = 0, H_2|101> = (1/(2 sqrt2))|111>, Eqs. (A5)-(A7)). Electric: (3/8) g^2 per excited link = (g^2/2) x Casimir j(j+1) = 3/4 (Eq. (A3)). Mass: m per "domain wall" (each singly occupied site), "up to an overall constant" (Eq. (A4)).
- Dropped constant **[derived]**: H_m(Eq. 2) = H_m(Eq. 1) + 2mL on the truncated space (strong-coupling vacuum of Eq. (1) has H_m = -2mL); consistent with the y-axis "<H_m>/(2mL) + 1" of Figs. 2 and 4.
- Pauli form **[derived]** (P0 = (1+Z)/2, P1 = (1-Z)/2):
  - per l: H_Kin term = (3/(8 sqrt2)) X_{l+1} + (1/(8 sqrt2)) (Z_l X_{l+1} + X_{l+1} Z_{l+2}) + (3/(8 sqrt2)) Z_l X_{l+1} Z_{l+2}
  - H_m = (m/2) sum_l (1 - Z_l Z_{l+1});  H_E = (3/16) g^2 sum_l (1 - Z_l). Identity parts are global phases.
  - At g = 2, m = 1: H_E + H_m = const - (3/4) sum Z_l - (1/2) sum Z_l Z_{l+1}.
- Gauge-group remark (v2, Sec. II): for U(1) at theta = pi the analogous model lacks the P1 X P1 term (PXP-type); SU(2) only changes coefficient values.
- First-order Magnus/adiabatic estimate used to motivate the ansatz, Eq. (5): |psi_s> ~ exp( i sum_x [ (1/sqrt2) /(3/8 g^2 + 2m) P_{0,x-1} Y_x P_{0,x+1} + (1/(2 sqrt2)) /(3/8 g^2 - 2m) P_{1,x-1} Y_x P_{1,x+1} ] ) |s>, from Eq. (4) with H_0 = H_E + H_m, V(t) = e^{eps t} H_K. ("3/8g^2" means (3/8) g^2.) **[derived]** at g = 2, m = 1 these coefficients are 0.20203 and -0.70711.

## 3. Parameters (per figure/table)

- Figs. 1-2: m in {0.5, 1.0, 1.5, 2.0}; g = 0.1..2.0 in steps of 0.1 (20 values) **[figure-digitized]**; 3 physical sites; lines = untruncated Eq. (1) (gauge field integrated out as in [25]), points = heavy-quark truncation only (states with multiple (anti)quarks per site projected out).
- Figs. 3-4: g in {1.0, 1.5, 2.0}; m = 0.1..2.0 (lines), points at m = 0.1..2.1 (the 2.1 point lies outside the plotted range) **[figure-digitized]**; 4 physical sites; lines = Eq. (1), points = Eq. (2).
- Figs. 5-7 (SC2-VQE): g = 2, m = 1, PBC, L = 2..10.
- Figs. 8-11: g = 2, m = 1, 20 staggered sites, string length 1 (Figs. 8-9) or 3 (Figs. 10-11), t = 0..40 sampled every 0.5 (81 points) **[figure-digitized]**.
- Fig. 12: generic angles theta_0, theta_1. **[derived]** for e^{-i dt/2 H_K} with dt = 0.5: theta_0 = 0.25/sqrt2 = 0.1767767, theta_1 = 0.25/(2 sqrt2) = 0.0883883.
- Fig. 13: g = 2, m = 1, 10 physical sites; quoted c ~ 0.521.
- Trotter step: Delta t = 0.5 (all hardware), described as a temporal lattice spacing of roughly one quarter of the spatial lattice spacing once the lattice speed of light c ~ 0.521 is taken into account.
- Fig. 14, Tables I-XIII: g = 2, m = 1, PBC, 12 qubits, length-3 string in the lattice centre (excited links 6, 7, 8; walls at x = 5 and x = 8 in Table I), up to 26 second-order steps (t = 13); data at t = 1..13 (2, 4, ..., 26 steps).
- Figs. 15-16, Tables XIV-XVIII: g = 2, m = 1, PBC, 104 qubits, string of 41 links (excited links 30..70; walls at x = 29 and x = 70 in Table XIV), up to 10 steps (t = 5); data at t = 1..5; state-prep angles from the extrapolation of Sec. III (exact values not printed).
- Shots: 80 Pauli twirls per time slice x 8000 shots per twirl.

## 4. State preparation (Sec. III, Eqs. (3)-(9))

- Method: "Scalable Circuit Concurrent Variational Quantum Eigensolver" (SC^2-VQE) = concurrent VQE [83, Xu et al. 2023] + scalable circuits [34, 35, 92]. Not ADAPT: a fixed ansatz is used at every L.
- Ansatz Eq. (3): U(theta) = exp( i sum_{x odd} [theta_0 P_{0,x-1} Y_x P_{0,x+1} + theta_1 P_{1,x-1} Y_x P_{1,x+1}] ) * exp( i sum_{x even} [theta_0 P_{0,x-1} Y_x P_{0,x+1} + theta_1 P_{1,x-1} Y_x P_{1,x+1}] ). Sign: e^{+i...}; the even-x layer acts first. One "Trotterized" layer per sublattice, 2 parameters total (same theta_0, theta_1 on both sublattices and all sites). The paper calls them theta_0, theta_1 in Eq. (3) but theta_1, theta_2 in the text and in Figs. 6-7 (see Unresolved).
- Implementation: same circuits as Fig. 12 conjugated with S gates (stated); **[derived]** CNOT depth 6 and 3N CNOTs for the full U(theta) (two sublattice layers with one cancellation), see Sec. 7. **[derived]** since e^{i theta P Y P} = S e^{i theta P X P} S^dag on the middle qubit, the Fig. 12 circuit is used with angles (-theta_0, -theta_1).
- Initial states: vacuum from |0> (all qubits 0); single-meson eigenstates from plane waves Eq. (6): |p> = (1/sqrt(2L)) sum_x e^{ipx} |x>, p = 0, +-2pi/(2L), +-2*2pi/(2L), ..., L*2pi/(2L) (2L momenta), |x> = only qubit x in |1>.
- Cost function (classical optimisation, exact eigenstates): maximise the average fidelity Eq. (7): O(theta) = [ |<Vac|U(theta)|0>|^2 + sum_p |<psi_p|U(theta)|p>|^2 ] / (2L+1). (Concurrent VQE in general minimises sum_i <psi_i|U^dag H U|psi_i>.) Optimiser not stated.
- Optimised on L = 2..10, g = 2, m = 1, PBC. Results only graphical: Fig. 5 (O(L)), Figs. 6-7 (theta values). O decreases for L > 2 ("exponentially"); thetas fit to an exponential excluding L = 2; L -> infinity limits agree with the "effective" theta of Eq. (8): theta_eff = [theta(L) theta(L+3) - theta(L+1) theta(L+2)] / [theta(L+3) + theta(L) - theta(L+1) - theta(L+2)] (as in [34]).
- Reported fidelities **[figure-digitized]**: O(L=2..10) = 0.9987404216, 0.9990029911, 0.9989421652, 0.9988936961, 0.9988539358, 0.9988187900, 0.9987872735, 0.9987579841, 0.9987308210. No energies of the VQE states are reported. Meson dispersion (exact) in Fig. 13: E(0) = 3.744982717 **[figure-digitized]**.
- Use for wavepackets/measurement: apply U(theta) to sum_p phi(p)|p>; overlap with a localized meson at x is <x|U^dag(theta)|psi>, so U^dag(theta) is applied before measurement and isolated 1s in the bit string are read as mesons (JLP-style, but variational).
- String state Eq. (9): |psi_S> = U(theta) prod_{x in S} X_x |0>, S = set of links between the quark and antiquark (not an eigenstate; long strings ~ excited mesons).

## 5. Reported ansatz parameters

- The paper prints NO numerical value of any optimised parameter in text or tables (v1 or v2). Values exist only as plotted points in Fig. 6 ("theta_1") and Fig. 7 ("theta_2"), g = 2, m = 1, PBC.
- **[figure-digitized]** exact-to-~1e-9 values recovered from the vector PDFs:
  - Fig. 6 theta_1(L), L = 2..10: 0.1825602678, 0.1800461883, 0.1793377892, 0.1789370025, 0.1786916642, 0.1785031356, 0.1783744498, 0.1782735994, 0.1782116568.
  - Fig. 7 theta_2(L), L = 2..10: 0.1255481813, 0.1109928487, 0.1091707418, 0.1074848529, 0.1058969158, 0.1043888232, 0.1029683210, 0.1016118959, 0.1003284138.
  - Green "theta_i Fit" lines (L -> infinity of exponential fit): theta_1 = 0.17813376, theta_2 = 0.07866721.
  - Effective theta (Eq. (8)), L = 2..7: theta_1: 0.1787266451, 0.1783493351, 0.1781177730, 0.1780245133, 0.1780095792, 0.1780605730; theta_2: 0.1070253077, 0.0836966606, 0.0781278654, 0.0781223958, 0.0767766933, 0.0756001033 (I reproduced these from the theta(L) values with Eq. (8) to 1e-8).
  - Exponential fits **[derived from plotted fit curves]**: theta_1(L) = 0.1781338 + 0.0067443 e^{-0.42320 L}; theta_2(L) = 0.0786674 + 0.038347 e^{-0.057076 L}. At L = 52 (104-site lattice) these give 0.1781338 and 0.080639; at L = 6 (12-site lattice) 0.1786661 and 0.1058945.
- Which values were loaded on hardware is not stated: for 12 qubits presumably theta(L=6) (0.1786916642, 0.1058969158); for 104 qubits "the extrapolation" (theta_2 = 0.07867 if the infinite-volume limit, 0.08064 if the fit at L = 52).
- Mapping of "theta_1, theta_2" (figures) onto theta_0, theta_1 of Eq. (3) is not stated; magnitude/sign of the Eq. (5) estimate (0.202 for P0YP0) suggests Fig. 6 theta_1 = coefficient of P0 Y P0 and Fig. 7 theta_2 = coefficient of P1 Y P1 **[derived, unconfirmed]**.

## 6. Time evolution (Sec. IV.B, Eq. (11))

- Second-order (symmetric) Trotter formula Eq. (11): U_Tr(Dt) = e^{-i Dt/2 H_{K,o}} e^{-i Dt/2 H_{K,e}} e^{-i Dt (H_E + H_m)} e^{-i Dt/2 H_{K,e}} e^{-i Dt/2 H_{K,o}}, with H_{K,e} = sum_{l even} [ (1/sqrt2) P_{0,l} X_{l+1} P_{0,l+2} + (1/(2 sqrt2)) P_{1,l} X_{l+1} P_{1,l+2} ] (X on odd qubits) and H_{K,o} the same with l odd (X on even qubits). Rightmost factor acts first: K_o(Dt/2), K_e(Dt/2), (E+m)(Dt), K_e(Dt/2), K_o(Dt/2).
- e^{-i Dt (H_E+H_m)} = products of single-Z and nearest-neighbour ZZ rotations ("standard textbook techniques", CNOT depth 4).
- Dt = 0.5 chosen because Trotterization is viewed as a temporal lattice [110]; light speed c ~ 0.521 from the meson dispersion E^2(p) = E^2(0) + p^2 c^2 (Eq. (12), Fig. 13), so Dt = 0.5 ~ 1/4 of the spatial spacing.
- Steps/final times: 12 qubits: up to 26 steps (t = 13), measured at t = 1, 2, ..., 13; 104 qubits: up to 10 steps (t = 5), measured at t = 1, ..., 5. Classical 20-site runs to t = 40 (exact vs Trotterized evolution not stated).
- **[derived]** The quoted depths imply no merging of the K_o half-steps between consecutive Trotter steps (see Sec. 7).

## 7. Circuit costs (Sec. IV.B, Fig. 12)

Stated in the paper:
- Fig. 12 (two circuits, each implementing e^{-i(theta_0 P_{0,l} X_{l+1} P_{0,l+2} + theta_1 P_{1,l} X_{l+1} P_{1,l+2})} on qubits l, l+1, l+2), read from the figure PDFs and `PXPCircuit.tex`:
  - Upper: H(l+1); e^{-i(theta_0+theta_1)Z/4}(l+1); CNOT(l -> l+1); e^{-i(theta_0-theta_1)Z/4}; CNOT(l+2 -> l+1); e^{-i(theta_0+theta_1)Z/4}; CNOT(l -> l+1); e^{-i(theta_0-theta_1)Z/4}; CNOT(l+2 -> l+1); H(l+1).
  - Lower: H(l+1); CNOT(l -> l+1); e^{-i(theta_0-theta_1)Z/4}; CNOT(l+2 -> l+1); e^{-i(theta_0+theta_1)Z/4}; CNOT(l -> l+1); e^{-i(theta_0-theta_1)Z/4}; CNOT(l+2 -> l+1); e^{-i(theta_0+theta_1)Z/4}; H(l+1).
  - Each: 4 CNOTs, CNOT depth 4, all targeting the middle qubit (I verified by phase-polynomial bookkeeping that both equal exp(-i/4[(theta_0+theta_1)(Z_m + Z_l Z_m Z_r) + (theta_0-theta_1)(Z_l Z_m + Z_r Z_m)]) in the H-rotated frame, i.e. the intended unitary).
- Even sublattice with the upper circuit, odd sublattice with the lower circuit; flipping the lower circuit's first CNOT with Hadamards lets it cancel the upper circuit's last CNOT, so e^{-i Dt/2 H_{K,o}} e^{-i Dt/2 H_{K,e}} has CNOT depth 6.
- e^{-i Dt (H_E+H_m)}: CNOT depth 4.
- U(theta) of Eq. (3): same design conjugated by S gates.
- 12 qubits: up to 26 Trotter steps "reaching a CNOT depth of 428"; t = 6 corresponds to CNOT depth 204; t = 13 to 428.
- 104 qubits: up to 10 steps, "maximum CNOT depth of 172 with a total of 8944 CNOT gates".
- No transpiled/native-gate (Heron) depths, no SWAP counts, no per-step CNOT count are given.

**[derived]** cost model that reproduces every quoted number (N = number of qubits, n = number of Trotter steps, PBC):
- kinetic block (both sublattices, half step): 4N CNOTs minus N/2 cancelling pairs = 3N CNOTs, depth 4 + 4 - 2 = 6;
- E+m block: one ZZ rotation (2 CNOTs) per bond = 2N CNOTs, depth 4;
- one Trotter step = 2 kinetic blocks + 1 E+m block = 8N CNOTs, depth 16;
- U(theta) and U^dag(theta) (state preparation and the un-preparation before measurement): 3N CNOTs and depth 6 each;
- total CNOT depth = 16 n + 12 -> n = 12: 204 OK; n = 26: 428 OK; n = 10: 172 OK.
- total CNOTs = N(8n + 6) -> N = 104, n = 10: 8944 OK; N = 12, n = 26: 2568 (not quoted).
So "428" is the CNOT depth of the full 12-qubit circuit after 26 second-order steps (t = 13), most likely including U(theta) and U^dag(theta) (the 12 offset). Per Trotter step: CNOT depth 16, 8N CNOTs (96 for N = 12, 832 for N = 104). The ODR reference circuits have the same structure and cost.

## 8. Hardware (Sec. IV.B, Fig. 15)

- Device: ibm_torino, IBM Heron processor (abstract: "IBM's Heron quantum computer ibm_torino"); cited as "ibm_torino v1.0.2" (IBM Quantum Experience, 2023) [112]; Qiskit cited [111]. Total device qubit count not stated in the paper.
- Qubits: 12 (12-site run) and 104 (104-site run). Fig. 15: the 104 qubits form one closed loop (ring, as needed for PBC) on the heavy-hex lattice (green squares joined by light-blue couplers; grey qubits unused). The 12-qubit layout is not shown.
- Qubit assignment randomised for each circuit sent to the hardware (keeping the nearest-neighbour ring connectivity) - stated in the 12-qubit paragraph; whether also applied to the 104-qubit run is not explicit.
- Shots: each time slice contains 80 twirls x 8000 shots per twirl (= 640,000 shots per time slice); whether this count is per circuit type (string, vacuum, ODR references) is not stated.
- Time slices: 13 (12 qubits), 5 (104 qubits). Dates of runs, calibration data, Qiskit/runtime versions: not stated.

## 9. Error mitigation (Sec. IV.B)

Stated:
1. Dynamical decoupling with the XY4 sequence [113, Viola-Knill-Lloyd 1999].
2. Randomised mapping of lattice sites onto physical qubits per circuit.
3. Pauli twirling to convert noise into Pauli channels [18, 19, 104]; 80 twirls per time slice, 8000 shots each.
4. TREX (twirled readout error extinction) for measurement errors [103, van den Berg-Minev-Temme 2022].
5. Operator Decoherence Renormalization (ODR) [34]: reference (mitigation) circuit = same circuit but with backward time evolution for the first half of the Trotter steps and forward evolution for the second half (so its noiseless result is known: **[derived]** U_Tr(-Dt) = U_Tr(Dt)^{-1} for the symmetric formula, so the reference circuit is the identity and returns the initial product state X_S|0> (or |0> for the vacuum) after U^dag(theta)).
6. Vacuum subtraction (v2 only): for each site the time-evolved vacuum expectation value (same circuit, no X flips) is subtracted from the string-state value; Appendix B tables are these differences (both columns).
7. Error bars: statistical bootstrap (Fig. 14 caption).
- Rescaling rule: not written in this paper. Per the cited Ref. [34] (Farrell et al., App. on ODR): after twirling, <O>_meas = (1 - eta_O) <O>_pred for a Pauli-string observable O; eta_O is estimated per operator from the mitigation circuit (same structure, known noiseless value) as (1 - eta_O) = <O>_mit,meas / <O>_mit,pred, then <O>_phys = <O>_phys,meas / (1 - eta_O). **[derived]** here O would be Z_x Z_{x+1} (P0P1 + P1P0 = (1 - Z_x Z_{x+1})/2), whose reference value is +-1; the paper does not say whether ODR was applied to ZZ or to the projector combination, nor the order of ODR vs vacuum subtraction.

## 10. Observables

- P_{1,x}: link excitation after undoing U(theta) (Fig. 8).
- P_{0,x} P_{1,x+1} + P_{1,x} P_{0,x+1}: in the strong-coupling picture, presence of a quark or antiquark on the site between links x and x+1; measured after applying U^dag(theta) (Figs. 10 upper, 14 upper/centre, 16 upper/centre; Tables I-XVIII, vacuum-subtracted for hardware/tables). (P0P1 + P1P0)/2 tracks meson position and number.
- Totals: sum_x P_{1,x} and sum_x (P0P1 + P1P0) (Fig. 9; the figure actually plots the second divided by 2 - legend "/2" - and both sit near 1).
- Meson number O = (1/2) sum_x (P_{0,x}P_{1,x+1} + P_{1,x}P_{0,x+1}) (number of 01/10 domain walls / 2): Fig. 10 lower, Fig. 14 lower, Fig. 16 lower (hardware plots: vacuum-subtracted, = half the column sums of the tables; Fig. 14's axis label and both captions omit the 1/2).
- Meson-number distribution P(n) from moments, Eq. (10): 1 = sum_{n=1}^{N_max} P(n), <psi|O^k|psi> = sum_{n=1}^{N_max} n^k P(n); N_max from energy / meson mass (length-3 string: energy between 2 and 3 meson masses -> N_max = 2) (Fig. 11). **[derived]** Fig. 11 equals P(1) = 2 - <O>, P(2) = <O> - 1 exactly.
- Vacuum electric energy per staggered site <H_E>/(2L) (Figs. 1, 3) and mass term <H_m>/(2mL) + 1 (Figs. 2, 4).
- Meson dispersion E(p) (Fig. 13; momentum from the phase under translation by one physical site = 2 staggered sites).
- Average fidelity O(theta) (Eq. (7), Fig. 5).

## 11. Tables (Appendix B, v2 only; full contents in section "Appendix C" below)

- Appendix B preamble: tables contain the ibm_torino data; entries are (string state) minus (vacuum state), both Trotter-evolved.
- Tables I-XIII: 12 staggered sites, t = 1.0, 2.0, ..., 13.0 (one table per t), columns x = 0..11, "Classical Simulation" (4 decimals), "ibm_torino" (mean +- error, 3 decimals); caption: expectation of P0,x P1,x+1 + P1,x P0,x+1 at that t, displayed in Fig. 14.
- Tables XIV-XVIII (longtables): 104 staggered sites, t = 1.0..5.0, x = 0..103, same columns; caption: same observable at that t, displayed in Fig. 16.
- Per-table summaries **[derived]** (O = half the column sum; depth from 16n+12; agreement = sites with |ibm - classical| <= 2 sigma):

| Table | N | t | steps | CNOT depth | sites within 2 sigma | max abs dev | O classical | O ibm (+- quad. err) |
|---|---|---|---|---|---|---|---|---|
| I | 12 | 1 | 2 | 44 | 7/12 | 0.014 | 1.1071 | 1.0980 +- 0.0080 |
| II | 12 | 2 | 4 | 76 | 10/12 | 0.028 | 1.4223 | 1.4150 +- 0.0099 |
| III | 12 | 3 | 6 | 108 | 8/12 | 0.039 | 1.6759 | 1.6390 +- 0.0116 |
| IV | 12 | 4 | 8 | 140 | 7/12 | 0.046 | 1.5620 | 1.5470 +- 0.0186 |
| V | 12 | 5 | 10 | 172 | 6/12 | 0.086 | 1.3496 | 1.3305 +- 0.0175 |
| VI | 12 | 6 | 12 | 204 | 6/12 | 0.114 | 1.1596 | 1.1320 +- 0.0231 |
| VII | 12 | 7 | 14 | 236 | 8/12 | 0.243 | 1.1048 | 1.2485 +- 0.0268 |
| VIII | 12 | 8 | 16 | 268 | 7/12 | 0.217 | 1.3135 | 1.3885 +- 0.0323 |
| IX | 12 | 9 | 18 | 300 | 8/12 | 0.215 | 1.4900 | 1.4380 +- 0.1563 |
| X | 12 | 10 | 20 | 332 | 11/12 | 0.433 | 1.4880 | 1.2560 +- 0.3282 |
| XI | 12 | 11 | 22 | 364 | 8/12 | 0.354 | 1.4441 | 1.0555 +- 0.3030 |
| XII | 12 | 12 | 24 | 396 | 4/12 | 0.315 | 1.2985 | 1.2170 +- 0.0534 |
| XIII | 12 | 13 | 26 | 428 | 6/12 | 0.444 | 1.2392 | 1.3925 +- 0.0633 |
| XIV | 104 | 1 | 2 | 44 | 69/104 | 0.250 | 5.5501 | 5.0860 +- 0.1566 |
| XV | 104 | 2 | 4 | 76 | 76/104 | 0.184 | 13.5583 | 13.5615 +- 0.1728 |
| XVI | 104 | 3 | 6 | 108 | 78/104 | 0.137 | 14.9897 | 15.3990 +- 0.1743 |
| XVII | 104 | 4 | 8 | 140 | 60/104 | 0.177 | 8.5931 | 11.4110 +- 0.0744 |
| XVIII | 104 | 5 | 10 | 172 | 61/104 | 0.226 | 3.5679 | 7.2150 +- 0.0921 |

(The hardware O values plotted in Figs. 14/16 are 1.098365, 1.413538, 1.639076, 1.545496, 1.329783, 1.133460, 1.249481, 1.387914, 1.430303, 1.263488, 1.051780, 1.217486, 1.391977 (12 qubits) and 5.090570, 13.563504, 15.398920, 11.414491, 7.219648 (104 qubits), with bootstrap half-widths 0.0167, 0.0180, 0.0121, 0.0261, 0.0128, 0.0238, 0.0260, 0.0282, 0.2633, 0.5500, 0.5937, 0.1804, 0.1170 and 0.2701, 0.3328, 0.2411, 0.1366, 0.1157 **[figure-digitized]**.)

## 12. Figures (v2 numbering; identical in v1)

- Fig. 1 (heavy_trunc_el.pdf): vacuum electric energy <H_E>/(2L) vs g (0.1-2.0) for m = 0.5, 1.0, 1.5, 2.0; 3 physical sites; lines untruncated Eq. (1), points heavy-quark-truncated (gauge field integrated out). Agreement improves with m.
- Fig. 2 (heavy_trunc_chi.pdf): vacuum mass term <H_m>/(2mL) + 1 vs g, same set-up as Fig. 1.
- Fig. 3 (electric_trunc.pdf): <H_E>/(2L) vs m (0.1-2.0) for g = 1.0, 1.5, 2.0; 4 physical sites; lines Eq. (1), points qubit model Eq. (2). E.g. at g = 2, m = 1: 0.04075 (Eq. 2) vs 0.04624 (Eq. 1) **[figure-digitized]**.
- Fig. 4 (chi_trunc.pdf): <H_m>/(2mL) + 1 vs m, same set-up as Fig. 3 (g = 2, m = 1: 0.05433 vs 0.06479 **[figure-digitized]**).
- Fig. 5 (overlap_G2_M1.pdf): average fidelity O(L) (Eq. (7)) of SC2-VQE vs L = 2..10, g = 2, m = 1, PBC; teal points/line = optimum, purple line = exponential fit excluding L = 2 (caption calls it "orange"). y range 0.99874-0.99906; maximum at L = 3 (0.99900), decreasing to 0.99873 at L = 10. This is the only fidelity/overlap figure: fidelity vs system size, NOT vs time or circuit depth; no fidelity-vs-time or vs-depth figure exists in the paper.
- Fig. 6 (theta1_G2_M1.pdf): optimal theta_1 vs L (teal), exponential fit (purple), its L -> infinity value (green line, 0.178134), effective theta_1 from Eq. (8) (black, L = 2..7).
- Fig. 7 (theta2_G2_M1.pdf): same for theta_2 (green line 0.078667).
- Fig. 8 (string1_P1Ev.pdf): heatmap of <P_{1,x}> vs x (20 staggered sites) and t (0-40, step 0.5), length-1 string at the centre, g = 2, m = 1; colour scale 0-1; excitation spreads in both directions.
- Fig. 9 (string1_TotalP1Ev.pdf): sum_x <P_{1,x}> (teal) and sum_x <P0P1+P1P0>/2 (purple) vs t (0-40) for the length-1 string, 20 sites; y axis "<O>" from 1.0000 to 1.0020; fluctuations <= 0.0023 (single meson, no breaking).
- Fig. 10 (string3_p1p0.pdf + string3_TotalP1Ev.pdf): upper heatmap of <P0,xP1,x+1 + P1,xP0,x+1> vs x (20 sites) and t (0-40) for a length-3 string; lower <O> vs t: rises from 1 to 1.639 at t = 3, minimum 1.182 at t = 6, damped oscillations around ~1.38 at late times.
- Fig. 11 (prob_plot.pdf): P(1) (teal) and P(2) (purple) vs t (0-40), length-3 string, 20 sites, from Eq. (10) with N_max = 2; P(2) peaks at 0.639 (t = 3).
- Fig. 12 (PXPCircuit1/2.pdf): the two 3-qubit, 4-CNOT circuits (see Sec. 7). Caption formula lacks parentheses.
- Fig. 13 (meson_dispersion.pdf): single-meson E(p) vs p in [-pi, pi], 10 physical sites, g = 2, m = 1; E(0) = 3.744983, E(+-pi) = 4.015082 **[figure-digitized]**.
- Fig. 14 (quark_evolution_ibm_L12.pdf + meson_number_ibm_L12.pdf): 12 staggered sites. Upper: classical heatmap of the (vacuum-subtracted) observable vs x = 0..11 and t; centre: error-mitigated ibm_torino heatmap; lower: meson number (classical purple line, ibm_torino teal points with bootstrap error bars) vs t = 0..13. **[derived from decoding the raster]** each heatmap has 13 rows = t = 1..13 drawn over a 0-12 axis, and the ibm_torino panel appears to use its own colour normalisation (vmin ~ -0.16), so the single colour bar (about -0.007 to 1.0) is exact only for the classical panel.
- Fig. 15 (torino_lattice_circuit.pdf): ibm_torino coupling map with the 104 used qubits (green) forming a closed loop; unused qubits grey.
- Fig. 16 (quark_evolution_ibm_L104.pdf + meson_number_ibm_L104.pdf): 104 staggered sites, string of 41 links. Upper classical heatmap, centre ibm_torino heatmap (5 rows, t = 1..5, x = 0..103), lower meson number vs t = 0..5 (axis label "1/2 sum_x ..."), classical purple line, ibm_torino teal points with error bars (half-widths 0.12-0.33; the Fig. 16 caption does not say how they were computed).
- Small "C"/"Q" badge icons appear in several panels (classical vs quantum result markers); they carry no data.

## 13. Maximum depth / time with agreement

- Stated (12 qubits): with mitigation, string-breaking dynamics accurate up to about t = 6 (12 steps), CNOT depth 204; enough to see the initial oscillations of the meson number but not asymptotic times; until about t = 13 (26 steps, CNOT depth 428) some qualitative features survive but quantitative accuracy is lost.
- Stated (104 qubits): initial oscillations reproduced accurately; asymptotic times not reachable; maximum CNOT depth 172 (10 steps, t = 5) with 8944 CNOTs. No explicit agreement time/depth given.
- **[derived]** From Tables XIV-XVIII / Fig. 16 (plotted bootstrap half-widths): meson number is 0.46 low at t = 1 (5.09 +- 0.27 vs 5.55, ~1.7 sigma), agrees at t = 2 (13.56 +- 0.33 vs 13.56), is 0.41 high at t = 3 (15.40 +- 0.24 vs 14.99, ~1.7 sigma), but is far off at t = 4 (11.41 +- 0.14 vs 8.59) and t = 5 (7.22 +- 0.12 vs 3.57): agreement up to ~t = 3 (6 steps, CNOT depth 108 by the 16n+12 model). For 12 qubits the meson number is within ~1.6 sigma of the classical value for t <= 6 except t = 3 (3.0 sigma), whereas individual string-centre sites already deviate by ~0.1 at t = 6 (e.g. x = 6: 0.216 +- 0.012 vs 0.1018).

## 14. Code / data availability

- Neither version has a code- or data-availability statement. No repository URL appears in the paper, the arXiv abs page, or web searches (GitHub/Zenodo/GitLab/figshare/paperswithcode) as of 2026-11-04.
- Data released: Appendix B tables (v2 only) - all hardware and corresponding classical values for Figs. 14 and 16 at integer times.
- arXiv source tarballs contain only TeX, bibliography and figure files; `PXPCircuit.tex` (v1) is the qcircuit source of the upper circuit of Fig. 12. No circuit files (QASM/qpy) or scripts.

## 15. Unresolved / ambiguous

(See the list in the structured output; repeated here.)
1. Parameter naming: Eq. (3) uses theta_0, theta_1; text and Figs. 6-7 use theta_1, theta_2; mapping not stated.
2. No numerical optimised angles printed; which angles were loaded for the 12-qubit run (theta(L=6)?) and the 104-qubit run (infinite-volume limit vs fit at L=52; theta_2 differs 0.0787 vs 0.0806) not stated.
3. Optimiser, initial guesses, convergence criteria for SC2-VQE not stated.
4. Whether quoted CNOT depths include U(theta) and U^dag(theta) is not stated explicitly (numbers fit 16n + 12 if they do); the per-step depth 16 and per-step CNOT count are not stated; native-gate (CZ/ECR) and transpiled depths not given.
5. ODR details: which operators are rescaled (ZZ vs projector), whether separate references for string and vacuum circuits, shot/twirl budget for reference circuits, order of ODR vs vacuum subtraction; rescaling formula only via Ref. [34].
6. Whether "80 twirls x 8000 shots per time slice" applies per circuit (string/vacuum/reference) and also to the 104-qubit run.
7. Whether qubit-assignment randomisation was used for the 104-qubit run; the 12-qubit physical layout.
8. Classical simulation method for the 104-qubit reference (MPS? exact Trotter circuit?) and whether the 20-site classical runs (Figs. 8-11) used exact or Trotterized evolution, and their boundary conditions.
9. Boundary conditions of Figs. 1-4.
10. Run dates, backend calibration, Qiskit / runtime versions, transpiler settings, DD timing.
11. Error bars for the 104-qubit hardware points (Fig. 16 caption does not mention the bootstrap; table errors given).
12. Figure inconsistencies: Fig. 5 caption "orange" vs purple fit line; Fig. 9 caption/text say sum of P0P1+P1P0 fluctuates around 2 while the plot shows it divided by 2; Fig. 14 axis label/captions omit the 1/2 of the plotted meson number; heatmap t-axis extents (13 rows on 0-12) and separate colour normalisation of hardware panels.
13. Notational overload: "m" is used for the meson mass in the N_max argument (energy between 2m and 3m) while m is the quark mass elsewhere.
14. The Magnus estimate Eq. (5) gives -0.707 for the P1YP1 coefficient at g = 2, m = 1 (energy denominator 3/8 g^2 - 2m = -0.5), far from the optimised ~0.08-0.11; the paper does not comment.
15. The journal version of record (PRD 111, 054501) could not be read (APS 403); its content may differ from arXiv v2 (Crossref lists 98 references vs 114 in v2).


---

## Appendix C. Full contents of Tables I-XVIII (Appendix B of arXiv v2), transcribed programmatically from the TeX source

Values exactly as printed (classical: 4 decimals; ibm_torino: mean +- error as printed, including "-0.0"). Both columns are string-minus-vacuum differences.

### Table I (Appendix B) -- t = 1.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 1.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0001 | 0.004 +- 0.004 |
| 1 | -0.0004 | 0.014 +- 0.004 |
| 2 | -0.0017 | 0.011 +- 0.005 |
| 3 | -0.0059 | 0.002 +- 0.005 |
| 4 | -0.0096 | -0.007 +- 0.005 |
| 5 | 0.9861 | 0.98 +- 0.004 |
| 6 | 0.1358 | 0.124 +- 0.005 |
| 7 | 0.1347 | 0.121 +- 0.006 |
| 8 | 0.9821 | 0.976 +- 0.004 |
| 9 | -0.0085 | -0.016 +- 0.004 |
| 10 | 0.0004 | -0.01 +- 0.005 |
| 11 | 0.0011 | -0.003 +- 0.004 |

### Table II (Appendix B) -- t = 2.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 2.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0001 | 0.001 +- 0.006 |
| 1 | -0.0003 | -0.008 +- 0.004 |
| 2 | 0.0003 | -0.003 +- 0.003 |
| 3 | -0.002 | 0.007 +- 0.006 |
| 4 | -0.0027 | -0.013 +- 0.006 |
| 5 | 0.9865 | 0.975 +- 0.006 |
| 6 | 0.439 | 0.456 +- 0.009 |
| 7 | 0.4398 | 0.439 +- 0.007 |
| 8 | 0.9881 | 0.96 +- 0.004 |
| 9 | -0.0033 | -0.008 +- 0.005 |
| 10 | -0.0023 | 0.014 +- 0.005 |
| 11 | 0.0016 | 0.01 +- 0.005 |

### Table III (Appendix B) -- t = 3.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 3.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0001 | 0.001 +- 0.004 |
| 1 | -0.0001 | -0.0 +- 0.006 |
| 2 | 0.0005 | -0.001 +- 0.005 |
| 3 | 0.0009 | -0.0 +- 0.006 |
| 4 | 0.0166 | -0.0 +- 0.008 |
| 5 | 0.9984 | 0.986 +- 0.006 |
| 6 | 0.6597 | 0.669 +- 0.012 |
| 7 | 0.6598 | 0.663 +- 0.007 |
| 8 | 0.9981 | 0.959 +- 0.008 |
| 9 | 0.0169 | 0.0 +- 0.005 |
| 10 | 0.0009 | 0.0 +- 0.004 |
| 11 | 0.0 | 0.001 +- 0.005 |

### Table IV (Appendix B) -- t = 4.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 4.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0026 | -0.001 +- 0.008 |
| 1 | -0.0015 | -0.004 +- 0.01 |
| 2 | -0.0005 | 0.0 +- 0.009 |
| 3 | -0.0019 | -0.0 +- 0.01 |
| 4 | 0.0226 | -0.0 +- 0.011 |
| 5 | 0.9782 | 0.954 +- 0.009 |
| 6 | 0.5672 | 0.596 +- 0.013 |
| 7 | 0.5683 | 0.614 +- 0.01 |
| 8 | 0.9782 | 0.948 +- 0.016 |
| 9 | 0.019 | -0.022 +- 0.009 |
| 10 | -0.0029 | 0.007 +- 0.012 |
| 11 | -0.0001 | 0.002 +- 0.009 |

### Table V (Appendix B) -- t = 5.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 5.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0003 | -0.002 +- 0.011 |
| 1 | 0.0019 | -0.0 +- 0.009 |
| 2 | -0.0002 | -0.0 +- 0.009 |
| 3 | 0.0007 | -0.0 +- 0.009 |
| 4 | 0.046 | -0.0 +- 0.014 |
| 5 | 0.9886 | 0.951 +- 0.008 |
| 6 | 0.3149 | 0.383 +- 0.009 |
| 7 | 0.3069 | 0.393 +- 0.01 |
| 8 | 0.9866 | 0.936 +- 0.009 |
| 9 | 0.0522 | -0.001 +- 0.01 |
| 10 | 0.0026 | 0.001 +- 0.011 |
| 11 | -0.0007 | -0.0 +- 0.011 |

### Table VI (Appendix B) -- t = 6.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 6.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0004 | -0.0 +- 0.01 |
| 1 | 0.0003 | 0.0 +- 0.014 |
| 2 | 0.0003 | -0.003 +- 0.013 |
| 3 | 0.0051 | 0.0 +- 0.016 |
| 4 | 0.0641 | 0.001 +- 0.013 |
| 5 | 0.9875 | 0.922 +- 0.009 |
| 6 | 0.1018 | 0.216 +- 0.012 |
| 7 | 0.0983 | 0.197 +- 0.015 |
| 8 | 0.986 | 0.931 +- 0.019 |
| 9 | 0.0677 | -0.0 +- 0.012 |
| 10 | 0.007 | -0.0 +- 0.015 |
| 11 | 0.0007 | -0.0 +- 0.008 |

### Table VII (Appendix B) -- t = 7.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 7.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0029 | -0.001 +- 0.012 |
| 1 | 0.0 | 0.0 +- 0.014 |
| 2 | 0.0038 | -0.0 +- 0.018 |
| 3 | 0.0107 | 0.001 +- 0.015 |
| 4 | 0.0584 | 0.0 +- 0.018 |
| 5 | 0.9611 | 0.947 +- 0.012 |
| 6 | 0.0721 | 0.295 +- 0.015 |
| 7 | 0.0718 | 0.315 +- 0.011 |
| 8 | 0.9617 | 0.94 +- 0.018 |
| 9 | 0.0607 | -0.0 +- 0.014 |
| 10 | 0.0059 | 0.0 +- 0.019 |
| 11 | 0.0005 | -0.0 +- 0.017 |

### Table VIII (Appendix B) -- t = 8.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 8.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0008 | 0.0 +- 0.017 |
| 1 | -0.0003 | -0.0 +- 0.018 |
| 2 | 0.0014 | 0.0 +- 0.024 |
| 3 | 0.0148 | 0.001 +- 0.02 |
| 4 | 0.0772 | -0.007 +- 0.015 |
| 5 | 0.9674 | 0.938 +- 0.016 |
| 6 | 0.2567 | 0.474 +- 0.019 |
| 7 | 0.257 | 0.474 +- 0.02 |
| 8 | 0.967 | 0.897 +- 0.016 |
| 9 | 0.075 | 0.0 +- 0.021 |
| 10 | 0.012 | 0.0 +- 0.017 |
| 11 | -0.0004 | 0.0 +- 0.019 |

### Table IX (Appendix B) -- t = 9.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 9.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0008 | 0.036 +- 0.162 |
| 1 | 0.0004 | 0.005 +- 0.031 |
| 2 | 0.0021 | 0.001 +- 0.146 |
| 3 | 0.0189 | 0.0 +- 0.047 |
| 4 | 0.0927 | -0.005 +- 0.04 |
| 5 | 0.9569 | 0.806 +- 0.027 |
| 6 | 0.4175 | 0.632 +- 0.047 |
| 7 | 0.4173 | 0.578 +- 0.035 |
| 8 | 0.9553 | 0.886 +- 0.055 |
| 9 | 0.0934 | -0.0 +- 0.118 |
| 10 | 0.0216 | 0.016 +- 0.139 |
| 11 | 0.0031 | -0.079 +- 0.07 |

### Table X (Appendix B) -- t = 10.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 10.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0022 | 0.019 +- 0.24 |
| 1 | 0.0047 | -0.027 +- 0.099 |
| 2 | 0.0037 | -0.009 +- 0.156 |
| 3 | 0.0226 | 0.06 +- 0.137 |
| 4 | 0.1016 | 0.11 +- 0.024 |
| 5 | 0.9353 | 0.754 +- 0.042 |
| 6 | 0.4249 | 0.536 +- 0.113 |
| 7 | 0.4242 | 0.422 +- 0.08 |
| 8 | 0.9341 | 0.501 +- 0.287 |
| 9 | 0.1 | 0.008 +- 0.091 |
| 10 | 0.0215 | 0.129 +- 0.267 |
| 11 | 0.0012 | 0.009 +- 0.37 |

### Table XI (Appendix B) -- t = 11.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 11.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0008 | -0.161 +- 0.141 |
| 1 | -0.0004 | 0.073 +- 0.119 |
| 2 | 0.004 | 0.017 +- 0.129 |
| 3 | 0.0375 | 0.0 +- 0.219 |
| 4 | 0.1421 | 0.016 +- 0.101 |
| 5 | 0.939 | 0.893 +- 0.178 |
| 6 | 0.3249 | 0.494 +- 0.042 |
| 7 | 0.3256 | 0.284 +- 0.286 |
| 8 | 0.9379 | 0.584 +- 0.075 |
| 9 | 0.1387 | -0.001 +- 0.041 |
| 10 | 0.036 | 0.009 +- 0.365 |
| 11 | 0.0037 | -0.097 +- 0.05 |

### Table XII (Appendix B) -- t = 12.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 12.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0018 | -0.108 +- 0.034 |
| 1 | 0.0018 | 0.005 +- 0.023 |
| 2 | 0.0068 | 0.0 +- 0.038 |
| 3 | 0.0444 | 0.001 +- 0.019 |
| 4 | 0.1437 | 0.006 +- 0.025 |
| 5 | 0.914 | 0.758 +- 0.018 |
| 6 | 0.1838 | 0.499 +- 0.037 |
| 7 | 0.1841 | 0.499 +- 0.022 |
| 8 | 0.9198 | 0.792 +- 0.033 |
| 9 | 0.1469 | 0.0 +- 0.028 |
| 10 | 0.0426 | 0.004 +- 0.045 |
| 11 | 0.0073 | -0.022 +- 0.035 |

### Table XIII (Appendix B) -- t = 13.0, 12 staggered sites (Fig. 14)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 13.0, as shown in Fig. 14; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0007 | -0.021 +- 0.046 |
| 1 | -0.0015 | -0.0 +- 0.04 |
| 2 | 0.0094 | -0.002 +- 0.038 |
| 3 | 0.0558 | 0.011 +- 0.033 |
| 4 | 0.1479 | 0.004 +- 0.025 |
| 5 | 0.8858 | 0.859 +- 0.032 |
| 6 | 0.1364 | 0.47 +- 0.039 |
| 7 | 0.1387 | 0.583 +- 0.028 |
| 8 | 0.8898 | 0.817 +- 0.036 |
| 9 | 0.1488 | 0.002 +- 0.053 |
| 10 | 0.0564 | -0.0 +- 0.026 |
| 11 | 0.0116 | 0.062 +- 0.032 |

### Table XIV (Appendix B) -- t = 1.0, 104 staggered sites (Fig. 16)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 1.0, as shown in Fig. 16; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0007 | 0.048 +- 0.007 |
| 1 | 0.0016 | -0.007 +- 0.01 |
| 2 | 0.0006 | -0.017 +- 0.006 |
| 3 | -0.001 | -0.009 +- 0.008 |
| 4 | 0.0013 | 0.011 +- 0.008 |
| 5 | 0.0029 | 0.009 +- 0.003 |
| 6 | 0.0004 | 0.001 +- 0.01 |
| 7 | -0.0007 | -0.062 +- 0.04 |
| 8 | 0.0001 | -0.054 +- 0.004 |
| 9 | -0.0002 | 0.065 +- 0.061 |
| 10 | -0.001 | 0.094 +- 0.008 |
| 11 | -0.0029 | 0.005 +- 0.005 |
| 12 | -0.0033 | 0.006 +- 0.006 |
| 13 | -0.0007 | 0.012 +- 0.005 |
| 14 | -0.0028 | -0.0 +- 0.004 |
| 15 | -0.0036 | 0.012 +- 0.006 |
| 16 | -0.0002 | 0.001 +- 0.008 |
| 17 | 0.001 | 0.001 +- 0.007 |
| 18 | 0.0014 | 0.001 +- 0.006 |
| 19 | 0.0018 | 0.006 +- 0.004 |
| 20 | 0.0004 | -0.01 +- 0.006 |
| 21 | -0.0007 | -0.012 +- 0.005 |
| 22 | -0.0012 | 0.008 +- 0.004 |
| 23 | -0.003 | -0.006 +- 0.007 |
| 24 | -0.0016 | -0.014 +- 0.007 |
| 25 | 0.0005 | -0.055 +- 0.058 |
| 26 | 0.0008 | -0.049 +- 0.006 |
| 27 | -0.003 | -0.062 +- 0.052 |
| 28 | -0.0106 | -0.072 +- 0.007 |
| 29 | 0.9832 | 0.97 +- 0.01 |
| 30 | 0.1198 | 0.112 +- 0.015 |
| 31 | 0.2491 | 0.167 +- 0.06 |
| 32 | 0.2366 | -0.013 +- 0.053 |
| 33 | 0.2324 | 0.036 +- 0.066 |
| 34 | 0.232 | 0.131 +- 0.013 |
| 35 | 0.2273 | 0.186 +- 0.009 |
| 36 | 0.23 | 0.174 +- 0.04 |
| 37 | 0.2332 | 0.168 +- 0.011 |
| 38 | 0.2331 | 0.256 +- 0.056 |
| 39 | 0.236 | 0.252 +- 0.012 |
| 40 | 0.2358 | 0.213 +- 0.015 |
| 41 | 0.2309 | 0.233 +- 0.032 |
| 42 | 0.2277 | 0.237 +- 0.048 |
| 43 | 0.226 | 0.326 +- 0.072 |
| 44 | 0.2356 | 0.276 +- 0.009 |
| 45 | 0.2388 | 0.194 +- 0.041 |
| 46 | 0.2349 | 0.191 +- 0.013 |
| 47 | 0.2369 | 0.247 +- 0.065 |
| 48 | 0.2351 | 0.222 +- 0.011 |
| 49 | 0.2374 | 0.223 +- 0.07 |
| 50 | 0.235 | 0.213 +- 0.036 |
| 51 | 0.2357 | 0.232 +- 0.043 |
| 52 | 0.2363 | 0.235 +- 0.034 |
| 53 | 0.2379 | 0.16 +- 0.013 |
| 54 | 0.2444 | 0.208 +- 0.041 |
| 55 | 0.2349 | 0.206 +- 0.01 |
| 56 | 0.2295 | 0.196 +- 0.058 |
| 57 | 0.2285 | 0.19 +- 0.011 |
| 58 | 0.2298 | 0.209 +- 0.009 |
| 59 | 0.2414 | 0.235 +- 0.012 |
| 60 | 0.242 | 0.285 +- 0.045 |
| 61 | 0.2342 | 0.295 +- 0.01 |
| 62 | 0.2342 | 0.212 +- 0.009 |
| 63 | 0.234 | 0.193 +- 0.018 |
| 64 | 0.2334 | 0.241 +- 0.014 |
| 65 | 0.2347 | 0.244 +- 0.009 |
| 66 | 0.2404 | 0.259 +- 0.011 |
| 67 | 0.2367 | 0.265 +- 0.009 |
| 68 | 0.2415 | 0.189 +- 0.035 |
| 69 | 0.1207 | 0.064 +- 0.005 |
| 70 | 0.9837 | 0.994 +- 0.006 |
| 71 | -0.0074 | -0.004 +- 0.004 |
| 72 | -0.0036 | -0.011 +- 0.007 |
| 73 | -0.0009 | 0.006 +- 0.034 |
| 74 | -0.0001 | -0.0 +- 0.046 |
| 75 | -0.0015 | -0.036 +- 0.004 |
| 76 | -0.0001 | 0.004 +- 0.004 |
| 77 | -0.0004 | 0.003 +- 0.009 |
| 78 | 0.0008 | 0.003 +- 0.004 |
| 79 | 0.0006 | -0.028 +- 0.005 |
| 80 | 0.0012 | 0.002 +- 0.01 |
| 81 | 0.0029 | -0.001 +- 0.005 |
| 82 | -0.0001 | -0.002 +- 0.007 |
| 83 | -0.0007 | -0.054 +- 0.047 |
| 84 | 0.0017 | -0.064 +- 0.005 |
| 85 | 0.001 | 0.042 +- 0.054 |
| 86 | -0.0002 | 0.065 +- 0.008 |
| 87 | -0.0005 | 0.025 +- 0.05 |
| 88 | -0.0007 | 0.019 +- 0.006 |
| 89 | -0.0014 | -0.057 +- 0.05 |
| 90 | -0.0002 | -0.061 +- 0.006 |
| 91 | 0.0008 | 0.009 +- 0.011 |
| 92 | -0.0001 | 0.037 +- 0.05 |
| 93 | -0.0022 | 0.133 +- 0.068 |
| 94 | -0.0019 | 0.094 +- 0.004 |
| 95 | 0.0003 | -0.0 +- 0.006 |
| 96 | 0.0 | 0.003 +- 0.06 |
| 97 | 0.0019 | -0.003 +- 0.012 |
| 98 | 0.0025 | 0.054 +- 0.047 |
| 99 | -0.0022 | 0.058 +- 0.008 |
| 100 | -0.003 | -0.013 +- 0.061 |
| 101 | 0.0 | -0.009 +- 0.006 |
| 102 | -0.0019 | -0.021 +- 0.04 |
| 103 | -0.0021 | 0.002 +- 0.05 |

### Table XV (Appendix B) -- t = 2.0, 104 staggered sites (Fig. 16)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 2.0, as shown in Fig. 16; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0013 | -0.003 +- 0.007 |
| 1 | 0.0002 | 0.022 +- 0.016 |
| 2 | 0.0004 | 0.018 +- 0.01 |
| 3 | -0.0001 | -0.016 +- 0.01 |
| 4 | 0.0001 | -0.035 +- 0.031 |
| 5 | 0.0003 | -0.055 +- 0.051 |
| 6 | 0.0029 | 0.002 +- 0.01 |
| 7 | 0.0026 | 0.018 +- 0.014 |
| 8 | 0.0011 | -0.044 +- 0.013 |
| 9 | -0.0008 | 0.01 +- 0.015 |
| 10 | -0.0015 | -0.015 +- 0.024 |
| 11 | -0.0013 | -0.005 +- 0.015 |
| 12 | -0.0026 | 0.05 +- 0.066 |
| 13 | -0.0011 | 0.047 +- 0.017 |
| 14 | 0.0013 | -0.015 +- 0.061 |
| 15 | -0.0003 | -0.004 +- 0.013 |
| 16 | -0.0005 | 0.015 +- 0.01 |
| 17 | 0.0009 | 0.004 +- 0.009 |
| 18 | 0.0017 | -0.024 +- 0.009 |
| 19 | 0.0015 | -0.021 +- 0.006 |
| 20 | 0.0009 | -0.04 +- 0.013 |
| 21 | 0.0011 | -0.053 +- 0.052 |
| 22 | 0.0005 | -0.018 +- 0.009 |
| 23 | 0.0004 | 0.008 +- 0.028 |
| 24 | -0.0003 | -0.011 +- 0.051 |
| 25 | 0.001 | -0.028 +- 0.017 |
| 26 | 0.0007 | 0.072 +- 0.04 |
| 27 | -0.0011 | 0.062 +- 0.01 |
| 28 | -0.0026 | -0.001 +- 0.009 |
| 29 | 0.9857 | 0.98 +- 0.008 |
| 30 | 0.3587 | 0.377 +- 0.011 |
| 31 | 0.6821 | 0.662 +- 0.02 |
| 32 | 0.6297 | 0.653 +- 0.061 |
| 33 | 0.634 | 0.687 +- 0.062 |
| 34 | 0.644 | 0.616 +- 0.074 |
| 35 | 0.6415 | 0.525 +- 0.048 |
| 36 | 0.6405 | 0.53 +- 0.02 |
| 37 | 0.6445 | 0.633 +- 0.024 |
| 38 | 0.6347 | 0.668 +- 0.014 |
| 39 | 0.6418 | 0.629 +- 0.015 |
| 40 | 0.6421 | 0.649 +- 0.016 |
| 41 | 0.6402 | 0.682 +- 0.014 |
| 42 | 0.6396 | 0.648 +- 0.008 |
| 43 | 0.6423 | 0.573 +- 0.022 |
| 44 | 0.6467 | 0.504 +- 0.083 |
| 45 | 0.6449 | 0.484 +- 0.025 |
| 46 | 0.6388 | 0.754 +- 0.049 |
| 47 | 0.6336 | 0.818 +- 0.022 |
| 48 | 0.6401 | 0.638 +- 0.022 |
| 49 | 0.6374 | 0.614 +- 0.039 |
| 50 | 0.64 | 0.663 +- 0.022 |
| 51 | 0.6445 | 0.593 +- 0.015 |
| 52 | 0.638 | 0.66 +- 0.045 |
| 53 | 0.6432 | 0.638 +- 0.024 |
| 54 | 0.6466 | 0.63 +- 0.069 |
| 55 | 0.643 | 0.629 +- 0.022 |
| 56 | 0.6431 | 0.638 +- 0.042 |
| 57 | 0.6425 | 0.638 +- 0.013 |
| 58 | 0.6431 | 0.666 +- 0.022 |
| 59 | 0.6369 | 0.702 +- 0.024 |
| 60 | 0.6423 | 0.679 +- 0.022 |
| 61 | 0.6414 | 0.654 +- 0.019 |
| 62 | 0.6406 | 0.624 +- 0.014 |
| 63 | 0.6444 | 0.631 +- 0.011 |
| 64 | 0.6456 | 0.611 +- 0.015 |
| 65 | 0.648 | 0.633 +- 0.041 |
| 66 | 0.6413 | 0.692 +- 0.057 |
| 67 | 0.6327 | 0.71 +- 0.073 |
| 68 | 0.6828 | 0.801 +- 0.063 |
| 69 | 0.3604 | 0.282 +- 0.03 |
| 70 | 0.9874 | 0.902 +- 0.024 |
| 71 | -0.0003 | 0.026 +- 0.009 |
| 72 | 0.0007 | 0.005 +- 0.01 |
| 73 | -0.0019 | 0.003 +- 0.01 |
| 74 | -0.0027 | -0.009 +- 0.008 |
| 75 | -0.0012 | -0.02 +- 0.01 |
| 76 | -0.001 | -0.021 +- 0.01 |
| 77 | -0.0011 | -0.005 +- 0.072 |
| 78 | -0.0003 | 0.014 +- 0.011 |
| 79 | 0.0016 | -0.053 +- 0.056 |
| 80 | 0.002 | -0.079 +- 0.011 |
| 81 | 0.0005 | -0.016 +- 0.006 |
| 82 | 0.0009 | 0.006 +- 0.007 |
| 83 | 0.0019 | -0.005 +- 0.012 |
| 84 | 0.0001 | 0.005 +- 0.01 |
| 85 | -0.0002 | -0.017 +- 0.068 |
| 86 | -0.0001 | -0.018 +- 0.054 |
| 87 | -0.0018 | 0.098 +- 0.025 |
| 88 | 0.0016 | 0.042 +- 0.076 |
| 89 | 0.0013 | 0.04 +- 0.013 |
| 90 | -0.0034 | -0.008 +- 0.005 |
| 91 | -0.0025 | -0.014 +- 0.013 |
| 92 | -0.0004 | -0.008 +- 0.011 |
| 93 | -0.0016 | -0.004 +- 0.011 |
| 94 | -0.0026 | 0.068 +- 0.1 |
| 95 | -0.002 | 0.077 +- 0.012 |
| 96 | -0.0004 | 0.066 +- 0.043 |
| 97 | -0.0005 | 0.03 +- 0.019 |
| 98 | -0.0004 | -0.034 +- 0.008 |
| 99 | -0.0001 | -0.005 +- 0.013 |
| 100 | 0.0002 | -0.013 +- 0.016 |
| 101 | -0.0011 | 0.009 +- 0.016 |
| 102 | -0.0024 | 0.024 +- 0.011 |
| 103 | -0.001 | -0.001 +- 0.009 |

### Table XVI (Appendix B) -- t = 3.0, 104 staggered sites (Fig. 16)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 3.0, as shown in Fig. 16; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | 0.0013 | 0.0 +- 0.025 |
| 1 | 0.0004 | 0.001 +- 0.017 |
| 2 | 0.0002 | 0.059 +- 0.064 |
| 3 | 0.0005 | 0.057 +- 0.021 |
| 4 | 0.0003 | 0.001 +- 0.01 |
| 5 | -0.0001 | -0.013 +- 0.072 |
| 6 | -0.0002 | -0.04 +- 0.051 |
| 7 | 0.0 | 0.03 +- 0.034 |
| 8 | 0.0003 | 0.001 +- 0.057 |
| 9 | 0.0 | -0.022 +- 0.049 |
| 10 | 0.0001 | -0.01 +- 0.016 |
| 11 | 0.0004 | -0.018 +- 0.021 |
| 12 | 0.0005 | 0.007 +- 0.009 |
| 13 | 0.0006 | 0.002 +- 0.017 |
| 14 | 0.0003 | 0.024 +- 0.051 |
| 15 | 0.0004 | 0.004 +- 0.029 |
| 16 | 0.0001 | -0.003 +- 0.042 |
| 17 | 0.0 | 0.028 +- 0.009 |
| 18 | 0.0 | -0.0 +- 0.013 |
| 19 | -0.0003 | 0.001 +- 0.01 |
| 20 | 0.0002 | -0.008 +- 0.012 |
| 21 | -0.0001 | 0.018 +- 0.049 |
| 22 | -0.0001 | 0.037 +- 0.017 |
| 23 | -0.0003 | -0.021 +- 0.05 |
| 24 | -0.0003 | -0.028 +- 0.014 |
| 25 | 0.0006 | 0.002 +- 0.01 |
| 26 | 0.0008 | 0.0 +- 0.003 |
| 27 | 0.0007 | -0.015 +- 0.042 |
| 28 | 0.0148 | -0.032 +- 0.011 |
| 29 | 0.9991 | 0.923 +- 0.011 |
| 30 | 0.4492 | 0.485 +- 0.019 |
| 31 | 0.8023 | 0.878 +- 0.024 |
| 32 | 0.6948 | 0.788 +- 0.014 |
| 33 | 0.7111 | 0.798 +- 0.017 |
| 34 | 0.71 | 0.735 +- 0.05 |
| 35 | 0.7116 | 0.807 +- 0.033 |
| 36 | 0.7058 | 0.778 +- 0.085 |
| 37 | 0.7096 | 0.696 +- 0.018 |
| 38 | 0.7104 | 0.723 +- 0.021 |
| 39 | 0.7066 | 0.747 +- 0.019 |
| 40 | 0.7142 | 0.753 +- 0.015 |
| 41 | 0.7076 | 0.735 +- 0.019 |
| 42 | 0.7122 | 0.762 +- 0.052 |
| 43 | 0.7155 | 0.674 +- 0.025 |
| 44 | 0.7087 | 0.759 +- 0.06 |
| 45 | 0.7075 | 0.791 +- 0.022 |
| 46 | 0.7136 | 0.702 +- 0.023 |
| 47 | 0.719 | 0.741 +- 0.028 |
| 48 | 0.7136 | 0.667 +- 0.085 |
| 49 | 0.7116 | 0.641 +- 0.06 |
| 50 | 0.705 | 0.608 +- 0.026 |
| 51 | 0.7089 | 0.65 +- 0.048 |
| 52 | 0.7096 | 0.674 +- 0.026 |
| 53 | 0.7009 | 0.703 +- 0.069 |
| 54 | 0.7056 | 0.724 +- 0.03 |
| 55 | 0.6979 | 0.71 +- 0.044 |
| 56 | 0.6934 | 0.608 +- 0.016 |
| 57 | 0.7038 | 0.731 +- 0.02 |
| 58 | 0.7046 | 0.788 +- 0.037 |
| 59 | 0.7033 | 0.719 +- 0.02 |
| 60 | 0.711 | 0.734 +- 0.016 |
| 61 | 0.7081 | 0.729 +- 0.016 |
| 62 | 0.7039 | 0.712 +- 0.048 |
| 63 | 0.6975 | 0.756 +- 0.021 |
| 64 | 0.6994 | 0.694 +- 0.023 |
| 65 | 0.7156 | 0.756 +- 0.078 |
| 66 | 0.714 | 0.736 +- 0.034 |
| 67 | 0.6869 | 0.801 +- 0.05 |
| 68 | 0.7941 | 0.931 +- 0.017 |
| 69 | 0.4501 | 0.523 +- 0.026 |
| 70 | 0.9984 | 0.92 +- 0.01 |
| 71 | 0.0128 | 0.0 +- 0.011 |
| 72 | 0.0013 | -0.009 +- 0.017 |
| 73 | 0.0003 | -0.046 +- 0.013 |
| 74 | 0.0 | 0.02 +- 0.034 |
| 75 | 0.0004 | 0.027 +- 0.016 |
| 76 | 0.0007 | 0.049 +- 0.058 |
| 77 | -0.0004 | 0.078 +- 0.017 |
| 78 | -0.0006 | -0.002 +- 0.025 |
| 79 | -0.0005 | -0.005 +- 0.011 |
| 80 | -0.0001 | 0.005 +- 0.028 |
| 81 | 0.0005 | 0.028 +- 0.011 |
| 82 | 0.0001 | 0.013 +- 0.018 |
| 83 | -0.0001 | -0.001 +- 0.016 |
| 84 | 0.0002 | -0.014 +- 0.015 |
| 85 | 0.0002 | 0.023 +- 0.06 |
| 86 | 0.0001 | 0.044 +- 0.008 |
| 87 | 0.0001 | -0.0 +- 0.013 |
| 88 | -0.0003 | -0.012 +- 0.008 |
| 89 | -0.0004 | -0.001 +- 0.017 |
| 90 | -0.0001 | -0.002 +- 0.017 |
| 91 | -0.0002 | 0.011 +- 0.024 |
| 92 | -0.0005 | -0.012 +- 0.018 |
| 93 | -0.0006 | -0.017 +- 0.01 |
| 94 | -0.0003 | 0.007 +- 0.021 |
| 95 | 0.0001 | 0.018 +- 0.023 |
| 96 | 0.0 | -0.008 +- 0.044 |
| 97 | -0.0002 | -0.102 +- 0.085 |
| 98 | 0.0001 | -0.066 +- 0.019 |
| 99 | -0.0004 | -0.026 +- 0.026 |
| 100 | -0.0005 | -0.024 +- 0.009 |
| 101 | -0.0001 | -0.004 +- 0.01 |
| 102 | -0.0002 | -0.015 +- 0.009 |
| 103 | 0.0009 | -0.011 +- 0.02 |

### Table XVII (Appendix B) -- t = 4.0, 104 staggered sites (Fig. 16)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 4.0, as shown in Fig. 16; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0004 | 0.001 +- 0.014 |
| 1 | -0.0011 | -0.003 +- 0.013 |
| 2 | 0.0016 | -0.009 +- 0.013 |
| 3 | -0.0005 | 0.003 +- 0.018 |
| 4 | -0.0033 | -0.011 +- 0.02 |
| 5 | -0.0021 | -0.014 +- 0.019 |
| 6 | 0.001 | -0.002 +- 0.012 |
| 7 | 0.0 | -0.002 +- 0.014 |
| 8 | -0.0009 | 0.001 +- 0.008 |
| 9 | -0.0022 | 0.0 +- 0.017 |
| 10 | -0.0036 | -0.033 +- 0.015 |
| 11 | 0.0015 | -0.023 +- 0.011 |
| 12 | 0.0014 | 0.01 +- 0.012 |
| 13 | -0.0005 | 0.001 +- 0.011 |
| 14 | 0.0009 | -0.005 +- 0.012 |
| 15 | 0.0015 | -0.005 +- 0.014 |
| 16 | 0.0 | -0.003 +- 0.012 |
| 17 | 0.0 | -0.007 +- 0.016 |
| 18 | 0.0008 | 0.009 +- 0.013 |
| 19 | -0.0019 | -0.009 +- 0.017 |
| 20 | -0.005 | -0.015 +- 0.015 |
| 21 | -0.0035 | -0.012 +- 0.012 |
| 22 | 0.0004 | 0.009 +- 0.011 |
| 23 | -0.0015 | -0.005 +- 0.016 |
| 24 | -0.0017 | 0.007 +- 0.016 |
| 25 | -0.0004 | 0.01 +- 0.02 |
| 26 | -0.0037 | -0.001 +- 0.009 |
| 27 | -0.0042 | -0.017 +- 0.014 |
| 28 | 0.014 | -0.003 +- 0.014 |
| 29 | 0.9788 | 0.973 +- 0.013 |
| 30 | 0.2886 | 0.462 +- 0.016 |
| 31 | 0.4824 | 0.609 +- 0.014 |
| 32 | 0.3511 | 0.516 +- 0.012 |
| 33 | 0.3848 | 0.528 +- 0.014 |
| 34 | 0.3829 | 0.534 +- 0.014 |
| 35 | 0.3852 | 0.496 +- 0.016 |
| 36 | 0.3849 | 0.504 +- 0.017 |
| 37 | 0.3832 | 0.534 +- 0.014 |
| 38 | 0.3836 | 0.534 +- 0.011 |
| 39 | 0.3842 | 0.552 +- 0.017 |
| 40 | 0.3771 | 0.493 +- 0.018 |
| 41 | 0.3793 | 0.495 +- 0.013 |
| 42 | 0.3896 | 0.53 +- 0.015 |
| 43 | 0.3835 | 0.495 +- 0.018 |
| 44 | 0.3817 | 0.551 +- 0.018 |
| 45 | 0.3807 | 0.535 +- 0.013 |
| 46 | 0.3756 | 0.553 +- 0.016 |
| 47 | 0.3817 | 0.552 +- 0.014 |
| 48 | 0.377 | 0.543 +- 0.017 |
| 49 | 0.3744 | 0.537 +- 0.017 |
| 50 | 0.3808 | 0.534 +- 0.012 |
| 51 | 0.3841 | 0.537 +- 0.013 |
| 52 | 0.3888 | 0.544 +- 0.012 |
| 53 | 0.38 | 0.506 +- 0.012 |
| 54 | 0.3777 | 0.497 +- 0.018 |
| 55 | 0.3816 | 0.546 +- 0.016 |
| 56 | 0.3789 | 0.507 +- 0.016 |
| 57 | 0.3803 | 0.507 +- 0.014 |
| 58 | 0.3807 | 0.537 +- 0.014 |
| 59 | 0.3763 | 0.524 +- 0.011 |
| 60 | 0.3808 | 0.544 +- 0.014 |
| 61 | 0.3844 | 0.509 +- 0.014 |
| 62 | 0.3846 | 0.542 +- 0.015 |
| 63 | 0.3844 | 0.514 +- 0.016 |
| 64 | 0.3841 | 0.543 +- 0.013 |
| 65 | 0.3813 | 0.547 +- 0.016 |
| 66 | 0.3827 | 0.542 +- 0.014 |
| 67 | 0.3488 | 0.513 +- 0.015 |
| 68 | 0.4799 | 0.605 +- 0.019 |
| 69 | 0.2884 | 0.426 +- 0.014 |
| 70 | 0.9803 | 0.95 +- 0.012 |
| 71 | 0.0151 | -0.007 +- 0.011 |
| 72 | -0.0041 | -0.008 +- 0.011 |
| 73 | 0.0004 | -0.002 +- 0.015 |
| 74 | 0.0004 | -0.007 +- 0.012 |
| 75 | -0.0003 | -0.005 +- 0.014 |
| 76 | -0.0003 | 0.0 +- 0.012 |
| 77 | -0.0026 | -0.001 +- 0.012 |
| 78 | -0.0017 | -0.001 +- 0.012 |
| 79 | 0.0001 | 0.007 +- 0.013 |
| 80 | 0.0001 | -0.001 +- 0.011 |
| 81 | 0.0004 | -0.0 +- 0.013 |
| 82 | 0.001 | -0.005 +- 0.015 |
| 83 | 0.0024 | 0.01 +- 0.023 |
| 84 | 0.0028 | -0.038 +- 0.018 |
| 85 | 0.001 | 0.006 +- 0.013 |
| 86 | -0.0036 | -0.003 +- 0.015 |
| 87 | -0.0033 | -0.009 +- 0.017 |
| 88 | -0.0006 | 0.0 +- 0.014 |
| 89 | -0.0016 | -0.006 +- 0.019 |
| 90 | -0.0008 | -0.002 +- 0.013 |
| 91 | -0.0003 | -0.001 +- 0.016 |
| 92 | 0.0002 | 0.001 +- 0.016 |
| 93 | 0.0019 | 0.001 +- 0.016 |
| 94 | 0.0005 | 0.004 +- 0.013 |
| 95 | 0.0009 | 0.018 +- 0.013 |
| 96 | -0.0001 | 0.003 +- 0.012 |
| 97 | -0.0026 | -0.002 +- 0.012 |
| 98 | 0.0001 | -0.004 +- 0.014 |
| 99 | 0.0026 | -0.0 +- 0.014 |
| 100 | 0.0036 | -0.001 +- 0.014 |
| 101 | 0.0041 | -0.007 +- 0.015 |
| 102 | 0.0027 | -0.001 +- 0.016 |
| 103 | 0.002 | 0.011 +- 0.016 |

### Table XVIII (Appendix B) -- t = 5.0, 104 staggered sites (Fig. 16)

Caption (paraphrase): site-resolved vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 5.0, as shown in Fig. 16; columns: x, classical simulation, ibm_torino (mean +- bootstrap error).

| x | Classical Simulation | ibm_torino |
|---|---|---|
| 0 | -0.0007 | -0.007 +- 0.015 |
| 1 | 0.0004 | 0.002 +- 0.02 |
| 2 | -0.001 | 0.0 +- 0.011 |
| 3 | -0.0001 | -0.006 +- 0.023 |
| 4 | 0.0019 | -0.002 +- 0.01 |
| 5 | 0.0005 | 0.0 +- 0.017 |
| 6 | 0.0004 | 0.003 +- 0.015 |
| 7 | -0.0001 | 0.0 +- 0.018 |
| 8 | -0.0012 | 0.0 +- 0.016 |
| 9 | -0.0005 | 0.013 +- 0.016 |
| 10 | 0.0007 | -0.003 +- 0.016 |
| 11 | 0.0003 | 0.004 +- 0.026 |
| 12 | -0.0007 | -0.0 +- 0.019 |
| 13 | -0.0007 | -0.001 +- 0.017 |
| 14 | -0.0001 | 0.001 +- 0.013 |
| 15 | 0.0008 | -0.011 +- 0.019 |
| 16 | -0.0005 | 0.036 +- 0.02 |
| 17 | -0.0013 | 0.0 +- 0.014 |
| 18 | 0.0004 | -0.0 +- 0.021 |
| 19 | 0.0013 | -0.001 +- 0.025 |
| 20 | -0.0004 | -0.0 +- 0.015 |
| 21 | -0.0015 | -0.0 +- 0.02 |
| 22 | -0.0003 | 0.0 +- 0.014 |
| 23 | 0.0004 | -0.001 +- 0.029 |
| 24 | -0.0001 | -0.0 +- 0.018 |
| 25 | 0.0002 | 0.0 +- 0.031 |
| 26 | -0.0002 | 0.003 +- 0.014 |
| 27 | 0.0007 | -0.001 +- 0.017 |
| 28 | 0.0349 | -0.0 +- 0.022 |
| 29 | 0.9885 | 0.951 +- 0.018 |
| 30 | 0.112 | 0.336 +- 0.017 |
| 31 | 0.1765 | 0.359 +- 0.019 |
| 32 | 0.1004 | 0.269 +- 0.019 |
| 33 | 0.1384 | 0.319 +- 0.019 |
| 34 | 0.1248 | 0.254 +- 0.017 |
| 35 | 0.1312 | 0.345 +- 0.017 |
| 36 | 0.1302 | 0.288 +- 0.024 |
| 37 | 0.1289 | 0.271 +- 0.018 |
| 38 | 0.1292 | 0.324 +- 0.013 |
| 39 | 0.1296 | 0.315 +- 0.015 |
| 40 | 0.1298 | 0.297 +- 0.016 |
| 41 | 0.1256 | 0.306 +- 0.017 |
| 42 | 0.1264 | 0.332 +- 0.014 |
| 43 | 0.1309 | 0.338 +- 0.019 |
| 44 | 0.1268 | 0.312 +- 0.016 |
| 45 | 0.1246 | 0.348 +- 0.017 |
| 46 | 0.1232 | 0.349 +- 0.015 |
| 47 | 0.1257 | 0.327 +- 0.017 |
| 48 | 0.1241 | 0.312 +- 0.017 |
| 49 | 0.121 | 0.287 +- 0.021 |
| 50 | 0.1237 | 0.313 +- 0.017 |
| 51 | 0.1231 | 0.284 +- 0.019 |
| 52 | 0.1229 | 0.31 +- 0.014 |
| 53 | 0.1231 | 0.302 +- 0.021 |
| 54 | 0.1246 | 0.305 +- 0.013 |
| 55 | 0.1255 | 0.335 +- 0.023 |
| 56 | 0.126 | 0.344 +- 0.021 |
| 57 | 0.127 | 0.309 +- 0.015 |
| 58 | 0.1267 | 0.343 +- 0.013 |
| 59 | 0.1289 | 0.287 +- 0.022 |
| 60 | 0.1322 | 0.319 +- 0.016 |
| 61 | 0.1329 | 0.334 +- 0.023 |
| 62 | 0.1279 | 0.265 +- 0.015 |
| 63 | 0.1303 | 0.312 +- 0.02 |
| 64 | 0.1296 | 0.332 +- 0.011 |
| 65 | 0.1236 | 0.333 +- 0.016 |
| 66 | 0.1386 | 0.31 +- 0.026 |
| 67 | 0.1009 | 0.272 +- 0.018 |
| 68 | 0.17 | 0.349 +- 0.022 |
| 69 | 0.1028 | 0.278 +- 0.016 |
| 70 | 0.9896 | 0.909 +- 0.016 |
| 71 | 0.0359 | -0.004 +- 0.019 |
| 72 | 0.0017 | 0.001 +- 0.016 |
| 73 | -0.0019 | 0.0 +- 0.017 |
| 74 | -0.0027 | 0.0 +- 0.019 |
| 75 | -0.0007 | -0.003 +- 0.023 |
| 76 | 0.0029 | 0.002 +- 0.018 |
| 77 | 0.0011 | -0.003 +- 0.023 |
| 78 | -0.0005 | -0.002 +- 0.018 |
| 79 | -0.0018 | -0.004 +- 0.024 |
| 80 | -0.0008 | 0.0 +- 0.02 |
| 81 | 0.0009 | 0.005 +- 0.016 |
| 82 | 0.0 | 0.004 +- 0.018 |
| 83 | 0.0001 | -0.001 +- 0.014 |
| 84 | -0.0004 | -0.001 +- 0.016 |
| 85 | -0.0005 | 0.0 +- 0.019 |
| 86 | 0.0005 | -0.0 +- 0.018 |
| 87 | 0.0001 | -0.0 +- 0.019 |
| 88 | 0.0006 | 0.001 +- 0.013 |
| 89 | 0.0012 | 0.001 +- 0.015 |
| 90 | -0.001 | 0.006 +- 0.015 |
| 91 | -0.0006 | 0.001 +- 0.015 |
| 92 | 0.0018 | 0.001 +- 0.018 |
| 93 | 0.0 | -0.0 +- 0.013 |
| 94 | -0.0029 | 0.007 +- 0.016 |
| 95 | -0.0014 | 0.013 +- 0.02 |
| 96 | -0.0015 | 0.002 +- 0.02 |
| 97 | -0.0026 | -0.0 +- 0.018 |
| 98 | -0.0016 | 0.004 +- 0.012 |
| 99 | 0.0001 | -0.0 +- 0.018 |
| 100 | -0.0005 | -0.0 +- 0.014 |
| 101 | -0.0013 | -0.002 +- 0.016 |
| 102 | 0.0005 | -0.0 +- 0.011 |
| 103 | -0.0001 | -0.011 +- 0.014 |

---

## Appendix D. Data digitized from the vector figure PDFs in the arXiv source (NOT printed as numbers in the paper)

Method: the figure PDFs in the arXiv v2 source tarball are matplotlib vector files; marker/line coordinates were read from the PDF drawing commands and mapped to data units with a least-squares fit to the labelled tick positions (residuals <= 1e-8 in data units). Precision is limited only by the 6-10 decimal coordinates written by matplotlib. These are figure-derived values, not values stated in the text.

### Fig. 5 (overlap_G2_M1.pdf): average fidelity O(L) of SC2-VQE, g=2, m=1, PBC

- SC2-VQE optimum (teal markers), (L, O): (2, 0.9987404216), (3, 0.9990029911), (4, 0.9989421652), (5, 0.9988936961), (6, 0.9988539358), (7, 0.9988187900), (8, 0.9987872735), (9, 0.9987579841), (10, 0.9987308210)
- Exponential fit excluding L=2 (purple line; caption says "orange"), (L, O_fit): (2, 0.99906520), (3, 0.99900073), (4, 0.99894470), (5, 0.99889602), (6, 0.99885373), (7, 0.99881697), (8, 0.99878504), (9, 0.99875729), (10, 0.99873318)
- Fit consistent with O_fit(L) = A + B exp(-C L) with A = 0.998573, B = 6.517e-4, C = 0.1401 (my 3-point solve; not stated in paper).

### Fig. 6 (theta1_G2_M1.pdf): optimal theta1 vs L, g=2, m=1, PBC

- SC2-VQE optimum (teal), (L, theta1): (2, 0.1825602678), (3, 0.1800461883), (4, 0.1793377892), (5, 0.1789370025), (6, 0.1786916642), (7, 0.1785031356), (8, 0.1783744498), (9, 0.1782735994), (10, 0.1782116568)
- Exponential fit excluding L=2 (purple), (L, fit): (2, 0.18102684), (3, 0.18002857), (4, 0.17937476), (5, 0.17894654), (6, 0.17866609), (7, 0.17848241), (8, 0.17836210), (9, 0.17828331), (10, 0.17823171)
- "theta1 Fit" horizontal line (green; L->infinity limit of the exponential fit): 0.17813376
- "Effective theta1" from Eq. (8) (black dots), (L, value): (2, 0.1787266451), (3, 0.1783493351), (4, 0.1781177730), (5, 0.1780245133), (6, 0.1780095792), (7, 0.1780605730)

### Fig. 7 (theta2_G2_M1.pdf): optimal theta2 vs L, g=2, m=1, PBC

- SC2-VQE optimum (teal), (L, theta2): (2, 0.1255481813), (3, 0.1109928487), (4, 0.1091707418), (5, 0.1074848529), (6, 0.1058969158), (7, 0.1043888232), (8, 0.1029683210), (9, 0.1016118959), (10, 0.1003284138)
- Exponential fit excluding L=2 (purple), (L, fit): (2, 0.11287735), (3, 0.11097947), (4, 0.10918688), (5, 0.10749374), (6, 0.10589453), (7, 0.10438404), (8, 0.10295734), (9, 0.10160980), (10, 0.10033701)
- "theta2 Fit" horizontal line (green; L->infinity limit of the exponential fit): 0.07866721
- "Effective theta2" from Eq. (8) (black dots), (L, value): (2, 0.1070253077), (3, 0.0836966606), (4, 0.0781278654), (5, 0.0781223958), (6, 0.0767766933), (7, 0.0756001033)

- Exponential-fit parameters (my 3-point solve of the plotted purple curve, form theta(L) = A + B exp(-C L) as in Ref. [34]): theta1: A = 0.1781338, B = 0.0067443, C = 0.42320 (=> value at L=52 equals A to 1e-10); theta2: A = 0.0786674, B = 0.038347, C = 0.057076 (=> value at L=52 = 0.080639, at L=6 = 0.1058945).

### Fig. 13 (meson_dispersion.pdf): E(p) for one meson, 10 physical sites, g=2, m=1

- (p, E): (-3.14159, 4.015082208), (-2.51327, 3.936408639), (-1.88496, 3.861833844), (-1.25664, 3.800122899), (-0.628319, 3.759281871), (0, 3.744982717), (0.628319, 3.759281871), (1.25664, 3.800122899), (1.88496, 3.861833844), (2.51327, 3.936408639), (3.14159, 4.015082209)
- p = 2*pi*k/10, k = -5..5 (translation by one physical site = 2 staggered sites). Check: sqrt(E(2pi/10)^2 - E(0)^2)/(2pi/10) = 0.5214 -> matches quoted c ~ 0.521 (my computation).

### Fig. 9 (string1_TotalP1Ev.pdf): 20 staggered sites, length-1 string, g=2, m=1, t = 0..40 step 0.5

- teal = sum_x <P1,x> (legend), (t, value): (-0, 1.0000000), (0.5, 1.0001110), (1, 1.0005112), (1.5, 1.0005617), (2, 1.0005084), (2.5, 1.0004652), (3, 1.0008591), (3.5, 1.0015690), (4, 1.0013111), (4.5, 1.0009454), (5, 1.0013067), (5.5, 1.0021108), (6, 1.0018955), (6.5, 1.0014845), (7, 1.0015368), (7.5, 1.0019130), (8, 1.0022564), (8.5, 1.0016575), (9, 1.0011623), (9.5, 1.0013233), (10, 1.0019272), (10.5, 1.0012942), (11, 1.0005362), (11.5, 1.0008138), (12, 1.0011077), (12.5, 1.0008558), (13, 1.0003794), (13.5, 1.0006087), (14, 1.0004946), (14.5, 1.0007558), (15, 1.0008996), (15.5, 1.0006425), (16, 1.0005991), (16.5, 1.0010306), (17, 1.0014342), (17.5, 1.0010378), (18, 1.0011549), (18.5, 1.0012617), (19, 1.0016300), (19.5, 1.0016526), (20, 1.0014927), (20.5, 1.0013728), (21, 1.0013600), (21.5, 1.0019213), (22, 1.0015138), (22.5, 1.0009577), (23, 1.0009798), (23.5, 1.0016304), (24, 1.0010925), (24.5, 1.0005476), (25, 1.0009102), (25.5, 1.0008339), (26, 1.0008829), (26.5, 1.0007086), (27, 1.0008029), (27.5, 1.0005551), (28, 1.0009272), (28.5, 1.0011720), (29, 1.0008865), (29.5, 1.0008405), (30, 1.0011118), (30.5, 1.0015830), (31, 1.0011176), (31.5, 1.0014084), (32, 1.0013742), (32.5, 1.0013756), (33, 1.0017066), (33.5, 1.0016512), (34, 1.0012276), (34.5, 1.0010991), (35, 1.0018708), (35.5, 1.0013427), (36, 1.0009153), (36.5, 1.0009104), (37, 1.0013587), (37.5, 1.0010511), (38, 1.0006342), (38.5, 1.0010331), (39, 1.0006749), (39.5, 1.0008936), (40, 1.0009620)
- purple = sum_x <P0,x P1,x+1 + P1,x P0,x+1>/2 (legend shows "/2"), (t, value): (-0, 1.0000000), (0.5, 1.0001596), (1, 1.0003319), (1.5, 1.0001050), (2, 1.0000221), (2.5, 1.0001209), (3, 1.0001113), (3.5, 1.0002526), (4, 1.0002797), (4.5, 1.0001242), (5, 1.0002311), (5.5, 1.0005440), (6, 1.0003817), (6.5, 1.0002754), (7, 1.0003358), (7.5, 1.0003320), (8, 1.0004742), (8.5, 1.0003588), (9, 1.0001277), (9.5, 1.0002230), (10, 1.0005191), (10.5, 1.0002685), (11, 1.0000581), (11.5, 1.0002546), (12, 1.0003256), (12.5, 1.0002042), (13, 1.0001327), (13.5, 1.0002574), (14, 1.0000909), (14.5, 1.0001710), (15, 1.0003565), (15.5, 1.0001548), (16, 1.0000036), (16.5, 1.0003231), (17, 1.0004558), (17.5, 1.0001042), (18, 1.0002390), (18.5, 1.0003890), (19, 1.0003246), (19.5, 1.0002817), (20, 1.0003689), (20.5, 1.0002642), (21, 1.0001624), (21.5, 1.0004531), (22, 1.0003570), (22.5, 1.0001031), (23, 1.0001796), (23.5, 1.0004984), (24, 1.0002452), (24.5, 1.0000638), (25, 1.0003299), (25.5, 1.0002491), (26, 1.0001471), (26.5, 1.0002282), (27, 1.0002971), (27.5, 1.0000122), (28, 1.0002064), (28.5, 1.0004349), (29, 1.0001507), (29.5, 1.0000761), (30, 1.0003709), (30.5, 1.0004417), (31, 1.0001035), (31.5, 1.0003410), (32, 1.0003690), (32.5, 1.0001909), (33, 1.0003182), (33.5, 1.0004046), (34, 1.0001890), (34.5, 1.0001088), (35, 1.0004726), (35.5, 1.0003222), (36, 1.0001036), (36.5, 1.0001667), (37, 1.0004522), (37.5, 1.0001985), (38, 1.0000232), (38.5, 1.0004022), (39, 1.0001303), (39.5, 1.0000312), (40, 1.0003513)

### Fig. 10 lower panel (string3_TotalP1Ev.pdf): <O> = sum_x <P0P1+P1P0>/2, 20 staggered sites, length-3 string, g=2, m=1

- (t, <O>): (-0, 1.0000000), (0.5, 1.0418029), (1, 1.1550514), (1.5, 1.3088813), (2, 1.4649486), (2.5, 1.5844918), (3, 1.6393304), (3.5, 1.6220324), (4, 1.5441579), (4.5, 1.4311636), (5, 1.3155268), (5.5, 1.2264939), (6, 1.1816157), (6.5, 1.1870428), (7, 1.2347589), (7.5, 1.3050969), (8, 1.3777134), (8.5, 1.4365254), (9, 1.4702861), (9.5, 1.4745393), (10, 1.4538833), (10.5, 1.4175371), (11, 1.3772788), (11.5, 1.3429190), (12, 1.3198679), (12.5, 1.3125532), (13, 1.3230894), (13.5, 1.3471860), (14, 1.3762368), (14.5, 1.4048117), (15, 1.4274139), (15.5, 1.4379987), (16, 1.4334583), (16.5, 1.4151450), (17, 1.3888098), (17.5, 1.3616971), (18, 1.3399760), (18.5, 1.3278449), (19, 1.3294360), (19.5, 1.3441813), (20, 1.3670188), (20.5, 1.3911057), (21, 1.4103307), (21.5, 1.4215502), (22, 1.4222468), (22.5, 1.4119514), (23, 1.3942718), (23.5, 1.3756057), (24, 1.3596733), (24.5, 1.3498008), (25, 1.3484699), (25.5, 1.3552542), (26, 1.3687425), (26.5, 1.3852564), (27, 1.4001436), (27.5, 1.4100654), (28, 1.4139327), (28.5, 1.4099291), (29, 1.3985560), (29.5, 1.3835673), (30, 1.3689815), (30.5, 1.3580188), (31, 1.3525283), (31.5, 1.3545729), (32, 1.3637530), (32.5, 1.3770655), (33, 1.3901733), (33.5, 1.4002835), (34, 1.4055874), (34.5, 1.4042051), (35, 1.3964835), (35.5, 1.3843874), (36, 1.3718314), (36.5, 1.3619509), (37, 1.3562079), (37.5, 1.3545929), (38, 1.3587226), (38.5, 1.3681304), (39, 1.3777330), (39.5, 1.3854225), (40, 1.3907051)

### Fig. 11 (prob_plot.pdf): P(1) (teal) and P(2) (purple), same run as Fig. 10

- P(1): (-0, 1.00000000), (0.5, 0.95819710), (1, 0.84494864), (1.5, 0.69111872), (2, 0.53505137), (2.5, 0.41550822), (3, 0.36066962), (3.5, 0.37796758), (4, 0.45584205), (4.5, 0.56883637), (5, 0.68447323), (5.5, 0.77350612), (6, 0.81838432), (6.5, 0.81295720), (7, 0.76524108), (7.5, 0.69490315), (8, 0.62228659), (8.5, 0.56347458), (9, 0.52971385), (9.5, 0.52546068), (10, 0.54611669), (10.5, 0.58246289), (11, 0.62272120), (11.5, 0.65708099), (12, 0.68013209), (12.5, 0.68744677), (13, 0.67691058), (13.5, 0.65281397), (14, 0.62376317), (14.5, 0.59518828), (15, 0.57258607), (15.5, 0.56200129), (16, 0.56654174), (16.5, 0.58485502), (17, 0.61119016), (17.5, 0.63830285), (18, 0.66002399), (18.5, 0.67215512), (19, 0.67056401), (19.5, 0.65581875), (20, 0.63298121), (20.5, 0.60889427), (21, 0.58966930), (21.5, 0.57844984), (22, 0.57775318), (22.5, 0.58804863), (23, 0.60572815), (23.5, 0.62439434), (24, 0.64032669), (24.5, 0.65019918), (25, 0.65153006), (25.5, 0.64474583), (26, 0.63125748), (26.5, 0.61474357), (27, 0.59985645), (27.5, 0.58993455), (28, 0.58606725), (28.5, 0.59007092), (29, 0.60144396), (29.5, 0.61643266), (30, 0.63101851), (30.5, 0.64198124), (31, 0.64747171), (31.5, 0.64542712), (32, 0.63624701), (32.5, 0.62293450), (33, 0.60982667), (33.5, 0.59971653), (34, 0.59441259), (34.5, 0.59579495), (35, 0.60351651), (35.5, 0.61561259), (36, 0.62816855), (36.5, 0.63804906), (37, 0.64379208), (37.5, 0.64540708), (38, 0.64127736), (38.5, 0.63186962), (39, 0.62226705), (39.5, 0.61457749), (40, 0.60929490)
- P(2): (-0, -0.00000000), (0.5, 0.04180290), (1, 0.15505136), (1.5, 0.30888128), (2, 0.46494863), (2.5, 0.58449178), (3, 0.63933038), (3.5, 0.62203242), (4, 0.54415795), (4.5, 0.43116363), (5, 0.31552677), (5.5, 0.22649388), (6, 0.18161568), (6.5, 0.18704280), (7, 0.23475892), (7.5, 0.30509685), (8, 0.37771341), (8.5, 0.43652542), (9, 0.47028615), (9.5, 0.47453932), (10, 0.45388331), (10.5, 0.41753711), (11, 0.37727880), (11.5, 0.34291901), (12, 0.31986791), (12.5, 0.31255323), (13, 0.32308942), (13.5, 0.34718603), (14, 0.37623683), (14.5, 0.40481172), (15, 0.42741393), (15.5, 0.43799871), (16, 0.43345826), (16.5, 0.41514498), (17, 0.38880984), (17.5, 0.36169715), (18, 0.33997601), (18.5, 0.32784488), (19, 0.32943599), (19.5, 0.34418125), (20, 0.36701879), (20.5, 0.39110573), (21, 0.41033070), (21.5, 0.42155016), (22, 0.42224682), (22.5, 0.41195137), (23, 0.39427185), (23.5, 0.37560566), (24, 0.35967331), (24.5, 0.34980082), (25, 0.34846994), (25.5, 0.35525417), (26, 0.36874252), (26.5, 0.38525643), (27, 0.40014355), (27.5, 0.41006545), (28, 0.41393275), (28.5, 0.40992908), (29, 0.39855604), (29.5, 0.38356734), (30, 0.36898149), (30.5, 0.35801876), (31, 0.35252829), (31.5, 0.35457288), (32, 0.36375299), (32.5, 0.37706550), (33, 0.39017333), (33.5, 0.40028347), (34, 0.40558741), (34.5, 0.40420505), (35, 0.39648349), (35.5, 0.38438741), (36, 0.37183145), (36.5, 0.36195094), (37, 0.35620792), (37.5, 0.35459292), (38, 0.35872264), (38.5, 0.36813038), (39, 0.37773295), (39.5, 0.38542251), (40, 0.39070510)
- Check (mine): P(2) = <O> - 1 and P(1) = 2 - <O> at every t, i.e. Eq. (10) solved with N_max = 2 and k = 1 only.

### Fig. 14 lower panel (12 qubits) (meson_number_ibm_L12.pdf)

- Classical (purple line), (t, value): (-0, 1.0000), (1, 1.1071), (2, 1.4223), (3, 1.6759), (4, 1.5620), (5, 1.3496), (6, 1.1596), (7, 1.1048), (8, 1.3135), (9, 1.4900), (10, 1.4880), (11, 1.4441), (12, 1.2985), (13, 1.2392)
- ibm_torino (teal markers), (t, value, error-bar half-width): (0, 1.000000, +-0.0000), (1, 1.098365, +-0.0167), (2, 1.413538, +-0.0180), (3, 1.639076, +-0.0121), (4, 1.545496, +-0.0261), (5, 1.329783, +-0.0128), (6, 1.133460, +-0.0238), (7, 1.249481, +-0.0260), (8, 1.387914, +-0.0282), (9, 1.430303, +-0.2633), (10, 1.263488, +-0.5500), (11, 1.051780, +-0.5937), (12, 1.217486, +-0.1804), (13, 1.391977, +-0.1170)
- The plotted values equal (1/2) * sum over x of the vacuum-subtracted Appendix-B table entries (checked for every t), i.e. the meson number <O>, although the Fig. 14 axis label and both captions omit the factor 1/2 (Fig. 16 axis label includes "1/2").

### Fig. 16 lower panel (104 qubits) (meson_number_ibm_L104.pdf)

- Classical (purple line), (t, value): (0, 1.0000), (1, 5.5501), (2, 13.5583), (3, 14.9897), (4, 8.5931), (5, 3.5679)
- ibm_torino (teal markers), (t, value, error-bar half-width): (0, 1.000000, +-0.0000), (1, 5.090570, +-0.2701), (2, 13.563504, +-0.3328), (3, 15.398920, +-0.2411), (4, 11.414491, +-0.1366), (5, 7.219648, +-0.1157)
- The plotted values equal (1/2) * sum over x of the vacuum-subtracted Appendix-B table entries (checked for every t), i.e. the meson number <O>, although the Fig. 14 axis label and both captions omit the factor 1/2 (Fig. 16 axis label includes "1/2").

### Figs. 1-4 (truncation tests) -- series summary

- Fig. 1: <H_E>/(2L) vs g, 3 physical sites (lines = untruncated Eq. (1); points = truncated model):
  - line m=2.0 (orange): (0.1, 0.000086), (0.2, 0.000342), (0.3, 0.000764), (0.4, 0.001342), (0.5, 0.002067), (0.6, 0.002925), (0.7, 0.003899), (0.8, 0.004974), (0.9, 0.006131), (1, 0.007351), (1.1, 0.008615), (1.2, 0.009906), (1.3, 0.011206), (1.4, 0.012498), (1.5, 0.013768), (1.6, 0.015002), (1.7, 0.016189), (1.8, 0.017319), (1.9, 0.018383), (2, 0.019377)
  - line m=1.5 (teal): (0.1, 0.000140), (0.2, 0.000558), (0.3, 0.001243), (0.4, 0.002180), (0.5, 0.003346), (0.6, 0.004715), (0.7, 0.006258), (0.8, 0.007942), (0.9, 0.009733), (1, 0.011597), (1.1, 0.013501), (1.2, 0.015413), (1.3, 0.017303), (1.4, 0.019146), (1.5, 0.020917), (1.6, 0.022598), (1.7, 0.024172), (1.8, 0.025628), (1.9, 0.026957), (2, 0.028153)
  - line m=1.0 (purple): (0.1, 0.000258), (0.2, 0.001026), (0.3, 0.002280), (0.4, 0.003984), (0.5, 0.006090), (0.6, 0.008537), (0.7, 0.011262), (0.8, 0.014195), (0.9, 0.017264), (1, 0.020399), (1.1, 0.023535), (1.2, 0.026609), (1.3, 0.029569), (1.4, 0.032368), (1.5, 0.034969), (1.6, 0.037344), (1.7, 0.039473), (1.8, 0.041344), (1.9, 0.042953), (2, 0.044302)
  - line m=0.5 (green): (0.1, 0.000555), (0.2, 0.002199), (0.3, 0.004868), (0.4, 0.008465), (0.5, 0.012863), (0.6, 0.017915), (0.7, 0.023460), (0.8, 0.029332), (0.9, 0.035366), (1, 0.041399), (1.1, 0.047284), (1.2, 0.052886), (1.3, 0.058093), (1.4, 0.062814), (1.5, 0.066982), (1.6, 0.070553), (1.7, 0.073507), (1.8, 0.075843), (1.9, 0.077580), (2, 0.078750)
  - points m=2.0 (orange): (0.1, 0.000080), (0.2, 0.000318), (0.3, 0.000711), (0.4, 0.001250), (0.5, 0.001927), (0.6, 0.002729), (0.7, 0.003643), (0.8, 0.004653), (0.9, 0.005744), (1, 0.006897), (1.1, 0.008097), (1.2, 0.009326), (1.3, 0.010568), (1.4, 0.011809), (1.5, 0.013033), (1.6, 0.014228), (1.7, 0.015382), (1.8, 0.016487), (1.9, 0.017534), (2, 0.018516)
  - points m=1.5 (teal): (0.1, 0.000125), (0.2, 0.000498), (0.3, 0.001110), (0.4, 0.001949), (0.5, 0.002996), (0.6, 0.004230), (0.7, 0.005625), (0.8, 0.007155), (0.9, 0.008791), (1, 0.010502), (1.1, 0.012261), (1.2, 0.014039), (1.3, 0.015809), (1.4, 0.017547), (1.5, 0.019232), (1.6, 0.020844), (1.7, 0.022369), (1.8, 0.023792), (1.9, 0.025105), (2, 0.026301)
  - points m=1.0 (purple): (0.1, 0.000213), (0.2, 0.000848), (0.3, 0.001886), (0.4, 0.003303), (0.5, 0.005062), (0.6, 0.007119), (0.7, 0.009426), (0.8, 0.011928), (0.9, 0.014572), (1, 0.017301), (1.1, 0.020061), (1.2, 0.022802), (1.3, 0.025476), (1.4, 0.028044), (1.5, 0.030469), (1.6, 0.032724), (1.7, 0.034786), (1.8, 0.036641), (1.9, 0.038279), (2, 0.039696)
  - points m=0.5 (green): (0.1, 0.000399), (0.2, 0.001584), (0.3, 0.003517), (0.4, 0.006140), (0.5, 0.009375), (0.6, 0.013128), (0.7, 0.017296), (0.8, 0.021769), (0.9, 0.026430), (1, 0.031169), (1.1, 0.035877), (1.2, 0.040454), (1.3, 0.044811), (1.4, 0.048872), (1.5, 0.052576), (1.6, 0.055878), (1.7, 0.058747), (1.8, 0.061168), (1.9, 0.063138), (2, 0.064667)
- Fig. 2: <H_m>/(2mL)+1 vs g, 3 physical sites (lines = untruncated Eq. (1); points = truncated model):
  - line m=2.0 (orange): (0.1, 0.046488), (0.2, 0.046261), (0.3, 0.045886), (0.4, 0.045368), (0.5, 0.044714), (0.6, 0.043934), (0.7, 0.043036), (0.8, 0.042033), (0.9, 0.040937), (1, 0.039759), (1.1, 0.038513), (1.2, 0.037213), (1.3, 0.035869), (1.4, 0.034496), (1.5, 0.033104), (1.6, 0.031705), (1.7, 0.030307), (1.8, 0.028921), (1.9, 0.027553), (2, 0.026212)
  - line m=1.5 (teal): (0.1, 0.076570), (0.2, 0.076114), (0.3, 0.075362), (0.4, 0.074326), (0.5, 0.073024), (0.6, 0.071475), (0.7, 0.069703), (0.8, 0.067735), (0.9, 0.065597), (1, 0.063318), (1.1, 0.060928), (1.2, 0.058453), (1.3, 0.055921), (1.4, 0.053358), (1.5, 0.050786), (1.6, 0.048229), (1.7, 0.045703), (1.8, 0.043226), (1.9, 0.040812), (2, 0.038471)
  - line m=1.0 (purple): (0.1, 0.143768), (0.2, 0.142713), (0.3, 0.140979), (0.4, 0.138598), (0.5, 0.135617), (0.6, 0.132090), (0.7, 0.128079), (0.8, 0.123653), (0.9, 0.118883), (1, 0.113840), (1.1, 0.108598), (1.2, 0.103225), (1.3, 0.097785), (1.4, 0.092341), (1.5, 0.086944), (1.6, 0.081644), (1.7, 0.076479), (1.8, 0.071484), (1.9, 0.066684), (2, 0.062099)
  - line m=0.5 (green): (0.1, 0.324234), (0.2, 0.321434), (0.3, 0.316851), (0.4, 0.310605), (0.5, 0.302841), (0.6, 0.293727), (0.7, 0.283438), (0.8, 0.272160), (0.9, 0.260078), (1, 0.247379), (1.1, 0.234244), (1.2, 0.220851), (1.3, 0.207368), (1.4, 0.193948), (1.5, 0.180735), (1.6, 0.167850), (1.7, 0.155399), (1.8, 0.143467), (1.9, 0.132120), (2, 0.121405)
  - points m=2.0 (orange): (0.1, 0.042663), (0.2, 0.042466), (0.3, 0.042142), (0.4, 0.041693), (0.5, 0.041125), (0.6, 0.040447), (0.7, 0.039665), (0.8, 0.038790), (0.9, 0.037830), (1, 0.036796), (1.1, 0.035700), (1.2, 0.034552), (1.3, 0.033363), (1.4, 0.032144), (1.5, 0.030903), (1.6, 0.029652), (1.7, 0.028398), (1.8, 0.027150), (1.9, 0.025914), (2, 0.024698)
  - points m=1.5 (teal): (0.1, 0.066762), (0.2, 0.066397), (0.3, 0.065794), (0.4, 0.064963), (0.5, 0.063916), (0.6, 0.062666), (0.7, 0.061233), (0.8, 0.059634), (0.9, 0.057891), (1, 0.056024), (1.1, 0.054057), (1.2, 0.052010), (1.3, 0.049905), (1.4, 0.047763), (1.5, 0.045603), (1.6, 0.043441), (1.7, 0.041295), (1.8, 0.039179), (1.9, 0.037105), (2, 0.035083)
  - points m=1.0 (purple): (0.1, 0.113635), (0.2, 0.112897), (0.3, 0.111681), (0.4, 0.110007), (0.5, 0.107902), (0.6, 0.105401), (0.7, 0.102542), (0.8, 0.099368), (0.9, 0.095925), (1, 0.092260), (1.1, 0.088421), (1.2, 0.084455), (1.3, 0.080409), (1.4, 0.076323), (1.5, 0.072240), (1.6, 0.068194), (1.7, 0.064216), (1.8, 0.060336), (1.9, 0.056574), (2, 0.052950)
  - points m=0.5 (green): (0.1, 0.211606), (0.2, 0.209998), (0.3, 0.207356), (0.4, 0.203732), (0.5, 0.199197), (0.6, 0.193833), (0.7, 0.187730), (0.8, 0.180988), (0.9, 0.173711), (1, 0.166003), (1.1, 0.157971), (1.2, 0.149717), (1.3, 0.141344), (1.4, 0.132946), (1.5, 0.124609), (1.6, 0.116413), (1.7, 0.108427), (1.8, 0.100708), (1.9, 0.093304), (2, 0.086252)
- Fig. 3: <H_E>/(2L) vs m, 4 physical sites (lines = untruncated Eq. (1); points = truncated model):
  - line g=2.0 (orange): (0.1, 0.146706), (0.2, 0.125430), (0.3, 0.107859), (0.4, 0.093529), (0.5, 0.081783), (0.6, 0.072061), (0.7, 0.063935), (0.8, 0.057079), (0.9, 0.051245), (1, 0.046241), (1.1, 0.041921), (1.2, 0.038166), (1.3, 0.034883), (1.4, 0.031998), (1.5, 0.029450), (1.6, 0.027189), (1.7, 0.025174), (1.8, 0.023371), (1.9, 0.021752), (2, 0.020293)
  - line g=1.5 (teal): (0.1, 0.127462), (0.2, 0.109235), (0.3, 0.093488), (0.4, 0.080265), (0.5, 0.069281), (0.6, 0.060172), (0.7, 0.052595), (0.8, 0.046261), (0.9, 0.040933), (1, 0.036425), (1.1, 0.032585), (1.2, 0.029295), (1.3, 0.026458), (1.4, 0.023999), (1.5, 0.021856), (1.6, 0.019979), (1.7, 0.018326), (1.8, 0.016865), (1.9, 0.015567), (2, 0.014410)
  - line g=1.0 (purple): (0.1, 0.080055), (0.2, 0.068554), (0.3, 0.058471), (0.4, 0.049880), (0.5, 0.042676), (0.6, 0.036682), (0.7, 0.031703), (0.8, 0.027562), (0.9, 0.024106), (1, 0.021208), (1.1, 0.018764), (1.2, 0.016693), (1.3, 0.014927), (1.4, 0.013412), (1.5, 0.012105), (1.6, 0.010973), (1.7, 0.009986), (1.8, 0.009121), (1.9, 0.008361), (2, 0.007689)
  - points g=2.0 (orange): (0.1, 0.102717), (0.2, 0.091455), (0.3, 0.081697), (0.4, 0.073230), (0.5, 0.065865), (0.6, 0.059444), (0.7, 0.053830), (0.8, 0.048906), (0.9, 0.044575), (1, 0.040752), (1.1, 0.037368), (1.2, 0.034362), (1.3, 0.031683), (1.4, 0.029290), (1.5, 0.027143), (1.6, 0.025214), (1.7, 0.023474), (1.8, 0.021900), (1.9, 0.020474), (2, 0.019178), (2.1, 0.017996)
  - points g=1.5 (teal): (0.1, 0.086542), (0.2, 0.076298), (0.3, 0.067445), (0.4, 0.059794), (0.5, 0.053179), (0.6, 0.047453), (0.7, 0.042488), (0.8, 0.038175), (0.9, 0.034417), (1, 0.031135), (1.1, 0.028260), (1.2, 0.025733), (1.3, 0.023506), (1.4, 0.021535), (1.5, 0.019787), (1.6, 0.018230), (1.7, 0.016841), (1.8, 0.015596), (1.9, 0.014478), (2, 0.013470), (2.1, 0.012560)
  - points g=1.0 (purple): (0.1, 0.052418), (0.2, 0.045916), (0.3, 0.040318), (0.4, 0.035491), (0.5, 0.031326), (0.6, 0.027732), (0.7, 0.024628), (0.8, 0.021946), (0.9, 0.019622), (1, 0.017607), (1.1, 0.015853), (1.2, 0.014323), (1.3, 0.012985), (1.4, 0.011810), (1.5, 0.010776), (1.6, 0.009862), (1.7, 0.009052), (1.8, 0.008332), (1.9, 0.007690), (2, 0.007116), (2.1, 0.006600)
- Fig. 4: <H_m>/(2mL)+1 vs m, 4 physical sites (lines = untruncated Eq. (1); points = truncated model):
  - line g=2.0 (orange): (0.1, 0.364877), (0.2, 0.246522), (0.3, 0.187293), (0.4, 0.150817), (0.5, 0.125753), (0.6, 0.107301), (0.7, 0.093071), (0.8, 0.081733), (0.9, 0.072479), (1, 0.064788), (1.1, 0.058302), (1.2, 0.052768), (1.3, 0.048001), (1.4, 0.043860), (1.5, 0.040237), (1.6, 0.037048), (1.7, 0.034224), (1.8, 0.031711), (1.9, 0.029465), (2, 0.027449)
  - line g=1.5 (teal): (0.1, 0.488479), (0.2, 0.353236), (0.3, 0.276249), (0.4, 0.224212), (0.5, 0.186382), (0.6, 0.157658), (0.7, 0.135189), (0.8, 0.117217), (0.9, 0.102590), (1, 0.090515), (1.1, 0.080428), (1.2, 0.071914), (1.3, 0.064663), (1.4, 0.058439), (1.5, 0.053058), (1.6, 0.048375), (1.7, 0.044276), (1.8, 0.040669), (1.9, 0.037479), (2, 0.034645)
  - line g=1.0 (purple): (0.1, 0.615400), (0.2, 0.466250), (0.3, 0.373179), (0.4, 0.305599), (0.5, 0.254113), (0.6, 0.213917), (0.7, 0.182009), (0.8, 0.156339), (0.9, 0.135448), (1, 0.118270), (1.1, 0.104010), (1.2, 0.092070), (1.3, 0.081991), (1.4, 0.073420), (1.5, 0.066078), (1.6, 0.059750), (1.7, 0.054262), (1.8, 0.049476), (1.9, 0.045280), (2, 0.041583)
  - points g=2.0 (orange): (0.1, 0.136888), (0.2, 0.121889), (0.3, 0.108892), (0.4, 0.097611), (0.5, 0.087799), (0.6, 0.079242), (0.7, 0.071760), (0.8, 0.065198), (0.9, 0.059425), (1, 0.054330), (1.1, 0.049819), (1.2, 0.045812), (1.3, 0.042241), (1.4, 0.039050), (1.5, 0.036189), (1.6, 0.033616), (1.7, 0.031297), (1.8, 0.029199), (1.9, 0.027298), (2, 0.025569), (2.1, 0.023994)
  - points g=1.5 (teal): (0.1, 0.204803), (0.2, 0.180614), (0.3, 0.159696), (0.4, 0.141608), (0.5, 0.125962), (0.6, 0.112413), (0.7, 0.100662), (0.8, 0.090450), (0.9, 0.081553), (1, 0.073780), (1.1, 0.066970), (1.2, 0.060984), (1.3, 0.055707), (1.4, 0.051038), (1.5, 0.046896), (1.6, 0.043208), (1.7, 0.039914), (1.8, 0.036965), (1.9, 0.034314), (2, 0.031927), (2.1, 0.029769)
  - points g=1.0 (purple): (0.1, 0.278190), (0.2, 0.243936), (0.3, 0.214368), (0.4, 0.188819), (0.5, 0.166744), (0.6, 0.147671), (0.7, 0.131185), (0.8, 0.116923), (0.9, 0.104565), (1, 0.093837), (1.1, 0.084501), (1.2, 0.076355), (1.3, 0.069226), (1.4, 0.062967), (1.5, 0.057455), (1.6, 0.052586), (1.7, 0.048270), (1.8, 0.044432), (1.9, 0.041008), (2, 0.037945), (2.1, 0.035196)
