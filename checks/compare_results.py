"""compare_results.py -- the as-received and the refined analysis must agree.

Compares two results.json files (as-received runner vs refined runner) on every field the
as-received runner writes: per-arm subtracted/err/exact/rescaled/max_abs_z/rescaled_max_abs_z,
mirror_return, scrambled profile/err/chi2. Optionally (--counts DIR_A DIR_B) requires the raw
witness and physics counts files to be byte-identical too.

Usage: python -I checks/compare_results.py <asis_results.json> <refined_results.json> <out_json>
                                           [--counts <asis_dir> <refined_dir>]
"""

import argparse
import json
import sys
from pathlib import Path


def flat(x, prefix=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, f"{prefix}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flat(v, f"{prefix}[{i}]")
    else:
        yield prefix, x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("asis")
    ap.add_argument("refined")
    ap.add_argument("out")
    ap.add_argument("--counts", nargs=2, default=None)
    a = ap.parse_args()
    A = json.loads(Path(a.asis).read_text())
    B = json.loads(Path(a.refined).read_text())
    fa = dict(flat(A))
    fb = dict(flat(B))
    shared = [k for k in fa if k in fb]
    missing = [k for k in fa if k not in fb]
    worst, worst_key = 0.0, None
    for k in shared:
        x, y = fa[k], fb[k]
        if isinstance(x, (int, float)) and isinstance(y, (int, float)):
            x, y = float(x), float(y)
            # equal values (NaN in both included) differ by 0; any other NaN or inf counts as infinite
            d = 0.0 if x == y or (x != x and y != y) else abs(x - y)
            if d != d:
                d = float("inf")
            if d > worst:
                worst, worst_key = d, k
        elif x != y:
            worst, worst_key = float("inf"), k
    rep = dict(asis=a.asis, refined=a.refined, n_fields=len(fa), n_shared=len(shared),
               missing_in_refined=missing, max_abs_diff=worst, max_abs_diff_field=worst_key)
    ok = not missing and worst == 0.0
    if a.counts:
        same = {}
        for f in ("witness_counts.json", "physics_counts.json"):
            same[f] = (Path(a.counts[0]) / f).read_bytes() == (Path(a.counts[1]) / f).read_bytes()
        rep["counts_byte_identical"] = same
        ok = ok and all(same.values())
    rep["passed"] = ok
    Path(a.out).write_text(json.dumps(rep, indent=1))
    print(f"as-received vs refined analysis: {len(shared)}/{len(fa)} fields shared, max |diff| = {worst}"
          f"{' at ' + worst_key if worst_key else ''}"
          f"{'; counts identical ' + str(rep['counts_byte_identical']) if a.counts else ''} -> "
          f"{'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
