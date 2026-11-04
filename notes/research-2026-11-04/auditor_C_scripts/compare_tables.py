"""Entry-by-entry comparison of reader A's and reader B's table transcriptions
(as returned in their JSON) against the arXiv v2 LaTeX source; plus counts of
hardware entries printed as exactly 0.0 / -0.0."""
import sys, re, json

tex_tabs = json.load(open(sys.argv[1]))
labels = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII",
          "XIV", "XV", "XVI", "XVII", "XVIII"]
tex = {lab: [(r[0], r[1], r[2], r[3]) for r in t["rows"]] for lab, t in zip(labels, tex_tabs)}


def load(fn, pat):
    out = {}
    for line in open(fn):
        line = line.strip()
        if not line:
            continue
        lab, body = line.split("|", 1)
        rows = [(int(m.group(1)), m.group(2), m.group(3), m.group(4)) for m in re.finditer(pat, body)]
        out[lab] = rows
    return out


A = load(sys.argv[2], r"(\d+):\s*(-?[0-9.]+)\s*\|\s*(-?[0-9.]+)\+-(-?[0-9.]+)")
B = load(sys.argv[3], r"(\d+):(-?[0-9.]+)\|(-?[0-9.]+)\+/-(-?[0-9.]+)")
nd = 0
for lab in labels:
    t, a, b = tex[lab], A[lab], B[lab]
    if not (len(t) == len(a) == len(b)):
        print(f"Table {lab}: row-count mismatch tex={len(t)} A={len(a)} B={len(b)}"); nd += 1
    for rt, ra, rb in zip(t, a, b):
        for k, name in ((1, "classical"), (2, "hardware"), (3, "error")):
            vt, va, vb = rt[k], ra[k], rb[k]
            if not (rt[0] == ra[0] == rb[0]) or not (float(vt) == float(va) == float(vb)) or not (vt == va == vb):
                print(f"Table {lab} x={rt[0]} {name}: tex={vt} A={va} B={vb}"); nd += 1
print("total mismatches:", nd, "| entries compared:", sum(3 * len(tex[l]) for l in labels))
for lab in labels:
    z = [r[0] for r in tex[lab] if r[2] in ("0.0", "-0.0")]
    print(f"Table {lab}: hardware entries printed exactly 0.0/-0.0: {len(z)} of {len(tex[lab])}  x={z if len(z) < 30 else '...'}")
