"""compare_trees.py -- byte-for-byte comparison of two directory trees.

Usage: python -I checks/compare_trees.py <expected_dir> <actual_dir> <out_json> [--allow-diff NAME ...]
Exit 0 when every file in <expected_dir> exists in <actual_dir> with identical bytes
(except the relative paths named with --allow-diff) and <actual_dir> has no extra files.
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("expected")
    ap.add_argument("actual")
    ap.add_argument("out")
    ap.add_argument("--allow-diff", nargs="*", default=[])
    a = ap.parse_args()
    e, g = tree(a.expected), tree(a.actual)
    same = sorted(k for k in e if k in g and e[k] == g[k])
    diff = sorted(k for k in e if k in g and e[k] != g[k])
    missing = sorted(set(e) - set(g))
    extra = sorted(set(g) - set(e))
    unexpected = [k for k in diff if k not in a.allow_diff]
    ok = not unexpected and not missing and not extra
    rep = dict(expected=str(a.expected), actual=str(a.actual), n_expected=len(e), identical=len(same),
               differing=diff, allowed_to_differ=a.allow_diff, missing=missing, extra=extra, passed=ok,
               sha256_expected=e, sha256_actual=g)
    Path(a.out).write_text(json.dumps(rep, indent=1))
    print(f"compare {a.actual} vs {a.expected}: {len(same)}/{len(e)} byte-identical; "
          f"differing {diff or 'none'} (allowed: {a.allow_diff or 'none'}); missing {missing or 'none'}; "
          f"extra {extra or 'none'} -> {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
