"""
run_on_ibm.py -- round-1 runner. Subcommands:

  rings            pick the best-calibrated 12-qubit heavy-hex loop
  submit-witness   witness+cal job (register-integrity suite first, R3)
  fetch            retrieve a job's counts to JSON (--job witness|physics)
  validate         verify the manifest from witness counts (unlocks physics)
  submit-physics   physics job (REFUSES without a verified manifest, R2)
  analyze          readout-corrected, bootstrapped comparison vs reference
  all --synthetic  entire flow offline with simulated counts

State lives in session.json next to this script. Requires bundle/ from
make_bundle.py. Network commands need qiskit-ibm-runtime + saved account.
"""

import argparse
import json
import os
import sys
import numpy as np

from measurement_manifest import (MeasurementManifest, validate_witness,
                                  decode_counts, link_marginals)
from make_bundle import (build_all, JOB_W, JOB_P, SHOTS, N, FLIP, STEPS,
                         ARMS)

SESSION = "session.json"


def load_session():
    return json.load(open(SESSION)) if os.path.exists(SESSION) else {}


def save_session(s):
    json.dump(s, open(SESSION, "w"), indent=1)


# ------------------------------------------------------------- ring finder

def find_rings(backend, top=5):
    """All 12-cycles in the coupling graph, scored by calibration."""
    cm = backend.coupling_map
    edges = set()
    for a, b in cm.get_edges():
        edges.add((min(a, b), max(a, b)))
    adj = {}
    for a, b in edges:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    cycles = set()

    def dfs(start, node, path, seen):
        if len(path) == 12:
            if start in adj[node]:
                cyc = tuple(path)
                k = min(min(cyc[i:] + cyc[:i], tuple(reversed(cyc[i:] + cyc[:i])))
                        for i in range(12))
                cycles.add(k)
            return
        for nxt in adj[node]:
            if nxt == start and len(path) < 12:
                continue
            if nxt in seen:
                continue
            dfs(start, nxt, path + [nxt], seen | {nxt})

    for s in sorted(adj):
        dfs(s, s, [s], {s})

    tgt = backend.target
    twoq = None
    for gname in ("cz", "ecr", "cx"):
        if gname in tgt.operation_names:
            twoq = gname
            break

    def e2(a, b):
        for key in ((a, b), (b, a)):
            try:
                p = tgt[twoq][key]
                if p is not None and p.error is not None:
                    return p.error
            except Exception:
                pass
        return 0.05

    def erd(q):
        try:
            p = tgt["measure"][(q,)]
            return p.error if p and p.error is not None else 0.05
        except Exception:
            return 0.05

    scored = []
    for cyc in cycles:
        ge = np.mean([e2(cyc[i], cyc[(i + 1) % 12]) for i in range(12)])
        re = np.mean([erd(q) for q in cyc])
        scored.append((ge + 0.5 * re, ge, re, list(cyc)))
    scored.sort(key=lambda r: r[0])
    return scored[:top], twoq


# -------------------------------------------------------------- transpile

def transpiled_job(names, ring, backend):
    from qiskit import transpile
    circs = build_all()
    tqs = []
    for nm in names:
        tq = transpile(circs[nm], backend=backend, initial_layout=ring,
                       optimization_level=1, seed_transpiler=7)
        tqs.append(tq)
    return tqs


def make_manifest(device, ring):
    return MeasurementManifest(
        device=device, creg_name="c", n_clbits=N,
        clbit_to_link={l: l for l in range(N)},
        clbit_to_virtual={l: l for l in range(N)},
        notes=f"physical ring {ring}; link l -> ring[l]; subset measurement")


# ------------------------------------------------------------- submission

def get_service():
    from qiskit_ibm_runtime import QiskitRuntimeService
    inst = load_session().get("instance")
    return (QiskitRuntimeService(instance=inst) if inst
            else QiskitRuntimeService())


def get_backend(name):
    return get_service().backend(name)


def submit(names, shots_map, backend, tag):
    from qiskit_ibm_runtime import SamplerV2
    ring = load_session()["ring"]
    tqs = transpiled_job(names, ring, backend)
    sampler = SamplerV2(mode=backend)
    o = sampler.options
    o.dynamical_decoupling.enable = True
    o.dynamical_decoupling.sequence_type = "XY4"
    o.twirling.enable_gates = True
    o.twirling.enable_measure = True
    pubs = [(tq, None, shots_map[nm]) for tq, nm in zip(tqs, names)]
    job = sampler.run(pubs)
    s = load_session()
    s[f"job_{tag}"] = dict(id=job.job_id(), names=names)
    save_session(s)
    print(f"submitted {tag}: job_id={job.job_id()}  ({len(names)} circuits)")


