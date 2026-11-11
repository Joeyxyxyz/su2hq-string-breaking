"""
paper_protocol.py -- the "round 1b" circuits, which follow the reference paper's protocol.

Not the pre-registered round-1 experiment (that is bundle/, unchanged). Round 1b's pre-registration
is preregistration/PREREGISTRATION_round1b.md, a draft until Joey adopts it (DECISIONS.md, items 1
and 25 to 28); it was written from round 1's draft PREREGISTRATION_AMENDMENT_1.md.

Reference: A. N. Ciavarella, PRD 111, 054501 (2025), arXiv:2411.05915v2, Secs. III-IV.
Same as round 1: the qubit Hamiltonian (Eq. 2), the 12-link ring (PBC), g = 2, m = 1, the
second-order Trotter formula (Eq. 11) with dt = 0.5, the string on links 6, 7, 8, and the
gate-level blocks of circuits_v2.py.
Different from round 1:
  1. U_dag(theta) is applied before measurement. The paper measures P0,x P1,x+1 + P1,x P0,x+1
     after undoing the state preparation (Sec. III, "measurement ... done variationally");
     its quoted CNOT depths (204, 428, 172) fit 16 n + 12, i.e. U and U_dag at depth 6 each
     plus 16 per step (a reconstruction: the paper states block depths but does not say what its
     totals include). Round 1 measures
     without U_dag.
  2. theta = the paper's own SC^2-VQE optimum at L = 6 (12 sites; Figs. 6-7), as recomputed from
     Eq. (7) by checks/paper_compare.py, not the round-1 arm A angles.
  3. Error-mitigation reference circuits as the paper describes them (Sec. IV.B, Ref. [34]):
     the Trotter steps run backward for the first half and forward for the second half, the same
     depth as the physics circuit, with a known noiseless output (the initial basis state). Round 1's
     mirror is forward-then-inverse, twice the depth.

Hardware path (added 2026-11-10): code/run_on_ibm.py submit-round1b, fetch --job round1b and
analyze-round1b run the JOB_P circuits below after round 1's witness job, and refuse circuits whose
OpenQASM 3 export differs from QASM_SHA256. A real submission also needs the draft
preregistration/PREREGISTRATION_round1b.md adopted and committed. main() writes the bundle and its
checklist, README_RUN.md, with the commands in order.

Usage: python -I code/paper_protocol.py [--out DIR]   (default <repo>/candidates/round1b/bundle)
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from qiskit import QuantumCircuit  # noqa: E402
from qiskit.qasm3 import dumps as qasm3_dumps  # noqa: E402

from fast_engine import Engine  # noqa: E402
from circuits_v2 import (ansatz_layer, _ansatz_sublayer, trotter_steps,  # noqa: E402
                         witness_circuits, readout_cal_circuits)

N, G, M, DT = 12, 2.0, 1.0, 0.5
FLIP = (6, 7, 8)
STEPS = (2, 4, 6, 8, 10, 12)              # t = 1..6; the paper reports accuracy up to t = 6
# SC^2-VQE optimum of the paper's Eq. (7) at L = 6 (12 sites), g = 2, m = 1, PBC, recomputed by
# checks/paper_compare.py (section sc2vqe; four starting points converge to it within 4e-8) and
# fixed here to 10 decimals so the circuits are byte-stable across machines. theta_0 multiplies
# P0 Y P0, theta_1 multiplies P1 Y P1 (the paper's theta_1, theta_2). The paper's Figs. 6-7
# (digitized) give (0.1786916642, 0.1058969158), 3.9e-6 and 1.9e-6 away; the round-1 arm B,
# (0.178684, 0.105872), is 3.8e-6 and 2.3e-5 away. checks/candidate_check.py re-checks this.
THETA_PAPER_L6 = (0.1786877611, 0.1058949898)
# witness, witness_cal: round 1's witness job (make_bundle.SHOTS). cal, physics: the round-1b job. 16000
# rather than round 1's 8000: a device as far off as the paper's data passes the drafted rule in 93.5% of
# simulated runs at 16000 shots and in 87% at 8000 (checks/round1b_check.py; DECISIONS.md item 26)
SHOTS = {"witness": 2000, "witness_cal": 8000, "cal": 16000, "physics": 16000}
# The two jobs. The witness job is round 1's: these 15 circuits are byte-identical to bundle/qasm/
# (checks/round1b_check.py). The round-1b job carries its own readout calibration (cal_0, cal_1).
JOB_W = ["all_zeros"] + [f"walk_{k}" for k in range(N)] + ["cal_0", "cal_1"]
JOB_P = [f"P_{s}_n{n}" for s in ("str", "vac", "ref_str", "ref_vac") for n in STEPS] + ["cal_0", "cal_1"]
# sha256 of the OpenQASM 3 export of each round-1b job circuit, as written to qasm/ at commit 0fb37c2.
# The runner sends a round-1b circuit only if its export still has these bytes, i.e. it is a circuit
# that preregistration/PREREGISTRATION_round1b.md covers (its circuits_sha256 is circuits_sha256()).
# The bytes are those of qiskit 2.6.1's exporter (env/requirements.lock.txt); another version may
# write the same circuit differently.
QASM_SHA256_QISKIT = "2.6.1"
QASM_SHA256 = {
    "P_str_n2": "93aa0d1434d99c1878b85ba54bb9a2a3b632b05fe6677f32412bcc4c3df262ff",
    "P_str_n4": "c97b73957cc3ad2d9e7ed18f88cc5d0bcb1421b091b6d5c7b68e415c70d423fd",
    "P_str_n6": "2073ce21745bffb59b5b7aa716b46557f5f198eb7cf71751df419f5a6eb3165d",
    "P_str_n8": "08278a031e1538dcb6797b25e82f042d3c8bb74a4524fa4d346c3e638177e6ec",
    "P_str_n10": "3bd0ec556b82d9c69da8d90fda2f263b0e2c0cbca16e0a09145acc79ec781878",
    "P_str_n12": "516c16b5907734c0b48eb1405feff74c94edcd6e38e0d0eb6f7dd20a6c06c2ec",
    "P_vac_n2": "027b7665f9cc57fa8a06d411b47ebfe913dcfacd527cb4f9da305a1270b2a5ee",
    "P_vac_n4": "fdbeeeddea7df12b1d9a123a75062038d87de0b93f5e13bbb95aa95c331d2021",
    "P_vac_n6": "58393afc628a9b258b014cf809d68ee4631789dd6f1bea0558b32c1338a8517a",
    "P_vac_n8": "29233c5fb0dc76c34ee53a1f3d8f84e0c9f22e4c844a9e9b720e5c9a72c7c07d",
    "P_vac_n10": "8a49997824f022416253373e700160b87e0252450b8bb50fb20dc6dca3ffe52b",
    "P_vac_n12": "9784c7dd07146133b77a0e49707201b8b5952e597a35c991501d2bfd4678c8d4",
    "P_ref_str_n2": "432925e087115867e190adf4e42325951b1ec8fbe118128fefb742f4de7c1e99",
    "P_ref_str_n4": "519af7497dde0fabf6cd591869a7168fd76e1a6894c9240a394b7a88893c481c",
    "P_ref_str_n6": "5313c6418eca89b0a4e173e1e8a63abe776ed697e1c83e1bd1e00de6f56f6daa",
    "P_ref_str_n8": "64d3e44d55a50042481cc39b9e3628c41c7e5aacf9ab38985d19b06a438be236",
    "P_ref_str_n10": "163f8f275872a359680e3e57718bf0c21771d0a418812235c31acffe72d06286",
    "P_ref_str_n12": "22d971f0c497b372f5b48eaa66bc874279847d986fa60315a3176efcdc600c8a",
    "P_ref_vac_n2": "5720421193b1543c25ae7c3f281f6e80acfeb9a934d13b2d1e019807742b57f2",
    "P_ref_vac_n4": "f8bd7af0d9aa90d2682ed3a0037a3085bf5ecd1baf8cae002743a8ab9f4f4814",
    "P_ref_vac_n6": "1a2d40439ec862a5ad91522d2166abea81008db3a0e1779563c0c1c07fc09009",
    "P_ref_vac_n8": "d1d55041258a62a2729d08d3df828b25deebf8b4bd3f69b3ae0786a17d45e469",
    "P_ref_vac_n10": "ce9b6b1f0c12d9ec6e103c66613cc959091aaaf2f0b422ae2a97fc8e6f003c0b",
    "P_ref_vac_n12": "8fe3932b8acdabb52aa3673ae1e87ddff56cb84f56033c1df41e61e146bd82e4",
    "cal_0": "c99c91a975628215e8c49a88dfe5ed9cf68abdf5339cf9f89ab1d9a0d814375a",
    "cal_1": "9e0832c61a7d58a9f4cd924e4c19a3d9aa985bb0e52890aac0826ed289cb5aa0",
}


def circuits_sha256(pins=None):
    """One hash for the round-1b job's circuits: the sha256 of the sha256sum-style listing
    '<sha256>  <name>.qasm' of the JOB_P circuits, one line each, sorted by file name. In qasm/:
    LC_ALL=C sha256sum $(names) | LC_ALL=C sort -k2 | sha256sum"""
    pins = QASM_SHA256 if pins is None else pins
    lines = "".join(f"{pins[nm]}  {nm}.qasm\n" for nm in sorted(JOB_P, key=lambda nm: f"{nm}.qasm"))
    return hashlib.sha256(lines.encode()).hexdigest()


def executions(job):
    """Circuits x shots of one job, as the runner sends it."""
    if job == "witness":
        return sum(SHOTS["witness_cal"] if nm.startswith("cal") else SHOTS["witness"] for nm in JOB_W)
    return sum(SHOTS["cal"] if nm.startswith("cal") else SHOTS["physics"] for nm in JOB_P)


def quick_seconds(job):
    """IBM's quick estimate of a job's QPU time, 2 s + 0.35 ms per execution (DECISIONS.md item 9)."""
    return 2.0 + 0.00035 * executions(job)


def ansatz_layer_dagger(qc, n, th, par_first=0):
    """Exact inverse of circuits_v2.ansatz_layer: undo the last sublayer first, angles negated
    (the terms inside one sublayer commute, so negating the angles inverts it exactly)."""
    neg = (-th[0], -th[1])
    _ansatz_sublayer(qc, n, 1 - par_first, neg)
    _ansatz_sublayer(qc, n, par_first, neg)


def build_physics_pp(n, th, flipped, n_steps, measure=True):
    qc = QuantumCircuit(n, n if measure else 0,
                        name=f"pp_f{''.join(map(str, flipped)) or 'vac'}_n{n_steps}")
    for l in flipped:
        qc.x(l)
    ansatz_layer(qc, n, th, par_first=0)
    trotter_steps(qc, n, n_steps, DT, G, M, kin_par=1)
    ansatz_layer_dagger(qc, n, th, par_first=0)
    if measure:
        qc.measure(range(n), range(n))
    return qc


def signed_trotter_steps(qc, n, signs, kin_par=1):
    """Second-order steps U(s_i * dt) for s_i in signs, with the same exact half-step merging
    as circuits_v2.trotter_steps: A(s_0 h) [B D B A((s_i + s_i+1) h)] ... B D B A(s_last h).
    With all signs +1 this is gate-for-gate trotter_steps. At a -1 -> +1 junction the merged
    layer is A(0): the same CX skeleton with zero angles (an identity), so a backward/forward
    reference circuit has exactly the physics circuit's two-qubit structure and depth."""
    from circuits_v2 import kin_sublayer, diag_layer
    A, B = kin_par, 1 - kin_par
    h = DT / 2.0
    kin_sublayer(qc, n, A, signs[0] * h)
    for i, s in enumerate(signs):
        kin_sublayer(qc, n, B, s * h)
        diag_layer(qc, n, s * DT, G, M)
        kin_sublayer(qc, n, B, s * h)
        nxt = signs[i + 1] if i + 1 < len(signs) else 0
        kin_sublayer(qc, n, A, (s + nxt) * h if i + 1 < len(signs) else s * h)


