"""
make_bundle_armN.py -- generate the round-2 (Arm N) bundle: the kinetic term's P1 hopping channel
(P1 X P1, coupling 1/(2 sqrt2)) scaled by (1 - alpha), for alpha = 0, 0.25, 0.5, 0.75, 1.

Produces bundle_armN/ :
  qasm/*.qasm               OpenQASM 3 export of the 30 circuits (inspectable)
  reference_armN.json       exact simulation of those circuits (Trotterized, dt = 0.5)
  inventory_armN.json       job_N, shots, alphas, steps
  PREREGISTRATION_armN.md   claims + pass criteria, as received
  README_armN.md            how to run Arm N with this working copy's runner

Circuit inventory (12 qubits, g=2, m=1, dt=0.5, string={6,7,8}):
  physics : a{000,025,050,075,100}_{str,vac}_n{2,4,6}   (t = 1, 2, 3; 30 x 8000 shots)
alpha changes kinetic Rz angles only: gate counts, 2Q depth and scheduling equal round 1's physics
circuits at the same n, and the a000 circuits are byte-identical to round 1's A_{str,vac}_n{2,4,6}.

Corrections to the bundle as received (REPORT_armN.md has the evidence):
  * theta = (0.116298, 0.248276) is round 1's arm A, the least-squares fit of the no-U-dagger
    simulation to the paper's tables, not the paper's basin (that is round 1's arm B).
  * The prediction table in PREREGISTRATION_armN.md (interior 0.591 -> 0.025 at t = 3) is
    continuous-time evolution exp(-i H(alpha) t). The circuits are Trotterized: a perfect device
    gives reference_armN.json, 0.642, 0.485, 0.303, 0.140, 0.028.
  * alpha enters only the Trotter P1 X P1 angle; the state preparation is unchanged. The alpha = 1
    interior (0.028 at t = 3) is the string circuit's interior charge, from the ansatz's P1 Y P1
    rotation, minus the vacuum reference's.

Usage (refined 2026-11-05): python -I code/make_bundle_armN.py [--out DIR]   (default <repo>/bundle_armN)
The circuits, inventory_armN.json and PREREGISTRATION_armN.md are byte-identical to the bundle as
received, and reference_armN.json equals it to rounding; README_armN.md is rewritten (CHANGES.md).
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:          # sibling imports also work under `python -I`
    sys.path.insert(0, str(HERE))

from qiskit.qasm3 import dumps as qasm3_dumps  # noqa: E402

from fast_engine import Engine  # noqa: E402
from circuits_v2 import build_physics  # noqa: E402

N, G, M, DT = 12, 2.0, 1.0, 0.5
FLIP = (6, 7, 8)
STEPS = (2, 4, 6)                      # t = 1, 2, 3
ALPHAS = (0.0, 0.25, 0.5, 0.75, 1.0)
THETA = (0.116298, 0.248276)           # round 1's arm A (labelled "paper basin" as received)
SHOTS = 8000

# sha256 of each qasm/<name>.qasm as received. The runner submits an Arm N circuit only if its
# OpenQASM 3 export still has these bytes, i.e. it is the circuit PREREGISTRATION_armN.md was written for.
# The bytes are those of qiskit 2.6.1's exporter (env/requirements.lock.txt); another version may write
# the same circuit differently.
QASM_SHA256_QISKIT = "2.6.1"
QASM_SHA256 = {
    "a000_str_n2": "ec2e95e8daddab003b02bf456128c0cb722024a1ed30e1eb9190748fb833c8ca",
    "a000_str_n4": "db6d44ba2a402e0a25285a85c451603ff842e82a94859229bccdf40aa3a03574",
    "a000_str_n6": "f7e997d7a54eecba72ea90da6f638252a81b230d0c463d7934492031a499ceda",
    "a000_vac_n2": "2f5f0a9075bdad681f1b2a6eb5a3cd6a99955eae704695934c6e829d45c01f08",
    "a000_vac_n4": "7bfb19c1500fe783ccc73e89707449608ee76055057b68fcf9b9452bf97ef501",
    "a000_vac_n6": "5162b437fe30f69564d07f5388ad392e2d33846ba4102a0ccb5e251a375bc393",
    "a025_str_n2": "521a1cd79b3a7c0c3b4b4e66f8882cf4d2c33aff470c3edd79ab1f058d959fa8",
    "a025_str_n4": "ac35de96c87d9f71adcd949d8a6aecf287b4fd41a900373ad3f836d51751eeba",
    "a025_str_n6": "3e2b6769b69b0ee0f1612e557233b7848ece0b7cd375aea1a23294869483ed7c",
    "a025_vac_n2": "61dcb201e617e6eb75d5b90f86604e559423a7fde1bef664f0578335fd0f351b",
    "a025_vac_n4": "250816be3c43e1260ace95e245bc666a7058e1f0d32ea5dff375a8cdb4ff6806",
    "a025_vac_n6": "93bce3112233f8b28311c8530858a4f23c4fa2247627287937d6aaa1fe229c24",
    "a050_str_n2": "4a6b489501cff3fdcbe2c750aa99844cfbf541906bfe75475ae3de2690abfebd",
    "a050_str_n4": "38ca06f4a0061b754eb84f3f7f3612dc9484249eb94d8f98b5983bd20ed1d203",
    "a050_str_n6": "558b9e85993502961adb34ae12a7460745808aea52c17d7730ddea29d24fcbe3",
    "a050_vac_n2": "7e90fe359f46753e41cbdd99ad17be003961c917d4c860bf8f54c7b9ac101a13",
    "a050_vac_n4": "dc962e3982c943f26a226d795942bf9852ef85e9a4b11f2aef91a9e0e69d56f3",
    "a050_vac_n6": "00cd600dc9ad5a0be494180eb755ede0fb2d942f34f17fbdaf6257c029f75927",
    "a075_str_n2": "2549523b48149c19ac5debe1f98e03cd77a3a8e100d2515b7eb7606f0c951bdc",
    "a075_str_n4": "7edb6422a30fe87d7ed34d247144ae805ae57c34b01c623a93aaadd85a19b47a",
    "a075_str_n6": "842e3b83dee85472abbe82b280e8727c349044c43c39be05179c7627a92c31a9",
    "a075_vac_n2": "14a64ca148f0301ba8cf0855aad704d18579f60dcf55b69d083d4f8c1b315219",
    "a075_vac_n4": "bbe7f83ab606e113dd1128f1cc26eb236850cd1906f6ee569dd5afde91b961df",
    "a075_vac_n6": "68711864e7f96287e25dfedc11677c60644236820b25ab44126dbfce2272ec4b",
    "a100_str_n2": "ce16b85037a78825d7a761da195e4b226aca181c798599910ff8010712dd525b",
    "a100_str_n4": "5ce4257902507e2f0fbd9248b18c7e636666ba9ca81605675262975601438ba4",
    "a100_str_n6": "f6c7d406d1bb97a47282ef4f9d33a28bb2d2422d7f4645cc4cf65326939381d9",
    "a100_vac_n2": "2cff192160daff487bba7d733ed9a3a53c063dba5f9dba8e114d4d4606b79fae",
    "a100_vac_n4": "1e5484e2b3875f2f4bb937c030aefa43ea3a582475b9ff47c7ca635198362b75",
    "a100_vac_n6": "15e01b9aa3eb18ebb5c68f377d48b8625421e10ccf452ace6d64467ac6c7a11c",
}

# PREREGISTRATION_armN.md's table: interior mean(D6, D7) at t = 3. These are continuous-time values;
# the circuits give reference_armN.json's prediction.interior_vs_alpha_t3.
PREREG_TABLE_T3 = {"a000": 0.591, "a025": 0.450, "a050": 0.284, "a075": 0.131, "a100": 0.025}


def aid(alpha):
    return f"a{int(round(alpha*100)):03d}"


def build_all():
    circs = {}
    th = np.array(THETA)
    for alpha in ALPHAS:
        for n in STEPS:
            circs[f"{aid(alpha)}_str_n{n}"] = build_physics(
                N, th, FLIP, n, DT, G, M, alpha=alpha)
            circs[f"{aid(alpha)}_vac_n{n}"] = build_physics(
                N, th, (), n, DT, G, M, alpha=alpha)
    return circs


JOB_N = [f"{aid(a)}_{s}_n{n}" for a in ALPHAS for s in ("str", "vac")
         for n in STEPS]


def exact_reference():
    th = np.array(THETA)
    ref = {"meta": dict(N=N, g=G, m=M, dt=DT, flip=list(FLIP),
                        steps=list(STEPS), alphas=list(ALPHAS), theta=THETA,
                        conventions=dict(ansatz_par=0, kin_par=1),
                        channel="P1 hopping (1/2sqrt2) scaled by (1-alpha)",
                        source="NullopMathGuide guide0 Def2.1 / guide1 Def2.1")}
    for alpha in ALPHAS:
        eng = Engine(N, G, M, ansatz_par=0, kin_par=1)
        eng.alpha = alpha
        ps = eng.apply_ansatz(eng.basis_state(FLIP), th)
        pv = eng.apply_ansatz(eng.basis_state(()), th)
        d, done = {}, 0
        for n in STEPS:
            for _ in range(n - done):
                ps = eng.trotter_step(ps, DT)
                pv = eng.trotter_step(pv, DT)
            done = n
            cs, cv = eng.charge_profile(ps), eng.charge_profile(pv)
            sub = cs - cv
            d[str(n)] = dict(subtracted=list(np.round(sub, 6)),
                             interior=float(np.mean([sub[6], sub[7]])),
                             boundary=float(np.mean([sub[5], sub[8]])))
        ref[aid(alpha)] = d
    # headline prediction table
    ref["prediction"] = {
        "interior_vs_alpha_t3": {aid(a): ref[aid(a)]["6"]["interior"]
                                 for a in ALPHAS},
        "boundary_vs_alpha_t3": {aid(a): ref[aid(a)]["6"]["boundary"]
                                 for a in ALPHAS},
        "claim": "interior monotone-suppressed to near zero; boundary pinned",
    }
    return ref


PREREG = """# Pre-registration -- Round 2 (Arm N: MNF nullification sweep)