def fetch(tag):
    s = load_session()
    info = s[f"job_{tag}"]
    svc = get_service()
    job = svc.job(info["id"])
    res = job.result()
    out = {}
    for i, nm in enumerate(info["names"]):
        out[nm] = dict(res[i].data.c.get_counts())
    fn = f"{tag}_counts.json"
    json.dump(out, open(fn, "w"), indent=0)
    print(f"wrote {fn} ({len(out)} circuits)")


# -------------------------------------------------------------- synthetic

def synthesize(names, seed=99, e_read=0.02, dep_per_depth=0.002):
    """Fake counts: exact statevector sampling + uniform depolarizing mix
    growing with 2Q depth + independent readout flips."""
    from qiskit.quantum_info import Statevector
    rng = np.random.default_rng(seed)
    circs = build_all()
    out = {}
    for nm in names:
        qc = circs[nm]
        nom = qc.remove_final_measurements(inplace=False)
        d2 = qc.depth(lambda i: i.operation.num_qubits == 2)
        p = np.abs(Statevector.from_int(0, 2 ** N).evolve(nom).data) ** 2
        mix = 1.0 - np.exp(-dep_per_depth * d2)
        p = (1 - mix) * p + mix / len(p)
        shots = SHOTS["witness"] if (nm.startswith(("all_", "walk_"))
                                     ) else SHOTS["physics" if not nm.startswith("cal") else "cal"]
        draws = rng.multinomial(shots, p)
        counts = {}
        for basis, c in enumerate(draws):
            if c == 0:
                continue
            bits = [(basis >> l) & 1 for l in range(N)]
            for s_ in range(c):
                b2 = [b ^ (rng.random() < e_read) for b in bits]
                key = "".join(str(b) for b in reversed(b2))  # qiskit string
                counts[key] = counts.get(key, 0) + 1
        out[nm] = counts
    return out


# --------------------------------------------------------------- analysis

def _pair_correct(p4, eA, eB):
    """Invert tensored per-qubit confusion on a 4-outcome joint (00,01,10,11
    ordered as (bitA,bitB))."""
    A = np.array([[1 - eA[0], eA[1]], [eA[0], 1 - eA[1]]])
    B = np.array([[1 - eB[0], eB[1]], [eB[0], 1 - eB[1]]])
    Minv = np.linalg.inv(np.kron(A, B))
    q = Minv @ p4
    q = np.clip(q, 0, None)
    return q / q.sum()


