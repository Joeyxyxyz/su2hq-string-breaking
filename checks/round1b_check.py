"""round1b_check.py -- checks of round 1b's hardware path, without a QPU.

  1. pins: the bundle's 26 job circuits have the sha256 that paper_protocol.py pins and the runner
     sends; their listing hash is the circuits_sha256 of the pre-registration; the 15 witness
     circuits are byte-identical to round 1's bundle/qasm/
  2. pre-registration: the draft's parameter block is the one the runner implements, and its table
     of exact values equals reference.json to the 3 decimals printed
  3. ODR is exact where it should be: with exact outcome probabilities (no sampling), global
     depolarizing noise and independent readout errors that differ between 0 and 1 and from link to
     link, the runner's analysis returns the exact profile at every site and time
  4. perfect device: noiseless circuits sampled at the job's shots pass the rule in every seed
  5. faithful noisy device: global depolarizing noise (keep factors 0.80, 0.65, 0.55 at t = 1, 2, 3,
     between the lowest and the median of the FakeMarrakesh rehearsals' at x = 5..8) and the readout
     errors of part 3,
     which the analysis removes exactly up to sampling: how often the rule passes at 8000, 16000 and
     32000 shots. Then, at 8000 and at 16000 shots, what the rule can tell apart: that device, one
     whose mitigated values are off from exact as the paper's published ibm_torino values are off
     from its classical column, and one 1.5 times as far off, under the drafted rule (0.06) and two
     alternatives (0.04, the paper's largest deviation rounded up; 0.04 plus twice the per-site
     sampling error)
  6. coherent under-rotation: every Trotter angle 5%, 10% or 15% short, in the physics and the reference
     circuits alike. The reference still returns to its initial state, so ODR does not see it; the
     rule must. Without other noise, and with part 5's noise at the job's shots
  7. the rule's edge cases: a site without an ODR value fails; a deviation of exactly the tolerance passes
  8. the budget, and the paper's published hardware data under the rule

Every circuit is the runner's own (paper_protocol.build_all); every estimate is the runner's
(run_on_ibm.r1b_readout, r1b_estimates, r1b_rule). Nothing is sent anywhere.

Usage: python -I checks/round1b_check.py <round1b_bundle> <round1_bundle> <out_json> [--seeds 200]
"""

import argparse
import hashlib
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "code"))

import paper_protocol as PP  # noqa: E402
import run_on_ibm as R  # noqa: E402

N = PP.N
NAMES = [nm for nm in R.JOB_1B if nm.startswith("P_")]
ALL = np.array([[(i >> l) & 1 for l in range(N)] for i in range(1 << N)])     # outcome i -> bits by link
KEEP = {2: 0.80, 4: 0.65, 6: 0.55, 8: 0.45, 10: 0.38, 12: 0.32}
E0 = np.array([0.004 + 0.0005 * l for l in range(N)])        # P(read 1 | 0), by link
E1 = np.array([0.015 + 0.002 * l for l in range(N)])         # P(read 0 | 1), by link


def probs_of(circs):
    from qiskit.quantum_info import Statevector
    return {nm: np.abs(Statevector.from_int(0, 2 ** N).evolve(circs[nm].remove_final_measurements(inplace=False)).data) ** 2
            for nm in NAMES}


def readout(p, e0, e1):
    """Outcome probabilities after independent readout errors e0 = P(1|0), e1 = P(0|1) per link."""
    t = p.reshape((2,) * N)
    for l in range(N):
        m = np.array([[1 - e0[l], e1[l]], [e0[l], 1 - e1[l]]])
        t = np.moveaxis(np.tensordot(m, t, axes=([1], [N - 1 - l])), 0, N - 1 - l)
    return t.reshape(-1)


def cal_probs(e0, e1):
    z, o = np.zeros(1 << N), np.zeros(1 << N)
    z[0], o[-1] = 1.0, 1.0
    return readout(z, e0, e1), readout(o, e0, e1)


