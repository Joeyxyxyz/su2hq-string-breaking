"""Power of the scrambled control (analyze(): chi2/dof = mean(((prof-ex)/sig)^2),
threshold 3).  Expected chi2/dof = 1 + mean(Delta^2/sig^2) where Delta is the
expected deviation of the measured, readout-corrected profile from the exact one.
sig: binomial shot noise of the corrected estimator, 8000 shots, symmetric
per-qubit readout error e (ASSUMED 0.015; also 0.03).
Usage: python3 -I scram_power.py probs.json"""
import json
import math
import random
import sys

N = 12
pr = json.load(open(sys.argv[1]))
ps = pr["scram_n10"]
SH = 8000


def C_pairs(p, perm=None):
    perm = perm or list(range(N))
    out = []
    for x in range(N):
        a, b = perm[x], perm[(x + 1) % N]
        out.append(sum(v for i, v in enumerate(p) if ((i >> a) & 1) != ((i >> b) & 1)))
    return out


ex = C_pairs(ps)
print("exact scrambled profile:", " ".join(f"{v:.4f}" for v in ex))
print("max |ex-0.5| = %.4f ; rms(ex-0.5) = %.4f" % (
    max(abs(v - 0.5) for v in ex), math.sqrt(sum((v - 0.5) ** 2 for v in ex) / N)))

for e in (0.015, 0.03):
    eps = 2 * e * (1 - e)

    def sig(C):
        Cm = eps + C * (1 - 2 * eps)
        return math.sqrt(Cm * (1 - Cm) / SH) / (1 - 2 * eps)

    s = [sig(c) for c in ex]

    def chi2_excess(prof):
        return sum(((a - b) / si) ** 2 for a, b, si in zip(prof, ex, s)) / N

    print(f"\n--- readout e={e}: sigma per site ~ {sum(s)/N:.5f}")
    for F in (1.0, 0.5, 0.2, 0.0):
        prof = [F * c + (1 - F) * 0.5 for c in ex]
        print(f"correct chain, global depolarising F={F}: E[chi2/dof] = {1 + chi2_excess(prof):.2f}")
    rot = C_pairs(ps, [(l + 1) % N for l in range(N)])
    refl = C_pairs(ps, [(11 - l) % N for l in range(N)])
    random.seed(5)
    perms = []
    for k in range(200):
        pm = list(range(N))
        random.shuffle(pm)
        perms.append(C_pairs(ps, pm))
    for F in (1.0, 0.5, 0.2):
        def ex_of(prof):
            return 1 + chi2_excess([F * c + (1 - F) * 0.5 for c in prof])
        rnd = sorted(ex_of(p_) for p_ in perms)
        print(f"BROKEN link map, F={F}: rotation-by-1 {ex_of(rot):.2f}, reflection {ex_of(refl):.2f}, "
              f"random permutation median {rnd[len(rnd)//2]:.2f} "
              f"(10%..90%: {rnd[len(rnd)//10]:.2f}..{rnd[9*len(rnd)//10]:.2f})")
    # readout-correction bugs (correct map): no correction / correction with e x3
    for F in (1.0, 0.5):
        prof_true = [F * c + (1 - F) * 0.5 for c in ex]
        nocorr = [eps + c * (1 - 2 * eps) for c in prof_true]
        e3 = min(0.45, 3 * e)
        eps3 = 2 * e3 * (1 - e3)
        overcorr = [(eps + c * (1 - 2 * eps) - eps3) / (1 - 2 * eps3) for c in prof_true]
        print(f"READOUT bug, F={F}: no correction -> {1 + chi2_excess(nocorr):.2f}; "
              f"correction with 3x wrong e -> {1 + chi2_excess(overcorr):.2f}")
    # mislabelled circuit: physics A_str counts in the scram slot (n=2 example)
    a2 = C_pairs(pr["A_str_n2"])
    for F in (1.0, 0.5, 0.2):
        print(f"MISLABEL (A_str_n2 data as scram), F={F}: E[chi2/dof] = "
              f"{1 + chi2_excess([F * c + (1 - F) * 0.5 for c in a2]):.1f}")

# A "boundary-structure" contrast on the exact scrambled profile, for reference
cb = (ex[5] + ex[8]) / 2 - sum(ex[x] for x in range(N) if x not in (5, 8)) / 10
print(f"\nexact scrambled 'boundary contrast' mean(C5,C8)-mean(others) = {cb:+.4f}")
