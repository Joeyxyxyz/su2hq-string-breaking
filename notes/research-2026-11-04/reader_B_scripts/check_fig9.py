import sys
N = int(sys.argv[1])
sys.argv = [sys.argv[0], str(N)]
sys.path.insert(0, sys.argv[0].rsplit('/', 1)[0])
import check_L12 as C
th0, th1 = 0.178211657, 0.100328414
fig9_p1 = {1: 1.00011096, 2: 1.00051124, 3: 1.00056166}
fig9_dw = {1: 1.00015963, 2: 1.00033186, 3: 1.00010501}
def ones(state):
    out = 0.0
    for s in range(C.dim):
        p = abs(state[s])**2
        if p > 1e-18: out += p*sum(C.bits[s])
    return out
res = {}
for init in ([N//2], []):
    st = [0j]*C.dim; idx = 0
    for q in init: idx |= 1 << q
    st[idx] = 1
    st = C.U(st, th0, th1); vals = []
    for n in range(1, 4):
        st = C.exact_step(st, 0.5, sub=10, order=12)
        r = C.Udag(st, th0, th1)
        vals.append((ones(r), sum(C.domain_walls(r))/2))
    res[len(init)] = vals
for n in range(1, 4):
    (p1s, dws), (p1v, dwv) = res[1][n-1], res[0][n-1]
    print(f'N={N} t={0.5*n}: sumP1 raw={p1s:.8f} vac-sub={p1s-p1v:.8f} (Fig9 {fig9_p1[n]:.8f}) | sum dw/2 raw={dws:.8f} vac-sub={dws-dwv:.8f} (Fig9 {fig9_dw[n]:.8f})', flush=True)
