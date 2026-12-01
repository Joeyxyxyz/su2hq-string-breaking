"""Independent re-analysis of the round-1b counts (read-only on the evidence folder).

Re-implements the pre-registered analysis (PREREGISTRATION_round1b.md, Section 5) from the text,
without importing any project code, then prints diagnostics used to test the reading claim by claim.
Usage: python3 -I reanalyze.py <evidence folder> <reference.json> <out.json>
"""
import hashlib
import json
import sys

import numpy as np

EV, REF, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
N = 12
STEPS = (2, 4, 6, 8, 10, 12)
FLIP = (6, 7, 8)
SITES = (5, 6, 7, 8)
RING = [105, 106, 107, 108, 109, 118, 129, 128, 127, 126, 125, 117]

rc = json.load(open(f"{EV}/round1b_counts.json"))
wc = json.load(open(f"{EV}/witness_counts.json"))
res = json.load(open(f"{EV}/results_round1b.json"))
ref = json.load(open(REF))


def decode(counts):
    """bit order index_from_right: the rightmost character is clbit 0; clbit l = link l."""
    keys = list(counts.keys())
    arr = np.array([[int(k[-1 - cb]) for cb in range(N)] for k in keys])
    w = np.array([counts[k] for k in keys], float)
    return arr, w


data = {nm: decode(rc[nm]) for nm in rc}


def readout(d0, d1, w0=None, w1=None):
    (A0, c0), (A1, c1) = d0, d1
    w0 = c0 if w0 is None else w0
    w1 = c1 if w1 is None else w1
    e0 = (A0 * w0[:, None]).sum(0) / w0.sum()
    e1 = 1.0 - (A1 * w1[:, None]).sum(0) / w1.sum()
    return e0, e1


def pair_correct(p4, eA, eB):
    A = np.array([[1 - eA[0], eA[1]], [eA[0], 1 - eA[1]]])
    B = np.array([[1 - eB[0], eB[1]], [eB[0], 1 - eB[1]]])
    q = np.linalg.inv(np.kron(A, B)) @ p4
    q = np.clip(q, 0, None)
    return q / q.sum()


def profile(arr, w, e0, e1, correct=True):
    out = np.zeros(N)
    tot = w.sum()
    for x in range(N):
        a, b = x, (x + 1) % N
        p4 = np.array([w[(arr[:, a] == i) & (arr[:, b] == j)].sum() for i, j in ((0, 0), (0, 1), (1, 0), (1, 1))]) / tot
        q = pair_correct(p4, (e0[a], e1[a]), (e0[b], e1[b])) if correct else p4
        out[x] = q[1] + q[2]
    return out


bits = [int(l in FLIP) for l in range(N)]
ZZID = {"str": np.array([1.0 - 2.0 * (bits[x] != bits[(x + 1) % N]) for x in range(N)]), "vac": np.ones(N)}


def estimates(w, e0, e1, keep_override=None):
    out = {}
    for n in STEPS:
        C = {k: profile(data[f"P_{k}_n{n}"][0], w[f"P_{k}_n{n}"], e0, e1) for k in ("str", "vac", "ref_str", "ref_vac")}
        phys, keep, zz = {}, {}, {}
        for k in ("str", "vac"):
            keep[k] = (1.0 - 2.0 * C[f"ref_{k}"]) / ZZID[k]
            kk = keep[k] if keep_override is None else keep_override(n, k, keep[k])
            kept = np.where(kk < 0.02, np.nan, kk)
            zz[k] = 1.0 - 2.0 * C[k]
            phys[k] = (1.0 - zz[k] / kept) / 2.0
        out[n] = dict(raw=C["str"] - C["vac"], odr=phys["str"] - phys["vac"], keep_str=keep["str"], keep_vac=keep["vac"],
                      zz_str=zz["str"], zz_vac=zz["vac"], C_str_odr=phys["str"], C_vac_odr=phys["vac"],
                      C_str_raw=C["str"], C_vac_raw=C["vac"])
    return out


nominal = {nm: data[nm][1] for nm in data}
e0, e1 = readout(data["cal_0"], data["cal_1"])
est = estimates(nominal, e0, e1)

# the joint bootstrap, replicated as the pre-registration states it (seed 20261104, 200 replicates, order)
rng = np.random.default_rng(20261104)
order = ["cal_0", "cal_1"] + [f"P_{k}_n{n}" for n in STEPS for k in ("str", "vac", "ref_str", "ref_vac")]
reps, wbs = [], []
for _ in range(200):
    wb = {nm: rng.multinomial(int(data[nm][1].sum()), data[nm][1] / data[nm][1].sum()).astype(float) for nm in order}
    wbs.append(wb)
    reps.append(estimates(wb, *readout(data["cal_0"], data["cal_1"], wb["cal_0"], wb["cal_1"])))

