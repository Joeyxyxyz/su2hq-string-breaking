"""
measurement_manifest.py -- register integrity discipline.

Born from lessons learned the hard way on IBM hardware (2025 runs):
  * transpiler remaps virtual->physical qubits (observed: 0->49, 32->48);
    reasoning about physical indices after routing scrambles attribution
  * padded classical registers (34-bit hex with 8 live bits) silently
    poison any statistic computed over the raw integer
  * full-lattice readout at scale collapsed to all-1s; subset measurement
    of only the needed qubits is the default policy
  * endianness assumptions are never trusted -- they are MEASURED

RULES enforced by this module:
  R1. Every hardware job carries a MeasurementManifest: an explicit
      clbit -> (virtual qubit, lattice link) map, plus device metadata.
  R2. Decoding REFUSES to parse counts unless the manifest's bit order
      has been empirically verified by the witness suite in the same
      session (same backend, same transpilation settings).
  R3. Witness suite runs BEFORE any physics circuit:
        W0 'all_zeros'  -- prepare nothing, measure: dominant outcome must
                           decode to all links = 0 (readout-error tolerance)
        W1 'walk_k'     -- X on exactly one lattice link k, measure: the
                           dominant outcome must decode to link k = 1 and
                           all others 0, for EVERY measured link k
      W1 across all links uniquely determines the clbit<->link map and the
      string bit order; any mismatch is a hard failure with a report.
  R4. Only the qubits in the manifest are measured (subset measurement).
      Statistics are computed from decoded per-link bits, never from the
      raw integer value of the register.

The module is stack-agnostic: it consumes counts as {bitstring|hex: int}.
A qiskit adapter can emit the witness circuits from the same spec.
"""

from __future__ import annotations
import json
import time
from dataclasses import dataclass, field, asdict


# ----------------------------------------------------------------------
# manifest
# ----------------------------------------------------------------------

@dataclass
class MeasurementManifest:
    device: str                     # e.g. 'ibm_marrakesh'
    creg_name: str                  # e.g. 'c'
    n_clbits: int                   # width of the classical register
    # clbit index -> lattice link index (the only mapping physics cares about)
    clbit_to_link: dict = field(default_factory=dict)
    # bookkeeping: clbit -> virtual qubit at submission time (optional but
    # recorded so the transpiler's physical remap can be audited later)
    clbit_to_virtual: dict = field(default_factory=dict)
    # 'index_from_right' (qiskit little-endian string convention) or
    # 'index_from_left'; None until measured by the witness suite
    bit_order: str | None = None
    verified: bool = False
    verified_at: str | None = None
    notes: str = ""

    # -- serialization -------------------------------------------------
    def to_json(self) -> str:
        d = asdict(self)
        d["clbit_to_link"] = {str(k): v for k, v in self.clbit_to_link.items()}
        d["clbit_to_virtual"] = {str(k): v for k, v in self.clbit_to_virtual.items()}
        return json.dumps(d, indent=2)

    @staticmethod
    def from_json(s: str) -> "MeasurementManifest":
        d = json.loads(s)
        d["clbit_to_link"] = {int(k): v for k, v in d["clbit_to_link"].items()}
        d["clbit_to_virtual"] = {int(k): v for k, v in d["clbit_to_virtual"].items()}
        return MeasurementManifest(**d)

    @property
    def links(self):
        return sorted(self.clbit_to_link.values())


# ----------------------------------------------------------------------
# decoding (refuses without verification)
# ----------------------------------------------------------------------

class UnverifiedManifestError(RuntimeError):
    pass


def _key_to_bits(key: str, n: int, bit_order: str) -> list[int]:
    """Normalize a counts key (binary string, possibly space-separated, or
    0x-hex) to a list bits[clbit_index]."""
    k = key.replace(" ", "")
    if k.startswith("0x") or k.startswith("0X"):
        val = int(k, 16)
        return [(val >> i) & 1 for i in range(n)]  # integer bit i == clbit i
    if len(k) < n:
        k = k.zfill(n)
    if len(k) != n:
        raise ValueError(f"key '{key}' has {len(k)} bits, expected {n}")
    if bit_order == "index_from_right":
        return [int(k[n - 1 - i]) for i in range(n)]
    elif bit_order == "index_from_left":
        return [int(k[i]) for i in range(n)]
    raise ValueError(f"unknown bit_order {bit_order!r}")


