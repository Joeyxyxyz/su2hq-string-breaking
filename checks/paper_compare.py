"""paper_compare.py -- the round-1 bundle against the reference experiment it targets.

Reference: A. N. Ciavarella, PRD 111, 054501 (2025), arXiv:2411.05915v2 (CC BY 4.0).
Published data used: Appendix B, Tables I-XIII (reference_paper/ciavarella2025_appendixB_tables.json,
extracted from the hash-pinned arXiv source by checks/extract_paper_tables.py) and the SC^2-VQE
parameters theta_1(L), theta_2(L) and average fidelities O(L) of Figs. 5-7, which the paper only
plots: the values below were read from the figures' vector data by two separate Claude Code research
passes of 2026-11-04 (notes/research-2026-11-04/) and are marked as digitized.

Independent of fast_engine.py / circuits_v2.py: everything is rebuilt from checks/exact_model.py
(sparse operators written from Eq. (2) of the paper).

Sections of the output JSON:
  protocols    which state-preparation / measurement protocol and which angles reproduce the
               paper's "Classical Simulation" column (t = 1..13, 12 sites):
                 paper protocol  U_dag(theta) U_Tr^n U(theta) X_S |0>, measure, minus vacuum
                 bundle protocol U_Tr^n U(theta) X_S |0>, measure, minus vacuum (no U_dag)
  sc2vqe       maximise the paper's average fidelity O(theta) (Eq. 7: vacuum + 2L single-meson
               plane waves against exact eigenstates) at L = 2..6, compare with Figs. 5-7, and
               evaluate O for both bundle arms
  prereg_on_paper  the bundle's pre-registered pass rule (|z| <= 3 at x = 5..8, t <= 3) applied to
               the paper's own published ibm_torino numbers
  costs        CNOT counts and depths: the paper's statements vs the bundle's circuits
  spectrum     meson gap at 12 sites vs the paper's Fig. 13 value

Usage: python -I checks/paper_compare.py <bundle_dir> <out_json>
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse.linalg as spla
from scipy.linalg import eigh, expm
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exact_model import (bits, charge_profile, controlled_flip, diag_energy,  # noqa: E402
                         hamiltonian, _generators)

REPO = Path(__file__).resolve().parent.parent
TABLES = REPO / "reference_paper" / "ciavarella2025_appendixB_tables.json"

# Figs. 5-7 of the paper, digitized (not printed in the paper); L = 2..10
FIG6_THETA1 = [0.1825602678, 0.1800461883, 0.1793377892, 0.1789370025, 0.1786916642,
               0.1785031356, 0.1783744498, 0.1782735994, 0.1782116568]
FIG7_THETA2 = [0.1255481813, 0.1109928487, 0.1091707418, 0.1074848529, 0.1058969158,
               0.1043888232, 0.1029683210, 0.1016118959, 0.1003284138]
FIG5_O = [0.9987404216, 0.9990029911, 0.9989421652, 0.9988936961, 0.9988539358,
          0.9988187900, 0.9987872735, 0.9987579841, 0.9987308210]
FIG13_E0 = 3.744982717      # meson energy at p = 0 above the vacuum, 10 physical sites (digitized)
G, M, DT = 2.0, 1.0, 0.5
A0, A1 = 1 / np.sqrt(2), 1 / (2 * np.sqrt(2))


def apply_U(psi, N, th, dagger=False):
    """U(theta) = exp(i G_odd) exp(i G_even) (Eq. 3: even layer acts first); dagger: exact inverse."""
    layers = [0, 1]
    sign = 1.0
    if dagger:
        layers, sign = [1, 0], -1.0
    for par in layers:
        G0, G1 = _generators(N, par)
        psi = spla.expm_multiply(sign * 1j * (th[0] * G0 + th[1] * G1), psi)
    return psi


def trotter_unitary(N, first_targets_even=True):
    """Eq. (11): K_o(dt/2) K_e(dt/2) D(dt) K_e(dt/2) K_o(dt/2) with the rightmost acting first.
    H_K,o = terms with l odd -> X on even qubits (targets even) acts first."""
    h = DT / 2
    tE = [t for t in range(N) if t % 2 == 0]
    tO = [t for t in range(N) if t % 2 == 1]
    first, second = (tE, tO) if first_targets_even else (tO, tE)
    U1 = expm(-1j * h * controlled_flip(N, first, A0, A1, "X").toarray())
    U2 = expm(-1j * h * controlled_flip(N, second, A0, A1, "X").toarray())
    D = np.exp(-1j * DT * diag_energy(N, 3 * G * G / 8, M))
    return U1 @ U2 @ (D[:, None] * (U2 @ U1))


def basis(N, flipped=()):
    psi = np.zeros(1 << N, dtype=complex)
    psi[sum(1 << l for l in flipped)] = 1.0
    return psi


def protocol(N, th, flip, nsteps, U_step=None, undo=True, exact_H=None):
    """Vacuum-subtracted charge profiles at t = n*DT for n in nsteps."""
    ps = apply_U(basis(N, flip), N, th)
    pv = apply_U(basis(N, ()), N, th)
    out, done = {}, 0
    if exact_H is not None:
        w, V = exact_H
        cs, cv = V.conj().T @ ps, V.conj().T @ pv
    for n in nsteps:
        if exact_H is None:
            for _ in range(n - done):
                ps, pv = U_step @ ps, U_step @ pv
            done = n
            qs, qv = ps, pv
        else:
            t = n * DT
            qs = V @ (np.exp(-1j * w * t) * cs)
            qv = V @ (np.exp(-1j * w * t) * cv)
        if undo:
            qs, qv = apply_U(qs, N, th, dagger=True), apply_U(qv, N, th, dagger=True)
        out[n] = (charge_profile(qs, N), charge_profile(qv, N))
    return out


def compare_to_tables(prof, tables, key="classical"):
    """prof: n -> subtracted profile, or n -> (string, vacuum) profiles. With string/vacuum known,
    also test whether the residuals are what shot noise would give if the published column were
    itself a sampled (finite-shot) simulation: ML shot count and chi2/dof at 8000 shots."""
    diffs, var1 = [], []
    for n, p in prof.items():
        rows = tables[f"{n * DT:.1f}"]
        ref = np.array([r[key] for r in rows])
        if isinstance(p, tuple):
            cs, cv = p
            diffs.append((cs - cv) - ref)
            var1.append(cs * (1 - cs) + cv * (1 - cv))
        else:
            diffs.append(p - ref)
    d = np.concatenate(diffs)
    out = dict(max_abs=float(np.max(np.abs(d))), rms=float(np.sqrt(np.mean(d ** 2))), n_values=int(d.size))
    if var1:
        v = np.maximum(np.concatenate(var1), 1e-12)
        out["ml_shots_if_sampled"] = float(d.size / np.sum(d ** 2 / v))
        out["chi2_per_dof_at_8000_shots"] = float(np.mean(d ** 2 / (v / 8000 + (1e-4) ** 2 / 12)))
        out["max_abs_z_at_8000_shots"] = float(np.max(np.abs(d) / np.sqrt(v / 8000)))
    return out


# ------------------------------------------------------------------ SC^2-VQE (Eq. 7)

def translation_perm(N):
    s = np.arange(1 << N)
    out = np.zeros_like(s)
    for l in range(N):
        out |= ((s >> l) & 1) << ((l + 1) % N)
    return out            # T1|s> = |out[s]> shifts every link by +1


def meson_targets(N):
    """Exact vacuum and the 2L = N single-meson eigenstates (one per T1 momentum)."""
    H = hamiltonian(N, G, M, A0, A1).toarray()
    perm = translation_perm(N)
    T = np.zeros((1 << N, 1 << N))
    T[perm, np.arange(1 << N)] = 1.0
    eps = 1e-7
    Hp = H + eps * (1j * (T.T - T)) / 2          # splits +p / -p, eigenvectors stay H eigenvectors
    w, V = eigh(Hp)
    E = np.real(np.sum(V.conj() * (H @ V), axis=0))           # <v|H|v> per eigenvector (BLAS)
    vac = V[:, 0]
    inv = np.empty_like(perm)
    inv[perm] = np.arange(perm.size)
    mom = np.angle(np.sum(V.conj() * V[inv, :], axis=0))      # <v|T1|v>, T1 V = V[inv]
    targets, seen = {}, set()
    for i in range(1, len(w)):
        k = int(round(mom[i] / (2 * np.pi / N))) % N
        if k not in seen:
            seen.add(k)
            targets[k] = (V[:, i], E[i] - E[0])
        if len(seen) == N:
            break
    return vac, targets, float(E[0])


def plane_wave(N, k):
    """Eq. (6): |p> = (1/sqrt(2L)) sum_x e^{ipx} |x>, |x> = only qubit x excited; p = 2 pi k / N.
    Convention fixed so that T1 |p> = e^{-ip}... is matched to the target by maximising over k sign."""
    psi = np.zeros(1 << N, dtype=complex)
    for x in range(N):
        psi[1 << x] = np.exp(1j * 2 * np.pi * k * x / N) / np.sqrt(N)
    return psi


def avg_fidelity(N, th, vac, targets, k_map):
    f = abs(np.vdot(vac, apply_U(basis(N), N, th))) ** 2
    for k, (tgt, _) in targets.items():
        f += abs(np.vdot(tgt, apply_U(plane_wave(N, k_map[k]), N, th))) ** 2
    return f / (N + 1)


def sc2vqe(N, starts):
    vac, targets, E0 = meson_targets(N)
    # momentum-sign convention between T1 eigenphase and Eq. (6): choose the one with larger overlap
    th_ref = (0.18, 0.10)
    best_map, best = None, -1
    for sgn in (1, -1):
        k_map = {k: (sgn * k) % N for k in targets}
        o = avg_fidelity(N, th_ref, vac, targets, k_map)
        if o > best:
            best, best_map = o, k_map
    fun = lambda th: -avg_fidelity(N, th, vac, targets, best_map)
    res = []
    for s in starts:
        r = minimize(fun, x0=list(s), method="Nelder-Mead",
                     options=dict(xatol=1e-9, fatol=1e-13, maxiter=3000))
        res.append(dict(start=list(s), theta=[float(r.x[0]), float(r.x[1])], O=float(-r.fun)))
    res.sort(key=lambda r: -r["O"])
    gaps = sorted(v[1] for v in targets.values())
    return dict(best=res[0], all=res, meson_gap_min=float(gaps[0]), meson_band_max=float(gaps[-1]),
                vacuum_energy=E0), (vac, targets, best_map)


def main(bundle, out):
    t0 = time.time()
    bundle = Path(bundle)
    ref = json.loads((bundle / "reference.json").read_text())
    tab = json.loads(TABLES.read_text())
    T12 = tab["twelve_sites"]
    N, flip = 12, (6, 7, 8)
    nsteps = list(range(2, 27, 2))          # t = 1..13
    arms = {k: tuple(v) for k, v in ref["meta"]["arms"].items()}
    th_paper6 = (FIG6_THETA1[4], FIG7_THETA2[4])          # L = 6 <-> 12 qubits (digitized)
    result = {"reference": tab["source"], "inputs": dict(theta_paper_L6_digitized=th_paper6, arms=arms)}

    # ---------------- spectrum
    H = hamiltonian(N, G, M, A0, A1)
    w, V = eigh(H.toarray())
    result["spectrum"] = dict(meson_gap_12sites=float(w[1] - w[0]),
                              paper_fig13_E0_10_physical_sites=FIG13_E0, diff=float(w[1] - w[0] - FIG13_E0))

    # ---------------- protocols vs the published classical column
    U_oe = trotter_unitary(N, first_targets_even=True)    # Eq. (11) as printed
    U_eo = trotter_unitary(N, first_targets_even=False)
    variants = {
        "paper_protocol_theta_paperL6": dict(th=th_paper6, U=U_oe, undo=True),
        "paper_protocol_armB": dict(th=arms["B"], U=U_oe, undo=True),
        "paper_protocol_armA": dict(th=arms["A"], U=U_oe, undo=True),
        "paper_protocol_theta_inf": dict(th=(0.17813376, 0.07866721), U=U_oe, undo=True),
        "paper_protocol_theta_paperL5": dict(th=(FIG6_THETA1[3], FIG7_THETA2[3]), U=U_oe, undo=True),
        "paper_protocol_theta_paperL7": dict(th=(FIG6_THETA1[5], FIG7_THETA2[5]), U=U_oe, undo=True),
        "paper_protocol_theta_paperL6_other_trotter_order": dict(th=th_paper6, U=U_eo, undo=True),
        "paper_protocol_theta_paperL6_exact_evolution": dict(th=th_paper6, U=None, undo=True, exact=True),
        "bundle_protocol_armA": dict(th=arms["A"], U=U_oe, undo=False),
        "bundle_protocol_armB": dict(th=arms["B"], U=U_oe, undo=False),
    }
    prot = {}
    profiles = {}
    for name, v in variants.items():
        p = protocol(N, v["th"], flip, nsteps, U_step=v["U"], undo=v["undo"],
                     exact_H=(w, V) if v.get("exact") else None)
        profiles[name] = p
        c_all = compare_to_tables(p, T12)
        c_t3 = compare_to_tables({n: p[n] for n in (2, 4, 6)}, T12)
        c_t6 = compare_to_tables({n: p[n] for n in (2, 4, 6, 8, 10, 12)}, T12)
        sub = {n: p[n][0] - p[n][1] for n in nsteps}
        meson = {f"{n * DT:.1f}": float(sub[n].sum() / 2) for n in nsteps}
        prot[name] = dict(theta=list(v["th"]), undo_U_before_measure=v["undo"],
                          vs_paper_classical_t1to13=c_all, vs_paper_classical_t1to3=c_t3,
                          vs_paper_classical_t1to6=c_t6, meson_number=meson,
                          profile_t1=[round(float(x), 4) for x in sub[2]],
                          profile_t3=[round(float(x), 4) for x in sub[6]])
    # bundle reference.json itself (no U_dag) vs the paper's table, t = 1..5
    for arm in arms:
        pr = {n: np.array(ref[f"arm_{arm}"][str(n)]["subtracted"]) for n in ref["meta"]["steps"]}
        prot[f"bundle_reference_json_arm{arm}"] = dict(vs_paper_classical_t1to5=compare_to_tables(pr, T12))
    result["protocols"] = prot
    paper_meson = {k: float(sum(r["classical"] for r in v) / 2) for k, v in T12.items()}
    result["paper_meson_number_classical"] = paper_meson

    # ---------------- SC^2-VQE at L = 2..6
    sc = {}
    for L in range(2, 7):
        Nn = 2 * L
        starts = [(FIG6_THETA1[L - 2], FIG7_THETA2[L - 2]), arms["A"], arms["B"], (0.2, 0.05)]
        r, (vac, targets, kmap) = sc2vqe(Nn, starts)
        r["paper_fig6_theta1"], r["paper_fig7_theta2"], r["paper_fig5_O"] = \
            FIG6_THETA1[L - 2], FIG7_THETA2[L - 2], FIG5_O[L - 2]
        r["theta_diff_vs_paper"] = [r["best"]["theta"][0] - FIG6_THETA1[L - 2],
                                    r["best"]["theta"][1] - FIG7_THETA2[L - 2]]
        r["O_diff_vs_paper"] = r["best"]["O"] - FIG5_O[L - 2]
        r["O_armA"] = float(avg_fidelity(Nn, arms["A"], vac, targets, kmap))
        r["O_armB"] = float(avg_fidelity(Nn, arms["B"], vac, targets, kmap))
        r["O_at_paper_theta"] = float(avg_fidelity(Nn, (FIG6_THETA1[L - 2], FIG7_THETA2[L - 2]),
                                                   vac, targets, kmap))
        sc[str(L)] = r
        print(f" SC2-VQE L={L} (N={Nn}): theta*=({r['best']['theta'][0]:.7f}, {r['best']['theta'][1]:.7f}) "
              f"O*={r['best']['O']:.10f} | paper ({FIG6_THETA1[L-2]:.7f}, {FIG7_THETA2[L-2]:.7f}) O={FIG5_O[L-2]:.10f} "
              f"| O(armA)={r['O_armA']:.6f} O(armB)={r['O_armB']:.10f}", flush=True)
    result["sc2vqe"] = sc

    # ---------------- the bundle's pre-registered rule applied to the paper's published hardware data
    pre = {}
    exact_pp = profiles["paper_protocol_theta_paperL6"]
    for t in ("1.0", "2.0", "3.0", "4.0", "5.0"):
        rows = {r["x"]: r for r in T12[t]}
        z = {x: (rows[x]["ibm"] - rows[x]["classical"]) / rows[x]["ibm_err"] for x in (5, 6, 7, 8)}
        n_t = int(round(float(t) / DT))
        dex = exact_pp[n_t][0] - exact_pp[n_t][1]
        zx = {x: (rows[x]["ibm"] - dex[x]) / rows[x]["ibm_err"] for x in (5, 6, 7, 8)}
        pre[t] = dict(z_sites_5to8={str(k): round(v, 2) for k, v in z.items()},
                      max_abs_z=round(max(abs(v) for v in z.values()), 2),
                      max_abs_z_vs_exact_simulation=round(max(abs(v) for v in zx.values()), 2),
                      max_abs_dev_sites_5to8=round(max(abs(rows[x]["ibm"] - rows[x]["classical"]) for x in (5, 6, 7, 8)), 4),
                      verdict=("PASS" if max(abs(v) for v in z.values()) <= 3 else "FAIL")
                      if float(t) <= 3 else "REPORT")
    result["prereg_on_paper"] = pre

    # ---------------- costs
    result["costs"] = dict(
        paper=dict(cnot_depth="16 n + 12 (U, U_dag and n second-order steps; quoted: 204 at n=12, 428 at n=26, "
                              "172 at n=10 for 104 qubits)",
                   cnots="N (8 n + 6) (quoted: 8944 for N=104, n=10)",
                   per_step="CNOT depth 16, 8N CNOTs (K_o K_e pairs fused with one CNOT cancellation: depth 6)"),
        bundle=dict(cnot_depth="12 + 16 n (ansatz 8 + first half-layer 4 + 16 per step with merged half-layers); "
                               "measured after transpiling to CZ on the ring: 44, 76, 108, 140, 172 for n = 2..10",
                    cnots="N (8 n + 6): 264, 456, 648, 840, 1032 CZ for n = 2..10 on 12 qubits",
                    note="same depth and CNOT count as the paper's circuits at each n, but the bundle has no U_dag "
                         "before measurement; the paper's budget includes it"))
    result["elapsed_s"] = round(time.time() - t0, 1)
    Path(out).write_text(json.dumps(result, indent=1))

    print(f"meson gap at 12 sites {w[1]-w[0]:.9f} vs paper Fig. 13 (10 physical = 20 staggered sites, digitized) {FIG13_E0:.9f}")
    for name, r in prot.items():
        k = "vs_paper_classical_t1to13" if "vs_paper_classical_t1to13" in r else "vs_paper_classical_t1to5"
        extra = (f"  ML shots {r[k]['ml_shots_if_sampled']:9.0f}  chi2/dof@8000 {r[k]['chi2_per_dof_at_8000_shots']:8.2f}"
                 if "ml_shots_if_sampled" in r[k] else "")
        print(f" {name:55s} max|diff| {r[k]['max_abs']:.4f}  rms {r[k]['rms']:.4f}  ({k[-6:]}){extra}")
    for t, v in pre.items():
        print(f" bundle prereg rule on paper's ibm_torino data t={t}: max|z| (x=5..8) = {v['max_abs_z']:5.2f} -> {v['verdict']}  {v['z_sites_5to8']}"
              f"  (vs exact simulation: {v['max_abs_z_vs_exact_simulation']:.2f}; max |dev| {v['max_abs_dev_sites_5to8']:.4f})")
    print(f" elapsed {result['elapsed_s']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
