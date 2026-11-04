"""Monte Carlo of run_on_ibm.analyze()'s per-pair estimator, RE-IMPLEMENTED here
(no bundle code imported), to measure (a) how much calibration (cal_0/cal_1)
uncertainty adds beyond the bootstrap error, (b) bias from clip-and-renormalise.

Model (ASSUMED, illustrative): independent per-qubit readout flips with
P(1|0)=e0, P(0|1)=e1, identical on all qubits; cal_0/cal_1 8000 shots each,
string and vacuum 8000 shots each; device decay as a global depolarising factor
F applied to the 2-bit joint distribution.  True pair distributions from the
noiseless simulation of the bundle QASM (probs.json).

Usage: python3 -I stats_readout.py probs.json
"""
import json
import math
import random
import sys

random.seed(20261104)
N = 12
probs = json.load(open(sys.argv[1]))
SH = 8000


def pair_dist(p, a, b):
    q = [0.0] * 4  # index 2*bitA + bitB
    for i, v in enumerate(p):
        q[2 * ((i >> a) & 1) + ((i >> b) & 1)] += v
    return q


def noisy(q, ea, eb):
    # ea=(e0,e1) for bit A, eb for bit B ; M[meas][true]
    A = [[1 - ea[0], ea[1]], [ea[0], 1 - ea[1]]]
    B = [[1 - eb[0], eb[1]], [eb[0], 1 - eb[1]]]
    out = [0.0] * 4
    for ma in (0, 1):
        for mb in (0, 1):
            s = 0.0
            for ta in (0, 1):
                for tb in (0, 1):
                    s += A[ma][ta] * B[mb][tb] * q[2 * ta + tb]
            out[2 * ma + mb] = s
    return out


def inv2(M):
    a, b, c, d = M[0][0], M[0][1], M[1][0], M[1][1]
    det = a * d - b * c
    return [[d / det, -b / det], [-c / det, a / det]]


def pair_correct(p4, ea, eb, clip=True):
    """Same algebra as run_on_ibm._pair_correct (kron inverse, clip, renorm)."""
    Ai = inv2([[1 - ea[0], ea[1]], [ea[0], 1 - ea[1]]])
    Bi = inv2([[1 - eb[0], eb[1]], [eb[0], 1 - eb[1]]])
    q = [0.0] * 4
    for ta in (0, 1):
        for tb in (0, 1):
            s = 0.0
            for ma in (0, 1):
                for mb in (0, 1):
                    s += Ai[ta][ma] * Bi[tb][mb] * p4[2 * ma + mb]
            q[2 * ta + tb] = s
    if clip:
        q = [max(0.0, v) for v in q]
        t = sum(q)
        q = [v / t for v in q]
    return q[1] + q[2]


def multinom(n, p):
    out = []
    rem = n
    rest = 1.0
    for i, pi in enumerate(p[:-1]):
        if rem == 0 or rest <= 0:
            out.append(0)
            continue
        x = random.binomialvariate(rem, min(1.0, max(0.0, pi / rest)))
        out.append(x)
        rem -= x
        rest -= pi
    out.append(rem)
    return out


def depol(q, F):
    return [F * v + (1 - F) / 4 for v in q]


def run(name_s, name_v, a, b, e0, e1, F, T=4000, TB=150, NB=200):
    qs = depol(pair_dist(probs[name_s], a, b), F)
    qv = depol(pair_dist(probs[name_v], a, b), F)
    D_true = (qs[1] + qs[2]) - (qv[1] + qv[2])
    ps = noisy(qs, (e0, e1), (e0, e1))
    pv = noisy(qv, (e0, e1), (e0, e1))
    Ds, Ds_noclip, zs, boot_sig = [], [], [], []
    for t in range(T):
        # calibration estimates for qubits a and b
        ea = (random.binomialvariate(SH, e0) / SH,
              1 - random.binomialvariate(SH, 1 - e1) / SH)
        eb = (random.binomialvariate(SH, e0) / SH,
              1 - random.binomialvariate(SH, 1 - e1) / SH)
        cs = multinom(SH, ps)
        cv = multinom(SH, pv)
        fs = [c / SH for c in cs]
        fv = [c / SH for c in cv]
        D = pair_correct(fs, ea, eb) - pair_correct(fv, ea, eb)
        Ds.append(D)
        Ds_noclip.append(pair_correct(fs, ea, eb, False) -
                         pair_correct(fv, ea, eb, False))
        if t < TB:   # the code's bootstrap: resample counts, e fixed
            bs = []
            for _ in range(NB):
                bs_s = [c / SH for c in multinom(SH, fs)]
                bs_v = [c / SH for c in multinom(SH, fv)]
                bs.append(pair_correct(bs_s, ea, eb) - pair_correct(bs_v, ea, eb))
            m = sum(bs) / NB
            sig = math.sqrt(sum((x - m) ** 2 for x in bs) / NB)
            boot_sig.append(sig)
            zs.append((D - D_true) / sig)
    mD = sum(Ds) / T
    sD = math.sqrt(sum((x - mD) ** 2 for x in Ds) / (T - 1))
    mDn = sum(Ds_noclip) / T
    sb = sum(boot_sig) / len(boot_sig)
    frac3 = sum(1 for z in zs if abs(z) > 3) / len(zs)
    # expected two-sided P(|Z|>3) if the true sd is sD and the code uses sb
    k = 3 * sb / sD
    p_exp = math.erfc(k / math.sqrt(2))
    return dict(pair=(a, b), F=F, e0=e0, e1=e1, D_true=D_true,
                bias_clip=mD - D_true, bias_noclip=mDn - D_true,
                sd_true=sD, sd_boot=sb, ratio=sD / sb,
                frac_abs_z_gt3_MC=frac3, P_abs_z_gt3_implied=p_exp)


if __name__ == "__main__":
    cases = []
    for (e0, e1) in ((0.015, 0.015), (0.01, 0.03), (0.03, 0.03)):
        for F in (1.0, 0.7):
            for (a, b) in ((5, 6), (6, 7), (0, 1)):
                r = run("A_str_n2", "A_vac_n2", a, b, e0, e1, F)
                cases.append(r)
                print(f"pair{r['pair']} F={F} e0={e0} e1={e1}: D_true={r['D_true']:.4f} "
                      f"bias(clip)={r['bias_clip']:+.5f} bias(noclip)={r['bias_noclip']:+.5f} "
                      f"sd_true={r['sd_true']:.5f} sd_boot={r['sd_boot']:.5f} "
                      f"ratio={r['ratio']:.2f}  P(|z|>3): MC={r['frac_abs_z_gt3_MC']:.3f} "
                      f"implied={r['P_abs_z_gt3_implied']:.4f} (nominal 0.0027)", flush=True)
    json.dump(cases, open("stats_readout.json", "w"), indent=1)
