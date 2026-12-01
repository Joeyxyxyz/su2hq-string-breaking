"""Independent recomputation of the round-1b point estimates, written from
PREREGISTRATION_round1b.md Section 5 (steps 1-4) and Section 6 (the rule), in pure Python
(no numpy), with the 2x2 confusion matrices inverted analytically.

Layout (learned from the code only for this): counts key character k[11 - l] is link l's bit
(bit_order = index_from_right, clbit l -> link l, manifest_verified.json); site x's correlator uses
links x and (x + 1) mod 12; the reference circuits' ideal outputs are X_S|0> (links 6, 7, 8 set) for
the string and |0> for the vacuum.

Usage: python3 -I -B recompute_purepy.py INPUT_DIR OUT_JSON
"""
import json
import sys
from pathlib import Path

N = 12
STEPS = (2, 4, 6, 8, 10, 12)
DT = 0.5
FLIP = (6, 7, 8)
GATED_SITES = (5, 6, 7, 8)
GATED_T = (1.0, 2.0, 3.0)
TOL = 0.06
KEEP_MIN = 0.02


def decode(key, bit_order):
    k = key.replace(" ", "")
    assert len(k) == N and set(k) <= {"0", "1"}, key
    if bit_order == "index_from_right":
        return tuple(int(k[N - 1 - l]) for l in range(N))
    raise ValueError(bit_order)


def decoded(counts, bit_order):
    out = []
    for key, c in counts.items():
        assert isinstance(c, int) and c >= 0
        out.append((decode(key, bit_order), c))
    return out


def readout_errors(cal0, cal1):
    """e0[l] = P(1|0) from cal_0, e1[l] = P(0|1) from cal_1 (step 2)."""
    t0 = sum(c for _, c in cal0)
    t1 = sum(c for _, c in cal1)
    e0 = [sum(c for b, c in cal0 if b[l] == 1) / t0 for l in range(N)]
    e1 = [sum(c for b, c in cal1 if b[l] == 0) / t1 for l in range(N)]
    return e0, e1, t0, t1


def inv_confusion(e0, e1):
    """Inverse of M = [[1-e0, e1], [e0, 1-e1]] (rows: measured 0/1, columns: true 0/1)."""
    det = (1 - e0) * (1 - e1) - e0 * e1
    return [[(1 - e1) / det, -e1 / det], [-e0 / det, (1 - e0) / det]]


def corrected_pair(dec, a, b, e0, e1):
    """Joint (bit_a, bit_b) distribution, index 2*bit_a + bit_b, corrected by the inverse of the
    tensor product of the two confusion matrices; negatives clipped to 0, renormalized."""
    tot = sum(c for _, c in dec)
    p = [0.0] * 4
    for bits, c in dec:
        p[2 * bits[a] + bits[b]] += c
    p = [v / tot for v in p]
    ia = inv_confusion(e0[a], e1[a])
    ib = inv_confusion(e0[b], e1[b])
    q = [0.0] * 4
    for ma in range(2):          # true bit a
        for mb in range(2):      # true bit b
            s = 0.0
            for oa in range(2):  # measured bit a
                for ob in range(2):
                    s += ia[ma][oa] * ib[mb][ob] * p[2 * oa + ob]
            q[2 * ma + mb] = s
    q_unclipped = list(q)
    q = [max(0.0, v) for v in q]
    z = sum(q)
    q = [v / z for v in q]
    return q, q_unclipped


def zz_corrected(dec, x, e0, e1):
    a, b = x, (x + 1) % N
    q, qu = corrected_pair(dec, a, b, e0, e1)
    c = q[1] + q[2]
    return 1 - 2 * c, c, (min(qu) < 0)


def ideal_zz(x, flipped):
    bits = [int(l in flipped) for l in range(N)]
    return 1 if bits[x] == bits[(x + 1) % N] else -1


