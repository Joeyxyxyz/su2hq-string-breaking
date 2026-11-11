"""candidate_rehearsal.py -- the candidate round-1b protocol on the same fake backend as round 1.

Runs the candidate circuits (code/paper_protocol.py) with the ring finder and transpiler settings
of the round-1 runner (ring from find_rings, initial_layout = ring, optimization_level = 1,
seed_transpiler = 7), on the same qiskit-ibm-runtime fake backend (calibration snapshot, qiskit-aer
density matrix, fixed seed). Nothing is sent to IBM. Then it analyses them the way the reference
paper describes (Sec. IV.B; operator decoherence renormalization as in its Ref. [34]):

  * readout correction from cal_0 / cal_1, the tensored pair inversion of the round-1 runner;
  * per site x and per circuit type (string, vacuum), ODR on the Pauli observable Z_x Z_x+1:
        (1 - eta_x) = <ZZ_x>_reference,measured / <ZZ_x>_reference,ideal
    where the reference circuit is the same circuit with the first half of the Trotter steps run
    backward (noiseless output = the initial basis state, so <ZZ_x>_ideal = +-1), then
        <ZZ_x>_phys = <ZZ_x>_measured / (1 - eta_x),   C_x = (1 - <ZZ_x>_phys) / 2;
  * D_x = C_x(string) - C_x(vacuum), errors from a bootstrap that resamples physics, reference
    and calibration counts together.
The paper does not spell out which operator ODR was applied to or the order of ODR and vacuum
subtraction; this is one reading of it, stated here so it can be checked.

With --counts DIR it simulates nothing: it analyses the counts of a runner folder (round1b_counts.json
for the round-1b job, witness_counts.json for the register walk), so that this analysis, written
before the runner's analyze-round1b, can be compared with it on the same counts
(checks/compare_round1b_results.py). --seed is then only the bootstrap's.

Usage: python -I checks/candidate_rehearsal.py <candidate_bundle> <out_json>
                                               [--backend FakeMarrakesh] [--seed 20261104] [--counts DIR]
"""

import argparse
import json
import sys
import time
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "code"))

import paper_protocol as PP  # noqa: E402
import run_on_ibm as R  # noqa: E402

SITES = (5, 6, 7, 8)


def bits_of(counts, N):
    keys = list(counts)
    arr = np.array([[int(k.replace(" ", "")[N - 1 - l]) for l in range(N)] for k in keys])
    w = np.array([counts[k] for k in keys], float)
    return arr, w


