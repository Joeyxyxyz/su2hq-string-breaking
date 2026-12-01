"""Does the round-1b analysis produce a D_6 - D_7 asymmetry from the circuits alone?

Simulates the ISA circuits that were sent (read from the evidence folder, never written) on a
noise model that is the same on every qubit and every coupler, so that any reflection asymmetry
after ODR comes from the circuits' gate order, not from site-dependent noise. Exact density-matrix
probabilities, no shots, no readout error. Optionally one qubit (by link) gets extra noise.

Usage: python3 -I uniform_noise.py <evidence folder> <reference.json> <steps,...> <p2> <p1> [bad_link bad_factor] [T1us T2us]
"""
import json
import math
import re
import sys
import time

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, thermal_relaxation_error

EV, REF = sys.argv[1], sys.argv[2]
STEPS = [int(s) for s in sys.argv[3].split(",")]
P2, P1 = float(sys.argv[4]), float(sys.argv[5])
BAD = int(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6] != "-" else None
BADF = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
T1 = float(sys.argv[8]) if len(sys.argv) > 8 else None
T2 = float(sys.argv[9]) if len(sys.argv) > 9 else None
N = 12
RING = [105, 106, 107, 108, 109, 118, 129, 128, 127, 126, 125, 117]
LINK = {q: l for l, q in enumerate(RING)}
ref = json.load(open(REF))
SAFE = re.compile(r"^[0-9eE.+\-*/() pi]+$")


def angle(s):
    if not SAFE.match(s):
        raise ValueError(s)
    return float(eval(s, {"__builtins__": {}}, {"pi": math.pi}))


def load(name):
    qc = QuantumCircuit(N)
    for line in open(f"{EV}/isa_qasm_round1b/{name}.qasm"):
        line = line.strip()
        if not line or line.startswith(("OPENQASM", "include", "bit[")):
            continue
        m = re.match(r"^c\[(\d+)\] = measure \$(\d+);$", line)
        if m:
            assert int(m.group(1)) == LINK[int(m.group(2))], line      # clbit l measures link l
            continue
        m = re.match(r"^(sx|x) \$(\d+);$", line)
        if m:
            getattr(qc, m.group(1))(LINK[int(m.group(2))])
            continue
        m = re.match(r"^rz\((.+)\) \$(\d+);$", line)
        if m:
            qc.rz(angle(m.group(1)), LINK[int(m.group(2))])
            continue
        m = re.match(r"^cz \$(\d+), \$(\d+);$", line)
        if m:
            qc.cz(LINK[int(m.group(1))], LINK[int(m.group(2))])
            continue
        raise ValueError(f"unparsed: {line}")
    qc.save_probabilities()
    return qc


def noise_model():
    nm = NoiseModel(basis_gates=["sx", "x", "rz", "cz"])
    if P2 > 0 or BAD is not None:
        for a in range(N):
            b = (a + 1) % N
            p = P2 * (BADF if BAD in (a, b) else 1.0)
            e = depolarizing_error(p, 2)
            if T1:
                tr = thermal_relaxation_error(T1 * 1e3, T2 * 1e3, 68.0)    # ns; 68 ns CZ
                e = e.compose(tr.tensor(tr))
            nm.add_quantum_error(e, ["cz"], [a, b])
            nm.add_quantum_error(e, ["cz"], [b, a])
    if P1 > 0:
        for q in range(N):
            nm.add_quantum_error(depolarizing_error(P1 * (BADF if BAD == q else 1.0), 1), ["sx", "x"], [q])
    return nm


sim = AerSimulator(method="density_matrix", noise_model=noise_model() if (P2 > 0 or P1 > 0) else None,
                   max_parallel_threads=8, fusion_enable=True, fusion_threshold=1)
idx = np.arange(2 ** N)
bitsof = np.array([(idx >> l) & 1 for l in range(N)])          # Aer: bit l of the index is qubit l


def C_of(p):
    return np.array([p[bitsof[x] != bitsof[(x + 1) % N]].sum() for x in range(N)])


FLIP = (6, 7, 8)
bits = [int(l in FLIP) for l in range(N)]
ZZID = {"str": np.array([1.0 - 2.0 * (bits[x] != bits[(x + 1) % N]) for x in range(N)]), "vac": np.ones(N)}
out = {}
for n in STEPS:
    t0 = time.time()
    C = {}
    for k in ("str", "vac", "ref_str", "ref_vac"):
        qc = load(f"P_{k}_n{n}")
        p = np.asarray(sim.run(qc).result().data(0)["probabilities"])
        C[k] = C_of(p)
    keep = {k: (1 - 2 * C[f"ref_{k}"]) / ZZID[k] for k in ("str", "vac")}
    phys = {k: (1 - (1 - 2 * C[k]) / keep[k]) / 2 for k in ("str", "vac")}
    D, raw = phys["str"] - phys["vac"], C["str"] - C["vac"]
    exact = np.array(ref["arm_P"][str(n)]["subtracted"])
    dev = D - exact
    print(f"n={n} t={n / 2:.0f} ({time.time() - t0:.0f} s) p2={P2} p1={P1} bad={BAD}x{BADF} T1/T2={T1}/{T2}")
    print(f"  raw D x5..8 {np.round(raw[5:9], 4)}  raw/exact {np.round(raw[5:9] / exact[5:9], 4)}")
    print(f"  keep_str x4..9 {np.round(keep['str'][4:10], 4)}  keep_vac x4..9 {np.round(keep['vac'][4:10], 4)}")
    print(f"  ODR D - exact x5..8 {np.round(dev[5:9], 4)}  delta {np.abs(dev[5:9]).max():.4f}")
    print(f"  D6-D7 {D[6] - D[7]:+.4f}  D5-D8 {D[5] - D[8]:+.4f}  raw6-raw7 {raw[6] - raw[7]:+.4f}  mirror delta "
          f"{np.abs(((D + D[[(N + 1 - x) % N for x in range(N)]]) / 2 - exact)[5:9]).max():.4f}")
    if P2 == 0 and P1 == 0:
        print(f"  noiseless check: max |D - exact| over all x {np.abs(dev).max():.2e}; keep min {min(keep['str'].min(), keep['vac'].min()):.6f}")
    out[n] = dict(raw=raw.tolist(), odr=D.tolist(), keep_str=keep["str"].tolist(), keep_vac=keep["vac"].tolist())
    sys.stdout.flush()
