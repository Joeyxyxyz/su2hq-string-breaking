"""Independent, minimal OpenQASM-3 reader + pure-Python 12-qubit statevector
simulator, written for auditing the su2hq bundle.  It never imports or runs any
bundle code: QASM files are parsed as text with a whitelist of gate names and
float() for angles (no eval).  Usage:

  python3 -I qasmtool.py counts  <qasm files...>
  python3 -I qasmtool.py profile <qasm file>        (noiseless C_x profile)
"""
import cmath
import math
import re
import sys

N = 12
D = 1 << N

RE_Q = re.compile(r"q\[(\d+)\]")
RE_1Q = re.compile(r"^(x|h|s|sdg)\s+q\[(\d+)\];$")
RE_RZ = re.compile(r"^rz\(([-+0-9.eE]+)\)\s+q\[(\d+)\];$")
RE_CX = re.compile(r"^cx\s+q\[(\d+)\],\s*q\[(\d+)\];$")
RE_RZZ = re.compile(r"^rzz\(([-+0-9.eE]+)\)\s+q\[(\d+)\],\s*q\[(\d+)\];$")
RE_MEAS = re.compile(r"^c\[(\d+)\]\s*=\s*measure\s+q\[(\d+)\];$")
RE_BAR = re.compile(r"^barrier\s+(.*);$")

RZZ_DEF = ["gate rzz(p0) _gate_q_0, _gate_q_1 {",
           "cx _gate_q_0, _gate_q_1;",
           "rz(p0) _gate_q_1;",
           "cx _gate_q_0, _gate_q_1;",
           "}"]


def parse(path):
    ops = []
    meas = []
    lines = [l.strip() for l in open(path, encoding="ascii")]
    i = 0
    while i < len(lines):
        l = lines[i]
        i += 1
        if not l or l.startswith("//"):
            continue
        if l in ("OPENQASM 3.0;", 'include "stdgates.inc";', "bit[12] c;",
                 "qubit[12] q;"):
            continue
        if l.startswith("gate rzz"):
            body = lines[i - 1:i + 4]
            if body != RZZ_DEF:
                raise ValueError(f"{path}: unexpected rzz definition {body}")
            i += 4
            continue
        m = RE_1Q.match(l)
        if m:
            ops.append((m.group(1), (int(m.group(2)),), None))
            continue
        m = RE_RZ.match(l)
        if m:
            ops.append(("rz", (int(m.group(2)),), float(m.group(1))))
            continue
        m = RE_CX.match(l)
        if m:
            ops.append(("cx", (int(m.group(1)), int(m.group(2))), None))
            continue
        m = RE_RZZ.match(l)
        if m:
            ops.append(("rzz", (int(m.group(2)), int(m.group(3))),
                        float(m.group(1))))
            continue
        m = RE_MEAS.match(l)
        if m:
            meas.append((int(m.group(1)), int(m.group(2))))
            continue
        m = RE_BAR.match(l)
        if m:
            qs = tuple(int(x) for x in RE_Q.findall(m.group(1)))
            ops.append(("barrier", qs, None))
            continue
        raise ValueError(f"{path}: unrecognised line {l!r}")
    return ops, meas


def stats(ops):
    cnt = {}
    lvl = [0] * N           # 2Q (CX-equivalent) depth per qubit
    lvl_raw = [0] * N       # 2Q depth counting rzz as ONE gate
    for name, qs, _ in ops:
        cnt[name] = cnt.get(name, 0) + 1
        if name == "cx":
            a, b = qs
            v = max(lvl[a], lvl[b]) + 1
            lvl[a] = lvl[b] = v
            v = max(lvl_raw[a], lvl_raw[b]) + 1
            lvl_raw[a] = lvl_raw[b] = v
        elif name == "rzz":
            a, b = qs
            v = max(lvl[a], lvl[b]) + 2
            lvl[a] = lvl[b] = v
            v = max(lvl_raw[a], lvl_raw[b]) + 1
            lvl_raw[a] = lvl_raw[b] = v
        elif name == "barrier":
            v = max(lvl[q] for q in qs)
            for q in qs:
                lvl[q] = v
            v = max(lvl_raw[q] for q in qs)
            for q in qs:
                lvl_raw[q] = v
    cx_equiv = cnt.get("cx", 0) + 2 * cnt.get("rzz", 0)
    return cnt, cx_equiv, max(lvl), max(lvl_raw)


