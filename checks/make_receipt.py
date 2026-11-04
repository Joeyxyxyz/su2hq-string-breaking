"""make_receipt.py -- one machine-readable receipt (and a short Markdown rendering) for a ./run.sh run.

Collects environment, inputs, stage timings and the verdict of every stage from results/.
A missing stage (e.g. the noisy rehearsal under --quick) is recorded as "not run".

Usage: python -I checks/make_receipt.py <results_dir> <start_utc> <quick 0|1> <stage_seconds_json>
                                       <asis_noise 0|1> <head_at_start> <code_paths_changed_at_start>
"""

import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGES = ["setup", "inputs", "asis", "refined", "checks", "candidate", "noise", "receipt"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(p):
    p = Path(p)
    return json.loads(p.read_text()) if p.exists() else None


def text(p):
    p = Path(p)
    return p.read_text() if p.exists() else ""


def git(*args):
    try:
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                              timeout=30).stdout.strip()
    except Exception:
        return None


def main(res, start, quick, stage_json, asis_noise="0", head_start=None, code_dirty="?"):
    res = Path(res)
    import numpy, scipy, qiskit, qiskit_aer, qiskit_ibm_runtime  # noqa: E401
    freeze = subprocess.run([sys.executable, "-I", "-m", "pip", "freeze", "--all"],
                            capture_output=True, text=True).stdout
    r = {
        "receipt": "su2hq round-1 working copy, ./run.sh",
        "started_utc": start, "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "mode": ("quick (no noisy rehearsal)" if quick == "1" else "full") +
                (", with the as-received runner's fake-backend rehearsal" if asis_noise == "1" else ""),
        "command": "./run.sh" + (" --quick" if quick == "1" else "") + (" --with-asis-noise" if asis_noise == "1" else ""),
        "stage_seconds": {k: v for k, v in sorted(json.loads(stage_json).items(),
                                                 key=lambda kv: STAGES.index(kv[0]) if kv[0] in STAGES else 99)},
        "stage_seconds_note": "receipt: seconds until this file was written; the hashing that follows is not counted",
        "machine": dict(platform=platform.platform(), python=platform.python_version(),
                        processor=platform.machine(), cpus=__import__("os").cpu_count()),
        "environment": dict(numpy=numpy.__version__, scipy=scipy.__version__, qiskit=qiskit.__version__,
                            qiskit_aer=qiskit_aer.__version__, qiskit_ibm_runtime=qiskit_ibm_runtime.__version__,
                            lock_sha256=sha(ROOT / "env" / "requirements.lock.txt"),
                            pip_freeze_sha256=hashlib.sha256(freeze.encode()).hexdigest(),
                            pip_freeze_matches_env_file=freeze == text(ROOT / "env" / "pip-freeze.txt")),
        "git": dict(head_at_start=head_start,
                    code_paths_changed_at_start=code_dirty,
                    code_paths="code checks env run.sh verify.sh as-received reference_paper",
                    head_at_end=git("rev-parse", "HEAD"),
                    note="generated folders (bundle/, candidates/, results/) are untracked while the run writes them"),
        "inputs": dict(zip_sha256=sha(ROOT / "as-received/downloads_quantum/su2hq_round1_bundle.zip"),
                       as_received_sha256sums_sha256=sha(ROOT / "as-received/SHA256SUMS"),
                       inputs_verified="files verify" in text(res / "inputs.txt")),
        "verdicts": {},
    }
    v = r["verdicts"]
    b = load(res / "asis/bundle_vs_shipped.json")
    v["asis_regenerated_bundle_byte_identical"] = b and b["passed"]
    c = text(res / "asis/circuits_v2.log")
    v["asis_unitary_checks"] = c.count("(PASS)") == 2
    v["asis_2q_depths"] = [int(x.split("2Q-depth=")[1].split(",")[0]) for x in c.splitlines() if "2Q-depth=" in x]
    v["asis_manifest_selftest"] = "ALL SELF-TESTS PASSED" in text(res / "asis/measurement_manifest.log")
    b = load(res / "refined/bundle_vs_shipped.json")
    v["refined_bundle_identical_except_readme"] = b and b["passed"]
    v["refined_unitary_checks"] = text(res / "refined/circuits_v2.log").count("(PASS)") == 2
    v["refined_manifest_selftest"] = "ALL SELF-TESTS PASSED" in text(res / "refined/measurement_manifest.log")
    s = load(res / "refined/synthetic_asis_vs_refined.json")
    v["refined_synthetic_analysis_equals_asis"] = s and s["passed"]
    g = load(res / "refined/runner_guards.json")
    v["refined_runner_guards"] = g and g["passed"]
    v["refined_runner_guards_cases"] = g and len(g.get("cases", {}))
    q = load(res / "checks/qasm_replay.json")
    v["qasm_replay_matches_reference"] = q and q["pass"]
    e = load(res / "checks/exact_model.json")
    if e:
        v["exact_model"] = dict(
            independent_trotter_vs_reference_max_abs=e["trotter_reproduces_reference_max_abs_diff"],
            meson_gap=e["spectrum_N12"]["gap"],
            vacuum_fidelity_N12={a: e["dynamics"][a]["vacuum_fidelity_with_E0"] for a in e["dynamics"]},
            trotter_minus_exact_max_abs_t1to5={a: max(e["dynamics"][a][k]["max_abs_trotter_minus_exact"]
                                                      for k in e["dynamics"][a] if k.isdigit())
                                               for a in e["dynamics"]},
            energy_minima_N12=[m["theta"] for m in e["landscape"]["12"]["refined_minima"]])
    sp = load(res / "checks/scrambled_power.json")
    if sp:
        v["scrambled_control_fraction_labelled_OK"] = {p: sp["by_p"][p]["fraction_labelled_OK"] for p in sp["by_p"]}
    pc = load(res / "checks/paper_compare.json")
    if pc:
        prot = pc["protocols"]
        v["paper_compare"] = dict(
            meson_gap_vs_fig13=pc["spectrum"]["diff"],
            classical_column_max_abs_diff={k: prot[k]["vs_paper_classical_t1to13"]["max_abs"]
                                           for k in prot if "vs_paper_classical_t1to13" in prot[k]},
            sc2vqe_theta_star={L: pc["sc2vqe"][L]["best"]["theta"] for L in pc["sc2vqe"]},
            sc2vqe_theta_minus_paper={L: pc["sc2vqe"][L]["theta_diff_vs_paper"] for L in pc["sc2vqe"]},
            prereg_rule_on_paper_hardware={t: pc["prereg_on_paper"][t]["verdict"] for t in pc["prereg_on_paper"]})
    cc = load(res / "candidate/candidate_check.json")
    if cc:
        v["candidate_round1b"] = dict(
            replay_pass=cc["replay_pass"], theta_pass=cc["theta_pass"], theta=cc["theta"],
            reference_depth_pass=cc.get("reference_depth_pass"),
            vs_paper_classical=cc["vs_paper_all"],
            depth_2q={n: cc["cost"][n]["str"]["depth_2q"] for n in cc["cost"]})
    cr = load(res / "candidate/fake_marrakesh_rehearsal.json")
    v["candidate_round1b_fake_marrakesh"] = ({t: dict(raw_max_abs_dev=round(x["raw_max_abs_dev_sites_5to8"], 4),
                                                      odr_max_abs_dev=round(x["odr_max_abs_dev_sites_5to8"], 4),
                                                      odr_max_abs_z=round(x["odr_max_abs_z_sites_5to8"], 2),
                                                      paper_ibm_torino_max_abs_dev=round(
                                                          x["paper_ibm_torino_max_abs_dev_sites_5to8"], 4))
                                              for t, x in cr["by_time"].items()} if cr else "not run")
    ao = load(res / "checks/arm_a_origin.json")
    if ao:
        v["arm_a_origin"] = dict(
            arm_A_is_the_round1_frame_fit=ao["arm_A_is_the_round1_frame_fit"],
            round1_frame_best=ao["frames"]["round1_no_Udag"]["best"],
            paper_frame_best=ao["frames"]["paper_with_Udag"]["best"])
    nz = load(res / "noise/fake_marrakesh_results.json")
    if nz:
        pv = nz["preregistered"]
        v["fake_marrakesh_rehearsal"] = dict(
            ring=(load(res / "noise/fake_marrakesh_session.json") or {}).get("ring"),
            prereg_arm_pass_t_le_3={a: pv["arms"][a]["pass_t_le_3"] for a in pv["arms"]},
            raw_only={a: pv["arms"][a]["pass_t_le_3_raw_only"] for a in pv["arms"]},
            rescaled_only={a: pv["arms"][a]["pass_t_le_3_rescaled_only"] for a in pv["arms"]},
            by_time={a: {t: x["verdict"] for t, x in pv["arms"][a]["by_time"].items()} for a in pv["arms"]},
            scrambled=pv["scrambled"], mirror_return=nz["mirror_return"])
    else:
        v["fake_marrakesh_rehearsal"] = "not run"
    av = load(res / "noise/asis_vs_refined.json")
    v["fake_marrakesh_asis_vs_refined"] = (dict(passed=av["passed"], counts=av.get("counts_byte_identical"))
                                          if av else "not run")
    (res / "RUN_RECEIPT.json").write_text(json.dumps(r, indent=1, default=str))

    lines = [f"# Run receipt ({r['mode']})", "",
             f"`{r['command']}` started {r['started_utc']} at commit {r['git']['head_at_start']} "
             f"(code paths changed at start: {r['git']['code_paths_changed_at_start']}), finished {r['finished_utc']}.",
             f"Python {r['machine']['python']} on {r['machine']['platform']}; qiskit {qiskit.__version__}, "
             f"qiskit-aer {qiskit_aer.__version__}, qiskit-ibm-runtime {qiskit_ibm_runtime.__version__}.",
             f"Input zip sha256 {r['inputs']['zip_sha256']}.", "", "| check | result |", "|---|---|"]
    for k, val in v.items():
        lines.append(f"| {k} | `{json.dumps(val, default=str)[:300]}` |")
    (res / "RUN_RECEIPT.md").write_text("\n".join(lines) + "\n")
    print("receipt:", res / "RUN_RECEIPT.json")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:8]))
