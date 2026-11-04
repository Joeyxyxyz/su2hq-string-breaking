"""Independent pure-python check of the paper's conventions (my own code, nothing from the paper or web is executed).
Qubit Hamiltonian Eq.(2) on a ring of N=2L qubits (PBC), ansatz Eq.(3), objective Eq.(7).
Reports O(theta) at the digitized optimal angles for L=2,3 under several convention variants."""
import math, cmath, sys, itertools

def build_H(N, g, m):
    dim = 1 << N
    a0, a1 = 1/math.sqrt(2), 1/(2*math.sqrt(2))
    H = [[0.0]*dim for _ in range(dim)]
    for s in range(dim):
        bit = lambda q: (s >> (q % N)) & 1
        diag = sum(3/8*g*g*bit(l) for l in range(N)) + m*sum(1 for l in range(N) if bit(l) != bit(l+1))
        H[s][s] += diag
        for l in range(N):
            c1, t, c2 = l % N, (l+1) % N, (l+2) % N
            if bit(c1) == 0 and bit(c2) == 0:
                H[s ^ (1 << t)][s] += a0
            elif bit(c1) == 1 and bit(c2) == 1:
                H[s ^ (1 << t)][s] += a1
    return H

def jacobi(A, tol=1e-14, maxsweep=100):
    n = len(A); A = [row[:] for row in A]
    V = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for sweep in range(maxsweep):
        off = sum(A[i][j]**2 for i in range(n) for j in range(n) if i != j)
        if off < tol: break
        for p in range(n-1):
            for q in range(p+1, n):
                if abs(A[p][q]) < 1e-300: continue
                theta = (A[q][q]-A[p][p])/(2*A[p][q])
                t = (1 if theta >= 0 else -1)/(abs(theta)+math.sqrt(theta*theta+1))
                c = 1/math.sqrt(t*t+1); s = t*c
                for k in range(n):
                    akp, akq = A[k][p], A[k][q]
                    A[k][p] = c*akp - s*akq; A[k][q] = s*akp + c*akq
                for k in range(n):
                    apk, aqk = A[p][k], A[q][k]
                    A[p][k] = c*apk - s*aqk; A[q][k] = s*apk + c*aqk
                for k in range(n):
                    vkp, vkq = V[k][p], V[k][q]
                    V[k][p] = c*vkp - s*vkq; V[k][q] = s*vkp + c*vkq
    evals = [A[i][i] for i in range(n)]
    order = sorted(range(n), key=lambda i: evals[i])
    return [evals[i] for i in order], [[V[k][i] for k in range(n)] for i in order]

def apply_layer(state, N, targets, th0, th1, sign=+1):
    # exp(i*sign*sum_x [th0 P0 Y P0 + th1 P1 Y P1]) over the given targets (all commute)
    for x in targets:
        new = [0j]*len(state)
        for s, amp in enumerate(state):
            if amp == 0: continue
            cl, cr = (s >> ((x-1) % N)) & 1, (s >> ((x+1) % N)) & 1
            if cl != cr:
                new[s] += amp; continue
            th = sign*(th0 if cl == 0 else th1)
            b = (s >> x) & 1
            c, sn = math.cos(th), math.sin(th)
            if b == 0:   # e^{i th Y}|0> = cos|0> - sin|1>
                new[s] += c*amp; new[s | (1 << x)] += -sn*amp
            else:        # e^{i th Y}|1> = sin|0> + cos|1>
                new[s] += c*amp; new[s & ~(1 << x)] += sn*amp
        state = new
    return state

def U_apply(state, N, th0, th1, first='even', sign=+1):
    ev = [x for x in range(N) if x % 2 == 0]; od = [x for x in range(N) if x % 2 == 1]
    order = (ev, od) if first == 'even' else (od, ev)
    for tg in order:
        state = apply_layer(state, N, tg, th0, th1, sign)
    return state

def translate(v, N):
    # (T v)(s') where T|s> = |shift(s)>, shift moves qubit q -> q+1
    out = [0j]*len(v)
    for s, a in enumerate(v):
        s2 = ((s << 1) | (s >> (N-1))) & ((1 << N)-1)
        out[s2] += a
    return out

def O_value(N, g, m, th0, th1, first='even', sign=+1, cache={}):
    key = (N, g, m)
    if key not in cache:
        H = build_H(N, g, m); E, V = jacobi(H); cache[key] = (E, V)
    E, V = cache[key]
    dim = 1 << N
    vac = V[0]
    zero = [0j]*dim; zero[0] = 1
    Uz = U_apply(zero, N, th0, th1, first, sign)
    ov_vac = abs(sum(vac[i]*Uz[i] for i in range(dim)))**2
    total = ov_vac; per_p = []
    for k in range(N):
        p = 2*math.pi*k/N
        pv = [0j]*dim
        for x in range(N): pv[1 << x] += cmath.exp(1j*p*x)/math.sqrt(N)
        Tp = translate(pv, N); lam = sum(pv[i].conjugate()*Tp[i] for i in range(dim))
        def Qp(v):
            acc = [0j]*dim; cur = v[:]
            for j in range(N):
                f = lam.conjugate()**j
                for i in range(dim): acc[i] += f*cur[i]
                cur = translate(cur, N)
            return [a/N for a in acc]
        # meson energy in this momentum sector: lowest eigenvalue (excluding vacuum) with weight in sector
        Ep = None
        for i in range(1, dim):
            w = sum(abs(z)**2 for z in Qp([complex(c) for c in V[i]]))
            if w > 1e-8: Ep = E[i]; break
        idx = [i for i in range(dim) if abs(E[i]-Ep) < 1e-8]
        Up = U_apply(pv, N, th0, th1, first, sign)
        proj = [0j]*dim
        for i in idx:
            c = sum(V[i][j]*Up[j] for j in range(dim))
            for j in range(dim): proj[j] += c*V[i][j]
        proj = Qp(proj)
        ovp = sum(abs(z)**2 for z in proj)
        per_p.append((round(p, 6), round(Ep, 8), ovp)); total += ovp
    return total/(N+1), ov_vac, per_p

if __name__ == '__main__':
    g, m = 2.0, 1.0
    cases = {2: (0.182560268, 0.125548181, 0.998740422), 3: (0.180046188, 0.110992849, 0.999002991)}
    for L, (t1, t2, Ofig) in cases.items():
        N = 2*L
        print(f'L={L} N={N} digitized Fig.5 O={Ofig}')
        for first in ('even', 'odd'):
            for sign in (+1, -1):
                for mapping in ('fig1->P0YP0', 'fig1->P1YP1'):
                    th0, th1 = (t1, t2) if mapping == 'fig1->P0YP0' else (t2, t1)
                    O, ov, per = O_value(N, g, m, th0, th1, first, sign)
                    print(f'   first={first:4s} sign={sign:+d} {mapping}: O={O:.9f}  vac_overlap={ov:.9f}')
        O, ov, per = O_value(N, g, m, t1, t2, 'even', +1)
        print('   per-momentum (p, E_meson-E? (abs E), overlap) for paper-convention:', per)
        E0 = O_value.__defaults__[2][(N, g, m)][0][0]
        print('   vacuum energy E0 =', E0)