report = {}
print("== reproduction of results_round1b.json")
maxdiff = 0.0
for n in STEPS:
    t = f"t={n * 0.5:.1f}"
    b = res["by_time"][t]
    d = np.abs(est[n]["odr"] - np.array(b["odr"])).max()
    sd = np.array([r[n]["odr"] for r in reps]).std(0)
    d2 = np.abs(sd - np.array(b["odr_err"])).max()
    maxdiff = max(maxdiff, d, d2)
    print(f" {t}: max|odr - file| = {d:.2e}; max|bootstrap err - file| = {d2:.2e}")
print(f" e0 diff {np.abs(e0 - np.array(res['readout']['e0'])).max():.1e}, e1 diff {np.abs(e1 - np.array(res['readout']['e1'])).max():.1e}")

print("\n== every gated point (x = 5..8, t = 1, 2, 3): D_odr - exact, z")
gated = []
for n in (2, 4, 6):
    exact = np.array(ref["arm_P"][str(n)]["subtracted"])
    sd = np.array([r[n]["odr"] for r in reps]).std(0)
    for x in SITES:
        dv = est[n]["odr"][x] - exact[x]
        gated.append((n * 0.5, x, est[n]["odr"][x], exact[x], dv, dv / sd[x]))
        print(f"  t={n * 0.5:.0f} x={x}: {est[n]['odr'][x]:.4f} vs {exact[x]:.4f}: {dv:+.4f} ({dv / sd[x]:+.2f} sigma)")
report["gated_points"] = gated

print("\n== even/odd split of the deviation under x -> 13 - x, with joint-bootstrap errors")
for n in STEPS:
    exact = np.array(ref["arm_P"][str(n)]["subtracted"])
    dev = est[n]["odr"] - exact
    devb = np.array([r[n]["odr"] - exact for r in reps])
    for (a, b) in ((6, 7), (5, 8)):
        ev, od = (dev[a] + dev[b]) / 2, (dev[b] - dev[a]) / 2
        evb, odb = (devb[:, a] + devb[:, b]) / 2, (devb[:, b] - devb[:, a]) / 2
        print(f"  t={n * 0.5:.0f} pair ({a},{b}): dev {dev[a]:+.4f}, {dev[b]:+.4f}; even part {ev:+.4f} +- {evb.std():.4f}"
              f" ({ev / evb.std():+.1f} s); odd part (x{b} - x{a})/2 {od:+.4f} +- {odb.std():.4f} ({od / odb.std():+.1f} s);"
              f" corr(dev{a},dev{b}) = {np.corrcoef(devb[:, a], devb[:, b])[0, 1]:+.2f}")

print("\n== site 7 and site 6 over time (odr - exact, z) and raw")
for n in STEPS:
    exact = np.array(ref["arm_P"][str(n)]["subtracted"])
    sd = np.array([r[n]["odr"] for r in reps]).std(0)
    sdr = np.array([r[n]["raw"] for r in reps]).std(0)
    e = est[n]
    print(f"  t={n * 0.5:.0f}: x7 {e['odr'][7] - exact[7]:+.4f} ({(e['odr'][7] - exact[7]) / sd[7]:+.1f} s), x6 {e['odr'][6] - exact[6]:+.4f}"
          f" ({(e['odr'][6] - exact[6]) / sd[6]:+.1f} s), x8 {e['odr'][8] - exact[8]:+.4f} ({(e['odr'][8] - exact[8]) / sd[8]:+.1f} s),"
          f" x5 {e['odr'][5] - exact[5]:+.4f} ({(e['odr'][5] - exact[5]) / sd[5]:+.1f} s) | raw x6-x7 {e['raw'][6] - e['raw'][7]:+.4f}"
          f" +- {np.array([r[n]['raw'][6] - r[n]['raw'][7] for r in reps]).std():.4f}")

print("\n== keep factors and the decay the physics circuit implies (t = 1..6), sites 5..8")
for n in STEPS:
    e = est[n]
    exact_str = None
    print(f"  t={n * 0.5:.0f}: keep_str {np.round(e['keep_str'][4:10], 3)} keep_vac {np.round(e['keep_vac'][4:10], 3)} (x = 4..9)")

