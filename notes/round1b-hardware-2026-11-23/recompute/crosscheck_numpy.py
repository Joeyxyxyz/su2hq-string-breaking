"""Second, differently built recomputation (numpy): keys decoded as integers (bit l = (int(key, 2) >> l) & 1,
which is index_from_right), the 4x4 tensored inverse built with np.kron and np.linalg.inv, plus a Pauli-basis
formula for the corrected <Z_a Z_b> that is algebraically equal to the probability-basis inversion when no
entry needs clipping. Also: variants of the readout calibration, as diagnostics only (not the rule).

Usage: python -I -B crosscheck_numpy.py INPUT_DIR [WITNESS_COUNTS_JSON]
"""
import json
import sys
from pathlib import Path

import numpy as np

N, STEPS, DT = 12, (2, 4, 6, 8, 10, 12), 0.5
FLIP = (6, 7, 8)


def bits_and_weights(counts):
    keys = list(counts)
    vals = np.array([int(k.replace(" ", ""), 2) for k in keys], dtype=np.int64)
    w = np.array([counts[k] for k in keys], dtype=float)
    B = ((vals[:, None] >> np.arange(N)[None, :]) & 1).astype(int)
    return B, w


def readout(cal0, cal1):
    B0, w0 = bits_and_weights(cal0)
    B1, w1 = bits_and_weights(cal1)
    e0 = (w0[:, None] * (B0 == 1)).sum(0) / w0.sum()
    e1 = (w1[:, None] * (B1 == 0)).sum(0) / w1.sum()
    return e0, e1


def zz_prob_basis(B, w, a, b, e0, e1):
    p = np.array([w[(B[:, a] == i) & (B[:, b] == j)].sum() for i in (0, 1) for j in (0, 1)]) / w.sum()
    M = lambda l: np.array([[1 - e0[l], e1[l]], [e0[l], 1 - e1[l]]])
    q = np.linalg.solve(np.kron(M(a), M(b)), p)
    neg = bool((q < 0).any())
    q = np.clip(q, 0, None)
    q = q / q.sum()
    return q[0] + q[3] - q[1] - q[2], neg


def zz_pauli_basis(B, w, a, b, e0, e1):
    za, zb = 1 - 2 * B[:, a], 1 - 2 * B[:, b]
    W = w / w.sum()
    Ea, Eb, Eab = (W * za).sum(), (W * zb).sum(), (W * za * zb).sum()
    lam = lambda l: 1 - e0[l] - e1[l]
    mu = lambda l: e1[l] - e0[l]
    ta, tb = (Ea - mu(a)) / lam(a), (Eb - mu(b)) / lam(b)
    return (Eab - lam(a) * mu(b) * ta - mu(a) * lam(b) * tb - mu(a) * mu(b)) / (lam(a) * lam(b))


def profile(counts, e0, e1, zzfun):
    out = {}
    for n in STEPS:
        C = {}
        for kind, fl in (("str", FLIP), ("vac", ())):
            Bp, wp = bits_and_weights(counts[f"P_{kind}_n{n}"])
            Br, wr = bits_and_weights(counts[f"P_ref_{kind}_n{n}"])
            ideal = np.array([1 - 2 * ((x in fl) != (((x + 1) % N) in fl)) for x in range(N)])
            zp = np.array([zzfun(Bp, wp, x, (x + 1) % N, e0, e1) for x in range(N)])
            zr = np.array([zzfun(Br, wr, x, (x + 1) % N, e0, e1) for x in range(N)])
            keep = zr / ideal
            c = np.where(keep < 0.02, np.nan, (1 - zp / keep) / 2)
            C[kind] = c
        out[n] = C["str"] - C["vac"]
    return out


def main():
    ind = Path(sys.argv[1])
    counts = json.loads((ind / "round1b_counts.json").read_text())
    res = json.loads((ind / "results_round1b.json").read_text())
    ref = json.loads((ind / "reference.json").read_text())
    e0, e1 = readout(counts["cal_0"], counts["cal_1"])

    negs = []

    def zz_prob(B, w, a, b, e0_, e1_):
        z, neg = zz_prob_basis(B, w, a, b, e0_, e1_)
        if neg:
            negs.append((a, b))
        return z

    prof_p = profile(counts, e0, e1, zz_prob)
    prof_z = profile(counts, e0, e1, zz_pauli_basis)
    print("negative corrected entries (prob. basis):", len(negs))
    worst = 0.0
    for n in STEPS:
        t = n * DT
        rep = np.array(res["by_time"][f"t={t}"]["odr"])
        ex = np.array(ref["arm_P"][str(n)]["subtracted"])
        d1 = np.abs(prof_p[n] - rep).max()
        d2 = np.abs(prof_z[n] - rep).max()
        worst = max(worst, d1, d2)
        dev = np.abs(prof_p[n][5:9] - ex[5:9])
        print(f"t={t}: max|D - reported| prob-basis {d1:.2e}, pauli-basis {d2:.2e};"
              f" delta={dev.max():.6f} at x={5 + int(dev.argmax())}")
    print(f"worst difference from reported over all 72 sites-times: {worst:.2e}")

    # Diagnostics only (not the pre-registered analysis): how the gated deltas move with other
    # readout calibrations.
    variants = {"no readout correction": (np.zeros(N), np.zeros(N))}
    if len(sys.argv) > 2:
        wc = json.loads(Path(sys.argv[2]).read_text())
        variants["witness job's cal_0/cal_1"] = readout(wc["cal_0"], wc["cal_1"])
    for name, (a0, a1) in variants.items():
        pr = profile(counts, a0, a1, zz_prob)
        ds = []
        for n in STEPS:
            ex = np.array(ref["arm_P"][str(n)]["subtracted"])
            dev = np.abs(pr[n][5:9] - ex[5:9])
            ds.append(f"t={n * DT:.0f}: {dev.max():.4f} (x={5 + int(dev.argmax())})")
        print(f"[diagnostic] {name}: " + ", ".join(ds))


if __name__ == "__main__":
    main()
