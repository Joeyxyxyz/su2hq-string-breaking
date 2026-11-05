"""
armN.py -- round-2 (Arm N) submit / fetch / analyze, reusing the round-1
runner machinery. Keeps run_on_ibm.py untouched.

Commands (call via: python armN.py <cmd> [--synthetic]):
  submit    submit the 30 Arm-N circuits (REQUIRES round-1 verified manifest)
  fetch     pull armN_counts.json
  analyze   suppression curve vs pre-registered reference + selectivity test
  rehearse  offline synthetic end-to-end

Shares session.json, manifest_verified.json, witness_counts.json (for the
readout calibration) with round 1.
"""

import json
import sys
import numpy as np

import run_on_ibm as R
from measurement_manifest import (MeasurementManifest, decode_counts,
                                   link_marginals)
from make_bundle_armN import (build_all, JOB_N, SHOTS, N, FLIP, STEPS,
                              ALPHAS, aid)


def _profiler(man, wc):
    """Return a profile(counts)->(mean,std) closure using round-1's exact
    readout-corrected bootstrap, calibrated from the shared witness cals."""
    links = man.links
    m0 = link_marginals(wc["cal_0"], man)
    m1 = link_marginals(wc["cal_1"], man)
    e0 = {l: m0[l] for l in links}
    e1 = {l: 1.0 - m1[l] for l in links}

    def profile(counts, nboot=200, rng=np.random.default_rng(7)):
        dec = decode_counts(counts, man)
        tups = list(dec.keys())
        w = np.array([dec[t] for t in tups], float)
        tot = int(w.sum())
        arr = np.array(tups)

        def one(weights):
            out = np.zeros(N)
            for x in range(N):
                a, b = x, (x + 1) % N
                j00 = weights[(arr[:, a] == 0) & (arr[:, b] == 0)].sum()
                j01 = weights[(arr[:, a] == 0) & (arr[:, b] == 1)].sum()
                j10 = weights[(arr[:, a] == 1) & (arr[:, b] == 0)].sum()
                j11 = weights[(arr[:, a] == 1) & (arr[:, b] == 1)].sum()
                p4 = np.array([j00, j01, j10, j11]) / max(1.0, weights.sum())
                q = R._pair_correct(p4, (e0[a], e1[a]), (e0[b], e1[b]))
                out[x] = q[1] + q[2]
            return out

        mean = one(w)
        boots = np.empty((nboot, N))
        for i in range(nboot):
            boots[i] = one(rng.multinomial(tot, w / tot).astype(float))
        return mean, boots.std(axis=0)

    return profile


def submit(synthetic=False):
    import os
    if not os.path.exists("manifest_verified.json"):
        raise SystemExit("REFUSED: round-1 witness must pass first "
                         "(no manifest_verified.json).")
    man = MeasurementManifest.from_json(open("manifest_verified.json").read())
    if not man.verified:
        raise SystemExit("REFUSED: manifest present but unverified.")
    # inject Arm-N circuits into the runner's builder namespace so submit()
    # and synthesize() can find them by name
    R.build_all = build_all
    if synthetic:
        json.dump(R.synthesize(JOB_N), open("armN_counts.json", "w"))
        print("synthetic armN_counts.json written")
    else:
        be = R.get_backend(R.load_session()["backend"])
        R.submit(JOB_N, {nm: SHOTS for nm in JOB_N}, be, "armN")


def fetch():
    R.build_all = build_all
    R.fetch("armN")


