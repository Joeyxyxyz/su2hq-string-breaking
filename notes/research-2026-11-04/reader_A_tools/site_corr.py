"""Shot-noise correlation between site estimates C_x (and D_x = C_x^str - C_x^vac)
from the exact noiseless distributions (no readout error), 8000 shots each.
Usage: python3 -I site_corr.py probs.json"""
import json
import math
import sys

N = 12
pr = json.load(open(sys.argv[1]))


def cov_matrix(p):
    ind = []
    for x in range(N):
        a, b = x, (x + 1) % N
        ind.append([((i >> a) & 1) != ((i >> b) & 1) for i in range(len(p))])
    mean = [sum(v for v, f in zip(p, ind[x]) if f) for x in range(N)]
    cov = [[0.0] * N for _ in range(N)]
    for x in range(N):
        for y in range(N):
            pxy = sum(v for v, f, g in zip(p, ind[x], ind[y]) if f and g)
            cov[x][y] = pxy - mean[x] * mean[y]
    return cov


for arm, n in (("A", 2), ("A", 6)):
    cs = cov_matrix(pr[f"{arm}_str_n{n}"])
    cv = cov_matrix(pr[f"{arm}_vac_n{n}"])
    cd = [[cs[x][y] + cv[x][y] for y in range(N)] for x in range(N)]
    sites = (4, 5, 6, 7, 8, 9)
    print(f"arm {arm} n={n}: correlation of D_x estimates (shot noise only)")
    print("      " + " ".join(f"x={y:<4d}" for y in sites))
    for x in sites:
        print(f"x={x:<3d} " + " ".join(
            f"{cd[x][y]/math.sqrt(cd[x][x]*cd[y][y]):+.3f} " for y in sites))
