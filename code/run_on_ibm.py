"""
run_on_ibm.py -- round-1 runner. Subcommands:

  save-account     store the IBM Cloud API key and the OPEN instance CRN (hidden prompt)
  rings            pick the best-calibrated 12-qubit heavy-hex loop
  export-isa       write the transpiled (ISA) circuits of both jobs as QASM; submits nothing
                   (the folder of a job already submitted is left as it is)
  submit-witness   witness+cal job (register-integrity suite first, R3)
  fetch            retrieve a job's counts to JSON (--job witness|physics)
  validate         verify the manifest from witness counts (unlocks physics)
  submit-physics   physics job (REFUSES without a verified manifest, R2)
  analyze          readout-corrected, bootstrapped comparison vs reference, and the
                   PREREGISTRATION.md verdicts, evaluated where the text is definite
                   (results.json labels the two scrambled-control readings)
  all --synthetic  entire flow offline with simulated counts (ideal circuits + global
                   depolarizing mix; NB this is the noise model ODR-lite inverts exactly)
  all --fake NAME  entire flow offline through the real submission path: NAME is a
                   qiskit-ibm-runtime fake backend (e.g. FakeMarrakesh, a calibration
                   snapshot), run in local testing mode on qiskit-aer. Nothing is sent to IBM.

State (session.json, counts, manifest, results) lives in --workdir (default <repo>/hardware_run,
or <repo>/runs/synthetic and <repo>/runs/fake_NAME for a rehearsal); the bundle is read from
--bundle (default <repo>/bundle). Network commands need qiskit-ibm-runtime and a saved account;
--fake needs qiskit-ibm-runtime but no account, and --synthetic needs neither.

Refined 2026-11-04 from the round-1 bundle as received; every change is listed in
CHANGES.md at the repository root.
"""

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
if str(HERE) not in sys.path:          # sibling imports also work under `python -I`
    sys.path.insert(0, str(HERE))

from measurement_manifest import (MeasurementManifest, validate_witness,  # noqa: E402
                                  decode_counts, link_marginals)
from make_bundle import (build_all, JOB_W, JOB_P, SHOTS, N, FLIP, STEPS,  # noqa: E402
                         ARMS, DT)

SESSION = "session.json"
# PREREGISTRATION.md, "Pass criteria (round 1)": boundary sites x=5,8 and interior x=6,7
PREREG_SITES = (5, 6, 7, 8)
PREREG_T_PASS = 3.0          # t <= 3 carries a pass/fail verdict; t = 4, 5 are report-only
PREREG_Z = 3.0               # "within 3 sigma"
PREREG_READOUT = 0.05        # witness: "per-link readout error < 5%"
FAR_SITES = (0, 1, 2, 3, 10, 11)   # >= 2 sites from the string boundaries x=5,8

_STATE = {"workdir": REPO / "hardware_run", "bundle": REPO / "bundle",
          "fake": None, "seed": 20261104, "backend_obj": None}


def _p(name):
    return Path(_STATE["workdir"]) / name


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def load_session():
    f = _p(SESSION)
    return json.loads(f.read_text()) if f.exists() else {}


def save_session(s):
    _p(SESSION).write_text(json.dumps(s, indent=1, default=str))


# ------------------------------------------------------------- ring finder

def find_rings(backend, top=5, max_readout=PREREG_READOUT):
    """All 12-cycles in the coupling graph, scored by calibration. Rings with any
    qubit whose calibrated readout error is >= max_readout are listed last (the
    pre-registered witness requires every link's readout error < 5%)."""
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
        worst_ro = max(erd(q) for q in cyc)
        scored.append((worst_ro >= max_readout, ge + 0.5 * re, ge, re, list(cyc)))
    scored.sort(key=lambda r: (r[0], r[1]))
    n_bad = sum(1 for r in scored if r[0])
    return [r[1:] for r in scored[:top]], twoq, dict(n_rings=len(scored), n_readout_excluded=n_bad)


# -------------------------------------------------------------- transpile

def check_ring(ring, backend):
    """A ring must be 12 distinct qubits, each consecutive pair (cyclically) coupled."""
    edges = {tuple(sorted(e)) for e in backend.coupling_map.get_edges()}
    bad = [(ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))
           if tuple(sorted((ring[i], ring[(i + 1) % len(ring)]))) not in edges]
    if len(ring) != N or len(set(ring)) != N or bad:
        raise SystemExit(f"REFUSED: ring {ring} is not a coupled {N}-cycle on {backend.name} "
                         f"(uncoupled pairs: {bad})")


def expected_cost(name):
    """2Q depth and 2Q count of each circuit after transpiling 1:1 onto a ring (RZZ = 2 CZ):
    physics 12 + 16n and 72 + 96n; mirrors twice that; scram_n10 like n = 10; witness/cal 0."""
    if name.startswith(("all_", "walk_", "cal_")):
        return 0, 0
    n = int(name.rsplit("_n", 1)[1])
    d, c = 12 + 16 * n, 72 + 96 * n
    return (2 * d, 2 * c) if "_mirror_" in name else (d, c)