Written and verified classically BEFORE any hardware run. Builds on the
round-1 reproduction; submit on the SAME ring after the round-1 witness
passes (circuits are depth- and structure-identical to round 1, verified).

## Hypothesis (MNF, formalized)
The kinetic Hamiltonian's P1 hopping channel (coupling 1/2sqrt2) is the
sole interior string-fission mechanism. The nullification operator N
(NullopMathGuide guide 0, Def 2.1: Hermitian idempotent projector) applied
to the control-pair |1><1| subspace removes it; the alpha-parameterized
operator (guide 1, Def 2.1) scales it by (1-alpha). N + R = id, R = P1
channel carries hadronization.

## Pre-registered prediction (from the exact engine, in reference.json)
Interior charge signal D = mean(D_6, D_7), string vs vacuum, theta = paper
basin, at t=3:
  alpha=0.00 -> +0.591   (full physics)
  alpha=0.25 -> +0.450
  alpha=0.50 -> +0.284
  alpha=0.75 -> +0.131
  alpha=1.00 -> +0.025   (hard nullification, 96% suppressed)
Boundary D = mean(D_5, D_8) stays ~0.95-0.97 for ALL alpha.

## Primary test
1. Monotonicity: readout-corrected interior D(alpha) decreases monotonically
   in alpha at t=3 (and t=2), each point within 3 sigma of its own exact
   reference (bootstrap errors, 200 resamples, same pipeline as round 1).
