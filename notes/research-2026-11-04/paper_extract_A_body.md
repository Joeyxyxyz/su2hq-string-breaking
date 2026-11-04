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