def transpiled_job(names, ring, backend):
    from qiskit import transpile
    check_ring(ring, backend)
    circs = build_all()
    tqs = []
    for nm in names:
        tq = transpile(circs[nm], backend=backend, initial_layout=ring,
                       optimization_level=1, seed_transpiler=7)
        d2 = tq.depth(lambda i: i.operation.num_qubits == 2)
        c2 = sum(1 for i in tq.data if i.operation.num_qubits == 2)
        if (d2, c2) != expected_cost(nm):
            raise SystemExit(f"REFUSED: {nm} transpiled to 2Q depth {d2} / count {c2}, expected "
                             f"{expected_cost(nm)} -- routing or optimisation changed the circuit")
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
    if _STATE["fake"]:
        raise SystemExit("no IBM service in --fake mode (local jobs are written at submission)")
    from qiskit_ibm_runtime import QiskitRuntimeService
    inst = load_session().get("instance")
    return (QiskitRuntimeService(instance=inst) if inst
            else QiskitRuntimeService())


def get_backend(name):
    if _STATE["fake"]:
        if _STATE["backend_obj"] is None or _STATE.get("backend_fake") != _STATE["fake"]:
            from qiskit_ibm_runtime import fake_provider
            be = getattr(fake_provider, _STATE["fake"])()
            # exact noisy simulation (12 active qubits) with a fixed sampling seed
            be.set_options(method="density_matrix", seed_simulator=_STATE["seed"])
            _STATE["backend_obj"], _STATE["backend_fake"] = be, _STATE["fake"]
        return _STATE["backend_obj"]
    return get_service().backend(name)


def _confirm_submission(tag, names, shots_map, backend, ring, tqs):
    """Real hardware only. Refuses unless all of these hold:
      * a CRN is pinned in session.json (save-account or --instance);
      * the service's active instance is that CRN, and so is the backend's own instance, which is
        where qiskit-ibm-runtime 0.51 sends the job;
      * the instance's plan reads as the Open Plan. A plan that cannot be read (qiskit-ibm-runtime
        0.51 lists it as "unknown") is refused unless --allow-unverified-plan; a plan that is not
        Open is refused unless --allow-paid-plan.
    Then it shows what is about to be spent and waits for 'yes' typed at a terminal; piped input is
    refused. There is no flag that skips the prompt."""
    pinned = load_session().get("instance")
    total = sum(shots_map[nm] for nm in names)
    d2 = max(tq.depth(lambda i: i.operation.num_qubits == 2) for tq in tqs)
    print(f"\nabout to submit the {tag} job: {len(names)} circuits, {total} shots, "
          f"max 2Q depth {d2}\n  backend  {backend.name}\n  ring     {ring}\n"
          f"  pinned   {pinned}")
    if not pinned:
        raise SystemExit("REFUSED: no IBM Cloud instance is pinned in session.json. Run save-account "
                         "(it pins the CRN you type) or pass --instance 'crn:...', so that a paid "
                         "instance is never used by default.")
    svc = get_service()
    try:
        active = svc.active_instance()          # the CRN the service will really use
    except Exception:
        active = None
    be_inst = getattr(backend, "_instance", None)   # the CRN a job on this backend is sent to
    print(f"  active   {active}\n  backend instance {be_inst}")
    if active != pinned:
        raise SystemExit(f"REFUSED: the service would use {active!r}, not the pinned {pinned}")
    if be_inst != pinned:
        raise SystemExit(f"REFUSED: the backend belongs to instance {be_inst!r}, not the pinned {pinned}")
    plan, pricing = None, None
    try:
        for i in svc.instances():
            if i.get("crn") == pinned:
                plan, pricing = i.get("plan"), i.get("pricing_type")
    except Exception:
        pass
    # qiskit-ibm-runtime 0.51 lists a plan its catalog lookup failed on as "unknown", not as None
    unread = not plan or str(plan).strip().lower() == "unknown"
    print(f"  plan     {'unknown (could not be read)' if unread else plan} (pricing: {pricing or 'unknown'})")
    if unread and not _STATE.get("allow_unverified"):
        raise SystemExit("REFUSED: the pinned instance's plan could not be read. Check on "
                         "quantum.cloud.ibm.com that it is the Open Plan, then pass "
                         "--allow-unverified-plan.")
    paid = ((not unread and "open" not in str(plan).lower())
            or (pricing and str(pricing).lower() not in ("free", "unknown")))
    if paid and not _STATE.get("allow_paid"):
        raise SystemExit(f"REFUSED: the instance's plan is {plan!r} (pricing {pricing!r}), not the "
                         "Open Plan. Pass --allow-paid-plan only if you really mean to pay.")
    if sys.stdin is None or not sys.stdin.isatty():
        raise SystemExit("REFUSED: the confirmation must be typed at a terminal; piped input is not accepted")
    if input("type yes to submit (this uses QPU time on that instance): ").strip() != "yes":
        raise SystemExit("not submitted")


def _write_counts(tag, res, names):
    out = {}
    for i, nm in enumerate(names):
        out[nm] = dict(res[i].data.c.get_counts())
    fn = _p(f"{tag}_counts.json")
    fn.write_text(json.dumps(out, indent=0))
    print(f"wrote {fn} ({len(out)} circuits)")