def decode_counts(counts: dict, manifest: MeasurementManifest,
                  _witness_mode: bool = False) -> dict:
    """{key: shots} -> {frozen per-link tuple: shots}, keyed by link order
    manifest.links. Refuses if the manifest is unverified (R2), except in
    witness mode (used by the verifier itself)."""
    if not _witness_mode and not manifest.verified:
        raise UnverifiedManifestError(
            "Manifest not verified: run the witness suite before decoding "
            "physics data (rule R2).")
    bit_order = manifest.bit_order or "index_from_right"
    links = manifest.links
    link_of = manifest.clbit_to_link
    out: dict = {}
    for key, shots in counts.items():
        bits = _key_to_bits(key, manifest.n_clbits, bit_order)
        tup = tuple(bits[cb] for cb in sorted(link_of, key=lambda c: link_of[c])
                    ) if False else None
        # explicit: order by link index
        by_link = {}
        for cb, ln in link_of.items():
            by_link[ln] = bits[cb]
        tup = tuple(by_link[ln] for ln in links)
        out[tup] = out.get(tup, 0) + shots
    return out


def link_marginals(counts: dict, manifest: MeasurementManifest) -> dict:
    """Per-link <bit> expectation values."""
    dec = decode_counts(counts, manifest)
    tot = sum(dec.values())
    links = manifest.links
    acc = {ln: 0 for ln in links}
    for tup, shots in dec.items():
        for i, ln in enumerate(links):
            acc[ln] += tup[i] * shots
    return {ln: acc[ln] / tot for ln in links}


def charge_profile_from_counts(counts: dict, manifest: MeasurementManifest,
                               pbc: bool = True) -> dict:
    """<C_x> = P(bit_x != bit_{x+1}) from decoded shots (diagonal observable).
    Returns {x: value} over consecutive link pairs present in the manifest."""
    dec = decode_counts(counts, manifest)
    tot = sum(dec.values())
    links = manifest.links
    pos = {ln: i for i, ln in enumerate(links)}
    pairs = []
    for ln in links:
        nxt = links[0] if (pbc and ln == links[-1]) else ln + 1
        if nxt in pos:
            pairs.append((ln, nxt))
    acc = {p[0]: 0 for p in pairs}
    for tup, shots in dec.items():
        for a, b in pairs:
            if tup[pos[a]] != tup[pos[b]]:
                acc[a] += shots
    return {a: acc[a] / tot for a, _ in pairs}


# ----------------------------------------------------------------------
# witness suite (R3)
# ----------------------------------------------------------------------

def witness_plan(manifest: MeasurementManifest) -> list[dict]:
    """Hardware-agnostic spec of the witness circuits to run, in order.
    Each entry: {'name', 'x_on_links': [...]}. An adapter turns these into
    backend circuits with the SAME measure instructions as the physics
    circuits (same qubits, same creg)."""
    plan = [{"name": "all_zeros", "x_on_links": []}]
    for ln in manifest.links:
        plan.append({"name": f"walk_{ln}", "x_on_links": [ln]})
    return plan


def validate_witness(results: dict, manifest: MeasurementManifest,
                     tol: float = 0.15) -> dict:
    """results: {witness_name: counts}. Determines the bit order empirically,
    checks every walk lands on its manifest-mapped link, and (on success)
    marks the manifest verified. Returns a full report either way.

    Decision criterion is PER-LINK MARGINALS, not joint outcomes: for walk_k,
    <bit_k> must exceed 1-tol and every other <bit_j> stay below tol. This is
    the scalable form -- a joint-outcome criterion fails spuriously at large N
    (e.g. 1% per-bit readout error gives only 0.99^104 = 35% joint fidelity
    on 104 qubits even when every mapping is correct).

    tol: per-bit readout-error tolerance (0.15 is generous for X + measure)."""
    report = {"checks": [], "passed": False, "bit_order": None}

    def marginals(dec, links):
        tot = sum(dec.values())
        acc = {ln: 0 for ln in links}
        for tup, shots in dec.items():
            for i, ln in enumerate(links):
                acc[ln] += tup[i] * shots
        return {ln: acc[ln] / tot for ln in links}

    for order in ("index_from_right", "index_from_left"):
        trial = MeasurementManifest(**{**asdict(manifest)})
        trial.clbit_to_link = dict(manifest.clbit_to_link)
        trial.clbit_to_virtual = dict(manifest.clbit_to_virtual)
        trial.bit_order = order
        links = trial.links
        ok = True
        checks = []
        # W0: all marginals near zero
        if "all_zeros" not in results:
            return {**report, "error": "missing all_zeros witness"}
        m = marginals(decode_counts(results["all_zeros"], trial,
                                    _witness_mode=True), links)
        worst = max(m.values())
        good = worst <= tol
        checks.append(("all_zeros", good, f"max marginal={worst:.3f}"))
        ok &= good
        # W1 walks: exactly link k hot, everything else cold
        for ln in links:
            name = f"walk_{ln}"
            if name not in results:
                return {**report, "error": f"missing witness {name}"}
            m = marginals(decode_counts(results[name], trial,
                                        _witness_mode=True), links)
            hot = m[ln]
            cold = max(v for l2, v in m.items() if l2 != ln)
            good = hot >= 1 - tol and cold <= tol
            checks.append((name, good, f"<bit_{ln}>={hot:.3f} "
                           f"max other={cold:.3f}"))
            ok &= good
        if ok:
            manifest.bit_order = order
            manifest.verified = True
            manifest.verified_at = time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                 time.gmtime())
            report.update(passed=True, bit_order=order, checks=checks)
            return report
        report["checks"].append((order, checks))
    report["error"] = ("witness suite failed under both bit orders: "
                       "the clbit->link map itself is wrong; audit the "
                       "measure instructions before proceeding")
    return report


