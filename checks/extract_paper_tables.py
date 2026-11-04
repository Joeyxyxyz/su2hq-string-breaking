"""extract_paper_tables.py -- the published numbers of the reference experiment, from source.

A. N. Ciavarella, "String breaking in the heavy quark limit with scalable circuits",
Phys. Rev. D 111, 054501 (2025), arXiv:2411.05915v2 (CC BY 4.0). Appendix B, Tables
I-XIII: for a 12-site periodic lattice, g = 2, m = 1, a length-3 string, the
vacuum-subtracted expectation of P0,x P1,x+1 + P1,x P0,x+1 at t = 1..13: the
"Classical Simulation" column and the error-mitigated ibm_torino column (mean +- error).
Tables XIV-XVIII (104 sites, t = 1..5) are extracted as well.

The arXiv source tarball is checked against its sha256 before anything is read, and the
tables are parsed from main.tex; nothing in the tarball is executed.

Usage: python -I checks/extract_paper_tables.py <arXiv source tarball> <out_json>
  (tarball: https://arxiv.org/src/2411.05915v2, sha256 below)
"""

import hashlib
import io
import json
import re
import sys
import tarfile
from pathlib import Path

SRC_URL = "https://arxiv.org/src/2411.05915v2"
SRC_SHA256 = "131cd01db902bfe8016f0956ef66406ed29f8ab0a5cfffd9e07042958bbbae21"

ROW = re.compile(r"^\s*(\d+)\s*&\s*(-?\d+(?:\.\d+)?)\s*&\s*(-?\d+(?:\.\d+)?)\$\s*\\pm\s*\$(\d+(?:\.\d+)?)\s*\\\\")
CAP = re.compile(r"\\caption\{The expectation of .*? for \$t=(\d+(?:\.\d+)?)\$ displayed in Fig\.\s*\\ref\{(fig:[A-Za-z0-9]+)\}")


def main(tarball, out):
    data = Path(tarball).read_bytes()
    h = hashlib.sha256(data).hexdigest()
    if h != SRC_SHA256:
        raise SystemExit(f"source tarball sha256 {h} != pinned {SRC_SHA256}")
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        tex = tf.extractfile("main.tex").read().decode("utf-8")
    tables, rows = [], []
    for line in tex.splitlines():
        m = ROW.match(line)
        if m:
            rows.append(dict(x=int(m.group(1)), classical=float(m.group(2)),
                             ibm=float(m.group(3)), ibm_err=float(m.group(4))))
            continue
        c = CAP.search(line)
        if c and rows:
            tables.append(dict(t=float(c.group(1)), figure=c.group(2), n_sites=len(rows), rows=rows))
            rows = []
    twelve = [t for t in tables if t["n_sites"] == 12]
    big = [t for t in tables if t["n_sites"] == 104]
    if [t["t"] for t in twelve] != [float(k) for k in range(1, 14)] or [t["t"] for t in big] != [float(k) for k in range(1, 6)]:
        raise SystemExit(f"unexpected table set: {[(t['n_sites'], t['t']) for t in tables]}")
    rec = dict(
        source=dict(citation="A. N. Ciavarella, Phys. Rev. D 111, 054501 (2025); arXiv:2411.05915v2",
                    license="CC BY 4.0 (arXiv listing)", url=SRC_URL, sha256=SRC_SHA256, file="main.tex",
                    tables="Appendix B, Tables I-XIII (12 sites) and XIV-XVIII (104 sites)"),
        observable="vacuum-subtracted <P0,x P1,x+1 + P1,x P0,x+1>, string minus vacuum, both columns",
        setup=dict(g=2.0, m=1.0, dt=0.5, pbc=True, string_links_12=[6, 7, 8], string_links_104="30..70",
                   device="ibm_torino (IBM Heron)"),
        twelve_sites={f"{t['t']:.1f}": t["rows"] for t in twelve},
        hundred_four_sites={f"{t['t']:.1f}": t["rows"] for t in big})
    Path(out).write_text(json.dumps(rec, indent=1))
    print(f"extracted {len(twelve)} twelve-site tables (t=1..13) and {len(big)} 104-site tables (t=1..5) "
          f"from {SRC_URL} (sha256 ok) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