def export_isa(names, backend, tag):
    """Transpile exactly as for submission and keep the ISA circuits as OpenQASM 3 in
    <workdir>/isa_qasm_<tag>/ (physical qubits). Needs no runtime primitive, so it is also the
    manual fallback if submission through SamplerV2 fails. The folder of a job that session.json
    records as submitted is never rewritten: it holds the circuits that were sent, and their
    sha256 is in job_<tag>."""
    from qiskit.qasm3 import dumps as qasm3_dumps
    s = load_session()
    if "ring" not in s:
        raise SystemExit("REFUSED: no ring in session.json; run rings first")
    ring = s["ring"]
    if backend.name != s.get("backend"):
        raise SystemExit(f"REFUSED: this --workdir's backend is {s.get('backend')}, not {backend.name}. Pass the "
                         "--fake NAME that rings used, or run rings for this backend in a new --workdir")
    tqs = transpiled_job(names, ring, backend)
    if f"job_{tag}" in s:
        print(f"{tag}: already submitted as job {s[f'job_{tag}'].get('id')}; isa_qasm_{tag}/ is left as it is")
        return ring, tqs
    isa = _p(f"isa_qasm_{tag}")
    isa.mkdir(exist_ok=True)
    for tq, nm in zip(tqs, names):
        (isa / f"{nm}.qasm").write_text(qasm3_dumps(tq))
    return ring, tqs


def submit(names, shots_map, backend, tag):
    done = load_session().get(f"job_{tag}")
    if done:
        raise SystemExit(f"REFUSED: session.json already records a {tag} job ({done.get('id')}), and "
                         f"isa_qasm_{tag}/ holds its circuits. A new attempt goes in a new --workdir, so "
                         f"that the evidence of this one is kept.")
    ring, tqs = export_isa(names, backend, tag)      # kept before anything can fail or prompt
    if not _STATE["fake"]:
        _confirm_submission(tag, names, shots_map, backend, ring, tqs)
    from qiskit_ibm_runtime import SamplerV2
    sampler = SamplerV2(mode=backend)
    o = sampler.options
    o.dynamical_decoupling.enable = True
    o.dynamical_decoupling.sequence_type = "XY4"
    o.twirling.enable_gates = True
    o.twirling.enable_measure = True
    pubs = [(tq, None, shots_map[nm]) for tq, nm in zip(tqs, names)]
    t0 = time.time()
    job = sampler.run(pubs)
    sent = _utc()
    if _STATE["fake"]:      # a local job runs here, and is recorded only once its counts are written
        _write_counts(tag, job.result(), names)
    s = load_session()
    s[f"job_{tag}"] = dict(id=job.job_id(), names=names, backend=backend.name, ring=ring,
                           instance=getattr(backend, "_instance", None),
                           submitted_utc=sent, local_fake=bool(_STATE["fake"]),
                           isa_sha256={nm: _sha256(_p(f"isa_qasm_{tag}") / f"{nm}.qasm") for nm in names})
    if _STATE["fake"]:
        s[f"job_{tag}"]["local_seconds"] = round(time.time() - t0, 1)
    save_session(s)
    print(f"submitted {tag}: job_id={job.job_id()}  ({len(names)} circuits)")


def fetch(tag):
    s = load_session()
    info = s[f"job_{tag}"]
    if info.get("local_fake"):
        if not _p(f"{tag}_counts.json").exists():
            raise SystemExit(f"REFUSED: the local fake-backend {tag} job {info.get('id')} wrote no counts, and a "
                             "local job cannot be fetched. Rehearse again in a new --workdir")
        print(f"{tag}: local fake-backend job; counts were written at submission")
        return
    svc = get_service()
    job = svc.job(info["id"])
    res = job.result()
    _write_counts(tag, res, info["names"])
    for k in ("metrics", "usage"):
        try:
            info[k] = getattr(job, k)()
        except Exception as e:  # record, never fail the fetch over bookkeeping
            info[k] = f"unavailable: {type(e).__name__}"
    info["fetched_utc"] = _utc()
    save_session(s)
    if info.get("usage") == 0:
        print(f"usage reads 0: IBM may not have finished counting it. Run fetch --job {tag} again "
              "in a few minutes before comparing it with the estimate.")


def save_account():
    """Joey types the key; it goes straight to qiskit-ibm-runtime's account file
    (~/.qiskit/qiskit-ibm.json) and is never echoed, logged or put in shell history."""
    import getpass
    from qiskit_ibm_runtime import QiskitRuntimeService
    token = getpass.getpass("IBM Cloud API key (hidden): ").strip()
    crn = input("CRN of the OPEN-plan instance (not the paygo one): ").strip()
    if not token or not crn.startswith("crn:"):
        raise SystemExit("not saved: need a key and a CRN starting with 'crn:'")
    QiskitRuntimeService.save_account(channel="ibm_quantum_platform", token=token,
                                      instance=crn, set_as_default=True, overwrite=True)
    acct = Path.home() / ".qiskit" / "qiskit-ibm.json"
    if acct.exists():
        os.chmod(acct, 0o600)      # the key is stored in plain text by qiskit-ibm-runtime
    s = load_session()
    s["instance"] = crn
    save_session(s)
    print("saved; instance pinned in session.json as well")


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


