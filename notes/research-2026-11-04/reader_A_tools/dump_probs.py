"""Noiseless output distributions of selected bundle circuits (independent
simulator, QASM parsed as data).  Usage:
  python3 -I dump_probs.py <qasm_dir> <out.json> name1 name2 ..."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qasmtool as qt  # noqa: E402

qd, out = sys.argv[1], sys.argv[2]
res = {}
for name in sys.argv[3:]:
    ops, meas = qt.parse(os.path.join(qd, name + ".qasm"))
    assert all(c == q for c, q in meas)
    res[name] = qt.probs_of(qt.simulate(ops))
    print(name, "done", flush=True)
json.dump(res, open(out, "w"))
