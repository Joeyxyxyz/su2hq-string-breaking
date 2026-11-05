"""runner_guards_test.py -- the refined runner's safety guards, tested offline with stubs.

No network, no IBM account, nothing submitted to IBM. Socket connections, sends and name lookups
are blocked, and the IBM service is a stub that fails loudly if a case reaches it unexpectedly. Each refusal case checks which refusal
fired, so that removing one check cannot hide behind another. The fake-backend cases run small
local jobs on qiskit-aer, in temporary folders that are removed when every case passes.

Usage: python -I checks/runner_guards_test.py <out_json>
"""

import builtins
import io
import json
import shutil
import socket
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

    def tmpdir():
        d = Path(tempfile.mkdtemp(prefix="guards-"))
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
    w2 = tmpdir()
    R.main(["submit-witness", "--synthetic", "--workdir", str(w2)])
    R.main(["validate", "--workdir", str(w2)])
    s = json.loads((w2 / "session.json").read_text())
    s["backend"] = "ibm_marrakesh"                       # pretend the session is now a real one
    (w2 / "session.json").write_text(json.dumps(s))
    R._STATE["fake"] = None
    cases["synthetic manifest cannot unlock real physics"] = refused_with(
        lambda: R.main(["submit-physics", "--workdir", str(w2)]), "REFUSED (R2): the verified manifest is not from")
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
        and not any(k.startswith("job_") for k in sess))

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

    # a local job whose simulation stops is not recorded, so its folder can be used again
    import qiskit_ibm_runtime as qir
    w7 = tmpdir()
    R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(w7)])
    real_sampler, qir.SamplerV2 = qir.SamplerV2, StoppedSampler
    try:
        stopped = refusal(lambda: R.main(["submit-witness", "--fake", "FakeMarrakesh", "--workdir", str(w7)]))
    finally:
        qir.SamplerV2 = real_sampler
    cases["an interrupted local job is not recorded"] = (
        stopped is not None and "stopped" in stopped
        and "job_witness" not in json.loads((w7 / "session.json").read_text()))
    return cases, temps


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
