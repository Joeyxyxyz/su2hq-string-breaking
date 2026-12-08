# Round 1b on ibm_marrakesh (2026-11-23): a pre-registered hardware test, result FAIL

Written on 2026-12-01 for the public release of this repository.

This report covers the only hardware run in this repository. On 2026-11-23 the owner, Joey Messina,
ran round 1b on IBM's `ibm_marrakesh`. Round 1b is a set of 12-qubit circuits that reconstruct the
measurement protocol of A. N. Ciavarella, *String breaking in the heavy quark limit with scalable
circuits*, Phys. Rev. D 111, 054501 (2025), arXiv:2411.05915 ("the paper"). Its circuits, its
analysis and its pass rule were fixed in a pre-registration before any round-1b data existed.

> **Result: FAIL.** The pre-registered rule: at each of t = 1, 2 and 3, the largest deviation δ(t)
> of the mitigated profile from the circuits' exact values, over the string's sites x = 5..8, must
> be at most 0.06. The run gave δ = 0.014, 0.028 and 0.092. It fails at t = 3, at one point: site
> x = 7 reads 0.750 against an exact 0.657, and 0.092 > 0.06. The verdict is the pre-registered one,
> with no deviation recorded. It concerns this device, this ring of qubits and this mitigation on
> that day. It is not a statement about the paper's physics.

| | |
|---|---|
| Device and date | `ibm_marrakesh`, 2026-11-23 |
| Ring (link 0..11 → qubit) | 105, 106, 107, 108, 109, 118, 129, 128, 127, 126, 125, 117 |
| Witness job | `dc293b5s2omc738bjo7g`: WITNESS PASS |
| Round-1b job | `dc295c5hdvas73blr34g`: 26 circuits, 16,000 shots each |
| QPU usage recorded by IBM | 15 s (witness job) + 123 s (round-1b job) |
| Pre-registration | adopted in commit `276e82e`, 2026-11-23 18:34:29Z (a self-reported commit time); pre-registered in this repository's git history only |
| Evidence | [`hardware_run/round1b/`](hardware_run/round1b/), hashed in [`hardware_run/SHA256SUMS`](hardware_run/SHA256SUMS) |
| Post-run checks | [`notes/round1b-hardware-2026-11-23/`](notes/round1b-hardware-2026-11-23/README.md) |

Times are UTC. The files `session.json`, `results_round1b.json`, `witness_report.json` and
`manifest_verified.json` are in `hardware_run/round1b/`. Each section names the files its numbers
come from.

## 1. What was adopted, and when

* **The pre-registration** is
  [`preregistration/PREREGISTRATION_round1b.md`](preregistration/PREREGISTRATION_round1b.md). It
  says it was drafted on 2026-11-10; its first version is commit `bac12b5`. Apart from its status
  line, its text has not changed since commit `2f37282` (2026-11-11 12:59:03Z). `results/` was made
  at that commit (`results/RUN_RECEIPT.json`, `git.head_at_start`).
* **Adoption.** Commit `276e82e` (committed 2026-11-23 18:34:29Z) changes one line, the status line,
  from `Status: DRAFT` to `Status: ADOPTED 2026-11-23 by Joey Messina`. Since then the file's sha256
  has been `fd38108ef1344f51b915675dc815daa6dfff26f75d8ced8235a282a3b8ee769e`.
* **What it fixes** (its Section 11): the 26 circuits of the round-1b job, through the sha256 of
  their listing (`bbad6262…8e05`); the angles; the Trotter steps; 16,000 shots per circuit; the
  backend, `ibm_marrakesh`; the readout correction; the mitigation; the rule; the bootstrap; and the
  software versions.
* **The order of events.** The adoption commit is about 45 minutes (44 min 39 s) older than the
  witness job's creation at IBM, 19:19:08Z, and about 49 minutes (48 min 59 s) older than the
  round-1b job's, 19:23:28Z (`session.json`, `metrics.timestamps.created` of each job). Git takes
  commit times from the committer's computer, so they are self-reported. The round-1b job record
  keeps the pre-registration's sha256 and commit next to IBM's job times (`session.json`,
  `job_round1b.preregistration`).
* **Not publicly time-stamped.** The pre-registration exists in this repository's git history only.
  No public registry or other third party time-stamped it before the run, so the order above rests
  on this history and on IBM's job records.

| Time (UTC) | Event | Source |
|---|---|---|
| 2026-11-23 18:34:29 | Pre-registration adopted, commit `276e82e` | git |
| 19:19:08 | Witness job created at IBM; running from 19:19:09, finished 19:20:08, fetched 19:21:12 | `session.json` |
| 19:21:21 | `validate`: WITNESS PASS; bit order verified | `witness_report.json`, `manifest_verified.json` |
| 19:23:28 | Round-1b job created at IBM; running from 19:23:29, finished 19:26:27 | `session.json` |
| 19:27:35 | Round-1b counts fetched | `session.json` |
| 19:28:13 | `analyze-round1b`: FAIL, labelled pre-registered | `results_round1b.json` (`provenance.analyzed_utc`) |
| 19:37:13 | Evidence folder committed (author time; see Section 11) | git, commit `0ea5593` |