def device(prob, keep=None, readout_errors=True):
    """name -> outcome probabilities on a device with global depolarizing noise (1 - keep[n] of the
    state replaced by the maximally mixed one, at the circuit's n) and the readout errors E0, E1."""
    e0, e1 = (E0, E1) if readout_errors else (np.zeros(N), np.zeros(N))
    out = {}
    for nm, p in prob.items():
        k = 1.0 if keep is None else keep[int(nm.rsplit("_n", 1)[1])]
        out[nm] = readout(k * p + (1 - k) / p.size, e0, e1)
    out["cal_0"], out["cal_1"] = cal_probs(e0, e1)
    return out


def estimates_of(dev_p, shots=None, rng=None):
    """The runner's point estimates from exact probabilities (shots None) or from a multinomial sample."""
    data, w = {}, {}
    for nm, p in dev_p.items():
        if shots is None:
            data[nm], w[nm] = (ALL, p), p
        else:
            c = rng.multinomial(shots, p / p.sum()).astype(float)
            keep = c > 0
            data[nm], w[nm] = (ALL[keep], c[keep]), c[keep]
    return R.r1b_estimates(data, w, *R.r1b_readout(data, w))


def rule_all(est, ref):
    rows = {}
    for n in R.R1B_GATED_STEPS:
        worst, ok = R.r1b_rule(est[n]["odr"], ref["arm_P"][str(n)]["subtracted"])
        rows[f"t={n * PP.DT:.1f}"] = dict(max_abs_dev=worst, within=ok)
    return rows, all(r["within"] for r in rows.values())


BACKEND_NAME = r"[A-Za-z0-9][A-Za-z0-9_.-]*"     # a backend's name: one word, as ibm_marrakesh


def in_block(lines):
    """For each line, whether it lies inside the round1b-parameters block (its fences excluded)."""
    out, inb = [], False
    for ln in lines:
        if ln == "```round1b-parameters":
            inb = True
            out.append(False)
        elif inb and ln == "```":
            inb = False
            out.append(False)
        else:
            out.append(inb)
    return out


