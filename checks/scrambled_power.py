"""scrambled_power.py -- how much can the scrambled control detect?

PREREGISTRATION.md uses scram_n10 as a control: its readout-corrected charge
profile must match its own exact profile (chi^2/dof ~ O(1); run_on_ibm.py prints
'OK' when chi^2/dof < 3). Its exact profile is ~0.5 at every site, which is also
the value of the maximally mixed state, so the test may not distinguish a working
device from a depolarized one.

This simulates the runner's analysis on synthetic counts drawn from
  rho_p = (1 - p) * |scram><scram| + p * I/2^N      (global depolarizing, p = 0..1)
with independent readout flips (e0 = e1 = 0.01, corrected with the same tensored
pair inversion and 200-resample bootstrap the runner uses), 8000 shots, and reports
the distribution of chi^2/dof and the fraction of trials labelled 'OK'.

Usage: python -I checks/scrambled_power.py <bundle_dir> <out_json> [--trials 200]
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from qiskit import qasm3
from qiskit.quantum_info import Statevector


def pair_correct(p4, eA, eB):
    # identical to run_on_ibm._pair_correct
    A = np.array([[1 - eA[0], eA[1]], [eA[0], 1 - eA[1]]])
    B = np.array([[1 - eB[0], eB[1]], [eB[0], 1 - eB[1]]])
    q = np.linalg.inv(np.kron(A, B)) @ p4
    q = np.clip(q, 0, None)
    return q / q.sum()


def profile_from_counts(states, weights, N, e):
    out = np.zeros(N)
    bitsN = (states[:, None] >> np.arange(N)) & 1
    tot = max(1.0, weights.sum())
    for x in range(N):
        a, b = bitsN[:, x], bitsN[:, (x + 1) % N]
        p4 = np.array([weights[(a == 0) & (b == 0)].sum(), weights[(a == 0) & (b == 1)].sum(),
                       weights[(a == 1) & (b == 0)].sum(), weights[(a == 1) & (b == 1)].sum()]) / tot
        q = pair_correct(p4, (e, e), (e, e))
        out[x] = q[1] + q[2]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle")
    ap.add_argument("out")
    ap.add_argument("--trials", type=int, default=200)
    ap.add_argument("--shots", type=int, default=8000)
    ap.add_argument("--e", type=float, default=0.01)
    a = ap.parse_args()
    bundle = Path(a.bundle)
    ref = json.loads((bundle / "reference.json").read_text())
    N = ref["meta"]["N"]
    exact = np.array(ref["scrambled_n10"]["profile"])
    qc = qasm3.loads((bundle / "qasm" / "scram_n10.qasm").read_text()).remove_final_measurements(inplace=False)
    ideal = np.abs(Statevector.from_int(0, 2 ** N).evolve(qc).data) ** 2
    rng = np.random.default_rng(20261104)
    flip = np.array([[1 - a.e, a.e], [a.e, 1 - a.e]])
    res = {"shots": a.shots, "trials": a.trials, "readout_e": a.e,
           "exact_profile": exact.tolist(),
           "rms_exact_minus_half": float(np.sqrt(np.mean((exact - 0.5) ** 2))),
           "by_p": {}}
    for p in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0):
        probs = (1 - p) * ideal + p / ideal.size
        # readout noise: apply the per-bit confusion as a tensor product on the distribution
        pr = probs.reshape([2] * N)                    # axes are bits N-1 ... 0
        for ax in range(N):
            pr = np.moveaxis(np.tensordot(flip, pr, axes=([1], [ax])), 0, ax)
        pread = pr.reshape(-1)
        pread = pread / pread.sum()
        chis = []
        for _ in range(a.trials):
            w = rng.multinomial(a.shots, pread).astype(float)
            nz = np.nonzero(w)[0]
            states, weights = nz, w[nz]
            mean = profile_from_counts(states, weights, N, a.e)
            boots = np.empty((200, N))
            for i in range(200):
                bw = rng.multinomial(int(weights.sum()), weights / weights.sum()).astype(float)
                boots[i] = profile_from_counts(states, bw, N, a.e)
            sd = boots.std(axis=0)
            chis.append(float(np.mean(((mean - exact) / np.maximum(sd, 1e-9)) ** 2)))
        chis = np.array(chis)
        res["by_p"][str(p)] = dict(chi2_median=float(np.median(chis)), chi2_p05=float(np.quantile(chis, 0.05)),
                                   chi2_p95=float(np.quantile(chis, 0.95)),
                                   fraction_labelled_OK=float(np.mean(chis < 3)))
        print(f"p={p:4.2f}: chi2/dof median {np.median(chis):6.2f} [5%..95%: {np.quantile(chis,0.05):5.2f}..{np.quantile(chis,0.95):6.2f}]"
              f"  labelled OK (<3) in {100*np.mean(chis<3):5.1f}% of trials", flush=True)
    # gross mislabelling: the arm-A string circuit at t = 1 analysed as if it were scram_n10
    qa = qasm3.loads((bundle / "qasm" / "A_str_n2.qasm").read_text()).remove_final_measurements(inplace=False)
    pa = np.abs(Statevector.from_int(0, 2 ** N).evolve(qa).data) ** 2
    pr = pa.reshape([2] * N)
    for ax in range(N):
        pr = np.moveaxis(np.tensordot(flip, pr, axes=([1], [ax])), 0, ax)
    pread = pr.reshape(-1) / pr.sum()
    chis = []
    for _ in range(max(20, a.trials // 5)):
        w = rng.multinomial(a.shots, pread).astype(float)
        nz = np.nonzero(w)[0]
        mean = profile_from_counts(nz, w[nz], N, a.e)
        boots = np.empty((200, N))
        for i in range(200):
            bw = rng.multinomial(int(w[nz].sum()), w[nz] / w[nz].sum()).astype(float)
            boots[i] = profile_from_counts(nz, bw, N, a.e)
        chis.append(float(np.mean(((mean - exact) / np.maximum(boots.std(axis=0), 1e-9)) ** 2)))
    chis = np.array(chis)
    res["mislabelled_A_str_n2_as_scram"] = dict(chi2_median=float(np.median(chis)),
                                                fraction_labelled_OK=float(np.mean(chis < 3)))
    print(f"mislabelled (A_str_n2 analysed as scram_n10): chi2/dof median {np.median(chis):.0f}, "
          f"labelled OK in {100*np.mean(chis<3):.0f}% of trials", flush=True)
    Path(a.out).write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