def analyze(synthetic=False):
    man = MeasurementManifest.from_json(open("manifest_verified.json").read())
    if not man.verified:
        raise SystemExit("manifest not verified -- run validate first (R2)")
    wc = json.load(open("witness_counts.json"))
    pc = json.load(open("physics_counts.json"))
    ref = json.load(open("bundle/reference.json"))
    links = man.links

    # per-link readout errors from cal circuits
    m0 = link_marginals(wc["cal_0"], man)          # P(read 1 | prep 0)
    m1 = link_marginals(wc["cal_1"], man)          # 1 - P(read 1 | prep 1)
    e0 = {l: m0[l] for l in links}
    e1 = {l: 1.0 - m1[l] for l in links}

    def profile(counts, nboot=200, rng=np.random.default_rng(7)):
        dec = decode_counts(counts, man)
        tups = list(dec.keys())
        w = np.array([dec[t] for t in tups], float)
        tot = int(w.sum())
        arr = np.array(tups)

        def one(weights):
            out = np.zeros(N)
            for x in range(N):
                a, b = x, (x + 1) % N
                j00 = weights[(arr[:, a] == 0) & (arr[:, b] == 0)].sum()
                j01 = weights[(arr[:, a] == 0) & (arr[:, b] == 1)].sum()
                j10 = weights[(arr[:, a] == 1) & (arr[:, b] == 0)].sum()
                j11 = weights[(arr[:, a] == 1) & (arr[:, b] == 1)].sum()
                p4 = np.array([j00, j01, j10, j11]) / max(1.0, weights.sum())
                q = _pair_correct(p4, (e0[a], e1[a]), (e0[b], e1[b]))
                out[x] = q[1] + q[2]
            return out

        mean = one(w)
        boots = np.empty((nboot, N))
        for i in range(nboot):
            boots[i] = one(rng.multinomial(tot, w / tot).astype(float))
        return mean, boots.std(axis=0)

    results = {"per_arm": {}}
    for arm in ARMS:
        results["per_arm"][arm] = {}
        for n in STEPS:
            ms, ss = profile(pc[f"{arm}_str_n{n}"])
            mv, sv = profile(pc[f"{arm}_vac_n{n}"])
            sub = ms - mv
            err = np.sqrt(ss ** 2 + sv ** 2)
            exact = np.array(ref[f"arm_{arm}"][str(n)]["subtracted"])
            z = (sub - exact) / np.maximum(err, 1e-9)
            results["per_arm"][arm][n] = dict(
                subtracted=sub.tolist(), err=err.tolist(),
                exact=exact.tolist(), max_abs_z=float(np.max(np.abs(z))))
    # mirrors: the echo inverts the X-prep too, so ideal return = all zeros
    tgt = tuple(0 for _ in range(N))
    ro_zero = float(np.prod([1.0 - e0[l] for l in links]))  # P(read all-0|all-0)
    mret = {}
    for n in STEPS:
        dec = decode_counts(pc[f"A_mirror_n{n}"], man)
        tot = sum(dec.values())
        raw = dec.get(tgt, 0) / tot
        mret[n] = min(1.0, raw / max(1e-6, ro_zero))  # readout-corrected
    results["mirror_return"] = {str(k): v for k, v in mret.items()}
    # ODR-lite rescale
    for arm in ARMS:
        for n in STEPS:
            f = max(0.05, np.sqrt(mret[n]))
            r = results["per_arm"][arm][n]
            resc = np.array(r["subtracted"]) / f
            exact = np.array(r["exact"])
            err = np.array(r["err"]) / f
            r["rescaled"] = resc.tolist()
            r["rescaled_max_abs_z"] = float(
                np.max(np.abs((resc - exact) / np.maximum(err, 1e-9))))
    # scrambled control
    msc, ssc = profile(pc["scram_n10"])
    ex = np.array(ref["scrambled_n10"]["profile"])
    chi2 = float(np.mean(((msc - ex) / np.maximum(ssc, 1e-9)) ** 2))
    results["scrambled"] = dict(profile=msc.tolist(), err=ssc.tolist(),
                                exact=ex.tolist(), chi2_per_dof=chi2)
    json.dump(results, open("results.json", "w"), indent=1)

    print("\n=== round 1 analysis ===")
    print(f" mirror return prob: " +
          " ".join(f"n={n}:{mret[n]:.3f}" for n in STEPS))
    print(f" scrambled control: chi2/dof = {chi2:.2f} "
          f"({'OK' if chi2 < 3 else 'INVESTIGATE'})")
    for arm in ARMS:
        for n in STEPS:
            r = results["per_arm"][arm][n]
            print(f" arm {arm} t={n*0.5:.1f}: raw max|z|={r['max_abs_z']:.1f}"
                  f"  rescaled max|z|={r['rescaled_max_abs_z']:.1f}")
    print("wrote results.json")


