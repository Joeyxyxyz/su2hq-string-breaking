"""compare_trees.py -- byte-for-byte comparison of two directory trees.

Usage: python -I checks/compare_trees.py <expected_dir> <actual_dir> <out_json> [--allow-diff NAME ...]
                                         [--numeric-json NAME ... [--tol TOL]]
Exit 0 when every file in <expected_dir> exists in <actual_dir> with identical bytes
(except the relative paths named with --allow-diff) and <actual_dir> has no extra files.
A JSON file named with --numeric-json may differ in bytes if it has the same structure, the same
strings and booleans, and numbers within TOL (default 1e-12) of the expected ones.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path


def tree(d):
    d = Path(d)
    return {str(p.relative_to(d)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(d.rglob("*")) if p.is_file()}


def num_diff(x, y):
    """|x - y|, with two NaNs equal and any other NaN or infinite difference infinite (as compare_results.py)."""
    if x == y or (x != x and y != y):
        return 0.0
    d = abs(float(x) - float(y))
    return d if d == d else float("inf")


def json_max_diff(a, b):
    """Largest |difference| between the numbers of two parsed JSON values; None if they differ in
    structure, keys, strings or booleans. A NaN against a number counts as an infinite difference."""
    if isinstance(a, bool) or isinstance(b, bool) or not isinstance(a, (int, float)):
        if type(a) is not type(b):
            return None
        if isinstance(a, dict):
            if list(a) != list(b):
                return None
            parts = [json_max_diff(a[k], b[k]) for k in a]
        elif isinstance(a, list):
            if len(a) != len(b):
                return None
            parts = [json_max_diff(x, y) for x, y in zip(a, b)]
        else:
            return 0.0 if a == b else None
        return None if None in parts else max(parts, default=0.0)
    if isinstance(b, bool) or not isinstance(b, (int, float)):
        return None
    return num_diff(a, b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("expected")
    ap.add_argument("actual")
    ap.add_argument("out")
    ap.add_argument("--allow-diff", nargs="*", default=[])
    ap.add_argument("--numeric-json", nargs="*", default=[])
    ap.add_argument("--tol", type=float, default=1e-12)
    a = ap.parse_args()
    e, g = tree(a.expected), tree(a.actual)
    same = sorted(k for k in e if k in g and e[k] == g[k])
    diff = sorted(k for k in e if k in g and e[k] != g[k])
    missing = sorted(set(e) - set(g))
    extra = sorted(set(g) - set(e))
    numeric = {}
    for k in diff:
        if k in a.numeric_json:
            numeric[k] = json_max_diff(json.loads((Path(a.expected) / k).read_text()),
                                       json.loads((Path(a.actual) / k).read_text()))
    unexpected = [k for k in diff if k not in a.allow_diff
                  and not (numeric.get(k) is not None and numeric[k] <= a.tol)]
    ok = not unexpected and not missing and not extra
    rep = dict(expected=str(a.expected), actual=str(a.actual), n_expected=len(e), identical=len(same),
               differing=diff, allowed_to_differ=a.allow_diff, numeric_json_max_abs_diff=numeric,
               numeric_tol=a.tol, missing=missing, extra=extra, passed=ok,
               sha256_expected=e, sha256_actual=g)
    Path(a.out).write_text(json.dumps(rep, indent=1))
    print(f"compare {a.actual} vs {a.expected}: {len(same)}/{len(e)} byte-identical; "
          f"differing {diff or 'none'} (allowed: {a.allow_diff or 'none'}"
          + "".join(f"; {k} numerically within {a.tol:g}: max |diff| {v:.2g}" if v is not None and v <= a.tol
                    else f"; {k} NOT numerically equal" for k, v in numeric.items())
          + f"); missing {missing or 'none'}; "
          f"extra {extra or 'none'} -> {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