def profile(arr, w, e0, e1, N):
    out = np.zeros(N)
    tot = max(1.0, w.sum())
    for x in range(N):
        a, b = x, (x + 1) % N
        p4 = np.array([w[(arr[:, a] == i) & (arr[:, b] == j)].sum()
                       for i, j in ((0, 0), (0, 1), (1, 0), (1, 1))]) / tot
        q = R._pair_correct(p4, (e0[a], e1[a]), (e0[b], e1[b]))
        out[x] = q[1] + q[2]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle")
    ap.add_argument("out")
    ap.add_argument("--backend", default="FakeMarrakesh")
    ap.add_argument("--seed", type=int, default=20261104)
    ap.add_argument("--nboot", type=int, default=200)
    ap.add_argument("--counts", default=None, help="analyse a runner folder's counts instead of simulating")
    a = ap.parse_args()
    t0 = time.time()
    ref = json.loads((Path(a.bundle) / "reference.json").read_text())
    th = tuple(ref["meta"]["theta"])
    N, steps = ref["meta"]["N"], ref["meta"]["steps"]
    names_w = ["all_zeros"] + [f"walk_{k}" for k in range(N)]
    names_8k = ["cal_0", "cal_1"] + [f"P_{s}_n{n}" for s in ("str", "vac", "ref_str", "ref_vac") for n in steps]
    if a.counts:
        d = Path(a.counts)
        wc = json.loads((d / "witness_counts.json").read_text())
        rc = json.loads((d / "round1b_counts.json").read_text())
        counts = {nm: wc[nm] for nm in names_w}
        counts.update({nm: rc[nm] for nm in names_8k})
        sess = json.loads((d / "session.json").read_text())
        be_name, snapshot, ring, depth = sess.get("backend"), None, sess.get("ring"), None
    else:
        from qiskit import transpile
        from qiskit_ibm_runtime import fake_provider
        be = getattr(fake_provider, a.backend)()
        be.set_options(method="density_matrix", seed_simulator=a.seed)
        top, twoq, info = R.find_rings(be)
        ring = top[0][3]
        R.check_ring(ring, be)
        circs = PP.build_all(th)
        tq = {nm: transpile(circs[nm], backend=be, initial_layout=ring, optimization_level=1, seed_transpiler=7)
              for nm in names_w + names_8k}
        depth = {nm: dict(depth_2q=tq[nm].depth(lambda i: i.operation.num_qubits == 2),
                          count_2q=sum(1 for i in tq[nm].data if i.operation.num_qubits == 2))
                 for nm in names_8k if nm.startswith("P_")}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            rw = be.run([tq[nm] for nm in names_w], shots=2000).result()
            r8 = be.run([tq[nm] for nm in names_8k], shots=8000).result()
        counts = {nm: rw.get_counts(i) for i, nm in enumerate(names_w)}
        counts.update({nm: r8.get_counts(i) for i, nm in enumerate(names_8k)})
        be_name, snapshot = be.name, str(be.properties().last_update_date)
    # witness: walk_k's modal outcome must be link k alone (fixes the bit order we decode with)
    walk_ok = True
    for k in range(N):
        arr, w = bits_of(counts[f"walk_{k}"], N)
        walk_ok &= tuple(arr[np.argmax(w)]) == tuple(int(l == k) for l in range(N))
    A0, w0 = bits_of(counts["cal_0"], N)
    A1, w1 = bits_of(counts["cal_1"], N)
    e0 = (A0 * w0[:, None]).sum(0) / w0.sum()
    e1 = 1 - (A1 * w1[:, None]).sum(0) / w1.sum()
    data = {nm: bits_of(counts[nm], N) for nm in names_8k if nm.startswith("P_")}
    ideal_str = np.array([1.0 if x in (5, 8) else 0.0 for x in range(N)])     # C_x of X_{6,7,8}|0>
    zz_ideal = {"str": 1 - 2 * ideal_str, "vac": np.ones(N)}
    rng = np.random.default_rng(a.seed)

    def estimates(sample):
        """sample(name) -> (arr, weights); returns raw D and ODR D for every n."""
        (b0, v0), (b1, v1) = sample("cal_0"), sample("cal_1")
        f0 = (b0 * v0[:, None]).sum(0) / v0.sum()
        f1 = 1 - (b1 * v1[:, None]).sum(0) / v1.sum()
        raw, odr, eta = {}, {}, {}
        for n in steps:
            C = {k: profile(*sample(f"P_{k}_n{n}"), f0, f1, N) for k in ("str", "vac", "ref_str", "ref_vac")}
            raw[n] = C["str"] - C["vac"]
            phys = {}
            for k in ("str", "vac"):
                zz_ref = 1 - 2 * C[f"ref_{k}"]
                keep = zz_ref / zz_ideal[k]                              # (1 - eta_x)
                eta[(n, k)] = keep
                phys[k] = (1 - (1 - 2 * C[k]) / np.where(keep < 0.02, np.nan, keep)) / 2
            odr[n] = phys["str"] - phys["vac"]
        return raw, odr, eta

    def resample(name):
        if name in ("cal_0", "cal_1"):
            arr, w = (A0, w0) if name == "cal_0" else (A1, w1)
        else:
            arr, w = data[name]
        return arr, rng.multinomial(int(w.sum()), w / w.sum()).astype(float)

    nominal = lambda name: ((A0, w0) if name == "cal_0" else (A1, w1) if name == "cal_1" else data[name])
    raw0, odr0, eta0 = estimates(nominal)
    boots_raw = {n: [] for n in steps}
    boots_odr = {n: [] for n in steps}
    for _ in range(a.nboot):
        rb, ob, _e = estimates(resample)
        for n in steps:
            boots_raw[n].append(rb[n])
            boots_odr[n].append(ob[n])
    tab = json.loads((REPO / "reference_paper" / "ciavarella2025_appendixB_tables.json").read_text())["twelve_sites"]
    out = dict(backend=be_name, calibration_snapshot=snapshot, ring=ring, counts_from=a.counts and "runner folder",
               seed=a.seed, theta=list(th), witness_modal_ok=bool(walk_ok),
               readout_e0=e0.tolist(), readout_e1=e1.tolist(), depth=depth, by_time={})
    for n in steps:
        ex = np.array(ref["arm_P"][str(n)]["subtracted"])
        sr = np.nanstd(np.array(boots_raw[n]), axis=0)
        so = np.nanstd(np.array(boots_odr[n]), axis=0)
        zr = (raw0[n] - ex) / np.maximum(sr, 1e-9)
        zo = (odr0[n] - ex) / np.maximum(so, 1e-9)
        t = f"{n * PP.DT:.1f}"
        prow = tab[t]
        paper_dev = np.array([r["ibm"] - r["classical"] for r in prow])
        paper_z = paper_dev / np.array([r["ibm_err"] for r in prow])
        out["by_time"][t] = dict(
            steps=n, exact=ex.tolist(), raw=raw0[n].tolist(), raw_err=sr.tolist(),
            odr=odr0[n].tolist(), odr_err=so.tolist(),
            odr_keep_factor_string=eta0[(n, "str")].tolist(), odr_keep_factor_vacuum=eta0[(n, "vac")].tolist(),
            raw_max_abs_z_sites_5to8=float(np.max(np.abs(zr[list(SITES)]))),
            odr_max_abs_z_sites_5to8=float(np.nanmax(np.abs(zo[list(SITES)]))),
            odr_max_abs_dev_sites_5to8=float(np.nanmax(np.abs((odr0[n] - ex)[list(SITES)]))),
            raw_max_abs_dev_sites_5to8=float(np.max(np.abs((raw0[n] - ex)[list(SITES)]))),
            meson_number=dict(exact=float(ex.sum() / 2), raw=float(raw0[n].sum() / 2), odr=float(np.nansum(odr0[n]) / 2)),
            paper_ibm_torino_max_abs_dev_sites_5to8=float(np.max(np.abs(paper_dev[list(SITES)]))),
            paper_ibm_torino_max_abs_z_sites_5to8=float(np.max(np.abs(paper_z[list(SITES)]))))
        b = out["by_time"][t]
        dq = "  -" if depth is None else f"{depth[f'P_str_n{n}']['depth_2q']:3d}"
        print(f"t={t}: 2Q depth {dq} | raw max|dev| {b['raw_max_abs_dev_sites_5to8']:.3f} "
              f"(max|z| {b['raw_max_abs_z_sites_5to8']:5.1f}) | ODR max|dev| {b['odr_max_abs_dev_sites_5to8']:.3f} "
              f"(max|z| {b['odr_max_abs_z_sites_5to8']:5.1f}) | paper ibm_torino max|dev| "
              f"{b['paper_ibm_torino_max_abs_dev_sites_5to8']:.3f} | meson exact {b['meson_number']['exact']:.3f} "
              f"raw {b['meson_number']['raw']:.3f} ODR {b['meson_number']['odr']:.3f}", flush=True)
    out["elapsed_s"] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
