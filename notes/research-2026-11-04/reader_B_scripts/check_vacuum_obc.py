"""My own check: OBC staggered lattice with 2L sites -> 2L-1 links (qubits); missing outer links treated as unexcited (0).
Mass term counts quarks on all 2L sites (site j has a quark iff exactly one of its adjacent links is excited)."""
import math, sys
sys.path.insert(0, sys.argv[1])
from check_vacuum_obs import lanczos_ground

def build(L, g, m):
    N = 2*L - 1; dim = 1 << N
    a0, a1 = 1/math.sqrt(2), 1/(2*math.sqrt(2))
    diag = [0.0]*dim; off = [[] for _ in range(dim)]
    for s in range(dim):
        b = [0] + [(s >> q) & 1 for q in range(N)] + [0]   # padded with outer unexcited links
        d = sum(3/8*g*g*b[q+1] for q in range(N))
        d += m*sum(1 for j in range(N+1) if b[j] != b[j+1])  # 2L sites
        diag[s] = d
        for t in range(N):
            cl, cr = b[t], b[t+2]
            if cl == 0 and cr == 0: off[s].append((s ^ (1 << t), a0))
            elif cl == 1 and cr == 1: off[s].append((s ^ (1 << t), a1))
    def mv(v):
        out = [diag[i]*v[i] for i in range(dim)]
        for s in range(dim):
            vs = v[s]
            if vs == 0.0: continue
            for t, a in off[s]: out[t] += a*vs
        return out
    return mv, dim, N

if __name__ == '__main__':
    L = 4
    fig3 = {(2.0, 1.0): 0.040752, (1.0, 1.0): 0.017607, (1.5, 0.5): 0.053179, (2.0, 0.1): 0.102717, (1.0, 2.0): 0.007116}
    fig4 = {(2.0, 1.0): 0.05433, (1.0, 1.0): 0.093837, (1.5, 0.5): 0.125962, (2.0, 0.1): 0.136888, (1.0, 2.0): 0.037945}
    for (g, m) in fig3:
        mv, dim, N = build(L, g, m)
        E0, gs = lanczos_ground(mv, dim, iters=100)
        el = 0.0; dw = 0.0
        for s in range(dim):
            p = gs[s]**2
            b = [0] + [(s >> q) & 1 for q in range(N)] + [0]
            el += p*sum(3/8*g*g*b[q+1] for q in range(N))
            dw += p*sum(1 for j in range(N+1) if b[j] != b[j+1])
        print(f'OBC L={L} links={N} g={g} m={m}: E0={E0:.8f} <H_E>/(2L)={el/(2*L):.6f} (Fig3 {fig3[(g,m)]})  <#q>/(2L)={dw/(2*L):.6f} (Fig4 {fig4[(g,m)]})')
