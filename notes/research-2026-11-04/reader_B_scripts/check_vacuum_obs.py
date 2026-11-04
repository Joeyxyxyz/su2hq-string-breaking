"""My own pure-python check: vacuum expectation values of the qubit Hamiltonian Eq.(2) for N qubits,
PBC or OBC, compared with digitized points of Figs. 3 and 4 (4 physical sites)."""
import math, random, sys

def matvec_factory(N, g, m, pbc=True):
    a0, a1 = 1/math.sqrt(2), 1/(2*math.sqrt(2))
    dim = 1 << N
    diag = [0.0]*dim; off = [[] for _ in range(dim)]
    links = range(N) if pbc else range(N)
    for s in range(dim):
        b = [(s >> q) & 1 for q in range(N)]
        d = sum(3/8*g*g*b[l] for l in range(N))
        if pbc:
            d += m*sum(1 for l in range(N) if b[l] != b[(l+1) % N])
        else:
            d += m*sum(1 for l in range(N-1) if b[l] != b[l+1])
        diag[s] = d
        rng = range(N) if pbc else range(N-2)
        for l in rng:
            c1, t, c2 = l % N, (l+1) % N, (l+2) % N
            if b[c1] == 0 and b[c2] == 0: off[s].append((s ^ (1 << t), a0))
            elif b[c1] == 1 and b[c2] == 1: off[s].append((s ^ (1 << t), a1))
    def mv(v):
        out = [diag[i]*v[i] for i in range(dim)]
        for s in range(dim):
            vs = v[s]
            if vs == 0.0: continue
            for t, a in off[s]:
                out[t] += a*vs
        return out
    return mv, diag, dim

def lanczos_ground(mv, dim, iters=120, seed=1):
    random.seed(seed)
    v = [random.random()-0.5 for _ in range(dim)]
    nrm = math.sqrt(sum(x*x for x in v)); v = [x/nrm for x in v]
    V = [v]; alphas = []; betas = []
    w = mv(v)
    for k in range(iters):
        a = sum(w[i]*V[-1][i] for i in range(dim)); alphas.append(a)
        w = [w[i]-a*V[-1][i] for i in range(dim)]
        if k > 0:
            w = [w[i]-betas[-1]*V[-2][i] for i in range(dim)]
        for u in V:  # full reorthogonalization
            c = sum(w[i]*u[i] for i in range(dim)); w = [w[i]-c*u[i] for i in range(dim)]
        bnorm = math.sqrt(sum(x*x for x in w))
        if bnorm < 1e-12 or len(V) >= dim: break
        betas.append(bnorm); V.append([x/bnorm for x in w]); w = mv(V[-1])
    n = len(alphas)
    T = [[0.0]*n for _ in range(n)]
    for i in range(n):
        T[i][i] = alphas[i]
        if i+1 < n: T[i][i+1] = T[i+1][i] = betas[i]
    # Jacobi on T
    A = [r[:] for r in T]; Q = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for sweep in range(60):
        off = sum(A[i][j]**2 for i in range(n) for j in range(n) if i != j)
        if off < 1e-22: break
        for p in range(n-1):
            for q in range(p+1, n):
                if abs(A[p][q]) < 1e-300: continue
                th = (A[q][q]-A[p][p])/(2*A[p][q]); t = (1 if th >= 0 else -1)/(abs(th)+math.sqrt(th*th+1))
                c = 1/math.sqrt(t*t+1); s = t*c
                for k in range(n):
                    akp, akq = A[k][p], A[k][q]; A[k][p] = c*akp-s*akq; A[k][q] = s*akp+c*akq
                for k in range(n):
                    apk, aqk = A[p][k], A[q][k]; A[p][k] = c*apk-s*aqk; A[q][k] = s*apk+c*aqk
                for k in range(n):
                    qkp, qkq = Q[k][p], Q[k][q]; Q[k][p] = c*qkp-s*qkq; Q[k][q] = s*qkp+c*qkq
    i0 = min(range(n), key=lambda i: A[i][i])
    gs = [sum(Q[k][i0]*V[k][j] for k in range(n)) for j in range(dim)]
    nrm = math.sqrt(sum(x*x for x in gs)); gs = [x/nrm for x in gs]
    return A[i0][i0], gs

def obs(gs, N, g, pbc=True):
    dim = len(gs); el = 0.0; dw = 0.0
    for s in range(dim):
        p = gs[s]**2
        if p == 0: continue
        b = [(s >> q) & 1 for q in range(N)]
        el += p*sum(3/8*g*g*b[l] for l in range(N))
        if pbc: dw += p*sum(1 for l in range(N) if b[l] != b[(l+1) % N])
        else: dw += p*sum(1 for l in range(N-1) if b[l] != b[l+1])
    return el, dw

if __name__ == '__main__':
    N = 8
    fig3 = {(2.0, 1.0): 0.040752, (1.0, 1.0): 0.017607, (1.5, 0.5): 0.053179, (2.0, 0.1): 0.102717, (1.0, 2.0): 0.007116}
    fig4 = {(2.0, 1.0): 0.05433, (1.0, 1.0): 0.093837, (1.5, 0.5): 0.125962, (2.0, 0.1): 0.136888, (1.0, 2.0): 0.037945}
    for pbc in (True, False):
        for (g, m) in fig3:
            mv, diag, dim = matvec_factory(N, g, m, pbc)
            E0, gs = lanczos_ground(mv, dim)
            el, dw = obs(gs, N, g, pbc)
            print(f'pbc={pbc} N={N} g={g} m={m}: E0={E0:.8f}  <H_E>/N={el/N:.6f} (Fig3 pt {fig3[(g,m)]})  <#dw>/N={dw/N:.6f} (Fig4 pt {fig4[(g,m)]})')