# ---------------------------------------------------------------- simulator
BIT = [[(i >> q) & 1 for i in range(D)] for q in range(N)]
PERM_X = [[i ^ (1 << q) for i in range(D)] for q in range(N)]
LO = [[i for i in range(D) if not (i >> q) & 1] for q in range(N)]
_PERM_CX = {}
_PAR = {}
R2 = 1.0 / math.sqrt(2.0)


def perm_cx(c, t):
    k = (c, t)
    if k not in _PERM_CX:
        mc, mt = 1 << c, 1 << t
        _PERM_CX[k] = [(i ^ mt) if (i & mc) else i for i in range(D)]
    return _PERM_CX[k]


def parity(a, b):
    k = (a, b)
    if k not in _PAR:
        _PAR[k] = [BIT[a][i] ^ BIT[b][i] for i in range(D)]
    return _PAR[k]


def apply(psi, name, qs, ang):
    if name == "x":
        p = PERM_X[qs[0]]
        return [psi[j] for j in p]
    if name == "cx":
        p = perm_cx(*qs)
        return [psi[j] for j in p]
    if name == "h":
        q = qs[0]
        m = 1 << q
        out = psi[:]
        for i in LO[q]:
            a = psi[i]
            b = psi[i | m]
            out[i] = (a + b) * R2
            out[i | m] = (a - b) * R2
        return out
    if name in ("s", "sdg", "rz"):
        q = qs[0]
        if name == "s":
            ph = (1.0, 1j)
        elif name == "sdg":
            ph = (1.0, -1j)
        else:
            ph = (cmath.exp(-0.5j * ang), cmath.exp(0.5j * ang))
        bt = BIT[q]
        return [a * ph[b] for a, b in zip(psi, bt)]
    if name == "rzz":
        ph = (cmath.exp(-0.5j * ang), cmath.exp(0.5j * ang))
        pt = parity(*qs)
        return [a * ph[b] for a, b in zip(psi, pt)]
    if name == "barrier":
        return psi
    raise ValueError(name)


def simulate(ops, psi=None):
    if psi is None:
        psi = [0j] * D
        psi[0] = 1.0 + 0j
    for name, qs, ang in ops:
        psi = apply(psi, name, qs, ang)
    return psi


def probs_of(psi):
    return [(a.real * a.real + a.imag * a.imag) for a in psi]


def charge_profile(pr, meas=None):
    # meas: list of (clbit, qubit); profile is over LINKS = clbits
    # (identity map in this bundle, checked by caller)
    out = []
    for x in range(N):
        a, b = BIT[x], BIT[(x + 1) % N]
        out.append(sum(p for p, u, v in zip(pr, a, b) if u != v))
    return out


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "counts":
        for path in sys.argv[2:]:
            ops, meas = parse(path)
            cnt, cxe, d2, d2raw = stats(ops)
            ident = all(c == q for c, q in meas) and len(meas) == N
            print(f"{path.split('/')[-1]:20s} cx={cnt.get('cx',0):5d} "
                  f"rzz={cnt.get('rzz',0):4d} CXequiv={cxe:5d} "
                  f"2Qdepth(rzz=2)={d2:4d} 2Qdepth(rzz=1)={d2raw:4d} "
                  f"1q={sum(v for k,v in cnt.items() if k in ('x','h','s','sdg','rz')):5d} "
                  f"barriers={cnt.get('barrier',0)} meas={len(meas)} "
                  f"meas_identity={ident}")
    elif cmd == "profile":
        path = sys.argv[2]
        ops, meas = parse(path)
        pr = probs_of(simulate(ops))
        prof = charge_profile(pr)
        print(" ".join(f"{v:.6f}" for v in prof))
        print("P(all-zeros)=%.6f" % pr[0])
