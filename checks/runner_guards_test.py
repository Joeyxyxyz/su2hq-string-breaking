"""runner_guards_test.py -- the refined runner's safety guards, tested offline with stubs.

No network, no IBM account, nothing submitted to IBM. Socket connections, sends and name lookups
are blocked, and the IBM service is a stub that fails loudly if a case reaches it unexpectedly. Each refusal case checks which refusal
fired, so that removing one check cannot hide behind another. The fake-backend cases run small
local jobs on qiskit-aer, in temporary folders that are removed when every case passes.

Usage: python -I checks/runner_guards_test.py <out_json>
"""

import builtins
import contextlib
import io
import json
import shutil
import socket
import subprocess
import sys
import tempfile
import types
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "code"))
import run_on_ibm as R  # noqa: E402


def _no_network(*args, **kwargs):
    raise OSError("network access is blocked in runner_guards_test.py")


socket.socket.connect = socket.socket.connect_ex = _no_network
socket.socket.sendto = socket.socket.sendmsg = _no_network
socket.create_connection = socket.getaddrinfo = _no_network
socket.gethostbyname = socket.gethostbyname_ex = socket.gethostbyaddr = socket.getnameinfo = _no_network


def _no_service():
    raise AssertionError("a case reached the IBM service: the guard test must stay offline")


R.get_service = _no_service


def _no_submit(*args, **kwargs):
    raise AssertionError("a case reached submit(): it should have been refused before")


class Svc:
    """Stub of QiskitRuntimeService: the active instance and the instance listing."""

    def __init__(self, active, plan, pricing, broken=False, listing=None, active_raises=False):
        self.a, self.p, self.pr = active, plan, pricing
        self.broken, self.listing, self.active_raises = broken, listing, active_raises

    def active_instance(self):
        if self.active_raises:
            raise RuntimeError("no active instance")
        return self.a

    def instances(self):
        if self.broken:
            raise RuntimeError("instance listing unavailable")
        if self.listing is not None:
            return self.listing
        return [dict(crn=self.a, plan=self.p, name="stub", pricing_type=self.pr)]


class BE:
    """Stub backend; _instance is the CRN qiskit-ibm-runtime 0.51 sends its jobs to."""
    name = "ibm_stub"

    def __init__(self, instance=None):
        if instance is not None:
            self._instance = instance


class TQ:
    def depth(self, f):
        return 44


class StoppedJob:
    """A local job whose simulation stops before it returns counts."""

    def job_id(self):
        return "local-stopped"

    def result(self):
        raise RuntimeError("the local simulation was stopped")


class StoppedSampler:
    def __init__(self, mode=None):
        self.options = types.SimpleNamespace(dynamical_decoupling=types.SimpleNamespace(),
                                             twirling=types.SimpleNamespace())

    def run(self, pubs):
        return StoppedJob()


class LostSampler(StoppedSampler):
    """A real submission whose request goes out and whose answer never arrives."""

    def run(self, pubs):
        raise ConnectionError("connection lost while submitting")


class SentJob:
    def job_id(self):
        return "ibm-stub-1"


class SentSampler(StoppedSampler):
    """A real submission that goes through: the job id comes back, results come later."""

    def run(self, pubs):
        return SentJob()


class RaceJob:
    """A job whose wait for results lets another command record the Arm N job in the same folder."""

    def __init__(self, wd, names, ring):
        self.wd, self.names, self.ring = wd, names, ring

    def result(self):
        s = json.loads((self.wd / "session.json").read_text())
        s["job_armN"] = dict(id="ibm-n", names=list(R.JOB_N), backend="fake_marrakesh", ring=self.ring)
        (self.wd / "session.json").write_text(json.dumps(s))
        c = types.SimpleNamespace(get_counts=lambda: {"0" * 12: 8000}, num_shots=8000)
        return [types.SimpleNamespace(data=types.SimpleNamespace(c=c)) for _ in self.names]

    def metrics(self):
        return {"timestamps": {"running": "2026-11-05T10:00:00Z"}}

    def usage(self):
        return 7


class RecordingSampler(StoppedSampler):
    """A submission during which another command records a job of the same name in the folder."""

    def run(self, pubs):
        s = R.load_session()
        s["job_witness"] = dict(id="ibm-other", names=list(R.JOB_W), backend="fake_marrakesh", ring=s.get("ring"))
        R.save_session(s)
        return SentJob()


class OtherJob:
    """A finished job with n results of shots each (an id typed for the wrong job)."""

    def __init__(self, n, shots=8000):
        self.n, self.shots = n, shots

    def result(self):
        c = types.SimpleNamespace(get_counts=lambda: {"0" * 12: self.shots}, num_shots=self.shots)
        return [types.SimpleNamespace(data=types.SimpleNamespace(c=c)) for _ in range(self.n)]


class FailedJob:
    """A job IBM ended without results."""

    def result(self):
        raise RuntimeError("job was cancelled")

    def status(self):
        return "CANCELLED"

    def metrics(self):
        return {}

    def usage(self):
        return 0


class BrokenWaitJob:
    """A job whose wait for results breaks off (a dropped connection). IBM reads its status as status;
    None: the status cannot be read either."""

    def __init__(self, status):
        self.st = status

    def result(self):
        raise ConnectionError("the connection dropped while waiting for results")

    def status(self):
        if self.st is None:
            raise ConnectionError("no connection")
        return self.st


class ErrorJob(FailedJob):
    """A job IBM ended with an error: qiskit-ibm-runtime 0.51 reads a failed or timed-out job as ERROR, and
    error_message() gives IBM's reason."""

    def result(self):
        raise RuntimeError("RuntimeJobFailureError: Unable to retrieve job result.")

    def status(self):
        return "ERROR"

    def error_message(self):
        return "Job ibm-w has failed:\nInstance usage limit reached"


class NoJobSvc:
    """A service that returns no job for an id (qiskit-ibm-runtime raises RuntimeJobNotFound)."""

    def job(self, job_id):
        raise LookupError(f"RuntimeJobNotFound: job {job_id} not found")


class QuickJob:
    """A local job that returns made-up counts at once: the --fake path without its simulation."""

    def __init__(self, pubs):
        self.shots = [p[2] for p in pubs]

    def job_id(self):
        return "local-quick"

    def result(self):
        out = []
        for sh in self.shots:
            c = types.SimpleNamespace(get_counts=lambda sh=sh: {"0" * 12: sh}, num_shots=sh)
            out.append(types.SimpleNamespace(data=types.SimpleNamespace(c=c)))
        return out


class QuickSampler(StoppedSampler):
    def run(self, pubs):
        return QuickJob(pubs)


class RaceSvc:
    def __init__(self, job):
        self.j = job

    def job(self, job_id):
        return self.j


class Stdin:
    def __init__(self, tty):
        self.tty = tty

    def isatty(self):
        return self.tty


def guard(pinned, svc, allow_paid=False, allow_unverified=False, typed="yes", tty=True, backend="pinned"):
    """Run the submission guard with stubs: ("submit", "") or ("refused", the refusal message)."""
    R.save_session({"instance": pinned} if pinned else {})
    R.get_service = lambda: svc
    R._STATE["allow_paid"], R._STATE["allow_unverified"] = allow_paid, allow_unverified
    real_input, real_stdin = builtins.input, sys.stdin
    builtins.input = lambda prompt="": typed
    sys.stdin = Stdin(tty)
    try:
        be = BE(pinned) if backend == "pinned" else backend
        R._confirm_submission("witness", ["a"], {"a": 10}, be, list(range(12)), [TQ()])
        return "submit", ""
    except SystemExit as e:
        return "refused", str(e)
    finally:
        builtins.input, sys.stdin = real_input, real_stdin
        R._STATE["allow_paid"] = R._STATE["allow_unverified"] = False
        R.get_service = _no_service


def refusal(fn):
    """The SystemExit message of fn(), or None when it returns. Any other exception comes back as
    its description, so a case that crashes fails instead of stopping the test."""
    try:
        fn()
        return None
    except SystemExit as e:
        return str(e)
    except Exception as e:  # noqa: BLE001
        return f"unexpected {type(e).__name__}: {e}"


def refused_with(fn, text):
    msg = refusal(fn)
    return msg is not None and text in msg


def isa_hashes(folder):
    return {f.stem: R._sha256(f) for f in sorted(Path(folder).glob("*.qasm"))}


PREREG_1B = REPO / "preregistration" / "PREREGISTRATION_round1b.md"
REL_1B = "preregistration/PREREGISTRATION_round1b.md"      # where the file sits in its repository, as here