def build_reference_pp(n, th, flipped, n_steps, measure=True):
    """Paper-style mitigation circuit: n/2 steps with -dt, then n/2 steps with +dt. For the
    symmetric second-order formula U(-dt) = U(dt)^-1, so the noiseless output is X_S|0>;
    the two-qubit structure and depth equal the physics circuit's (checks/candidate_check.py)."""
    assert n_steps % 2 == 0
    qc = QuantumCircuit(n, n if measure else 0,
                        name=f"ref_f{''.join(map(str, flipped)) or 'vac'}_n{n_steps}")
    for l in flipped:
        qc.x(l)
    ansatz_layer(qc, n, th, par_first=0)
    signed_trotter_steps(qc, n, [-1] * (n_steps // 2) + [1] * (n_steps // 2), kin_par=1)
    ansatz_layer_dagger(qc, n, th, par_first=0)
    if measure:
        qc.measure(range(n), range(n))
    return qc


def build_all(th):
    circs = {}
    circs.update(witness_circuits(N))
    circs.update(readout_cal_circuits(N))
    for n in STEPS:
        circs[f"P_str_n{n}"] = build_physics_pp(N, th, FLIP, n)
        circs[f"P_vac_n{n}"] = build_physics_pp(N, th, (), n)
        circs[f"P_ref_str_n{n}"] = build_reference_pp(N, th, FLIP, n)
        circs[f"P_ref_vac_n{n}"] = build_reference_pp(N, th, (), n)
    return circs


def exact_reference(th):
    eng = Engine(N, G, M, ansatz_par=0, kin_par=1)
    th = np.array(th)
    out = {"meta": dict(N=N, g=G, m=M, dt=DT, flip=list(FLIP), steps=list(STEPS), theta=list(th),
                        protocol="X_S, U(theta), n Trotter steps (Eq. 11), U_dag(theta), measure",
                        paper="PRD 111, 054501 / arXiv:2411.05915v2",
                        status="round 1b; pre-registration preregistration/PREREGISTRATION_round1b.md, whose status "
                               "line says whether it is adopted")}
    ps = eng.apply_ansatz(eng.basis_state(FLIP), th)
    pv = eng.apply_ansatz(eng.basis_state(()), th)
    done = 0
    rows = {}
    for n in STEPS:
        for _ in range(n - done):
            ps = eng.trotter_step(ps, DT)
            pv = eng.trotter_step(pv, DT)
        done = n
        us = eng.apply_ansatz(ps.copy(), th, dagger=True)
        uv = eng.apply_ansatz(pv.copy(), th, dagger=True)
        cs, cv = eng.charge_profile(us), eng.charge_profile(uv)
        rows[str(n)] = dict(string=list(np.round(cs, 6)), vacuum=list(np.round(cv, 6)),
                            subtracted=list(np.round(cs - cv, 6)),
                            meson_number=round(float((cs - cv).sum() / 2), 6))
    out["arm_P"] = rows
    out["reference_circuits_ideal"] = dict(string_bits=[int(l in FLIP) for l in range(N)],
                                          vacuum_bits=[0] * N)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "candidates" / "round1b" / "bundle"))
    ap.add_argument("--theta-from", default=None,
                    help="paper_compare.json: use its recomputed SC2-VQE optimum at L = 6")
    a = ap.parse_args(argv)
    th = THETA_PAPER_L6
    src = "SC2-VQE optimum of Eq. (7) at L = 6, recomputed (checks/paper_compare.py), fixed to 10 decimals"
    if a.theta_from:
        pc = json.loads(Path(a.theta_from).read_text())
        th = tuple(pc["sc2vqe"]["6"]["best"]["theta"])
        src = f"SC2-VQE optimum recomputed from Eq. (7) ({a.theta_from})"
    out = Path(a.out)
    default_out = (HERE.parent / "candidates" / "round1b" / "bundle").resolve()
    if a.theta_from and out.resolve() == default_out:
        print("refused: --theta-from writes circuits the runner will not submit; give them another --out than "
              "candidates/round1b/bundle")
        return 2
    (out / "README_RUN.md").unlink(missing_ok=True)      # written again below only for the pinned circuits
    (out / "qasm").mkdir(parents=True, exist_ok=True)
    circs = build_all(th)
    for name, qc in circs.items():
        (out / "qasm" / f"{name}.qasm").write_text(qasm3_dumps(qc))
    ref = exact_reference(th)
    ref["meta"]["theta_source"] = src
    (out / "reference.json").write_text(json.dumps(ref, indent=1))
    (out / "inventory.json").write_text(json.dumps(dict(job_W=JOB_W, job_P=JOB_P, shots=SHOTS,
                                                        status="round 1b; pre-registration "
                                                               "preregistration/PREREGISTRATION_round1b.md"), indent=1))
    written = {nm: hashlib.sha256((out / "qasm" / f"{nm}.qasm").read_bytes()).hexdigest() for nm in JOB_P}
    bad = sorted(nm for nm in JOB_P if written[nm] != QASM_SHA256[nm])
    print(f"candidate round-1b bundle written to {out}: {len(circs)} circuits, theta={th} ({src})")
    if a.theta_from:
        print("  not the pinned circuits (--theta-from): the runner will not submit them; no checklist written")
        return 0
    if bad:
        import qiskit
        print(f"  {len(bad)} job circuits differ from QASM_SHA256 ({', '.join(bad[:3])}...) under qiskit "
              f"{qiskit.__version__} (pins: {QASM_SHA256_QISKIT}); no checklist written")
        return 1
    (out / "README_RUN.md").write_text(checklist())
    print(f"  the 26 job circuits match their pins (circuits_sha256 {circuits_sha256()}); checklist README_RUN.md written")
    return 0