# --------------------------------------------------------------- witness

def prereg_witness(wc, bit_order):
    """PREREGISTRATION.md control 1, as written: every walk_k modal outcome decodes to
    link k alone; per-link readout error < 5% (from cal_0 / cal_1)."""
    man = make_manifest("witness", list(range(N)))
    man.bit_order = bit_order or "index_from_right"
    checks, ok = [], True
    for name in ["all_zeros"] + [f"walk_{k}" for k in range(N)]:
        dec = decode_counts(wc[name], man, _witness_mode=True)
        modal = max(dec, key=dec.get)
        want = tuple(int(name == f"walk_{l}") for l in man.links)
        good = modal == want
        ok &= good
        checks.append(dict(circuit=name, modal_matches=good,
                           modal_fraction=round(dec[modal] / sum(dec.values()), 4)))
    m0 = link_marginals_w(wc["cal_0"], man)
    m1 = link_marginals_w(wc["cal_1"], man)
    ro = {l: dict(p1_given_0=round(m0[l], 5), p0_given_1=round(1 - m1[l], 5)) for l in man.links}
    worst = max(max(v["p1_given_0"], v["p0_given_1"]) for v in ro.values())
    ok &= worst < PREREG_READOUT
    return dict(passed=bool(ok), modal_checks=checks, readout=ro,
                worst_readout_error=worst, threshold=PREREG_READOUT)


def link_marginals_w(counts, man):
    dec = decode_counts(counts, man, _witness_mode=True)
    tot = sum(dec.values())
    return {ln: sum(t[i] * c for t, c in dec.items()) / tot for i, ln in enumerate(man.links)}


