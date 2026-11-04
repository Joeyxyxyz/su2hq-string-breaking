"""My own statevector check of the 12-site (12-qubit, PBC) string-breaking circuit against Table I-XIII 'Classical Simulation'.
Circuit (as I read Eqs. 3, 9, 11): X on string links S, U(theta), n second-order Trotter steps (dt), U(theta)^dagger,
measure <P0_x P1_x+1 + P1_x P0_x+1>; subtract the same with S empty (vacuum)."""
import math, cmath, sys

N = int(sys.argv[1]) if (len(sys.argv) > 1 and sys.argv[1].isdigit()) else 12
g, m = 2.0, 1.0
a0, a1 = 1/math.sqrt(2), 1/(2*math.sqrt(2))
dim = 1 << N
bits = [[(s >> q) & 1 for q in range(N)] for s in range(dim)]

def pxp_layer(state, targets, c0, c1, kind):
    """kind='X': exp(-i (c0 P0 X P0 + c1 P1 X P1)) on each target; kind='Y': exp(+i (c0 P0 Y P0 + c1 P1 Y P1))."""
    for t in targets:
        l, r = (t-1) % N, (t+1) % N
        new = state[:]
        for s in range(dim):
            if (s >> t) & 1: continue
            b = bits[s]
            if b[l] != b[r]: continue
            th = c0 if b[l] == 0 else c1
            s1 = s | (1 << t)
            u0, u1 = state[s], state[s1]
            c, sn = math.cos(th), math.sin(th)
            if kind == 'X':   # exp(-i th X): [[c, -i sn],[-i sn, c]]
                new[s] = c*u0 - 1j*sn*u1; new[s1] = -1j*sn*u0 + c*u1
            else:             # exp(+i th Y): |0> -> c|0> - sn|1>, |1> -> sn|0> + c|1>
                new[s] = c*u0 + sn*u1; new[s1] = -sn*u0 + c*u1
        state = new
    return state

EVEN = [x for x in range(N) if x % 2 == 0]; ODD = [x for x in range(N) if x % 2 == 1]
diagE = [sum(3/8*g*g*bits[s][l] for l in range(N)) + m*sum(1 for l in range(N) if bits[s][l] != bits[s][(l+1) % N]) for s in range(dim)]

def U(state, th0, th1):          # Eq.(3): even-x targets first (rightmost), then odd-x targets
    state = pxp_layer(state, EVEN, th0, th1, 'Y')
    return pxp_layer(state, ODD, th0, th1, 'Y')

def Udag(state, th0, th1):
    state = pxp_layer(state, ODD, -th0, -th1, 'Y')
    return pxp_layer(state, EVEN, -th0, -th1, 'Y')

def K(state, which, tau):        # exp(-i tau H_K,which); H_K,e has l even -> targets l+1 odd
    targets = ODD if which == 'e' else EVEN
    return pxp_layer(state, targets, tau*a0, tau*a1, 'X')

def trotter(state, dt):          # Eq.(11), time order: K_o, K_e, E+m, K_e, K_o
    state = K(state, 'o', dt/2); state = K(state, 'e', dt/2)
    state = [cmath.exp(-1j*dt*diagE[s])*state[s] for s in range(dim)]
    state = K(state, 'e', dt/2); state = K(state, 'o', dt/2)
    return state

def Hmv(v):
    out = [diagE[s]*v[s] for s in range(dim)]
    for s in range(dim):
        vs = v[s]
        if vs == 0: continue
        b = bits[s]
        for t in range(N):
            l, r = (t-1) % N, (t+1) % N
            if b[l] != b[r]: continue
            out[s ^ (1 << t)] += (a0 if b[l] == 0 else a1)*vs
    return out

def exact_step(state, dt, sub=20, order=18):
    h = dt/sub
    for _ in range(sub):
        term = state[:]; acc = state[:]
        for k in range(1, order+1):
            term = Hmv(term); term = [(-1j*h/k)*z for z in term]
            acc = [acc[i]+term[i] for i in range(dim)]
        state = acc
    return state

def domain_walls(state):
    out = [0.0]*N
    for s in range(dim):
        p = abs(state[s])**2
        if p < 1e-18: continue
        b = bits[s]
        for x in range(N):
            if b[x] != b[(x+1) % N]: out[x] += p
    return out

def run(th0, th1, S, dt, nsteps_list, exact=False):
    st = [0j]*dim; idx = 0
    for q in S: idx |= (1 << q)
    st[idx] = 1
    st = U(st, th0, th1)
    res = {}; done = 0
    for n in sorted(nsteps_list):
        while done < n:
            st = exact_step(st, dt) if exact else trotter(st, dt)
            done += 1
        res[n] = domain_walls(Udag(st, th0, th1))
    return res

if __name__ == '__main__':
    S = [6, 7, 8] if N == 12 else [N//2-1, N//2, N//2+1]
    dt = 0.5
    table_cl = {2: [0.0001, -0.0004, -0.0017, -0.0059, -0.0096, 0.9861, 0.1358, 0.1347, 0.9821, -0.0085, 0.0004, 0.0011],
                12: [0.0004, 0.0003, 0.0003, 0.0051, 0.0641, 0.9875, 0.1018, 0.0983, 0.986, 0.0677, 0.007, 0.0007]}
    variants = {'L=6 optimum (Fig6/7)': (0.178691664, 0.105896916),
                'L->inf fit asymptote': (0.178133757, 0.0786672117)}
    for name, (th0, th1) in variants.items():
        for exact in (False, True):
            if exact and name != 'L=6 optimum (Fig6/7)': continue
            rs = run(th0, th1, S, dt, [2, 12], exact)
            rv = run(th0, th1, [], dt, [2, 12], exact)
            for n in (2, 12):
                diff = [rs[n][x]-rv[n][x] for x in range(N)]
                dev = max(abs(diff[x]-table_cl[n][x]) for x in range(N))
                print(f'{name:26s} exact={exact!s:5s} t={n*dt:4.1f}: ' + ' '.join(f'{v:.4f}' for v in diff) + f'   max|dev| vs table={dev:.4f}')
