"""My own check: is Fig.10 (20-site classical simulation) exact time evolution or Trotterized (dt=0.5)?
Uses a 12- or 14-qubit ring (finite-size effects small at early times)."""
import sys
N = int(sys.argv[1])
sys.argv = [sys.argv[0], str(N)]
sys.path.insert(0, sys.argv[0].rsplit('/', 1)[0])
import check_L12 as C
th0, th1 = 0.178211657, 0.100328414   # L=10 optimum (20 staggered sites)
S = [N//2-1, N//2, N//2+1]
fig10 = {1: 1.04180291, 2: 1.15505136, 3: 1.30888128, 4: 1.46494864, 5: 1.58449177, 6: 1.63933038}
def series(exact):
    out = {}
    for init in (S, []):
        st = [0j]*C.dim; idx = 0
        for q in init: idx |= 1 << q
        st[idx] = 1
        st = C.U(st, th0, th1)
        vals = []
        for n in range(1, 7):
            st = C.exact_step(st, 0.5, sub=10, order=12) if exact else C.trotter(st, 0.5)
            vals.append(sum(C.domain_walls(C.Udag(st, th0, th1)))/2)
        out[tuple(init)] = vals
    return out[tuple(S)], out[()]
for exact in (False, True):
    s, v = series(exact)
    print(f'N={N} exact={exact}: ' + '  '.join(f't={0.5*n:.1f}: raw={s[n-1]:.5f} vac-sub={s[n-1]-v[n-1]:.5f} (Fig10 {fig10[n]:.5f})' for n in range(1, 7)), flush=True)
