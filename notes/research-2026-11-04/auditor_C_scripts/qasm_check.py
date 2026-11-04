"""Read the bundle's OpenQASM 3 files as DATA (own parser, small gate set),
simulate them noiselessly, compute logical 2Q depth / CX counts, and compare
with (i) my independent model of the paper and (ii) bundle/reference.json."""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from core import Model, string_profiles

QDIR, REF = sys.argv[1], sys.argv[2]
N = 12
GATE_RE = re.compile(r"^(sdg|rzz|rz|cx|x|h|s|barrier|c\[\d+\] = measure)(?=[\s(])\s*(\(([^)]*)\))?\s*(.*);$")


def parse(fn):
    ops = []
    in_gate_def = False
    for line in open(fn):
        line = line.strip()
        if not line or line.startswith(("OPENQASM", "include", "bit[", "qubit[")):
            continue
        if line.startswith("gate "):
            in_gate_def = True
            continue
        if in_gate_def:
            if line == "}":
                in_gate_def = False
            continue
        mm = GATE_RE.match(line)
        if not mm:
            raise ValueError(f"unparsed line in {fn}: {line}")
        name = mm.group(1)
        if name.startswith("c["):
            q = int(re.search(r"q\[(\d+)\]", line).group(1)); ops.append(("measure", None, (q,)))
            continue
        if name == "barrier":
            ops.append(("barrier", None, tuple(range(N)))); continue
        par = float(mm.group(3)) if mm.group(3) else None   # plain numeric literal only (no eval)
        qs = tuple(int(x) for x in re.findall(r"q\[(\d+)\]", mm.group(4)))
        ops.append((name, par, qs))
    return ops


def simulate(ops):
    psi = np.zeros(1 << N, complex); psi[0] = 1
    s = np.arange(1 << N)
    for name, par, qs in ops:
        if name in ("measure", "barrier"):
            continue
        if name == "x":
            psi = psi[s ^ (1 << qs[0])]
        elif name in ("h", "s", "sdg", "rz"):
            q = qs[0]; b = (s >> q) & 1
            if name == "h":
                partner = psi[s ^ (1 << q)]
                psi = np.where(b == 0, (psi + partner), (partner - psi)) / np.sqrt(2)
            elif name == "s":
                psi = psi * np.where(b == 1, 1j, 1)
            elif name == "sdg":
                psi = psi * np.where(b == 1, -1j, 1)
            else:  # rz(phi) = exp(-i phi Z/2)
                psi = psi * np.where(b == 0, np.exp(-1j * par / 2), np.exp(1j * par / 2))
        elif name == "cx":
            c, t = qs
            psi = np.where(((s >> c) & 1) == 1, psi[s ^ (1 << t)], psi)
        elif name == "rzz":  # exp(-i phi Z Z /2)
            a, b_ = qs
            par_ = ((s >> a) & 1) ^ ((s >> b_) & 1)
            psi = psi * np.where(par_ == 0, np.exp(-1j * par / 2), np.exp(1j * par / 2))
    return psi


def depth2q(ops):
    """ASAP layering of 2Q gates; rzz counted as its 2-CX definition."""
    level = [0] * N
    ncx = 0
    for name, par, qs in ops:
        if name == "cx":
            d = max(level[qs[0]], level[qs[1]]) + 1
            level[qs[0]] = level[qs[1]] = d; ncx += 1
        elif name == "rzz":
            d = max(level[qs[0]], level[qs[1]]) + 2
            level[qs[0]] = level[qs[1]] = d; ncx += 2
        elif name == "barrier":
            d = max(level); level = [d] * N
    return max(level), ncx


def walls(psi):
    p = np.abs(psi) ** 2; s = np.arange(1 << N)
    return np.array([p[((s >> x) & 1) != ((s >> ((x + 1) % N)) & 1)].sum() for x in range(N)])


ref = json.load(open(REF))
th = {"A": (0.116298, 0.248276), "B": (0.178684, 0.105872)}
M = Model(N, 2.0, 1.0)
print("circuit          2Q-depth  CX(+2/rzz)  N(8n+6)  16n+12")
for arm in ("A", "B"):
    for n in (2, 4, 6, 8, 10):
        ops_s = parse(f"{QDIR}/{arm}_str_n{n}.qasm"); ops_v = parse(f"{QDIR}/{arm}_vac_n{n}.qasm")
        d, ncx = depth2q(ops_s)
        ps, pv = simulate(ops_s), simulate(ops_v)
        # my model without U^dag (string), and with U^dag
        mine = M.U(M.basis((6, 7, 8)), th[arm])
        for _ in range(n):
            mine = M.trotter(mine, 0.5)
        ov_noU = abs(np.vdot(mine, ps))
        ov_U = abs(np.vdot(M.Udag(mine, th[arm]), ps))
        sub = walls(ps) - walls(pv)
        dref = np.max(np.abs(sub - np.array(ref[f"arm_{arm}"][str(n)]["subtracted"])))
        print(f"{arm}_str_n{n:<3d}      {d:5d}     {ncx:5d}     {12 * (8 * n + 6):5d}   {16 * n + 12:4d}"
              f"   |<model no Udag|qasm>|={ov_noU:.12f}  |<model WITH Udag|qasm>|={ov_U:.4f}"
              f"  max|qasm-ref.json|={dref:.1e}")
for n in (2, 4, 6, 8, 10):
    ops = parse(f"{QDIR}/A_mirror_n{n}.qasm"); d, ncx = depth2q(ops)
    psi = simulate(ops)
    print(f"A_mirror_n{n:<3d}    {d:5d}     {ncx:5d}   ideal P(all zeros)={abs(psi[0]) ** 2:.12f}  P(string 6,7,8)={abs(psi[(1 << 6) | (1 << 7) | (1 << 8)]) ** 2:.3e}")
ops = parse(f"{QDIR}/scram_n10.qasm"); d, ncx = depth2q(ops)
prof = walls(simulate(ops))
print(f"scram_n10        {d:5d}     {ncx:5d}   max|profile-ref|={np.max(np.abs(prof - np.array(ref['scrambled_n10']['profile']))):.1e}")
for nm in ["all_zeros", "cal_0", "cal_1"] + [f"walk_{k}" for k in range(N)]:
    ops = parse(f"{QDIR}/{nm}.qasm")
    xs = [qs[0] for (g, p, qs) in ops if g == "x"]
    meas = [qs[0] for (g, p, qs) in ops if g == "measure"]
    if nm.startswith("walk"):
        assert xs == [int(nm.split("_")[1])], nm
    assert meas == list(range(N)), nm
print("witness/cal circuits: X placement and full 12-qubit measurement as named: OK")
