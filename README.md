# su2hq round 1: SU(2) heavy-quark string breaking on IBM Heron, reproduced and checked

Joey Messina's round-1 hardware bundle for reproducing the 12-qubit string-breaking experiment of
A. N. Ciavarella, *String breaking in the heavy quark limit with scalable circuits*, Phys. Rev. D
111, 054501 (2025), arXiv:2411.05915. Here it is reproduced, checked against that paper, refined
for Ubuntu, and made to run from one command. **Nothing has been run on quantum hardware.** Every
result here comes from exact or noisy *simulation* on a laptop.

* **What was found, and what is open:** [REPORT.md](REPORT.md)
* **Side by side with the paper's circuits:** [COMPARISON.md](COMPARISON.md)
* **Decisions only Joey can make:** [DECISIONS.md](DECISIONS.md)
* **Every change to the bundle as received:** [CHANGES.md](CHANGES.md)
* **Proposed corrections to the pre-registration, a draft:** [PREREGISTRATION_AMENDMENT_1.md](PREREGISTRATION_AMENDMENT_1.md)

## Run it

```bash
./run.sh
```

This runs everything in about 3 hours on 8 cores, most of it noisy density-matrix simulation.
`./run.sh --quick` skips the noisy rehearsals and takes about 15 minutes. It needs Ubuntu's stock
`python3` (3.14) and network access to PyPI. It needs no sudo and no IBM account, and it sends
nothing to IBM. `./run.sh --with-asis-noise` also runs the as-received runner through the same
fake-backend rehearsal and requires byte-identical counts.

```bash
./verify.sh
```

`verify.sh` re-derives every hash and re-reads every verdict, using system Python only.
`./verify.sh --network` also re-downloads the paper's arXiv source and re-extracts its tables.

## Layout

| Path | What it is |
|---|---|
| `as-received/` | The bundle exactly as received from `~/Downloads/quantum` (zip, extracted tree, two loose copies), read-only, with `SHA256SUMS` |
| `code/` | The five round-1 modules (refined; `git diff c9c3d2d -- code/` shows every change) and `paper_protocol.py`, the candidate round-1b circuits |
| `bundle/` | The round-1 hardware bundle, regenerated. Circuits, `reference.json` and `PREREGISTRATION.md` are byte-identical to the shipped ones; `README_RUN.md` is the Ubuntu checklist |
| `candidates/round1b/bundle/` | **Candidate, not pre-registered:** the same experiment with the paper's measurement protocol, its angles and its mitigation circuits |
| `checks/` | Independent checks; none shares code with the physics modules except where noted |
| `reference_paper/` | The paper's published tables (CC BY 4.0), extracted from its hash-pinned arXiv source |
| `results/` | Everything `run.sh` produced, with logs, `RUN_RECEIPT.json` and `SHA256SUMS` |
| `env/` | The hash-pinned lock (47 wheels), the bootstrap that needs no sudo, and the installed set |
| `hardware_run/` | Created by the runner when Joey runs on IBM hardware: the evidentiary chain |
| `CHECKSUMS.sha256` | sha256 of every file in this working copy except itself, `.venv/`, `.cache/` and `runs/` |

## Running on IBM hardware (Joey, when he decides to)

Follow `bundle/README_RUN.md`. Joey runs these steps himself:

* **The key:** Joey types the IBM API key into the `save-account` prompt himself. It never goes
  into a file, a chat or a command line.
* **The instance:** every submission shows the instance, its plan, the ring and the shot count,
  then waits for a typed `yes`. A non-Open plan is refused.
* **Which experiment:** DECISIONS.md says what must be decided first, including which experiment
  to run.

## Provenance

* **Input:** `as-received/downloads_quantum/su2hq_round1_bundle.zip`, sha256
  `8a8e5ba25df07500b9f90cebfd1c724132b46b63a03b1a91b798e7fc063d4fa4`, received 2026-11-04. The
  bundle's files are dated 2026-07-21.
* **Environment:** CPython 3.14.4 (Ubuntu 26.04), numpy 2.5.4, scipy 1.18.1, qiskit 2.6.1,
  qiskit-aer 0.18.2, qiskit-ibm-runtime 0.51.0, matplotlib 3.11.2. Every wheel is listed by
  sha256 in `env/requirements.lock.txt`.
* **Licence:** none chosen yet; this is Joey's decision (DECISIONS.md, item 12). The paper's tables
  in `reference_paper/` are CC BY 4.0 and keep their attribution whatever is chosen.
* **Authorship:** the bundle as received names no author. Its checklist is addressed to Joey
  and asks him to send the results back, so who wrote the circuits and the pre-registration is
  for Joey to state (DECISIONS.md). The refinements, checks and write-up of 2026-11-04 were
  produced with Claude Code under Joey's direction. The reference experiment and its data are
  Ciavarella's and are credited as such.