def do_validate():
    s = load_session()
    w = s.get("job_witness")
    if w is not None and (w.get("ring"), w.get("backend")) != (s.get("ring"), s.get("backend")):
        raise SystemExit(f"REFUSED: the witness counts are from ring {w.get('ring')} on {w.get('backend')}, "
                         f"not the current ring {s.get('ring')} on {s.get('backend')}. A new ring or "
                         "backend needs a new witness job, in a new --workdir")
    if "job_physics" in s and _p("manifest_verified.json").exists():
        raise SystemExit("REFUSED: the physics job was submitted on this manifest_verified.json, so validate "
                         "does not rewrite it; witness_report.json holds the witness verdict")
    man = make_manifest(s.get("backend", "?"), s.get("ring", list(range(N))))
    wc = json.loads(_p("witness_counts.json").read_text())
    res = {k: wc[k] for k in ["all_zeros"] + [f"walk_{k}" for k in range(N)]}
    rep = validate_witness(res, man)
    pre = prereg_witness(wc, rep.get("bit_order")) if rep["passed"] else None
    report = dict(marginal_suite=rep, preregistered=pre, at=_utc())
    _p("witness_report.json").write_text(json.dumps(report, indent=1, default=str))
    if rep["passed"] and pre["passed"]:
        man.bit_order = rep["bit_order"]
        man.verified = True
        man.verified_at = _utc()
        man.notes += f"; witness job {s.get('job_witness', {}).get('id', 'none (synthetic or manual counts)')}"
        _p("manifest_verified.json").write_text(man.to_json())
        print(f"WITNESS PASS  bit_order={rep['bit_order']}  worst readout error "
              f"{pre['worst_readout_error']:.4f} (< {PREREG_READOUT})  "
              f"manifest_verified.json written -- physics unlocked")
        errs = link_marginals(wc["all_zeros"], man)
        print(" per-link P(read 1 | all-zeros): " +
              " ".join(f"{l}:{errs[l]:.3f}" for l in man.links))
        return True
    old = _p("manifest_verified.json")
    if old.exists():
        old.rename(_p(f"manifest_verified.json.retired-{time.strftime('%Y%m%dT%H%M%S')}"))
        print(" an existing manifest_verified.json was retired (renamed), so physics stays locked")
    print("WITNESS FAIL -- do not submit physics. See witness_report.json")
    if not rep["passed"]:
        print(json.dumps(rep, indent=1, default=str)[:2000])
    else:
        bad = [c["circuit"] for c in pre["modal_checks"] if not c["modal_matches"]]
        print(f" marginal suite passed (bit_order={rep['bit_order']}) but the pre-registered "
              f"criterion failed: modal mismatches {bad or 'none'}, worst readout error "
              f"{pre['worst_readout_error']:.4f} (threshold {PREREG_READOUT})")
    return False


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
    if not _p("manifest_verified.json").exists():
        raise SystemExit("REFUSED: no verified manifest in this --workdir; run validate first (R2)")
    man = MeasurementManifest.from_json(_p("manifest_verified.json").read_text())
    if not man.verified:
        raise SystemExit("manifest not verified -- run validate first (R2)")
    wc = json.loads(_p("witness_counts.json").read_text())
    pc = json.loads(_p("physics_counts.json").read_text())
    ref_path = Path(_STATE["bundle"]) / "reference.json"
    ref = json.loads(ref_path.read_text())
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
        return mean, boots.std(axis=0), boots

    sites = list(PREREG_SITES)
    results = {"per_arm": {}}
    for arm in ARMS:
        results["per_arm"][arm] = {}
        for n in STEPS:
            ms, ss, _ = profile(pc[f"{arm}_str_n{n}"])
            mv, sv, _ = profile(pc[f"{arm}_vac_n{n}"])
            sub = ms - mv
            err = np.sqrt(ss ** 2 + sv ** 2)
            exact = np.array(ref[f"arm_{arm}"][str(n)]["subtracted"])
            z = (sub - exact) / np.maximum(err, 1e-9)
            results["per_arm"][arm][n] = dict(
                subtracted=sub.tolist(), err=err.tolist(),
                exact=exact.tolist(), max_abs_z=float(np.max(np.abs(z))),
                z=z.tolist(), max_abs_z_prereg_sites=float(np.max(np.abs(z[sites]))))

    # Additional error estimate (not the pre-registered one): the as-received bootstrap keeps
    # the readout calibration fixed, which understates errors at high-contrast sites. Here each
    # replicate also resamples cal_0 / cal_1 and re-derives e0, e1. Separate RNG, so every
    # pre-registered number above is unchanged.
    rng_full = np.random.default_rng(8)
    cal = {}
    for k in ("cal_0", "cal_1"):
        d = decode_counts(wc[k], man)
        cal[k] = (np.array(list(d.keys())), np.array(list(d.values()), float))

    def prof_with(arr, weights, e0v, e1v):
        out = np.zeros(N)
        tot = max(1.0, weights.sum())
        for x in range(N):
            a, b = x, (x + 1) % N
            p4 = np.array([weights[(arr[:, a] == i) & (arr[:, b] == j)].sum()
                           for i, j in ((0, 0), (0, 1), (1, 0), (1, 1))]) / tot
            q = _pair_correct(p4, (e0v[a], e1v[a]), (e0v[b], e1v[b]))
            out[x] = q[1] + q[2]
        return out

    def full_boot_err(cs, cv, nboot=200):
        ds, dv = decode_counts(cs, man), decode_counts(cv, man)
        As, ws = np.array(list(ds.keys())), np.array(list(ds.values()), float)
        Av, wv = np.array(list(dv.keys())), np.array(list(dv.values()), float)
        reps = np.empty((nboot, N))
        for i in range(nboot):
            (A0, w0), (A1, w1) = cal["cal_0"], cal["cal_1"]
            r0 = rng_full.multinomial(int(w0.sum()), w0 / w0.sum())
            r1 = rng_full.multinomial(int(w1.sum()), w1 / w1.sum())
            e0v = (A0 * r0[:, None]).sum(0) / r0.sum()
            e1v = 1.0 - (A1 * r1[:, None]).sum(0) / r1.sum()
            rs = rng_full.multinomial(int(ws.sum()), ws / ws.sum()).astype(float)
            rv = rng_full.multinomial(int(wv.sum()), wv / wv.sum()).astype(float)
            reps[i] = prof_with(As, rs, e0v, e1v) - prof_with(Av, rv, e0v, e1v)
        return reps.std(axis=0)

    for arm in ARMS:
        for n in STEPS:
            r = results["per_arm"][arm][n]
            ef = full_boot_err(pc[f"{arm}_str_n{n}"], pc[f"{arm}_vac_n{n}"])
            zf = (np.array(r["subtracted"]) - np.array(r["exact"])) / np.maximum(ef, 1e-9)
            r["err_with_calibration"] = ef.tolist()
            r["max_abs_z_with_calibration_prereg_sites"] = float(np.max(np.abs(zf[sites])))
    # mirrors: the echo inverts the X-prep too, so ideal return = all zeros
    tgt = tuple(0 for _ in range(N))
    ro_zero = float(np.prod([1.0 - e0[l] for l in links]))  # P(read all-0|all-0)
    mret, mraw = {}, {}
    for n in STEPS:
        dec = decode_counts(pc[f"A_mirror_n{n}"], man)
        tot = sum(dec.values())
        raw = dec.get(tgt, 0) / tot
        mraw[n] = raw
        mret[n] = min(1.0, raw / max(1e-6, ro_zero))  # readout-corrected
    results["mirror_return"] = {str(k): v for k, v in mret.items()}
    results["mirror_return_raw"] = {str(k): v for k, v in mraw.items()}
    # Exploratory, not pre-registered: per-site decay from the mirror's own readout-corrected
    # profile. The ideal mirror output is |0...0>, so <Z_x Z_x+1> = 1 at every site, and
    # f_x = sqrt(<Z_x Z_x+1>_measured) is the per-site analogue of ODR-lite's global
    # sqrt(P_return). No bootstrap here (the shared RNG of the pre-registered numbers is untouched).
    e0v = np.array([e0[l] for l in links])
    e1v = np.array([e1[l] for l in links])
    msite = {}
    for n in STEPS:
        d = decode_counts(pc[f"A_mirror_n{n}"], man)
        cm = prof_with(np.array(list(d.keys())), np.array(list(d.values()), float), e0v, e1v)
        msite[n] = np.sqrt(np.clip(1.0 - 2.0 * cm, 1e-6, None))
    results["mirror_site_factor"] = {str(n): v.tolist() for n, v in msite.items()}
    # ODR-lite rescale
    for arm in ARMS:
        for n in STEPS:
            f = max(0.05, np.sqrt(mret[n]))
            r = results["per_arm"][arm][n]
            resc = np.array(r["subtracted"]) / f
            exact = np.array(r["exact"])
            err = np.array(r["err"]) / f
            rz = (resc - exact) / np.maximum(err, 1e-9)
            r["rescale_factor"] = float(f)
            r["rescaled"] = resc.tolist()
            r["rescaled_z"] = rz.tolist()
            r["rescaled_max_abs_z"] = float(np.max(np.abs(rz)))
            r["rescaled_max_abs_z_prereg_sites"] = float(np.max(np.abs(rz[sites])))
            rzf = (resc - exact) / np.maximum(np.array(r["err_with_calibration"]) / f, 1e-9)
            r["rescaled_max_abs_z_with_calibration_prereg_sites"] = float(np.max(np.abs(rzf[sites])))
            fs = np.maximum(msite[n], 0.05)
            sres = np.array(r["subtracted"]) / fs
            sz = (sres - exact) / np.maximum(np.array(r["err_with_calibration"]) / fs, 1e-9)
            r["site_rescaled_exploratory"] = sres.tolist()
            r["site_rescaled_max_abs_z_prereg_sites_exploratory"] = float(np.max(np.abs(sz[sites])))
    # scrambled control
    msc, ssc, bsc = profile(pc["scram_n10"])
    ex = np.array(ref["scrambled_n10"]["profile"])
    chi2 = float(np.mean(((msc - ex) / np.maximum(ssc, 1e-9)) ** 2))
    # boundary-structure score: PREREGISTRATION.md names it but does not define it.
    # Operationalised here (see PREREGISTRATION_AMENDMENT_1.md, a draft awaiting Joey):
    # B = mean residual at the string boundaries x=5,8 minus mean residual at the far
    # sites, residual = measured - exact, sigma from the same bootstrap resamples.
    resid_boot = bsc - ex
    bb = resid_boot[:, [5, 8]].mean(axis=1) - resid_boot[:, list(FAR_SITES)].mean(axis=1)
    bscore = float((msc - ex)[[5, 8]].mean() - (msc - ex)[list(FAR_SITES)].mean())
    results["scrambled"] = dict(profile=msc.tolist(), err=ssc.tolist(),
                                exact=ex.tolist(), chi2_per_dof=chi2,
                                boundary_score=bscore, boundary_score_err=float(bb.std()))

    # ---------------- the pre-registered verdicts, evaluated where the text is definite
    verdicts = {"criteria": "PREREGISTRATION.md (round 1), 'Pass criteria'", "arms": {}}
    for arm in ARMS:
        rows = {}
        for n in STEPS:
            r = results["per_arm"][arm][n]
            t = n * DT
            raw_ok = r["max_abs_z_prereg_sites"] <= PREREG_Z
            resc_ok = r["rescaled_max_abs_z_prereg_sites"] <= PREREG_Z
            if t <= PREREG_T_PASS + 1e-9:
                v = "PASS" if (raw_ok or resc_ok) else "FAIL"
            else:
                v = "REPORT"
            rows[f"t={t:.1f}"] = dict(steps=n, verdict=v, raw_within_3sigma=raw_ok,
                                      rescaled_within_3sigma=resc_ok,
                                      raw_max_abs_z_sites_5to8=round(r["max_abs_z_prereg_sites"], 3),
                                      rescaled_max_abs_z_sites_5to8=round(
                                          r["rescaled_max_abs_z_prereg_sites"], 3))
        gated = [v for v in rows.values() if v["verdict"] != "REPORT"]
        verdicts["arms"][arm] = dict(
            by_time=rows,
            pass_t_le_3=all(v["verdict"] == "PASS" for v in gated),
            pass_t_le_3_raw_only=all(v["raw_within_3sigma"] for v in gated),
            pass_t_le_3_rescaled_only=all(v["rescaled_within_3sigma"] for v in gated),
            not_preregistered_with_calibration_errors=dict(
                raw={f"t={n * DT:.1f}": round(results["per_arm"][arm][n][
                    "max_abs_z_with_calibration_prereg_sites"], 3) for n in STEPS},
                rescaled={f"t={n * DT:.1f}": round(results["per_arm"][arm][n][
                    "rescaled_max_abs_z_with_calibration_prereg_sites"], 3) for n in STEPS}))
    verdicts["scrambled"] = dict(
        chi2_per_dof=round(chi2, 3), chi2_ok=chi2 < 3,
        boundary_score=round(bscore, 5), boundary_score_err=round(float(bb.std()), 5),
        boundary_ok=abs(bscore) <= PREREG_Z * float(bb.std()),
        note="chi2 'O(1)' is operationalised as < 3, as the as-received runner printed it; "
             "the boundary score is defined only in the draft amendment")
    results["preregistered"] = verdicts
    results["provenance"] = dict(
        analyzed_utc=_utc(), synthetic=bool(synthetic), fake_backend=_STATE["fake"],
        inputs_sha256={nm: _sha256(_p(nm)) for nm in
                       ("witness_counts.json", "physics_counts.json", "manifest_verified.json")},
        reference_sha256=_sha256(ref_path), runner_sha256=_sha256(__file__))
    _p("results.json").write_text(json.dumps(results, indent=1))

    print("\n=== round 1 analysis ===")
    print(f" mirror return prob: " +
          " ".join(f"n={n}:{mret[n]:.3f}" for n in STEPS))
    print(f" scrambled control: chi2/dof = {chi2:.2f} "
          f"({'OK' if chi2 < 3 else 'INVESTIGATE'}); boundary score "
          f"{bscore:+.4f} +- {bb.std():.4f}")
    for arm in ARMS:
        for n in STEPS:
            r = results["per_arm"][arm][n]
            v = verdicts["arms"][arm]["by_time"][f"t={n * DT:.1f}"]["verdict"]
            print(f" arm {arm} t={n*DT:.1f}: raw max|z|={r['max_abs_z']:.1f} "
                  f"(sites 5-8: {r['max_abs_z_prereg_sites']:.1f})  rescaled "
                  f"max|z|={r['rescaled_max_abs_z']:.1f} (sites 5-8: "
                  f"{r['rescaled_max_abs_z_prereg_sites']:.1f})  -> {v}")
    for arm in ARMS:
        a = verdicts["arms"][arm]
        print(f" PREREGISTERED arm {arm}, t<=3: {'PASS' if a['pass_t_le_3'] else 'FAIL'} "
              f"(raw alone {'PASS' if a['pass_t_le_3_raw_only'] else 'FAIL'}, "
              f"rescaled alone {'PASS' if a['pass_t_le_3_rescaled_only'] else 'FAIL'})")
    print(f"wrote {_p('results.json')}")