## 2. Set-up

### 2.1 Device, ring and software

| Item | Value | Source |
|---|---|---|
| Backend | `ibm_marrakesh`, IBM Heron r2 (per qiskit-ibm-runtime 0.51.0's FakeMarrakesh configuration) | `session.json`; COMPARISON.md §1 |
| IBM plan | Open Plan (IBM Quantum's free plan) for the instance that ran both jobs; `session.json` does not record it | Joey Messina, 2026-12-08 |
| Ring | `[105, 106, 107, 108, 109, 118, 129, 128, 127, 126, 125, 117]`; link l runs on `ring[l]` in both jobs | `session.json`; `manifest_verified.json` |
| How the ring was chosen | First place in the runner's `rings` ranking, not by hand (`ring_chosen_by: "rings ranking"`) | `session.json` |
| Software | qiskit 2.6.1, qiskit-ibm-runtime 0.51.0, qiskit-aer 0.18.2, numpy 2.5.4, scipy 1.18.1, on CPython 3.14.4 | `env/pip-freeze.txt`; README.md; `session.json` (`metrics.qiskit_version`) |
| Transpilation | Optimization level 1, seed 7, each link on its ring qubit | pre-registration §3; `code/run_on_ibm.py` |
| Sampler | `SamplerV2` with XY4 dynamical decoupling and Pauli twirling of gates and measurements. The number of randomizations is left at the runtime's default, which for 16,000 shots is 32 randomizations of 500 shots; the job record does not repeat these numbers | `code/run_on_ibm.py`; pre-registration §3; `results/candidate/round1b_check.json` (`budget.twirling`) |

The ranking orders the device's 12-qubit rings by mean two-qubit error plus half the mean readout
error, as the backend reports them, and puts last any ring with a qubit whose readout error is 0.05
or more (pre-registration §3). For the chosen ring it recorded a mean two-qubit error of 0.0023, a
mean readout error of 0.0251 and a worst readout error of 0.0608 (`session.json`,
`ring_candidates[0]`). Section 7 is about the last of these.

### 2.2 Circuits and shots

* **Round-1b job, 26 circuits.** For n = 2, 4, 6, 8, 10 and 12 second-order Trotter steps with
  dt = 0.5, that is t = 1 to 6, the job has a string circuit (X on links 6, 7 and 8) and a vacuum
  circuit, each with a reference circuit. A physics circuit prepares the state with the paper's
  SC²-VQE ansatz at θ = (0.1786877611, 0.1058949898), runs the n steps, applies U†(θ) and measures
  all 12 qubits. A reference circuit has the same gates, but its first n/2 steps run backward
  (dt → −dt), so its noiseless output is its initial basis state. cal_0 (all qubits in |0⟩) and
  cal_1 (all in |1⟩) complete the job. Every circuit has 16,000 shots, 416,000 in all
  (pre-registration §2; `session.json`, `job_round1b`).
* **As sent.** The transpiled physics and reference circuits have 120 + 96n CZ gates (312 at n = 2
  up to 1272 at n = 12; 19,008 in all) and a two-qubit depth of 20 + 16n (52 to 212). The runner
  refuses any other count or depth (pre-registration §3). The circuits act on the 12 ring qubits
  only (`isa_qasm_round1b/`).
* **Witness job, 15 circuits.** Round 1's witness and calibration circuits, unchanged: all_zeros and
  walk_0 to walk_11 (walk_k flips link k alone), 2000 shots each, and cal_0 and cal_1, 8000 shots
  each; 42,000 in all (`session.json`, `job_witness`).
* **Kept.** Every circuit sent is kept as OpenQASM 3 in `isa_qasm_round1b/` and `isa_qasm_witness/`.
  Their sha256 are in the job records (`isa_sha256`).

### 2.3 The two jobs

| | Witness job | Round-1b job |
|---|---|---|
| IBM job ID | `dc293b5s2omc738bjo7g` | `dc295c5hdvas73blr34g` |
| Circuits | 15 | 26 |
| Shots | 42,000 | 416,000 |
| Created at IBM | 19:19:08 | 19:23:28 |
| Running from / finished | 19:19:09 / 19:20:08 | 19:23:29 / 19:26:27 |
| Results fetched | 19:21:12 | 19:27:35 |
| Usage recorded by IBM | 15 s | 123 s |
| Estimate made beforehand by IBM's quick formula | about 17 s | about 148 s |

Sources: `session.json` (`metrics.timestamps`, `fetched_utc`, `usage`); pre-registration §9 for the
estimates, which notes that IBM states the formula for jobs without twirling or dynamical
decoupling, and both jobs used both.

**The witness passed.** `validate` printed WITNESS PASS at 19:21:21, before the round-1b job was
submitted. Every walk_k's most frequent outcome decoded to link k alone, and all_zeros's to all
zeros; that outcome's share was 0.824 to 0.8485. The bit order was verified: classical bit l is
link l, read from the right. Every link's readout error, from the witness job's cal_0 and cal_1, was
below 0.05; the worst was 0.0286, at link 8 (qubit 127) (`witness_report.json`;
`manifest_verified.json`).

## 3. The pre-registered analysis and rule

The analysis is Section 5 of the pre-registration. Its steps 3 and 4, items 2 and 3 below, are this
project's reading of the paper's Ref. [34].

1. **Readout correction.** For each link, P(1|0) comes from the round-1b job's own cal_0 and P(0|1)
   from its cal_1; on the day they were between 0.006 and 0.030 (`results_round1b.json`,
   `readout`). Each pair of links (x, x+1) is corrected by inverting the tensor product of their two
   2×2 confusion matrices.
2. **Operator decoherence renormalization (ODR), per site.** For each x and n, separately for the
   string and the vacuum circuits: keep_x is the reference circuit's readout-corrected
   ⟨Z_x Z_x+1⟩ divided by its ideal value (±1); the mitigated ⟨Z_x Z_x+1⟩ is the physics circuit's
   value divided by keep_x; and C_x = (1 − ⟨Z_x Z_x+1⟩)/2. There is no value where keep_x < 0.02.
3. **The profile.** D_x(t) = C_x(string) − C_x(vacuum).
4. **Errors.** A joint bootstrap with 200 replicates and seed 20261104 resamples every circuit's
   counts. It treats each circuit's 16,000 shots as independent and does not model variation
   between twirl randomizations.

**The rule, the only verdict** (pre-registration §6). δ(t) is the largest |D_x − D_x^exact| over
x = 5, 6, 7, 8. The result is PASS if δ(t) ≤ 0.06 at t = 1, 2 and 3, and FAIL otherwise; a site
without a value counts as a failure. The exact values are the noiseless outputs of the same Trotter
circuits, in `candidates/round1b/bundle/reference.json` (sha256 `10d9cfff…d977`). At x = 5..8 they
are 0.984, 0.132, 0.132 and 0.984 at t = 1; 0.986, 0.445, 0.445 and 0.986 at t = 2; and 0.998,
0.657, 0.657 and 0.998 at t = 3. The tolerance is the paper's own largest deviation from its
classical column at these sites and times, 0.039 (t = 3, x = 8), plus a margin for this job's shot
noise.

**Reported without a verdict** (pre-registration §7): the raw profile (readout-corrected, before
ODR); the stricter 0.04 reading; the 3σ reading; the meson number O(t) = ½ Σ_x D_x; δ at t = 4, 5
and 6; the keep factors; the reflection asymmetries D_6 − D_7 and D_5 − D_8, which are 0 for the
exact profile; δ of the mirror-averaged profile, in which each D_x is averaged with D_13−x as a
stand-in for the paper's layout randomisation; and the paper's ibm_torino deviations.

**What a FAIL was to mean**, as the pre-registration put it before the run (§8): at least one gated
point is more than 0.06 off. In its simulations, a device as accurate as the paper's run does this
in 6.5% of runs. A FAIL is evidence that the device, run on one fixed ring with this mitigation, is
less accurate here than the paper's layout-randomised run was. It can come from site-dependent
noise on that ring rather than from the device as a whole.

## 4. Results

All values are from `results_round1b.json` (`by_time`). Times t = 1, 2 and 3 are gated; t = 4, 5
and 6 are not.

| t | n | δ(t) over x = 5..8 (site) | max \|z\| | raw δ | mirror-averaged δ | meson number O ± σ (exact) | paper's ibm_torino δ |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 0.0144 (x = 7) | 1.648 | 0.304 | 0.0106 | 1.141 ± 0.019 (1.104) | 0.0137 |
| 2 | 4 | 0.0283 (x = 6) | 2.998 | 0.436 | 0.0152 | 1.362 ± 0.023 (1.425) | 0.0281 |
| 3 | 6 | **0.0924 (x = 7)** | 5.764 | 0.554 | 0.0584 | 1.667 ± 0.034 (1.672) | 0.0391 |
| 4 | 8 | 0.0552 (x = 7) | 2.837 | 0.616 | 0.0217 | 1.618 ± 0.041 (1.565) | 0.0457 |
| 5 | 10 | 0.0567 (x = 7) | 2.563 | 0.689 | 0.0242 | 1.274 ± 0.048 (1.351) | 0.0861 |
| 6 | 12 | 0.0326 (x = 6) | 1.209 | 0.744 | 0.0140 | 1.114 ± 0.057 (1.157) | 0.1142 |

* **δ(t)**: the largest |D_x − D_x^exact| over x = 5..8 after readout correction and ODR, with the
  site where it occurs (`odr_max_abs_dev_sites_5to8`).
* **max |z|**: the largest |D_x − D_x^exact|/σ_x over x = 5..8 (`odr_max_abs_z_sites_5to8`).
* **raw δ**: δ of the readout-corrected profile before ODR (`raw_max_abs_dev_sites_5to8`).
  Decoherence attenuates the raw profile: at x = 5..8 the keep factors fall from 0.68–0.76 at t = 1
  to 0.24–0.35 at t = 6 (`keep_string`, `keep_vacuum`).
* **mirror-averaged δ** (`mirror_averaged`) and **meson number** (`meson_number`): ungated
  diagnostics.
* **paper's ibm_torino δ**: the same maximum for the paper's published ibm_torino values, measured
  against the paper's own classical column (`paper_ibm_torino_max_abs_dev_sites_5to8`). It comes
  from the paper's Tables I–VI (arXiv:2411.05915v2, CC BY 4.0), as transcribed in
  `reference_paper/ciavarella2025_appendixB_tables.json`. That run used another device, another
  qubit assignment and another mitigation; the column is for scale only, and Section 6.2 says how
  far the comparison goes.
* **Errors.** Every σ and z in this report comes from the pre-registered joint bootstrap. It treats
  each circuit's 16,000 shots as independent and leaves out twirl-to-twirl variance, and the
  post-run checks found these errors probably too small (Section 6.2). After rescaling, x = 7 at
  t = 3 is at about 3.7σ.

**The four gated sites at t = 3** (`results_round1b.json`, `by_time["t=3.0"]`). Site x uses links x
and x+1, so it is measured on qubits `ring[x]` and `ring[x+1]`.

| x | qubits | D after ODR | exact | D − exact | σ | raw D | keep factor, string / vacuum |
|---|---|---|---|---|---|---|---|
| 5 | 118, 129 | 1.0121 | 0.9980 | +0.0141 | 0.0163 | 0.5041 | 0.497 / 0.499 |
| 6 | 129, 128 | 0.6815 | 0.6572 | +0.0243 | 0.0127 | 0.3637 | 0.523 / 0.537 |
| 7 | 128, 127 | **0.7496** | 0.6572 | **+0.0924** | 0.0160 | 0.3506 | 0.470 / 0.467 |
| 8 | 127, 126 | 0.9695 | 0.9980 | −0.0285 | 0.0163 | 0.4439 | 0.458 / 0.458 |

**The other readings, without a verdict.**
* The stricter 0.04 reading holds at t = 1 and 2 and fails at t = 3 (`verdict.also_reported`).
* The 3σ reading holds at t = 1 and 2, at t = 2 narrowly (max |z| = 2.998), and fails at t = 3
  (`verdict.by_time`, `within_3sigma_joint_errors`).
* At t = 3, D_6 − D_7 = −0.068 ± 0.018 and D_5 − D_8 = +0.043 ± 0.022, where the exact profile has 0
  (`reflection_asymmetry`).
* Every site had a value at every time. The smallest keep factor was 0.405 at t = 3 and 0.218 over
  all six times, far above the 0.02 cut, and no readout correction gave a negative entry to clip
  (`notes/round1b-hardware-2026-11-23/check-2026-11-23.json`, `recomp`).

## 5. The verdict and its status

* **Verdict: FAIL** (`results_round1b.json`, `verdict.overall`). The failing point is t = 3, site
  x = 7: D = 0.7496 against an exact 0.6572, off by 0.0924, which is 0.0324 more than the tolerance
  of 0.06. The other 11 gated points are at most 0.0285 off.
* **Pre-registration status.** `analyze-round1b` labelled the verdict "pre-registered: adopted when
  the job was submitted; the file and the code are unchanged since" (`verdict.status`). It recorded
  no change since submission and no deviation (`preregistration.changed_since_submission` and
  `preregistration.deviations` are empty), the ring as chosen by the ranking, and no earlier
  round-1b job in `hardware_run/` (`preregistration.earlier_round1b_jobs` is empty).
* **Still true now.** The sha256 of the pre-registration, of the seven code modules, of the exact
  reference and of the paper's tables, as recorded at submission (`session.json`,
  `job_round1b.preregistration` and `job_round1b.code`), equal those of the files in this tree.
  `git diff 276e82e 102942c` shows no change in `preregistration/` or in any receipt code path, and
  in a full clone `verify.sh` checks the code paths against the commit of the run receipt.
* **Its limits.** "Pre-registered" here means fixed in this repository's git history before the
  jobs, with self-reported commit times (Section 1). The check for earlier round-1b jobs reads local
  records only; neither the runner nor the post-run checks read IBM's job list
  (`check-2026-11-23.json`, the reading's claim 6).

## 6. Post-run checks

Two read-only checks were made after the run, each by a Claude Code agent with its own code,
separately from the analysis that produced the verdict. "Independent" in their records means
separate code, not a separate party. Neither wrote to the evidence folder or ran the runner. Both
are in [`notes/round1b-hardware-2026-11-23/`](notes/round1b-hardware-2026-11-23/README.md). They
were committed in `102942c`, after their local scratch paths were replaced by `<scratch>` and their
citations of the original evidence commits by those of the re-made ones (Section 11).

### 6.1 Recomputation from the raw counts (`recompute/`)

* It was written from the pre-registration's Section 5, steps 1 to 4, and Section 6, in two
  implementations: pure Python with analytic 2×2 inverses (`recompute_purepy.py`), and numpy with
  `kron` and `solve` plus a Pauli-basis cross-check (`crosscheck_numpy.py`).
* Both agree with `results_round1b.json` to rounding: the largest difference in D over all 72
  site-time points is 7.8×10⁻¹⁶.
* Both give FAIL, with δ(t) = 0.014370 (x = 7), 0.028300 (x = 6) and 0.092426 (x = 7).
* The input hashes match the run's provenance. This check did not recompute the bootstrap errors.

### 6.2 An adversarial reading (`reading/`)

This check re-implemented the analysis once more (`reanalyze.py`); every value and every bootstrap
error of `results_round1b.json` came out identical. It then tested the first reading of the result,
an unreviewed, AI-written summary given to the owner on 2026-11-23, claim by claim.

**Confirmed.**
* **The FAIL is the valid pre-registered verdict.** The adoption commit predates both jobs. The
  pre-registration, the code, the exact reference and the paper's tables are byte-identical at
  submission and now. The ring was the ranking's first. The circuit files match the job record's
  hashes, and the CZ total of the round-1b circuits, 19,008, is that of 120 + 96n.
* **It is not a readout effect.** At t = 3, x = 7 is 0.0915 off with the witness job's readout
  calibration in place of the round-1b job's, and 0.0930 off with no readout correction at all,
  against 0.0924 as analysed. Site 7's qubits, 128 and 127, had readout errors below 0.03 in both
  jobs.
* **It enters at the ODR step.** Before ODR, sites 6 and 7 agree (raw D_6 − D_7 = +0.013 ± 0.007).
  At t = 3 site 7's keep factors (0.470 string, 0.467 vacuum) are 10–13% below site 6's (0.523 and
  0.537). With site 6's keep factors, x = 7 would be 0.001 off.

**Corrected or qualified.**
* **The excess is mostly even under the string's reflection.** At t = 3, x = 6 is +0.024 off and
  x = 7 is +0.092 off. That is an even part of +0.058 ± 0.011, the same at both sites, plus an odd
  part of ±0.034 ± 0.009. Neither part alone exceeds 0.06. Mirror averaging removes only the odd
  part.
* **The mirror average is not evidence of accuracy.** At t = 3 it is 0.058 off: within 0.06 by
  0.0016, and about 5σ from exact on the bootstrap errors, which are probably too small (below).
* **A noisier qubit accounts for the odd part at most.** In an exact density-matrix simulation of the
  circuits as sent, the same depolarizing noise on every qubit and coupler gives D_6 − D_7 = −0.005
  and δ = 0.021 at t = 3. Making link 8 (qubit 127) 1.5 times noisier gives D_6 − D_7 = −0.052,
  close to the measured −0.068 ± 0.018, but leaves x = 7 only 0.041 off, a pass, with a
  mirror-averaged δ of 0.023. Neither model produces the even part. Both have gate noise only: no
  idle time, T1, crosstalk or coherent errors. No per-qubit calibration of the day is recorded, so a
  noisier qubit 127 is a plausible cause of the odd part, not a shown one.
* **The error bars are probably too small.** With x = 7 left out, the full-covariance χ² of the
  profile against exact is 22.4, 28.8 and 27.0 on 11 degrees of freedom at t = 1, 2 and 3
  (p = 0.02, 0.003 and 0.005). The bootstrap leaves out twirl-to-twirl variance. Scaling the errors
  by √(χ²/dof) puts x = 7 at t = 3 at about 3.7σ instead of 5.8σ.
* **The meson number agrees at t = 3 only by cancellation.** O − O_exact is −0.0043 at t = 3, but
  x = 5..8 contribute +0.0512 and the other eight sites −0.0555 (`results_round1b.json`). At t = 2,
  O is off by −0.063 ± 0.023.
* **The rehearsal anticipated the circuit position, not these qubits.** The FakeMarrakesh rehearsal
  is a simulation on IBM's 2025-02-26 calibration snapshot of `ibm_marrakesh`, run through the
  runner at 16,000 shots (REPORT.md §5; DECISIONS.md item 27). It was 0.080 off at t = 3, x = 7, on
  the ring [11, 12, 13, 14, 15, 19, 35, 34, 33, 32, 31, 18], which shares no qubit with the hardware
  ring. Its deviation was mostly odd (x = 6 at −0.013; D_6 − D_7 = −0.094 ± 0.011; mirror-averaged
  δ 0.033). The even part seen on hardware was neither anticipated nor explained.
* **Site 7 reads high at every time**, by +0.014, +0.020, +0.092, +0.055, +0.057 and +0.016 at
  t = 1 to 6. The rehearsal, on its other ring, also showed an x = 7 excess at t = 1 to 5, so
  persistence over time does not single out these qubits.
* **The comparison with the paper holds for the per-time maximum only.** That maximum is of similar
  size at t = 1 and 2 (0.0144 against 0.0137; 0.0283 against 0.0281) and 2.4 times the paper's at
  t = 3 (0.0924 against 0.0391). Site by site the two runs differ: at t = 1 the paper's deviations at
  x = 5..8 are −0.006 to −0.014 and this run's +0.007 to +0.014, opposite in sign at every gated
  site; at t = 2 the paper's largest is at x = 8 and this run's at x = 6. Measured against this
  project's exact values, the paper's δ at t = 1 is 0.0115, so this run is 25% further off there.
  The device, the ring and the mitigation all differ.

Sources: `notes/round1b-hardware-2026-11-23/README.md`; `check-2026-11-23.json` (`reading.summary`,
`reading.claims`); `reading/sim_runs.log`; `results_round1b.json`;
`reference_paper/ciavarella2025_appendixB_tables.json`.

## 7. A checklist gap, not a deviation

Step 2 of the round-1b checklist,
[`candidates/round1b/bundle/README_RUN.md`](candidates/round1b/bundle/README_RUN.md), says that the
first-ranked ring's worst readout error "must be below 0.05". The ranking recorded 0.0608 for the
chosen ring. All five candidate rings in `session.json` were at or above 0.05 (0.0608, 0.0608,
0.117, 0.0509 and 0.133). Since the ranking puts such rings last, no 12-qubit ring on the device was
below 0.05 that day by the backend's values. The run went ahead.

This is a gap in following the checklist, not a deviation from the pre-registration. The
pre-registration only ranks such rings last (§3), and the ranking did so. Its witness test (§4),
which measures every link's readout error on the day, passed with a worst value of 0.0286. The
checklist is written by `code/paper_protocol.py`, a receipt code path, and stays unchanged; this
report records the gap instead.

## 8. Differences from the paper's protocol

Round 1b shares these with the paper's 12-qubit run: the model (the paper's Eq. (2) on a 12-link
periodic ring, g = 2, m = 1, with the string on links 6, 7 and 8), the ansatz and its optimum
angles, second-order Trotter steps with dt = 0.5, U†(θ) before measurement, same-depth reference
circuits that run half their steps backward, and XY4 dynamical decoupling (COMPARISON.md §1;
pre-registration §2). It differs as follows.

| | The paper | This run |
|---|---|---|
| Device | `ibm_torino` (IBM Heron r1) | `ibm_marrakesh` (IBM Heron r2) |
| Layout | Site-to-qubit assignment randomised per circuit | One fixed ring for every circuit; the mirror-averaged δ is reported in its place, without a verdict |
| Twirls and shots | 80 twirls × 8000 shots per time slice, 640,000 (the paper does not say whether per circuit) | 16,000 shots per circuit; by the runtime's defaults, 32 randomizations × 500 shots |
| Readout mitigation | TREX | Tensored pair inversion from the job's own cal_0 and cal_1, with measurement twirling |
| ODR | Per observable, as in its Ref. [34]; it does not say which operator it rescaled, or whether before the vacuum subtraction | Per site on ⟨Z_x Z_x+1⟩, before the vacuum subtraction: this project's reading of Ref. [34] |
| Angles | Not printed; the optimum is plotted in its Figs. 6–7 | Recomputed from its Eq. (7): θ = (0.1786877611, 0.1058949898), within 4×10⁻⁶ of the values digitized from Figs. 6–7 |
| Times | t = 1 to 13 | t = 1 to 6 |
| Deviations measured against | Its classical column | This project's exact values of the same Trotter circuits |
| Pass rule | None; it calls its run accurate up to about t = 6 | The pre-registered 0.06 rule at x = 5..8 and t = 1, 2, 3 |

Sources: COMPARISON.md §1 (the Heron revisions are those of qiskit-ibm-runtime 0.51.0's
FakeTorino and FakeMarrakesh configurations); pre-registration §§2, 3, 5 and 10; REPORT.md §5.

## 9. What is not claimed

* This is a pre-registered hardware test with result FAIL. It is not a reproduction, replication or
  recreation of the paper's experiment, and it is not an observation of string breaking.
* The FAIL concerns this device, this ring and this mitigation on 2026-11-23. It says nothing against
  the paper's physics or its data. It is also not a statement about continuous-time dynamics: at
  dt = 0.5 the Trotterized profiles differ from exact time evolution (pre-registration §1).
* It is not a measurement of `ibm_marrakesh` as a whole. One ring was used, and site-dependent noise
  on that ring can produce a FAIL (pre-registration §8).
* The mirror-averaged δ and the meson number are ungated diagnostics. Neither changes the verdict,
  and neither is evidence of accuracy (Section 6.2).
* The FakeMarrakesh rehearsal did not predict these qubits' behaviour. It anticipated the circuit
  position, on another ring.
* No cause of the even part of the excess is claimed. A noisier qubit 127 is a plausible, unshown
  cause of the odd part only.
* The σ and z values are not exact: the bootstrap errors are probably too small.
* "Pre-registered" does not mean a public, time-stamped registration (Section 1).
* No separate party has reviewed the code, the analysis or this report (Section 12).
* No quantity here is in physical units, and no data from earlier hardware runs is used
  (Section 12).

## 10. How to verify

Clone with full history (not `--depth 1`). The job record and `results/RUN_RECEIPT.json` name
commits `276e82e` and `2f37282`, and `verify.sh` reads the history. In a downloaded archive (a GitHub
or Zenodo zip) there is no history: `verify.sh` then reports its git checks as `info`, and the
commits named here cannot be checked.

### 10.1 The evidence hashes

```bash
cd hardware_run
sha256sum -c SHA256SUMS
sha256sum round1b/session.json
```

`sha256sum -c` should report 46 files OK and one FAILED, `./round1b/session.json`, and exit with
status 1. That mismatch is the declared redaction (Section 11). `SHA256SUMS` keeps the hash of the
file as collected, `edc9cc20…4eec`, and the published file's sha256 must be the `redacted.sha256` of
`REDACTIONS.json`, `3737e2b6…f005`. Any other mismatch is a failure, and so is any file in
`hardware_run/` besides the 47 listed, `SHA256SUMS` and `REDACTIONS.json`.

### 10.2 `verify.sh`

`./verify.sh` step 6 checks `hardware_run/`. It accepts exactly the one mismatch that
`REDACTIONS.json` declares and fails on any other, and the redacted `session.json` must have the
sha256 that `verify.sh` pins. It cross-checks the job records against the other evidence files, the
code and the pre-registration, re-derives the verdict from the stored profiles by the pre-registered
rule, and runs the recomputation of Section 10.3 on copies of its inputs; the header of `verify.sh`
lists the checks. The other steps check the hashes of every tracked file, the simulations in
`results/`, the bundles and the pre-registration file. Nothing in `verify.sh` contacts IBM.

### 10.3 Recompute the verdict offline

Run this from the repository root. The copies go to a temporary folder outside the repository, so
nothing is written inside it.

```bash
d="$(mktemp -d)"
cp hardware_run/round1b/round1b_counts.json hardware_run/round1b/manifest_verified.json \
   hardware_run/round1b/results_round1b.json candidates/round1b/bundle/reference.json "$d"/
python3 -I -B notes/round1b-hardware-2026-11-23/recompute/recompute_purepy.py "$d" "$d/purepy.json"
cmp "$d/purepy.json" notes/round1b-hardware-2026-11-23/recompute/purepy.json && echo identical
```

The script needs Python's standard library only. It prints every time slice and ends with
`VERDICT (recomputed): FAIL   reported: FAIL`. Its output file is identical, byte for byte, to the
committed `purepy.json` (sha256 `5d25d053…5531`). It computes from the counts, the manifest's bit
order and the exact reference, and it reads `results_round1b.json` only to print the reported values
beside its own. On 2026-12-01, with CPython 3.14.4, it took 0.17 s. The numpy cross-check needs
numpy, and the reading's scripts need numpy, scipy, qiskit and qiskit-aer, all from the pinned
environment in `env/`.

### 10.4 The pre-registration's order (needs a clone)

```bash
git show --stat 276e82e                       # one file, one line changed
git log -1 --format=%cI 276e82e               # 2026-11-23T10:34:29-08:00, which is 18:34:29Z
git diff 2f37282 276e82e -- preregistration/PREREGISTRATION_round1b.md   # the status line only
sha256sum preregistration/PREREGISTRATION_round1b.md                       # fd38108e…, as in session.json
```

### 10.5 For a later attempt

`hardware_run/SHA256SUMS` is the list taken when this evidence was collected, and it is never
regenerated. A later attempt goes in its own folder below `hardware_run/`, with its own hash list,
and `verify.sh` needs a matching change first: its hardware step fails on any file in
`hardware_run/` that `hardware_run/SHA256SUMS` does not list.
Do not run the hashing command of `bundle/README_RUN.md`, step 4, over `hardware_run/` again: it
would replace the collection-time hash of `session.json`.

## 11. The redaction

The published `hardware_run/round1b/session.json` differs from the file collected on 2026-11-23 in
one value: the IBM Cloud service-instance CRN, which embeds the IBM Cloud account ID and the
instance ID. It is an identifier, not a credential. It occurred three times (`instance`,
`job_witness.instance` and `job_round1b.instance`), and each occurrence is replaced by
`crn:v1:bluemix:public:quantum-computing:us-east:a/REDACTED-ACCOUNT-ID:REDACTED-INSTANCE-ID::`.
Nothing else in the file changed. The redaction was made on 2026-12-01, before publication, at the
owner's decision.

[`hardware_run/REDACTIONS.json`](hardware_run/REDACTIONS.json) records:
* the original file: sha256 `edc9cc203096eb1a3a0648634cd812dd0ac29227bdea5f89eca2621d7c0e4eec` (the
  value `SHA256SUMS` lists), 10,386 bytes, git blob `321fdd714c01dcad8ffa8290611d76e57992e012`,
  commit `36f84db635378c2b4533f994b9d03b666b098551`;
* the published file: sha256 `3737e2b6990c4b28a3d8bcdde8789e72d82b5be63c94d9d3b02390d61849f005`,
  10,299 bytes;
* a sha256 commitment to the CRN itself,
  `a194202198401bd33698db686b0462be1dadb495bf4d5434eb223956a21a7b77`.

The original evidence commit `36f84db` and the checksum commit after it, `7655793`, were never
published. They were re-made on 2026-12-01 as `0ea5593` and `7814579`, with the redacted file;
`0ea5593` keeps the original author time, 2026-11-23 19:37:13Z. The owner keeps the original file
and commits offline. The adoption commit `276e82e` and every commit before it are unchanged, so the
commits that the job record and the run receipt name resolve in this history.

**What the redaction costs.** `SHA256SUMS` no longer verifies `session.json` for a public reader.
The fields that no other evidence file repeats are therefore not bound to the collection-time hash
for that reader: the ring ranking (`ring_candidates`), IBM's timestamps, usage and metrics, and
`submitted_utc` and `fetched_utc`. The other fields (job IDs, circuit hashes, the pre-registration
and code records, the ring, the backend and the shots) are repeated in, or can be checked against,
other hashed files. Anyone given the CRN can put it back in place of the placeholder, three times,
byte for byte, and check that the file's sha256 is then `edc9cc20…4eec`.

## 12. Who did what, and AI assistance

* **The owner**, Joey Messina, directed the work, adopted the pre-registration, ran both hardware
  jobs and decided what is published. The runner submits a job only after `yes` is typed at a
  terminal (README.md).
* **Claude Code agents** (Anthropic's AI coding assistant) made, under the owner's direction, all
  the code written for this record: the refinements of the received code, round 1b's circuits, and
  the runner's round-1b commands and analysis. They also drafted the pre-registration, and made the
  checks, every review, the first reading of the result, both post-run checks and this report.
  Every reviewer was a Claude Code agent, and none was an independent human reviewer (the README.md
  files of `notes/review-2026-11-04/`, `notes/review-2026-11-05/` and `notes/review-2026-11-10/`).
  "Independent" in this record means separate code, not a separate party.
* **The first reading** of the result, given to the owner on 2026-11-23, was AI-written and
  unreviewed. Section 6.2 lists what the second post-run check corrected.
* **Received material.** The round-1 bundle (received 2026-11-04) and the Arm N package (received
  2026-11-05) name no author.
  Joey Messina made them with Claude (Anthropic), an AI assistant; Anthropic's terms assign to the
  user any rights Anthropic has in its outputs. Confirmed by Joey Messina on 2026-12-08.
  This run uses round 1's 15 witness and calibration circuits unchanged. Five of the seven code
  modules that the job record hashes began as round-1 files: `code/measurement_manifest.py`,
  unchanged, and
  `code/circuits_v2.py`, `code/fast_engine.py`, `code/make_bundle.py` and `code/run_on_ibm.py`,
  refined here (README.md; `git diff c9c3d2d -- code/` shows every change).
* **Earlier hardware work named in the received files.** `code/measurement_manifest.py` says it grew
  out of lessons from "2025 runs" on IBM hardware. The Arm N pre-registration
  (`bundle_armN/PREREGISTRATION_armN.md`) puts out of scope a "1.5-2.5 GeV" claim from what it calls
  the 2025 bitstring era, and a retired mean-bitstring extraction.
  They were Joey Messina's own experiments on IBM Quantum hardware in 2025, a project carried out
  by Joey Messina with Grok (xAI); Claude (Anthropic) audited the work near its end, before the
  first Zenodo upload in July 2025. They are reported in Zenodo records 10.5281/zenodo.15763702
  (July 2025; IBM Quantum Classic, 3 to 127 qubits; mass gaps given as 0.5-2.3 GeV) and
  10.5281/zenodo.17370031 (October 2025; IBM Brisbane, 127 qubits; glueball masses given as
  1.85-2.30 GeV). The "1.5-2.5 GeV" claim refers to those physical-unit masses, which were read
  from measured bitstrings; the Arm N pre-registration retires it. Confirmed by Joey Messina on
  2026-12-08.
  Neither enters this test. Its analysis uses only this run's counts, the exact
  reference and the paper's tables, and no quantity here is in physical units. These files are
  receipt code paths and stay unchanged.
* **Hardware runs in this record.** Only this run's two jobs. `hardware_run/` holds no record of
  round 1's physics job or of Arm N; in this repository both were only simulated.

## 13. Acknowledgement and references

We acknowledge the use of IBM Quantum services for this work. The views expressed are those of the
authors, and do not reflect the official policy or position of IBM or the IBM Quantum team.

Both jobs ran on the IBM Quantum processor `ibm_marrakesh` on 2026-11-23.

* IBM Quantum, https://quantum.cloud.ibm.com/, 2026.
* A. Javadi-Abhari et al., *Quantum computing with Qiskit*, arXiv:2405.08810 (2024). The run used
  qiskit 2.6.1, qiskit-ibm-runtime 0.51.0 and qiskit-aer 0.18.2.
* A. N. Ciavarella, *String breaking in the heavy quark limit with scalable circuits*, Phys. Rev. D
  111, 054501 (2025), arXiv:2411.05915. The values taken from its tables, in this report and in
  `reference_paper/`, are used under CC BY 4.0 (`reference_paper/SOURCE.md`; NOTICE).
* Farrell, Illa, Ciavarella and Savage, PRX Quantum 5, 020315 (2024): the paper's Ref. [34], on
  which this project's ODR is based.

To cite this record, see CITATION.cff. This report is covered by the repository's LICENSE; the
paper's values in it stay under CC BY 4.0, as NOTICE lists.
