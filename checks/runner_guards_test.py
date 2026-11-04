"""runner_guards_test.py -- the refined runner's safety guards, tested offline with stubs.

No network, no IBM account, nothing submitted. Each case states what must happen.

Usage: python -I checks/runner_guards_test.py <out_json>
"""

import json
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "code"))
import run_on_ibm as R  # noqa: E402


class Svc:
    def __init__(self, active, plan, pricing, broken=False):
        self.a, self.p, self.pr, self.broken = active, plan, pricing, broken

    def active_instance(self):
        return self.a

    def instances(self):
        if self.broken:
            raise RuntimeError("instance listing unavailable")
        return [dict(crn=self.a, plan=self.p, name="stub", pricing_type=self.pr)]


class BE:
    name = "ibm_stub"


class TQ:
    def depth(self, f):
        return 44


def guard(pinned, svc, allow_paid=False, allow_unverified=False, typed="yes"):
    import builtins
    R.save_session({"instance": pinned} if pinned else {})
    R.get_service = lambda: svc
    R._STATE["allow_paid"], R._STATE["allow_unverified"] = allow_paid, allow_unverified
    real_input = builtins.input
    builtins.input = lambda prompt="": typed
    try:
        R._confirm_submission("witness", ["a"], {"a": 10}, BE(), list(range(12)), [TQ()])
        return "submit"
    except SystemExit:
        return "refused"
    finally:
        builtins.input = real_input


def refused(fn):
    try:
        fn()
        return False
    except SystemExit:
        return True


def main(out):
    tmp = Path(tempfile.mkdtemp())
    R._STATE["workdir"] = tmp
    cases = {}
    cases["open plan, pinned = active, typed yes -> submit"] = guard("crn:o", Svc("crn:o", "Open", "free")) == "submit"
    cases["open plan, typed anything but yes -> not submitted"] = guard("crn:o", Svc("crn:o", "Open", "free"), typed="y") == "refused"
    cases["pay-as-you-go -> refused"] = guard("crn:o", Svc("crn:o", "Pay-As-You-Go", "paid")) == "refused"
    cases["active instance differs from pinned -> refused"] = guard("crn:o", Svc("crn:x", "Open", "free")) == "refused"
    cases["nothing pinned in session.json (even with an active default) -> refused"] = guard(None, Svc("crn:o", "Open", "free")) == "refused"
    cases["plan cannot be read -> refused"] = guard("crn:o", Svc("crn:o", None, None, broken=True)) == "refused"
    cases["plan cannot be read, --allow-unverified-plan -> submit"] = guard("crn:o", Svc("crn:o", None, None, broken=True), allow_unverified=True) == "submit"
    cases["paid plan with --allow-paid-plan -> submit"] = guard("crn:p", Svc("crn:p", "Premium", "paid"), allow_paid=True) == "submit"
    cases["there is no --yes flag"] = refused(lambda: R.main(["submit-witness", "--yes", "--workdir", str(tmp)]))

    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
    be = FakeMarrakesh()
    good = R.find_rings(be)[0][0][3]
    cases["best ring passes check_ring"] = not refused(lambda: R.check_ring(good, be))
    cases["ring with an uncoupled pair is refused"] = refused(lambda: R.check_ring(good[:6] + good[6:][::-1], be))
    cases["11-qubit ring is refused"] = refused(lambda: R.check_ring(good[:11], be))
    cases["expected cost: physics n=10 -> (172, 1032)"] = R.expected_cost("A_str_n10") == (172, 1032)
    cases["expected cost: mirror n=10 -> (344, 2064)"] = R.expected_cost("A_mirror_n10") == (344, 2064)
    cases["every round-1 circuit transpiles to its expected cost"] = not refused(
        lambda: R.transpiled_job(R.JOB_W + R.JOB_P, good, be))

    hw = (REPO / "hardware_run").resolve()
    cases["rehearsal into hardware_run/ is refused"] = refused(
        lambda: R.main(["all", "--synthetic", "--workdir", str(hw)]))
    R._STATE["workdir"] = tmp
    cases["fetch without --job is refused"] = refused(lambda: R.main(["fetch", "--workdir", str(tmp)]))

    # a synthetic verified manifest must not unlock a REAL physics submission
    w2 = Path(tempfile.mkdtemp())
    R.main(["submit-witness", "--synthetic", "--workdir", str(w2)])
    R.main(["validate", "--workdir", str(w2)])
    s = json.loads((w2 / "session.json").read_text())
    s["backend"] = "ibm_marrakesh"                       # pretend the session is now a real one
    (w2 / "session.json").write_text(json.dumps(s))
    R._STATE["fake"] = None
    cases["synthetic manifest cannot unlock real physics"] = refused(
        lambda: R.main(["submit-physics", "--workdir", str(w2)]))
    # a failed witness retires an existing manifest
    wc = json.loads((w2 / "witness_counts.json").read_text())
    wc["walk_3"] = wc["all_zeros"]                       # link 3 never fires: the suite must fail
    (w2 / "witness_counts.json").write_text(json.dumps(wc))
    R.main(["validate", "--workdir", str(w2)])
    cases["failed witness retires the old manifest"] = (not (w2 / "manifest_verified.json").exists()
                                                       and any(w2.glob("manifest_verified.json.retired-*")))
    # export-isa: transpiles both jobs, writes their ISA circuits, submits nothing
    w3 = Path(tempfile.mkdtemp())
    R.main(["rings", "--fake", "FakeMarrakesh", "--workdir", str(w3)])
    R.main(["export-isa", "--fake", "FakeMarrakesh", "--workdir", str(w3)])
    sess = json.loads((w3 / "session.json").read_text())
    cases["export-isa writes all 15 + 26 ISA circuits and submits nothing"] = (
        len(list((w3 / "isa_qasm_witness").glob("*.qasm"))) == 15
        and len(list((w3 / "isa_qasm_physics").glob("*.qasm"))) == 26
        and not any(k.startswith("job_") for k in sess))
    ok = all(cases.values())
    Path(out).write_text(json.dumps(dict(cases=cases, passed=ok), indent=1))
    for k, v in cases.items():
        print(("ok    " if v else "FAIL  ") + k)
    print("runner guards:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
