"""
run_on_ibm.py -- round-1 runner, with the round-2 (Arm N) and round-1b jobs. Subcommands:

  save-account     store the IBM Cloud API key and the OPEN instance CRN (hidden prompt)
  rings            pick the best-calibrated 12-qubit heavy-hex loop
  export-isa       write the transpiled (ISA) circuits of the witness and physics jobs (or of the
                   job named by --job) as QASM; submits nothing (the folder of a job already
                   submitted is left as it is). For a real --job round1b it first runs
                   submit-round1b's pre-registration gate with this folder and this session's backend
  submit-witness   witness+cal job (register-integrity suite first, R3)
  fetch            retrieve a job's counts to JSON (--job witness|physics|armN|round1b)
  validate         verify the manifest from witness counts (unlocks physics, Arm N and round 1b)
  submit-physics   physics job (REFUSES without a verified manifest, R2)
  analyze          readout-corrected, bootstrapped comparison vs reference, and the
                   PREREGISTRATION.md verdicts, evaluated where the text is definite
                   (results.json labels the two scrambled-control readings)
  submit-armN      Arm N job (round 2, the alpha sweep of bundle_armN/): refuses as submit-physics
                   does, and refuses circuits that differ from the bundle_armN as received
  analyze-armN     Arm N analysis on the witness job's readout calibration: the
                   PREREGISTRATION_armN.md verdicts evaluated as written, armN.py's own rule
                   (without its ODR-lite), the selectivity ratio and its inverse, and the
                   statistics of the draft amendment (results_armN.json); never ODR-lite
  submit-round1b   round-1b job (the paper's protocol, candidates/round1b/): refuses as
                   submit-physics does, refuses circuits that differ from their pins in
                   paper_protocol.py, and, for a real submission, refuses until
                   preregistration/PREREGISTRATION_round1b.md is adopted and committed
  analyze-round1b  round-1b analysis: readout correction from the job's own cal_0 and cal_1, ODR
                   per site from the same-depth reference circuits, joint bootstrap errors, and the
                   draft pre-registration's verdict (results_round1b.json)
  all --synthetic  entire flow offline with simulated counts (ideal circuits + global
                   depolarizing mix; NB this is the noise model ODR-lite inverts exactly)
  all --fake NAME  entire flow offline through the real submission path: NAME is a
                   qiskit-ibm-runtime fake backend (e.g. FakeMarrakesh, a calibration
                   snapshot), run in local testing mode on qiskit-aer. Nothing is sent to IBM.
  all-armN --synthetic | --fake NAME   the same for the witness and Arm N jobs
  all-round1b --synthetic | --fake NAME   the same for the witness and round-1b jobs
  check-round1b    the pre-registration gate of a real round-1b submission (--backend NAME) from
                   --workdir, on its own: run it before the witness job, so that no QPU time is spent
                   on a job the gate would refuse. Submits nothing and contacts nothing
  resolve-pending  after a real submission interrupted after the typed yes: --id JOB_ID records the
                   job found in IBM's job list, --none drops the marker (--job names the job); --id
                   also corrects an id it recorded that fetch never fetched

State (session.json, counts, manifest, results) lives in --workdir (default <repo>/hardware_run,
or <repo>/runs/synthetic and <repo>/runs/fake_NAME for a rehearsal); the bundles are read from
--bundle (default <repo>/bundle), --bundle-armN (default <repo>/bundle_armN) and --bundle-round1b
(default <repo>/candidates/round1b/bundle). Network commands
need qiskit-ibm-runtime and a saved account; --fake needs qiskit-ibm-runtime but no account, and
--synthetic needs neither.

Refined 2026-11-04 from the round-1 bundle as received, Arm N added 2026-11-05, round 1b's hardware
path 2026-11-10; every change is listed in CHANGES.md at the repository root.
"""

import argparse
import calendar
import datetime
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
import warnings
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
from make_bundle_armN import (build_all as build_all_armN, JOB_N, ALPHAS, aid,  # noqa: E402
                              STEPS as STEPS_N, SHOTS as SHOTS_N, QASM_SHA256 as QASM_SHA256_N,
                              QASM_SHA256_QISKIT as QASM_SHA256_QISKIT_N, PREREG_TABLE_T3)
import paper_protocol as PP  # noqa: E402

SESSION = "session.json"
JOB_1B = list(PP.JOB_P)
JOBS = {"witness": JOB_W, "physics": JOB_P, "armN": JOB_N, "round1b": JOB_1B}
QASM_SHA256_1B, QASM_SHA256_QISKIT_1B = dict(PP.QASM_SHA256), PP.QASM_SHA256_QISKIT
STEPS_1B, FLIP_1B, THETA_1B, SHOTS_1B = tuple(PP.STEPS), tuple(PP.FLIP), tuple(PP.THETA_PAPER_L6), dict(PP.SHOTS)
# PREREGISTRATION.md, "Pass criteria (round 1)": boundary sites x=5,8 and interior x=6,7
PREREG_SITES = (5, 6, 7, 8)
PREREG_T_PASS = 3.0          # t <= 3 carries a pass/fail verdict; t = 4, 5 are report-only
PREREG_Z = 3.0               # "within 3 sigma"
PREREG_READOUT = 0.05        # witness: "per-link readout error < 5%"
FAR_SITES = (0, 1, 2, 3, 10, 11)   # >= 2 sites from the string boundaries x=5,8
# PREREGISTRATION_armN.md: interior D = mean(D_6, D_7), boundary D = mean(D_5, D_8); verdicts at
# t=3 (and t=2); "boundary D at alpha=1 remains > 0.7"
ARMN_INTERIOR, ARMN_BOUNDARY = (6, 7), (5, 8)
ARMN_BOUNDARY_MIN = 0.7
# Round 1b, the draft preregistration/PREREGISTRATION_round1b.md: one primary statistic, the
# ODR-mitigated string-minus-vacuum profile D_x; PASS if max |D_x - D_exact| over x = 5..8 is at most
# 0.06 at each of t = 1, 2, 3 (n = 2, 4, 6): the paper's largest deviation there, 0.039, plus a margin
# for this job's shot noise, so that a device as accurate as the paper's passes in 93.5% of runs
# at 16000 shots (checks/round1b_check.py). An ODR keep factor below 0.02 gives no value (a site
# without a value fails); a negative one is below it, since it means a broken reference, not decay.
# Errors: one joint bootstrap of every count of the job.
R1B_SITES = (5, 6, 7, 8)
R1B_GATED_STEPS = (2, 4, 6)
R1B_TOL = 0.06
R1B_KEEP_FLOOR = 0.02
R1B_NBOOT, R1B_BOOT_SEED = 200, 20261104
R1B_DRAFTED = datetime.date(2026, 11, 10)          # an adoption cannot be dated before the draft
R1B_SOFTWARE = "qiskit 2.6.1, qiskit-ibm-runtime 0.51.0"
_BITS_1B = [int(l in FLIP_1B) for l in range(N)]
ZZ_IDEAL_1B = {"str": np.array([1.0 - 2.0 * (_BITS_1B[x] != _BITS_1B[(x + 1) % N]) for x in range(N)]),
               "vac": np.ones(N)}      # <Z_x Z_x+1> of the reference circuits' ideal outputs, X_S|0> and |0>

