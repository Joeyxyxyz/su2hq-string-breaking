"""compare_armN_results.py -- armN.py as received and the refined analyze-armN must agree.

Compares every number armN.py writes per alpha and t (interior, boundary, their errors, the exact
values) and its verdict block with the refined runner's results_armN.json ("per_alpha" and
"armN_py_rule_without_odr_lite"), on the same counts, in a folder without physics_counts.json (so
armN.py applies no ODR-lite either). The exact values come from two reference files (the shipped one
and the regenerated one), which agree to rounding, hence the tolerance. A NaN against a number counts
as an infinite difference.

Usage: python -I checks/compare_armN_results.py <asis_results_armN.json> <refined_results_armN.json> <out_json>
                                                [--tol 1e-12]
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_trees import num_diff  # noqa: E402

FIELDS = ("interior", "interior_err", "boundary", "boundary_err", "exact_interior", "exact_boundary")
VERDICT = ("monotone", "null_consistent_ref", "boundary_pinned", "interior_drop", "boundary_drop",
           "selectivity_ratio", "overall")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("asis")
    ap.add_argument("refined")
    ap.add_argument("out")
    ap.add_argument("--tol", type=float, default=1e-12)
    a = ap.parse_args()
    A, B = json.loads(Path(a.asis).read_text()), json.loads(Path(a.refined).read_text())
    worst, n, missing = 0.0, 0, []
    for k, rows in A["per_alpha"].items():
        for nstr, row in rows.items():
            t = f"t={int(nstr) * 0.5:.1f}"
            other = B["per_alpha"].get(k, {}).get(t)
            if other is None:
                missing.append(f"{k} {t}")
                continue
            for f in FIELDS:
                worst = max(worst, num_diff(row[f], other[f]))
                n += 1
    vd = {}
    for f in VERDICT:
        x, y = A["verdict"][f], B["armN_py_rule_without_odr_lite"][f]
        vd[f] = (num_diff(x, y) <= a.tol) if isinstance(x, float) else (x == y)
    ok = not missing and n == 5 * 3 * len(FIELDS) and worst <= a.tol and all(vd.values())
    Path(a.out).write_text(json.dumps(dict(numbers_compared=n, max_abs_diff=worst, tol=a.tol, missing=missing,
                                           verdict_fields_equal=vd, passed=ok), indent=1))
    print(f"armN.py as received vs refined analyze-armN: {n} numbers, max |diff| {worst:.2g} (tol {a.tol:g}); "
          f"verdict fields equal: {all(vd.values())} -> {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