def git_in(folder, *args):
    """git in folder, without the user's configuration (signing, hooks) or any GIT_* variable."""
    env = {k: v for k, v in __import__("os").environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
    return subprocess.run(["git", "-C", str(folder), "-c", "user.name=guard-test", "-c", "user.email=guard-test@example.invalid",
                           "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                          capture_output=True, text=True, check=True, env=env)


def prereg_text(status="Status: DRAFT", backend="fake_marrakesh"):
    """The round-1b pre-registration with line 3 replaced by status and the block's backend line by backend,
    whatever this repository's copy says there (drafted, adopted or edited)."""
    lines = PREREG_1B.read_text().split("\n")
    lines[2] = status
    text, n = __import__("re").subn(r"(?m)^backend: .*$", f"backend: {backend}", "\n".join(lines), count=1)
    assert n == 1, "the pre-registration has no backend line"
    return text


def prereg_copy(folder, status="Status: DRAFT", backend="fake_marrakesh", edit=None, commit=True, encoding="utf-8",
                init=True):
    """A copy of the round-1b pre-registration at preregistration/PREREGISTRATION_round1b.md of a git repository
    in folder (none if init is False): with this status line and backend, edited by edit(text), written in
    encoding, and committed unless commit is False."""
    text = prereg_text(status, backend)
    if edit:
        text = edit(text)
    f = Path(folder) / REL_1B
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(text.encode(encoding))
    if not init:
        return f
    if not (Path(folder) / ".git").exists():
        git_in(folder, "init", "-q")
    if commit:
        git_in(folder, "add", REL_1B)
        git_in(folder, "commit", "-q", "-m", "pre-registration")
    return f


def main(out):
    # The runner's messages name temporary folders, and argparse prints usage on a refused flag:
    # keep both out of the log, which then holds only the cases and the verdict. A crash of the
    # test itself still reaches stderr.
    real = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
    try:
        cases, temps = run_cases()
    finally:
        sys.stdout, sys.stderr = real
    ok = all(cases.values())
    Path(out).write_text(json.dumps(dict(cases=cases, passed=ok), indent=1))
    for k, v in cases.items():
        print(("ok    " if v else "FAIL  ") + k)
    print(f"runner guards: {'PASS' if ok else 'FAIL'} ({sum(cases.values())}/{len(cases)})")
    if ok:
        for d in temps:
            shutil.rmtree(d, ignore_errors=True)
    return 0 if ok else 1


def run_cases():
    temps = []
    hw_root = Path(tempfile.mkdtemp(prefix="guards-"))
    temps.append(hw_root)
    # every folder of this test sits below a stand-in hardware_run/, where a real round-1b job must go;
    # the analysis cases look in folders of their own (label() below)
    R._STATE["hardware_run"] = hw_root / "hardware_run"
    R._STATE["hardware_run"].mkdir()

    def tmpdir():
        d = Path(tempfile.mkdtemp(prefix="guards-", dir=R._STATE["hardware_run"]))
        temps.append(d)
        return d

    tmp = tmpdir()
    R._STATE["workdir"] = tmp
    cases = {}
    OPEN = Svc("crn:o", "open", "free")
    UNREAD = "plan could not be read"

    # --- the submission guard (real hardware path), with a stubbed service, backend and prompt
    cases["open plan, pinned = active = backend's instance, yes typed at a terminal -> submit"] = guard("crn:o", OPEN) == ("submit", "")
    cases["typed anything but yes -> not submitted"] = guard("crn:o", OPEN, typed="y") == ("refused", "not submitted")
    cases["piped input, not a terminal -> refused"] = "typed at a terminal" in guard("crn:o", OPEN, tty=False)[1]
    cases["pay-as-you-go plan, pricing not known -> refused as not Open"] = "not the Open Plan" in guard(
        "crn:o", Svc("crn:o", "pay-as-you-go", "unknown"))[1]
    cases["an Open plan name with paid pricing -> refused as not Open"] = "not the Open Plan" in guard(
        "crn:o", Svc("crn:o", "open", "paid"))[1]
    two = [dict(crn="crn:o", plan="open", pricing_type="free"), dict(crn="crn:x", plan="open", pricing_type="free")]
    cases["active instance differs from pinned -> refused"] = guard(
        "crn:o", Svc("crn:x", "open", "free", listing=two))[1].startswith("REFUSED: the service would use 'crn:x'")
    cases["active instance cannot be read -> refused"] = guard(
        "crn:o", Svc("crn:o", "open", "free", active_raises=True))[1].startswith("REFUSED: the service would use None")
    cases["backend belongs to another instance -> refused"] = guard(
        "crn:o", OPEN, backend=BE("crn:x"))[1].startswith("REFUSED: the backend belongs to instance 'crn:x'")
    cases["backend reports no instance -> refused"] = guard(
        "crn:o", OPEN, backend=BE())[1].startswith("REFUSED: the backend belongs to instance None")
    cases["nothing pinned in session.json (even with an active default) -> refused"] = guard(
        None, OPEN, backend=BE("crn:o"))[1].startswith("REFUSED: no IBM Cloud instance is pinned")
    cases["instance listing fails -> refused as unreadable"] = UNREAD in guard(
        "crn:o", Svc("crn:o", None, None, broken=True))[1]
    cases["plan reads 'unknown' (qiskit-ibm-runtime 0.51's unreadable plan) -> refused as unreadable"] = UNREAD in guard(
        "crn:o", Svc("crn:o", "unknown", "unknown"))[1]
    cases["unreadable plan with --allow-unverified-plan -> submit"] = (
        guard("crn:o", Svc("crn:o", None, None, broken=True), allow_unverified=True) == ("submit", "")
        and guard("crn:o", Svc("crn:o", "unknown", "unknown"), allow_unverified=True) == ("submit", ""))
    cases["unreadable plan with --allow-paid-plan alone -> still refused as unreadable"] = UNREAD in guard(
        "crn:o", Svc("crn:o", "unknown", "unknown"), allow_paid=True)[1]
    cases["paid plan with --allow-paid-plan -> submit"] = guard(
        "crn:p", Svc("crn:p", "premium", "paid"), allow_paid=True) == ("submit", "")
    cases["paid plan with --allow-unverified-plan alone -> refused as not Open"] = "not the Open Plan" in guard(
        "crn:p", Svc("crn:p", "premium", "paid"), allow_unverified=True)[1]
    err, real_err = io.StringIO(), sys.stderr
    sys.stderr = err
    try:
        yes = refusal(lambda: R.main(["submit-witness", "--yes", "--workdir", str(tmp)]))
    finally:
        sys.stderr = real_err
    cases["there is no --yes flag"] = yes == "2" and "unrecognized arguments: --yes" in err.getvalue()
    cases["'all' without --synthetic or --fake is refused"] = refused_with(
        lambda: R.main(["all", "--workdir", str(tmp)]), "only for offline rehearsal")
    cases["'all-armN' without --synthetic or --fake is refused"] = refused_with(
        lambda: R.main(["all-armN", "--workdir", str(tmp)]), "only for offline rehearsal")
    cases["'all-round1b' without --synthetic or --fake is refused"] = refused_with(
        lambda: R.main(["all-round1b", "--workdir", str(tmp)]), "only for offline rehearsal")
    cases["--instance must be a CRN, not a name"] = refused_with(
        lambda: R.main(["rings", "--instance", "my-open-instance", "--workdir", str(tmp)]), "takes the instance's CRN")

    # --- rings and transpiled cost, on the FakeMarrakesh calibration snapshot
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
    be = FakeMarrakesh()
    top = R.find_rings(be)[0]
    good, other = top[0][3], top[1][3]
    cases["best ring passes check_ring"] = refusal(lambda: R.check_ring(good, be)) is None
    cases["ring with an uncoupled pair is refused"] = refused_with(
        lambda: R.check_ring(good[:6] + good[6:][::-1], be), "is not a coupled 12-cycle")
    cases["11-qubit ring is refused"] = refused_with(lambda: R.check_ring(good[:11], be), "is not a coupled 12-cycle")
    cases["expected cost: physics n=10 -> (172, 1032)"] = R.expected_cost("A_str_n10") == (172, 1032)
    cases["expected cost: mirror n=10 -> (344, 2064)"] = R.expected_cost("A_mirror_n10") == (344, 2064)
    cases["every round-1 circuit transpiles to its expected cost"] = refusal(
        lambda: R.transpiled_job(R.JOB_W + R.JOB_P, good, be)) is None
    cases["expected cost: Arm N n=6 -> (108, 648)"] = R.expected_cost("a100_str_n6") == (108, 648)
    cases["every Arm N circuit matches the bundle as received and transpiles to its expected cost"] = refusal(
        lambda: R.transpiled_job(R.JOB_N, good, be, R.job_circuits("armN"))) is None
    real_pins, R.QASM_SHA256_N = R.QASM_SHA256_N, dict(R.QASM_SHA256_N, a050_str_n4="0" * 64)
    try:
        cases["an Arm N circuit that differs from the bundle as received is refused"] = refused_with(
            lambda: R.job_circuits("armN"), "differ from the bundle_armN as received")
    finally:
        R.QASM_SHA256_N = real_pins
    cases["expected cost: round 1b n=6 and its reference -> (116, 696); n=12 -> (212, 1272)"] = (
        R.expected_cost("P_str_n6") == R.expected_cost("P_ref_vac_n6") == (116, 696)
        and R.expected_cost("P_vac_n12") == (212, 1272))
    cases["every round 1b circuit matches its pin and transpiles to its expected cost"] = refusal(
        lambda: R.transpiled_job(R.JOB_1B, good, be, R.job_circuits("round1b"))) is None
    real_pins, R.QASM_SHA256_1B = R.QASM_SHA256_1B, dict(R.QASM_SHA256_1B, P_ref_str_n4="0" * 64)
    try:
        cases["a round 1b circuit that differs from its pin is refused"] = refused_with(
            lambda: R.job_circuits("round1b"), "differ from their pins in code/paper_protocol.py")
        real_qv, R.QASM_SHA256_QISKIT_1B = R.QASM_SHA256_QISKIT_1B, "0.0.0"
        try:
            cases["round 1b pins that do not match under another qiskit are blamed on the exporter"] = refused_with(
                lambda: R.job_circuits("round1b"), "this is qiskit")
        finally:
            R.QASM_SHA256_QISKIT_1B = real_qv
    finally:
        R.QASM_SHA256_1B = real_pins
    real_cost, R.expected_cost = R.expected_cost, lambda nm: (0, 0)
    try:
        cases["a transpiled cost other than expected is refused"] = refused_with(
            lambda: R.transpiled_job(["A_str_n2"], good, be), "REFUSED: A_str_n2 transpiled to")
    finally:
        R.expected_cost = real_cost

    # --- rehearsals never write into hardware_run/ (tested on a stand-in repository, never the real folder)
    stand_in = tmpdir()
    hw = stand_in / "hardware_run"
    hw.mkdir()
    real_repo, R.REPO = R.REPO, stand_in
    try:
        cases["rehearsal into hardware_run/ is refused and writes nothing"] = (
            refused_with(lambda: R.main(["all", "--synthetic", "--workdir", str(hw)]), "may not write into hardware_run")
            and not any(hw.iterdir()))
        cases["rehearsal into a subfolder of hardware_run/ is refused"] = (
            refused_with(lambda: R.main(["all", "--synthetic", "--workdir", str(hw / "x")]),
                         "may not write into hardware_run")
            and not any(hw.iterdir()))
        cases["Arm N rehearsal into hardware_run/ is refused"] = (
            refused_with(lambda: R.main(["all-armN", "--synthetic", "--workdir", str(hw)]),
                         "may not write into hardware_run")
            and not any(hw.iterdir()))
        cases["round 1b rehearsal into hardware_run/ is refused"] = (
            refused_with(lambda: R.main(["all-round1b", "--synthetic", "--workdir", str(hw / "r")]),
                         "may not write into hardware_run")
            and not any(hw.iterdir()))
        cases["--fake into hardware_run/ is refused"] = (
            refused_with(lambda: R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(hw)]),
                         "may not write into hardware_run")
            and not any(hw.iterdir()))
    finally:
        R.REPO = real_repo
    R._STATE["workdir"] = tmp
    cases["fetch without --job is refused"] = refused_with(lambda: R.main(["fetch", "--workdir", str(tmp)]), "needs --job")

    # --- manifest protections
    w1 = tmpdir()
    cases["physics without a verified manifest is refused"] = refused_with(
        lambda: R.main(["submit-physics", "--workdir", str(w1)]), "REFUSED (R3)")
    cases["analyze without a verified manifest is refused"] = refused_with(
        lambda: R.main(["analyze", "--workdir", str(w1)]), "no verified manifest")
    cases["Arm N without a verified manifest is refused"] = refused_with(
        lambda: R.main(["submit-armN", "--workdir", str(w1)]), "REFUSED (R3)")
    cases["analyze-armN without a verified manifest is refused"] = refused_with(
        lambda: R.main(["analyze-armN", "--workdir", str(w1)]), "no verified manifest")
    cases["round 1b without a verified manifest is refused"] = refused_with(
        lambda: R.main(["submit-round1b", "--workdir", str(w1)]), "REFUSED (R3)")
    cases["analyze-round1b without a verified manifest is refused"] = refused_with(
        lambda: R.main(["analyze-round1b", "--workdir", str(w1)]), "no verified manifest")
    w2 = tmpdir()
    R.main(["submit-witness", "--synthetic", "--workdir", str(w2)])
    R.main(["validate", "--workdir", str(w2)])
    s = json.loads((w2 / "session.json").read_text())
    s["backend"] = "ibm_marrakesh"                       # pretend the session is now a real one
    (w2 / "session.json").write_text(json.dumps(s))
    R._STATE["fake"] = None
    cases["synthetic manifest cannot unlock real physics"] = refused_with(
        lambda: R.main(["submit-physics", "--workdir", str(w2)]), "REFUSED (R2): the verified manifest is not from")
    cases["synthetic manifest cannot unlock a real Arm N job"] = refused_with(
        lambda: R.main(["submit-armN", "--workdir", str(w2)]), "REFUSED (R2): the verified manifest is not from")
    cases["synthetic manifest cannot unlock a real round 1b job"] = refused_with(
        lambda: R.main(["submit-round1b", "--workdir", str(w2)]), "REFUSED (R2): the verified manifest is not from")
    wc = json.loads((w2 / "witness_counts.json").read_text())
    wc["walk_3"] = wc["all_zeros"]                       # link 3 never fires: the suite must fail
    (w2 / "witness_counts.json").write_text(json.dumps(wc))
    R.main(["validate", "--workdir", str(w2)])
    cases["failed witness retires the old manifest"] = (not (w2 / "manifest_verified.json").exists()
                                                       and any(w2.glob("manifest_verified.json.retired-*")))

    # --- export-isa: needs rings, has no synthetic mode, writes ISA circuits, submits nothing
    w0 = tmpdir()
    cases["export-isa before rings is refused"] = refused_with(
        lambda: R.main(["export-isa", "--fake", "FakeMarrakesh", "--workdir", str(w0)]), "needs the ring and backend")
    cases["export-isa --synthetic is refused"] = refused_with(
        lambda: R.main(["export-isa", "--synthetic", "--workdir", str(w0)]), "a --synthetic session has none")
    w3 = tmpdir()
    R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(w3)])
    R.main(["export-isa", "--fake", "FakeMarrakesh", "--workdir", str(w3)])
    sess = json.loads((w3 / "session.json").read_text())
    cases["export-isa writes all 15 + 26 ISA circuits and submits nothing"] = (
        len(list((w3 / "isa_qasm_witness").glob("*.qasm"))) == 15
        and len(list((w3 / "isa_qasm_physics").glob("*.qasm"))) == 26
        and not (w3 / "isa_qasm_armN").exists()
        and not any(k.startswith("job_") for k in sess))
    R.main(["export-isa", "--fake", "FakeMarrakesh", "--job", "armN", "--workdir", str(w3)])
    cases["export-isa --job armN writes the 30 Arm N ISA circuits and submits nothing"] = (
        len(list((w3 / "isa_qasm_armN").glob("*.qasm"))) == 30
        and not any(k.startswith("job_") for k in json.loads((w3 / "session.json").read_text())))
    refusal(lambda: R.main(["export-isa", "--fake", "FakeMarrakesh", "--job", "round1b", "--workdir", str(w3)]))
    cases["export-isa --job round1b writes the 26 round 1b ISA circuits and submits nothing"] = (
        len(list((w3 / "isa_qasm_round1b").glob("*.qasm"))) == 26
        and not any(k.startswith("job_") for k in json.loads((w3 / "session.json").read_text())))

    # --- evidentiary chain of a submission (a local fake-backend witness job, about 20 s)
    w4 = tmpdir()
    R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(w4)])
    R.main(["submit-witness", "--fake", "FakeMarrakesh", "--workdir", str(w4)])
    job = json.loads((w4 / "session.json").read_text())["job_witness"]
    kept = isa_hashes(w4 / "isa_qasm_witness")
    cases["a submission records its ring, backend, instance field and the sha256 of the ISA circuits it sent"] = (
        len(kept) == 15 and kept == job.get("isa_sha256") and job.get("ring") == good
        and job.get("backend") == "fake_marrakesh" and "instance" in job and job["instance"] is None)
    # Transpilation is deterministic, so a rewrite would reproduce the same bytes: mark one kept
    # file, and check that the mark survives what must not touch those files.
    marked = w4 / "isa_qasm_witness" / "all_zeros.qasm"
    marked.write_text(marked.read_text() + "// kept: the circuits of the submitted job\n")
    still_marked = lambda: marked.read_text().endswith("// kept: the circuits of the submitted job\n")  # noqa: E731
    R._STATE["fake"] = None
    cases["a second real submission of a submitted job is refused before anything is written"] = (
        refused_with(lambda: R.submit(R.JOB_W, {nm: 10 for nm in R.JOB_W}, be, "witness"),
                     "REFUSED: session.json already records a witness job")
        and still_marked())
    cases["a second --fake submission of a recorded job is refused too"] = (
        refused_with(lambda: R.main(["submit-witness", "--fake", "FakeMarrakesh", "--workdir", str(w4)]),
                     "REFUSED: session.json already records a witness job")
        and still_marked())
    R._STATE["fake"] = None                            # the real path: the guard must stop the Arm N job
    import qiskit_ibm_runtime as qir
    real_sampler, qir.SamplerV2 = qir.SamplerV2, StoppedSampler   # a regression must fail fast, not run a job
    try:
        cases["a real Arm N submission goes through the submission guard (nothing pinned -> refused)"] = (
            refused_with(lambda: R.submit(R.JOB_N, {nm: R.SHOTS_N for nm in R.JOB_N}, be, "armN"),
                         "REFUSED: no IBM Cloud instance is pinned")
            and not {"job_armN", "job_armN_pending"} & set(json.loads((w4 / "session.json").read_text())))
    finally:
        qir.SamplerV2 = real_sampler
    R.main(["export-isa", "--fake", "FakeMarrakesh", "--workdir", str(w4)])
    cases["export-isa never rewrites a submitted job's ISA circuits"] = (
        still_marked() and len(list((w4 / "isa_qasm_physics").glob("*.qasm"))) == 26)
    R.main(["validate", "--fake", "FakeMarrakesh", "--workdir", str(w4)])
    before = json.loads((w4 / "session.json").read_text())
    cases["rings refuses to change the ring after the witness job"] = (
        refused_with(lambda: R.main(["rings", "--fake", "FakeMarrakesh", "--ring", ",".join(map(str, other)),
                                     "--workdir", str(w4)]), "the ring and backend cannot change here")
        and json.loads((w4 / "session.json").read_text()) == before)
    cases["rings refuses to change the backend after the witness job"] = (
        refused_with(lambda: R.main(["rings", "--fake", "FakeFez", "--ring", ",".join(map(str, good)),
                                     "--workdir", str(w4)]), "the ring and backend cannot change here")
        and json.loads((w4 / "session.json").read_text()) == before)
    # a session.json edited by hand: validate and submit-physics check the witness job's ring and
    # backend, each edited on its own, so that neither half of either check can be dropped unnoticed
    hand = {"ring": dict(before, ring=other), "backend": dict(before, backend="fake_fez")}
    for k, edited in hand.items():
        (w4 / "session.json").write_text(json.dumps(edited))
        cases[f"validate refuses witness counts from another {k}"] = refused_with(
            lambda: R.main(["validate", "--fake", "FakeMarrakesh", "--workdir", str(w4)]), "the witness counts are from ring")
    real_submit, R.submit = R.submit, _no_submit       # a regression must fail fast, not run a job
    try:
        for k, edited in hand.items():
            (w4 / "session.json").write_text(json.dumps(edited))
            cases[f"physics on another {k} than the witness's is refused"] = (
                (w4 / "manifest_verified.json").exists()
                and refused_with(lambda: R.main(["submit-physics", "--fake", "FakeMarrakesh", "--workdir", str(w4)]),
                                 "the witness job ran on ring"))
            cases[f"Arm N on another {k} than the witness's is refused"] = refused_with(
                lambda: R.main(["submit-armN", "--fake", "FakeMarrakesh", "--workdir", str(w4)]),
                "the witness job ran on ring")
            cases[f"round 1b on another {k} than the witness's is refused"] = refused_with(
                lambda: R.main(["submit-round1b", "--fake", "FakeMarrakesh", "--workdir", str(w4)]),
                "the witness job ran on ring")
    finally:
        R.submit = real_submit
    (w4 / "session.json").write_text(json.dumps(before))
    cases["export-isa refuses a --fake backend other than the one rings recorded"] = (
        refused_with(lambda: R.main(["export-isa", "--fake", "FakeFez", "--workdir", str(w4)]),
                     "this --workdir's backend is fake_marrakesh, not fake_fez") and still_marked())
    (w4 / "session.json").write_text(json.dumps(dict(before, ring_candidates=[{"kept": True}])))
    cases["rings after the witness job keeps the ranking recorded before it"] = (
        refusal(lambda: R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(w4)])) is None
        and json.loads((w4 / "session.json").read_text()).get("ring_candidates") == [{"kept": True}])
    (w4 / "session.json").write_text(json.dumps(before))
    counts = (w4 / "witness_counts.json").read_bytes()
    cases["synthetic witness counts never replace a recorded job's"] = (
        refused_with(lambda: R.main(["submit-witness", "--synthetic", "--workdir", str(w4)]),
                     "synthetic counts would replace its counts")
        and (w4 / "witness_counts.json").read_bytes() == counts)
    (w4 / "session.json").write_text(json.dumps(before))

    # witness counts run by hand, with no job recorded, also bind the ring and backend
    w5 = tmpdir()
    R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(w5)])
    (w5 / "witness_counts.json").write_bytes(counts)
    cases["rings refuses a ring or backend change once witness counts are here, with no job recorded"] = all(
        refused_with(lambda: R.main(["rings", "--fake", fk, "--ring", ",".join(map(str, rg)), "--workdir", str(w5)]),
                     "the ring and backend cannot change here")
        for fk, rg in (("FakeMarrakesh", other), ("FakeFez", good)))

    # a folder whose physics job is recorded (a local one, made up here)
    w6 = tmpdir()
    for f in ("witness_counts.json", "manifest_verified.json"):
        (w6 / f).write_bytes((w4 / f).read_bytes())
    (w6 / "session.json").write_text(json.dumps(dict(before, job_physics=dict(
        id="local-x", names=list(R.JOB_P), backend="fake_marrakesh", ring=good, local_fake=True))))
    cases["fetch of a local job that wrote no counts is refused"] = refused_with(
        lambda: R.main(["fetch", "--job", "physics", "--workdir", str(w6)]), "wrote no counts")
    cases["validate does not rewrite the manifest a physics job was submitted on"] = refused_with(
        lambda: R.main(["validate", "--workdir", str(w6)]), "validate does not rewrite it")
    cases["synthetic physics counts never replace a recorded job's"] = (
        refused_with(lambda: R.main(["submit-physics", "--synthetic", "--workdir", str(w6)]),
                     "synthetic counts would replace its counts")
        and not (w6 / "physics_counts.json").exists())

    # synthetic counts of every job, for the analysis refusals below: with complete counts, a disabled
    # refusal shows itself by writing results
    wsyn = tmpdir()
    for step in (["submit-witness", "--synthetic"], ["validate"], ["submit-armN", "--synthetic"],
                 ["submit-round1b", "--synthetic"]):
        refusal(lambda: R.main([*step, "--workdir", str(wsyn)]))

    def syn(name):
        try:
            return (wsyn / name).read_bytes()
        except OSError:
            return b"{}"

    # a folder whose Arm N job is recorded (made up here)
    w8 = tmpdir()
    for f in ("witness_counts.json", "manifest_verified.json"):
        (w8 / f).write_bytes((w4 / f).read_bytes())
    job_n = dict(id="local-n", names=list(R.JOB_N), backend="fake_marrakesh", ring=good, local_fake=True)
    (w8 / "session.json").write_text(json.dumps(dict(before, job_armN=job_n)))
    cases["validate does not rewrite the manifest an Arm N job was submitted on"] = refused_with(
        lambda: R.main(["validate", "--workdir", str(w8)]), "the armN job was submitted on this manifest_verified.json")
    R._STATE["workdir"] = w8
    cases["a second Arm N submission is refused before anything is written"] = (
        refused_with(lambda: R.submit(R.JOB_N, {nm: R.SHOTS_N for nm in R.JOB_N}, be, "armN"),
                     "REFUSED: session.json already records a armN job")
        and not (w8 / "isa_qasm_armN").exists())
    R._STATE["workdir"] = tmp
    cases["synthetic Arm N counts never replace a recorded job's"] = (
        refused_with(lambda: R.main(["submit-armN", "--synthetic", "--workdir", str(w8)]),
                     "synthetic counts would replace its counts")
        and not (w8 / "armN_counts.json").exists())
    (w8 / "session.json").write_text(json.dumps(dict(before, job_armN=dict(job_n, ring=other))))
    (w8 / "armN_counts.json").write_bytes(syn("armN_counts.json"))
    cases["analyze-armN refuses an Arm N job from another ring than the witness job's"] = refused_with(
        lambda: R.main(["analyze-armN", "--workdir", str(w8)]), "its readout calibration does not apply")

    (w8 / "session.json").write_text(json.dumps(dict(before, job_armN=dict(job_n, backend="fake_fez"))))
    cases["analyze-armN refuses an Arm N job from another backend than the witness job's"] = refused_with(
        lambda: R.main(["analyze-armN", "--workdir", str(w8)]), "its readout calibration does not apply")
    (w8 / "session.json").write_text(json.dumps(dict(before, job_armN_pending=dict(job_n, started_utc="x"))))
    cases["validate keeps the manifest of an Arm N submission that may have reached IBM"] = refused_with(
        lambda: R.main(["validate", "--workdir", str(w8)]), "the armN job was submitted on this manifest_verified.json")

    # a manifest edited to unverified: submit-armN and analyze-armN refuse (submit stubbed: no job may run)
    w12 = tmpdir()
    (w12 / "witness_counts.json").write_bytes((w4 / "witness_counts.json").read_bytes())
    man = json.loads((w4 / "manifest_verified.json").read_text())
    (w12 / "manifest_verified.json").write_text(json.dumps(dict(man, verified=False)))
    (w12 / "session.json").write_text(json.dumps(before))
    real_submit, R.submit = R.submit, _no_submit
    try:
        cases["an Arm N job on an unverified manifest is refused"] = refused_with(
            lambda: R.main(["submit-armN", "--workdir", str(w12)]), "REFUSED (R2): manifest present but unverified")
    finally:
        R.submit = real_submit
    cases["analyze-armN on an unverified manifest is refused"] = refused_with(
        lambda: R.main(["analyze-armN", "--workdir", str(w12)]), "manifest not verified -- run validate first")

    # circuit pins on the submission paths, not only in job_circuits
    w9 = tmpdir()
    R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(w9)])
    s9 = json.loads((w9 / "session.json").read_text())
    (w9 / "session.json").write_text(json.dumps(dict(s9, instance="crn:o")))
    R._STATE["fake"] = None
    bep = FakeMarrakesh()
    bep._instance = "crn:o"                            # the pinned instance, as on hardware
    shots_n = {nm: R.SHOTS_N for nm in R.JOB_N}
    real_pins, R.QASM_SHA256_N = R.QASM_SHA256_N, dict(R.QASM_SHA256_N, a050_str_n4="0" * 64)
    try:
        cases["a real Arm N submission of a circuit that differs from the bundle is refused before anything is written"] = (
            refused_with(lambda: R.submit(R.JOB_N, shots_n, bep, "armN"), "differ from the bundle_armN as received")
            and not (w9 / "isa_qasm_armN").exists())
        real_qv, R.QASM_SHA256_QISKIT_N = R.QASM_SHA256_QISKIT_N, "0.0.0"
        try:
            cases["pins that do not match under another qiskit are blamed on the exporter"] = refused_with(
                lambda: R.job_circuits("armN"), "this is qiskit")
        finally:
            R.QASM_SHA256_QISKIT_N = real_qv
        w11 = tmpdir()
        R.main(["submit-witness", "--synthetic", "--workdir", str(w11)])
        R.main(["validate", "--workdir", str(w11)])
        cases["synthetic Arm N counts for a circuit that differs from the bundle are refused"] = (
            refused_with(lambda: R.main(["submit-armN", "--synthetic", "--workdir", str(w11)]),
                         "differ from the bundle_armN as received")
            and not (w11 / "armN_counts.json").exists())
    finally:
        R.QASM_SHA256_N = real_pins
    real_pins_b, R.QASM_SHA256_1B = R.QASM_SHA256_1B, dict(R.QASM_SHA256_1B, P_vac_n10="0" * 64)
    try:
        cases["synthetic round 1b counts for a circuit that differs from its pin are refused"] = (
            refused_with(lambda: R.main(["submit-round1b", "--synthetic", "--workdir", str(w11)]),
                         "differ from their pins in code/paper_protocol.py")
            and not (w11 / "round1b_counts.json").exists())
    finally:
        R.QASM_SHA256_1B = real_pins_b

    # a real submission interrupted after the typed yes: marked before it is sent, never sent twice
    R._STATE["workdir"], R._STATE["fake"] = w9, None
    real_input, real_stdin, real_sampler = builtins.input, sys.stdin, qir.SamplerV2
    builtins.input, sys.stdin = (lambda prompt="": "yes"), Stdin(True)
    R.get_service = lambda: Svc("crn:o", "open", "free")
    try:
        qir.SamplerV2 = LostSampler
        lost = refusal(lambda: R.submit(R.JOB_N, shots_n, bep, "armN"))
        s9 = json.loads((w9 / "session.json").read_text())
        cases["an interrupted real submission leaves a pending marker and no job record"] = (
            lost is not None and "connection lost" in lost and "job_armN_pending" in s9 and "job_armN" not in s9
            and s9["job_armN_pending"].get("isa_sha256") == isa_hashes(w9 / "isa_qasm_armN"))
        cases["a submission that may have reached IBM is not sent again"] = refused_with(
            lambda: R.submit(R.JOB_N, shots_n, bep, "armN"), "was never recorded as sent")
        cases["fetch of a submission that may have reached IBM says where to look"] = refused_with(
            lambda: R.fetch("armN"), "was never recorded as sent")
        kept_n = w9 / "isa_qasm_armN" / "a050_str_n4.qasm"
        kept_n.write_text(kept_n.read_text() + "// kept\n")
        shown = io.StringIO()
        with contextlib.redirect_stdout(shown):
            R.main(["export-isa", "--fake", "FakeMarrakesh", "--job", "armN", "--workdir", str(w9)])
        cases["export-isa keeps the circuits of a submission that may have reached IBM, and says so"] = (
            kept_n.read_text().endswith("// kept\n") and "may have reached IBM" in shown.getvalue())
        s9 = json.loads((w9 / "session.json").read_text())
        (w9 / "session.json").write_text(json.dumps(dict(s9, job_witness_pending=dict(
            ring=good, backend="fake_marrakesh", started_utc="x"))))
        cases["rings keeps the ring of a witness submission that may have reached IBM"] = refused_with(
            lambda: R.main(["rings", "--fake", "FakeMarrakesh", "--ring", ",".join(map(str, other)),
                            "--workdir", str(w9)]), "the ring and backend cannot change here")
        s9.pop("job_armN_pending", None)               # no such job in IBM's list: the marker is removed by hand
        (w9 / "session.json").write_text(json.dumps(s9))
        kept_n.write_text(kept_n.read_text().removesuffix("// kept\n"))
        R._STATE["fake"] = None
        qir.SamplerV2 = SentSampler
        sent = refusal(lambda: R.submit(R.JOB_N, shots_n, bep, "armN"))
        s9 = json.loads((w9 / "session.json").read_text())
        cases["a completed real submission is recorded and clears its marker"] = (
            sent is None and s9.get("job_armN", {}).get("id") == "ibm-stub-1" and "job_armN_pending" not in s9)
    finally:
        builtins.input, sys.stdin, qir.SamplerV2 = real_input, real_stdin, real_sampler
        R.get_service = _no_service
        R._STATE["workdir"] = tmp

    # fetch waits for the results, then updates only its own job's record
    w10 = tmpdir()
    names_p = list(R.JOB_P)
    (w10 / "session.json").write_text(json.dumps(dict(ring=good, backend="fake_marrakesh", job_physics=dict(
        id="ibm-p", names=names_p, backend="fake_marrakesh", ring=good))))
    R._STATE["workdir"], R._STATE["fake"] = w10, None
    R.get_service = lambda: RaceSvc(RaceJob(w10, names_p, good))
    try:
        raced = refusal(lambda: R.fetch("physics"))
        s10 = json.loads((w10 / "session.json").read_text())
        cases["fetch keeps a job that another command recorded while it waited"] = (
            raced is None and "job_armN" in s10 and s10["job_physics"].get("usage") == 7
            and "fetched_utc" in s10["job_physics"] and (w10 / "physics_counts.json").exists())
    finally:
        R.get_service = _no_service
        R._STATE["workdir"] = tmp
    cases["fetch of a job this folder does not record is refused"] = refused_with(
        lambda: R.main(["fetch", "--job", "armN", "--workdir", str(w1)]), "records no armN job")

    # fetch refuses results that are not the recorded job's, and keeps what is known of a failed job
    w13 = tmpdir()
    (w13 / "session.json").write_text(json.dumps(dict(ring=good, backend="fake_marrakesh", job_physics=dict(
        id="ibm-n", names=names_p, backend="fake_marrakesh", ring=good))))
    R._STATE["workdir"], R._STATE["fake"] = w13, None
    R.get_service = lambda: RaceSvc(OtherJob(len(R.JOB_N)))       # the Arm N job's id typed into the physics record
    try:
        cases["fetch refuses results that are not the recorded job's, and writes nothing"] = (
            refused_with(lambda: R.fetch("physics"), "it is not this physics job")
            and not (w13 / "physics_counts.json").exists())
        R.get_service = lambda: RaceSvc(FailedJob())
        failed = refusal(lambda: R.fetch("physics"))
        rec = json.loads((w13 / "session.json").read_text())["job_physics"]
        cases["fetch of a job that ended without results records it and writes no counts"] = (
            failed is not None and "ended without results" in failed and "job was cancelled" in rec.get("error", "")
            and rec.get("status") == "CANCELLED" and not (w13 / "physics_counts.json").exists())
        cases["a physics job that ended without results: fetch's advice keeps its ring"] = (
            failed is not None and f"--ring {','.join(map(str, good))}" in failed)
    finally:
        R.get_service = _no_service
        R._STATE["workdir"] = tmp

    # fetch records a job only once IBM reads it as ended: a wait that breaks off records nothing
    w21 = tmpdir()
    rec21 = dict(id="ibm-w", names=names_p, backend="fake_marrakesh", ring=good)
    (w21 / "session.json").write_text(json.dumps(dict(ring=good, backend="fake_marrakesh", job_physics=rec21)))
    R._STATE["workdir"], R._STATE["fake"] = w21, None
    try:
        def broken(status):
            R.get_service = lambda: RaceSvc(BrokenWaitJob(status))
            m = refusal(lambda: R.fetch("physics"))
            kept = json.loads((w21 / "session.json").read_text())["job_physics"] == rec21
            return m, kept and not (w21 / "physics_counts.json").exists()
        m, kept = broken("QUEUED")
        cases["fetch of a job still queued when its wait broke off records nothing"] = (
            m is not None and m.startswith("NOT FETCHED") and "QUEUED" in m and "run fetch --job physics again" in m
            and kept)
        m, kept = broken(None)
        cases["fetch of a job whose status cannot be read either records nothing"] = (
            m is not None and m.startswith("NOT FETCHED") and "unreadable" in m and kept)
        m, kept = broken("DONE")
        cases["fetch of a finished job whose results did not arrive records nothing"] = (
            m is not None and m.startswith("NOT FETCHED") and kept)
        R.get_service = lambda: RaceSvc(OtherJob(len(names_p), max(R._shots_of(nm) for nm in names_p)))
        m = refusal(lambda: R.fetch("physics"))
        s21 = json.loads((w21 / "session.json").read_text())["job_physics"]
        cases["fetch after a wait that broke off gets the results"] = (
            m is None and (w21 / "physics_counts.json").exists() and "fetched_utc" in s21 and "error" not in s21)
        w22 = tmpdir()
        (w22 / "session.json").write_text(json.dumps(dict(ring=good, backend="fake_marrakesh", job_round1b=dict(
            id="ibm-r", names=list(R.JOB_1B), backend="fake_marrakesh", ring=good))))
        R._STATE["workdir"] = w22
        R.get_service = lambda: RaceSvc(FailedJob())
        m = refusal(lambda: R.fetch("round1b"))
        cases["a round-1b job that ended without results: fetch's advice lets rings choose the ring"] = (
            m is not None and "ended without results" in m and "without --ring" in m
            and "--ring " not in m.replace("without --ring", "")
            and json.loads((w22 / "session.json").read_text())["job_round1b"].get("status") == "CANCELLED")
        w23 = tmpdir()
        (w23 / "session.json").write_text(json.dumps(dict(ring=good, backend="fake_marrakesh", job_physics=rec21)))
        R._STATE["workdir"] = w23
        R.get_service = lambda: RaceSvc(ErrorJob())
        m = refusal(lambda: R.fetch("physics"))
        r23 = json.loads((w23 / "session.json").read_text())["job_physics"]
        cases["fetch of a job that IBM reads as ERROR records it as ended without results"] = (
            m is not None and m.startswith("REFUSED: the physics job ibm-w ended without results")
            and r23.get("status") == "ERROR" and "Unable to retrieve job result" in r23.get("error", "")
            and not (w23 / "physics_counts.json").exists())
        cases["fetch records IBM's reason for a job that failed, and prints it"] = (
            "Instance usage limit reached" in str(r23.get("reason")) and m is not None
            and "IBM reads it as ERROR: Job ibm-w has failed: Instance usage limit reached" in m)
        w25 = tmpdir()
        rec25 = dict(id="ibm-q", names=list(R.JOB_1B), backend="fake_marrakesh", ring=good)
        (w25 / "session.json").write_text(json.dumps(dict(ring=good, backend="fake_marrakesh", job_round1b=rec25)))
        R._STATE["workdir"] = w25
        R.get_service = lambda: RaceSvc(BrokenWaitJob("QUEUED"))
        m = refusal(lambda: R.fetch("round1b"))
        cases["fetch of a round-1b job not yet ended says that analyze-round1b counts it until fetch records it"] = (
            m is not None and m.startswith("NOT FETCHED")
            and "until then analyze-round1b counts it as an earlier round-1b job" in m
            and json.loads((w25 / "session.json").read_text())["job_round1b"] == rec25)
        R.get_service = lambda: NoJobSvc()
        m = refusal(lambda: R.fetch("round1b"))
        cases["fetch of a job IBM does not return records nothing"] = (
            m is not None and m.startswith("NOT FETCHED: IBM returned no job ibm-q")
            and json.loads((w25 / "session.json").read_text())["job_round1b"] == rec25)
    finally:
        R.get_service = _no_service
        R._STATE["workdir"] = tmp

    # a declined yes leaves nothing behind; a second command waiting at its prompt sends nothing
    w14 = tmpdir()
    R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(w14)])
    s14 = json.loads((w14 / "session.json").read_text())
    (w14 / "session.json").write_text(json.dumps(dict(s14, instance="crn:o")))
    R._STATE["workdir"], R._STATE["fake"] = w14, None
    real_input, real_stdin, real_sampler = builtins.input, sys.stdin, qir.SamplerV2
    sys.stdin = Stdin(True)
    R.get_service = lambda: Svc("crn:o", "open", "free")
    qir.SamplerV2 = SentSampler
    try:
        builtins.input = lambda prompt="": "no"
        cases["a declined yes sends nothing and leaves no marker"] = (
            refused_with(lambda: R.submit(R.JOB_W, {nm: R._shots_of(nm) for nm in R.JOB_W}, bep, "witness"),
                         "not submitted")
            and not {"job_witness", "job_witness_pending"} & set(json.loads((w14 / "session.json").read_text())))

        def other_terminal(prompt=""):
            # while this prompt waits, another command in the same folder records the witness job
            s_ = json.loads((w14 / "session.json").read_text())
            s_["job_witness"] = dict(id="ibm-first", names=list(R.JOB_W), backend="fake_marrakesh", ring=good)
            (w14 / "session.json").write_text(json.dumps(s_))
            return "yes"
        builtins.input = other_terminal
        cases["a submission whose job another command recorded while it waited for yes sends nothing"] = (
            refused_with(lambda: R.submit(R.JOB_W, {nm: R._shots_of(nm) for nm in R.JOB_W}, bep, "witness"),
                         "while this one waited for yes; nothing was sent")
            and json.loads((w14 / "session.json").read_text())["job_witness"]["id"] == "ibm-first")
        (w14 / "session.json").write_text(json.dumps(dict(s14, instance="crn:o")))
        builtins.input = lambda prompt="": "yes"
        qir.SamplerV2 = RecordingSampler
        both = refusal(lambda: R.submit(R.JOB_W, {nm: R._shots_of(nm) for nm in R.JOB_W}, bep, "witness"))
        s14b = json.loads((w14 / "session.json").read_text())
        cases["a job another command recorded during a submission is not overwritten"] = (
            both is None and s14b.get("job_witness", {}).get("id") == "ibm-other"
            and s14b.get("job_witness_also_ibm-stub-1", {}).get("id") == "ibm-stub-1"
            and "job_witness_pending" not in s14b)
    finally:
        builtins.input, sys.stdin, qir.SamplerV2 = real_input, real_stdin, real_sampler
        R.get_service = _no_service
        R._STATE["workdir"] = tmp

    # resolve-pending: record the job IBM's list shows, or drop the marker when it shows none
    w15 = tmpdir()
    pend = dict(started_utc="2026-11-05T10:00:00Z", names=list(R.JOB_N), backend="fake_marrakesh", ring=good)
    base15 = {k: v for k, v in before.items() if not k.startswith("job_armN")}   # whatever earlier cases left
    (w15 / "session.json").write_text(json.dumps(dict(base15, job_armN_pending=pend)))
    cases["resolve-pending needs exactly one of --id and --none"] = refused_with(
        lambda: R.main(["resolve-pending", "--job", "armN", "--workdir", str(w15)]), "exactly one of --id")
    refusal(lambda: R.main(["resolve-pending", "--job", "armN", "--id", "ibm-found", "--workdir", str(w15)]))
    s15 = json.loads((w15 / "session.json").read_text())
    cases["resolve-pending --id records the job found in IBM's list and drops the marker"] = (
        s15.get("job_armN", {}).get("id") == "ibm-found" and "job_armN_pending" not in s15
        and s15["job_armN"].get("ring") == good)
    cases["resolve-pending without a marker is refused"] = refused_with(
        lambda: R.main(["resolve-pending", "--job", "armN", "--none", "--workdir", str(w15)]),
        "has no pending armN submission")
    (w15 / "session.json").write_text(json.dumps(dict(base15, job_armN_pending=pend)))
    refusal(lambda: R.main(["resolve-pending", "--job", "armN", "--none", "--workdir", str(w15)]))
    cases["resolve-pending --none drops the marker"] = not {"job_armN", "job_armN_pending"} & set(
        json.loads((w15 / "session.json").read_text()))

    # synthetic counts never replace those of a submission that may have reached IBM
    no_witness_job = {k: v for k, v in base15.items() if k != "job_witness"}   # only the markers bind here
    (w15 / "session.json").write_text(json.dumps(dict(no_witness_job, job_armN_pending=pend,
                                                      job_witness_pending=dict(pend, names=list(R.JOB_W)))))
    for f in ("witness_counts.json", "manifest_verified.json"):
        (w15 / f).write_bytes((w4 / f).read_bytes())
    wc15 = (w15 / "witness_counts.json").read_bytes()
    cases["synthetic witness counts never replace those of a submission that may have reached IBM"] = (
        refused_with(lambda: R.main(["submit-witness", "--synthetic", "--workdir", str(w15)]),
                     "synthetic counts would replace its counts")
        and (w15 / "witness_counts.json").read_bytes() == wc15)
    cases["synthetic Arm N counts never replace those of a submission that may have reached IBM"] = (
        refused_with(lambda: R.main(["submit-armN", "--synthetic", "--workdir", str(w15)]),
                     "synthetic counts would replace its counts")
        and not (w15 / "armN_counts.json").exists())

    # --- round 1b: a folder whose round 1b job is recorded (made up here)
    w16 = tmpdir()
    for f in ("witness_counts.json", "manifest_verified.json"):
        (w16 / f).write_bytes((w4 / f).read_bytes())
    job_b = dict(id="local-b", names=list(R.JOB_1B), backend="fake_marrakesh", ring=good, local_fake=True)
    base16 = {k: v for k, v in before.items() if not k.startswith(("job_armN", "job_round1b"))}
    (w16 / "session.json").write_text(json.dumps(dict(base16, job_round1b=job_b)))
    cases["validate does not rewrite the manifest a round 1b job was submitted on"] = refused_with(
        lambda: R.main(["validate", "--workdir", str(w16)]), "the round1b job was submitted on this manifest_verified.json")
    R._STATE["workdir"] = w16
    cases["a second round 1b submission is refused before anything is written"] = (
        refused_with(lambda: R.submit(R.JOB_1B, {nm: R._shots_of(nm, "round1b") for nm in R.JOB_1B}, be, "round1b"),
                     "REFUSED: session.json already records a round1b job")
        and not (w16 / "isa_qasm_round1b").exists())
    R._STATE["workdir"] = tmp
    cases["synthetic round 1b counts never replace a recorded job's"] = (
        refused_with(lambda: R.main(["submit-round1b", "--synthetic", "--workdir", str(w16)]),
                     "synthetic counts would replace its counts")
        and not (w16 / "round1b_counts.json").exists())
    (w16 / "round1b_counts.json").write_bytes(syn("round1b_counts.json"))
    for k, v in (("ring", other), ("backend", "fake_fez")):
        (w16 / "session.json").write_text(json.dumps(dict(base16, job_round1b=dict(job_b, **{k: v}))))
        cases[f"analyze-round1b refuses a round 1b job from another {k} than the witness job's"] = refused_with(
            lambda: R.main(["analyze-round1b", "--workdir", str(w16)]), "its verified bit order does not apply")
    (w16 / "session.json").write_text(json.dumps(dict(base16, job_round1b_pending=dict(job_b, started_utc="x"))))
    cases["validate keeps the manifest of a round 1b submission that may have reached IBM"] = refused_with(
        lambda: R.main(["validate", "--workdir", str(w16)]), "the round1b job was submitted on this manifest_verified.json")
    (w16 / "session.json").write_text(json.dumps(base16))
    cases["fetch --job round1b of a job this folder does not record is refused"] = refused_with(
        lambda: R.main(["fetch", "--job", "round1b", "--workdir", str(w16)]), "records no round1b job")
    (w12 / "session.json").write_text(json.dumps(before))
    real_submit, R.submit = R.submit, _no_submit
    try:
        cases["a round 1b job on an unverified manifest is refused"] = refused_with(
            lambda: R.main(["submit-round1b", "--workdir", str(w12)]), "REFUSED (R2): manifest present but unverified")
    finally:
        R.submit = real_submit
    cases["analyze-round1b on an unverified manifest is refused"] = refused_with(
        lambda: R.main(["analyze-round1b", "--workdir", str(w12)]), "manifest not verified -- run validate first")

    # fetch checks a round 1b job's results against the shots its record asked for
    w17 = tmpdir()
    (w17 / "session.json").write_text(json.dumps(dict(ring=good, backend="fake_marrakesh", job_round1b=dict(
        id="ibm-b", names=list(R.JOB_1B), backend="fake_marrakesh", ring=good,
        shots={nm: 20000 for nm in R.JOB_1B}))))                  # not the default, so the record is what counts
    R._STATE["workdir"], R._STATE["fake"] = w17, None
    R.get_service = lambda: RaceSvc(OtherJob(len(R.JOB_1B), 16000))   # 26 results of the default 16000 shots
    try:
        cases["fetch refuses round 1b results with fewer shots than the record asked for, and writes nothing"] = (
            refused_with(lambda: R.fetch("round1b"), "it is not this round1b job")
            and not (w17 / "round1b_counts.json").exists())
    finally:
        R.get_service = _no_service
        R._STATE["workdir"] = tmp

    # the pre-registration gate of a real round 1b submission (stubbed service, prompt and sampler)
    w18 = tmpdir()
    refusal(lambda: R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(w18)]))
    try:
        s18 = json.loads((w18 / "session.json").read_text())
    except (OSError, ValueError):
        s18 = {}
    P1B = R.prereg_1b_parameters()                     # the block's lines; the job's shots come from the file's own block
    blk = dict(l.split(": ", 1) for l in PREREG_1B.read_text().split("```round1b-parameters\n", 1)[1].split("\n```", 1)[0].split("\n") if ": " in l)
    shots_b = {nm: int(blk["shots_cal" if nm.startswith("cal") else "shots_physics"]) for nm in R.JOB_1B}
    real_prereg, real_prereg_repo, real_soft = R._STATE["prereg_round1b"], R._STATE["prereg_repo"], R._installed_software
    real_code_state, real_today = R.r1b_code_state, R._today_dates
    real_input, real_stdin, real_sampler = builtins.input, sys.stdin, qir.SamplerV2
    builtins.input, sys.stdin = (lambda prompt="": "yes"), Stdin(True)
    R.get_service = lambda: Svc("crn:o", "open", "free")
    R.r1b_code_state = lambda files=None, repo=None: []   # this copy's code need not be committed: tested on its own below
    qir.SamplerV2 = StoppedSampler                                 # a regression must fail fast, not run a job
    adopted = "Status: ADOPTED 2026-11-10 by Guard Test"

    def submit_with(f, repo, shots=None, pinned=True, names=None):
        """A real round 1b submission in w18 with pre-registration file f, repo standing for this project's."""
        (w18 / "session.json").write_text(json.dumps(dict(s18, instance="crn:o") if pinned else s18))
        shutil.rmtree(w18 / "isa_qasm_round1b", ignore_errors=True)
        R._STATE["prereg_round1b"], R._STATE["prereg_repo"] = Path(f), Path(repo)
        R._STATE["workdir"], R._STATE["fake"] = w18, None
        nm = list(R.JOB_1B) if names is None else names
        return refusal(lambda: R.submit(nm, shots or {k: shots_b.get(k, 16000) for k in nm}, bep, "round1b"))

    def gate(pr_folder, pinned=True, shots=None, names=None, **kw):
        """The same, with prereg_copy(pr_folder, **kw) in its own repository. A failed setup is a failed case."""
        made = refusal(lambda: prereg_copy(pr_folder, **kw))
        if made is not None:
            return f"setup failed: {made}"
        return submit_with(Path(pr_folder) / REL_1B, pr_folder, shots, pinned, names)

    def nothing_written():
        return (not (w18 / "isa_qasm_round1b").exists()
                and not {"job_round1b", "job_round1b_pending"} & set(json.loads((w18 / "session.json").read_text())))

    def refused(msg, text):
        return msg is not None and "does not allow a real submission" in msg and text in msg and nothing_written()

    def git_setup(folder, steps):
        """Run git steps in folder; a failure is reported as the case's message."""
        try:
            for st in steps:
                st() if callable(st) else git_in(folder, *st)
            return None
        except Exception as e:  # noqa: BLE001
            return f"setup failed: {type(e).__name__}: {e}"
    try:
        cases["a real round 1b submission with the draft pre-registration is refused before anything is written"] = refused(
            gate(tmpdir()), "Status: DRAFT")
        cases["an adopted pre-registration that was never committed is refused"] = refused(
            gate(tmpdir(), status=adopted, commit=False), "it has never been committed")
        pr = tmpdir()
        refusal(lambda: prereg_copy(pr, status=adopted))
        cases["an adopted pre-registration changed since its commit is refused"] = refused(
            gate(pr, status=adopted, edit=lambda t: t + "\nedited after the commit\n", commit=False),
            "it differs from its version in HEAD")
        cases["a pre-registration whose rule differs from the runner's is refused, naming the line"] = refused(
            gate(tmpdir(), status=adopted, edit=lambda t: t.replace("gate: " + P1B["gate"], "gate: " + P1B["gate"].replace(
                f"<= {R.R1B_TOL} ", "<= 0.5 "))), "parameter gate: the file says")
        cases["a pre-registration of other circuits is refused"] = refused(
            gate(tmpdir(), status=adopted, edit=lambda t: t.replace("circuits_sha256: " + P1B["circuits_sha256"],
                                                                    "circuits_sha256: 0" + P1B["circuits_sha256"][1:])),
            "parameter circuits_sha256")
        cases["a pre-registration that names another backend is refused"] = refused(
            gate(tmpdir(), status=adopted, backend="ibm_torino"), "names backend ibm_torino, and this job would go to fake_marrakesh")
        cases["a pre-registration that names no backend is refused"] = refused(
            gate(tmpdir(), status=adopted, edit=lambda t: t.replace("backend: fake_marrakesh\n", "")), "it names no backend")
        cases["an adoption line without a date is refused"] = refused(
            gate(tmpdir(), status="Status: ADOPTED by Guard Test"), "its status line reads")
        cases["an adoption dated on a day that does not exist is refused"] = refused(
            gate(tmpdir(), status="Status: ADOPTED 2026-02-30 by Guard Test"), "is not a date from")
        cases["an adoption dated in the future is refused"] = refused(
            gate(tmpdir(), status="Status: ADOPTED 2099-12-31 by Guard Test"), "is not a date from")
        cases["an adoption dated before the draft is refused"] = refused(
            gate(tmpdir(), status="Status: ADOPTED 2026-11-09 by Guard Test"), "is not a date from")
        R._today_dates = lambda: (__import__("datetime").date(2026, 11, 10), __import__("datetime").date(2026, 11, 11))
        try:
            msg = gate(tmpdir(), pinned=False, status="Status: ADOPTED 2026-11-11 by Guard Test")
        finally:
            R._today_dates = real_today
        cases["an adoption dated with today's UTC date, a day ahead of this computer's, is accepted"] = (
            msg is not None and msg.startswith("REFUSED: no IBM Cloud instance is pinned"))
        cases["an adoption by the checklist's placeholder name is refused, saying why"] = refused(
            gate(tmpdir(), status="Status: ADOPTED 2026-11-10 by <your name>"), "the name may not contain < or >")
        cases["a status line that is not line 3 is refused"] = refused(
            gate(tmpdir(), status="Draft notes\n\n" + adopted), "only line 3 may")
        cases["a status line inside an HTML comment is refused"] = refused(
            gate(tmpdir(), status="<!--\n" + adopted + "\n-->", edit=lambda t: t.replace("\n\n<!--", "\n<!--", 1)),
            "after a '# ' title line and an empty line")
        cases["an HTML comment opened on the title line is refused"] = refused(
            gate(tmpdir(), status=adopted, edit=lambda t: t.replace("Heron device\n", "Heron device <!--\n", 1).replace(
                "\n\nDrafted 2026-11-10", "\n-->\n\nDrafted 2026-11-10", 1)), "hold an HTML comment")
        cases["a file without a '# ' title line is refused"] = refused(
            gate(tmpdir(), status=adopted, edit=lambda t: t[2:]), "after a '# ' title line and an empty line")
        for variant in ("**Status:** DRAFT", "| Status | DRAFT |", "1. Status: DRAFT", "<b>Status</b>: DRAFT"):
            cases[f"a second status line ({variant}) is refused"] = refused(
                gate(tmpdir(), status=adopted, edit=lambda t, v=variant: t.replace("\n\nDrafted 2026-11-10", f"\n\n{v}\n\nDrafted 2026-11-10", 1)),
                "also reads as a status line")
        cases["a pre-registration with two parameter blocks is refused"] = refused(
            gate(tmpdir(), status=adopted, edit=lambda t: t + "\n```round1b-parameters\ntheta: 0 0\n```\n"),
            "2 round1b-parameters blocks")
        cases["a pre-registration with a parameter the runner does not know is refused"] = refused(
            gate(tmpdir(), status=adopted, edit=lambda t: t.replace("bootstrap: ", "extra: 1\nbootstrap: ", 1)),
            "parameter extra is not one this runner knows")
        good_gate = "gate: " + P1B["gate"]
        cases["a parameter given twice is refused, even when its last value is right"] = refused(
            gate(tmpdir(), status=adopted, edit=lambda t: t.replace(good_gate, good_gate.replace(f"<= {R.R1B_TOL} ", "<= 0.5 ")
                                                                    + "\n" + good_gate)),
            "parameter gate is given twice")
        cases["a parameter line that is not 'key: value' is refused"] = refused(
            gate(tmpdir(), status=adopted, edit=lambda t: t.replace("bootstrap: ", "note=1\nbootstrap: ", 1)),
            "is not 'key: value'")
        cases["a pre-registration with CRLF line endings is refused"] = refused(
            gate(tmpdir(), status=adopted, edit=lambda t: t.replace("\n", "\r\n")), "carriage returns")
        cases["a pre-registration that is not UTF-8 is refused"] = refused(
            gate(tmpdir(), status=adopted, encoding="utf-16"), "it is not UTF-8 text")
        cases["a pre-registration that starts with a byte-order mark is refused, saying so"] = refused(
            gate(tmpdir(), status=adopted, encoding="utf-8-sig"), "byte-order mark")
        # git states that git status reports as clean although the file is not what was committed
        pr = tmpdir()
        f = pr / REL_1B
        err = git_setup(pr, [lambda: prereg_copy(pr), ("update-index", "--assume-unchanged", REL_1B),
                             lambda: f.write_text(prereg_text(adopted))])
        cases["an adopted file hidden from git status by assume-unchanged is refused"] = refused(
            err or submit_with(f, pr), "it differs from its version in HEAD")
        pr = tmpdir()
        f = pr / REL_1B
        err = git_setup(pr, [("init", "-q"), lambda: (pr / ".gitignore").write_text(REL_1B + "\n"), ("add", ".gitignore"),
                             ("commit", "-q", "-m", "ignore"), lambda: prereg_copy(pr, status=adopted, commit=False)])
        cases["an adopted file that git ignores and that was never committed is refused"] = refused(
            err or submit_with(f, pr), "it has never been committed")
        pr = tmpdir()
        f = pr / REL_1B
        err = git_setup(pr, [lambda: prereg_copy(pr, status=adopted), ("rm", "-q", "--cached", REL_1B),
                             lambda: (pr / ".gitignore").write_text(REL_1B + "\n"), ("add", ".gitignore"),
                             ("commit", "-q", "-m", "untrack")])
        cases["an adopted file that was committed, then untracked and ignored, is refused"] = refused(
            err or submit_with(f, pr), "it is not tracked by git (it was removed from git in commit")
        pr = tmpdir()
        f = pr / REL_1B
        err = git_setup(pr, [lambda: prereg_copy(pr), lambda: f.write_text(prereg_text(adopted))])
        if err is None:
            try:
                new_blob = git_in(pr, "hash-object", "-w", REL_1B).stdout.strip()
                old_blob = git_in(pr, "rev-parse", f"HEAD:{REL_1B}").stdout.strip()
                git_in(pr, "replace", old_blob, new_blob)
            except Exception as e:  # noqa: BLE001
                err = f"setup failed: {e}"
        cases["an adopted file that git replace makes look committed is refused"] = refused(
            err or submit_with(f, pr), "it differs from its version in HEAD")
        pr = tmpdir()
        err = git_setup(pr, [lambda: prereg_copy(pr, status=adopted), ("mv", REL_1B, "preregistration/real.md"),
                             lambda: (pr / REL_1B).symlink_to("real.md"), ("add", REL_1B), ("commit", "-q", "-m", "link")])
        cases["a pre-registration that is a symbolic link is refused"] = refused(
            err or submit_with(pr / REL_1B, pr), "it is a symbolic link")
        pr, other = tmpdir(), tmpdir()
        err = git_setup(pr, [lambda: prereg_copy(pr, status=adopted), lambda: git_in(other, "init", "-q")])
        cases["a pre-registration committed in another repository than this project's is refused"] = refused(
            err or submit_with(pr / REL_1B, other), "not in this project's")
        pr = tmpdir()
        err = git_setup(pr, [("init", "-q"), lambda: prereg_copy(pr, status=adopted, commit=False), ("add", REL_1B)])
        cases["an adopted file that is staged but not committed is refused"] = refused(
            err or submit_with(pr / REL_1B, pr), "it is staged but not committed")
        plain, other = tmpdir(), tmpdir()
        err = git_setup(other, [lambda: prereg_copy(other, status=adopted), lambda: prereg_copy(plain, status=adopted, init=False)])
        import os as _os
        real_git_dir = _os.environ.get("GIT_DIR")
        _os.environ["GIT_DIR"] = str(other / ".git")     # git would read other's repository for the plain folder
        try:
            cases["a GIT_DIR in the environment does not change which repository is read"] = refused(
                err or submit_with(plain / REL_1B, plain), "git cannot read a repository holding it")
        finally:
            if real_git_dir is None:
                _os.environ.pop("GIT_DIR", None)
            else:
                _os.environ["GIT_DIR"] = real_git_dir
        real_b1b = R._STATE["bundle_round1b"]
        R._STATE["bundle_round1b"] = tmpdir()            # no reference.json there
        try:
            msg = gate(tmpdir(), status=adopted)
        finally:
            R._STATE["bundle_round1b"] = real_b1b
        cases["a real round 1b submission with another --bundle-round1b than this repository's is refused"] = refused(
            msg, "a real submission uses this repository's")
        R.r1b_code_state = lambda files=None, repo=None: ["code/run_on_ibm.py: it differs from its version in HEAD"]
        try:
            cases["a real round 1b submission with code that is not committed is refused"] = refused(
                gate(tmpdir(), status=adopted), "the code is not all committed")
        finally:
            R.r1b_code_state = lambda files=None, repo=None: []
        R._installed_software = lambda: "qiskit 0.0.0, qiskit-ibm-runtime 0.0.0"
        try:
            cases["a real round 1b submission on other software than the pre-registration fixes is refused"] = refused(
                gate(tmpdir(), status=adopted), "this is qiskit 0.0.0, qiskit-ibm-runtime 0.0.0")
        finally:
            R._installed_software = real_soft
        cases["a real round 1b job with other shots than the pre-registration's is refused"] = refused(
            gate(tmpdir(), status=adopted, shots={nm: shots_b[nm] // 2 for nm in R.JOB_1B}),
            "is not the one its parameter block describes")
        cases["a real round 1b job with other circuits than the pre-registration's is refused"] = refused(
            gate(tmpdir(), status=adopted, names=list(R.JOB_1B)[:-1]), "is not the one its parameter block describes")
        cases["a real round 1b job with its circuits in another order is refused"] = refused(
            gate(tmpdir(), status=adopted, names=list(reversed(R.JOB_1B))), "is not the one its parameter block describes")
        R._STATE["prereg_round1b"] = tmpdir() / "missing.md"
        R._STATE["workdir"], R._STATE["fake"] = w18, None
        (w18 / "session.json").write_text(json.dumps(dict(s18, instance="crn:o")))
        cases["a missing pre-registration is refused"] = refused(
            refusal(lambda: R.submit(R.JOB_1B, shots_b, bep, "round1b")), "does not exist")
        hw_self, real_hw_b = tmpdir(), R._STATE["hardware_run"]
        (hw_self / "session.json").write_text(json.dumps(dict(s18, instance="crn:o")))
        R._STATE["workdir"], R._STATE["hardware_run"] = hw_self, hw_self
        try:
            msg = refusal(lambda: R.submit(R.JOB_1B, shots_b, bep, "round1b"))
        finally:
            R._STATE["hardware_run"] = real_hw_b
        cases["a real round 1b job in hardware_run/ itself passes the folder check"] = (
            msg is not None and "does not exist" in msg and "goes in a folder below" not in msg)
        pr_out = tmpdir()                              # adopted and committed: only the folder can stop this job
        made_out = refusal(lambda: prereg_copy(pr_out, status=adopted))
        R._STATE["prereg_round1b"], R._STATE["prereg_repo"] = pr_out / REL_1B, pr_out
        out1b = Path(tempfile.mkdtemp(prefix="guards-outside-"))     # not below the stand-in hardware_run/
        temps.append(out1b)
        (out1b / "session.json").write_text(json.dumps(dict(s18, instance="crn:o")))
        R._STATE["workdir"], R._STATE["fake"] = out1b, None
        msg = refusal(lambda: R.submit(R.JOB_1B, shots_b, bep, "round1b"))
        cases["a real round 1b job outside hardware_run/ is refused before anything is written"] = (
            made_out is None and msg is not None and "a real round 1b job goes in a folder below" in msg
            and not (out1b / "isa_qasm_round1b").exists()
            and not {"job_round1b", "job_round1b_pending"} & set(json.loads((out1b / "session.json").read_text())))
        R._STATE["workdir"] = w18
        real_pins_b, R.QASM_SHA256_1B = R.QASM_SHA256_1B, dict(R.QASM_SHA256_1B, P_str_n8="0" * 64)
        try:
            msg = gate(tmpdir(), status=adopted, edit=lambda t: t.replace(
                "circuits_sha256: " + P1B["circuits_sha256"], f"circuits_sha256: {R.PP.circuits_sha256(R.QASM_SHA256_1B)}"))
        finally:
            R.QASM_SHA256_1B = real_pins_b
        cases["a real round 1b submission of a circuit that differs from its pin is refused before anything is written"] = (
            msg is not None and "differ from their pins in code/paper_protocol.py" in msg and nothing_written())
        # check-round1b: the gate on its own, before any QPU time
        pr = tmpdir()
        refusal(lambda: prereg_copy(pr))
        R._STATE["prereg_round1b"], R._STATE["prereg_repo"] = pr / REL_1B, pr
        shown = io.StringIO()
        with contextlib.redirect_stdout(shown):
            msg = refusal(lambda: R.main(["check-round1b", "--backend", "fake_marrakesh", "--workdir", str(w18)]))
        cases["check-round1b lists what stops a real submission, and submits nothing"] = (
            msg is not None and msg.startswith("NOT READY") and "its status line reads 'Status: DRAFT'" in shown.getvalue()
            and nothing_written())
        pr = tmpdir()
        refusal(lambda: prereg_copy(pr, status=adopted))
        R._STATE["prereg_round1b"], R._STATE["prereg_repo"] = pr / REL_1B, pr
        shown = io.StringIO()
        with contextlib.redirect_stdout(shown):
            msg = refusal(lambda: R.main(["check-round1b", "--backend", "fake_marrakesh", "--workdir", str(w18)]))
        cases["check-round1b says READY when the gate would pass, and submits nothing"] = (
            msg is None and "READY: a real round-1b submission to fake_marrakesh" in shown.getvalue() and nothing_written())
        shown = io.StringIO()
        with contextlib.redirect_stdout(shown):
            msg = refusal(lambda: R.main(["check-round1b", "--backend", "fake_marrakesh", "--workdir", str(out1b)]))
        cases["check-round1b names a --workdir outside hardware_run/ as a problem"] = (
            msg is not None and msg.startswith("NOT READY")
            and "a real round 1b job goes in a folder below" in shown.getvalue())
        (out1b / "session.json").write_text(json.dumps(s18))
        shutil.rmtree(out1b / "isa_qasm_round1b", ignore_errors=True)
        msg = refusal(lambda: R.main(["export-isa", "--job", "round1b", "--workdir", str(out1b)]))
        cases["export-isa --job round1b outside hardware_run/ is refused before anything is transpiled"] = (
            msg is not None and msg.startswith("REFUSED: submit-round1b would refuse")
            and "a real round 1b job goes in a folder below" in msg and not (out1b / "isa_qasm_round1b").exists())
        w26 = tmpdir()
        (w26 / "session.json").write_text(json.dumps(dict(s18, backend="fake_torino")))
        msg = refusal(lambda: R.main(["export-isa", "--job", "round1b", "--workdir", str(w26)]))
        cases["export-isa --job round1b on another backend than the pre-registration names is refused"] = (
            msg is not None and "it names backend fake_marrakesh, and this job would go to fake_torino" in msg
            and not (w26 / "isa_qasm_round1b").exists())
        w27 = tmpdir()
        (w27 / "session.json").write_text(json.dumps(s18))
        real_get_backend, R.get_backend = R.get_backend, (lambda name: bep)
        try:
            msg = refusal(lambda: R.main(["export-isa", "--job", "round1b", "--workdir", str(w27)]))
        finally:
            R.get_backend = real_get_backend
        cases["export-isa --job round1b that passes the gate writes the 26 round 1b ISA circuits"] = (
            msg is None and len(list((w27 / "isa_qasm_round1b").glob("*.qasm"))) == 26)
        msg = gate(tmpdir(), pinned=False, status=adopted)
        cases["a real round 1b submission goes through the submission guard (nothing pinned -> refused)"] = (
            msg is not None and msg.startswith("REFUSED: no IBM Cloud instance is pinned")
            and not {"job_round1b", "job_round1b_pending"} & set(json.loads((w18 / "session.json").read_text())))
        qir.SamplerV2 = LostSampler                    # past the prompt, the request is lost: a marker stays
        real_s18 = s18
        s18 = dict(s18, ring_chosen_by="--ring")
        gate(tmpdir(), status=adopted)
        s18 = real_s18
        cases["the pending marker keeps how the ring was chosen"] = (
            json.loads((w18 / "session.json").read_text()).get("job_round1b_pending", {}).get("ring_chosen_by") == "--ring")
        msg = gate(tmpdir(), status=adopted)
        sent_ok = (w18 / "isa_qasm_round1b").exists()
        cases["an adopted, committed, matching pre-registration lets the submission past the prompt"] = (
            msg is not None and "connection lost" in msg and sent_ok)
        p18 = json.loads((w18 / "session.json").read_text()).get("job_round1b_pending", {})
        pre = p18.get("preregistration") or {}
        cases["the pending marker keeps the pre-registration's sha256, commit and status, the shots and the code hashes"] = (
            pre.get("status") == "ADOPTED" and pre.get("sha256") == R._sha256(R._STATE["prereg_round1b"])
            and isinstance(pre.get("commit"), str) and len(pre["commit"]) == 40 and pre.get("clean") is True
            and p18.get("shots") == shots_b and (p18.get("code") or {}).get("code/run_on_ibm.py") == R._sha256(R.__file__)
            and (p18.get("code") or {}).get("code/measurement_manifest.py") is not None
            and p18.get("ring_chosen_by") == "rings ranking")
        pr = tmpdir()

        def edit_while_waiting(prompt=""):
            f = Path(R._STATE["prereg_round1b"])
            f.write_text(f.read_text() + "\nchanged while the prompt waited\n")
            return "yes"
        builtins.input = edit_while_waiting
        msg = gate(pr, status=adopted)
        cases["a pre-registration changed while the prompt waited sends nothing"] = (
            msg is not None and "the round 1b pre-registration" in msg and "nothing was sent" in msg
            and "job_round1b_pending" not in json.loads((w18 / "session.json").read_text()))
        builtins.input = lambda prompt="": "yes"
        qir.SamplerV2 = SentSampler
        shown = io.StringIO()
        with contextlib.redirect_stdout(shown):
            msg = gate(tmpdir(), status=adopted)
        rec = json.loads((w18 / "session.json").read_text()).get("job_round1b", {})
        cases["a completed real round 1b submission records the pre-registration, the shots and the code hashes"] = (
            msg is None and rec.get("id") == "ibm-stub-1" and (rec.get("preregistration") or {}).get("status") == "ADOPTED"
            and rec.get("shots") == shots_b and (rec.get("code") or {}).get("reference") is not None)
        cases["a real submission prints the job id as soon as it is sent"] = "sent: round1b job id ibm-stub-1" in shown.getvalue()
        real_save, calls = R.save_session, []

        def save_then_fail(sess):
            calls.append(1)
            if len(calls) > 1:                         # the marker is written; the record's write fails
                raise OSError("disk full")
            real_save(sess)
        R.save_session = save_then_fail
        shown = io.StringIO()
        try:
            with contextlib.redirect_stdout(shown):
                msg = gate(tmpdir(), status=adopted)
        finally:
            R.save_session = real_save
        cases["the job id is printed before anything after the sending can fail"] = (
            msg is not None and "disk full" in msg and "sent: round1b job id ibm-stub-1" in shown.getvalue()
            and "job_round1b_pending" in json.loads((w18 / "session.json").read_text()))
        # a --fake job needs no adopted pre-registration, and records the state it found; it must be the round 1b job
        (w18 / "session.json").write_text(json.dumps(s18))
        shutil.rmtree(w18 / "isa_qasm_round1b", ignore_errors=True)
        draft_dir = tmpdir()
        refusal(lambda: prereg_copy(draft_dir))
        R._STATE["prereg_round1b"], R._STATE["prereg_repo"] = draft_dir / REL_1B, draft_dir
        R._STATE["workdir"], R._STATE["fake"] = w18, "FakeMarrakesh"
        qir.SamplerV2 = QuickSampler
        cases["a --fake job that is not the round 1b job is refused"] = refused_with(
            lambda: R.submit(R.JOB_1B[:-1], {nm: shots_b[nm] for nm in R.JOB_1B[:-1]}, be, "round1b"),
            "this is not the round 1b job")
        msg = refusal(lambda: R.submit(R.JOB_1B, shots_b, be, "round1b"))
        rec = json.loads((w18 / "session.json").read_text()).get("job_round1b", {})
        cases["a --fake round 1b job runs with the draft pre-registration and records it as DRAFT"] = (
            msg is None and rec.get("local_fake") is True and (rec.get("preregistration") or {}).get("status") == "DRAFT"
            and (w18 / "round1b_counts.json").exists())
    finally:
        builtins.input, sys.stdin, qir.SamplerV2 = real_input, real_stdin, real_sampler
        R.get_service = _no_service
        R._installed_software, R.r1b_code_state, R._today_dates = real_soft, real_code_state, real_today
        R._STATE["prereg_round1b"], R._STATE["prereg_repo"] = real_prereg, real_prereg_repo
        R._STATE["workdir"], R._STATE["fake"] = tmp, None

    # rings records how the ring was chosen
    w21 = tmpdir()
    refusal(lambda: R.main(["rings", "--fake", "FakeMarrakesh", "--ring", ",".join(map(str, good)), "--workdir", str(w21)]))
    w22 = tmpdir()
    refusal(lambda: R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(w22)]))
    try:
        chosen = (json.loads((w21 / "session.json").read_text()).get("ring_chosen_by"),
                  json.loads((w22 / "session.json").read_text()).get("ring_chosen_by"))
    except (OSError, ValueError):
        chosen = None
    cases["rings records whether the ring was chosen by hand or by the ranking"] = chosen == ("--ring", "rings ranking")

    # r1b_code_state: the code a real submission sends with must be committed unchanged
    cr = tmpdir()
    cf = cr / "code" / "x.py"
    err = git_setup(cr, [("init", "-q"), lambda: cf.parent.mkdir(), lambda: cf.write_text("a = 1\n"), ("add", "code/x.py"),
                         ("commit", "-q", "-m", "code")])
    cases["r1b_code_state: committed, unchanged code is clean"] = err is None and R.r1b_code_state({"code/x.py": cf}, cr) == []
    refusal(lambda: cf.write_text("a = 2\n"))
    st = R.r1b_code_state({"code/x.py": cf}, cr)
    cases["r1b_code_state: code changed since its commit is a problem"] = len(st) == 1 and "differs from its version in HEAD" in st[0]
    st = R.r1b_code_state({"code/y.py": cr / "code" / "y.py"}, cr)
    cases["r1b_code_state: a missing file is a problem"] = len(st) == 1 and "does not exist" in st[0]

    # resolve-pending: an empty id is not an id
    w20 = tmpdir()
    (w20 / "session.json").write_text(json.dumps(dict(ring=good, backend="fake_marrakesh", job_round1b_pending=dict(
        started_utc="2026-11-10T10:00:00Z", names=list(R.JOB_1B), backend="fake_marrakesh", ring=good))))
    cases["resolve-pending --id '' is refused and keeps the marker"] = (
        refused_with(lambda: R.main(["resolve-pending", "--job", "round1b", "--id", "", "--workdir", str(w20)]), "is not a job id")
        and "job_round1b_pending" in json.loads((w20 / "session.json").read_text()))

    # resolve-pending corrects an id it recorded that fetch never fetched, and fetch says how
    w24 = tmpdir()
    shots24 = {nm: R._shots_of(nm, "round1b") for nm in R.JOB_1B}
    pend24 = dict(started_utc="2026-11-10T10:00:00Z", names=list(R.JOB_1B), backend="fake_marrakesh", ring=good,
                  shots=shots24)
    (w24 / "session.json").write_text(json.dumps(dict(ring=good, backend="fake_marrakesh", job_round1b_pending=pend24)))
    refusal(lambda: R.main(["resolve-pending", "--job", "round1b", "--id", "ibm-witness", "--workdir", str(w24)]))
    R._STATE["workdir"], R._STATE["fake"] = w24, None
    try:
        R.get_service = lambda: RaceSvc(OtherJob(len(R.JOB_W)))       # the witness job's 15 results
        m = refusal(lambda: R.fetch("round1b"))
        cases["fetch of a job that resolve-pending recorded under a wrong id says how to correct it"] = (
            m is not None and "it is not this round1b job" in m
            and "resolve-pending --job round1b --id <the right id>" in m and not (w24 / "round1b_counts.json").exists())
        m = refusal(lambda: R.main(["resolve-pending", "--job", "round1b", "--id", "ibm-right", "--workdir", str(w24)]))
        r24 = json.loads((w24 / "session.json").read_text())
        cases["resolve-pending corrects an id it recorded that fetch never fetched, keeping the id it replaces"] = (
            m is None and r24.get("job_round1b", {}).get("id") == "ibm-right"
            and r24["job_round1b"].get("replaced_ids") == ["ibm-witness"]
            and r24["job_round1b"].get("started_utc") == pend24["started_utc"] and "job_round1b_pending" not in r24)
        R._STATE["workdir"], R._STATE["fake"] = w24, None
        R.get_service = lambda: RaceSvc(OtherJob(len(R.JOB_1B), max(shots24.values())))
        m = refusal(lambda: R.fetch("round1b"))
        cases["fetch then gets the results of the corrected job"] = (
            m is None and (w24 / "round1b_counts.json").exists()
            and "fetched_utc" in json.loads((w24 / "session.json").read_text())["job_round1b"])
        m = refusal(lambda: R.main(["resolve-pending", "--job", "round1b", "--id", "ibm-other", "--workdir", str(w24)]))
        cases["resolve-pending never replaces the id of a job whose results were fetched"] = (
            m is not None and "has no pending round1b submission" in m
            and json.loads((w24 / "session.json").read_text())["job_round1b"]["id"] == "ibm-right")
    finally:
        R.get_service = _no_service
        R._STATE["workdir"], R._STATE["fake"] = tmp, None

    # analyze-round1b: what its verdict is labelled, and what it refuses (the synthetic counts made above)
    w19 = tmpdir()
    for f in ("session.json", "witness_counts.json", "manifest_verified.json", "round1b_counts.json"):
        try:
            (w19 / f).write_bytes((wsyn / f).read_bytes())
        except OSError:
            pass
    try:
        s19 = json.loads((w19 / "session.json").read_text())
    except (OSError, ValueError):
        s19 = {}

    real_boot = R.r1b_bootstrap
    empty_hw = tmpdir() / "hardware_run"           # a hardware_run/ that holds no other round-1b job
    empty_hw.mkdir()

    def label(job=None, prereg=None, flags=(), backend="ibm_marrakesh", hardware_run=None, workdir=None, extra=None,
              full=False):
        """The label analyze-round1b gives in workdir (by default w19), looking for earlier jobs in hardware_run
        (by default one that holds none); with full, the whole of results_round1b.json. The bootstrap is cut
        to 3 replicates, since only the label is tested."""
        wd = w19 if workdir is None else workdir
        (wd / "session.json").write_text(json.dumps(dict(s19, backend=backend, **({"job_round1b": job} if job else {}),
                                                         **(extra or {}))))
        (wd / "results_round1b.json").unlink(missing_ok=True)
        if prereg is not None:
            R._STATE["prereg_round1b"], R._STATE["prereg_repo"] = prereg, Path(prereg).parent.parent
        real_hw = R._STATE["hardware_run"]
        R._STATE["hardware_run"] = empty_hw if hardware_run is None else hardware_run
        R.r1b_bootstrap = lambda data, nboot=None, seed=R.R1B_BOOT_SEED: real_boot(data, nboot=3, seed=seed)
        try:
            m = refusal(lambda: R.main(["analyze-round1b", "--workdir", str(wd), *flags]))
        finally:
            R._STATE["prereg_round1b"], R._STATE["prereg_repo"], R._STATE["fake"] = real_prereg, real_prereg_repo, None
            R._STATE["hardware_run"], R.r1b_bootstrap = real_hw, real_boot
        if m is not None or not (wd / "results_round1b.json").exists():
            return f"refused: {m}"
        res = json.loads((wd / "results_round1b.json").read_text())
        return res if full else res["verdict"]["status"]
    pd = tmpdir()
    refusal(lambda: prereg_copy(pd, status=adopted))
    pr = pd / REL_1B
    rec19 = dict(id="ibm-b", names=list(R.JOB_1B), backend="ibm_marrakesh", ring=s19.get("ring"), local_fake=False,
                 submitted_utc="2026-11-12T10:00:00Z", ring_chosen_by="rings ranking",
                 preregistration=dict(status="ADOPTED", sha256=R._sha256(pr) if pr.exists() else None),
                 code=dict(R.r1b_code_hashes(), repo_commit=None))
    cases["analyze-round1b labels a synthetic rehearsal as one"] = label(
        flags=("--synthetic",), backend="synthetic").startswith("rehearsal")
    cases["analyze-round1b labels counts from a synthetic session as a rehearsal without --synthetic too"] = label(
        rec19, pr, backend="synthetic").startswith("rehearsal")
    cases["analyze-round1b labels a local --fake job as a rehearsal without --fake too"] = label(
        dict(rec19, local_fake=True), pr).startswith("rehearsal")
    cases["analyze-round1b labels a job in a fake-backend session as a rehearsal"] = label(
        rec19, pr, backend="fake_marrakesh").startswith("rehearsal")
    cases["analyze-round1b labels a job submitted under an adopted, unchanged pre-registration as pre-registered"] = label(
        rec19, pr).startswith("pre-registered")
    cases["analyze-round1b labels a job whose pre-registration changed after submission"] = label(
        dict(rec19, preregistration=dict(status="ADOPTED", sha256="0" * 64)), pr).startswith("NOT as pre-registered")
    changed_code = label(dict(rec19, code=dict(rec19["code"], **{"code/measurement_manifest.py": "0" * 64})), pr)
    cases["analyze-round1b labels a job whose analysis code changed after submission"] = (
        changed_code.startswith("NOT as pre-registered") and "code/measurement_manifest.py" in changed_code)
    by_hand = label(dict(rec19, ring_chosen_by="--ring"), pr)
    cases["analyze-round1b labels a job on a ring chosen by hand"] = (
        by_hand.startswith("NOT as pre-registered") and "the ring was not the one the rings ranking chose" in by_hand
        and "changed since the job was submitted" not in by_hand)
    real_tol = R.R1B_TOL
    R.R1B_TOL = 0.05
    try:
        changed_rule = label(rec19, pr)
    finally:
        R.R1B_TOL = real_tol
    cases["analyze-round1b labels a job analysed with another rule than the pre-registration's"] = (
        changed_rule.startswith("NOT as pre-registered") and "the runner's parameters" in changed_rule)
    cases["analyze-round1b labels a job with no adopted pre-registration recorded"] = label(
        dict(rec19, preregistration=None), pr).startswith("not pre-registered")
    stand2 = tmpdir()                                  # a stand-in hardware_run/ that holds an earlier job
    (stand2 / "hardware_run" / "first").mkdir(parents=True)
    (stand2 / "hardware_run" / "first" / "session.json").write_text(json.dumps(dict(job_round1b=dict(
        rec19, id="ibm-first", submitted_utc="2026-11-11T10:00:00Z", fetched_utc="2026-11-11T12:00:00Z"))))
    later = label(rec19, pr, hardware_run=stand2 / "hardware_run")
    cases["analyze-round1b labels a later job under the same pre-registration, after one that returned results"] = (
        later.startswith("NOT as pre-registered") and "ibm-first" in later and "changed since the job was submitted" not in later)

    def hw_with(*sessions):
        """A stand-in hardware_run/ with one attempt folder per session.json content."""
        root = tmpdir() / "hardware_run"
        root.mkdir()
        for i, s_ in enumerate(sessions):
            (root / f"attempt{i}").mkdir()
            (root / f"attempt{i}" / "session.json").write_text(json.dumps(s_))
        return root
    first = dict(rec19, id="ibm-0", submitted_utc="2026-11-11T10:00:00Z", fetched_utc="2026-11-11T12:00:00Z",
                 preregistration=dict(status="ADOPTED", sha256="1" * 64))
    lab = label(rec19, pr, hardware_run=hw_with(dict(job_round1b=first)))
    cases["analyze-round1b labels a job sent after one under another pre-registration that returned results"] = (
        lab.startswith("NOT as pre-registered") and "ibm-0" in lab and "its results were fetched" in lab
        and "changed since the job was submitted" not in lab)
    lab = label(rec19, pr, hardware_run=hw_with(dict(job_round1b=dict(first, submitted_utc="2026-11-13T10:00:00Z"))))
    cases["analyze-round1b keeps the label of the first job when a later one returned results"] = (
        lab.startswith("pre-registered"))
    recovered = {k: v for k, v in rec19.items() if k != "submitted_utc"}
    recovered.update(started_utc="2026-11-12T10:00:00Z", recovered_from_pending_utc="2026-11-14T11:00:00Z")
    lab = label(recovered, pr, hardware_run=hw_with(dict(job_round1b=dict(first, submitted_utc="2026-11-13T10:00:00Z"))))
    cases["analyze-round1b keeps the label of a first job recorded by resolve-pending when a later one returned results"] = (
        lab.startswith("pre-registered"))
    lab = label(rec19, pr, hardware_run=hw_with(dict(job_round1b=dict(
        first, error="RuntimeJobFailureError: Unable to retrieve job result.", status="ERROR"))))
    cases["analyze-round1b does not count an earlier round-1b job that ended without results"] = (
        lab.startswith("pre-registered"))
    lab = label(rec19, pr, hardware_run=hw_with(dict(job_round1b={k: v for k, v in first.items() if k != "fetched_utc"})))
    cases["analyze-round1b counts an earlier round-1b job that was never fetched"] = (
        lab.startswith("NOT as pre-registered") and "not fetched" in lab and "changed since the job was submitted" not in lab)
    lab = label(rec19, pr, hardware_run=hw_with(dict(job_round1b_pending=dict(
        started_utc="2026-11-11T10:00:00Z", names=list(R.JOB_1B), backend="ibm_marrakesh"))))
    cases["analyze-round1b counts an earlier round-1b submission that may have reached IBM"] = (
        lab.startswith("NOT as pre-registered") and "resolve-pending" in lab and "changed since the job was submitted" not in lab)
    lab = label(rec19, pr, hardware_run=hw_with({"job_round1b_also_ibm-0": first}))
    cases["analyze-round1b counts an earlier round-1b job kept beside another in its folder"] = (
        lab.startswith("NOT as pre-registered") and "ibm-0" in lab and "changed since the job was submitted" not in lab)
    untimed = {k: v for k, v in rec19.items() if k != "submitted_utc"}
    lab = label(untimed, pr, hardware_run=hw_with(dict(job_round1b=untimed)))
    cases["analyze-round1b does not take a job whose time is not recorded for an earlier job of its own"] = (
        lab.startswith("pre-registered"))
    NOT = "NOT as pre-registered"
    CH = "changed since the job was submitted"
    lab = label(rec19, pr, hardware_run=hw_with(dict(job_round1b={k: v for k, v in first.items() if k != "submitted_utc"})))
    cases["analyze-round1b counts another round-1b job whose time is not recorded as earlier"] = (
        lab.startswith(NOT) and "ibm-0" in lab and CH not in lab)
    lab = label(untimed, pr, hardware_run=hw_with(dict(job_round1b=dict(first, submitted_utc="2026-11-13T10:00:00Z"))))
    cases["analyze-round1b counts every other round-1b job as earlier when the job's own time is not recorded"] = (
        lab.startswith(NOT) and "ibm-0" in lab and CH not in lab)
    own = hw_with()                                    # the analysed folder itself below the hardware_run/ scanned
    shutil.copytree(w19, own / "this")
    lab = label(rec19, pr, hardware_run=own, workdir=own / "this", extra={"job_round1b_also_ibm-0": first})
    cases["analyze-round1b counts an earlier round-1b job kept beside the analysed one in its own folder"] = (
        lab.startswith(NOT) and "ibm-0" in lab and CH not in lab)
    lab = label(rec19, pr, hardware_run=own, workdir=own / "this")
    cases["analyze-round1b in the real layout does not take the job for an earlier job of its own"] = (
        lab.startswith("pre-registered"))
    top = hw_with()
    (top / "session.json").write_text(json.dumps(dict(job_round1b=first)))
    lab = label(rec19, pr, hardware_run=top)
    cases["analyze-round1b counts an earlier round-1b job recorded in hardware_run/ itself"] = (
        lab.startswith(NOT) and "ibm-0" in lab and CH not in lab)
    deep = hw_with()
    (deep / "round1b" / "attempt2").mkdir(parents=True)
    (deep / "round1b" / "attempt2" / "session.json").write_text(json.dumps(dict(job_round1b=first)))
    lab = label(rec19, pr, hardware_run=deep)
    cases["analyze-round1b counts an earlier round-1b job two folders below hardware_run/"] = (
        lab.startswith(NOT) and "ibm-0" in lab and CH not in lab)
    bad = hw_with()
    (bad / "attempt9").mkdir()
    (bad / "attempt9" / "session.json").write_text('{"job_round1b": {"id": "ibm-0",}')      # a hand edit's trailing comma
    lab = label(rec19, pr, hardware_run=bad)
    cases["analyze-round1b counts a session.json under hardware_run/ that cannot be read"] = (
        lab.startswith(NOT) and "cannot be read" in lab and CH not in lab)
    real_walk = R.os.walk

    def walk_locked(top, onerror=None, **kw):
        """os.walk meeting a folder it cannot list, as a folder at mode 000 is for anyone but root."""
        if onerror is not None:
            onerror(PermissionError(13, "Permission denied", str(Path(top) / "locked")))
        yield from real_walk(top, onerror=onerror, **kw)
    R.os.walk = walk_locked
    try:
        lab = label(rec19, pr, hardware_run=hw_with())
    finally:
        R.os.walk = real_walk
    cases["analyze-round1b counts a folder under hardware_run/ that cannot be listed"] = (
        lab.startswith(NOT) and "cannot be listed" in lab and CH not in lab)
    res = label(dict(rec19, local_fake=True), pr, hardware_run=hw_with(dict(job_round1b=first)), full=True)
    cases["analyze-round1b does not look in hardware_run/ for a rehearsal"] = (
        isinstance(res, dict) and res["verdict"]["status"].startswith("rehearsal")
        and res["preregistration"]["earlier_round1b_jobs"] == []
        and not any("earlier round-1b job" in d for d in res["preregistration"]["deviations"]))
    bad_ref = tmpdir()
    ref = json.loads((R._STATE["bundle_round1b"] / "reference.json").read_text())
    ref["meta"]["theta"] = [0.116298, 0.248276]
    (bad_ref / "reference.json").write_text(json.dumps(ref))
    real_b1b = R._STATE["bundle_round1b"]
    try:
        cases["analyze-round1b refuses a reference that is not the pinned circuits'"] = refused_with(
            lambda: R.main(["analyze-round1b", "--workdir", str(w19), "--bundle-round1b", str(bad_ref)]),
            "is not the reference of the pinned round 1b circuits")
    finally:
        R._STATE["bundle_round1b"] = real_b1b
    try:
        rc19 = json.loads((w19 / "round1b_counts.json").read_text())
        rc19.pop("P_ref_vac_n6")
        (w19 / "round1b_counts.json").write_text(json.dumps(rc19))
    except (OSError, ValueError, KeyError):
        pass
    cases["analyze-round1b refuses counts that lack a circuit"] = refused_with(
        lambda: R.main(["analyze-round1b", "--workdir", str(w19)]), "has no counts for P_ref_vac_n6")

    # a local job whose simulation stops is not recorded, so its folder can be used again
    w7 = tmpdir()
    R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(w7)])
    real_sampler, qir.SamplerV2 = qir.SamplerV2, StoppedSampler
    try:
        stopped = refusal(lambda: R.main(["submit-witness", "--fake", "FakeMarrakesh", "--workdir", str(w7)]))
    finally:
        qir.SamplerV2 = real_sampler
    s7 = json.loads((w7 / "session.json").read_text())
    cases["an interrupted local job is not recorded"] = (
        stopped is not None and "stopped" in stopped and not {"job_witness", "job_witness_pending"} & set(s7))
    real_sampler, qir.SamplerV2 = qir.SamplerV2, StoppedSampler
    try:
        again = refusal(lambda: R.main(["submit-witness", "--fake", "FakeMarrakesh", "--workdir", str(w7)]))
    finally:
        qir.SamplerV2 = real_sampler
    cases["the folder of an interrupted local job can be used again"] = (
        again is not None and "stopped" in again and "never recorded" not in again)
    return cases, temps


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