def main():
    ind = Path(sys.argv[1])
    out_path = Path(sys.argv[2])
    counts = json.loads((ind / "round1b_counts.json").read_text())
    man = json.loads((ind / "manifest_verified.json").read_text())
    ref = json.loads((ind / "reference.json").read_text())
    res = json.loads((ind / "results_round1b.json").read_text())
    assert man["verified"] is True
    bo = man["bit_order"]
    assert all(int(k) == v for k, v in man["clbit_to_link"].items()), "clbit -> link is not identity"

    want = [f"P_{s}_n{n}" for s in ("str", "vac", "ref_str", "ref_vac") for n in STEPS] + ["cal_0", "cal_1"]
    assert sorted(counts) == sorted(want), sorted(set(counts) ^ set(want))
    dec = {nm: decoded(counts[nm], bo) for nm in want}
    shots = {nm: sum(c for _, c in dec[nm]) for nm in want}

    e0, e1, t0, t1 = readout_errors(dec["cal_0"], dec["cal_1"])

    per_t = []
    clip_events = []
    for n in STEPS:
        t = n * DT
        row = {"t": t, "n": n}
        C = {}
        keep = {}
        raw_c = {}
        for kind, flipped in (("str", FLIP), ("vac", ())):
            phys = dec[f"P_{kind}_n{n}"]
            refc = dec[f"P_ref_{kind}_n{n}"]
            Cm, kp, rc = [], [], []
            for x in range(N):
                zz_p, c_p, clipped_p = zz_corrected(phys, x, e0, e1)
                zz_r, c_r, clipped_r = zz_corrected(refc, x, e0, e1)
                if clipped_p:
                    clip_events.append((f"P_{kind}_n{n}", x))
                if clipped_r:
                    clip_events.append((f"P_ref_{kind}_n{n}", x))
                k = zz_r / ideal_zz(x, flipped)
                kp.append(k)
                rc.append(c_p)
                if k < KEEP_MIN:
                    Cm.append(None)
                else:
                    Cm.append((1 - zz_p / k) / 2)
            C[kind], keep[kind], raw_c[kind] = Cm, kp, rc
        D = [None if (C["str"][x] is None or C["vac"][x] is None) else C["str"][x] - C["vac"][x]
             for x in range(N)]
        raw = [raw_c["str"][x] - raw_c["vac"][x] for x in range(N)]
        exact = ref["arm_P"][str(n)]["subtracted"]
        rep = res["by_time"][f"t={t}"]
        devs = {x: (None if D[x] is None else abs(D[x] - exact[x])) for x in GATED_SITES}
        missing = [x for x in GATED_SITES if D[x] is None]
        delta = None if missing else max(devs.values())
        row.update(
            D_odr=D, raw=raw, keep_string=keep["str"], keep_vacuum=keep["vac"],
            C_string_odr=C["str"], C_vacuum_odr=C["vac"],
            exact=exact, exact_in_results=rep["exact"],
            reported_odr=rep["odr"], reported_raw=rep["raw"],
            reported_keep_string=rep["keep_string"], reported_keep_vacuum=rep["keep_vacuum"],
            reported_delta=rep["odr_max_abs_dev_sites_5to8"],
            delta=delta, sites_without_value=missing,
            within_tol=(delta is not None and delta <= TOL),
            meson_odr=(None if any(v is None for v in D) else 0.5 * sum(D)),
            meson_raw=0.5 * sum(raw),
            reported_meson_odr=rep["meson_number"]["odr"],
            reported_meson_raw=rep["meson_number"]["raw"],
            argmax_site=(None if delta is None else max(GATED_SITES, key=lambda x: devs[x])),
        )
        per_t.append(row)

    gated = [r for r in per_t if r["t"] in GATED_T]
    verdict = "PASS" if all(r["within_tol"] and not r["sites_without_value"] for r in gated) else "FAIL"
    out = dict(e0=e0, e1=e1, cal_shots=[t0, t1], shots=shots,
               reported_e0=res["readout"]["e0"], reported_e1=res["readout"]["e1"],
               per_time=per_t, verdict=verdict, reported_verdict=res["verdict"]["overall"],
               clip_events=clip_events)
    out_path.write_text(json.dumps(out, indent=1))

    # ---- printout
    def mx(a, b):
        return max(abs(u - v) for u, v in zip(a, b) if u is not None and v is not None)

    print("shots per circuit:", sorted(set(shots.values())), " cal:", t0, t1)
    print("readout max|e0 - reported| = %.3e, max|e1 - reported| = %.3e"
          % (mx(e0, res["readout"]["e0"]), mx(e1, res["readout"]["e1"])))
    print("clipping events (corrected pair had a negative entry):", clip_events or "none")
    for r in per_t:
        print("\nt = %.1f (n = %d)%s" % (r["t"], r["n"], "  gated" if r["t"] in GATED_T else ""))
        for x in GATED_SITES:
            print("  x=%d  D_odr=%+.9f  reported=%+.9f  diff=%+.2e  exact=%+.6f  |dev|=%.6f"
                  % (x, r["D_odr"][x], r["reported_odr"][x], r["D_odr"][x] - r["reported_odr"][x],
                     r["exact"][x], abs(r["D_odr"][x] - r["exact"][x])))
        print("  delta=%.9f (site %s)  reported=%.9f  within 0.06: %s"
              % (r["delta"], r["argmax_site"], r["reported_delta"], r["within_tol"]))
        print("  all-site max|D_odr - reported|=%.2e  raw=%.2e  keep_str=%.2e  keep_vac=%.2e  exact(ref vs results)=%.2e"
              % (mx(r["D_odr"], r["reported_odr"]), mx(r["raw"], r["reported_raw"]),
                 mx(r["keep_string"], r["reported_keep_string"]),
                 mx(r["keep_vacuum"], r["reported_keep_vacuum"]),
                 mx(r["exact"], r["exact_in_results"])))
        print("  meson odr=%.9f (reported %.9f)  raw=%.9f (reported %.9f)"
              % (r["meson_odr"], r["reported_meson_odr"], r["meson_raw"], r["reported_meson_raw"]))
        print("  min keep (str, vac) = %.4f, %.4f" % (min(r["keep_string"]), min(r["keep_vacuum"])))
    print("\nVERDICT (recomputed): %s   reported: %s" % (verdict, res["verdict"]["overall"]))


if __name__ == "__main__":
    main()
