# su2hq round-1 bundle: code and run-instruction audit

Bundle audited (read-only): `/home/joeyxyxyz/Downloads/quantum/su2hq_round1_bundle/su2hq_round1`
(5 .py files, PREREGISTRATION.md, README_RUN.md, inventory.json, reference.json, 41 QASM files;
the zip's 53 entries match the extracted tree). Identical loose copies of `run_on_ibm.py` and
`README_RUN.md` sit in `~/Downloads/quantum/` (same sha256).

Method. Every file was read in full (QASM: the small ones in full, the large ones sampled and then
parsed as data). No bundle code was executed. Independent checks used my own code in
`research/tools/` (pure Python 3.14, no numpy/qiskit installed on this machine):

* `qasmtool.py`: whitelist QASM-3 parser (float() for angles, no eval) plus a 12-qubit statevector
  simulator; gate counts, 2Q depth, noiseless profiles.
* `check_reference.py`: noiseless simulation of all 20 physics circuits, `scram_n10` and the 5
  mirrors, compared with `reference.json`.
* `cancel_check.py`: whether Qiskit level-1 passes could cancel any 2Q gate (self-tested on a
  crafted circuit: it finds the 3 planted pairs).
* `stats_readout.py`: Monte Carlo of the analyze() pair estimator (re-implemented) to measure
  calibration-uncertainty and clipping effects.
* `scram_power.py`: expected chi2/dof of the scrambled control under various failure modes.
* `site_corr.py`: shot-noise correlation between site estimates.
* `odr_traj.py`: pure-state trajectory simulation of string/vacuum/mirror circuits under an
  assumed local two-qubit depolarising model, to test ODR-lite.

Machine facts (this laptop): Ubuntu 26.04.1 LTS, kernel 7.0.0-38, `/usr/bin/python3` = 3.14.4,
no `python`, no `pip`, `ensurepip` missing, numpy and qiskit not installed,
`/usr/lib/python3.14/EXTERNALLY-MANAGED` present; `python3 -m venv x` fails with
"ensurepip is not available ... apt install python3.14-venv". apt candidates: python3.14-venv
3.14.4-1ubuntu0.2, python3-pip 25.1.1+dfsg-1ubuntu2, python-is-python3 3.13.3-1+build1,
pipx 1.8.0-1. No qiskit or uv package in apt.

Nothing in the bundle addresses an AI agent or contains embedded instructions; the only URL is
quantum.cloud.ibm.com. The README is addressed to Joey ("send me ..."), which is normal.

Assumed parameters in simulations are labelled ASSUMED; they are illustrations, not device data.

---------------------------------------------------------------------------------------------------

## 0. Verified correct (no action needed)

| Claim / item | Result |
|---|---|
| reference.json matches the circuits actually submitted | Independent simulation of every physics QASM and `scram_n10` reproduces `string`, `vacuum`, `subtracted` and the scrambled profile to max deviation 4.98e-07 (reference is rounded to 1e-6). |
| Mirror ideal outcome | `A_mirror_n{2..10}`: P(all-zeros) = 1.000000000; P(string basis state with links 6,7,8 set) ~1e-31. The code's all-zeros target (run_on_ibm.py:269-270) is right. |
| 2Q depth 12+16n (RZZ = 2 CX): 44/76/108/140/172 for n = 2..10 | Confirmed from the QASM. Mirrors 88/152/216/280/344. `scram_n10` 172 (depth-matched). |
| Gate counts | Physics n: cx = 72+72n, rzz = 12n, CX-equivalent = 72+96n (264/456/648/840/1032); mirrors double (528 ... 2064); scram 792 cx + 120 rzz = 1032. Measurements are 12, clbit i <- qubit i in every file. |
| Level-1 transpile keeps the depth | Qiskit 2.6 level 1 runs only Optimize1qGatesDecomposition + InverseCancellation (+ContractIdleWires) in its optimisation loop (builtin_plugins.py, stable/2.6). cancel_check finds 0 cancellable CZ pairs in A/B str/vac n10, mirrors n2/n10, scram. |
| `initial_layout=ring` is honoured | With a user layout, `get_vf2_limits` returns (None, None) so VF2PostLayout is never added, and level 1 skips TrivialLayout/VF2Layout/SabreLayout because the layout is set (common.py and builtin_plugins.py, stable/2.6). So the ring chosen by `rings` is the ring used, for witness, cal and physics alike. |
| API names in run_on_ibm.py exist in qiskit-ibm-runtime 0.51 / Qiskit 2.6 | `QiskitRuntimeService(instance=...)`, `save_account(channel="ibm_quantum_platform", token=..., instance=..., set_as_default=True, overwrite=True)`, `service.backend(name)`, `service.job(id)`, `SamplerV2(mode=backend)` (deprecated, see S1), `options.dynamical_decoupling.enable/sequence_type="XY4"`, `options.twirling.enable_gates/enable_measure`, PUB tuples `(circuit, None, shots)`, `result[i].data.c.get_counts()` (the register is named `c`: `bit[12] c;` in every QASM; DataBin fields are named after the classical register), `backend.coupling_map`, `backend.target`, `CouplingMap.get_edges()`, `Target.operation_names`, `transpile(backend=, initial_layout=, optimization_level=1, seed_transpiler=)`, `QuantumCircuit.depth(filter_function)`, `remove_final_measurements(inplace=False)`, `qiskit.qasm3.dumps`. |
| Latest versions | PyPI: qiskit 2.6.1 (uploaded 2026-10-22, Requires-Python >=3.10, `cp310-abi3-manylinux_2_28_x86_64` wheel), qiskit-ibm-runtime 0.51.0 (2026-10-22, Requires-Python >=3.10). Patch releases 0.48.1, 0.49.1, 0.50.1 were uploaded 2026-10-29; the release-notes page has no entry for them. |
| Python 3.14 wheels | Every runtime dependency has a cp314, abi3 or pure wheel for manylinux x86_64: numpy 2.5.4, scipy 1.18.1, rustworkx 0.18.1 (abi3), pydantic-core 2.50.2, pydantic 2.14.2, pybase64 1.5.1, orjson 3.13.0, cffi 2.1.1, cryptography 50.0.2 (abi3), samplomatic 0.21.0, qiskit-mitigation 0.1.1, ibm-quantum-schemas 0.13.20261016, ibm-platform-services 0.77.2, openqasm3 1.0.1, antlr4-python3-runtime 4.13.2. No compiler should be needed. Caveat: qiskit-ibm-runtime 0.51.0 classifiers list only 3.10-3.13. |
| Witness/cal shot map | `submit-witness` uses 2000 for all_zeros/walk_k and 8000 for cal_0/cal_1, matching inventory.json and make_bundle.py's docstring. |
| QPU budget | IBM's quick formula, usage ~ 2 s + 0.00035 s x (circuits x shots) per job (estimate-job-run-time guide): witness job 42,000 executions -> ~16.7 s; physics job 208,000 -> ~74.8 s; total ~1.5 min. README "~30 s" + "~2 min" and prereg "2-3 min" are conservative. Open Plan: up to 10 min per rolling 28-day window (max-execution-time guide), so the budget holds. Dry runs are not available on the Open Plan (Flex, Premium, On-Prem only), so check `job.usage()` after the witness job instead. |

Minor non-issues noted for completeness: `all_zeros` and `cal_0` are identical circuits;
`build_scrambled`'s docstring says "identical gate skeleton", but the sublayer parity order differs
(physics: E,O,E,[O,D,O,E]xn by target parity; scrambled: O,E,E,[E,D,E,O]xn). Depth and count still
match, so this does not matter for noise matching. README's reason for not raising the optimisation
level ("would cancel the mirror echo") is not quite right: the barrier already blocks that. At levels
2-3 the real effect would be 2Q peephole/commutative re-synthesis inside each half, which would change
the counts.

---------------------------------------------------------------------------------------------------

## Findings (most severe first)

Severity: H = can invalidate the result or waste the QPU run; M = wrong numbers or a likely failure
in a realistic scenario; L = edge case or documentation.

| ID | Sev | Category | Where | Title |
|---|---|---|---|---|
| A1 | H | methodology | run_on_ibm.py:269-289 | ODR-lite: global mirror return is not the decay factor of a 2-local D_x; rescaled column biased, no uncertainty, floor 0.05 |
| A2 | H | prereg mismatch | run_on_ibm.py:257-268, 280-289, 298-307 vs PREREGISTRATION.md:32-39 | Pass/fail rule not implemented: max|z| over all 12 sites, no t<=3 split, no PASS/FAIL, raw-or-rescaled undefined |
| A3 | M | bug/methodology | run_on_ibm.py:224-228, 246, 251-253 | Readout calibration from a different (earlier) job and its uncertainty excluded from the bootstrap |
| A4 | M | methodology | run_on_ibm.py:290-302; PREREGISTRATION.md:28-30, 38-39 | Scrambled control: boundary-structure score missing; chi2 threshold 3 tracks device decoherence; blind to readout and mapping bugs |
| A5 | M | bug | run_on_ibm.py:367-401, 406-453 | Stale or synthetic `manifest_verified.json` defeats the R2/R3 refusal; rehearsal overwrites real files in the same directory |
| A6 | M | methodology | analysis design (sub = ms - mv, run_on_ibm.py:262) | Vacuum subtraction removes only the additive depolarising offset, so the raw criterion is unattainable |
| A7 | M | prereg mismatch | measurement_manifest.py:181-245 (tol=0.15 at 182); run_on_ibm.py:372-383 vs PREREGISTRATION.md:21-23 | Witness gate is 15% marginals, not "modal outcome + readout error < 5%"; no 5% check anywhere |
| S1 | M | staleness | run_on_ibm.py:139-149; README_RUN.md:4 | `SamplerV2` deprecated since qiskit-ibm-runtime 0.50.0; unpinned `>=0.40` install |
| S2 | M | staleness | run_on_ibm.py:360-362 | Mixed per-PUB shots (2000/8000) in one SamplerV2 job deprecated since 0.48.0 |
| P1 | H (blocking) | portability | README_RUN.md:4 | `pip install` cannot work on Ubuntu 26.04 (no pip, no ensurepip, PEP 668) |
| P2 | M | portability | README_RUN.md:11, 23-51 | `python` does not exist on stock Ubuntu |
| P3 | M | portability/bug | run_on_ibm.py:12, 27, 216-221, 352-452 | All state and data paths are CWD-relative; the docstring says "next to this script" |
| P4 | M | portability/security | README_RUN.md:11-18 | The indented heredoc breaks when pasted, and the API key can land in shell history |
| A8 | L | methodology | run_on_ibm.py:257-268, 293 | Correlated sites: corr(D6,D7) ~ +0.8-0.9 plus common-mode factors; 4-site and 12-dof tests are not independent |
| A9 | L | methodology | run_on_ibm.py:204-212 | Clip-and-renormalise bias (small, ~0.1-0.2 sigma at high contrast) |
| A10 | L | methodology | run_on_ibm.py:172-199 | Synthetic rehearsal uses global depolarising, so ODR-lite works by construction there |
| A11 | L | bug | run_on_ibm.py:334-336, 106-114 | `--ring` is not validated as a 12-cycle and the transpiled depth is never asserted |
| S3 | L | doc/staleness | README_RUN.md:62-66 | Manual "dashboard" fallback is not executable as written |
| D1 | L | doc | PREREGISTRATION.md:24-25, 46-47 | Mirror target text says "string basis state"; shot budget 15x2000 should be 13x2000 + 2x8000 (250k) |
| B1 | L | bug | run_on_ibm.py:320-321, 156-158 | `fetch` without `--job` gives KeyError 'job_None' |
| P5 | L | safety | run_on_ibm.py:127-131 | "Never paygo" is enforced only by README text; no plan check in code |

---------------------------------------------------------------------------------------------------

### A1 (H, methodology): ODR-lite rescaling does not estimate the decay of D_x

Where: run_on_ibm.py:269-278 (mirror return), 280-289 (rescale); PREREGISTRATION.md:24-27.

What the code does: `P_ret(n)` is the readout-corrected probability that all 12 bits read 0 in
`A_mirror_n`. It then sets `f = max(0.05, sqrt(P_ret))` and divides the vacuum-subtracted D_x
(both arms, all sites) and its error by f.

Problems:
1. Wrong observable. P_ret is a 12-body projector, while D_x is a 2-local observable. Under local
   noise the global return decays roughly like the product of 12 single-site survivals, and D_x like
   the survivals in its own light cone. So sqrt(P_ret) underestimates D_x's decay factor and the
   rescaled column overshoots. sqrt(P_ret) equals the D decay only under global depolarising noise,
   which is exactly what `synthesize()` assumes (A10).
2. No uncertainty on f. P_ret comes from 8000 shots. Its relative error,
   sqrt((1-P)/(8000 P)), is 11% at P=0.01, so f has about 5.6% error. That is multiplicative and
   common to all sites, but `err/f` ignores it. At the boundary (D ~ 0.95) a 5% error in f is about
   0.05 in D, far larger than the bootstrap error.
3. Floor. f = 0.05 whenever P_ret < 0.0025, which caps the rescale at 20x. A fully random 12-bit
   output gives P(all-zeros) = 1/4096 = 0.00024, so at deep n the factor is pinned at 20.
4. Arm B and the vacuum circuits are rescaled with the arm-A string mirror. The skeleton is
   identical, so this is acceptable under gate-count noise, but not under state-dependent noise
   (T1, coherent errors).

Simulation evidence (odr_traj.py; ASSUMED model: two-qubit depolarising error p after every
CX-equivalent, no other noise; trajectories T as listed):

| n (t) | p | CX-equiv fwd / mirror | T | P_ret +- MC se | f = sqrt(P_ret) | D_x(noisy)/D_x(ideal), x = 5,6,7,8 | rescaled D_5 / D_6 (exact) |
|---|---|---|---|---|---|---|---|
| 2 (1.0) | 0.003 | 264 / 528 | 400 | 0.259 +- 0.021 | 0.509 | 0.822, 0.817, 0.820, 0.811 | 1.546 / 0.256 (0.9585 / 0.1595) |
| 2 (1.0) | 0.006 | 264 / 528 | 400 | 0.132 +- 0.016 | 0.363 | 0.638, 0.660, 0.641, 0.696 | 1.685 / 0.290 (0.9585 / 0.1595) |
| 4 (2.0) | 0.003 | 456 / 912 | 300 | 0.114 +- 0.016 | 0.338 | 0.684, 0.632, 0.644, 0.736 | 1.930 / 0.843 (0.9528 / 0.4504) |

(Sanity check: the fraction of forward trajectories with no error, 0.475 and 0.215 at n=2,
matches (1-p)^264 = 0.453 and 0.204. D_noisy MC standard errors are 0.004-0.036.)

The true decay of D_x is 1.6-2.2x larger than sqrt(P_ret), and the gap grows with depth and noise.
So the rescaled column overshoots: D_5 comes out at 1.5-2.1, which is impossible for a difference
of probabilities with exact value 0.95. The interior sites are overshot by 1.6-1.9x. In this model
both columns fail by tens of sigma for reasons unrelated to the physics. A smaller second-order
effect: the readout correction `raw/ro_zero` ignores 1->0 flips that turn single-excitation outcomes
into all-zeros, which biases P_ret upward by about e x P(1 excitation).

Failure scenario: on hardware, raw D_5 fails by many sigma (A6). The rescaled D_5 then sits well
above the exact 0.958, possibly above 1, which is unphysical, and also fails, or crosses the exact
value by accident at some n and "passes" on the second chance (A2). Neither outcome says anything
about the string physics.

Suggested fix: measure the decay per site and per arm using the same observable. For example, run a
forward-backward (mirror) circuit per arm, measure the 12-bit profile, and use
eta_x = C_x(mirror measured)/C_x(mirror ideal). Better still, use a reference circuit with known
non-trivial C_x, as in Pauli-twirled ODR. Then rescale D_x by its own eta_x. Propagate f's
uncertainty (bootstrap the mirror counts jointly with the physics counts). Drop the floor and
instead flag "decay not resolved" when P_ret or eta is under about 5 sigma of its noise. Pre-declare
that the rescaled column is the test statistic, or that the raw column is, but not "either".

### A2 (H, prereg mismatch): the preregistered decision is not computed

Prereg (PREREGISTRATION.md:34-39): for t <= 3 (n = 2,4,6), raw OR rescaled D_x within 3 sigma at
x = 5,8 (boundary) and x = 6,7 (interior); t = 4,5 reported, no pass/fail; scrambled chi2/dof ~ O(1)
plus a boundary-structure score consistent with 0.

Code: `max_abs_z = max over all 12 sites` (run_on_ibm.py:265-268). The same holds for
`rescaled_max_abs_z` (288-289). It prints both for all five t (303-307). There is no restriction to
x = 5..8 or to t <= 3, no PASS/FAIL, and no rule for combining raw and rescaled. The OR in the prereg
does not say whether it applies per site, per t or overall, which leaves analysis freedom after the
data are seen (two chances to pass). At t = 5, background sites x = 4 and 9 have exact
D = 0.0656 (reference.json arm_A "10"), so the printed 12-site max|z| can exceed 3 even when the
preregistered sites pass, and the reverse can also happen.

Fix: implement the rule exactly in analyze(). For each arm and n in {2,4,6}, compute
z_x for x in {5,6,7,8} with one pre-declared column (or require both columns), then
PASS iff max|z| <= 3, and write PASS/FAIL to results.json. Print t = 4,5 and the other sites as
descriptive only. Implement the scrambled boundary score (A4). Freeze the rule before
submit-physics, for example by hashing analyze() into the prereg.

### A3 (M, bug/methodology): readout calibration from a different job, and its error ignored

Where: run_on_ibm.py:224-228 (e0/e1 from `witness_counts.json` cal_0/cal_1), 246 (fixed e used in
every replicate), 251-253 (bootstrap resamples only the physics counts).

Monte Carlo (stats_readout.py; ASSUMED identical per-qubit readout error; 8000-shot cal, string and
vacuum; truth = noiseless arm-A t=1 pair distributions, optionally globally depolarised to F):

| pair | F | e0/e1 | true sd(D) | mean bootstrap sd | ratio | implied P(abs z > 3), nominal 0.0027 |
|---|---|---|---|---|---|---|
| (5,6) boundary | 1.0 | 1.5%/1.5% | 0.00459 | 0.00343 | 1.34 | 0.025 |
| (5,6) | 1.0 | 1%/3% | 0.00445 | 0.00341 | 1.31 | 0.022 |
| (5,6) | 1.0 | 3%/3% | 0.00606 | 0.00439 | 1.38 | 0.030 |
| (5,6) | 0.7 | 1.5%/1.5% | 0.00706 | 0.00653 | 1.08 | 0.0055 |
| (6,7) interior | 1.0 | 1.5%/1.5% | 0.00611 | 0.00555 | 1.10 | 0.0064 |
| (0,1) background | any | any | about equal | about equal | 1.00 | 0.003 |

So at high-contrast sites the quoted errors are too small by up to about 1.4x, and the per-site
false-fail rate is about 10x nominal. The effect shrinks with device decay. Separately, cal_0/cal_1
run in the witness job, while the physics job is submitted later, after `validate`. If the device
recalibrates in between, the readout model is stale, and nothing in the error budget covers that.

Fix: add cal_0 and cal_1 (and all_zeros) to the physics job (+16,000 shots, about 5.6 s by IBM's
formula). In each bootstrap replicate, resample cal_0/cal_1 too and recompute e0/e1. Record the
backend calibration id or timestamp of each job in session.json.

### A4 (M, methodology): the scrambled control has almost no power and its prereg score is missing

Where: run_on_ibm.py:290-302; prereg PREREGISTRATION.md:28-30, 38-39.

* The "boundary-structure score |D-like contrast|" is not implemented anywhere. For reference,
  the exact scrambled profile's mean(C5,C8) - mean(others) is +0.0055.
* The exact profile is 0.483-0.518 (max |ex-0.5| = 0.0183, rms 0.0098). A fully depolarised device
  outputs exactly 0.5.
* Expected chi2/dof (scram_power.py; ASSUMED symmetric readout 1.5%, per-site sigma 0.0059 at
  8000 shots):

| scenario | E[chi2/dof] |
|---|---|
| correct chain, noiseless | 1.00 |
| correct chain, global depolarising F = 0.5 / 0.2 / 0.0 | 1.69 / 2.76 / 3.74 |
| broken link map (rotation by 1 / reflection / random permutation median), F = 1 | 6.92 / 7.69 / 5.46 |
| same broken maps, F = 0.2 | 3.94 / 4.09 / 3.80 |
| no readout correction at all, F = 1 / 0.5 | 1.01 / 1.77 |
| readout correction with 3x wrong e, F = 1 / 0.5 | 1.05 / 1.51 |
| A_str_n2 data mislabelled as scram, F = 0.2 | 228 |

With e = 3% the numbers are similar (fully depolarised 3.42).

Consequences: a correct analysis on a decohered device prints "INVESTIGATE" (3.74 > 3). A broken
link map on a realistically decohered device (F ~ 0.2) is indistinguishable from a correct one
(3.8-3.9 vs 2.8-3.7). Readout-correction bugs are invisible, because at C ~ 0.5 the correction
(1-2C) x eps vanishes. Only gross mislabelling is caught. The threshold 3 is not in the prereg
(which says "~O(1)"), and chi2 is computed against the noiseless profile rather than a noise-aware
expectation.

Fix: implement the preregistered boundary score with a bootstrap sigma. Compare the control with a
noise-aware expectation, F x ex + (1-F)/2, where F comes from the same run. Better, add a control
whose exact profile has known structure and depth-matched noise, so that a chain error produces a
large, predictable signature. Set thresholds from a simulated null (A8).

### A5 (M, bug): stale or synthetic manifest unlocks physics; rehearsal clobbers real files

Where: `validate` (run_on_ibm.py:367-386) only writes `manifest_verified.json` on PASS, and leaves
any existing file in place on FAIL. `submit-physics` (388-394) checks only that the file exists and
that `verified` is true; it does not compare `device` with the session backend, or the witness job
id, or the time. `all --synthetic` (406-453) writes `witness_counts.json`, `manifest_verified.json`,
`physics_counts.json` and `results.json` into the same CWD and sets session `backend="synthetic"`
(353-356, 429-432).

Failure scenarios (both follow the README's order, "dress rehearsal ... before touching the QPU"):
1. Rehearsal, then rings, submit-witness, fetch, and validate prints WITNESS FAIL. The synthetic
   verified manifest is still there, so `submit-physics` is not refused and about 75 s of QPU are
   spent on an unverified register.
2. A real witness job, then a re-run of the rehearsal. The real `witness_counts.json` and
   manifest are overwritten. A later real analyze uses synthetic cal_0/cal_1 (2% readout) to
   correct real data, silently.

Fix: run the rehearsal in a temporary directory (or under a `synthetic/` prefix). On FAIL, delete
or rename any existing manifest. Store the witness job id, backend and calibration timestamp in the
manifest, and have submit-physics and analyze require
`man.device == session["backend"] != "synthetic"` and a matching witness job id.

### A6 (M, methodology): vacuum subtraction does not cancel depolarising decay

With global depolarising fidelity F, C_noisy = F C + (1-F)/2. If F_str = F_vac, subtraction removes
the (1-F)/2 offset but leaves D_noisy = F D. Raw agreement within 3 sigma at the boundary
(D = 0.958, bootstrap sigma about 0.0034 at F = 1 per the A3 Monte Carlo) therefore needs F >= 0.989
for the observable. At F = 0.7 the raw boundary z is about -44 (sigma about 0.0065). On circuits with
264-648 CX-equivalents, the raw column is expected to fail at every t <= 3, so in practice the pass
depends only on the rescaled column, which is A1's problem. Non-unital decay (T1) acts differently
on the string (3 excited links) and the vacuum, so even the offset does not cancel exactly.

Fix: state this in the prereg. Make the rescaled (properly mitigated) column the primary statistic
and treat raw as descriptive.

### A7 (M, prereg mismatch): witness gate weaker than preregistered

Prereg L21-23 says: every walk_k modal outcome decodes to link k alone, and per-link readout error is
below 5%. The code (`validate_witness`, measurement_manifest.py:181-245) uses per-link marginals with
`tol=0.15`, so hot >= 0.85 and cold <= 0.15. Neither the modal-outcome test nor a 5% readout check
appears anywhere; `validate` only prints P(1|all-zeros) (run_on_ibm.py:381-383).

Failure: a qubit with 10-14% readout error passes. The pair inversion in `_pair_correct` then divides
by roughly (1-e0-e1)^2, which inflates noise and bias, and as e0+e1 approaches 1,
`np.linalg.inv` (run_on_ibm.py:209) becomes ill-conditioned.

Fix: in `validate`, compute e0/e1 from cal_0/cal_1 and refuse if any is >= 0.05. Add the
modal-outcome check, or amend the prereg to the marginal criterion before running.

### S1 (M, staleness): SamplerV2 deprecated; install unpinned

qiskit-ibm-runtime 0.50.0 release notes: EstimatorV2 and SamplerV2 are deprecated in favour of the
client-side `qiskit_ibm_runtime.executor_sampler.Sampler`. At the end of the deprecation period the
legacy classes are removed and the top-level `qiskit_ibm_runtime.Sampler` import will point to the
client-side class. In 0.51 the `SamplerV2.__init__` emits "The SamplerV2 class is deprecated"
(sampler.py, stable/0.51). The client-side SamplerOptions keep the same names:
`dynamical_decoupling.enable`, `sequence_type` in {XX, XpXm, XY4}, `twirling.enable_gates`,
`twirling.enable_measure` (options_models/*.py, stable/0.51).

Failure: README's `pip install -U qiskit "qiskit-ibm-runtime>=0.40"` installs whatever is newest on
the day. After the removal, `from qiskit_ibm_runtime import SamplerV2` fails. Docs and code would
also differ from the version this audit checked.

Fix: pin the versions checked here, `qiskit==2.6.1 qiskit-ibm-runtime==0.51.0`, for round 1 and
accept the DeprecationWarning. Migrating to `executor_sampler.Sampler` is a one-line import change,
but that path was not verified for the Open Plan here.

### S2 (M, staleness): different shots per PUB in one job is deprecated

Since 0.48.0, the release notes say running a SamplerV2 job with different `pub.shots` across PUBs
is deprecated. The 0.51 code warns "Specifying different 'shots' across pubs is deprecated", with the
remedy "Submit one job for each desired shot count instead", optionally in a Batch. The witness job
mixes 2000 (13 PUBs) and 8000 (cal_0, cal_1) (run_on_ibm.py:360-362).

Fix: use one shot count per job. Either run all 15 witness PUBs at 8000 (+78,000 executions, about
+27 s), or submit cal_0/cal_1 as a separate job, optionally in a Batch (the Open Plan batch max TTL
is 10 min), or move cal_0/cal_1 into the physics job, which is all 8000 and also fixes A3.

### P1 (H, blocking, portability): the README install step cannot work on Ubuntu 26.04

README_RUN.md:4 `pip install -U ...`. On this machine there is no `pip`, `python3 -m pip` gives
"No module named pip", `ensurepip` is missing, and the system interpreter is marked
EXTERNALLY-MANAGED (PEP 668), so even an apt-installed pip refuses system-wide installs.
`python3 -m venv` fails until `python3.14-venv` is installed (error text reproduced above).

Fix (Joey runs the sudo step):

    sudo apt install python3.14-venv          # or python3-venv / python3-full
    python3 -m venv ~/venvs/su2hq
    ~/venvs/su2hq/bin/python -m pip install "qiskit==2.6.1" "qiskit-ibm-runtime==0.51.0" numpy
    cd ~/Downloads/quantum/su2hq_round1_bundle/su2hq_round1
    ~/venvs/su2hq/bin/python run_on_ibm.py all --synthetic   # rehearsal: see A5 first

All dependencies have Python 3.14 wheels (section 0). qiskit-ibm-runtime does not declare 3.14 in
its classifiers, so if something misbehaves, a Python 3.13 venv (for example via uv) is the
fallback. That needs a download, which is Joey's call.

### P2 (M, portability): `python` does not exist

README_RUN.md:11, 23, 26, 29, 32, 34-35, 40-42, 51 use `python`. Stock Ubuntu only has `python3`;
`python-is-python3` is not installed. Fix: use `python3`, or the venv interpreter path. Inside an
activated venv, `python` works.

### P3 (M, portability/bug): CWD-relative paths

run_on_ibm.py:27 `SESSION = "session.json"`, although the docstring (line 12) says "next to this
script". The same applies to `manifest_verified.json`, `witness_counts.json`, `physics_counts.json`,
`results.json` and `bundle/reference.json` (216-221 and every subcommand). Imports resolve from the
script directory, but data files resolve from the CWD.

Failure: running from another directory either creates a fresh session.json, so `submit` raises
KeyError 'ring', or makes `analyze` fail with FileNotFoundError on `bundle/reference.json`. Running
the loose duplicate `~/Downloads/quantum/run_on_ibm.py` fails with ModuleNotFoundError
(`measurement_manifest`, `make_bundle` are not next to it). Note too that even "validate/analyze on
JSON alone" needs qiskit, because `make_bundle` imports qiskit at import time.

Fix: `BASE = Path(__file__).resolve().parent` and build every path from it (or add a `--workdir`).
Tell Joey to `cd` into `su2hq_round1` and delete the loose duplicates.

### P4 (M, portability/security): save_account heredoc

README_RUN.md:11-18. The block is indented by 4 spaces. Pasted as is, bash does not recognise the
closing `PY` (for `<<'PY'` it must start at column 0), so the shell waits for EOF, and Python then
fails with IndentationError. Pasted without the indent, the here-doc body, including the API key,
can be saved in `~/.bash_history`. qiskit-ibm-runtime stores the key in plain text at
`$HOME/.qiskit/qiskit-ibm.json` (save-credentials guide). The file is created with the default umask
(0002 here, so 0664); home directories are 0750 on this machine, which mitigates that.

Fix: ship a 5-line `save_account.py` that reads the key with `getpass.getpass()` and the CRN with
`input()`, then `chmod 600 ~/.qiskit/qiskit-ibm.json`. The key should be typed by Joey into that
prompt only, never pasted into a chat, file or command line.

### A8 (L, methodology): site estimates are correlated

Shot-noise correlations of D_x (site_corr.py, exact distributions, 8000 shots each):
corr(D6,D7) = +0.890 at t = 1 and +0.801 at t = 3; corr(D4,D5) = +0.384 / +0.251;
corr(D5,D6) = +0.194 / +0.213. On top of this there are common-mode terms: each qubit's e enters two
adjacent sites, one rescale factor f per n multiplies every site, and the exact reflection symmetry
gives D5 = D8 and D6 = D7. The 4-site criterion is about 2-3 effective tests, and the scrambled
chi2/dof does not follow chi2_12/12, so the false-alarm rate of "chi2 < 3" is unknown.

Fix: bootstrap all sites jointly (including the cal and mirror counts) and use the covariance:
Mahalanobis chi2, or max|z| with a simulated null distribution.

### A9 (L, methodology): clipping bias

`_pair_correct` (run_on_ibm.py:204-212) clips negative quasi-probabilities and renormalises.
Monte Carlo: at F = 1 the boundary D bias is -0.0004 to -0.0008 (about 0.1-0.2 bootstrap sigma), and
the interior D(6,7) bias is +0.0007 to +0.0009. Without clipping the bias is +0.00014 or less,
which is within Monte Carlo noise (sd/sqrt(4000) is about 0.00007-0.0001). At F = 0.7 the bias is
negligible. Fix (optional): keep the unclipped linear estimate, which is unbiased for C = q01+q10,
or use a constrained maximum-likelihood fit.

### A10 (L, methodology): the rehearsal cannot reveal A1

`synthesize()` (run_on_ibm.py:172-199) mixes the exact distribution with uniform noise using
mix = 1-exp(-0.002 d2), where d2 is the untranspiled 2Q depth with RZZ counted once:
40/68/96/124/152 forward and 80..304 mirror, against 44..172 and 88..344 after transpilation. For a
global-depolarising model, sqrt(P_ret) equals the forward fidelity exactly, so ODR-lite looks perfect
in the rehearsal, readout is symmetric 2%, and nothing drifts. Fix: also rehearse with a local Pauli
noise model, for example a qiskit-aer noise model built from backend properties (an extra
dependency).

### A11 (L, bug): no validation of a user ring, no depth assertion

run_on_ibm.py:334-336 accepts any comma list for `--ring`. If two consecutive entries are not
coupled, level-1 transpilation still honours the layout and SabreSwap inserts SWAPs, so depths rise
above 44..172 without any message. The witness and cal circuits have no 2Q gates, so they still pass.
Fix: check that every `(ring[i], ring[(i+1)%12])` is in the coupling map, and before submit assert
that `tq.depth(lambda i: i.operation.num_qubits == 2) == 12+16n` (and twice that for mirrors) and
that the CZ count equals 72+96n.

### S3 (L, doc/staleness): the manual fallback is not executable

README_RUN.md:62-66 says to run the qasm/ files "from the dashboard with 8000 shots", export the
counts per circuit, and that "validate/analyze work on the JSON files alone".
* The QASM uses virtual qubits (`qubit[12] q`) and a custom `gate rzz` definition. IBM's OpenQASM 3
  feature table says hardware execution requires hardware qubits (`$0`) and ISA circuits, and that
  custom gate definitions are not valid verbatim.
* Any re-transpilation places the circuits on arbitrary qubits, which breaks the ring/witness/cal
  correspondence that R2 relies on.
* The witness circuits should be 2000 shots, not 8000.
* validate/analyze read two files, `witness_counts.json` and `physics_counts.json`, each a dict keyed
  by circuit name, not one file per circuit. They also need qiskit installed.

Fix: export the transpiled ISA circuits (physical qubits) if a fallback is wanted, and add a small
merge script.

### D1 (L, doc): prereg text errors

* PREREGISTRATION.md:24-25 says the mirror returns "to the string basis state". The circuit returns
  to all-zeros (verified above), and the code is right. Correct the text before registering.
* PREREGISTRATION.md:46-47 and make_bundle.py:145-146 give "15 x 2000 + 26 x 8000 ~ 240k" (238,000).
  The actual figure is 13 x 2000 + 2 x 8000 + 26 x 8000 = 250,000 shots.
* "10 min available": IBM documents 10 minutes per rolling 28-day window, not per month.

### B1 (L, bug): `fetch` without `--job`

run_on_ibm.py:320-321 sets `default=None, choices=[None, ...]`, so `run_on_ibm.py fetch` calls
`fetch(None)` and raises KeyError 'job_None'. Fix: `required=True` for fetch (or a subparser).

### P5 (L, safety): paygo protection only in prose

`get_service()` (run_on_ibm.py:127-131) trusts the saved or pinned instance. A mis-pasted paygo
CRN would bill. qiskit-ibm-runtime 0.51 provides `service.instances()` (dicts with "crn", "plan",
"name"), `service.active_instance()` and `service.usage()`. Fix: before any submit, assert that the
active instance's plan is "open" and print the remaining seconds from `service.usage()`. The README
is correct that auto-selection prefers free/trial instances when `plans_preference` is unset, but
that is not a guarantee.

---------------------------------------------------------------------------------------------------

## Unresolved

* Whether `ibm_marrakesh` (the default `--backend`) is reachable from Joey's Open Plan instance, and
  which Heron devices the Open Plan currently offers; this needs `service.backends()` on Joey's account.
* Real readout errors, CZ errors and gate durations of the device were not looked up, so the noise
  and readout values above are explicitly assumed. The QPU-time figure uses IBM's generic
  0.00035 s per execution; mirror n=10 (344 CZ layers) may run longer per shot than the "typical
  50-100 us" circuit length.
* Whether the client-side `executor_sampler.Sampler` (Executor-based) is available on the Open Plan
  was not verified.
* What the 2026-10-29 patch releases 0.48.1/0.49.1/0.50.1 changed: not in the release notes.
* Server-side SamplerV2 with `enable_measure=True`: the option docs do not state explicitly that
  twirl bit-flips are undone before counts are returned. This is standard behaviour but not
  documented on the page read.
* Paper-related claims (journal reference PRD 111, 054501, "Tables I-V regime", "428/26 = 16.5",
  "accuracy to ~204 on the same processor family") were not checked. The arXiv abstract of
  2411.05915 names ibm_torino and 104 qubits.
* Whether bash on Joey's account saves here-doc bodies to history depends on that account's HISTCONTROL and
  cmdhist settings; this was not inspected.

## Sources (official docs and source consulted)

* QiskitRuntimeService API (0.51): https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/qiskit-runtime-service
* SamplerV2 API: https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/sampler-v2
* Client-side Sampler: https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/executor-sampler-sampler
* TwirlingOptions: https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/options-twirling-options
* DynamicalDecouplingOptions: https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/options-dynamical-decoupling-options
* IBMBackend: https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/ibm-backend
* Release notes (0.48.0 mixed-shots deprecation; 0.50.0 SamplerV2 deprecation): https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/release-notes
* Primitive inputs/outputs (DataBin named by register): https://quantum.cloud.ibm.com/docs/en/guides/primitive-input-output
* transpile (Qiskit 2.6): https://quantum.cloud.ibm.com/docs/en/api/qiskit/compiler
* Estimate job run time (usage formula, dry-run plans): https://quantum.cloud.ibm.com/docs/en/guides/estimate-job-run-time
* Max execution time (Open Plan 10 min / 28-day window): https://quantum.cloud.ibm.com/docs/en/guides/max-execution-time
* Execution modes (no sessions on Open Plan): https://quantum.cloud.ibm.com/docs/en/guides/execution-modes
* Run jobs in a batch (Open plan batch TTL 10 min): https://quantum.cloud.ibm.com/docs/en/guides/run-jobs-batch
* Save credentials ($HOME/.qiskit/qiskit-ibm.json): https://quantum.cloud.ibm.com/docs/en/guides/save-credentials
* OpenQASM 3 feature table: https://quantum.cloud.ibm.com/docs/en/guides/qasm-feature-table
* Install Qiskit (venv steps): https://quantum.cloud.ibm.com/docs/en/guides/install-qiskit
* Qiskit 2.6 source: qiskit/transpiler/preset_passmanagers/common.py, builtin_plugins.py, qiskit/compiler/transpiler.py, qiskit/circuit/quantumcircuit.py (branch stable/2.6)
* qiskit-ibm-runtime 0.51 source: sampler.py, options_models/{sampler,twirling,dynamical_decoupling}.py, qiskit_runtime_service.py, accounts/storage.py (branch stable/0.51)
* PyPI JSON for qiskit, qiskit-ibm-runtime and all dependencies (versions, Requires-Python, wheel tags)
