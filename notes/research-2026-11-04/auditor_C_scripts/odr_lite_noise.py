"""Toy noise study of the bundle's 'ODR-lite' (divide vacuum-subtracted
profile by sqrt(P_return of the double-depth mirror), floor 0.05).
Monte-Carlo stochastic Pauli noise: after every CX (rzz = 2 CX) a uniformly
random non-identity 2-qubit Pauli with probability p.  The circuits are the
bundle's own QASM files, read as data with my own parser (no bundle code)."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

QDIR = sys.argv[1]
p_err = float(sys.argv[2]) if len(sys.argv) > 2 else 0.003
NTRAJ = int(sys.argv[3]) if len(sys.argv) > 3 else 200
N = 12
S = np.arange(1 << N)
BIT = [(S >> q) & 1 for q in range(N)]
FLIPIDX = [S ^ (1 << q) for q in range(N)]
GATE_RE = re.compile(r"^(sdg|rzz|rz|cx|x|h|s|barrier|c\[\d+\] = measure)(?=[\s(])\s*(\(([^)]*)\))?\s*(.*);$")


def parse(fn):
    ops, ingate = [], False
    for line in open(fn):
        line = line.strip()
        if not line or line.startswith(("OPENQASM", "include", "bit[", "qubit[")):
            continue
        if line.startswith("gate "):
            ingate = True; continue
        if ingate:
            if line == "}":
                ingate = False
            continue
        mm = GATE_RE.match(line)
        name = mm.group(1)
        if name.startswith("c[") or name == "barrier":
            continue
        par = float(mm.group(3)) if mm.group(3) else None
        qs = tuple(int(x) for x in re.findall(r"q\[(\d+)\]", mm.group(4)))
        if name == "rzz":                       # expand to cx rz cx
            a, b = qs
            ops += [("cx", None, (a, b)), ("rz", par, (b,)), ("cx", None, (a, b))]
        else:
            ops.append((name, par, qs))
    return ops


def pauli(psi, q, k):
    if k == 1:   # X
        return psi[FLIPIDX[q]]
    if k == 3:   # Z
        return psi * (1 - 2 * BIT[q])
    if k == 2:   # Y = i X Z
        return 1j * (psi * (1 - 2 * BIT[q]))[FLIPIDX[q]]
    return psi


def run(ops, rng, noisy):
    psi = np.zeros(1 << N, complex); psi[0] = 1
    for name, par, qs in ops:
        if name == "x":
            psi = psi[FLIPIDX[qs[0]]]
        elif name == "h":
            q = qs[0]; partner = psi[FLIPIDX[q]]
            psi = np.where(BIT[q] == 0, psi + partner, partner - psi) / np.sqrt(2)
        elif name == "s":
            psi = psi * np.where(BIT[qs[0]] == 1, 1j, 1)
        elif name == "sdg":
            psi = psi * np.where(BIT[qs[0]] == 1, -1j, 1)
        elif name == "rz":
            psi = psi * np.where(BIT[qs[0]] == 0, np.exp(-0.5j * par), np.exp(0.5j * par))
        elif name == "cx":
            c, t = qs
            psi = np.where(BIT[c] == 1, psi[FLIPIDX[t]], psi)
            if noisy and rng.random() < p_err:
                k = rng.integers(1, 16)
                psi = pauli(pauli(psi, c, k % 4), t, k // 4)
    return np.abs(psi) ** 2


def walls(prob):
    return np.array([prob[BIT[x] != BIT[(x + 1) % N]].sum() for x in range(N)])


rng = np.random.default_rng(12345)
res = {}
for n in (2, 6, 10):
    o_s, o_v, o_m = (parse(f"{QDIR}/B_str_n{n}.qasm"), parse(f"{QDIR}/B_vac_n{n}.qasm"),
                     parse(f"{QDIR}/A_mirror_n{n}.qasm"))
    ideal = walls(run(o_s, rng, False)) - walls(run(o_v, rng, False))
    ws = np.mean([walls(run(o_s, rng, True)) for _ in range(NTRAJ)], axis=0)
    wv = np.mean([walls(run(o_v, rng, True)) for _ in range(NTRAJ)], axis=0)
    pr = np.mean([run(o_m, rng, True)[0] for _ in range(NTRAJ)])
    noisy = ws - wv
    f = max(0.05, np.sqrt(pr))
    att = noisy[[5, 6, 7, 8]] / ideal[[5, 6, 7, 8]]
    res[n] = dict(ideal=ideal.tolist(), noisy=noisy.tolist(), P_return=pr, factor=f)
    print(f"n={n:2d} (t={n / 2:.0f}) p={p_err}: P_return(mirror)={pr:.3f}  sqrt={np.sqrt(pr):.3f}"
          f" | actual attenuation D_noisy/D_ideal at x=5,6,7,8: {np.round(att, 3)}"
          f" | ODR-lite rescaled/ideal: {np.round(att / f, 3)}")
    sys.stdout.flush()
json.dump(res, open(f"odr_lite_noise_p{p_err}.json", "w"), indent=1)
