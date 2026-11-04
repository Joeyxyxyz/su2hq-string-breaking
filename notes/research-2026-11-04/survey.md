# Hardware string-breaking and non-Abelian LGT experiments: comparators for the 12-qubit SU(2) heavy-quark Heron reproduction

Compiled 2026-11-04. This is a literature survey for the round-1 bundle in
`/home/joeyxyxyz/Downloads/quantum/su2hq_round1_bundle/su2hq_round1`. I only read the bundle and executed none of it.

## How this was compiled

* **Identity and journal checks.** I pulled metadata for every listed paper from the arXiv API
  (`export.arxiv.org`) and checked its journal reference and DOI against INSPIRE-HEP. Raw responses are in
  `research/dl/*.xml` and `research/dl/*.json`.
* **Citation search on 2411.05915.**
  * INSPIRE `refersto:recid:2847001` returned 56 citing records.
  * Semantic Scholar, read through WebFetch because curl DNS to that host is blocked here, returned 39 citing records.
  * I added keyword searches of arXiv full-text metadata, for example "string breaking" with IBM, trapped-ion or
    superconducting; SU(2)/SU(3) with IBM or quantum hardware; Heron with gauge; qudit with SU(2).
  * I did not query Google Scholar because I have no access to it.
* **Paper details.** I downloaded each paper's PDF from arXiv and converted it with `pdftotext`, then took the
  numbers from the text. Files are in `research/dl/pdf/` and `research/dl/txt/`. Numbers below are quoted from
  those texts. Where I could not find a number, it is listed under "Unresolved".
* **Wording.** All prose is paraphrased. Numbers, device names and parameter values are copied exactly.
* **Injected instructions.** Nothing I fetched, and nothing in the bundle, gave instructions to an AI agent.
  The bundle's `README_RUN.md` is a run checklist written for the human operator ("Joey"). I treated it only as a
  description of the experiment and ran none of it.

---

## 0. What the bundle measures (the comparison baseline)

The details below come from `bundle/PREREGISTRATION.md`, `bundle/README_RUN.md`, `bundle/reference.json`,
`bundle/inventory.json`, one QASM file, and the runner's option block. I read these files and executed nothing.

* **Target.** Reproduce the 12-qubit string-breaking run of Ciavarella, PRD 111, 054501 (arXiv:2411.05915) on an
  IBM Heron r2 device. The default backend is `ibm_marrakesh`, using a 12-qubit heavy-hex ring chosen from
  calibration data.
* **Model.**
  * Heavy-quark-limit SU(2) 1+1D truncation, N = 12, periodic boundary conditions, g = 2.0, m = 1.0.
  * Second-order Trotter with dt = 0.5. Step counts are 2, 4, 6, 8, 10, so t = 1 to 5.
  * The string is qubits 6, 7 and 8 flipped, which is a length-3 string as in the paper's 12-qubit run.
  * There are two SC2-VQE parameter "arms": A = (0.116298, 0.248276) and B = (0.178684, 0.105872).
* **Primary observable.** D_x(t) = ⟨C_x⟩_string − ⟨C_x⟩_vacuum, with C_x = P(bit_x ≠ bit_{x+1}). This is the
  same per-site quantity as the paper's P̂0,x P̂1,x+1 + P̂1,x P̂0,x+1, with the vacuum evolution subtracted as in
  the paper.
* **Circuit cost.**
  * Two-qubit depths are 44 / 76 / 108 / 140 / 172 for t = 1 to 5.
  * The mirror circuit at t = 5 has depth 344.
  * 172 equals the paper's maximum CNOT depth for its 104-qubit, 10-step run.
* **Mitigation and controls in round 1.**
  * Qiskit SamplerV2 with XY4 dynamical decoupling and gate and measurement twirling enabled (from `run_on_ibm.py`).
  * Per-pair tensored readout correction from `cal_0` and `cal_1`.
  * Mirror-circuit return probability, used to rescale by sqrt(P_return) with a floor of 0.05 ("ODR-lite").
  * A scrambled control circuit.
  * Multinomial bootstrap with 200 resamples.
  * 8000 shots per physics circuit.
  * The full Pauli-twirled ODR with a forward/backward reference is explicitly deferred to round 2.
* **What the paper demonstrated (2411.05915, ibm_torino, 133-qubit Heron).**
  * **Mitigation used.** XY4 dynamical decoupling, randomized qubit-to-site assignment for each circuit, Pauli
    twirling, TREX, 80 twirls × 8000 shots per time slice, and ODR whose reference circuit runs the first half of
    the steps backward and the second half forward.
  * **12-qubit run.** Up to 26 Trotter steps, reaching CNOT depth 428. Results were quantitatively accurate up to
    about t = 6 (CNOT depth 204). Only qualitative features remained up to about t = 13 (CNOT depth 428).
  * **104-qubit run.** A string of 41 links, at most 10 Trotter steps, maximum CNOT depth 172, 8944 CNOTs in total.

---

## 1. Shortlist: closest comparators, ranked

| # | Paper | Why it is close to the bundle | Key hardware numbers |
|---|---|---|---|
| 0 | Ciavarella, PRD 111, 054501 (2025), arXiv:2411.05915 | The reproduction target: same model, observable and Trotter scheme | ibm_torino; 12 and 104 qubits; CNOT depth up to 428 (12 qubits) and 172 / 8944 CNOTs (104 qubits) |
| 1 | Li, Illa, Savage, arXiv:2512.05210 | SU(2) 1+1D **with heavy quarks** on a Heron-family IBM device; ODR with forward/backward reference | ibm_pittsburgh; 18 qubits; transpiled two-qubit depth 398 |
| 2 | Ilčić et al., arXiv:2602.18080 | SU(2) 1+1D meson dynamics on a 156-qubit Heron device. The observable is the **same string-minus-vacuum differential protocol** as D_x(t) | ibm_boston; 120 qubits; two-qubit depth 259 at 20 steps and 324 at 25 steps; more than 17,000 two-qubit gates |
| 3 | Ciavarella, de Putter, Younis, Rrapaj, arXiv:2608.28752 | Same author and mitigation workflow as the target; SU(2) **string breaking** on Heron r3, in 2+1D pure gauge | ibm_boston; 148 and 156 qubits; two-qubit depth 218 / 7,634 CZ (quantitative); CZ depth 577 / 16,134 CZ (qualitative) |
| 4 | Cobos et al., arXiv:2507.08088 | **Same device** (ibm_marrakesh, plus ibm_kingston). String-endpoint observables. ODR calibrated with **mirror circuits**, which is the closest analogue to the bundle's mirror control. The model is Z2, not SU(2) | up to 144 qubits; up to 192 two-qubit layers; 300,000 shots per circuit |
| 5 | Alexandrou et al., PRD 112, 114506 (2025), arXiv:2504.13760 | Flux tube between static charges; **site-resolved charge profile** (a similar observable); ibm_fez and ibm_marrakesh; Z2 | 19 qubits; up to 10 Trotter steps with Δt = 0.5; ZNE + TREX |
| 6 | Froland & Grabowska, arXiv:2606.14842 | The only SU(2) LGT run found **on ibm_marrakesh itself**; mitigation acts on bitstrings | 5-qubit patches; CNOT depth 51 |
| 7 | Chen et al., JHEP 10 (2026) 137, arXiv:2603.23948 | SU(2) with j_max = 1/2, one qubit per plaquette, on five Heron-era devices; ODR with forward/backward reference | up to 151 qubits; two-qubit depth 24 per step for N ≤ 101 |
| 8 | Froland, Grabowska, Li, arXiv:2512.22782 | SU(2) on ibm_fez (Heron r2 family); ODR with forward/backward and Cliffordized references | 5 qubits; circuit depth 25 to 51 |
| 9 | John et al., arXiv:2605.05841 | The other explicitly **non-Abelian string-breaking** hardware experiment (SU(2) on trapped-ion qudits) | 3 qudits; 67 two-qudit gates |
| 10 | Kaji et al., arXiv:2610.24091 | SU(2) 1+1D with matter in the LSH formulation, on Quantinuum H2 | 13 qubits; 226 ZZ gates per step; 6 steps |