# -------------------------------------------------------------------- cli

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["save-account", "rings", "export-isa", "submit-witness", "fetch",
                                    "validate", "submit-physics", "analyze", "all"])
    ap.add_argument("--backend", default="ibm_marrakesh")
    ap.add_argument("--ring", default=None)
    ap.add_argument("--job", default=None, choices=[None, "witness",
                                                    "physics"])
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--fake", default=None, metavar="FAKE_BACKEND",
                    help="run locally on a qiskit-ibm-runtime fake backend, e.g. FakeMarrakesh")
    ap.add_argument("--seed", type=int, default=20261104, help="sampling seed for --fake")
    ap.add_argument("--instance", default=None,
                    help="CRN (crn:...) of the Open-plan IBM Cloud instance to pin; never a paid one")
    ap.add_argument("--workdir", default=None, help="state/counts/results folder")
    ap.add_argument("--bundle", default=None, help="bundle folder (reference.json)")
    ap.add_argument("--allow-paid-plan", action="store_true",
                    help="permit submitting to an instance whose plan is not the Open Plan")
    ap.add_argument("--allow-unverified-plan", action="store_true",
                    help="permit submitting when the instance's plan cannot be read "
                         "(check it is the Open Plan first)")
    a = ap.parse_args(argv)

    if a.workdir:
        _STATE["workdir"] = Path(a.workdir).resolve()
    elif a.synthetic or a.fake:
        _STATE["workdir"] = REPO / "runs" / ("synthetic" if a.synthetic else f"fake_{a.fake}")
    hw, wd = (REPO / "hardware_run").resolve(), Path(_STATE["workdir"]).resolve()
    if (a.synthetic or a.fake) and (wd == hw or hw in wd.parents):
        raise SystemExit("REFUSED: rehearsals may not write into hardware_run/ (the real evidence folder)")
    if a.instance and not a.instance.startswith("crn:"):
        raise SystemExit("REFUSED: --instance takes the instance's CRN (crn:...), not its name")
    _STATE["allow_paid"] = a.allow_paid_plan
    _STATE["allow_unverified"] = a.allow_unverified_plan
    if a.bundle:
        _STATE["bundle"] = Path(a.bundle).resolve()
    _STATE["fake"], _STATE["seed"] = a.fake, a.seed
    Path(_STATE["workdir"]).mkdir(parents=True, exist_ok=True)

    if a.instance:
        s = load_session()
        s["instance"] = a.instance
        save_session(s)
        print(f"instance pinned: {a.instance[:40]}...")

    if a.cmd == "save-account":
        save_account()

    elif a.cmd == "rings":
        cmd_rings(a)

    elif a.cmd == "export-isa":
        bname = load_session().get("backend")
        if a.synthetic or bname == "synthetic":
            raise SystemExit("REFUSED: export-isa transpiles for a real or --fake backend; "
                             "a --synthetic session has none")
        if not bname:
            raise SystemExit("REFUSED: export-isa needs the ring and backend in session.json: run rings first")
        be = get_backend(bname)
        export_isa(JOB_W, be, "witness")
        export_isa(JOB_P, be, "physics")
        print(f"ISA circuits in {_p('isa_qasm_witness')} and {_p('isa_qasm_physics')} (nothing submitted)")

    elif a.cmd == "submit-witness":
        if a.synthetic:
            if "job_witness" in load_session():
                raise SystemExit("REFUSED: session.json records a witness job, and synthetic counts would "
                                 "replace its counts. Rehearse in a new --workdir")
            _p("witness_counts.json").write_text(json.dumps(synthesize(JOB_W)))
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
        if a.job is None:
            raise SystemExit("fetch needs --job witness or --job physics")
        fetch(a.job)

    elif a.cmd == "validate":
        do_validate()

    elif a.cmd == "submit-physics":
        if not _p("manifest_verified.json").exists():
            raise SystemExit("REFUSED (R3): no verified manifest. "
                             "Run witness + validate first.")
        man = MeasurementManifest.from_json(_p("manifest_verified.json").read_text())
        if not man.verified:
            raise SystemExit("REFUSED (R2): manifest present but unverified.")
        s = load_session()
        w = s.get("job_witness")
        if w is not None and (w.get("ring"), w.get("backend")) != (s.get("ring"), s.get("backend")):
            raise SystemExit(f"REFUSED (R2): the witness job ran on ring {w.get('ring')} on {w.get('backend')}, "
                             f"not the current ring {s.get('ring')} on {s.get('backend')}; a new ring or "
                             "backend needs a new witness job, in a new --workdir")
        if not (a.synthetic or a.fake):
            wid = s.get("job_witness", {}).get("id")
            if (man.device != s.get("backend") or s.get("backend") in (None, "synthetic")
                    or str(man.device).startswith("fake_") or not wid or wid not in man.notes):
                raise SystemExit("REFUSED (R2): the verified manifest is not from this session's own "
                                 f"witness job on {s.get('backend')} (manifest device {man.device!r})")
        if a.synthetic:
            if "job_physics" in s:
                raise SystemExit("REFUSED: session.json records a physics job, and synthetic counts would "
                                 "replace its counts. Rehearse in a new --workdir")
            _p("physics_counts.json").write_text(json.dumps(synthesize(JOB_P)))
            print("synthetic physics_counts.json written")
        else:
            be = get_backend(load_session()["backend"])
            submit(JOB_P, {nm: SHOTS["physics"] for nm in JOB_P}, be,
                   "physics")

    elif a.cmd == "analyze":
        analyze(synthetic=a.synthetic)

    elif a.cmd == "all":
        if not (a.synthetic or a.fake):
            raise SystemExit("'all' is only for offline rehearsal: --synthetic or --fake NAME")
        flags = ["--workdir", str(_STATE["workdir"]), "--bundle", str(_STATE["bundle"])]
        flags += ["--synthetic"] if a.synthetic else ["--fake", a.fake, "--seed", str(a.seed)]
        steps = (["submit-witness", "validate", "submit-physics", "analyze"] if a.synthetic else
                 ["rings", "submit-witness", "validate", "submit-physics", "analyze"])
        for step in steps:
            print(f"\n--- {step} ({'synthetic' if a.synthetic else a.fake}) ---", flush=True)
            if step == "submit-physics" and not _p("manifest_verified.json").exists():
                raise SystemExit("witness failed in rehearsal: physics not submitted")
            main([step] + flags)