def analyze():
    man = MeasurementManifest.from_json(open("manifest_verified.json").read())
    if not man.verified:
        raise SystemExit("manifest not verified")
    wc = json.load(open("witness_counts.json"))
    nc = json.load(open("armN_counts.json"))
    ref = json.load(open("bundle_armN/reference_armN.json"))
    profile = _profiler(man, wc)

    # depolarizing rescale factor per depth, from round-1 mirror returns if
    # available (same ring/depths). f(n) = sqrt(mirror_return(n)); divide the
    # vacuum-subtracted signal by f to undo global depolarizing damping.
    import os
    mret = {}
    if os.path.exists("physics_counts.json"):
        pc = json.load(open("physics_counts.json"))
        tgt = tuple(0 for _ in range(N))
        ro0 = 1.0
        for n in STEPS:
            key = f"A_mirror_n{n}"
            if key in pc:
                dec = decode_counts(pc[key], man); tot=sum(dec.values())
                mret[n] = max(0.05, (dec.get(tgt,0)/tot)) ** 0.5
    def fac(n): return mret.get(n, 1.0)

    out = {"per_alpha": {}}
    print("\n=== Arm N: nullification suppression sweep ===")
    print("interior D = mean(D_6,D_7) ; boundary D = mean(D_5,D_8)\n")
    curve = {}
    for n in STEPS:
        t = n * 0.5
        print(f"--- t={t:.1f} ---")
        print(f"{'alpha':>6} {'interior':>20} {'exact':>8}   "
              f"{'boundary':>18} {'exact':>8}")
        curve[n] = {"alpha": [], "interior": [], "interior_err": []}
        for a in ALPHAS:
            ms, ss = profile(nc[f"{aid(a)}_str_n{n}"])
            mv, sv = profile(nc[f"{aid(a)}_vac_n{n}"])
            sub = ms - mv
            err = np.sqrt(ss ** 2 + sv ** 2)
            f = fac(n)
            int_v = np.mean([sub[6], sub[7]]) / f
            int_e = np.sqrt(err[6] ** 2 + err[7] ** 2) / 2 / f
            bnd_v = np.mean([sub[5], sub[8]]) / f
            bnd_e = np.sqrt(err[5] ** 2 + err[8] ** 2) / 2 / f
            ex = ref[aid(a)][str(n)]
            z = (int_v - ex["interior"]) / max(int_e, 1e-6)
            print(f"{a:>6.2f} {int_v:>+10.3f} +/-{int_e:5.3f}  {ex['interior']:>+7.3f}"
                  f"   {bnd_v:>+10.3f} +/-{bnd_e:5.3f}  {ex['boundary']:>+7.3f}"
                  f"   (z={z:+.1f})")
            out["per_alpha"].setdefault(aid(a), {})[str(n)] = dict(
                interior=float(int_v), interior_err=float(int_e),
                boundary=float(bnd_v), boundary_err=float(bnd_e),
                exact_interior=ex["interior"], exact_boundary=ex["boundary"])
            curve[n]["alpha"].append(a)
            curve[n]["interior"].append(float(int_v))
            curve[n]["interior_err"].append(float(int_e))
        print()

    # verdicts at t=3 (n=6), the largest-effect slice
    n = 6
    ints = np.array(curve[n]["interior"])
    errs = np.array(curve[n]["interior_err"])
    mono = bool(np.all(np.diff(ints) <= errs[1:] + errs[:-1]))  # within errors
    ex_last = ref[aid(1.0)]["6"]["interior"]
    null_zero = bool(abs(ints[-1] - ex_last) < 3 * max(errs[-1], 1e-6))
    bnd1 = out["per_alpha"][aid(1.0)]["6"]["boundary"]
    int_drop = ints[0] - ints[-1]
    bnd_drop = (out["per_alpha"][aid(0.0)]["6"]["boundary"]
                - out["per_alpha"][aid(1.0)]["6"]["boundary"])
    selectivity = int_drop / max(abs(bnd_drop), 1e-6)
    verdict = "PASS" if (mono and null_zero and bnd1 > 0.7) else "PARTIAL/INVESTIGATE"
    out["verdict"] = dict(monotone=mono, null_consistent_ref=null_zero,
                          boundary_pinned=bnd1 > 0.7,
                          interior_drop=float(int_drop),
                          boundary_drop=float(bnd_drop),
                          selectivity_ratio=float(selectivity),
                          overall=verdict)
    print("=== verdict (t=3) ===")
    print(f" monotone interior suppression (within errors): {mono}")
    print(f" alpha=1 interior consistent with exact ref ({ex_last:+.3f}): {null_zero}")
    print(f" boundary still pinned at alpha=1 (>0.7): {bnd1:.3f} -> {bnd1>0.7}")
    print(f" interior drop {int_drop:+.3f} vs boundary drop {bnd_drop:+.3f}"
          f"  -> selectivity {selectivity:.1f}x")
    print(f" OVERALL: {verdict}")
    json.dump(out, open("results_armN.json", "w"), indent=1)
    print("\nwrote results_armN.json")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "rehearse"
    syn = "--synthetic" in sys.argv
    if cmd == "submit":
        submit(synthetic=syn)
    elif cmd == "fetch":
        fetch()
    elif cmd == "analyze":
        analyze()
    elif cmd == "rehearse":
        submit(synthetic=True)
        analyze()
    else:
        raise SystemExit(f"unknown cmd {cmd}")