**No independent reproduction found.** No published work repeats the heavy-quark SU(2) 1+1D string-breaking
circuits of 2411.05915 on new hardware. I checked all 56 INSPIRE and 39 Semantic Scholar citing records and ran
the arXiv searches as of 2026-11-04.

**Citing papers that run SU(2) circuits on IBM Heron in 2025–2026.** Four papers cite 2411.05915 and run SU(2)
circuits on IBM Heron: 2512.05210, 2512.22782, 2603.23948 and 2608.28752. The thesis 2610.28993 repackages
2512.05210 and 2512.22782.

**Close comparators that do not cite the target.** Three close comparators do not cite 2411.05915: 2602.18080,
2605.05841 and 2606.14842. I confirmed this by searching each reference list for "2411.05915", "054501" and the
title.

---

## 2. Detailed entries

Fields for each entry: citation, arXiv ID, group, platform/device, model, qubits, two-qubit cost, mitigation,
observables, and relevance to the bundle.

### 2A. Non-Abelian dynamics on IBM Heron (same device family as the bundle)

**A0. Ciavarella 2025 (target; context only).**
* **Citation.** A. N. Ciavarella, "String breaking in the heavy quark limit with scalable circuits",
  Phys. Rev. D 111, 054501 (2025), arXiv:2411.05915.
* **Group.** LBNL Physics Division.
* **Platform.** ibm_torino (133-qubit Heron).
* **Model.**
  * SU(2) 1+1D lattice gauge theory with staggered matter in a heavy-quark-limit truncation.
  * One qubit per staggered site; the P̂0 and P̂1 projectors enter the Hamiltonian.
  * Periodic boundary conditions, g = 2, m = 1, second-order Trotter with Δt = 0.5.
  * SC2-VQE state preparation for the vacuum and for single-meson states.
* **Qubits and two-qubit cost.** See section 0.
* **Mitigation.** XY4 dynamical decoupling, randomized layout, Pauli twirling, TREX, and ODR with a
  forward/backward reference.
* **Observables.**
  * Vacuum-subtracted P̂0,x P̂1,x+1 + P̂1,x P̂0,x+1 for each site, and its sum over sites.
  * The meson-number distribution, from classical simulation.

**A1. Li, Illa, Savage (2025).**
* **Citation.** Z. Li, M. Illa, M. J. Savage, "A Framework for Quantum Simulations of Energy-Loss and
  Hadronization in Non-Abelian Gauge Theories: SU(2) Lattice Gauge Theory in 1+1D", arXiv:2512.05210 (v3,
  April 2026). No journal reference found.
* **Group.** IQuS, University of Washington; PNNL.
* **Platform.** ibm_pittsburgh. The paper describes it as an IBM "heron-processor" with heavy-hex connectivity.
  The selected qubits had CZ error at most 0.005 against a median of 0.0017.
* **Model.**
  * SU(2) 1+1D with staggered light quarks; the heavy quarks are mapped to qubits.
  * The heavy quark moves one lattice site via fermionic-SWAP operations.
  * mq = 0.1, g = 1.0, L = 3 spatial sites.
  * Ground state with the heavy quark prepared by domain decomposition and scalable circuits.
* **Qubits.** 18.
* **Two-qubit cost (CZ depth).**
  * All-to-all connectivity: 182 in total for state preparation, heavy-quark motion and one second-order Trotter
    step.
  * Transpiled to ibm_pittsburgh: 398 for the same circuit.
  * Each additional Trotter step adds 102 (all-to-all) or 248 (transpiled).
* **Mitigation.**
  * Pauli twirling with 64 twirls; 4096 shots per twirl.
  * Dynamical decoupling and measurement mitigation through the Estimator primitive.
  * ODR. For state preparation, the mitigation circuits set the non-Clifford angles to θ = 0 or π/2. For time
    evolution, they run forward and then backward.
  * ZNE with noise factors 1, 2 and 3, used for the energy observable.
* **Observables.**
  * The ⟨Ẑ_j⟩ charge distribution of the light quarks after the heavy quark moves from x = 0 to x = 1, with
    evolution to t = 1.0.
  * Energy loss, from the change in light-quark energy.
