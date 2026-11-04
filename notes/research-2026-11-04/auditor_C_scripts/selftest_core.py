import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import scipy.sparse as sp
from scipy.linalg import expm
from core import Model, A0, A1

rng = np.random.default_rng(1)
N, g, m = 6, 2.0, 1.0
M = Model(N, g, m)
dim = 1 << N
I2 = np.eye(2); X = np.array([[0, 1], [1, 0]], complex); Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1., -1.]); P0 = np.diag([1., 0.]); P1 = np.diag([0., 1.])


def op(ops):
    """ops: dict qubit->2x2; bit l of index = qubit l -> kron order reversed"""
    out = np.array([[1.0 + 0j]])
    for q in reversed(range(N)):
        out = np.kron(out, ops.get(q, I2))
    return out


def Kterm(l):
    t, r = (l + 1) % N, (l + 2) % N
    return A0 * op({l: P0, t: X, r: P0}) + A1 * op({l: P1, t: X, r: P1})


def Yterm(x, th):
    a, c = (x - 1) % N, (x + 1) % N
    return th[0] * op({a: P0, x: Y, c: P0}) + th[1] * op({a: P1, x: Y, c: P1})


HKe = sum(Kterm(l) for l in range(0, N, 2))
HKo = sum(Kterm(l) for l in range(1, N, 2))
HE = sum(0.375 * g * g * op({l: P1}) for l in range(N))
Hm = sum(m * (op({l: P0, (l + 1) % N: P1}) + op({l: P1, (l + 1) % N: P0})) for l in range(N))
Hfull = HKe + HKo + HE + Hm
print("sparse H vs dense Eq.(2):", np.abs(M.H().toarray() - Hfull).max())
print("diag E+m vs dense:", np.abs(np.diag(HE + Hm) - M.Ediag).max())

# Pauli decomposition claimed by readers A and B
l = 0
pauli = (3 / (8 * np.sqrt(2))) * (op({1: X}) + op({0: Z, 1: X, 2: Z})) + \
        (1 / (8 * np.sqrt(2))) * (op({0: Z, 1: X}) + op({1: X, 2: Z}))
print("Pauli form of kinetic term:", np.abs(pauli - Kterm(0)).max())
# H_E + H_m Pauli at g=2,m=1 (up to constant)
c = np.trace(HE + Hm).real / dim
pz = c * np.eye(dim) - 0.75 * sum(op({l: Z}) for l in range(N)) - 0.5 * sum(op({l: Z, (l + 1) % N: Z}) for l in range(N))
print("E+m Pauli form (g=2,m=1):", np.abs(pz - (HE + Hm)).max())

# Trotter step vs dense
dt = 0.5
Utr = expm(-1j * dt / 2 * HKo) @ expm(-1j * dt / 2 * HKe) @ expm(-1j * dt * (HE + Hm)) @ \
      expm(-1j * dt / 2 * HKe) @ expm(-1j * dt / 2 * HKo)
psi = rng.normal(size=dim) + 1j * rng.normal(size=dim); psi /= np.linalg.norm(psi)
print("Trotter step (gates) vs dense Eq.(11):", np.abs(M.trotter(psi, dt) - Utr @ psi).max())

# Ansatz vs dense Eq.(3)
th = (0.178691664, 0.105896916)
Ge = sum(Yterm(x, th) for x in range(0, N, 2)); Go = sum(Yterm(x, th) for x in range(1, N, 2))
Ud = expm(1j * Go) @ expm(1j * Ge)
print("Ansatz (gates) vs dense Eq.(3):", np.abs(M.U(psi, th) - Ud @ psi).max())
print("Udag(U psi) = psi:", np.abs(M.Udag(M.U(psi, th), th) - psi).max())
print("each layer commutes internally:", np.abs(Ge @ Ge.conj().T - Ge.conj().T @ Ge).max())

# translation invariance by one link
T = np.zeros((dim, dim))
for s in range(dim):
    t_ = 0
    for q in range(N):
        if (s >> q) & 1:
            t_ |= 1 << ((q + 1) % N)
    T[t_, s] = 1
print("[H,T1]:", np.abs(T @ Hfull - Hfull @ T).max(), " [U,T1]:", np.abs(T @ Ud - Ud @ T).max(),
      " [U,T2]:", np.abs(T @ T @ Ud - Ud @ T @ T).max())