_STATE = {"workdir": REPO / "hardware_run", "bundle": REPO / "bundle", "bundle_armN": REPO / "bundle_armN",
          "bundle_round1b": REPO / "candidates" / "round1b" / "bundle",
          "prereg_round1b": REPO / "preregistration" / "PREREGISTRATION_round1b.md",
          "prereg_repo": REPO,              # the git repository the pre-registration must be committed in
          "hardware_run": REPO / "hardware_run",   # where analyze-round1b looks for other round-1b jobs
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
    """Write session.json through a temporary file of its own and a rename, so a write is never half
    done and two writers never share a temporary file."""
    import tempfile
    f = _p(SESSION)
    fd, tmp = tempfile.mkstemp(dir=f.parent, prefix=f.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as out:
            out.write(json.dumps(s, indent=1, default=str))
        os.replace(tmp, f)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _recorded(s, tag):
    """The record session.json holds for a job: job_<tag> once it was sent, or job_<tag>_pending for a
    real submission that started but was never recorded as sent (it may have reached IBM)."""
    return s.get(f"job_{tag}") or s.get(f"job_{tag}_pending")


def _local_time(utc):
    """A _utc() time as this computer's local time, for messages; '?' if it cannot be read."""
    try:
        return (datetime.datetime.strptime(utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
                .astimezone().strftime("%Y-%m-%d %H:%M %Z"))
    except (TypeError, ValueError):
        return "?"


def _pending_message(tag, pending):
    t = pending.get("started_utc")
    return (f"REFUSED: the {tag} job's submission ({len(pending.get('names') or [])} circuits on "
            f"{pending.get('backend')}) started at {t} UTC ({_local_time(t)} on this computer) and was never "
            "recorded as sent, so it may have reached IBM. Look for a job of that time in your account's job "
            f"list on quantum.cloud.ibm.com. If there is one, do not submit again: run resolve-pending --job {tag} "
            f"--id <that job's id>, then fetch --job {tag}. If there is none, run resolve-pending --job {tag} "
            "--none, and submit again.")


def _shots_of(name, tag=None):
    """The shots a circuit is sent with in job tag: round 1b's from paper_protocol.SHOTS, Arm N's
    SHOTS_N, otherwise 2000 for the register walk and 8000 for everything else."""
    if tag == "round1b":
        return SHOTS_1B["cal" if name.startswith("cal") else "physics"]
    if name in JOB_N:
        return SHOTS_N
    if name.startswith(("all_", "walk_")):
        return SHOTS["witness"]
    return SHOTS["cal" if name.startswith("cal") else "physics"]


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
        scored.append((worst_ro >= max_readout, ge + 0.5 * re, ge, re, list(cyc), worst_ro))
    scored.sort(key=lambda r: (r[0], r[1]))
    n_bad = sum(1 for r in scored if r[0])
    # each entry: (score, mean 2Q error, mean readout error, ring, worst readout error on the ring)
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
    physics and Arm N 12 + 16n and 72 + 96n; mirrors twice that; scram_n10 like n = 10;
    round 1b (P_*, physics and reference alike) 20 + 16n and 120 + 96n, U_dag adding 8 and 48;
    witness/cal 0."""
    if name.startswith(("all_", "walk_", "cal_")):
        return 0, 0
    n = int(name.rsplit("_n", 1)[1])
    if name.startswith("P_"):
        return 20 + 16 * n, 120 + 96 * n
    d, c = 12 + 16 * n, 72 + 96 * n
    return (2 * d, 2 * c) if "_mirror_" in name else (d, c)


def job_circuits(tag):
    """name -> QuantumCircuit for one job. The Arm N circuits must export (OpenQASM 3) to the bytes
    of the bundle_armN as received, the circuits PREREGISTRATION_armN.md was written for; the
    round-1b circuits to the bytes pinned in paper_protocol.py, those its pre-registration covers."""
    if tag == "round1b":
        from qiskit.qasm3 import dumps as qasm3_dumps
        circs = PP.build_all(THETA_1B)
        bad = [nm for nm in JOB_1B
               if hashlib.sha256(qasm3_dumps(circs[nm]).encode()).hexdigest() != QASM_SHA256_1B.get(nm)]
        if bad:
            import qiskit
            if qiskit.__version__ != QASM_SHA256_QISKIT_1B:
                raise SystemExit(f"REFUSED: the round 1b circuits are pinned by the OpenQASM 3 bytes of qiskit "
                                 f"{QASM_SHA256_QISKIT_1B}'s exporter, and this is qiskit {qiskit.__version__}: run it "
                                 "from .venv (env/requirements.lock.txt). Nothing was transpiled or submitted")
            raise SystemExit(f"REFUSED: {len(bad)} round 1b circuits ({', '.join(bad[:3])}...) differ from their pins in "
                             "code/paper_protocol.py (QASM_SHA256); the pre-registration does not cover them")
        return circs
    if tag != "armN":
        return build_all()
    from qiskit.qasm3 import dumps as qasm3_dumps
    circs = build_all_armN()
    bad = [nm for nm in JOB_N
           if hashlib.sha256(qasm3_dumps(circs[nm]).encode()).hexdigest() != QASM_SHA256_N.get(nm)]
    if bad:
        import qiskit
        if qiskit.__version__ != QASM_SHA256_QISKIT_N:
            raise SystemExit(f"REFUSED: the Arm N circuits are pinned by the OpenQASM 3 bytes of qiskit "
                             f"{QASM_SHA256_QISKIT_N}'s exporter, and this is qiskit {qiskit.__version__}: run it "
                             "from .venv (env/requirements.lock.txt). Nothing was transpiled or submitted")
        raise SystemExit(f"REFUSED: {len(bad)} Arm N circuits ({', '.join(bad[:3])}...) differ from the "
                         "bundle_armN as received; the pre-registration does not cover them")
    return circs


def transpiled_job(names, ring, backend, circs=None):
    from qiskit import transpile
    check_ring(ring, backend)
    circs = build_all() if circs is None else circs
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


# ------------------------------------------------- round-1b pre-registration

def prereg_1b_parameters():
    """The lines the parameter block of PREREGISTRATION_round1b.md must hold, as this runner implements
    them; backend is read from the file instead (the device it names)."""
    return {
        "circuits_sha256": PP.circuits_sha256(QASM_SHA256_1B),
        "theta": " ".join(str(x) for x in THETA_1B),
        "steps": " ".join(map(str, STEPS_1B)),
        "shots_physics": str(SHOTS_1B["physics"]),
        "shots_cal": str(SHOTS_1B["cal"]),
        "readout": "cal_0 cal_1 of the round 1b job, tensored pair inversion",
        "mitigation": f"odr per site on Z_x Z_x+1, same-depth reference circuits, no value where keep < {R1B_KEEP_FLOOR}",
        "gate": (f"max |D_odr - D_exact| over x = {' '.join(map(str, R1B_SITES))} <= {R1B_TOL} "
                 f"at n = {' '.join(map(str, R1B_GATED_STEPS))}"),
        "bootstrap": f"joint, {R1B_NBOOT} replicates, seed {R1B_BOOT_SEED}",
        "software": R1B_SOFTWARE,
    }


def _installed_software():
    """The installed versions, in R1B_SOFTWARE's form."""
    import qiskit
    import qiskit_ibm_runtime
    return f"qiskit {qiskit.__version__}, qiskit-ibm-runtime {qiskit_ibm_runtime.__version__}"


def _git_env():
    """The environment for the runner's git calls: no GIT_* variable (a GIT_DIR, GIT_WORK_TREE or
    GIT_INDEX_FILE would point git elsewhere) and no replace objects (git replace could make an
    uncommitted text look committed)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    return env


def _git_state(path, repo, data):
    """(commit, clean, problem) for the file at path, whose bytes are data (read once by the caller): it
    must be a regular file, tracked in the git repository at repo, and byte-identical to its version in
    HEAD; commit is the last commit on HEAD that touched it. Only plumbing commands are used, run from
    the top level of the repository, so that neither the environment nor a porcelain setting
    (log.showSignature, status.showUntrackedFiles, assume-unchanged or skip-worktree bits) changes the
    answer. problem says why the file does not count as committed, or is None."""
    f = Path(path)
    if f.is_symlink():
        return None, False, "it is a symbolic link; it must be a regular file"
    f = f.resolve()
    env = _git_env()

    def git(where, *args):
        return subprocess.run(["git", "-C", str(where), *args], capture_output=True, timeout=60, env=env)
    try:
        top = git(f.parent, "rev-parse", "--show-toplevel")
        if top.returncode:
            why = (top.stderr.decode(errors="replace").strip().splitlines() or ["no reason given"])[0]
            return None, False, f"git cannot read a repository holding it ({why})"
        top_dir = Path(top.stdout.decode().strip()).resolve()
        want = Path(repo).resolve()
        if top_dir != want:
            return None, False, f"it is in the git repository at {top_dir}, not in this project's ({want})"
        rel = f.relative_to(top_dir).as_posix()
        tracked = git(top_dir, "ls-files", "--error-unmatch", "--", rel).returncode == 0
        last = git(top_dir, "rev-list", "-1", "HEAD", "--", rel)
        blob = git(top_dir, "cat-file", "blob", f"HEAD:{rel}")
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        return None, False, f"git could not be run ({type(e).__name__})"
    commit = last.stdout.decode().strip() if last.returncode == 0 else ""
    if commit and not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", commit):
        return None, False, f"git returned {commit[:60]!r} for its last commit, not a commit id"
    if not tracked:
        return (None, False, f"it is not tracked by git (it was removed from git in commit {commit[:12]})" if commit
                else "it has never been committed")
    if blob.returncode or not commit:
        return None, False, "it is staged but not committed"
    if blob.stdout != data:
        return commit, False, f"it differs from its version in HEAD (last committed in {commit[:12]})"
    return commit, True, None


def _today_dates():
    """Today's date on this computer and in UTC: an adoption may be dated with either."""
    return datetime.date.today(), datetime.datetime.now(datetime.timezone.utc).date()


def read_prereg_1b():
    """What the round-1b pre-registration file says: its status (line 3, after the title and an empty
    line), its parameter block (compared with prereg_1b_parameters()), the backend it names, and its
    git state. sha256 is that of the file's bytes."""
    f = Path(_STATE["prereg_round1b"])
    try:
        rel = str(f.absolute().relative_to(REPO.absolute()))
    except ValueError:
        rel = str(f)
    info = dict(path=rel, exists=f.exists(), sha256=None, status="missing", adopted_date=None, adopted_by=None,
                backend=None, params=None, problems=[], status_problem=None, git_problem=None, commit=None,
                clean=False)
    if not f.exists():
        info["problems"].append(f"{rel} does not exist")
        return info
    data = f.read_bytes()
    info["sha256"] = hashlib.sha256(data).hexdigest()
    if data.startswith(b"\xef\xbb\xbf"):
        info["status"] = "unreadable"
        info["problems"].append("it starts with a byte-order mark: save it as UTF-8 without one")
        return info
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        info["status"] = "unreadable"
        info["problems"].append("it is not UTF-8 text")
        return info
    if "\r" in text:
        info["problems"].append("it has carriage returns (CRLF line endings): save it with LF line endings")
    lines = text.split("\n")
    st = lines[2].rstrip(" ") if len(lines) > 2 else ""
    m = re.fullmatch(r"Status: ADOPTED (\d{4}-\d{2}-\d{2}) by ([^<>\s][^<>]*[^<>\s]|[^<>\s])", st)
    local_day, utc_day = _today_dates()
    if len(lines) < 3 or not lines[0].startswith("# ") or lines[1] != "":
        info["status"] = "unreadable"
        info["status_problem"] = "its status line must be line 3, after a '# ' title line and an empty line"
    elif m:
        try:
            day = datetime.date.fromisoformat(m.group(1))
        except ValueError:
            day = None
        if day is None or not R1B_DRAFTED <= day <= max(local_day, utc_day):
            info["status"] = "unreadable"
            info["status_problem"] = (f"its adoption date {m.group(1)} is not a date from {R1B_DRAFTED} (the "
                                      f"draft) to today ({local_day} on this computer, {utc_day} in UTC)")
        else:
            info.update(status="ADOPTED", adopted_date=m.group(1), adopted_by=m.group(2))
    elif st == "Status: DRAFT":
        info["status"] = "DRAFT"
    else:
        info["status"] = "unreadable"
    if info["status"] != "ADOPTED" and not info["status_problem"]:
        info["status_problem"] = (f"its status line reads {st!r}" + (
            "; adopting it means replacing it with 'Status: ADOPTED <YYYY-MM-DD> by <name>', with a real "
            "date and name; the name may not contain < or >" if info["status"] != "DRAFT" else ""))
    if info["status_problem"]:
        info["problems"].append(info["status_problem"])
    if "<!--" in "\n".join(lines[:30]):
        info["problems"].append("its first 30 lines hold an HTML comment ('<!--'), which could hide or show a status "
                                "line other than the one the runner reads")
    # any other line near the top that reads as a status, whatever its markup: tags, then every leading
    # non-letter (emphasis, bullets, numbers, table bars, quotes, non-breaking spaces) are removed first
    others = [i + 1 for i, ln in enumerate(lines[:30])
              if i != 2 and re.sub(r"^[\W\d_]+", "", re.sub(r"<[^>]*>", "", ln)).lower().startswith("status")]
    if others:
        info["problems"].append(f"line {others[0]} also reads as a status line; only line 3 may")
    blocks = re.findall(r"^```round1b-parameters\n(.*?)^```$", text, flags=re.M | re.S)
    if len(blocks) != 1:
        info["problems"].append(f"it has {len(blocks)} round1b-parameters blocks, not one")
        return info
    got, dup = {}, []
    for ln in blocks[0].split("\n"):
        if not ln.strip():
            continue
        k, sep, v = ln.partition(": ")
        if not sep:
            info["problems"].append(f"parameter line {ln!r} is not 'key: value'")
            continue
        if k in got:
            dup.append(k)
        got[k] = v.rstrip()
    info["params"] = got
    want = prereg_1b_parameters()
    for k in dup:
        info["problems"].append(f"parameter {k} is given twice")
    for k in sorted(set(got) - set(want) - {"backend"}):
        info["problems"].append(f"parameter {k} is not one this runner knows")
    for k, v in want.items():
        if got.get(k) != v:
            info["problems"].append(f"parameter {k}: the file says {got.get(k)!r}, this runner implements {v!r}")
    info["backend"] = got.get("backend")
    if not info["backend"]:
        info["problems"].append("it names no backend")
    info["commit"], info["clean"], info["git_problem"] = _git_state(f, _STATE["prereg_repo"], data)
    if info["git_problem"]:
        info["problems"].append(info["git_problem"])
    return info


def _r1b_code_files():
    """What turns round-1b counts into a verdict: every module under code/ (the runner, paper_protocol.py,
    measurement_manifest.py, make_bundle.py, ...), the exact reference and the paper's tables."""
    files = {f"code/{f.name}": f for f in sorted(HERE.glob("*.py"))}
    files["reference"] = Path(_STATE["bundle_round1b"]) / "reference.json"
    files["paper_tables"] = REPO / "reference_paper" / "ciavarella2025_appendixB_tables.json"
    return files


def r1b_code_hashes():
    """sha256 of each of _r1b_code_files() (None if missing). A job record keeps them, and analyze-round1b
    compares them."""
    return {k: (_sha256(f) if f.exists() else None) for k, f in _r1b_code_files().items()}


def r1b_code_state(files=None, repo=None):
    """Before a real round-1b submission: each of the files (default _r1b_code_files()) must be committed in
    the repository repo (default this project's) and unchanged since, so that the commit the job records
    holds the code that sends and analyses it. Returns the problems, an empty list if there are none."""
    problems = []
    for k, f in (_r1b_code_files() if files is None else files).items():
        if not Path(f).exists():
            problems.append(f"{k} does not exist")
            continue
        _c, _clean, why = _git_state(f, REPO if repo is None else repo, Path(f).read_bytes())
        if why:
            problems.append(f"{k}: {why}")
    return problems


def _repo_commit():
    """HEAD of this project's git repository, or None (informative: where to find the submission's code)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        r = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", "-q", "HEAD"], capture_output=True,
                           text=True, timeout=60, env=env)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", r.stdout.strip()) else None


def _prereg_1b_record(info):
    """The part of read_prereg_1b() that a job record and results_round1b.json keep."""
    return {k: info[k] for k in ("path", "sha256", "status", "adopted_date", "adopted_by", "backend", "commit",
                                 "clean")}


def _r1b_folder_problem():
    """Why this --workdir may not hold a real round-1b job, or None: it must be hardware_run/ or a folder
    below it, where analyze-round1b looks for earlier round-1b jobs."""
    hw, wd = Path(_STATE["hardware_run"]).resolve(), Path(_STATE["workdir"]).resolve()
    if wd == hw or hw in wd.parents:
        return None
    return (f"a real round 1b job goes in a folder below {hw}, where analyze-round1b looks for earlier round-1b "
            f"jobs; this --workdir is {wd}")


def prereg_1b_problems(backend_name, names, shots_map):
    """(info, problems): everything that stops a real round-1b submission to backend_name of the job
    (names, shots_map) from this --workdir at the pre-registration gate. The pre-registration must be
    adopted, committed with no change since, carry this runner's parameters and circuits hash, and name
    this backend. The job must be its job (the circuits of JOB_1B, with the shots its block gives), the
    software the one it fixes, the exact reference this repository's, the code committed, and the folder
    hardware_run/ or one below it."""
    info = read_prereg_1b()
    problems = list(info["problems"])
    if info["backend"] and info["backend"] != backend_name:
        problems.append(f"it names backend {info['backend']}, and this job would go to {backend_name}")
    pr = info["params"] or {}
    try:
        want = {nm: int(pr["shots_cal" if nm.startswith("cal") else "shots_physics"]) for nm in JOB_1B}
    except (KeyError, ValueError):
        want = None
    if list(names) != JOB_1B or (want is not None and dict(shots_map) != want):
        problems.append(f"the job about to be sent ({len(names)} circuits, {sum(shots_map.values())} shots) is not "
                        "the one its parameter block describes")
    if _installed_software() != R1B_SOFTWARE:
        problems.append(f"this is {_installed_software()}, and it fixes {R1B_SOFTWARE} (run from .venv)")
    if Path(_STATE["bundle_round1b"]).resolve() != (REPO / "candidates" / "round1b" / "bundle").resolve():
        problems.append(f"--bundle-round1b names {_STATE['bundle_round1b']}; a real submission uses this repository's "
                        "candidates/round1b/bundle, whose reference the pre-registration names")
    folder = _r1b_folder_problem()
    if folder:
        problems.append(folder)
    code = r1b_code_state()
    if code:
        problems.append("the code is not all committed (" + "; ".join(code[:4]) + (f"; {len(code) - 4} more" if
                        len(code) > 4 else "") + "): commit every change, so that the job's commit holds its code")
    return info, problems


def require_prereg_1b(backend_name, names, shots_map):
    """Before a real round-1b submission: prereg_1b_problems() must find nothing. Returns the record of the
    pre-registration that the job record keeps."""
    info, problems = prereg_1b_problems(backend_name, names, shots_map)
    if problems:
        raise SystemExit(f"REFUSED: the round 1b pre-registration ({info['path']}) does not allow a real submission: "
                         + "; ".join(problems) + ". Nothing was transpiled or submitted. The checklist "
                         "candidates/round1b/bundle/README_RUN.md, step 0, says how to adopt it; a rehearsal "
                         "(--synthetic or --fake) does not need it")
    return _prereg_1b_record(info)


def check_round1b(backend_name):
    """check-round1b: the pre-registration gate of a real round-1b submission to backend_name from this
    --workdir, run on its own, before any QPU time is used. Submits nothing and contacts nothing; the
    witness job, validate and the submission guard (instance, plan, typed yes) still come after it, and
    export-isa --job round1b runs the gate again once rings has chosen the session's backend."""
    info0 = read_prereg_1b()
    pr = info0.get("params") or {}
    try:
        shots = {nm: int(pr["shots_cal" if nm.startswith("cal") else "shots_physics"]) for nm in JOB_1B}
    except (KeyError, ValueError):
        shots = {nm: _shots_of(nm, "round1b") for nm in JOB_1B}
    info, problems = prereg_1b_problems(backend_name, JOB_1B, shots)
    print(f"check-round1b: {info['path']}, status {info['status']}"
          + (f" {info['adopted_date']} by {info['adopted_by']}" if info["status"] == "ADOPTED" else "")
          + (f", commit {info['commit'][:12]}" if info["commit"] else "") + f"; backend {backend_name}; "
          f"--workdir {Path(_STATE['workdir']).resolve()}")
    for pb in problems:
        print(f"  - {pb}")
    if problems:
        raise SystemExit(f"NOT READY: {len(problems)} problem{'s' if len(problems) > 1 else ''} above would stop a real "
                         f"round-1b submission to {backend_name}. Nothing was submitted")
    print(f"READY: a real round-1b submission to {backend_name} would pass the pre-registration gate. The witness "
          "job, validate and the submission guard come next. Nothing was submitted")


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


def _confirm_submission(tag, names, shots_map, backend, ring, tqs, note=None):
    """Real hardware only. Refuses unless all of these hold:
      * a CRN is pinned in session.json (save-account or --instance);
      * the service's active instance is that CRN, and so is the backend's own instance, which is
        where qiskit-ibm-runtime 0.51 sends the job;
      * the instance's plan reads as the Open Plan. A plan that cannot be read (qiskit-ibm-runtime
        0.51 lists it as "unknown") is refused unless --allow-unverified-plan; a plan that is not
        Open is refused unless --allow-paid-plan.
    Then it shows what is about to be spent (and note, if given) and waits for 'yes' typed at a
    terminal; piped input is refused. There is no flag that skips the prompt."""
    pinned = load_session().get("instance")
    total = sum(shots_map[nm] for nm in names)
    d2 = max(tq.depth(lambda i: i.operation.num_qubits == 2) for tq in tqs)
    print(f"\nabout to submit the {tag} job: {len(names)} circuits, {total} shots, "
          f"max 2Q depth {d2}\n  backend  {backend.name}\n  ring     {ring}\n"
          f"  pinned   {pinned}")
    if note:
        print(note)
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
    tqs = transpiled_job(names, ring, backend, job_circuits(tag))
    if s.get(f"job_{tag}"):
        print(f"{tag}: already submitted as job {s[f'job_{tag}'].get('id')}; isa_qasm_{tag}/ is left as it is")
        return ring, tqs
    if s.get(f"job_{tag}_pending"):
        print(f"{tag}: a submission started at {s[f'job_{tag}_pending'].get('started_utc')} UTC may have reached "
              "IBM: look for it in your account's job list before running these circuits by hand. "
              f"isa_qasm_{tag}/ is left as it is")
        return ring, tqs
    isa = _p(f"isa_qasm_{tag}")
    isa.mkdir(exist_ok=True)
    for tq, nm in zip(tqs, names):
        (isa / f"{nm}.qasm").write_text(qasm3_dumps(tq))
    return ring, tqs


def submit(names, shots_map, backend, tag):
    s = load_session()
    done = s.get(f"job_{tag}")
    if done:
        raise SystemExit(f"REFUSED: session.json already records a {tag} job ({done.get('id')}), and "
                         f"isa_qasm_{tag}/ holds its circuits. A new attempt goes in a new --workdir, so "
                         f"that the evidence of this one is kept.")
    if s.get(f"job_{tag}_pending"):
        raise SystemExit(_pending_message(tag, s[f"job_{tag}_pending"]))
    meta = {}
    if tag == "round1b":     # a real job needs the adopted pre-registration; a rehearsal records its state
        if _STATE["fake"]:
            if list(names) != JOB_1B or dict(shots_map) != {nm: _shots_of(nm, "round1b") for nm in JOB_1B}:
                raise SystemExit("REFUSED: this is not the round 1b job (its 26 circuits with their shots)")
            meta["preregistration"] = _prereg_1b_record(read_prereg_1b())
        else:                # the gate, which includes the folder: hardware_run/ or one below it
            meta["preregistration"] = require_prereg_1b(backend.name, names, shots_map)
        meta["code"] = dict(r1b_code_hashes(), repo_commit=_repo_commit())
        meta["ring_chosen_by"] = load_session().get("ring_chosen_by")
        if meta["code"]["reference"] is None:
            raise SystemExit(f"REFUSED: there is no {Path(_STATE['bundle_round1b']) / 'reference.json'}, which the "
                             "round 1b analysis needs; nothing was transpiled or submitted")
    ring, tqs = export_isa(names, backend, tag)      # kept before anything can fail or prompt
    if not _STATE["fake"]:
        pr = meta.get("preregistration")
        _confirm_submission(tag, names, shots_map, backend, ring, tqs, pr and (
            f"  pre-registration {pr['path']}: {pr['status']} {pr['adopted_date']} by {pr['adopted_by']}, "
            f"commit {(pr['commit'] or '?')[:12]}"))
    isa = {nm: _sha256(_p(f"isa_qasm_{tag}") / f"{nm}.qasm") for nm in names}
    if not _STATE["fake"]:
        if tag == "round1b" and _prereg_1b_record(read_prereg_1b()) != meta["preregistration"]:
            raise SystemExit("REFUSED: the round 1b pre-registration changed while this command waited for yes; "
                             "nothing was sent")
        s = load_session()             # read last, so that the check and the marker are as close as they can be
        if _recorded(s, tag):          # another command sent or started this job while the prompt waited
            raise SystemExit(f"REFUSED: another command recorded or started a {tag} job in this --workdir while "
                             "this one waited for yes; nothing was sent")
        # From here the job may reach IBM even if this run is interrupted: mark it before sending, so that
        # a second submission is refused until someone has looked (a local --fake job is not marked)
        s[f"job_{tag}_pending"] = dict(started_utc=_utc(), names=names, backend=backend.name, ring=ring,
                                       instance=getattr(backend, "_instance", None),
                                       shots={nm: shots_map[nm] for nm in names}, isa_sha256=isa, **meta)
        save_session(s)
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
    if not _STATE["fake"]:  # the id first: if anything below fails, it is on the screen
        print(f"sent: {tag} job id {job.job_id()} at {sent} UTC")
    if _STATE["fake"]:      # a local job runs here, and is recorded only once its counts are written
        _write_counts(tag, job.result(), names)
    rec = dict(id=job.job_id(), names=names, backend=backend.name, ring=ring,
               instance=getattr(backend, "_instance", None),
               submitted_utc=sent, local_fake=bool(_STATE["fake"]), shots={nm: shots_map[nm] for nm in names},
               isa_sha256=isa, **meta)
    if _STATE["fake"]:
        rec["local_seconds"] = round(time.time() - t0, 1)
    s = load_session()
    key = f"job_{tag}"
    if s.get(key) and s[key].get("id") != rec["id"]:        # never replace the record of another job
        key = f"job_{tag}_also_{rec['id']}"
        print(f"WARNING: session.json already records another {tag} job; this one is kept as {key}")
    s[key] = rec
    s.pop(f"job_{tag}_pending", None)
    save_session(s)
    print(f"submitted {tag}: job_id={job.job_id()}  ({len(names)} circuits)")


ENDED_WITHOUT_RESULTS = ("ERROR", "CANCELLED", "FAILED")   # how a job that ended without results reads


def fetch(tag):
    s = load_session()
    info = s.get(f"job_{tag}")
    if info is None:
        if s.get(f"job_{tag}_pending"):
            raise SystemExit(_pending_message(tag, s[f"job_{tag}_pending"]))
        raise SystemExit(f"REFUSED: session.json in this --workdir records no {tag} job")
    if info.get("local_fake"):
        if not _p(f"{tag}_counts.json").exists():
            raise SystemExit(f"REFUSED: the local fake-backend {tag} job {info.get('id')} wrote no counts, and a "
                             "local job cannot be fetched. Rehearse again in a new --workdir")
        print(f"{tag}: local fake-backend job; counts were written at submission")
        return
    svc = get_service()
    fix_id = (f"; if resolve-pending recorded a wrong id, run resolve-pending --job {tag} --id <the right id>"
              if info.get("recovered_from_pending_utc") else "")
    try:
        job = svc.job(info["id"])
    except Exception as e:  # noqa: BLE001 -- an id IBM does not know (RuntimeJobNotFound), or a dropped connection
        raise SystemExit(f"NOT FETCHED: IBM returned no job {info['id']} ({type(e).__name__}: "
                         f"{' '.join(str(e).split())[:200]}). Nothing was recorded: if the connection dropped, run "
                         f"fetch --job {tag} again{fix_id}")
    try:
        res = job.result()             # waits until the job has run: on the Open Plan, possibly hours
    except Exception as e:             # noqa: BLE001 -- a job that failed or was cancelled, or a wait that broke off
        err = f"{type(e).__name__}: {e}"[:1000]
        try:
            status = str(job.status())
        except Exception as e2:  # noqa: BLE001
            status = f"unreadable ({type(e2).__name__})"
        if not status.rsplit(".", 1)[-1].strip().upper().startswith(ENDED_WITHOUT_RESULTS):
            # a dropped connection or a timeout while the job waits or runs: it has not ended, so record nothing
            raise SystemExit(f"NOT FETCHED: no results reached this command for the {tag} job {info['id']} "
                             f"({err[:300]}), and IBM reads its status as {status}. Only a job that reads ERROR or "
                             f"CANCELLED has ended without results. Nothing was recorded: run fetch --job {tag} again. "
                             f"Start a new attempt only after fetch --job {tag} has recorded this job as ended without "
                             "results (it does so once IBM reads it as failed or cancelled)"
                             + ("; until then analyze-round1b counts it as an earlier round-1b job" if tag == "round1b"
                                else ""))
        extra = dict(error=err, status=status, fetched_utc=_utc())     # it ended without results: keep what is known
        try:
            extra["reason"] = job.error_message()    # qiskit-ibm-runtime 0.51: IBM's reason, read with the status
        except Exception as e2:  # noqa: BLE001
            extra["reason"] = f"unavailable: {type(e2).__name__}"
        for k in ("metrics", "usage"):
            try:
                extra[k] = getattr(job, k)()
            except Exception as e2:  # noqa: BLE001
                extra[k] = f"unavailable: {type(e2).__name__}"
        s = load_session()
        s[f"job_{tag}"].update(extra)
        save_session(s)
        if tag == "witness":
            then = ""
        elif tag == "round1b":         # rings must rank the rings again: a ring chosen with --ring is a deviation
            then = (f", which first needs rings --backend {info.get('backend')} without --ring, then submit-witness, "
                    "fetch --job witness and validate")
        else:
            then = (f", which first needs rings --backend {info.get('backend')} --ring "
                    f"{','.join(map(str, info.get('ring') or []))}, then submit-witness, fetch --job witness and validate")
        why = extra["reason"]
        if not (isinstance(why, str) and why.strip() and not why.startswith("unavailable")):
            why = extra["error"]       # a cancelled job has no reason: the exception says what is known
        raise SystemExit(f"REFUSED: the {tag} job {info['id']} ended without results (IBM reads it as {status}: "
                         f"{' '.join(why.split())[:300]}). Its record is kept in session.json. A new attempt goes in a "
                         f"new --workdir below hardware_run/{then}")
    names = info["names"]
    want = info.get("shots") or {}
    shots = [getattr(getattr(getattr(r, "data", None), "c", None), "num_shots", None) for r in res]
    if len(shots) != len(names) or any(not isinstance(n, int) or n < want.get(nm, _shots_of(nm, tag))
                                       for n, nm in zip(shots, names)):
        raise SystemExit(f"REFUSED: job {info['id']} returned {len(shots)} results with shots {sorted(set(shots), key=str)}, "
                         f"and the {tag} record names {len(names)} circuits: it is not this {tag} job. Nothing was "
                         f"written{fix_id}")
    _write_counts(tag, res, names)
    extra = {}
    for k in ("metrics", "usage"):
        try:
            extra[k] = getattr(job, k)()
        except Exception as e:  # record, never fail the fetch over bookkeeping
            extra[k] = f"unavailable: {type(e).__name__}"
    s = load_session()                 # read again: another command may have recorded a job meanwhile
    s[f"job_{tag}"].update(extra, fetched_utc=_utc())
    save_session(s)
    if extra.get("usage") == 0:
        print(f"usage reads 0: IBM may not have finished counting it. Run fetch --job {tag} again "
              "in a few minutes before comparing it with the estimate.")


def resolve_pending(job_tag, job_id, none):
    """After an interrupted real submission: record the job that IBM's job list shows (job_id), or drop the
    marker when the list shows none. fetch then checks that the job's results fit the record. An id that
    resolve-pending recorded and that fetch never fetched (or recorded as ended) can be corrected with
    another --id; the ids it replaces are kept in the record (replaced_ids)."""
    if job_tag is None or (job_id is None) == (not none):
        raise SystemExit("resolve-pending needs --job and exactly one of --id JOB_ID or --none")
    if job_id is not None and (not job_id.strip() or job_id != job_id.strip() or any(c.isspace() for c in job_id)):
        raise SystemExit(f"REFUSED: {job_id!r} is not a job id; copy the id from your account's job list")
    s = load_session()
    p = s.get(f"job_{job_tag}_pending")
    rec = s.get(f"job_{job_tag}") or {}
    unfetched = bool(rec.get("recovered_from_pending_utc") and not (rec.get("fetched_utc") or rec.get("error")))
    if p is None and unfetched and job_id is not None and job_id != rec.get("id"):
        # an id that resolve-pending recorded and fetch never fetched: correct it, keeping the id it replaces
        p = {k: v for k, v in rec.items() if k not in ("id", "local_fake", "recovered_from_pending_utc")}
        p["replaced_ids"] = [*(rec.get("replaced_ids") or []), rec.get("id")]
        s.pop(f"job_{job_tag}")
    hint = (f"; it records job {rec.get('id')}, which resolve-pending recorded and fetch has not fetched: run fetch "
            f"--job {job_tag}, or resolve-pending --job {job_tag} --id <the right id> if that id is wrong"
            if unfetched else "")
    if p is None:
        raise SystemExit(f"REFUSED: session.json in this --workdir has no pending {job_tag} submission{hint}")
    if s.get(f"job_{job_tag}"):
        raise SystemExit(f"REFUSED: session.json already records a {job_tag} job ({s[f'job_{job_tag}'].get('id')})")
    if job_id is not None:
        s[f"job_{job_tag}"] = dict(p, id=job_id, local_fake=False, recovered_from_pending_utc=_utc())
        msg = (f"{job_tag}: job {job_id} recorded from the pending submission"
               + (f", in place of {', '.join(map(str, p['replaced_ids']))}" if p.get("replaced_ids") else "")
               + f"; now run fetch --job {job_tag}")
    else:
        msg = f"{job_tag}: pending marker removed; this --workdir may submit the {job_tag} job again"
    s.pop(f"job_{job_tag}_pending", None)
    save_session(s)
    print(msg)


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

def synthesize(names, seed=99, e_read=0.02, dep_per_depth=0.002, circs=None, tag=None):
    """Fake counts: exact statevector sampling + uniform depolarizing mix
    growing with 2Q depth + independent readout flips."""
    from qiskit.quantum_info import Statevector
    rng = np.random.default_rng(seed)
    circs = build_all() if circs is None else circs
    out = {}
    for nm in names:
        qc = circs[nm]
        nom = qc.remove_final_measurements(inplace=False)
        d2 = qc.depth(lambda i: i.operation.num_qubits == 2)
        p = np.abs(Statevector.from_int(0, 2 ** N).evolve(nom).data) ** 2
        mix = 1.0 - np.exp(-dep_per_depth * d2)
        p = (1 - mix) * p + mix / len(p)
        draws = rng.multinomial(_shots_of(nm, tag), p)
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
    used = [t for t in ("physics", "armN", "round1b") if _recorded(s, t)]
    if used and _p("manifest_verified.json").exists():
        raise SystemExit(f"REFUSED: the {' and the '.join(used)} job{'s were' if len(used) > 1 else ' was'} "
                         "submitted on this manifest_verified.json, so validate does not rewrite it; "
                         "witness_report.json holds the witness verdict")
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


def _profiler(man, e0, e1, seed=7):
    """profile(counts, nboot=200) -> (mean, std, boots): the readout-corrected <C_x> of every site,
    bootstrapped by multinomial resampling of the counts with the readout calibration (e0, e1) held
    fixed. One generator per profiler, used by its calls in order, as in the runner as received."""
    rng = np.random.default_rng(seed)

    def profile(counts, nboot=200):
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

    return profile


def _profile_with(arr, weights, e0v, e1v):
    """Readout-corrected <C_x> of every site from decoded outcomes arr (one row per outcome, one
    column per link) with weights, for per-link error vectors e0v = P(1|0) and e1v = P(0|1)."""
    out = np.zeros(N)
    tot = max(1.0, weights.sum())
    for x in range(N):
        a, b = x, (x + 1) % N
        p4 = np.array([weights[(arr[:, a] == i) & (arr[:, b] == j)].sum()
                       for i, j in ((0, 0), (0, 1), (1, 0), (1, 1))]) / tot
        q = _pair_correct(p4, (e0v[a], e1v[a]), (e0v[b], e1v[b]))
        out[x] = q[1] + q[2]
    return out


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

    profile = _profiler(man, e0, e1)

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
            reps[i] = _profile_with(As, rs, e0v, e1v) - _profile_with(Av, rv, e0v, e1v)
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
        cm = _profile_with(np.array(list(d.keys())), np.array(list(d.values()), float), e0v, e1v)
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


def _job_started(job):
    """When a job started running, as a POSIX time, from the metrics() that fetch records; None if not there."""
    m = job.get("metrics")
    t = (m.get("timestamps") or {}).get("running") if isinstance(m, dict) else None
    if not t:
        return None
    try:
        return datetime.datetime.fromisoformat(str(t).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _chi2_sf_3(x):
    """P(chi-squared with 3 degrees of freedom > x), in closed form (five alphas, two fit parameters)."""
    return math.erfc(math.sqrt(x / 2.0)) + math.sqrt(2.0 * x / math.pi) * math.exp(-x / 2.0)


def analyze_armN(synthetic=False):
    """Round 2 (Arm N). The str - vac profiles are readout-corrected with the witness job's cal_0 and
    cal_1 and bootstrapped as in round 1 (200 resamples, calibration fixed), as
    PREREGISTRATION_armN.md asks, and the bootstrap generator is used in armN.py's order, so these
    numbers are armN.py's on the same counts. ODR-lite is never applied (armN.py applied it whenever
    a physics_counts.json was in the folder).

    results_armN.json holds the pass rule evaluated as written ("the alpha=1 interior is consistent
    with 0"); armN.py's own rule and numbers without its ODR-lite (it tests alpha=1 against the reference,
    at t=3 only; in a folder that also holds physics_counts.json, as round 1's --workdir does once its
    physics job is fetched, armN.py as received would apply ODR-lite and could print another verdict);
    the selectivity ratio, signed, and its inverse with a bootstrap interval; and the statistics of the
    draft PREREGISTRATION_armN_AMENDMENT_1.md. A second, joint bootstrap (str, vac and calibration counts
    resampled together, interior and boundary averaged inside each replicate, so the D6/D7 and D5/D8
    correlations are kept) gives the draft amendment's errors and the selectivity intervals."""
    if not _p("manifest_verified.json").exists():
        raise SystemExit("REFUSED: no verified manifest in this --workdir; run validate first (R2)")
    man = MeasurementManifest.from_json(_p("manifest_verified.json").read_text())
    if not man.verified:
        raise SystemExit("manifest not verified -- run validate first (R2)")
    s = load_session()
    w, j = s.get("job_witness"), s.get("job_armN")
    if w is not None and j is not None and (w.get("ring"), w.get("backend")) != (j.get("ring"), j.get("backend")):
        raise SystemExit(f"REFUSED: the Arm N job ran on ring {j.get('ring')} on {j.get('backend')}, the witness "
                         f"job on ring {w.get('ring')} on {w.get('backend')}: its readout calibration does not apply")
    wc = json.loads(_p("witness_counts.json").read_text())
    nc = json.loads(_p("armN_counts.json").read_text())
    ref_path = Path(_STATE["bundle_armN"]) / "reference_armN.json"
    ref = json.loads(ref_path.read_text())
    links = man.links
    m0 = link_marginals(wc["cal_0"], man)          # P(read 1 | prep 0)
    m1 = link_marginals(wc["cal_1"], man)          # 1 - P(read 1 | prep 1)
    e0 = {l: m0[l] for l in links}
    e1 = {l: 1.0 - m1[l] for l in links}
    profile = _profiler(man, e0, e1)
    (i6, i7), (b5, b8) = ARMN_INTERIOR, ARMN_BOUNDARY
    keys = [aid(al) for al in ALPHAS]
    ts = {n: f"t={n * DT:.1f}" for n in STEPS_N}

    per = {k: {} for k in keys}
    for n in STEPS_N:                    # armN.py's order: t, then alpha, string before vacuum
        for k in keys:
            ms, ss, _ = profile(nc[f"{k}_str_n{n}"])
            mv, sv, _ = profile(nc[f"{k}_vac_n{n}"])
            sub = ms - mv
            err = np.sqrt(ss ** 2 + sv ** 2)
            ex = ref[k][str(n)]
            exact = np.array(ex["subtracted"])
            iv, ie = float(np.mean([sub[i6], sub[i7]])), float(np.sqrt(err[i6] ** 2 + err[i7] ** 2) / 2)
            bv, be = float(np.mean([sub[b5], sub[b8]])), float(np.sqrt(err[b5] ** 2 + err[b8] ** 2) / 2)
            per[k][ts[n]] = dict(
                subtracted=sub.tolist(), err=err.tolist(), exact=exact.tolist(),
                z=((sub - exact) / np.maximum(err, 1e-9)).tolist(),
                interior=iv, interior_err=ie, exact_interior=ex["interior"],
                interior_z=(iv - ex["interior"]) / max(ie, 1e-6),
                boundary=bv, boundary_err=be, exact_boundary=ex["boundary"],
                boundary_z=(bv - ex["boundary"]) / max(be, 1e-6))

    # joint bootstrap (own generator, so the numbers above are untouched)
    rng_j = np.random.default_rng(8)

    def arrays(counts):
        d = decode_counts(counts, man)
        return np.array(list(d.keys())), np.array(list(d.values()), float)

    (A0, w0), (A1, w1) = arrays(wc["cal_0"]), arrays(wc["cal_1"])
    circ = {nm: arrays(nc[nm]) for nm in JOB_N}
    nboot = 200
    reps = {(k, n): np.empty((nboot, 2)) for n in STEPS_N for k in keys}   # columns: interior, boundary
    for i in range(nboot):
        r0 = rng_j.multinomial(int(w0.sum()), w0 / w0.sum())
        r1 = rng_j.multinomial(int(w1.sum()), w1 / w1.sum())
        e0v = (A0 * r0[:, None]).sum(0) / r0.sum()
        e1v = 1.0 - (A1 * r1[:, None]).sum(0) / r1.sum()
        for (k, n), r in reps.items():
            (As, ws), (Av, wv) = circ[f"{k}_str_n{n}"], circ[f"{k}_vac_n{n}"]
            rs = rng_j.multinomial(int(ws.sum()), ws / ws.sum()).astype(float)
            rv = rng_j.multinomial(int(wv.sum()), wv / wv.sum()).astype(float)
            sub = _profile_with(As, rs, e0v, e1v) - _profile_with(Av, rv, e0v, e1v)
            r[i] = (sub[i6] + sub[i7]) / 2, (sub[b5] + sub[b8]) / 2
    for (k, n), r in reps.items():
        q = per[k][ts[n]]
        q["interior_err_joint"], q["boundary_err_joint"] = float(r[:, 0].std()), float(r[:, 1].std())

    def col(n, field):
        return np.array([per[k][ts[n]][field] for k in keys])

    def monotone(n, errfield):
        v, e = col(n, "interior"), col(n, errfield)
        return bool(np.all(np.diff(v) <= e[1:] + e[:-1]))

    # ---------------- PREREGISTRATION_armN.md, "Pass criteria" and "Primary test", as written
    n3, n2 = STEPS_N[-1], STEPS_N[-2]           # t = 3 and t = 2
    a1 = per[aid(1.0)][ts[n3]]

    def as_written(errfield):
        null_z = a1["interior"] / max(a1[errfield], 1e-9)
        rows = dict(
            monotone_t3=monotone(n3, errfield), monotone_t2=monotone(n2, errfield),
            alpha1_interior_t3=round(a1["interior"], 5), alpha1_interior_z_from_0=round(null_z, 2),
            alpha1_interior_consistent_with_0=bool(abs(null_z) < PREREG_Z),
            alpha1_boundary_t3=round(a1["boundary"], 5),
            alpha1_boundary_gt_0p7=bool(a1["boundary"] > ARMN_BOUNDARY_MIN))
        rows["overall"] = ("PASS" if (rows["monotone_t3"] and rows["monotone_t2"]
                                      and rows["alpha1_interior_consistent_with_0"]
                                      and rows["alpha1_boundary_gt_0p7"]) else "PARTIAL/AMBIGUOUS")
        rows["primary_test_1_each_point_within_3sigma"] = {
            ts[n]: bool(np.all(np.abs(col(n, "interior") - col(n, "exact_interior"))
                               <= PREREG_Z * col(n, errfield))) for n in (n2, n3)}
        rows["max_abs_interior_z"] = {ts[n]: round(float(np.max(np.abs(
            (col(n, "interior") - col(n, "exact_interior")) / np.maximum(col(n, errfield), 1e-9)))), 2)
            for n in STEPS_N}
        return rows

    pre = dict(criteria="PREREGISTRATION_armN.md, 'Pass criteria', as written",
               readings=["monotonicity at t=3 and at t=2 ('at t=3 (and t=2)', Primary test 1)",
                         "the alpha=1 criteria at t=3, where the pre-registration states its table",
                         "Primary test 1's 'each point within 3 sigma of its own exact reference' is reported "
                         "(primary_test_1_each_point_within_3sigma), not gated: the 'Pass criteria' that define "
                         "PASS do not contain it"],
               reference="reference_armN.json (the circuits' exact, Trotterized values); the text's own "
                         "table is continuous-time, see table_vs_reference",
               monotone_rule="'monotone decreasing within errors': no step in alpha rises by more than the "
                             "sum of its two errors (armN.py's reading), at t=3 and at t=2",
               errors="round-1 bootstrap per site, calibration fixed; interior and boundary errors "
                      "combined as independent sites (armN.py)",
               verdict=as_written("interior_err"),
               verdict_with_joint_errors=as_written("interior_err_joint"))

    # ---------------- armN.py's own rule, on the same numbers, without its ODR-lite
    ints, errs = col(n3, "interior"), col(n3, "interior_err")
    mono_s = bool(np.all(np.diff(ints) <= errs[1:] + errs[:-1]))
    null_ref = bool(abs(ints[-1] - ref[aid(1.0)][str(n3)]["interior"]) < 3 * max(errs[-1], 1e-6))
    bnd1 = per[aid(1.0)][ts[n3]]["boundary"]
    int_drop = float(ints[0] - ints[-1])
    bnd_drop = float(per[aid(0.0)][ts[n3]]["boundary"] - bnd1)
    shipped = dict(monotone=mono_s, null_consistent_ref=null_ref, boundary_pinned=bool(bnd1 > 0.7),
                   interior_drop=int_drop, boundary_drop=bnd_drop,
                   selectivity_ratio=int_drop / max(abs(bnd_drop), 1e-6),
                   overall="PASS" if (mono_s and null_ref and bnd1 > 0.7) else "PARTIAL/INVESTIGATE",
                   note="armN.py tests the alpha=1 interior against the reference (not 0), at t=3 only, "
                        "and divides by |boundary drop|. It also applies ODR-lite whenever physics_counts.json "
                        "is in its folder, as in round 1's --workdir once the physics job is fetched; that is "
                        "left out here, so in such a folder armN.py as received may print another verdict")

    # ---------------- selectivity, signed. The pre-registered ratio (interior drop)/(boundary drop) has a
    # pole where the boundary drop is near 0, and its inverse where the interior drop is: each interval is
    # given only when its denominator is at least 2 sigma from 0 (amendment C3; a 95% interval is then
    # unbounded or nearly so). The raw 16th and 84th percentiles of the forward ratio are kept as well
    sel = {}
    for n in STEPS_N:
        r0, r1 = reps[(aid(0.0), n)], reps[(aid(1.0), n)]
        q0, q1 = per[aid(0.0)][ts[n]], per[aid(1.0)][ts[n]]
        d_int, d_bnd = q0["interior"] - q1["interior"], q0["boundary"] - q1["boundary"]
        rd_int, rd_bnd = r0[:, 0] - r1[:, 0], r0[:, 1] - r1[:, 1]
        rr = rd_int / np.where(rd_bnd == 0, np.nan, rd_bnd)
        ri = rd_bnd / np.where(rd_int == 0, np.nan, rd_int)
        z_bnd = d_bnd / max(float(rd_bnd.std()), 1e-12)
        z_int = d_int / max(float(rd_int.std()), 1e-12)
        fwd = [float(np.nanpercentile(rr, 16)), float(np.nanpercentile(rr, 84))]
        x_int = q0["exact_interior"] - q1["exact_interior"]
        x_bnd = q0["exact_boundary"] - q1["exact_boundary"]
        sel[ts[n]] = dict(
            interior_drop=d_int, boundary_drop=d_bnd, boundary_drop_over_err=z_bnd, interior_drop_over_err=z_int,
            ratio=d_int / d_bnd if d_bnd else None,
            ratio_68pct=fwd if abs(z_bnd) >= 2 else None, ratio_percentiles_16_84=fwd,
            inverse_ratio=d_bnd / d_int if d_int else None,
            inverse_ratio_68pct=([float(np.nanpercentile(ri, 16)), float(np.nanpercentile(ri, 84))]
                                 if abs(z_int) >= 2 else None),
            exact_ratio=x_int / x_bnd, exact_inverse_ratio=x_bnd / x_int)
    sel["note"] = ("damping that does not depend on alpha and acts alike on the string and vacuum circuits "
                   "leaves the ratio unchanged if it is global, and rescales it by (c6+c7)/(c5+c8) if it "
                   "varies by site: noise of that kind cannot create the ratio, so it does not separate "
                   "physics from noise. The exact ratio is negative because the boundary rises with alpha. "
                   "ratio_68pct is null when the boundary drop is within 2 sigma of 0, and inverse_ratio_68pct "
                   "(of (boundary drop)/(interior drop)) when the interior drop is (amendment C3; a 95% interval "
                   "is then unbounded or nearly so); ratio_percentiles_16_84 are the forward ratio's percentiles "
                   "whatever the boundary drop")

    # ---------------- draft amendment 1 (not pre-registered unless Joey adopts it before data)
    fits = {}
    for n in STEPS_N:
        y, x = col(n, "interior"), col(n, "exact_interior")
        Cm = np.cov(np.stack([reps[(k, n)][:, 0] for k in keys]), bias=True)
        if np.linalg.cond(Cm) > 1e12:
            Cm = np.diag(np.diag(Cm) + 1e-18)
        Ci = np.linalg.inv(Cm)
        X = np.stack([x, np.ones_like(x)], axis=1)
        F = X.T @ Ci @ X
        beta = np.linalg.solve(F, X.T @ Ci @ y)
        cov_b = np.linalg.inv(F)
        res = y - X @ beta
        chi2 = float(res @ Ci @ res)
        fits[ts[n]] = dict(c=float(beta[0]), c_err=float(np.sqrt(cov_b[0, 0])),
                           b=float(beta[1]), b_err=float(np.sqrt(cov_b[1, 1])),
                           c_over_err=float(beta[0] / np.sqrt(cov_b[0, 0])), chi2=chi2, dof=len(y) - 2,
                           p_value=_chi2_sf_3(chi2),
                           max_abs_dev_interior=float(np.max(np.abs(y - x))),
                           max_abs_dev_boundary=float(np.max(np.abs(col(n, "boundary") - col(n, "exact_boundary")))))
    gated = [fits[ts[n]] for n in (n2, n3)]
    amend = dict(
        status="DRAFT: applies only if adopted before any Arm N data exist (PREREGISTRATION_armN_AMENDMENT_1.md)",
        model="interior_measured(alpha) = c * interior_exact(alpha) + b at fixed t, generalized least squares "
              "with the joint bootstrap's covariance over the five alphas",
        rule="at t=2 and t=3: c > 5 c_err and p >= 0.01",
        fits=fits,
        verdict="PASS" if all(f["c_over_err"] > 5 and f["p_value"] >= 0.01 for f in gated) else "FAIL")

    # how old the readout calibration is: from the jobs' start times (metrics() recorded by fetch) when both
    # are there; the submission times differ from them by each job's queue wait
    wit, armj = s.get("job_witness") or {}, s.get("job_armN") or {}
    gap = None
    if wit.get("submitted_utc") and armj.get("submitted_utc"):
        fmt = "%Y-%m-%dT%H:%M:%SZ"
        gap = (calendar.timegm(time.strptime(armj["submitted_utc"], fmt))
               - calendar.timegm(time.strptime(wit["submitted_utc"], fmt))) / 3600.0
    t_w, t_n = _job_started(wit), _job_started(armj)
    age = (t_n - t_w) / 3600.0 if t_w is not None and t_n is not None else None
    ratio_i = [per[k][t]["interior_err_joint"] / per[k][t]["interior_err"] for k in keys for t in per[k]]
    ratio_b = [per[k][t]["boundary_err_joint"] / per[k][t]["boundary_err"] for k in keys for t in per[k]]
    results = dict(
        per_alpha=per, preregistered=pre, armN_py_rule_without_odr_lite=shipped, selectivity=sel,
        draft_amendment_1=amend,
        joint_over_preregistered_errors=dict(interior=[min(ratio_i), max(ratio_i)],
                                             boundary=[min(ratio_b), max(ratio_b)]),
        table_vs_reference={k: dict(prereg_table=PREREG_TABLE_T3[k],
                                    reference=ref[k][str(n3)]["interior"],
                                    table_minus_reference=PREREG_TABLE_T3[k] - ref[k][str(n3)]["interior"])
                            for k in keys},
        calibration_age_hours=age, submission_gap_hours=gap,
        provenance=dict(
            analyzed_utc=_utc(), synthetic=bool(synthetic), fake_backend=_STATE["fake"],
            odr_lite="never applied",
            inputs_sha256={nm: _sha256(_p(nm)) for nm in
                           ("witness_counts.json", "armN_counts.json", "manifest_verified.json")},
            reference_sha256=_sha256(ref_path), runner_sha256=_sha256(__file__)))
    _p("results_armN.json").write_text(json.dumps(results, indent=1))

    print("\n=== Arm N analysis (round 2) ===")
    print(" interior = mean(D_6, D_7), boundary = mean(D_5, D_8), string minus vacuum, readout-corrected;"
          " errors: round-1 bootstrap [joint bootstrap]")
    for n in STEPS_N:
        print(f" --- {ts[n]} ---   alpha   interior                 exact    boundary                 exact")
        for al, k in zip(ALPHAS, keys):
            q = per[k][ts[n]]
            print(f"                  {al:4.2f}  {q['interior']:+.3f} +-{q['interior_err']:.3f} [{q['interior_err_joint']:.3f}]"
                  f"  {q['exact_interior']:+.3f}   {q['boundary']:+.3f} +-{q['boundary_err']:.3f}"
                  f" [{q['boundary_err_joint']:.3f}]  {q['exact_boundary']:+.3f}")
    v = pre["verdict"]
    print(f" PREREGISTERED (as written, t=3): monotone {'yes' if v['monotone_t3'] else 'no'} "
          f"(t=2: {'yes' if v['monotone_t2'] else 'no'}); alpha=1 interior {v['alpha1_interior_t3']:+.4f}, "
          f"{v['alpha1_interior_z_from_0']:+.1f} sigma from 0 -> consistent with 0: "
          f"{'yes' if v['alpha1_interior_consistent_with_0'] else 'no'}; boundary at alpha=1 "
          f"{v['alpha1_boundary_t3']:.3f} > 0.7: {'yes' if v['alpha1_boundary_gt_0p7'] else 'no'} -> {v['overall']}")
    print(f" armN.py's rule (alpha=1 against the reference, t=3 only), without its ODR-lite: {shipped['overall']}")
    st = sel[ts[n3]]
    fwd = "undefined" if st["ratio"] is None else f"{st['ratio']:+.1f}"
    fwd_ci = ("no interval: the boundary drop is within 2 sigma of 0" if st["ratio_68pct"] is None else
              f"68%: {st['ratio_68pct'][0]:+.1f} to {st['ratio_68pct'][1]:+.1f}")
    inv = "undefined" if st["inverse_ratio"] is None else f"{st['inverse_ratio']:+.4f}"
    inv_ci = ("no interval: the interior drop is within 2 sigma of 0" if st["inverse_ratio_68pct"] is None else
              f"68%: {st['inverse_ratio_68pct'][0]:+.4f} to {st['inverse_ratio_68pct'][1]:+.4f}")
    print(f" selectivity {ts[n3]}: (interior drop)/(boundary drop) {fwd} ({fwd_ci}), exact {st['exact_ratio']:+.1f}; "
          f"inverse {inv} ({inv_ci}), exact {st['exact_inverse_ratio']:+.4f}; not a test of noise against physics")
    print(" draft amendment 1 (not pre-registered): " + "; ".join(
        f"{t} c={f['c']:.3f}+-{f['c_err']:.3f} b={f['b']:+.3f} chi2={f['chi2']:.1f}/{f['dof']} p={f['p_value']:.3f}"
        for t, f in fits.items()) + f" -> {amend['verdict']}")
    if age is not None:
        print(f" readout calibration (witness job) started {age:.1f} h before the Arm N job")
    elif gap is not None:
        print(f" witness job submitted {gap:.1f} h before the Arm N job; fetch both jobs to record when each ran")
    print(f"wrote {_p('results_armN.json')}")


# ------------------------------------------------------- round-1b analysis

def r1b_readout(data, w):
    """Per-link readout errors e0 = P(1|0) and e1 = P(0|1) from the job's cal_0 and cal_1, with
    weights w (the counts, or a bootstrap replicate of them)."""
    (A0, _), (A1, _) = data["cal_0"], data["cal_1"]
    w0, w1 = w["cal_0"], w["cal_1"]
    return (A0 * w0[:, None]).sum(0) / w0.sum(), 1.0 - (A1 * w1[:, None]).sum(0) / w1.sum()


def r1b_estimates(data, w, e0v, e1v):
    """Round-1b point estimates. data[name] = (decoded outcomes, counts); w[name] the weights to use.
    For each n: C_x of the four circuits, readout-corrected (tensored pair inversion); the keep
    factors (1 - eta_x) = <Z_x Z_x+1>_reference / <Z_x Z_x+1>_reference,ideal of the string and vacuum
    circuits, the reference readout-corrected like the rest; <Z_x Z_x+1> = 1 - 2 C_x divided by its keep
    factor (no value where keep < R1B_KEEP_FLOOR, negative keep factors included); and
    D_x = C_x(string) - C_x(vacuum), raw and after ODR."""
    out = {}
    for n in STEPS_1B:
        C = {k: _profile_with(data[f"P_{k}_n{n}"][0], w[f"P_{k}_n{n}"], e0v, e1v)
             for k in ("str", "vac", "ref_str", "ref_vac")}
        phys, keep = {}, {}
        for k in ("str", "vac"):
            keep[k] = (1.0 - 2.0 * C[f"ref_{k}"]) / ZZ_IDEAL_1B[k]
            kept = np.where(keep[k] < R1B_KEEP_FLOOR, np.nan, keep[k])
            phys[k] = (1.0 - (1.0 - 2.0 * C[k]) / kept) / 2.0
        out[n] = dict(raw=C["str"] - C["vac"], odr=phys["str"] - phys["vac"], keep_str=keep["str"],
                      keep_vac=keep["vac"])
    return out


def r1b_bootstrap(data, nboot=R1B_NBOOT, seed=R1B_BOOT_SEED):
    """The joint bootstrap: each replicate resamples every circuit's counts (multinomially), cal_0 and
    cal_1 first, then for each n the string, vacuum and their reference circuits, and recomputes the
    readout correction and every estimate from them."""
    rng = np.random.default_rng(seed)
    order = ["cal_0", "cal_1"] + [f"P_{k}_n{n}" for n in STEPS_1B for k in ("str", "vac", "ref_str", "ref_vac")]
    reps = []
    for _ in range(nboot):
        wb = {nm: rng.multinomial(int(data[nm][1].sum()), data[nm][1] / data[nm][1].sum()).astype(float)
              for nm in order}
        reps.append(r1b_estimates(data, wb, *r1b_readout(data, wb)))
    return reps


def _finite(v):
    """A float for JSON: None where there is no value (NaN or infinite)."""
    v = float(v)
    return v if math.isfinite(v) else None


def r1b_rule(odr, exact):
    """The draft pre-registration's rule at one time: max |D_odr - D_exact| over x = 5..8, a site
    without a value counting as an infinite deviation; within tolerance if at most R1B_TOL (with 1e-12
    of slack for floating-point rounding, so that a deviation of R1B_TOL itself is within)."""
    dev = np.abs(np.asarray(odr, float) - np.asarray(exact, float))[list(R1B_SITES)]
    worst = float(np.max(np.where(np.isnan(dev), np.inf, dev)))
    return worst, bool(worst <= R1B_TOL + 1e-12)


def _r1b_sent_utc(rec):
    """When a round-1b job was sent: its submitted_utc or, for a job that resolve-pending recorded or a
    pending marker, the time the marker was written, just before sending ("" if neither is recorded)."""
    return str(rec.get("submitted_utc") or rec.get("started_utc") or "")


def _r1b_folder_name(path, root):
    """path as the records name it: relative to the folder that holds hardware_run/."""
    try:
        return str(Path(path).relative_to(Path(root).parent))
    except ValueError:
        return str(path)


def _r1b_earlier_jobs(job):
    """The other round-1b jobs recorded under hardware_run/ (in it or any folder below it, sent under any
    pre-registration or none) that were sent before this one and are not recorded as ended without
    results: their results were fetched, or they were never fetched, or a submission's marker still waits
    for resolve-pending. Only the first round-1b job sent can count, so each makes this one a deviation. A
    job whose time is not recorded counts as earlier, and so does a session.json that cannot be read or a
    folder that cannot be listed. Each: id, folder, sent_utc, state."""
    if not job:
        return []
    mine, out = _r1b_sent_utc(job), []
    root = Path(_STATE["hardware_run"])
    found, unlisted = [], []
    for d, _dirs, files in os.walk(root, onerror=unlisted.append):
        if SESSION in files:
            found.append(Path(d) / SESSION)
    for e in unlisted:
        where = Path(getattr(e, "filename", None) or root)
        if isinstance(e, FileNotFoundError) and where == root:
            continue                   # no hardware_run/ at all: no earlier job
        out.append(dict(id=None, folder=_r1b_folder_name(where, root), sent_utc=None,
                        state=f"this folder cannot be listed ({type(e).__name__}): check it by hand"))
    for f in sorted(found):
        try:
            s = json.loads(f.read_text())
        except (OSError, ValueError) as e:     # it may record an earlier job: count it, as an unknown time is
            out.append(dict(id=None, folder=_r1b_folder_name(f.parent, root), sent_utc=None,
                            state=f"its session.json cannot be read ({type(e).__name__}): check it by hand"))
            continue
        for key, rec in (s.items() if isinstance(s, dict) else ()):
            if not (isinstance(rec, dict) and (key in ("job_round1b", "job_round1b_pending")
                                               or key.startswith("job_round1b_also_"))):
                continue
            if rec.get("error") or (rec.get("id") is not None and rec.get("id") == job.get("id")):
                continue
            t = _r1b_sent_utc(rec)
            if t and mine and t >= mine:
                continue
            state = ("its submission may have reached IBM: run resolve-pending there" if key == "job_round1b_pending"
                     else "its results were fetched" if rec.get("fetched_utc") else "not fetched")
            out.append(dict(id=rec.get("id"), folder=_r1b_folder_name(f.parent, root), sent_utc=t or None,
                            state=state))
    return sorted(out, key=lambda r: str(r["sent_utc"] or ""))


def analyze_round1b(synthetic=False):
    """Round 1b, as the draft preregistration/PREREGISTRATION_round1b.md states it: readout correction from
    the round-1b job's own cal_0 and cal_1, ODR per site from the same-depth reference circuits, errors
    from one joint bootstrap of every count of the job, and one rule on the ODR values. The raw values,
    the 3-sigma readings, the meson number, the reflection asymmetry and t = 4..6 are reported, not gated.
    The verdict is labelled pre-registered only if the job record shows the pre-registration adopted
    at submission, the file, the runner's parameters and the analysis code (r1b_code_hashes) are
    unchanged since, the ring is the one rings ranked first, and no other round-1b job sent earlier is
    left that is not recorded as ended without results (_r1b_earlier_jobs); a rehearsal is labelled
    as one, and its results do not depend on what hardware_run/ holds."""
    if not _p("manifest_verified.json").exists():
        raise SystemExit("REFUSED: no verified manifest in this --workdir; run validate first (R2)")
    man = MeasurementManifest.from_json(_p("manifest_verified.json").read_text())
    if not man.verified:
        raise SystemExit("manifest not verified -- run validate first (R2)")
    s = load_session()
    w, j = s.get("job_witness"), s.get("job_round1b")
    if w is not None and j is not None and (w.get("ring"), w.get("backend")) != (j.get("ring"), j.get("backend")):
        raise SystemExit(f"REFUSED: the round 1b job ran on ring {j.get('ring')} on {j.get('backend')}, the witness "
                         f"job on ring {w.get('ring')} on {w.get('backend')}: its verified bit order does not apply")
    ref_path = Path(_STATE["bundle_round1b"]) / "reference.json"
    ref = json.loads(ref_path.read_text())
    meta = ref.get("meta", {})
    if (len(meta.get("theta") or []) != 2 or max(abs(a - b) for a, b in zip(meta["theta"], THETA_1B)) > 1e-12
            or tuple(meta.get("steps") or ()) != STEPS_1B or tuple(meta.get("flip") or ()) != FLIP_1B):
        raise SystemExit(f"REFUSED: {ref_path} is not the reference of the pinned round 1b circuits (theta "
                         f"{meta.get('theta')}, steps {meta.get('steps')}, flip {meta.get('flip')})")
    rc = json.loads(_p("round1b_counts.json").read_text())
    missing = [nm for nm in JOB_1B if nm not in rc]
    if missing:
        raise SystemExit(f"REFUSED: round1b_counts.json has no counts for {', '.join(missing[:3])}...")

    def arrays(counts):
        d = decode_counts(counts, man)
        return np.array(list(d.keys())), np.array(list(d.values()), float)

    data = {nm: arrays(rc[nm]) for nm in JOB_1B}
    nominal = {nm: data[nm][1] for nm in JOB_1B}
    e0v, e1v = r1b_readout(data, nominal)
    est = r1b_estimates(data, nominal, e0v, e1v)
    reps = r1b_bootstrap(data)
    tab = json.loads((REPO / "reference_paper" / "ciavarella2025_appendixB_tables.json").read_text())["twelve_sites"]
    sites = list(R1B_SITES)

    def err(n, field):
        """The bootstrap error, and in how many replicates there was no value (NaN), per site."""
        a = np.array([r[n][field] for r in reps])
        with warnings.catch_warnings():            # a site with no value in any replicate: nanstd warns
            warnings.simplefilter("ignore", RuntimeWarning)
            sd = np.nanstd(a, axis=0)
        return sd, np.isnan(a).sum(axis=0)

    def meson(v):
        return float(np.sum(v) / 2.0)

    by_time, gated = {}, {}
    for n in STEPS_1B:
        t = f"t={n * DT:.1f}"
        e = est[n]
        exact = np.array(ref["arm_P"][str(n)]["subtracted"])
        (so, so_nan), (sr, _) = err(n, "odr"), err(n, "raw")
        zo = (e["odr"] - exact) / np.maximum(so, 1e-9)
        zr = (e["raw"] - exact) / np.maximum(sr, 1e-9)
        worst, ok = r1b_rule(e["odr"], exact)
        raw_worst = float(np.max(np.abs(e["raw"] - exact)[sites]))
        mes = np.array([meson(r[n]["odr"]) for r in reps])
        mes_point = meson(e["odr"])
        mes_raw = np.array([meson(r[n]["raw"]) for r in reps])
        asym = np.array([r[n]["odr"][6] - r[n]["odr"][7] for r in reps])
        mirror = (e["odr"] + e["odr"][[(N + 1 - x) % N for x in range(N)]]) / 2     # x and 13 - x averaged
        mirror_worst, mirror_ok = r1b_rule(mirror, exact)
        asym_b = np.array([r[n]["odr"][5] - r[n]["odr"][8] for r in reps])

        def sd_or_none(point, a):
            if np.isnan(point) or np.isnan(a).all():
                return None
            return _finite(np.nanstd(a))
        prow = tab[f"{n * DT:.1f}"]
        paper_dev = np.array([r["ibm"] - r["classical"] for r in prow])
        zabs = np.abs(zo[sites])
        by_time[t] = dict(
            steps=n, gated=n in R1B_GATED_STEPS, exact=exact.tolist(),
            odr=[_finite(x) for x in e["odr"]],
            odr_err=[None if np.isnan(v) else _finite(x) for v, x in zip(e["odr"], so)],
            odr_replicates_without_value=[int(x) for x in so_nan],
            raw=e["raw"].tolist(), raw_err=sr.tolist(),
            keep_string=e["keep_str"].tolist(), keep_vacuum=e["keep_vac"].tolist(),
            odr_max_abs_dev_sites_5to8=_finite(worst), within_tolerance=ok,
            odr_sites_without_value=[x for x in sites if np.isnan(e["odr"][x])],
            odr_max_abs_z_sites_5to8=_finite(np.max(np.where(np.isnan(zabs), np.inf, zabs))),
            raw_max_abs_dev_sites_5to8=raw_worst, raw_max_abs_z_sites_5to8=float(np.max(np.abs(zr[sites]))),
            meson_number=dict(exact=meson(exact), odr=_finite(mes_point),
                              odr_err=None if np.isnan(mes_point) or np.isnan(mes).all() else _finite(np.nanstd(mes)),
                              odr_replicates_without_value=int(np.isnan(mes).sum()),
                              raw=meson(e["raw"]), raw_err=float(np.std(mes_raw))),
            reflection_asymmetry=dict(x6_minus_x7=_finite(e["odr"][6] - e["odr"][7]),
                                      x6_minus_x7_err=sd_or_none(e["odr"][6] - e["odr"][7], asym),
                                      x6_minus_x7_replicates_without_value=int(np.isnan(asym).sum()),
                                      x5_minus_x8=_finite(e["odr"][5] - e["odr"][8]),
                                      x5_minus_x8_err=sd_or_none(e["odr"][5] - e["odr"][8], asym_b),
                                      x5_minus_x8_replicates_without_value=int(np.isnan(asym_b).sum()),
                                      note="0 for the exact profile, by the string's reflection symmetry"),
            mirror_averaged=dict(odr_max_abs_dev_sites_5to8=_finite(mirror_worst), within_tolerance=mirror_ok,
                                 note="D_x averaged with D_13-x (5 with 8, 6 with 7), which the exact profile does not "
                                      "change: a stand-in for the paper's layout randomisation on one ring; reported, "
                                      "not gated (DECISIONS.md item 27)"),
            paper_ibm_torino_max_abs_dev_sites_5to8=float(np.max(np.abs(paper_dev[sites]))))
        if n in R1B_GATED_STEPS:
            gated[t] = dict(max_abs_dev_sites_5to8=_finite(worst), within_tolerance=ok,
                            within_3sigma_joint_errors=bool(np.all(zabs <= PREREG_Z)))
    overall = "PASS" if all(g["within_tolerance"] for g in gated.values()) else "FAIL"
    job = j or {}
    at_sub = job.get("preregistration")
    now_info = read_prereg_1b()
    now = _prereg_1b_record(now_info)
    code_now = r1b_code_hashes()
    backend_s = str(s.get("backend") or "")
    rehearsal = (synthetic or _STATE["fake"] or job.get("local_fake") or backend_s == "synthetic"
                 or backend_s.startswith("fake_"))
    changed, deviations = [], []
    earlier = [] if rehearsal else _r1b_earlier_jobs(job)     # a rehearsal's results never depend on hardware_run/
    if at_sub and at_sub.get("status") == "ADOPTED":
        if at_sub.get("sha256") != now.get("sha256"):
            changed.append("the pre-registration file")
        changed += [f"the runner's parameters ({p})" for p in now_info["problems"] if p.startswith("parameter")]
        sub_code = job.get("code") or {}
        changed += [k for k, v in code_now.items() if sub_code.get(k) != v]
        if job.get("ring_chosen_by") != "rings ranking":
            deviations.append(f"the ring was not the one the rings ranking chose "
                              f"({job.get('ring_chosen_by') or 'not recorded'})")
        if earlier:
            e0 = earlier[0]
            deviations.append(f"an earlier round-1b job ({e0['id'] or 'no id recorded'} in {e0['folder']}: {e0['state']}) "
                              "is not recorded as ended without results, and only the first round-1b job sent can count")
    if rehearsal:
        label = "rehearsal: not a pre-registered verdict"
    elif at_sub and at_sub.get("status") == "ADOPTED" and not changed and not deviations:
        label = "pre-registered: adopted when the job was submitted; the file and the code are unchanged since"
    elif at_sub and at_sub.get("status") == "ADOPTED":
        why = ([f"changed since the job was submitted: {', '.join(changed)}"] if changed else []) + deviations
        label = (f"NOT as pre-registered: {'; '.join(why)}. The submission's commit was "
                 f"{(job.get('code') or {}).get('repo_commit') or 'not recorded'}")
    else:
        label = "not pre-registered: no adopted pre-registration is recorded for this job"
    verdict = dict(
        rule=f"max |D_odr - D_exact| over x = 5..8 at most {R1B_TOL} at each of t = 1, 2, 3; a site without a "
             "value fails", by_time=gated, overall=overall, status=label,
        also_reported=dict(within_0p04={t: g["max_abs_dev_sites_5to8"] is not None and g["max_abs_dev_sites_5to8"] <= 0.04 + 1e-12
                                        for t, g in gated.items()},
                           note="the paper's own largest deviation, 0.039, rounded up: the stricter alternative "
                                "(DECISIONS.md item 28), not a verdict"),
        not_gated=("raw values, the 3-sigma readings (joint bootstrap errors), the meson number, the reflection "
                   "asymmetry, and t = 4, 5, 6"))
    paper_rule = {f"t={n * DT:.1f}": by_time[f"t={n * DT:.1f}"]["paper_ibm_torino_max_abs_dev_sites_5to8"] <= R1B_TOL
                  for n in R1B_GATED_STEPS}
    results = dict(
        verdict=verdict, by_time=by_time,
        readout=dict(source="cal_0 and cal_1 of the round 1b job", e0=e0v.tolist(), e1=e1v.tolist()),
        paper_ibm_torino_under_this_rule=dict(by_time=paper_rule, note=(
            "the paper's published ibm_torino values against its own classical column (Tables I-III); the "
            "tolerance was set from them (their largest deviation, 0.039, plus a noise margin), so they pass")),
        preregistration=dict(at_submission=at_sub, now=now, code_at_submission=job.get("code"), code_now=code_now,
                             changed_since_submission=changed, deviations=deviations,
                             ring_chosen_by=job.get("ring_chosen_by"), earlier_round1b_jobs=earlier),
        provenance=dict(
            analyzed_utc=_utc(), synthetic=bool(synthetic), fake_backend=_STATE["fake"],
            job_id=job.get("id"), bootstrap=dict(replicates=R1B_NBOOT, seed=R1B_BOOT_SEED),
            inputs_sha256={nm: _sha256(_p(nm)) for nm in ("round1b_counts.json", "manifest_verified.json",
                                                         "witness_counts.json") if _p(nm).exists()},
            reference_sha256=_sha256(ref_path), runner_sha256=_sha256(__file__),
            paper_protocol_sha256=_sha256(HERE / "paper_protocol.py")))
    _p("results_round1b.json").write_text(json.dumps(results, indent=1))

    print("\n=== round 1b analysis (the paper's protocol) ===")
    print(" D_x = C_x(string) - C_x(vacuum); readout correction from the job's cal_0 and cal_1; ODR per site from "
          "the same-depth reference circuits; errors: joint bootstrap")
    print("   t   max|D_odr - exact| x=5..8 (max|z|)   raw (max|z|)     meson exact / ODR        paper ibm_torino")
    for n in STEPS_1B:
        b = by_time[f"t={n * DT:.1f}"]
        dv = "none" if b["odr_max_abs_dev_sites_5to8"] is None else f"{b['odr_max_abs_dev_sites_5to8']:.3f}"
        zv = "-" if b["odr_max_abs_z_sites_5to8"] is None else f"{b['odr_max_abs_z_sites_5to8']:.1f}"
        mo = b["meson_number"]
        mv = ("none" if mo["odr"] is None else f"{mo['odr']:.3f} +- " +
              ("n/a" if mo["odr_err"] is None else f"{mo['odr_err']:.3f}"))
        print(f"  {n * DT:.1f}  {dv} ({zv}){'  <- gated' if b['gated'] else '          '}      "
              f"{b['raw_max_abs_dev_sites_5to8']:.3f} ({b['raw_max_abs_z_sites_5to8']:.1f})    "
              f"{mo['exact']:.3f} / {mv}    {b['paper_ibm_torino_max_abs_dev_sites_5to8']:.3f}")
    print(f" VERDICT ({verdict['rule']}): {overall}  [{label}]")
    print(f"wrote {_p('results_round1b.json')}")


# -------------------------------------------------------------------- cli

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["save-account", "rings", "export-isa", "submit-witness", "fetch",
                                    "validate", "submit-physics", "analyze", "all",
                                    "submit-armN", "analyze-armN", "all-armN", "resolve-pending",
                                    "submit-round1b", "analyze-round1b", "all-round1b", "check-round1b"])
    ap.add_argument("--backend", default="ibm_marrakesh")
    ap.add_argument("--ring", default=None)
    ap.add_argument("--job", default=None, choices=[None, "witness",
                                                    "physics", "armN", "round1b"])
    ap.add_argument("--id", default=None, help="resolve-pending: the id of the job found in IBM's job list")
    ap.add_argument("--none", action="store_true", help="resolve-pending: IBM's job list shows no such job")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--fake", default=None, metavar="FAKE_BACKEND",
                    help="run locally on a qiskit-ibm-runtime fake backend, e.g. FakeMarrakesh")
    ap.add_argument("--seed", type=int, default=20261104, help="sampling seed for --fake")
    ap.add_argument("--instance", default=None,
                    help="CRN (crn:...) of the Open-plan IBM Cloud instance to pin; never a paid one")
    ap.add_argument("--workdir", default=None, help="state/counts/results folder")
    ap.add_argument("--bundle", default=None, help="bundle folder (reference.json)")
    ap.add_argument("--bundle-armN", default=None, help="Arm N bundle folder (reference_armN.json)")
    ap.add_argument("--bundle-round1b", default=None, help="round-1b bundle folder (reference.json)")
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
    if a.bundle_armN:
        _STATE["bundle_armN"] = Path(a.bundle_armN).resolve()
    if a.bundle_round1b:
        _STATE["bundle_round1b"] = Path(a.bundle_round1b).resolve()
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
        tags = [a.job] if a.job else ["witness", "physics"]
        if "round1b" in tags and not a.fake and not _recorded(load_session(), "round1b"):
            # submit-round1b's gate, with this folder and the backend rings chose, before the witness job uses QPU time
            info, probs = prereg_1b_problems(bname, JOB_1B, {nm: _shots_of(nm, "round1b") for nm in JOB_1B})
            if probs:
                raise SystemExit(f"REFUSED: submit-round1b would refuse this folder's round-1b job ({info['path']}): "
                                 + "; ".join(probs) + ". Nothing was transpiled, and no QPU time has been used")
        be = get_backend(bname)
        for tag in tags:
            export_isa(JOBS[tag], be, tag)
        print(f"ISA circuits in {' and '.join(str(_p('isa_qasm_' + t)) for t in tags)} (nothing submitted)")

    elif a.cmd == "submit-witness":
        if a.synthetic:
            if _recorded(load_session(), "witness"):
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
            raise SystemExit("fetch needs --job witness, --job physics, --job armN or --job round1b")
        fetch(a.job)

    elif a.cmd == "validate":
        do_validate()

    elif a.cmd in ("submit-physics", "submit-armN", "submit-round1b"):
        tag = {"submit-physics": "physics", "submit-armN": "armN", "submit-round1b": "round1b"}[a.cmd]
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
            if _recorded(s, tag):
                raise SystemExit(f"REFUSED: session.json records a {tag} job, and synthetic counts would "
                                 "replace its counts. Rehearse in a new --workdir")
            _p(f"{tag}_counts.json").write_text(json.dumps(synthesize(JOBS[tag], circs=job_circuits(tag), tag=tag)))
            print(f"synthetic {tag}_counts.json written")
        else:
            be = get_backend(load_session()["backend"])
            submit(JOBS[tag], {nm: _shots_of(nm, tag) for nm in JOBS[tag]}, be, tag)

    elif a.cmd == "analyze":
        analyze(synthetic=a.synthetic)

    elif a.cmd == "analyze-armN":
        analyze_armN(synthetic=a.synthetic)

    elif a.cmd == "analyze-round1b":
        analyze_round1b(synthetic=a.synthetic)

    elif a.cmd == "check-round1b":
        if a.synthetic or a.fake:
            raise SystemExit("check-round1b checks a real submission's pre-registration gate; it takes no --synthetic "
                             "or --fake")
        check_round1b(a.backend)

    elif a.cmd == "resolve-pending":
        resolve_pending(a.job, a.id, a.none)

    elif a.cmd in ("all", "all-armN", "all-round1b"):
        if not (a.synthetic or a.fake):
            raise SystemExit(f"'{a.cmd}' is only for offline rehearsal: --synthetic or --fake NAME")
        flags = ["--workdir", str(_STATE["workdir"]), "--bundle", str(_STATE["bundle"]),
                 "--bundle-armN", str(_STATE["bundle_armN"]), "--bundle-round1b", str(_STATE["bundle_round1b"])]
        flags += ["--synthetic"] if a.synthetic else ["--fake", a.fake, "--seed", str(a.seed)]
        job, last = {"all": ("physics", ["submit-physics", "analyze"]),
                     "all-armN": ("Arm N", ["submit-armN", "analyze-armN"]),
                     "all-round1b": ("round 1b", ["submit-round1b", "analyze-round1b"])}[a.cmd]
        steps = (["submit-witness", "validate"] if a.synthetic else
                 ["rings", "submit-witness", "validate"]) + last
        for step in steps:
            print(f"\n--- {step} ({'synthetic' if a.synthetic else a.fake}) ---", flush=True)
            if step == last[0] and not _p("manifest_verified.json").exists():
                raise SystemExit(f"witness failed in rehearsal: {job} not submitted")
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
        for sc, ge, re_, cyc, worst in top:
            print(f"  score={sc:.4f} (2Q err {ge:.4f}, readout {re_:.4f}, worst readout {worst:.4f}"
                  f"{'' if worst < PREREG_READOUT else ' >= ' + str(PREREG_READOUT)}): {cyc}")
        ring = top[0][3]
    s = load_session()
    backend = name if a.fake else a.backend
    w = _recorded(s, "witness")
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
                                     err_readout_worst=float(worst), ring=cyc) for sc, ge, re_, cyc, worst in top]
    if w is None:                   # how this ring was chosen (round 1b's pre-registration: by the ranking)
        s["ring_chosen_by"] = "--ring" if a.ring else "rings ranking"
    s.update(ring=ring, backend=backend)
    save_session(s)
    print(f"ring saved: {ring}")


if __name__ == "__main__":
    main()