* **Relevance.**
  * This is the closest physics on Heron: SU(2) 1+1D with explicit heavy quarks.
  * It differs from the target in two ways:
    * The light quarks are fully dynamical with color, rather than in the heavy-quark-limit two-state truncation.
    * It runs only one Trotter step, at much larger depth (398, against the bundle's 44 to 172).
  * Its mitigation stack is the one the bundle defers to round 2.
  * The authors report modest systematic errors remaining after ODR. This is a useful caution for ODR-lite at
    depth.

**A2. Ilčić et al. (2026).**
* **Citation.** F. Ilčić, R. Majumdar, E. Mathew, Md. O. Ali, N. Earnest-Noble, I. Raychowdhury, "Observation of
  Robust and Coherent Non-Abelian Hadron Dynamics on Noisy Quantum Processors", arXiv:2602.18080 (v3, May 2026).
  No journal reference found.
* **Group.** BITS Pilani, K K Birla Goa Campus; IBM Quantum (India Research Lab and T.J. Watson).
* **Platform.** ibm_boston (156-qubit IBM Heron).
* **Model.**
  * SU(2) 1+1D with staggered fermions in the loop-string-hadron (LSH) formulation, using a weak-coupling
    approximation.
  * Couplings x = 50, 100, 200.
  * 60-site lattice with open boundary conditions.
* **Qubits.** 120 (two per site).
* **Two-qubit cost.**
  * Two-qubit depth is 13t − 1 for t Trotter steps: 259 at 20 steps and 324 at 25 steps.
  * More than 17,000 two-qubit gates and 90,000 single-qubit gates in total.
* **Mitigation.**
  * Readout-error mitigation only.
  * 10,000 shots per Trotter step.
  * The strong-coupling vacuum is evolved alongside the meson state and subtracted.
* **Observables.**
  * Site-resolved quark and antiquark number n_f(r,t), with the vacuum subtracted.
  * The meson's light-cone spreading.
  * The breathing-mode frequency ω of the meson, as a function of x.
* **Relevance.**
  * Same gauge group and dimension.
  * Same differential string-minus-vacuum protocol as D_x(t).
  * Same device family.
  * The encoding (LSH) and coupling regime differ.
  * It shows a coherent vacuum-subtracted signal out to two-qubit depth about 324 with readout mitigation only.
    That is an upper-side benchmark for raw D_x on Heron.
  * It does not cite 2411.05915.

**A3. Ciavarella, de Putter, Younis, Rrapaj (2026).**
* **Citation.** "Quantum Simulations of Two-Dimensional Non-Abelian Adjoint String Breaking", arXiv:2608.28752.
  No journal reference found.
* **Group.** LBNL (Physics Division, NERSC); IBM Quantum (Yorktown Heights).
* **Platform.** ibm_boston (IBM Heron r3, 156 qubits).
* **Model.**
  * Pure SU(2) 2+1D on a triangular lattice, with a local Krylov electric truncation (one qubit per plaquette).
  * Adjoint strings whose endpoints are dynamical gluons.
  * g = 1.4 (strong coupling) and g = 1.1.
* **Qubits.**
  * 8×8 lattice with the geometric encoding: 148 qubits, including ancillas.
  * 16×8 lattice with the dense encoding (compiled with BQSKit): all 156 qubits.
* **Two-qubit cost.**
  * 8×8, 4 steps: depth 146, 5,034 two-qubit gates.
  * 8×8, 6 steps: depth 218, 7,634 two-qubit gates.
  * 16×8, 8 steps (t = 4): CZ depth 577, 16,134 CZ. This run is qualitative only and used neither ODR nor ZNE.
* **Mitigation.**
  * Dynamical decoupling, Pauli twirling and TREX.
  * ODR and ZNE.
  * Averaging over reflection symmetry.
  * Post-selection on ancillas; only 15 to 50% of shots survived.
* **Observables.**
  * The electric energy on each link.
  * The probabilities that the adjoint string breaks or oscillates.
  * Rates of oscillation and glueball production.
* **Relevance.**
  * Same author and toolchain as the target, now on Heron r3.
  * Quantitative agreement with tensor networks at depths 146 to 218 is the closest depth-matched
    non-Abelian benchmark for the bundle's 140 to 172.
  * The physics differs: 2+1D, pure gauge, adjoint rather than fundamental charges.

**A4. Chen, Chen, Meher, Müller, Schäfer, Yao (2026).**
* **Citation.** "Local thermalization of SU(2) lattice gauge fields on quantum computers", JHEP 10 (2026) 137,
  arXiv:2603.23948.
* **Group.** National Taiwan University; NCTS Taiwan; University of Washington; Duke; Regensburg.
* **Platform.** ibm_aachen, ibm_fez, ibm_boston, ibm_torino and ibm_kingston, depending on availability.
* **Model.**
  * Pure SU(2) on linear plaquette chains, quasi-2+1D, with j_max = 1/2 (one qubit per plaquette).
  * ag² = 1.2.
  * First-order Trotter with δt = 1/3, run to t = 1 (3 steps), starting from the strong-coupling vacuum.
* **Qubits.** Chains of N = 5 to 151 plaquettes, one qubit each.
* **Two-qubit cost.**
  * Two-qubit depth per step is 24 for N ≤ 101, 149 for N = 133 and 198 for N = 151.
  * Two-qubit gates per step are 964 for N = 101 and 2596 for N = 151.
* **Mitigation.**
  * Dynamical decoupling and Pauli twirling.
  * ODR from equal forward and backward steps, interpolated for odd step counts.
  * 4,000 shots per Pauli string, or 8,000 for N = 101 and 133.
* **Observables.** The entanglement spectrum, Rényi-2 entropy and anti-flatness of subsystems of 1 to 3 plaquettes,
  obtained by tomography.
* **Relevance.**
  * Same SU(2) j = 1/2 encoding class and the same forward/backward ODR, on Heron.
  * Agreement holds up to N = 101 and breaks down for N > 129, where SWAP routing overhead appears.
  * This supports the bundle's choice of a native 12-qubit ring that needs no SWAPs.

**A5. Froland, Grabowska, Li (2025).**
* **Citation.** "Simulating Fully Gauge-Fixed SU(2) Hamiltonian Dynamics on Digital Quantum Computers",
  arXiv:2512.22782. No journal reference found.
* **Group.** IQuS, University of Washington.
* **Platform.** ibm_fez (156-qubit Heron).
* **Model.**
  * Fully gauge-fixed SU(2) Hamiltonian in the mixed basis.
  * Two plaquettes with open boundary conditions; Pauli truncation δ = 0.66; g = 0.5.
* **Qubits.** 5 per circuit. Up to 20 copies ran in parallel, with 100 active qubits per job.
* **Two-qubit cost.** Tabulated circuit depth is 25 at t = 0.1, 48 at t = 0.2 and 0.3, and 51 at t = 0.4 to 0.6.
* **Mitigation.**
  * Dynamical decoupling.
  * Pauli twirling (20 to 60 twirls) and TREX (8 per Pauli twirl); 100 shots per circuit.
  * ODR. Small t used Cliffordized mitigation circuits; larger t used the forward/backward Trotter structure.
* **Observables.** ⟨H_B⟩ (magnetic energy) for t = 0.1 to 0.6. At t = 0.6 the hardware gives 0.549(11) against an
  exact value of 0.5471.
* **Relevance.** A small-depth check of ODR on the Heron r2 family with SU(2). It does not study string breaking.

**A6. Froland & Grabowska (2026).**
* **Citation.** "Measuring Non-Stabilizerness in an SU(2) Lattice Gauge Theory", arXiv:2606.14842. No journal
  reference found.
* **Group.** IQuS, University of Washington.
* **Platform.** **ibm_marrakesh** (Heron r2).
* **Model.** SU(2) on two plaquettes, using the same gauge-fixed, Pauli-truncated construction as A5. One
  second-order Trotter step at varying step size.
* **Qubits.** 5-qubit patches, run in parallel. Qubits were filtered to readout error below 0.05 and two-qubit
  error below 0.01.
* **Two-qubit cost.** Non-parallelizable CNOT depth 51.
* **Mitigation.**
  * Pauli twirling (28 twirls), measurement twirling (5) and dynamical decoupling.
  * "Bit String Decoherence Renormalization" (BSDR).
* **Observables.** Stabilizer Rényi entropy, from randomized measurements with 100 to 200 random Cliffords.
* **Relevance.**
  * The only SU(2) LGT hardware run found on the bundle's exact backend.
  * BSDR renormalizes bitstring distributions rather than single Pauli expectation values. The bundle's C_x is a
    function of bitstrings, so this is a candidate refinement over sqrt(P_return) scaling.

**A7. Hayata & Hidaka (2024/2025).**
* **Citation.** "Floquet evolution of the q-deformed SU(3)_1 Yang-Mills theory on a two-leg ladder",
  Phys. Rev. D 111, 034513 (2025), arXiv:2409.20263.
* **Group.** Keio University; RIKEN iTHEMS; YITP Kyoto.
* **Platform.** ibm_fez (156-qubit Heron). Typical median errors at submission were 2.96×10⁻³ (CZ), 2.93×10⁻⁴
  (SX) and 1.76×10⁻² (readout).
* **Model.**
  * q-deformed SU(3)_1 pure gauge on a two-leg ladder with open boundary conditions.
  * Each plaquette is a qutrit encoded in two qubits.
  * Floquet circuits with a large Trotter step; K = 0.1, 0.5, 0.7, 2.0.
* **Qubits.** 62 (31 plaquettes).
* **Two-qubit cost.** No total count was extracted. The runs fail before 15 Trotter steps.
* **Mitigation.**
  * Pauli twirling (32 randomizations), TREX, 100,000 shots.
  * Dynamical decoupling disabled. ZNE was not used because the gate count exceeded service limits.
  * Rescaling based on a global depolarizing model, plus a second post-processing method.
* **Observables.** The fundamental Wilson loop at the chain center, as a function of Trotter step.
* **Relevance.** Non-Abelian dynamics on the Heron r2 family at 62 qubits, with a similar mitigation stack. The
  model and observable differ from the bundle.

**A8. Ciavarella & Bauer (2024).**
* **Citation.** "Quantum Simulation of SU(3) Lattice Yang-Mills Theory at Leading Order in Large-Nc Expansion",
  Phys. Rev. Lett. 133, 111901 (2024), arXiv:2402.10265.
* **Group.** LBNL; UC Berkeley.
* **Platform.** ibm_torino (133-qubit Heron).
* **Model.**
  * SU(3) 2+1D pure gauge at leading order in 1/Nc.
  * Plaquette basis with a local-energy truncation (one qubit per plaquette, with a constraint on neighbors).
  * Open boundary conditions; g = 1.
* **Qubits.**
  * 5×5 lattice: 39 qubits, 16 of them for the system (4×4 plaquettes).
  * 8×8 lattice: 49 system qubits plus communication ancillas. The total is not stated.
* **Two-qubit cost.** CNOT depth 113 (abstract). CNOT depth is 45 per Trotter step, or 23 for the first step.
* **Mitigation.**
  * XX dynamical decoupling.
  * Pauli twirling: 75 twirls × 5,000 shots.
  * T-REX.
  * ODR whose mitigation circuit uses Δt = 0.
  * CNOT-noise extrapolation between r = 1 and r = 1.5, made by tripling CNOTs with probability 0.25.
  * Several Δt values, used to reach late times.
* **Observables.** The average probability that a plaquette is excited, which is proportional to the electric
  energy.
* **Relevance.** Same author and mitigation lineage as the target on Heron r1. A different gauge group and
  dimension.

### 2B. Non-Abelian dynamics on other platforms

**B1. John et al. (2026).**
* **Citation.** M. John, K. Pareek, P. Tirler, T. Gollerthan, M. Meth, L. Gerster, P. Zoller,
  D. González-Cuadra, T. V. Zache, M. Ringbauer, "Non-Abelian String-Breaking Dynamics on a Qudit Quantum
  Computer", arXiv:2605.05841. No journal reference found.
* **Group.** Universität Innsbruck (experimental and theoretical physics); IQOQI Innsbruck.
* **Platform.** Trapped-ion qudit processor using ⁴⁰Ca⁺, with local dimension up to d = 8 per ion.
* **Model.**
  * Pure SU(2) with the q-deformed SU(2)_2 truncation, so fluxes up to j = 1.
  * A three-plaquette ladder in the quasi-1D anisotropic limit, written in a "bubble chain" basis via F-moves.
  * Static boundary charges of J = 1/2 (fundamental, unbreakable) and J = 1 (adjoint, breakable).
* **Qubits.** 3 qudits, one per plaquette.
* **Two-qubit cost.** Two symmetric second-order Trotter steps used 67 two-qudit MS gates. A qubit compilation of
  the same circuit would need 1088 entangling gates.
* **Mitigation.** Post-selection onto the physical subspace, discarding up to 27% of shots.
* **Observables.**
  * Populations of string configurations.
  * Oscillations of the fundamental string, against breaking of the adjoint string through gluonic excitations.
* **Relevance.** Explicitly non-Abelian string breaking on hardware, but in pure gauge with no dynamical quarks.
  Useful for the physics, not as a hardware benchmark.

**B2. Kaji et al. (2026).**
* **Citation.** T. Kaji, J. R. Stryker, Y. Iiyama, L. Nagano, E. Rinaldi, C. W. Bauer, K. Terashi, "Trapped-ion
  quantum simulation of (1+1)D SU(2) lattice gauge theory via loop-string-hadron formulation", arXiv:2610.24091.
  No journal reference found.
* **Group.** ICEPP, University of Tokyo; LBNL; Keio; Quantinuum; Leinweber Institute, Berkeley.
* **Platform.** Quantinuum System Model H2. The data section says H2-2.
* **Model.**
  * SU(2) 1+1D with one fermion flavor, in the LSH formulation.
  * The j = 1 flux sector is reachable through a two-qubit bosonic register.
  * 4 staggered sites, open boundary conditions, a nonzero external flux.
* **Qubits.** 13, including one ancilla.
* **Two-qubit cost.** 226 ZZPhase gates per first-order Trotter step, for up to 6 steps (t = 7.5).
* **Mitigation.**
  * Rescaling under a depolarizing model.
  * Gauss-law post-selection; the discard rate reached 0.74 at 6 steps.
  * Root-mean-square deviation fell by about 60% with rescaling and about 75% with post-selection.
  * 100 to 540 shots per circuit.
* **Observables.** Electric-energy density as a function of time.
* **Relevance.** Same theory family (SU(2) 1+1D with matter), but a less severe truncation and a different
  platform.

**B3. Hayata, Hidaka, Kikuchi (2026).**
* **Citation.** "Digital quantum simulation of q-deformed SU(2) Yang-Mills theory on a trapped-ion quantum
  computer", Phys. Rev. Research 8, 033137 (2026), arXiv:2601.13530. The arXiv v1 title is "Onset of
  thermalization of q-deformed SU(2) Yang–Mills theory on a trapped-ion quantum computer".
* **Group.** Keio; RIKEN iTHEMS; ICEPP Tokyo; YITP Kyoto; Quantinuum K.K.
* **Platform.** Quantinuum H2-1.
* **Model.** 2+1D q-deformed SU(2)_3 restricted to integer spins (Fibonacci anyons) on a honeycomb lattice,
  implemented with F-move circuits.
* **Qubits.** 18 system qubits plus 2 ancillas (20 total, for 2 steps) or plus 8 ancillas (26 total, for 3 steps).
* **Two-qubit cost.**
  * About 650 ZZ gates for 3 Trotter steps, scaling roughly as 50 + 300(m − 1) for m steps.
  * ZZ depth 112 for two steps.
  * Up to 47 sequential F-moves.
* **Mitigation.**
  * Dynamical decoupling; idle errors were the dominant noise.
  * F-moves executed in parallel.
  * 200 shots per circuit.
* **Observables.** The Wilson loop, tracked for thermalization.
* **Relevance.** Non-Abelian hardware context only.

**B4. Than et al. (2025).**
* **Citation.** A. T. Than, Y. Y. Atas, A. Chakraborty, J. Zhang, M. T. Diaz, K. Wen, X. Liu, R. Lewis,
  A. M. Green, C. A. Muschik, N. M. Linke, "The phase diagram of quantum chromodynamics in one dimension on a
  quantum computer", Nat. Commun. 16, 10288 (2025), arXiv:2501.00579.
* **Group.** JQI/UMD; IQC Waterloo; York; Perimeter; William & Mary.
* **Platform.** A chain of ¹⁷¹Yb⁺ ions with motional-mode ancillas.
* **Model.**
  * SU(2) and SU(3) in 1D, with quarks, on a single unit cell; x = 1, m = 0.5.
  * VQE for thermal states at finite chemical potential and temperature.
  * Charge-singlet measurements.
* **Repetitions.** 2000 per σz measurement for SU(2) and 3000 for SU(3).
* **Observables.** The transition from vacuum-dominated to baryon-dominated thermal states as the chemical
  potential varies.
* **Relevance.** Thermal and static, not real-time dynamics. Context only.

**B5. Farrell et al. (2023), QCD in 1+1D part II.**
* **Citation.** "Preparations for quantum simulations of quantum chromodynamics in 1+1 dimensions. II.
  Single-baryon β-decay in real time", Phys. Rev. D 107, 054513 (2023), arXiv:2209.10781.
* **Group.** IQuS, University of Washington.
* **Platform.** Quantinuum H1-1 (20 qubits).
* **Model.** SU(3) 1+1D with two flavors plus a weak four-Fermi interaction, on a single site (16 qubits per
  site).
* **Two-qubit cost.** 59 ZZ gates for 1 Trotter step and 212 for 2.
* **Mitigation.** Post-selection on physical states only (B = 1, L = 0); about 90% of events survived for 1 step
  and about 50% for 2. 200 shots per circuit.
* **Observables.** Probability of β-decay.
* **Relevance.** Context only.

**B6. Chernyshev et al. (2026).**
* **Citation.** "Pathfinding Quantum Simulations of Neutrinoless Double-Beta Decay", Nat. Commun. 17, 1826 (2026),
  arXiv:2506.05757.
* **Group.** IQuS, University of Washington; LANL Theoretical Division; IonQ.
* **Platform.** IonQ Forte Enterprise.
* **Model.** 1+1D QCD plus weak interactions on two sites.
* **Qubits.** 32, plus 4 flag qubits for error mitigation.
* **Two-qubit cost.** Benchmark circuits used up to 2,356 two-qubit gates.
* **Relevance.** Peripheral: non-Abelian dynamics on hardware, but not string breaking.

### 2C. Early non-Abelian work on IBM hardware (before Heron)

**C1. Klco, Stryker, Savage (2020).**
* **Citation.** "SU(2) non-Abelian gauge field theory in one dimension on digital quantum computers",
  Phys. Rev. D 101, 074512 (2020), arXiv:1908.06935.
* **Group.** Institute for Nuclear Theory, University of Washington.
* **Platform.** IBM Q Tokyo, using a four-qubit loop.
* **Model.** Pure SU(2) plaquette string: two plaquettes, periodic boundary conditions, Λ_j = 1/2, g² = 0.2.
* **Qubits.** 4.
* **Two-qubit cost.** 1 or 2 Trotter steps. The total CNOT count is not stated in the text I read.
* **Mitigation.**
  * Constrained inversion of a 16×16 readout-calibration matrix.
  * Linear CNOT-noise extrapolation (r = 1, 2).
  * Post-selection into the gauge-invariant space.
* **Observables.**
  * Electric energy of plaquette 1.
  * Survival probability in the physical subspace: about 45% raw and about 65% extrapolated for N_Trot = 1, and
    about 25% for N_Trot = 2.
* **Relevance.** Historical: the first SU(2) j = 1/2 dynamics on IBM hardware.

**C2. Atas et al. (2021).**
* **Citation.** "SU(2) hadrons on a quantum computer via a variational approach", Nat. Commun. 12, 6499 (2021),
  arXiv:2102.08920. The arXiv title omits "via a variational approach".
* **Group.** IQC Waterloo; York; Perimeter.
* **Platform.** ibmq_casablanca (7 qubits) for the baryon; IBM Athens for the meson.
* **Model.** SU(2) 1+1D with staggered fermions and the gauge field eliminated. N = 4 sites for the baryon, N = 2
  for the meson. VQE.
* **Qubits.** 8 reduced to 4 (baryon) or 6 (vacuum) by circuit splitting; 3 for the meson.
* **Two-qubit cost.** Not stated; the baryon circuit needed one SWAP.
* **Mitigation.**
  * Readout calibration.
  * CNOT-noise extrapolation, replacing each CNOT with 3 or 5.
  * 36 Pauli terms × 8024 shots.
* **Observables.** Baryon and meson masses.
* **Relevance.** Static spectroscopy, not dynamics.

**C3. Rahman, Lewis, Mendicelli, Powell (2022).**
* **Citation.** "Self-mitigating Trotter circuits for SU(2) lattice gauge theory on a quantum computer",
  Phys. Rev. D 106, 074502 (2022), arXiv:2205.09247.
* **Group.** York University.
* **Platform.** ibm_lagos (7-qubit Falcon).
* **Model.** Pure SU(2) truncated to j ∈ {0, 1/2}, so one qubit per plaquette. Open rows of 2 and 5 plaquettes.
  x = 2.0, and x = 0.8 for the traveling excitation.
* **Qubits.** 2 and 5.
* **Two-qubit cost.**
  * Two plaquettes: 4 CNOTs per second-order step, with circuits of a few hundred CNOTs in total.
  * Five plaquettes: 22 CNOTs per step, 94 CNOTs for 4 steps, and 282 with CNOTs tripled for ZNE.
* **Mitigation.**
  * "Self-mitigation": one run goes N steps forward, and a mitigation run goes N/2 forward and N/2 backward.
  * Randomized compiling: 148 physics and 148 mitigation randomizations.
  * Custom measurement mitigation and linear ZNE.
  * 300 circuits × 10⁴ shots per time point.
* **Observables.** Plaquette-excitation probabilities as a function of time.
* **Relevance.** The origin of the forward/backward (mirror) reference technique that ODR and the bundle's mirror
  circuits descend from.

**C4. Ciavarella, Klco, Savage (2021).**
* **Citation.** "Trailhead for quantum simulation of SU(3) Yang-Mills lattice gauge theory in the local multiplet
  basis", Phys. Rev. D 103, 094501 (2021), arXiv:2101.10227.
* **Platform.** IBM Athens (5 linear qubits).
* **Model.** SU(3) on 1 and 2 plaquettes; g = 1.
* **Qubits.** The two middle qubits stored the truncated plaquette.
* **Mitigation.** CNOT extrapolation (r = 3, 5, 7; linear and quadratic), the Qiskit measurement filter, and
  post-selected voting with auxiliary qubits.
* **Observables.** Plaquette electric energy over time.
* **Relevance.** Historical context.

**C5. Ciavarella & Chernyshev (2022).**
* **Citation.** "Preparation of the SU(3) lattice Yang-Mills vacuum with variational quantum methods",
  Phys. Rev. D 105, 074504 (2022), arXiv:2112.09083.
* **Platform.** ibmq_manila.
* **Model.** SU(3) single plaquette and plaquette chains, with VQE. Ansätze for chains are built by domain
  decomposition and stitching.
* **Mitigation.** Measurement filter and linear CNOT extrapolation (r = 3, 5, 7).
* **Relevance.** The lineage of scalable VQE state preparation that leads to SC2-VQE.

**C6. Farrell et al. (2023), QCD in 1+1D part I.**
* **Citation.** "Preparations for quantum simulations of quantum chromodynamics in 1+1 dimensions. I. Axial
  gauge", Phys. Rev. D 107, 054512 (2023), arXiv:2207.01731.
* **Platform.** ibmq_jakarta and ibm_perth (7 qubits each); D-Wave Advantage for the spectrum.
* **Model.** SU(3) QCD with Nf = 1 on one spatial site.
* **Mitigation.** Twirled circuits with zeroed-angle mitigation circuits, post-selection on physical states, and a
  correlated bootstrap.
* **Observables.** Vacuum-to-vacuum and vacuum-to-qq̄ probabilities.
* **Relevance.** Context only.

**C7. Atas et al. (2023).**
* **Citation.** "Simulating one-dimensional quantum chromodynamics on a quantum computer: Real-time evolutions of
  tetra- and pentaquarks", Phys. Rev. Research 5, 033184 (2023), arXiv:2207.03473.
* **Platform.** ibm_peekskill, ibm_geneva and ibmq_lima.
* **Model.** SU(3) 1+1D with one quark flavor.
* **Two-qubit cost.** N_T·10 CNOTs and total depth N_T·25+1, with N_T up to 8.
* **Mitigation.** Self-mitigation; 2048 shots.
* **Observables.** Real-time evolution of hadron-sector probabilities; energy gaps by Bayesian inference.
* **Relevance.** Context only.

**C8. Kavaki & Lewis (2024).**
* **Citation.** "From square plaquettes to triamond lattices for SU(2) gauge theory", Commun. Phys. 7, 208 (2024),
  arXiv:2401.14570.
* **Platform.** ibm_lagos for the two-plaquette run; ibm_brisbane for the triamond unit cell.
* **Method.** Imaginary-time evolution to the ground state.
* **Mitigation.**
  * Self-mitigation and readout mitigation.
  * Randomized compiling: 50 compilings × 10⁴ shots on ibm_lagos; 32 to 50 compilings × 2000 shots on
    ibm_brisbane.
* **Relevance.** Not real-time dynamics.

**C9. Kavaki & Lewis (2025).**
* **Citation.** "False vacuum decay in triamond lattice gauge theory", Phys. Rev. D 112, 014502 (2025),
  arXiv:2503.01119.
* **Platform.** ibm_brisbane (Eagle).
* **Hardware run.** One imaginary-time benchmark on a 12-qubit periodic ring, using self-mitigation, readout
  mitigation and randomized compiling with 1000 shots per compiling. The real-time false-vacuum results are
  classical.
* **Relevance.** Another 12-qubit heavy-hex ring embedding with mirror-type self-mitigation.

**C10. Ciavarella (2023).**
* **Citation.** "Quantum simulation of lattice QCD with improved Hamiltonians", Phys. Rev. D 108, 094513 (2023),
  arXiv:2307.05593.
* **Hardware run.** One small 3+1D strong-coupling system on IBM Perth.
* **Relevance.** Context only.

### 2D. Abelian string-breaking and confinement experiments (device and observable comparators)

**D1. Cobos et al. (2025).**
* **Citation.** J. Cobos, J. Fraxanet, C. Benito, F. di Marcantonio, P. Rivero, K. Kapás, M. A. Werner,
  Ö. Legeza, A. Bermudez, E. Rico, "Real-Time Dynamics in a (2+1)-D Gauge Theory: The Stringy Nature on a
  Superconducting Quantum Simulator", arXiv:2507.08088 (v1). No journal reference found.
* **Group.** UPV/EHU Bilbao; IBM Quantum; IFT UAM-CSIC; Wigner RCP Budapest; TUM IAS; DIPC; IKERBASQUE; CERN-TH.
* **Platform.** **ibm_kingston and ibm_marrakesh** (Heron r2, 156 qubits).
* **Model.** The Z2-Higgs model in 2+1D, with dynamical matter on vertex qubits and gauge fields on link qubits,
  embedded in the heavy-hex lattice.
* **Qubits and two-qubit cost.**
  * 2×2 lattice: 35 qubits, 2280 two-qubit gates at dt = 0.15.
  * 3×3 lattice: 68 qubits, 4286 two-qubit gates at dt = 0.125.
  * 7×3 lattice: 144 qubits.
  * A 1+1D chain with L = 21: 41 qubits.
  * Up to 192 two-qubit layers. Circuit depth follows D = 6·N_e·L.
* **Mitigation.**
  * Gauge dynamical decoupling and Gauss-sector correction.
  * Pauli twirling.
  * ODR calibrated with mirror circuits. These beat Cliffordized calibration circuits at long times.
  * 300,000 shots per circuit, 600,000 per time step.
* **Observables.**
  * Occupation at the string endpoints, resolving longitudinal "yo-yo" and transverse bending modes.
  * Four-body string-configuration operators.
  * Fragmentation and recombination of multiple strings.
* **Relevance.**
  * Same backend as the bundle.
  * The closest published use of mirror circuits as the ODR reference on Heron r2.
  * Abelian Z2.

**D2. Alexandrou, Athenodorou, Blekos, Polykratis, Kühn (2025).**
* **Citation.** "Realizing string breaking dynamics in a Z2 lattice gauge theory on quantum hardware",
  Phys. Rev. D 112, 114506 (2025), arXiv:2504.13760.
* **Group.** The Cyprus Institute; DESY Zeuthen.
* **Platform.** ibm_marrakesh for VQE and the static potential; ibm_fez for real-time flux-tube dynamics.
* **Model.** Z2 1+1D with Kogut-Susskind staggered fermions and static charges. Dynamics use J = 0.5, m = 0.1,
  ε = 0.15, Δt = 0.5, up to 10 steps, with a d = 7 flux tube.
* **Qubits.** 19 (L = 10).
* **Two-qubit cost.** Not found in the text I read.
* **Mitigation.** ZNE by gate folding, with linear and exponential fits, and TREX.
* **Observables.** Static potential V(d); site-resolved modular charge; electric field on each link.
* **Relevance.** String breaking between static charges, read out as a charge profile per site, on the bundle's
  device family. Abelian.

**D3. Azad, Inajetovic, Kühn, Pappa (2026).**
* **Citation.** "Barren-plateau free variational quantum simulation of Z2 lattice gauge theories",
  Phys. Rev. D 114, 074503 (2026), arXiv:2507.19203.
* **Platform.** ibm_marrakesh (156-qubit Heron r2).
* **Model.** Z2 two-leg ladder with staggered fermions. The hardware result uses P = 2 plaquettes.
* **Experiment.** Static string breaking via VQE energies with charges placed at different separations.
* **Mitigation.** ZNE and TREX; 5000 shots × 20 runs.
* **Observables.** ⟨Z⟩ on matter, ⟨X⟩ on links, and V(d).
* **Relevance.** Static only. Same backend.

**D4. Schuhmacher, Su, Osborne, Gandon, Halimeh, Tavernelli (2025).**
* **Citation.** "Observation of hadron scattering in a lattice gauge theory on a quantum computer",
  arXiv:2505.20387. No journal reference found.
* **Group.** IBM Research Zurich; EPFL; MIT; MPQ; MCQST.
* **Platform.** ibm_marrakesh.
* **Model.** U(1) quantum link model, 1+1D QED with a Θ-term, with gauge fields integrated out.
* **Qubits.** Up to 45.
* **Two-qubit cost.** Up to 35 Trotter steps at Δt = 1/κ; two-qubit depth 280 (8 two-qubit layers per step).
* **Mitigation.** Marginal Distribution Error Mitigation (mDEM), a Clifford-based method.
* **Observables.** Local matter and field profiles in electron-positron and meson collisions.
* **Relevance.** Same backend. Shows that depth 280 is usable for local observables with mDEM. Abelian.

**D5. Gandon, Mariani, Banerjee, Huffman, Kanwar, Tacchino, Wiese, Tavernelli (2026).**
* **Citation.** "String dynamics of a (2+1)D U(1) quantum link model on a digital quantum computer",
  arXiv:2606.19601. No journal reference found.
* **Group.** IBM Research Zurich; ETH; Turin; Southampton; Wake Forest; Edinburgh; Bern.
* **Platform.** ibm_pittsburgh. Reported median errors: CZ 1.6×10⁻³, single-qubit 3.4×10⁻⁴, readout 1.3×10⁻².
* **Model.** Pure-gauge U(1) quantum link model in dual height variables, on a hexafoil lattice matched to the
  heavy-hex layout.
* **Qubits.** Up to 112.
* **Mitigation.** Twirling of gates and readout; learned noise inverted in zeroth-order Clifford perturbation
  theory.
* **Observables.** Petal flux densities, which track transverse string fluctuations up to 20 Trotter layers
  (dt = 0.4).
* **Relevance.** The strings cannot break because there is no matter.

**D6. Farrell, Illa, Ciavarella, Savage (2024): Schwinger vacuum on 100 qubits.**
* **Citation.** "Scalable Circuits for Preparing Ground States on Digital Quantum Computers: The Schwinger Model
  Vacuum on 100 Qubits", PRX Quantum 5, 020315 (2024), arXiv:2308.04481.
* **Group.** IQuS, University of Washington.
* **Platform.** ibm_brisbane (L ≤ 40) and ibm_cusco (L = 50), both 127-qubit Eagle.
* **Model.** Schwinger-model vacuum prepared by SC-ADAPT-VQE.
* **Qubits and two-qubit cost.** 100 qubits and 788 CNOTs.
* **Mitigation.**
  * M3 readout mitigation, dynamical decoupling and Pauli twirling.
  * ODR (introduced in this paper).
  * 150 twirls × 8×10³ shots on cusco; 40 twirls on brisbane.
* **Observables.** Chiral condensate and charge-charge correlators.
* **Relevance.** The origin of SC-ADAPT-VQE and ODR, which SC2-VQE and the bundle's ODR-lite descend from.

**D7. Farrell, Illa, Ciavarella, Savage (2024): Schwinger hadron dynamics on 112 qubits.**
* **Citation.** "Quantum simulations of hadron dynamics in the Schwinger model using 112 qubits",
  Phys. Rev. D 109, 114510 (2024), arXiv:2401.08044.
* **Platform.** ibm_torino (133-qubit Heron).
* **Model.** Hadron wavepackets in the Schwinger model, L = 56.
* **Qubits.** 112.
* **Two-qubit cost.** Up to 14 second-order Trotter steps; 13,858 two-qubit gates; CNOT depth 370.
* **Mitigation.** Dynamical decoupling, M3, Pauli twirling on the CZ gates, and ODR.
* **Observables.** Local chiral condensate.
* **Relevance.** A depth benchmark on Heron with the target's mitigation lineage. Abelian.

**D8. Cochran et al. (Google, 2025).**
* **Citation.** "Visualizing dynamics of charges and strings in (2+1)D lattice gauge theories", Nature 642, 315
  (2025), arXiv:2409.17142.
* **Group.** Google Quantum AI and Google Research; Princeton; TUM; MCQST; and others.
* **Platform.** 72-qubit Google Sycamore.
* **Model.** Z2 LGT in 2+1D, in toric-code form plus an electric-field term.
* **Qubits.** All experiments fit on a 45-qubit grid; the dynamics use a 35-qubit grid.
* **Two-qubit cost.** 116 CZ per Trotter step; about 1,075 entangling gates for state preparation plus 9 steps;
  up to 10 cycles (80 two-qubit layers).
* **Mitigation.**
  * Randomized compiling: 30 instances, about 400 post-selected shots each.
  * Dynamical decoupling with X echoes.
  * Post-selection on ancillas and on excitation number.
  * Global depolarizing mitigation and readout mitigation.
* **Observables.**
  * Separation and positions of the charges.
  * Imaging of the string, with transverse fluctuation regimes.
  * A resonance at which string breaking is facilitated.
* **Relevance.** Abelian 2+1D on a different platform.

**D9. Mildenberger, Mruczkiewicz, Halimeh, Jiang, Hauke (2025).**
* **Citation.** "Confinement in a Z2 lattice gauge theory on a quantum computer", Nat. Phys. 21, 312 (2025),
  arXiv:2203.08905. The arXiv v3 title starts "Probing confinement…".
* **Group.** Trento (BEC Center, INFN-TIFPA); Google Quantum AI; LMU/MCQST.
* **Platform.** A Sycamore-class chip.
* **Model.** Z2 1+1D with matter, tunable from a Z2 constraint toward a U(1) constraint.
* **Qubits.** Up to 21.
* **Two-qubit cost.** 8 two-qubit layers per step; up to 25 steps, two-qubit depth up to 202.
* **Mitigation.** Post-selection on the Gauss law and total charge; averaging over 5 to 10 qubit placements;
  50,000 to 200,000 shots.
* **Observables.** Spreading versus confinement of a matter defect; electric field; violations of the gauge
  constraint.
* **Relevance.** Abelian context.

**D10. González-Cuadra et al. (QuEra/Harvard/Innsbruck, 2025).**
* **Citation.** "Observation of string breaking on a (2+1)D Rydberg quantum simulator", Nature 642, 321 (2025),
  arXiv:2410.16558.
* **Platform.** QuEra Aquila: analog, ⁸⁷Rb, up to 256 atoms programmable.
* **Model.** An emergent U(1) LGT with dynamical matter on a Kagome-atom (hexagonal-link) geometry.
* **Atoms.** 59 for the phase diagram; 31 and 39 for the quenches.
* **Two-qubit cost.** None; the evolution is analog, with quenches up to 1.6 µs.
* **Mitigation.** None in the digital sense. Detection fidelity is about 0.95 for Rydberg atoms and 0.99 for
  ground-state atoms.
* **Observables.** Probabilities of broken versus unbroken string configurations; a many-body resonance in the
  quench dynamics.
* **Relevance.** Abelian, analog.

**D11. De et al. (UMD/Duke, 2024).**
* **Citation.** "Observation of string-breaking dynamics in a quantum simulator", arXiv:2410.13815 (v1 only).
  INSPIRE and arXiv show no journal reference as of 2026-11-04.
* **Platform.** Analog trapped-ion simulator: ¹⁷¹Yb⁺, L = 13 spins, with dual individual-addressing beam arrays.
* **Model.** Z2 1+1D LGT mapped to an Ising chain; static charges and strings emulated through site-dependent
  longitudinal fields.
* **Observables.** Local magnetization, which is the electric field, and kink (charge) densities after a quench
  of the string tension. Pairs form near the string edges.
* **Relevance.** Abelian and analog.

**D12. Crippa, Jansen, Rinaldi (2026).**
* **Citation.** "Analysis of the confinement string in (2+1)-dimensional Quantum Electrodynamics with a
  trapped-ion quantum computer", Commun. Phys. 9, 46 (2026), arXiv:2411.05628.
* **Group.** DESY Zeuthen; The Cyprus Institute; Quantinuum K.K.; RIKEN.
* **Platform.** Quantinuum H1-1 (20 qubits) and the H1-1E emulator.
* **Model.** Compact U(1) 2+1D with fermions, truncated to Z_{2l+1} with l = 1 (Gray encoding).
* **Qubits and two-qubit cost.**
  * 3×2 lattice: 10 qubits; the resource table gives 152 CNOTs at depth 60.
  * 4×3 lattice: 24 qubits, reduced to 15 by qubit reuse; about 270 Rzz gates.
* **Mitigation.** PMSV, SPAM correction and symmetry post-selection; 512 shots on H1-1.
* **Observables.** Static potential V(r) through the Coulomb, confining and string-breaking regimes; flux
  configurations.
* **Relevance.** Static only.

**D13. Joshi et al. (2026).**
* **Citation.** "Observation of genuine 2+1D string dynamics in a U(1) lattice gauge theory with a tunable
  plaquette term on a trapped-ion quantum computer", arXiv:2604.07436. No journal reference found.
* **Group.** MPQ; LMU; MCQST; Quantinuum; QMUL.
* **Platform.** Quantinuum System Model H2.
* **Model.** U(1) quantum link model with matter on a 5×4 lattice of matter sites.
* **Qubits.** 51.
* **Two-qubit cost.** Two-qubit depth 28 per step; up to 1540 entangling gates.
* **Mitigation.** Post-selection schemes, such as two-bit-flip post-selection.
* **Observables.** Probabilities of string configurations, charge density ⟨n̂⟩ and link ⟨Ŝᶻ⟩; resonant
  annihilation of string segments with pair production.

**D14. Xu et al. (2026).**
* **Citation.** "Observation of glueball excitations and string breaking in a 2+1D Z2 lattice gauge theory on a
  trapped-ion quantum computer", arXiv:2604.07435. No journal reference found.
* **Group.** MPQ; LMU; MCQST; Quantinuum; QMUL.
* **Platform.** Quantinuum H2, using all 56 qubits (per the white paper, 49 link qubits and 7 leakage-detection
  ancillas).
* **Model.** Z2 LGT in 2+1D on a 6×5 lattice of matter sites.
* **Two-qubit cost.** Depth 6 and 128 two-qubit gates per step; more than 1000 entangling gates in total;
  dt = 0.1.
* **Mitigation.** Post-selection by leakage detection; 200 shots.
* **Observables.** Snapshots of strings, charges and closed loops (glueball-like excitations).

**D15. Davoudi, Hsieh, Kadam (2025).**
* **Citation.** "Quantum computation of hadron scattering in a lattice gauge theory", arXiv:2505.20408. No journal
  reference found.
* **Group.** University of Maryland.
* **Platform.** IonQ Forte (32 Yb qubits).
* **Model.** Z2 1+1D with 11 and 27 system qubits; meson wave packets and their collision.
* **Mitigation.** Symmetry-based post-processing, which had little effect.
* **Related paper.** Davoudi, Hsieh, Kadam, Quantum 8, 1520 (2024), arXiv:2402.00840: Z2 wave packets on
  Quantinuum H1-1 with 13 qubits and up to 308 entangling gates.

**D16. Wang et al. (IOP-CAS/BAQIS, 2025).**
* **Citation.** "Observation of Inelastic Meson Scattering in a Floquet System using a Digital Quantum Simulator",
  arXiv:2508.20759. No journal reference found.
* **Platform.** A superconducting processor with 9 transmons in a 3×3 grid; 8 edge qubits used.
* **Model.** A Floquet Z2 LGT-equivalent chain; up to 15 cycles.
* **Observables.** Meson populations resolved by string length, including the fragmentation of a long-string
  meson (a string-breaking signature).

**D17. Hayata, Seki, Yamamoto (2024).**
* **Citation.** "Floquet prethermalization of Z2 lattice gauge theory on superconducting qubits",
  Phys. Rev. D 110, 114503 (2024), arXiv:2408.10079.
* **Platform.** ibm_fez.
* **Model.** Z2 1+1D with Wilson fermions and static boundary charges.
* **Qubits.** 38 and 116.
* **Two-qubit cost.** Up to 10 Trotter steps; CZ count (8N − 6)N_t + N.
* **Mitigation.** TREX, plus ZNE and amplitude-damping mitigation (compared); 100,000 shots.

---

## 3. Excluded: emulator-only, not hardware, or only noted

* **Turro, Ciavarella, Yao, "Classical and quantum computing of shear viscosity for 2+1D SU(2) gauge theory",
  Phys. Rev. D 109, 114511 (2024), arXiv:2402.04221.**
  * The circuits ran only on the Quantinuum H2-1E emulator and the noiseless IBM simulator.
  * The review arXiv:2509.03586 groups this paper with hardware works; its own text says emulator and simulator.
* **Turro & Yao, Phys. Rev. D 111, 094502 (2025), arXiv:2502.17551, and Lee, Turro, Yao, Phys. Rev. D 111, 054514
  (2025), arXiv:2409.13830.** IBM emulator only.
* **Zhang, Guo, Wang, Xing, "Quantum computing of chirality imbalance in SU(2) gauge theory", Phys. Rev. D 111,
  056031 (2025), arXiv:2411.18869.** A variational algorithm for SU(2) 1+1D thermodynamics with 8 qubits. It ran
  "on IBM's real quantum hardware", but the device is not named in the text. Static; not assessed further.
* **Gustafson, Lamm, Lovelace, Musk, "Primitive quantum gates for an SU(2) discrete subgroup: BT", Phys. Rev. D
  106, 114501 (2022), arXiv:2208.12309.** Only gate benchmarks on ibm_nairobi, with fidelities of 14 to 55%. No
  dynamics.
* **Proposals with hardware-ready circuits only:**
  * Calajò et al., PRX Quantum 5, 040309 (2024), arXiv:2402.07987: SU(2) 1+1D on ion qudits.
  * Jiang, Klco, Di Matteo, arXiv:2506.10945: SU(2) on a cube with qudits.
  * Webb-Mack & Klco, arXiv:2605.15076: SU(2)_k circuit bounds.
  * Huie et al., PRX Quantum 7, 010327 (2026), arXiv:2507.18426: an encoding of three qubits per ¹⁷¹Yb atom. Gates
    are demonstrated on hardware; the proposal for 1+1D QCD string breaking uses two atoms.
* **Other noted items:**
  * Andrade et al., arXiv:2608.02756: an induced U(1) LGT on 101 qubits of a 156-qubit IBM processor.
  * Gohar, arXiv:2608.19243: a single-author "HALO" compiler preprint claiming Schwinger-QLM "string rupture" on
    IBM. I did not assess it, so it is not relied on.
  * Hartnett, Liao, Rinaldi, arXiv:2604.14094: an SU(2) matrix model on H2. Not an LGT.
  * Farrell, Zemlevskiy, Illa, Preskill, arXiv:2505.03111: Ising-field-theory scattering on 104 qubits of
    ibm_marrakesh with up to 5,589 two-qubit gates. Not an LGT, but a depth reference on the bundle's backend.
  * Rahman et al., SU(2) on a D-Wave annealer, Phys. Rev. D 104, 034501 (2021), arXiv:2103.08661.
  * Rahman et al., PoS LATTICE2022 025, arXiv:2210.11606.
  * Mendicelli thesis, arXiv:2308.15421.
  * Z. Li thesis, arXiv:2610.28993, which repackages 2512.05210 and 2512.22782.
* **Reviews and white papers used to cross-check completeness:**
  * Halimeh, Mueller, Knolle, Papić, Davoudi, arXiv:2509.03586 (review).
  * Bauer, Ciavarella, Halimeh et al., arXiv:2611.00214 (InQubator white paper). Its Table III lists the realized
    2+1D string-dynamics hardware runs.

---

## 4. Synthesis for the bundle

1. **Reproduction status.** No independent hardware reproduction of the 2411.05915 heavy-quark SU(2) runs was
   found. A run on ibm_marrakesh would add a second device revision (Heron r2) to the single published dataset
   (ibm_torino).
2. **Same-observable comparators.**
   * The bundle's D_x(t) is the target's own vacuum-subtracted site observable.
   * The only other SU(2) hardware study using a string-minus-vacuum differential is Ilčić et al.
     (arXiv:2602.18080), with the LSH encoding on ibm_boston.
   * Alexandrou et al. (arXiv:2504.13760) and Cobos et al. (arXiv:2507.08088) report site- or endpoint-resolved
     charge profiles for Abelian strings on ibm_fez, ibm_marrakesh and ibm_kingston.
3. **Depth context on Heron for local observables.**

   | Paper | Depth reached | Mitigation | Outcome |
   |---|---|---|---|
   | Target, 12 qubits | CNOT depth 204 | full stack | accurate |
   | Ciavarella et al. 2608.28752 | 218 | full stack | quantitative |
   | Ciavarella et al. 2608.28752 | 577 | none | qualitative only |
   | Schuhmacher et al. | 280 | mDEM | usable |
   | Ilčić et al. | 324 | readout only, with vacuum subtraction | coherent signal |
   | Farrell et al. 2401.08044 | 370 | ODR | usable |
   | Li et al. | 398 | ODR + ZNE | small residual systematics |

   The bundle's window runs from 44 to 172. That is inside the range these papers handled, but they all used
   heavier mitigation than round 1, except Ilčić et al. This is context, not a prediction.
4. **Mitigation lineage.**
   * The bundle's mirror circuits belong to a line of forward/backward references: Rahman et al.'s
     self-mitigation, then ODR (Farrell et al. 2024; used in the target), then mirror-circuit ODR calibration
     (Cobos et al.) and BSDR (Froland & Grabowska).
   * Standard ODR renormalizes each operator separately, from the same operator measured on the mitigation
     circuit and averaged over twirls.
   * The bundle's round 1 instead rescales by sqrt of the whole-register return probability. That is a coarser
     correction. Round 2 already plans the full twirled ODR.

---

## 5. Verification notes

* **arXiv IDs.** Every arXiv ID above was resolved through the arXiv API, and the titles and authors match.
* **Journal references.** Each was checked against INSPIRE, and for most against the arXiv `journal_ref` field.
* **Title differences between versions:**
  * 2102.08920: the journal adds "via a variational approach".
  * 2203.08905: the arXiv v3 title starts "Probing confinement…"; the journal title is "Confinement in a Z2 lattice
    gauge theory on a quantum computer".
  * 2601.13530: the v1 title starts "Onset of thermalization…"; the journal title starts "Digital quantum
    simulation…".
* **Candidates on the task list.**
  * Ciavarella and Bauer is PRL 133, 111901 (2024).
  * Crippa et al. was published in 2026 (Commun. Phys. 9, 46).
  * De et al. (2410.13815) and Cobos et al. (2507.08088) are still preprints.
* **Inconsistency inside the white paper arXiv:2611.00214.**
  * Its text and Table III say the only non-Abelian (2+1)D hardware realization is the qudit experiment
    (2605.05841).
  * Yet the same paper cites Ciavarella et al. 2608.28752, an SU(2) 2+1D adjoint string-breaking run on
    ibm_boston, as a hardware string-breaking result (its ref. [17]), and that run is not in Table III.
  * I flag this; I cannot resolve it.

## 6. Unresolved (numbers I could not find in the text I read)

* Klco et al. (1908.06935): total CNOTs per Trotter step or per circuit.
* Atas et al. (2102.08920): total two-qubit count.
* Trailhead (2101.10227), Ciavarella & Chernyshev (2112.09083), and Farrell et al. part I (2207.01731): total
  hardware CNOT counts.
* Atas et al. (2207.03473): qubit count.
* Ciavarella & Bauer (2402.10265): total qubits for the 8×8 run (only "49 system qubits plus ancillas" is
  stated).
* Alexandrou et al. (2504.13760): two-qubit gate counts and depths for the VQE and Trotter circuits.
* Azad et al. (2507.19203): qubit count of the P = 2 ladder used on hardware.
* Hayata & Hidaka (2409.20263): CZ count or depth per Floquet step.
* Gandon et al. (2606.19601): per-step two-qubit depth and the maximum step count. The white paper's "6+8" layers
  and "≤ 32" steps are secondary figures I did not confirm in the primary text, which shows 20 layers in its
  Fig. 4.
* Than et al. (2501.00579): qubit and MS-gate counts.
* Cobos et al.: gate count of the 144-qubit run.
* Ilčić et al.: whether "more than 17000 two-qubit gates" refers to the deepest (25-step) circuit.
* ibm_pittsburgh and ibm_aachen: the papers do not state the Heron revision (r2 or r3), so I did not verify it.
* Journal status: none found for 2410.13815, 2507.08088, 2505.20387, 2505.20408, 2512.05210, 2512.22782,
  2602.18080, 2604.07435, 2604.07436, 2605.05841, 2606.14842, 2606.19601, 2608.28752, 2610.24091 and 2508.20759.
  They may since have been published under different metadata.
* Google Scholar was not searched, and Semantic Scholar was read only through WebFetch. A citing paper indexed in
  neither INSPIRE nor Semantic Scholar would have been missed.

## 7. Files

* This survey: `research/survey.md`.
* Raw metadata: `research/dl/arxiv_batch*.xml`, `research/dl/s*srch_*.xml`, `research/dl/insp_*.json`. The
  citing-paper list is in `research/dl/insp_cites_2411.05915.json` and `.txt`.
* PDFs and extracted text: `research/dl/pdf/*.pdf` and `research/dl/txt/*.txt`.
* Helper parsers I wrote, which read the metadata only: `research/scripts/arx.py`, `research/scripts/insp.py`,
  `research/scripts/kw.sh`.

The `research/` directory is
`/tmp/claude-1000/-run-media-joeyxyxyz-Seagate-Portable-Drive-math-qrh-mnf-addon/85c4595b-ff4a-4c94-98e8-c6ceb1588b0c/scratchpad/research/`.