2. Selectivity (the discriminating control): boundary D stays pinned while
   interior collapses. A flat depolarizing channel suppresses BOTH equally;
   the interior-only collapse with pinned boundaries is the physics
   signature noise cannot mimic. Report the ratio
   (interior drop)/(boundary drop) -- predicted >> 1.
3. Effect size: interior drop alpha=0 -> alpha=1 predicted 0.57, vs ~0.01
   noise floor at 8000 shots -> target ~50 sigma separation.

## Pass criteria
- PASS if interior D(alpha) is monotone decreasing within errors AND the
  alpha=1 interior is consistent with 0 (|D| < 3 sigma) AND boundary D at
  alpha=1 remains > 0.7. Partial/ambiguous otherwise; report, don't claim.
- Depth/CX identical across alpha is pre-verified, so a positive result
  CANNOT be a depth artifact.

## Out of scope for round 2
Any absolute mass/GeV number; the 2025 bitstring-era "1.5-2.5 GeV" claim
is NOT imported. This measures a dimensionless suppression curve only.
alpha extrapolation to 100+ qubits (round 3). Nothing here depends on the
retired mean-bitstring extraction.

## Budget
30 circuits x 8000 shots ~ 1.5 min QPU, same ring/witness as round 1.
"""

README = """# Arm N (round 2) -- how to run it with this working copy