# -------------------------------------------------------------------- cli

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["rings", "submit-witness", "fetch",
                                    "validate", "submit-physics", "analyze",
                                    "all"])
    ap.add_argument("--backend", default="ibm_marrakesh")
    ap.add_argument("--ring", default=None)
    ap.add_argument("--job", default=None, choices=[None, "witness",
                                                    "physics"])
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--instance", default=None,
                    help="IBM Cloud instance CRN (pin the OPEN instance, "
                         "e.g. preContinua3 -- never the paygo one)")
    a = ap.parse_args()

    if a.instance:
        s = load_session()
        s["instance"] = a.instance
        save_session(s)
        print(f"instance pinned: {a.instance[:40]}...")

    if a.cmd == "rings":
        if a.ring:
            ring = [int(x) for x in a.ring.split(",")]
        else:
            be = get_backend(a.backend)
            top, twoq = find_rings(be)
            print(f"best 12-rings on {a.backend} (2Q gate: {twoq}):")
            for sc, ge, re_, cyc in top:
                print(f"  score={sc:.4f} (2Q err {ge:.4f}, readout {re_:.4f})"
                      f": {cyc}")
            ring = top[0][3]
        s = load_session()
        s.update(ring=ring, backend=a.backend)
        save_session(s)
        print(f"ring saved: {ring}")

    elif a.cmd == "submit-witness":
        if a.synthetic:
            json.dump(synthesize(JOB_W), open("witness_counts.json", "w"))
            s = load_session()
            s.setdefault("ring", list(range(N)))
            s["backend"] = "synthetic"
            save_session(s)
            print("synthetic witness_counts.json written")
        else:
            be = get_backend(load_session()["backend"])
            submit(JOB_W, {nm: (SHOTS["witness"] if not nm.startswith("cal")
                                else SHOTS["cal"]) for nm in JOB_W}, be,
                   "witness")

    elif a.cmd == "fetch":
        fetch(a.job)

    elif a.cmd == "validate":
        s = load_session()
        man = make_manifest(s.get("backend", "?"), s.get("ring", list(range(N))))
        wc = json.load(open("witness_counts.json"))
        res = {k: wc[k] for k in ["all_zeros"] + [f"walk_{k}" for k in range(N)]}
        rep = validate_witness(res, man)
        if rep["passed"]:
            man.bit_order = rep["bit_order"]
            man.verified = True
            import time
            man.verified_at = time.strftime("%Y-%m-%dT%H:%M:%S")
            open("manifest_verified.json", "w").write(man.to_json())
            print(f"WITNESS PASS  bit_order={rep['bit_order']}  "
                  f"manifest_verified.json written -- physics unlocked")
            errs = link_marginals(wc["all_zeros"], man)
            print(" per-link P(read 1 | all-zeros): " +
                  " ".join(f"{l}:{errs[l]:.3f}" for l in man.links))
        else:
            print("WITNESS FAIL -- do not submit physics. Report:")
            print(json.dumps(rep, indent=1)[:2000])

    elif a.cmd == "submit-physics":
        if not os.path.exists("manifest_verified.json"):
            raise SystemExit("REFUSED (R3): no verified manifest. "
                             "Run witness + validate first.")
        man = MeasurementManifest.from_json(open("manifest_verified.json").read())
        if not man.verified:
            raise SystemExit("REFUSED (R2): manifest present but unverified.")
        if a.synthetic:
            json.dump(synthesize(JOB_P), open("physics_counts.json", "w"))
            print("synthetic physics_counts.json written")
        else:
            be = get_backend(load_session()["backend"])
            submit(JOB_P, {nm: SHOTS["physics"] for nm in JOB_P}, be,
                   "physics")

    elif a.cmd == "analyze":
        analyze(synthetic=a.synthetic)

    elif a.cmd == "all":
        if not a.synthetic:
            raise SystemExit("'all' is only for --synthetic rehearsal")
        for step in ("submit-witness", "validate", "submit-physics",
                     "analyze"):
            print(f"\n--- {step} (synthetic) ---")
            sys.argv = [sys.argv[0], step, "--synthetic"]
            main_once(step, synthetic=True)


def main_once(cmd, synthetic):
    class A:
        pass
    a = A()
    a.cmd, a.synthetic, a.backend, a.ring, a.job = cmd, synthetic, \
        "synthetic", None, None
    _dispatch(a)


def _dispatch(a):
    # thin re-entry used by 'all'; mirrors main()'s branches
    if a.cmd == "submit-witness":
        json.dump(synthesize(JOB_W), open("witness_counts.json", "w"))
        s = load_session()
        s.setdefault("ring", list(range(N)))
        s["backend"] = "synthetic"
        save_session(s)
        print("synthetic witness_counts.json written")
    elif a.cmd == "validate":
        s = load_session()
        man = make_manifest(s.get("backend", "?"), s.get("ring", list(range(N))))
        wc = json.load(open("witness_counts.json"))
        res = {k: wc[k] for k in ["all_zeros"] + [f"walk_{k}" for k in range(N)]}
        rep = validate_witness(res, man)
        if rep["passed"]:
            man.bit_order = rep["bit_order"]
            man.verified = True
            import time
            man.verified_at = time.strftime("%Y-%m-%dT%H:%M:%S")
            open("manifest_verified.json", "w").write(man.to_json())
            print(f"WITNESS PASS  bit_order={rep['bit_order']}")
        else:
            raise SystemExit("WITNESS FAIL in rehearsal -- bug, report")
    elif a.cmd == "submit-physics":
        json.dump(synthesize(JOB_P), open("physics_counts.json", "w"))
        print("synthetic physics_counts.json written")
    elif a.cmd == "analyze":
        analyze(synthetic=True)


if __name__ == "__main__":
    main()