print("\n== where the x=7 excess at t=3 comes from: swap in other keep factors (diagnostic only)")
exact6 = np.array(ref["arm_P"]["6"]["subtracted"])
e6 = est[6]
for label, fn in [("as analysed", None),
                  ("x7 keep := x6 keep (string and vacuum)", lambda n, k, kp: np.where(np.arange(N) == 7, kp[6], kp)),
                  ("x7 keep := mean of x6, x8 keep", lambda n, k, kp: np.where(np.arange(N) == 7, (kp[6] + kp[8]) / 2, kp)),
                  ("vacuum keep used for string too", lambda n, k, kp: est[n]["keep_vac"] if k == "str" else kp),
                  ("string keep used for vacuum too", lambda n, k, kp: est[n]["keep_str"] if k == "vac" else kp)]:
    ee = estimates(nominal, e0, e1, keep_override=fn)[6]
    dv = ee["odr"] - exact6
    print(f"  {label:45s}: dev x5..8 {np.round(dv[5:9], 4)}; max {np.abs(dv[5:9]).max():.4f}")

print("\n== meson number O = (1/2) sum_x D_x: site contributions to O - O_exact")
for n in STEPS:
    exact = np.array(ref["arm_P"][str(n)]["subtracted"])
    dev = (est[n]["odr"] - exact) / 2
    mb = np.array([r[n]["odr"].sum() / 2 for r in reps])
    print(f"  t={n * 0.5:.0f}: O - O_exact = {dev.sum():+.4f} +- {mb.std():.4f} ({dev.sum() / mb.std():+.2f} s); from x=5..8 {dev[5:9].sum():+.4f},"
          f" from the other 8 sites {dev.sum() - dev[5:9].sum():+.4f}; x6+x7 {dev[6] + dev[7]:+.4f}")

print("\n== mirror-averaged delta with bootstrap error")
for n in STEPS:
    exact = np.array(ref["arm_P"][str(n)]["subtracted"])
    m = lambda v: (v + v[[(N + 1 - x) % N for x in range(N)]]) / 2
    mv = m(est[n]["odr"]) - exact
    mb = np.array([m(r[n]["odr"]) - exact for r in reps])
    j = 5 + int(np.argmax(np.abs(mv[5:9])))
    print(f"  t={n * 0.5:.0f}: mirror delta {np.abs(mv[5:9]).max():.4f} at x={j} (pair {j},{13 - j}): {mv[j]:+.4f} +- {mb[:, j].std():.4f} ({mv[j] / mb[:, j].std():+.1f} s)")

print("\n== readout of the qubits site 7 uses (links 7, 8 -> ring[7], ring[8])")
cw = {nm: decode(wc[nm]) for nm in ("cal_0", "cal_1")}
we0, we1 = readout(cw["cal_0"], cw["cal_1"])
for l in range(N):
    print(f"  link {l:2d} q{RING[l]}: witness P(1|0) {we0[l]:.5f} P(0|1) {we1[l]:.5f} (n=8000 each) | round-1b cal P(1|0) {e0[l]:.5f}"
          f" P(0|1) {e1[l]:.5f} (n=16000 each)")
report["readout"] = dict(witness_e0=we0.tolist(), witness_e1=we1.tolist(), r1b_e0=e0.tolist(), r1b_e1=e1.tolist())

print("\n== ISA files on disk against the hashes the job record keeps")
sess = json.load(open(f"{EV}/session.json"))
bad = []
for nm, h in sess["job_round1b"]["isa_sha256"].items():
    hh = hashlib.sha256(open(f"{EV}/isa_qasm_round1b/{nm}.qasm", "rb").read()).hexdigest()
    if hh != h:
        bad.append(nm)
print("  round1b ISA mismatches:", bad or "none")
bad = []
for nm, h in sess["job_witness"]["isa_sha256"].items():
    hh = hashlib.sha256(open(f"{EV}/isa_qasm_witness/{nm}.qasm", "rb").read()).hexdigest()
    if hh != h:
        bad.append(nm)
print("  witness ISA mismatches:", bad or "none")
for nm in ("round1b_counts.json", "manifest_verified.json", "witness_counts.json"):
    hh = hashlib.sha256(open(f"{EV}/{nm}", "rb").read()).hexdigest()
    print(f"  {nm}: {'matches' if hh == res['provenance']['inputs_sha256'][nm] else 'DIFFERS from'} the results file's input hash")

json.dump(report, open(OUT, "w"), indent=1, default=float)