Read REPORT_armN.md and the Arm N items of DECISIONS.md first. In short:
  - theta = (0.116298, 0.248276) is round 1's arm A, not the paper's
    basin, and Arm N measures without U-dagger, as round 1 does.
  - The prediction table in PREREGISTRATION_armN.md (0.591 ... 0.025) is
    continuous-time evolution. The circuits are Trotterized (dt = 0.5): a
    perfect device gives reference_armN.json, 0.642 ... 0.028 at t = 3.
  - As written, the pass rule fails on a perfect device: at 8000 shots
    the alpha = 1 interior (0.028) is 9.4 to 10.9 sigma from 0 with errors
    that keep the D6/D7 correlation (12.7 to 13.8 with the pre-registered
    ones). It can pass only a device that misses that value.
    PREREGISTRATION_armN_AMENDMENT_1.md is a draft correction. It counts
    only if you adopt it before any Arm N data exist.
  - H(alpha) is fixed in the circuits and computed exactly here, so no
    hardware result bears on the MNF hypothesis. A run measures how
    faithfully the device executes these circuits.

## Prerequisite
A witness job, round 1's or a new attempt's, has passed validate in the same
--workdir (manifest_verified.json is there). Arm N runs on that ring and
backend and is readout-corrected with that job's cal_0 and cal_1, so submit
it soon after the witness job; results_armN.json records how long after.
README_RUN.md step 0 applies unchanged: the pinned CRN, the Open-plan check
and the yes typed at a terminal guard this job too.

## Run
    PY=.venv/bin/python
    $PY -I code/run_on_ibm.py submit-armN
    $PY -I code/run_on_ibm.py fetch --job armN
    $PY -I code/run_on_ibm.py analyze-armN
submit-armN refuses where submit-physics does (no verified manifest, a
witness job from another ring or backend, a manifest that is not from this
session's own witness job). It also refuses a second Arm N job once
session.json records one, and any circuit whose OpenQASM 3 export differs
from the bundle as received. If it stops with an error or Ctrl-C after you
typed yes, the job may still have reached IBM: it then refuses to submit
again until you have looked in your account's job list, and its message
says how (resolve-pending --job armN --id <the job's id>, or --none).
Run one runner command at a time in the --workdir. If IBM ends the Arm N
job without results, fetch records that; a new attempt goes in a new
--workdir, which first needs rings with the recorded --backend and --ring,
then submit-witness, fetch --job witness and validate. If fetch stops with
NOT FETCHED (the connection dropped, or the job has not run yet), nothing
was recorded: run it again.

analyze-armN writes results_armN.json: the pre-registered verdicts,
evaluated as written; armN.py's own rule, without the ODR-lite it applies
when physics_counts.json is in the folder; the selectivity ratio and its
inverse with bootstrap intervals; the age of the readout calibration; and
the statistics of the draft amendment. It never applies ODR-lite.

QPU time by IBM's quick formula (README_RUN.md, step 3): about 86 s for
the 30 circuits x 8000 shots, after the witness job's 17 s.

## Offline rehearsals (no account needed)
    $PY -I code/run_on_ibm.py all-armN --synthetic --workdir runs/synthetic_armN
    $PY -I code/run_on_ibm.py all-armN --fake FakeMarrakesh --workdir runs/fake_armN
The second runs the real submission path on the FakeMarrakesh calibration
snapshot (density matrix, local mode), witness job included.

## Keep
In the --workdir: session.json (job_armN with its id, ring, backend,
instance and the sha256 of each ISA file sent), armN_counts.json,
results_armN.json and isa_qasm_armN/, with the witness files the analysis
reads (witness_counts.json, manifest_verified.json). Hash and commit them
as in README_RUN.md step 4.
"""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "bundle_armN"))
    out = Path(ap.parse_args(argv).out)
    (out / "qasm").mkdir(parents=True, exist_ok=True)
    circs = build_all()
    for name, qc in circs.items():
        with open(out / "qasm" / f"{name}.qasm", "w") as f:
            f.write(qasm3_dumps(qc))
    with open(out / "reference_armN.json", "w") as f:
        json.dump(exact_reference(), f, indent=1)
    with open(out / "inventory_armN.json", "w") as f:
        json.dump(dict(job_N=JOB_N, shots=SHOTS, alphas=list(ALPHAS), steps=list(STEPS)), f, indent=1)
    with open(out / "PREREGISTRATION_armN.md", "w") as f:
        f.write(PREREG)
    with open(out / "README_armN.md", "w") as f:
        f.write(README)
    print(f"Arm N bundle written to {out}: {len(circs)} circuits, job_N={len(JOB_N)}")


if __name__ == "__main__":
    main()