# ----------------------------------------------------------------------
# self-test: simulate the failure modes we actually hit in 2025
# ----------------------------------------------------------------------

def _selftest():
    import random
    random.seed(7)
    N = 8
    # a scrambled but honest mapping: clbit i measures link perm[i]
    perm = [3, 0, 6, 1, 7, 2, 5, 4]
    man = MeasurementManifest(
        device="selftest", creg_name="c", n_clbits=N,
        clbit_to_link={i: perm[i] for i in range(N)},
        clbit_to_virtual={i: 100 + perm[i] for i in range(N)},
        notes="self-test manifest")

    def fake_counts(link_bits, shots=4000, eps=0.02, order="index_from_right"):
        """Backend emitting qiskit-style strings with small readout error."""
        cnt = {}
        for _ in range(shots):
            bits = [0] * N
            for cb in range(N):
                b = link_bits[man.clbit_to_link[cb]]
                if random.random() < eps:
                    b ^= 1
                bits[cb] = b
            if order == "index_from_right":
                key = "".join(str(bits[N - 1 - i]) for i in range(N))
            else:
                key = "".join(str(bits[i]) for i in range(N))
            cnt[key] = cnt.get(key, 0) + 1
        return cnt

    # R2: decoding before verification must refuse
    try:
        decode_counts(fake_counts([0] * N), man)
        raise AssertionError("R2 violated: decoded without verification")
    except UnverifiedManifestError:
        print("R2 ok: refuses to decode unverified data")

    # witness suite, correct backend convention
    res = {"all_zeros": fake_counts([0] * N)}
    for ln in man.links:
        lb = [0] * N
        lb[ln] = 1
        res[f"walk_{ln}"] = fake_counts(lb)
    rep = validate_witness(res, man)
    assert rep["passed"] and rep["bit_order"] == "index_from_right", rep
    print(f"witness suite ok: bit_order={rep['bit_order']} "
          f"({len(rep['checks'])} checks passed)")

    # physics decode after verification
    lb = [0] * N
    lb[2] = lb[3] = lb[4] = 1  # a 3-link string
    marg = link_marginals(fake_counts(lb), man)
    prof = charge_profile_from_counts(fake_counts(lb), man)
    assert marg[3] > 0.9 and marg[0] < 0.1
    assert prof[1] > 0.9 and prof[4] > 0.9 and prof[6] < 0.1
    print("decode ok: string on links (2,3,4) -> boundaries at x=1 and x=4")

    # sabotage: manifest claims wrong map -> suite must fail under BOTH orders
    bad = MeasurementManifest(
        device="selftest", creg_name="c", n_clbits=N,
        clbit_to_link={i: (perm[i] + 1) % N for i in range(N)})
    res_bad = {"all_zeros": fake_counts([0] * N)}
    for ln in bad.links:
        lb = [0] * N
        lb[ln] = 1
        res_bad[f"walk_{ln}"] = fake_counts(lb)
    rep2 = validate_witness(res_bad, bad)
    assert not rep2["passed"]
    print("sabotage ok: wrong clbit->link map rejected under both bit orders")
    print("ALL SELF-TESTS PASSED")


if __name__ == "__main__":
    _selftest()
