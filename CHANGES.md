# What changed against the bundle as received, and why

The bundle as received is `as-received/` (read-only; sha256 of all 53 files in
`as-received/SHA256SUMS`). Its five modules were committed unchanged as the first version of
`code/`, so `git diff c9c3d2d -- code/` shows every edit below line by line.

**Physics and circuits: unchanged.** `fast_engine.py` is byte-identical to the original.
`circuits_v2.py` differs only by an import-path line. `code/make_bundle.py` regenerates every
QASM file, `reference.json`, `PREREGISTRATION.md` and `inventory.json` byte-identical to the
shipped bundle (`results/refined/bundle_vs_shipped.json`). Only `README_RUN.md` differs, and it
differs on purpose (item 1). The pre-registration text is untouched. Proposed corrections to it
are in `PREREGISTRATION_AMENDMENT_1.md`, a draft that only Joey can adopt.

**Analysis numbers: unchanged.** On the same counts, the refined `analyze` reproduces every field
the original writes, exactly (542 of 542 fields, max difference 0.0;
`results/refined/synthetic_asis_vs_refined.json`). Everything it adds is new fields.

## 1. Ubuntu and reproducibility

| Change | Why | Where |
|---|---|---|
| `env/bootstrap_venv.sh` makes the venv with `--without-pip`, then installs a hash-checked pip wheel and `pip install --require-hashes` of the lock | Ubuntu 26.04's python3 has no pip and no ensurepip, and PEP 668 blocks system installs, so the README's `pip install -U ...` cannot run. This needs no sudo. | env/ |
| Every version pinned, every wheel hash-locked (47 files) | `pip install -U qiskit "qiskit-ibm-runtime>=0.40"` installs whatever is newest on the day | env/requirements.lock.txt |
| `run.sh`: one command for everything (setup, as-received run, refined run, checks, noisy rehearsal, receipt) | One-command reproduction with hashed outputs | run.sh |
| Paths no longer depend on the current directory. `make_bundle --out`, `run_on_ibm --workdir/--bundle`, and sibling imports work under `python -I` | The docstring said state lives "next to this script" but the code used the current directory. Running from elsewhere broke `analyze`, or started a fresh session. | code/*.py |
| `README_RUN.md` rewritten for Ubuntu: venv interpreter, no heredoc with the key, `save-account` | `python` does not exist on stock Ubuntu. The indented heredoc breaks when pasted, and it can leave the API key in shell history. | code/make_bundle.py |

## 2. Hardware path (nothing was submitted; every change was exercised offline)

| Change | Why |
|---|---|
| `--fake NAME`: the real ring finder, transpiler and `SamplerV2` options in qiskit-ibm-runtime local mode on a fake-backend calibration snapshot | The `--synthetic` rehearsal bypassed the hardware code path. It also used global depolarizing noise, the one model ODR-lite inverts exactly, so its rescaled agreement is circular. |
| `save-account` reads the key at a hidden prompt and makes `~/.qiskit/qiskit-ibm.json` owner-only | The key is typed by Joey and stays out of history and logs. qiskit-ibm-runtime stores it in plain text. |
| Submission guard: prints backend, ring, instance and plan, then waits for `yes`. It refuses with no pinned instance, and refuses a non-Open plan unless `--allow-paid-plan` is given. | Before, the "never the paygo instance" rule existed only in the README text |
| `check_ring`: a ring must be a coupled 12-cycle. Each transpiled circuit's 2Q depth and count must equal 12+16n and 72+96n (mirrors twice), or nothing is submitted. | A hand-typed `--ring` with an uncoupled pair would have been routed with SWAPs, silently |
| The exact ISA circuits submitted are kept as QASM in the workdir | Provenance. It also makes the README's manual fallback possible: the shipped QASM uses virtual qubits and a custom `rzz` gate, so it cannot run on hardware as written. |
| R2 hardening: a failed witness retires any old manifest. A real physics job needs a manifest from this session's own witness job on this backend. Rehearsals default to `runs/` and may not write into `hardware_run/`. | Before, a rehearsal's synthetic `manifest_verified.json` left in the same folder would unlock a real physics submission after a failed witness |
| `fetch` requires `--job` | `fetch` without `--job` raised KeyError 'job_None' |

## 3. Analysis

| Change | Why |
|---|---|
| `validate` also applies the pre-registered witness criterion as written: the modal outcome of every walk_k is link k alone, and every link's readout error is < 5% (from cal_0/cal_1). The marginal suite at 15% still sets the bit order. | The code checked only 15% marginals, which is weaker than the pre-registration's 5% |
| `rings` ranks rings with any qubit at readout error ≥ 5% last | It follows from the 5% witness criterion |
| `analyze` writes the pre-registered verdicts: sites x = 5..8, PASS/FAIL for t ≤ 3, report-only for t = 4, 5, raw and rescaled shown separately, and the "raw or rescaled" rule as written | The original printed max\|z\| over all 12 sites and never decided anything |
| Scrambled-control boundary score, with its bootstrap error | The pre-registration names it but does not define it. The definition is in the draft amendment and is labelled as such. |
| An extra error estimate that also resamples cal_0/cal_1, labelled not pre-registered | The original bootstrap keeps the readout calibration fixed. At high-contrast sites its errors are up to about 1.3x too small (≈ +27% at x = 5, t = 1 in the rehearsal). |
| `results.json` records sha256 of its inputs, the reference and the runner | Evidentiary chain |

## 4. Not changed, and why

* The circuits, the angles of both arms, the shot counts and the pass criteria stay as received.
  They are the pre-registered experiment. Changing them is Joey's decision; see
  `PREREGISTRATION_AMENDMENT_1.md` and `DECISIONS.md`.
* `SamplerV2` has been deprecated since qiskit-ibm-runtime 0.50 in favour of
  `executor_sampler.Sampler`. It still works in the pinned 0.51.0, which only warns. The migration
  is not done, because the new path was not verified on the Open Plan.
* The witness job mixes 2000- and 8000-shot PUBs, which is deprecated since 0.48 and still
  accepted in 0.51.0. Splitting it would change the job layout of the pre-registration.
