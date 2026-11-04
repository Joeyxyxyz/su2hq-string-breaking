"""Compare candidate simulations with the paper's Table I-XIII
'Classical Simulation' column (parsed from the arXiv v2 LaTeX source)."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from core import string_profiles

TEX = sys.argv[1]
REF = sys.argv[2]          # bundle/reference.json (read as data)
tex = open(TEX, encoding="utf-8").read()


def parse_tables(tex):
    tabs = []
    for m in re.finditer(r"\\begin\{(table|longtable)\}(.*?)\\caption\{(.*?)\}\s*\\end\{(?:table|longtable)\}",
                         tex, re.S):
        body, cap = m.group(2), m.group(3)
        t = float(re.search(r"t=([0-9.]+)", cap).group(1))
        fig = re.search(r"fig:(quarksIBM\d+)", cap).group(1)
        rows = []
        for r in re.finditer(r"^\s*(\d+)\s*&\s*(-?[0-9.]+)\s*&\s*(-?[0-9.]+)\$\s*\\pm\s*\$(-?[0-9.]+)", body, re.M):
            rows.append((int(r.group(1)), r.group(2), r.group(3), r.group(4)))
        tabs.append(dict(t=t, fig=fig, rows=rows))
    return tabs


tabs = parse_tables(tex)
print("parsed tables:", len(tabs), [(x['fig'], x['t'], len(x['rows'])) for x in tabs])
t12 = {x['t']: np.array([float(r[1]) for r in x['rows']]) for x in tabs if x['fig'] == 'quarksIBM12'}
hw12 = {x['t']: np.array([float(r[2]) for r in x['rows']]) for x in tabs if x['fig'] == 'quarksIBM12'}
er12 = {x['t']: np.array([float(r[3]) for r in x['rows']]) for x in tabs if x['fig'] == 'quarksIBM12'}
json.dump([dict(t=x['t'], fig=x['fig'], rows=x['rows']) for x in tabs],
          open("tables_from_tex.json", "w"), indent=0)

N, g, m, dt, FLIP = 12, 2.0, 1.0, 0.5, (6, 7, 8)
steps = list(range(2, 27, 2))
cands = {
    "L6_digitized(fig6/7)": (0.1786916642, 0.1058969158),
    "armB_bundle": (0.178684, 0.105872),
    "armA_bundle": (0.116298, 0.248276),
    "L5_digitized": (0.1789370025, 0.1074848529),
    "L7_digitized": (0.1785031356, 0.1043888232),
    "L10_digitized": (0.1782116568, 0.1003284138),
    "Linf_fit": (0.17813376, 0.07866721),
    "fit_at_L52": (0.1781338, 0.080639),
}
res = {}


def score(prof, tmax=13):
    d = np.concatenate([prof[2 * int(t)] - t12[t] for t in sorted(t12) if t <= tmax])
    return float(np.sqrt(np.mean(d ** 2))), float(np.max(np.abs(d)))


print("\n== Trotterized, U^dag applied before measurement (paper Sec. III/IV) ==")
for name, th in cands.items():
    prof = string_profiles(N, g, m, th, FLIP, dt, steps, undo=True)
    r5, mx5 = score(prof, 5); r13, mx13 = score(prof, 13)
    res[name] = prof
    print(f"{name:24s} th={th}: RMS(t1-5)={r5:.4f} max={mx5:.4f} | RMS(t1-13)={r13:.4f} max={mx13:.4f}")

print("\n== variants at L=6 angles ==")
th6 = cands["L6_digitized(fig6/7)"]
var = {
    "no U^dag (bundle frame)": dict(undo=False),
    "exact evolution, U^dag": dict(exact=True),
    "ansatz odd layer first": dict(first_parity=1),
    "ansatz sign -i": dict(sign=-1),
    "Trotter outer=even": dict(outer=0),
}
for vname, kw in var.items():
    prof = string_profiles(N, g, m, th6, FLIP, dt, steps, **({"undo": True} | kw))
    r5, mx5 = score(prof, 5); r13, mx13 = score(prof, 13)
    print(f"{vname:26s}: RMS(t1-5)={r5:.4f} max={mx5:.4f} | RMS(t1-13)={r13:.4f} max={mx13:.4f}")
    res["L6_" + vname] = prof

print("\n== arm A / arm B in the bundle's frame (no U^dag) ==")
ref = json.load(open(REF))
for arm, th in (("A", cands["armA_bundle"]), ("B", cands["armB_bundle"])):
    prof = string_profiles(N, g, m, th, FLIP, dt, [2, 4, 6, 8, 10], undo=False)
    dref = max(float(np.max(np.abs(prof[n] - np.array(ref[f"arm_{arm}"][str(n)]["subtracted"]))))
               for n in (2, 4, 6, 8, 10))
    r5, mx5 = score(prof, 5)
    print(f"arm {arm} no-U^dag: max|mine - reference.json| = {dref:.2e}; vs Tables I-V RMS={r5:.4f} max={mx5:.4f}")
    profu = string_profiles(N, g, m, th, FLIP, dt, [2, 4, 6, 8, 10], undo=True)
    r5u, mx5u = score(profu, 5)
    print(f"arm {arm} with U^dag : vs Tables I-V RMS={r5u:.4f} max={mx5u:.4f}")

print("\n== per-site detail, t=1 and t=5 ==")
for t in (1.0, 2.0, 3.0, 4.0, 5.0):
    n = int(2 * t)
    print(f"t={t}: table classical  ", np.round(t12[t], 4))
    print(f"      L6 + U^dag        ", np.round(res['L6_digitized(fig6/7)'][n], 4))
    print(f"      armA no U^dag     ", np.round(np.array(ref['arm_A'][str(n)]['subtracted']), 4))
    print(f"      L6 exact + U^dag  ", np.round(res['L6_exact evolution, U^dag'][n], 4))

print("\n== meson number (half sum) ==")
for t in sorted(t12):
    n = int(2 * t)
    print(f"t={t:4.1f}: table cl={t12[t].sum() / 2:.4f} hw={hw12[t].sum() / 2:.4f} | L6 Trotter={res['L6_digitized(fig6/7)'][n].sum() / 2:.4f}"
          f" L6 exact={res['L6_exact evolution, U^dag'][n].sum() / 2:.4f} | L6 noUdag={res['L6_no U^dag (bundle frame)'][n].sum() / 2:.4f}"
          f" | armA+Udag={res['armA_bundle'][n].sum() / 2:.4f}")

# symmetry of the table classical column (x<->13-x)
print("\n== reflection asymmetry in the table classical column (exact circuit is symmetric) ==")
for t in sorted(t12):
    v = t12[t]
    print(f"t={t:4.1f}: |v5-v8|={abs(v[5] - v[8]):.4f} |v6-v7|={abs(v[6] - v[7]):.4f} |v4-v9|={abs(v[4] - v[9]):.4f}")
json.dump({k: {str(n): list(map(float, v)) for n, v in p.items()} for k, p in res.items()},
          open("tables_check_profiles.json", "w"))