def checklist():
    """README_RUN.md of the round-1b bundle: the hardware run, step by step, with this file's numbers."""
    xw, xp = executions("witness"), executions("physics")
    d_max = 20 + 16 * STEPS[-1]
    return f"""# Round 1b on IBM hardware: checklist

Written by code/paper_protocol.py; run.sh writes it again, so change that file, not this one.
Run every command from the repository root, in your own terminal. Each submission prints what it
is about to spend and waits for you to type yes; nothing here runs on IBM without that.
bundle/README_RUN.md, step 0, explains the account, the checks the runner makes before the
prompt, and what to do after an interrupted submission; all of it applies here.

  - Circuits: the witness job is round 1's (15 circuits). The round 1b job has the 26 circuits of
    inventory.json, job_P: string, vacuum and their reference circuits at n = {", ".join(map(str, STEPS))}
    Trotter steps (t = {STEPS[0] * DT:g} to {STEPS[-1] * DT:g}), with cal_0 and cal_1. They are pinned by
    sha256 in code/paper_protocol.py; the hash of their listing (circuits_sha256) is
    {circuits_sha256()}.
  - Angles: theta = ({THETA_PAPER_L6[0]}, {THETA_PAPER_L6[1]}), the paper's SC2-VQE optimum at 12
    sites.
  - Shots: in the witness job, {SHOTS["witness"]} for all_zeros and walk_k and {SHOTS["witness_cal"]} for cal_0 and
    cal_1; in the round 1b job, {SHOTS["physics"]} for each of its 24 circuits and {SHOTS["cal"]} for its cal_0 and
    cal_1. That is {xw:,} executions in the witness job and {xp:,} in the round 1b job.
  - QPU time by IBM's quick formula (2 s + 0.35 ms per execution, per job): about {quick_seconds("witness"):.0f} s and
    {quick_seconds("physics"):.0f} s. IBM states it for jobs without twirling and dynamical decoupling, which the
    runner enables, so compare it with the witness job's recorded usage. The Open Plan allows
    10 minutes per rolling 28-day window (DECISIONS.md items 9 and 26).

PY below is the venv's interpreter; set it in every new terminal:

    PY=.venv/bin/python
    WD=hardware_run/round1b

WD is this attempt's folder, below hardware_run/: the runner refuses a real round-1b job anywhere
else. A new attempt gets a new one (hardware_run/round1b_2, ...).

## 0. Before any data
- [ ] Read preregistration/PREREGISTRATION_round1b.md and DECISIONS.md items 25 to 28. Any change
      to the pre-registration other than its status line and the backend's name needs
      ./run.sh --with-asis-noise again before you adopt, since ./verify.sh compares the file with
      the copy the run checked; a change of the rule or the shots needs the code changed first.
- [ ] Before you adopt, check on quantum.cloud.ibm.com that your Open-plan instance can use the
      backend the parameter block names (ibm_marrakesh as drafted; REPORT.md open question 5): a
      change after adoption is a deviation.
- [ ] Adopt the pre-registration. On its third line, replace `Status: DRAFT` with
      `Status: ADOPTED <YYYY-MM-DD> by <your name>`, with today's date (on this computer or in UTC)
      and a name without < or >. If you use another backend, change the backend line of its
      parameter block too, and use that backend wherever this checklist names ibm_marrakesh.
      Then commit it:

          git add preregistration/PREREGISTRATION_round1b.md
          git commit -m "Adopt the round 1b pre-registration"
          git status

      git status must then show no changed file. submit-round1b refuses a real submission until
      the file says ADOPTED on its third line, is committed in this repository exactly as it is,
      names the backend you use, and carries this runner's parameters and circuits hash; until every
      module code/*.py, the exact reference and the paper's tables are committed unchanged; until
      the software is the pinned one (run from .venv); and in any folder but hardware_run/ or one
      below it. The job record keeps the file's sha256 and commit, and the hashes of the code.
- [ ] Keep ./verify.sh passing: run ./checksums.sh and commit CHECKSUMS.sha256 on its own.
- [ ] Check the gate before any QPU time is used (it submits nothing and contacts nothing):

          $PY -I code/run_on_ibm.py check-round1b --backend ibm_marrakesh --workdir $WD

      Use the backend the pre-registration names. It must print READY; otherwise it lists what
      would stop the submission, a folder outside hardware_run/ included.
- [ ] Optional: deposit the adopted file somewhere public (Zenodo, OSF) before submitting, for a
      timestamp that does not depend on this computer.

## 1. Account (once)
- [ ] `$PY -I code/run_on_ibm.py save-account --workdir $WD`
      Type the API key at the hidden prompt, then the CRN of your Open-plan instance.

## 2. Ring (no QPU time)
- [ ] `$PY -I code/run_on_ibm.py rings --backend ibm_marrakesh --workdir $WD`
      Use the backend that the pre-registration names. It prints each ring's worst readout error:
      the first ring's must be below 0.05. Keep the ring it chooses; a ring chosen by hand
      (--ring) is a deviation from the pre-registration, and the analysis labels it so.
- [ ] `$PY -I code/run_on_ibm.py export-isa --job round1b --workdir $WD`
      No QPU time: it first runs submit-round1b's gate again, now with this folder and the backend
      rings used, which must be the one the pre-registration names. Then it transpiles the round-1b
      job for this ring, and refuses if a circuit differs from its pin or has another two-qubit
      depth or count than expected. All of this comes before the witness job uses any QPU time.

## 3. Witness job
- [ ] `$PY -I code/run_on_ibm.py submit-witness --workdir $WD`
      Before typing yes, check: the backend the pre-registration names, which step 2 used, and
      the ring of step 2; pinned = active = backend instance; plan Open; 15 circuits, {xw} shots.
      If the plan reads unknown, check on
      quantum.cloud.ibm.com that the instance is the Open Plan, and run the command again with
      --allow-unverified-plan.
- [ ] `$PY -I code/run_on_ibm.py fetch --job witness --workdir $WD`
      It waits for the job (on the Open Plan, possibly hours) and records its usage. If it stops
      with NOT FETCHED, nothing was recorded: run it again.
- [ ] `$PY -I code/run_on_ibm.py validate --workdir $WD`
      It must print WITNESS PASS. If it prints FAIL, stop: keep the folder, and do not submit
      round 1b.

## 4. Round 1b job
- [ ] `$PY -I code/run_on_ibm.py submit-round1b --workdir $WD`
      Check: 26 circuits, {xp} shots, max 2Q depth {d_max}, the same backend and ring.
- [ ] `$PY -I code/run_on_ibm.py fetch --job round1b --workdir $WD`
- [ ] `$PY -I code/run_on_ibm.py analyze-round1b --workdir $WD`
      It prints the verdict and writes results_round1b.json. The verdict is the pre-registered
      one only if the pre-registration was adopted when the job was submitted, neither it, the
      runner's parameters nor the analysis code has changed since, the ring is the one rings
      chose, and no round-1b job sent before it is left that is not recorded as ended without
      results. results_round1b.json says which (changed_since_submission, deviations), and names
      the commit to check out if something changed.

## If something goes wrong
  - A submission stopped by an error or Ctrl-C after you typed yes may still have reached IBM.
    The runner then refuses that job and says where to look; afterwards run
    `$PY -I code/run_on_ibm.py resolve-pending --job round1b --id <the job's id> --workdir $WD`
    (or `--none` if your job list shows no such job). If fetch then refuses the results as not
    this job's, the id was wrong: run resolve-pending again with the right one. The same holds for
    --job witness.
  - fetch records a job only once IBM reads it as ended. If it stops with NOT FETCHED (the
    connection dropped, or the job has not run yet), nothing is recorded: run it again. A job that
    IBM reads as failed or cancelled is recorded as ended without results. A new attempt then goes
    in a new folder below hardware_run/: run save-account there (or pass --instance "crn:..." with
    its first command), then go on from step 2 and let rings choose the ring. Only the first
    round-1b job sent can count as the pre-registered one: analyze-round1b labels a round-1b job a
    deviation if another one sent before it, under any pre-registration, is not recorded as ended
    without results. So before a new attempt, run fetch in the old folder until it has recorded
    the job as ended.
  - A recorded usage of 0 may mean that IBM has not finished counting: fetch again later.

## Keep
$WD holds the evidence: session.json (each job's id, ring, backend, instance, the sha256 of every
ISA circuit sent, and for round 1b the pre-registration's sha256 and commit), witness_counts.json,
witness_report.json, manifest_verified.json, round1b_counts.json, results_round1b.json, and
isa_qasm_witness/ and isa_qasm_round1b/. session.json names your instance's CRN; decide whether to
publish it (DECISIONS.md item 13). Hash and commit the folder as in bundle/README_RUN.md, step 4.
Do that, with results_round1b.json, before you edit the pre-registration for another attempt: an
analysis after the edit labels this job NOT as pre-registered too, and analysing it again needs the
commit its job record names. Nothing here pushes or uploads anything.

## Offline rehearsals (no account needed)
    $PY -I code/run_on_ibm.py all-round1b --synthetic --workdir runs/synthetic_round1b
    $PY -I code/run_on_ibm.py all-round1b --fake FakeMarrakesh --workdir runs/fake_round1b
The second runs the real submission path on the FakeMarrakesh calibration snapshot, witness job
included (density matrix, local mode, about an hour on 8 cores). Local mode ignores twirling and
dynamical decoupling. Neither needs the pre-registration adopted; their results say they are
rehearsals, and do not depend on what hardware_run/ holds.
"""


if __name__ == "__main__":
    sys.exit(main())
