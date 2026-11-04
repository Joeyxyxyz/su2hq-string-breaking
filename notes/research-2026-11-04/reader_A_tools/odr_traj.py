"""Does ODR-lite (divide D by sqrt(P_return of the all-zeros mirror)) recover the
exact D under a LOCAL noise model?  Pure-state Monte Carlo trajectories over the
bundle's own QASM (parsed as data, independent simulator).

ASSUMED noise model (illustrative, not a device model): after every CX and
after each of the two CX inside every RZZ, with probability p apply a uniformly
random non-identity two-qubit Pauli on that pair (= two-qubit depolarising
channel with error p); no 1q, idle or readout error.  String and vacuum use
common random numbers (same 2Q error locations); the mirror is independent.

Usage: python3 -I odr_traj.py <qasm_dir> <n_steps> <p> <n_traj> <out.json>
"""
import json
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qasmtool as qt  # noqa: E402

qd, n, p, T, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), \
    int(sys.argv[4]), sys.argv[5]
random.seed(1000 + 17 * n + int(p * 1e5))

D = qt.D


def two_q_locations(ops):
    locs = []
    for k, (name, qs, _) in enumerate(ops):
        if name == "cx":
            locs.append((k, qs, 1))
        elif name == "rzz":
            locs.append((k, qs, 2))
    return locs


def pauli(psi, q, which):
    # which: 1=X, 2=Y, 3=Z  (global phases dropped)
    if which in (1, 2):
        pm = qt.PERM_X[q]
        psi = [psi[j] for j in pm]
    if which in (2, 3):
        bt = qt.BIT[q]
        psi = [(-a if b else a) for a, b in zip(psi, bt)]
    return psi


def sample_errors(locs):
    err = {}
    for k, qs, mult in locs:
        for _ in range(mult):
            if random.random() < p:
                code = random.randrange(1, 16)   # 15 non-identity 2q Paulis
                err.setdefault(k, []).append((qs, code // 4, code % 4))
    return err


def run_traj(ops, err):
    psi = [0j] * D
    psi[0] = 1.0 + 0j
    for k, (name, qs, ang) in enumerate(ops):
        psi = qt.apply(psi, name, qs, ang)
        if k in err:
            for (a, b), pa, pb in err[k]:
                if pa:
                    psi = pauli(psi, a, pa)
                if pb:
                    psi = pauli(psi, b, pb)
    return qt.probs_of(psi)


ops_s, _ = qt.parse(os.path.join(qd, f"A_str_n{n}.qasm"))
ops_v, _ = qt.parse(os.path.join(qd, f"A_vac_n{n}.qasm"))
ops_m, _ = qt.parse(os.path.join(qd, f"A_mirror_n{n}.qasm"))
loc_s, loc_v, loc_m = two_q_locations(ops_s), two_q_locations(ops_v), \
    two_q_locations(ops_m)
assert [(q, m) for _, q, m in loc_s] == [(q, m) for _, q, m in loc_v]
off = len(ops_s) - len(ops_v)          # string has 3 extra leading X gates
assert off == 3 and all(ks == kv + off for (ks, _, _), (kv, _, _) in zip(loc_s, loc_v))

ideal_s = qt.charge_profile(qt.probs_of(qt.simulate(ops_s)))
ideal_v = qt.charge_profile(qt.probs_of(qt.simulate(ops_v)))
D_ideal = [a - b for a, b in zip(ideal_s, ideal_v)]

acc_s = [0.0] * qt.N
acc_v = [0.0] * qt.N
dsum = [0.0] * qt.N
dsq = [0.0] * qt.N
ret = []
noerr = 0
t0 = time.time()
for t in range(T):
    err_s = sample_errors(loc_s)
    if not err_s:
        noerr += 1
    err_v = {k - off: v for k, v in err_s.items()}
    ps = run_traj(ops_s, err_s)
    pv = run_traj(ops_v, err_v)
    cs, cv = qt.charge_profile(ps), qt.charge_profile(pv)
    for x in range(qt.N):
        acc_s[x] += cs[x]
        acc_v[x] += cv[x]
        d = cs[x] - cv[x]
        dsum[x] += d
        dsq[x] += d * d
    pm = run_traj(ops_m, sample_errors(loc_m))
    ret.append(pm[0])
    if (t + 1) % 50 == 0:
        print(f"n={n} p={p} traj {t+1}/{T}  {time.time()-t0:.0f}s", flush=True)

Dn = [dsum[x] / T for x in range(qt.N)]
Dse = [math.sqrt(max(0.0, dsq[x] / T - Dn[x] ** 2) / T) for x in range(qt.N)]
Pret = sum(ret) / T
Pret_se = math.sqrt(sum((r - Pret) ** 2 for r in ret) / (T - 1) / T)
f = max(0.05, math.sqrt(Pret))
res = dict(n=n, p=p, T=T, cx_equiv_fwd=sum(m for _, _, m in loc_s),
           cx_equiv_mirror=sum(m for _, _, m in loc_m),
           frac_traj_without_error_fwd=noerr / T,
           P_return=Pret, P_return_se=Pret_se, f=f,
           D_ideal=D_ideal, D_noisy=Dn, D_noisy_se=Dse,
           local_decay={x: Dn[x] / D_ideal[x] for x in (5, 6, 7, 8)},
           rescaled={x: Dn[x] / f for x in (5, 6, 7, 8)})
json.dump(res, open(out, "w"), indent=1)
print(json.dumps({k: res[k] for k in ("n", "p", "T", "cx_equiv_fwd",
                                       "cx_equiv_mirror",
                                       "frac_traj_without_error_fwd",
                                       "P_return", "P_return_se", "f",
                                       "local_decay", "rescaled")}, indent=1))
for x in (5, 6, 7, 8):
    print(f"x={x}: D_ideal={D_ideal[x]:.4f} D_noisy={Dn[x]:.4f}+-{Dse[x]:.4f} "
          f"ratio={Dn[x]/D_ideal[x]:.3f}  sqrt(P_ret)={math.sqrt(Pret):.3f} "
          f"rescaled={Dn[x]/f:.3f}")