def prereg_table(text):
    """The rows '| 1.0 | +0.123 | ... |' of the pre-registration's exact-value table."""
    rows = {}
    for m in re.finditer(r"^\| (\d\.\d) \| ([^|]+)\| ([^|]+)\| ([^|]+)\| ([^|]+)\|$", text, flags=re.M):
        try:
            rows[m.group(1)] = [float(m.group(i).strip()) for i in range(2, 6)]
        except ValueError:
            pass
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle")
    ap.add_argument("round1_bundle")
    ap.add_argument("out")
    ap.add_argument("--seeds", type=int, default=200)
    a = ap.parse_args()
    t0 = time.time()
    b = Path(a.bundle)
    ref = json.loads((b / "reference.json").read_text())
    rep = {}

    # 1. pins
    files = {nm: hashlib.sha256((b / "qasm" / f"{nm}.qasm").read_bytes()).hexdigest() for nm in R.JOB_1B}
    witness_same = {nm: (b / "qasm" / f"{nm}.qasm").read_bytes() == (Path(a.round1_bundle) / "qasm" / f"{nm}.qasm").read_bytes()
                    for nm in PP.JOB_W}
    rep["pins"] = dict(job_circuits=len(files), match=sum(files[nm] == PP.QASM_SHA256[nm] for nm in R.JOB_1B),
                       runner_pins_are_paper_protocol_pins=R.QASM_SHA256_1B == PP.QASM_SHA256,
                       circuits_sha256=PP.circuits_sha256(files),
                       circuits_sha256_of_pins=PP.circuits_sha256(),
                       witness_circuits_identical_to_round1=sum(witness_same.values()), witness_circuits=len(witness_same),
                       inventory_job_P_is_runner_job=json.loads((b / "inventory.json").read_text())["job_P"] == R.JOB_1B)
    pins_ok = (rep["pins"]["match"] == 26 and rep["pins"]["runner_pins_are_paper_protocol_pins"]
               and rep["pins"]["circuits_sha256"] == rep["pins"]["circuits_sha256_of_pins"]
               and rep["pins"]["witness_circuits_identical_to_round1"] == 15 and rep["pins"]["inventory_job_P_is_runner_job"])

    # 2. pre-registration
    info = R.read_prereg_1b()
    # the bytes as the runner reads them (no newline translation), so that a CRLF copy fails here as there
    text = Path(R._STATE["prereg_round1b"]).read_bytes().decode("utf-8", errors="replace") if info["exists"] else ""
    tab = prereg_table(text)
    want = {f"{n * PP.DT:.1f}": [round(ref["arm_P"][str(n)]["subtracted"][x], 3) for x in R.R1B_SITES]
            for n in R.R1B_GATED_STEPS}
    param_problems = [p for p in info["problems"] if p not in (info["status_problem"], info["git_problem"])]
    lines = text.split("\n")
    # the file outside its status line and its backend's name (one name, as the runner reads the value), which
    # adoption may change without a new run
    blank = [("backend: " if b and ln.startswith("backend: ") and re.fullmatch(BACKEND_NAME, ln[9:].rstrip()) else ln)
             for ln, b in zip(lines, in_block(lines))]
    rep["preregistration"] = dict(
        path=info["path"], status=info["status"], backend=info["backend"], parameter_problems=param_problems,
        expected_parameters=R.prereg_1b_parameters(), sha256=info["sha256"],
        sha256_outside_line_3=hashlib.sha256("\n".join(lines[:2] + lines[3:]).encode()).hexdigest() if text else None,
        sha256_outside_line_3_and_backend=(hashlib.sha256("\n".join(blank[:2] + blank[3:]).encode()).hexdigest()
                                           if text else None),
        other_problems=[p for p in info["problems"] if p not in param_problems],
        table=tab, table_expected=want, table_ok=all(tab.get(t) == v for t, v in want.items()) and len(tab) == len(want))
    prereg_ok = info["exists"] and not param_problems and rep["preregistration"]["table_ok"] and info["backend"] is not None

    # 3. ODR exact under global depolarizing and readout error, with exact probabilities
    circs = PP.build_all(PP.THETA_PAPER_L6)
    prob = probs_of(circs)
    est = estimates_of(device(prob, KEEP))
    exact_dev = max(float(np.nanmax(np.abs(est[n]["odr"] - np.array(ref["arm_P"][str(n)]["subtracted"])))) for n in PP.STEPS)
    raw_dev = max(float(np.max(np.abs(est[n]["raw"] - np.array(ref["arm_P"][str(n)]["subtracted"])))) for n in PP.STEPS)
    keep_dev = max(float(np.max(np.abs(est[n][k] - KEEP[n]))) for n in PP.STEPS for k in ("keep_str", "keep_vac"))
    dk = device(prob, KEEP)
    dd, dw = {nm: (ALL, p) for nm, p in dk.items()}, dict(dk)
    swapped = R.r1b_estimates(dd, dw, *reversed(R.r1b_readout(dd, dw)))
    swap_dev = max(float(np.nanmax(np.abs(swapped[n]["odr"] - np.array(ref["arm_P"][str(n)]["subtracted"]))))
                   for n in PP.STEPS)
    rep["odr_exact_under_global_depolarizing"] = dict(
        keep=KEEP, readout_p1_given_0=E0.tolist(), readout_p0_given_1=E1.tolist(),
        max_abs_odr_minus_exact=exact_dev, max_abs_raw_minus_exact=raw_dev, max_abs_keep_minus_set=keep_dev,
        max_abs_odr_minus_exact_with_e0_e1_swapped=swap_dev,
        note="exact outcome probabilities, no sampling; reference.json is rounded to 6 decimals. Swapping the two "
             "readout error vectors must make it wrong: the test can see an e0/e1 mix-up")
    odr_ok = exact_dev <= 2e-6 and keep_dev <= 1e-9 and swap_dev > 1e-3

    # 4.-5. sampled devices
    exact = {n: np.array(ref["arm_P"][str(n)]["subtracted"]) for n in R.R1B_GATED_STEPS}
    sites = list(R.R1B_SITES)

    def sample(dev_p, shots, runs, seed):
        """Signed deviations D_odr - D_exact at x = 5..8, t = 1, 2, 3 (runs x 3 x 4) of independent samples
        drawn from one generator with this seed; and how many runs the drafted rule (r1b_rule) passes."""
        rng = np.random.default_rng(seed)
        out, passed = np.empty((runs, len(R.R1B_GATED_STEPS), len(sites))), 0
        for i in range(runs):
            est = estimates_of(dev_p, shots, rng)
            passed += all(R.r1b_rule(est[n]["odr"], exact[n])[1] for n in R.R1B_GATED_STEPS)
            for j, n in enumerate(R.R1B_GATED_STEPS):
                out[i, j] = (est[n]["odr"] - exact[n])[sites]
        return out, passed

    def summary(devs, passed, shots, seed):
        worst = np.max(np.where(np.isnan(devs), np.inf, np.abs(devs)), axis=2)
        ts = [f"t={n * PP.DT:.1f}" for n in R.R1B_GATED_STEPS]
        return dict(shots=shots, runs=len(devs), seed=seed, passed=int(passed), pass_rate=passed / len(devs),
                    median_max_abs_dev={t: float(np.median(worst[:, j])) for j, t in enumerate(ts)},
                    p95_max_abs_dev={t: float(np.percentile(worst[:, j], 95)) for j, t in enumerate(ts)})

    devs, ok = sample(device(prob, readout_errors=False), PP.SHOTS["physics"], 20, 1)
    rep["perfect_device"] = summary(devs, ok, PP.SHOTS["physics"], 1)
    shots_ok = (PP.SHOTS["cal"] == PP.SHOTS["physics"]
                and (PP.SHOTS["witness"], PP.SHOTS["witness_cal"]) == (R.SHOTS["witness"], R.SHOTS["cal"]))
    faithful = device(prob, KEEP)
    runs = {8000: 2 * a.seeds, 16000: 2 * a.seeds, 32000: a.seeds}
    by_shots, devs_at = [], {}
    for k, sh in enumerate((8000, 16000, 32000)):
        devs, ok = sample(faithful, sh, runs[sh], 1001 + 1000 * k)
        by_shots.append(summary(devs, ok, sh, 1001 + 1000 * k))
        devs_at[sh] = devs
    rep["faithful_noisy_device"] = dict(keep=KEEP, readout="as in odr_exact_under_global_depolarizing",
                                        by_shots=by_shots)
    # what the rule can tell apart: fixed biases added to the faithful device's deviations
    tables = json.loads((REPO / "reference_paper" / "ciavarella2025_appendixB_tables.json").read_text())["twelve_sites"]
    paper_bias = np.array([[tables[f"{n * PP.DT:.1f}"][x]["ibm"] - tables[f"{n * PP.DT:.1f}"][x]["classical"]
                            for x in sites] for n in R.R1B_GATED_STEPS])
    tell = {}
    for sh in (8000, 16000):
        dv = devs_at[sh]
        sd = np.nanstd(dv, axis=0)                        # the sampling error per site and time, across runs
        rules = {f"drafted: |D - D_exact| <= {R.R1B_TOL}": lambda d: np.abs(d) <= R.R1B_TOL + 1e-12,
                 "alternative: |D - D_exact| <= 0.04": lambda d: np.abs(d) <= 0.04 + 1e-12,
                 "alternative: |D - D_exact| <= 0.04 + 2 sigma": lambda d, sd=sd: np.abs(d) <= 0.04 + 2 * sd + 1e-12}
        table = {}
        x8t3 = np.zeros_like(paper_bias)
        x8t3[2, 3] = 0.008                               # the paper's own error at t = 3, x = 8, the point that decides
        t1x3 = paper_bias.copy()
        t1x3[0] *= 3
        delta = np.max(np.abs(paper_bias), axis=1)[:, None] * np.ones_like(paper_bias)
        for dname, bias in (("exact, faithful noise", 0 * paper_bias), ("as far off as the paper's data", paper_bias),
                            ("1.5 times as far off", 1.5 * paper_bias),
                            ("the paper's, t = 3 x = 8 one error closer to exact", paper_bias + x8t3),
                            ("the paper's, t = 3 x = 8 one error further off", paper_bias - x8t3),
                            ("the paper's delta(t) at every gated site", delta),
                            ("the paper's, t = 1 three times as far off", t1x3)):
            d = dv + bias
            table[dname] = {rn: float(np.mean(np.all(np.where(np.isnan(d), False, f(d)), axis=(1, 2))))
                            for rn, f in rules.items()}
        tell[str(sh)] = dict(runs=len(dv), pass_rate=table,
                             sampling_error_sites_5to8={f"t={n * PP.DT:.1f}": [round(x, 4) for x in sd[j]]
                                                        for j, n in enumerate(R.R1B_GATED_STEPS)})
    rep["what_the_rule_tells_apart"] = dict(
        by_shots=tell, paper_deviation_sites_5to8={f"t={n * PP.DT:.1f}": [round(x, 4) for x in paper_bias[j]]
                                                   for j, n in enumerate(R.R1B_GATED_STEPS)},
        note="biases are the paper's ibm_torino minus its classical column at x = 5..8, added to the deviations of the "
             "faithful device; sigma is the per-site spread of those deviations across runs, standing in for each run's "
             "bootstrap error")

    # 6. coherent under-rotation of every Trotter angle (physics and reference circuits alike)
    rot = {}
    for f in (0.95, 0.90, 0.85):
        real_dt = PP.DT
        try:
            PP.DT = real_dt * f
            pr = probs_of(PP.build_all(PP.THETA_PAPER_L6))
        finally:
            PP.DT = real_dt
        e = estimates_of(device(pr, readout_errors=False))
        rows, ok = rule_all(e, ref)
        dn, okn = sample(device(pr, KEEP), PP.SHOTS["physics"], a.seeds, 5001)
        rot[f"{f:.2f}"] = dict(exact_probabilities=dict(by_time=rows, passes=ok,
                                                       max_abs_keep_minus_1=max(float(np.max(np.abs(e[n][k] - 1)))
                                                                                for n in R.R1B_GATED_STEPS
                                                                                for k in ("keep_str", "keep_vac"))),
                               sampled_with_faithful_noise=summary(dn, okn, PP.SHOTS["physics"], 5001))
    rep["coherent_under_rotation"] = rot

    # 7. the rule's edge cases
    ex0 = np.array(ref["arm_P"]["2"]["subtracted"])
    nan6 = ex0.copy()
    nan6[6] = np.nan
    at_tol = ex0.copy()
    at_tol[7] += R.R1B_TOL
    over = ex0.copy()
    over[5] -= R.R1B_TOL + 0.0001
    far = ex0.copy()
    far[2] += 0.5                                   # outside x = 5..8: not gated
    edge = dict(site_without_value=R.r1b_rule(nan6, ex0)[1], exactly_at_tolerance=R.r1b_rule(at_tol, ex0)[1],
                just_over=R.r1b_rule(over, ex0)[1], outside_gated_sites=R.r1b_rule(far, ex0)[1])
    rep["rule_edge_cases"] = edge
    edge_ok = edge == dict(site_without_value=False, exactly_at_tolerance=True, just_over=False, outside_gated_sites=True)

    # 8. budget, and the paper's data under the rule
    spr = max(64, math.ceil(PP.SHOTS["physics"] / 32))
    paper = {}
    for n in R.R1B_GATED_STEPS:
        rows = tables[f"{n * PP.DT:.1f}"]
        worst, ok = R.r1b_rule([r["ibm"] for r in rows], [r["classical"] for r in rows])
        worst_x, _ = R.r1b_rule([r["ibm"] for r in rows], ref["arm_P"][str(n)]["subtracted"])
        paper[f"t={n * PP.DT:.1f}"] = dict(max_abs_dev=worst, within=ok, max_abs_dev_from_this_exact=worst_x)
    rep["budget"] = dict(shots=PP.SHOTS, executions_witness=PP.executions("witness"), executions_round1b=PP.executions("physics"),
                         quick_seconds_witness=round(PP.quick_seconds("witness"), 1),
                         quick_seconds_round1b=round(PP.quick_seconds("physics"), 1),
                         twirling=dict(shots_per_randomization=spr, randomizations=math.ceil(PP.SHOTS["physics"] / spr),
                                       executed=spr * math.ceil(PP.SHOTS["physics"] / spr),
                                       note="qiskit-ibm-runtime 0.51 defaults for this many shots"))
    rep["paper_ibm_torino_under_the_rule"] = paper
    rep["passed"] = bool(pins_ok and prereg_ok and odr_ok and shots_ok and edge_ok
                         and rep["perfect_device"]["pass_rate"] == 1.0)
    rep["parts"] = dict(pins=pins_ok, preregistration=prereg_ok, odr_exact=odr_ok, shots=shots_ok, rule_edge_cases=edge_ok,
                        perfect_device=rep["perfect_device"]["pass_rate"] == 1.0)
    rep["elapsed_s"] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps(rep, indent=1))

    p = rep["pins"]
    print(f"pins: {p['match']}/26 job circuits match; circuits_sha256 {p['circuits_sha256']}; witness circuits "
          f"identical to round 1's: {p['witness_circuits_identical_to_round1']}/15 -> {'ok' if pins_ok else 'FAIL'}")
    q = rep["preregistration"]
    print(f"pre-registration {q['path']}: status {q['status']}, backend {q['backend']}, parameter problems "
          f"{q['parameter_problems'] or 'none'}, table {'ok' if q['table_ok'] else 'MISMATCH'} -> "
          f"{'ok' if prereg_ok else 'FAIL'}; not gated here: {q['other_problems'] or 'nothing'}")
    o = rep["odr_exact_under_global_depolarizing"]
    print(f"ODR with exact probabilities, global depolarizing and link-dependent readout errors: max |ODR - exact| "
          f"{o['max_abs_odr_minus_exact']:.1e} (raw {o['max_abs_raw_minus_exact']:.3f}; with e0 and e1 swapped "
          f"{o['max_abs_odr_minus_exact_with_e0_e1_swapped']:.3f}) -> {'ok' if odr_ok else 'FAIL'}")
    pd = rep["perfect_device"]
    print(f"perfect device, {pd['shots']} shots: {pd['passed']}/{pd['runs']} pass; median max|dev| "
          + ", ".join(f"{t} {v:.3f}" for t, v in pd["median_max_abs_dev"].items()))
    for r in rep["faithful_noisy_device"]["by_shots"]:
        print(f"faithful noisy device, {r['shots']} shots: {r['passed']}/{r['runs']} pass; 95th percentile max|dev| "
              + ", ".join(f"{t} {v:.3f}" for t, v in r["p95_max_abs_dev"].items()))
    for sh, wt in rep["what_the_rule_tells_apart"]["by_shots"].items():
        print(f"what the rule tells apart at {sh} shots ({wt['runs']} runs), pass rates:")
        for dname, rates in wt["pass_rate"].items():
            print(f"  {dname:32s} " + "; ".join(f"{rn.split(': ')[1]} {v:.2f}" for rn, v in rates.items()))
    for f, r in rot.items():
        ex, sn = r["exact_probabilities"], r["sampled_with_faithful_noise"]
        print(f"every Trotter angle x{f}: exact max|dev| " + ", ".join(f"{t} {v['max_abs_dev']:.3f}" for t, v in ex["by_time"].items())
              + f" -> {'passes' if ex['passes'] else 'fails'} the rule (keep factors 1 to {ex['max_abs_keep_minus_1']:.0e}); "
              f"with the faithful noise at {sn['shots']} shots: {sn['passed']}/{sn['runs']} pass")
    print(f"rule edge cases: {edge} -> {'ok' if edge_ok else 'FAIL'}")
    bu = rep["budget"]
    print(f"budget: {bu['executions_witness']:,} + {bu['executions_round1b']:,} executions, about "
          f"{bu['quick_seconds_witness']:.0f} s + {bu['quick_seconds_round1b']:.0f} s by the quick formula; "
          f"twirling {bu['twirling']['randomizations']} x {bu['twirling']['shots_per_randomization']} shots")
    print("the paper's ibm_torino data under the rule: " + ", ".join(
        f"{t} {v['max_abs_dev']:.3f} ({'within' if v['within'] else 'over'})" for t, v in paper.items()))
    print(f"round 1b checks: {'PASS' if rep['passed'] else 'FAIL'} ({rep['elapsed_s']:.0f} s)")
    return 0 if rep["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