def cmd_rings(a):
    if a.ring:
        ring = [int(x) for x in a.ring.split(",")]
        be = get_backend(a.backend)
        name = be.name
        check_ring(ring, be)
    else:
        be = get_backend(a.backend)
        name = be.name
        top, twoq, info = find_rings(be)
        print(f"best 12-rings on {name} (2Q gate: {twoq}; {info['n_rings']} rings, "
              f"{info['n_readout_excluded']} with a qubit at readout error >= "
              f"{PREREG_READOUT} ranked last):")
        for sc, ge, re_, cyc in top:
            print(f"  score={sc:.4f} (2Q err {ge:.4f}, readout {re_:.4f})"
                  f": {cyc}")
        ring = top[0][3]
    s = load_session()
    backend = name if a.fake else a.backend
    w = s.get("job_witness")
    if w is not None and (w.get("ring"), w.get("backend")) != (ring, backend):
        raise SystemExit(f"REFUSED: this --workdir holds a witness job on ring {w.get('ring')} on "
                         f"{w.get('backend')}; the ring and backend cannot change here. A new ring or "
                         "backend needs a new witness job, in a new --workdir")
    held = [f for f in ("witness_counts.json", "manifest_verified.json") if _p(f).exists()]
    if w is None and held and (s.get("ring"), s.get("backend")) != (ring, backend):
        raise SystemExit(f"REFUSED: this --workdir holds {' and '.join(held)} for ring {s.get('ring')} on "
                         f"{s.get('backend')}, with no witness job recorded; the ring and backend cannot "
                         "change here. A new ring or backend needs new witness counts, in a new --workdir")
    if not a.ring and w is None:    # the ranking that chose the ring; kept once a witness job exists
        s["ring_candidates"] = [dict(score=float(sc), err2q=float(ge), err_readout=float(re_),
                                     ring=cyc) for sc, ge, re_, cyc in top]
    s.update(ring=ring, backend=backend)
    save_session(s)
    print(f"ring saved: {ring}")


if __name__ == "__main__":
    main()
