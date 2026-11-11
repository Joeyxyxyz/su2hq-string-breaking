"""make_receipt.py -- one machine-readable receipt (and a short Markdown rendering) for a ./run.sh run.

Collects environment, inputs, stage timings and the verdict of every stage from results/.
A missing stage (e.g. the noisy rehearsal under --quick) is recorded as "not run".

Usage: python -I checks/make_receipt.py <results_dir> <start_utc> <quick 0|1> <stage_seconds_json>
                                       <asis_noise 0|1> <head_at_start> <code_paths_changed_at_start>
The git state is taken again at the end; outside the top of a git repository it reads none / unknown.
"""

import hashlib
import json
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGES = ["setup", "inputs", "asis", "refined", "checks", "candidate", "armN", "noise", "receipt"]
CODE_PATHS = "code checks env run.sh as-received reference_paper/ciavarella2025_appendixB_tables.json"   # same list as run.sh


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
        r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else None
    except Exception:
        return None


def own_repo():
    """True when this folder is the top of its own git repository (not a copy, not inside another)."""
    top = git("rev-parse", "--show-toplevel")
    return bool(top) and Path(top).resolve() == ROOT.resolve()


def pip_freeze():
    """pip freeze --all, with this checkout's path in pip's own file:// URL replaced by <repo>: the
    bootstrap installs pip from the hash-checked wheel in .cache/wheels/, and pip records where."""
    out = subprocess.run([sys.executable, "-I", "-m", "pip", "freeze", "--all"],
                         capture_output=True, text=True).stdout
    return re.sub(r"file://\S*?/\.cache/wheels/", "file://<repo>/.cache/wheels/", out)


def main(res, start, quick, stage_json, asis_noise="0", head_start=None, code_dirty="?"):
    res = Path(res)
    import numpy, scipy, qiskit, qiskit_aer, qiskit_ibm_runtime  # noqa: E401
    freeze = pip_freeze()
    mine = own_repo()
    head_end = (git("rev-parse", "--verify", "-q", "HEAD") or "none") if mine else "none"
    if mine:
        st = git("status", "--porcelain", "--", *CODE_PATHS.split())
        dirty_end = "unknown" if st is None else str(len(st.splitlines()))
        moved = (git("diff", "--name-only", str(head_start), str(head_end), "--", *CODE_PATHS.split())
                 if head_start not in (None, "none") and head_end != "none" else None)
        committed = "unknown" if moved is None else moved.split()
    else:
        dirty_end, committed = "unknown", "unknown"
    asis_ran = (res / "noise/asis_vs_refined.json").exists()
    r = {
        "receipt": "su2hq working copy (round 1, Arm N and round 1b), ./run.sh",
        "started_utc": start, "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "mode": ("quick (no noisy rehearsal)" if quick == "1" else "full") +
                (", with the as-received runner's fake-backend rehearsal" if asis_ran else ""),
        "command": "./run.sh" + (" --quick" if quick == "1" else "") + (" --with-asis-noise" if asis_noise == "1" else ""),
        "stage_seconds": {k: v for k, v in sorted(json.loads(stage_json).items(),
                                                 key=lambda kv: STAGES.index(kv[0]) if kv[0] in STAGES else 99)},
        "stage_seconds_note": ("receipt: seconds from the start of the receipt stage until make_receipt.py "
                               "started (the figures); this script and the hashing that follows are not counted"),
        "machine": dict(platform=platform.platform(), python=platform.python_version(),
                        processor=platform.machine(), cpus=__import__("os").cpu_count()),
        "environment": dict(numpy=numpy.__version__, scipy=scipy.__version__, qiskit=qiskit.__version__,
                            qiskit_aer=qiskit_aer.__version__, qiskit_ibm_runtime=qiskit_ibm_runtime.__version__,
                            lock_sha256=sha(ROOT / "env" / "requirements.lock.txt"),
                            pip_freeze_sha256=hashlib.sha256(freeze.encode()).hexdigest(),
                            pip_freeze_matches_env_file=freeze == text(ROOT / "env" / "pip-freeze.txt")),
        "git": dict(head_at_start=head_start,
                    code_paths_changed_at_start=code_dirty,
                    code_paths=CODE_PATHS,
                    head_at_end=head_end,
                    code_paths_changed_at_end=dirty_end,
                    code_paths_committed_during_run=committed,
                    note="bundle/, bundle_armN/, candidates/round1b/bundle/ and results/ are tracked and "
                         "regenerated by the run; "
                         "they are not code paths. preregistration/ is read by the run (round1b_check.py checks the "
                         "round-1b draft's parameter block and table, and the guard test copies it) but is not a "
                         "code path either: adopting it must not make results/ stale. verify.sh compares it with "
                         "the run's copy outside its status line and the backend's name in its parameter block. The git fields are recorded only when this folder "
                         "is the top of its own repository (otherwise none / unknown)"),
        "inputs": dict(zip_sha256=sha(ROOT / "as-received/downloads_quantum/su2hq_round1_bundle.zip"),
                       armN_zip_sha256=sha(ROOT / "as-received/downloads_quantum/armN/su2hq_armN_bundle.zip"),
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
    v["refined_runner_guards_cases"] = len(g.get("cases", {})) if g else 0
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
    # ---- round 2 (Arm N)
    z = load(res / "armN/zip_members.json")
    v["armN_zip_files"] = z["n_files"] if z else 0
    b = load(res / "armN/asis_bundle_vs_shipped.json")
    v["armN_asis_regenerated_bundle"] = (dict(passed=b["passed"], identical=b["identical"], n=b["n_expected"],
                                              numeric=b.get("numeric_json_max_abs_diff")) if b else "not run")
    b = load(res / "armN/bundle_vs_shipped.json")
    v["armN_refined_bundle_identical_except_readme"] = (dict(passed=b["passed"], identical=b["identical"],
                                                             n=b["n_expected"], numeric=b.get("numeric_json_max_abs_diff"))
                                                        if b else "not run")
    ac = load(res / "armN/armN_check.json")
    if ac:
        pt, pd = ac["prereg_table"], ac["perfect_device"]
        v["armN_check"] = dict(
            passed=ac["passed"], qasm_replay=ac["qasm_replay"]["passed"], structure=ac["structure"]["passed"],
            model_vs_reference_max_abs=ac["model_vs_reference"]["max_abs_diff"],
            table_is_continuous_time=pt["table_is_continuous_time"], table_matches_circuits=pt["table_matches_circuits"],
            interior_t3={k: dict(table=r["table"], continuous=r["continuous"], trotterized=r["trotterized"])
                         for k, r in pt["rows"].items()},
            alpha1_residual=ac["alpha1_residual"],
            perfect_device=dict(n=pd["n"], as_written_pass=pd["as_written_pass"], armN_py_pass=pd["armN_py_pass"],
                                draft_amendment_pass=pd["draft_amendment_pass"],
                                alpha1_z_from_0=[x["alpha1_interior_z_from_0"] for x in pd["runs"]],
                                alpha1_z_from_0_joint_errors=[x["alpha1_interior_z_from_0_joint_errors"]
                                                              for x in pd["runs"]],
                                alpha0_table_gap_z=[round(x["alpha0_t3_table_gap_z"], 2) for x in pd["runs"]],
                                alpha0_table_gap_z_joint_errors=[round(x["alpha0_t3_table_gap_z_joint_errors"], 2)
                                                                 for x in pd["runs"]]),
            interior_correlation=ac["interior_correlation"]["range"],
            unfaithful_device=dict(as_written=ac["unfaithful_device"]["as_written"],
                                   alpha1_interior=ac["unfaithful_device"]["interior"]["t=3.0"][-1],
                                   alpha1_interior_z_from_0=ac["unfaithful_device"]["alpha1_interior_z_from_0"],
                                   through_runner_as_written_pass=ac["unfaithful_device"]["through_runner_as_written_pass"],
                                   through_runner_draft_amendment_pass=ac["unfaithful_device"][
                                       "through_runner_draft_amendment_pass"],
                                   through_runner=ac["unfaithful_device"]["through_runner"]),
            monotone_without_alpha_pass_fraction=ac["monotone_without_alpha"]["pass_fraction"],
            selectivity_exact={t: round(x["exact"], 2) for t, x in ac["selectivity_under_damping"].items()})
    else:
        v["armN_check"] = "not run"

    def armN_summary(rn):
        pre, amend = rn["preregistered"]["verdict"], rn["draft_amendment_1"]
        return dict(as_written=pre["overall"], monotone_t3=pre["monotone_t3"], monotone_t2=pre["monotone_t2"],
                    alpha1_interior_z_from_0=pre["alpha1_interior_z_from_0"],
                    alpha1_boundary_t3=pre["alpha1_boundary_t3"],
                    primary_test_1=pre["primary_test_1_each_point_within_3sigma"],
                    as_written_joint_errors=rn["preregistered"]["verdict_with_joint_errors"]["overall"],
                    alpha1_interior_z_from_0_joint_errors=rn["preregistered"]["verdict_with_joint_errors"][
                        "alpha1_interior_z_from_0"],
                    armN_py_rule_without_odr_lite=rn["armN_py_rule_without_odr_lite"]["overall"],
                    selectivity_t3=dict(ratio=rn["selectivity"]["t=3.0"]["ratio"],
                                        ci68=rn["selectivity"]["t=3.0"]["ratio_68pct"],
                                        boundary_drop_over_err=rn["selectivity"]["t=3.0"]["boundary_drop_over_err"],
                                        inverse=rn["selectivity"]["t=3.0"]["inverse_ratio"],
                                        inverse_ci68=rn["selectivity"]["t=3.0"]["inverse_ratio_68pct"],
                                        exact=rn["selectivity"]["t=3.0"]["exact_ratio"]),
                    joint_over_preregistered_errors=rn["joint_over_preregistered_errors"],
                    draft_amendment=amend["verdict"],
                    fits={t: dict(c=round(f["c"], 4), c_err=round(f["c_err"], 4), b=round(f["b"], 4),
                                  chi2=round(f["chi2"], 2), p=round(f["p_value"], 4))
                          for t, f in amend["fits"].items()},
                    interior_t3={k: round(x["t=3.0"]["interior"], 4) for k, x in rn["per_alpha"].items()},
                    boundary_t3={k: round(x["t=3.0"]["boundary"], 4) for k, x in rn["per_alpha"].items()})
    sn = load(res / "armN/results_armN_synthetic.json")
    v["armN_synthetic_rehearsal"] = armN_summary(sn) if sn else "not run"
    cn = load(res / "armN/synthetic_asis_vs_refined.json")
    v["armN_refined_analysis_equals_asis_armN_py"] = (dict(passed=cn["passed"], numbers=cn["numbers_compared"],
                                                           max_abs_diff=cn["max_abs_diff"]) if cn else "not run")
    a1, a2 = load(res / "armN/asis_results_armN_alone.json"), load(res / "armN/asis_results_armN_with_round1_physics.json")
    v["armN_asis_verdict_depends_on_folder"] = (dict(alone=a1["verdict"]["overall"],
                                                     with_round1_physics_counts=a2["verdict"]["overall"],
                                                     boundary_t3_alpha1=dict(alone=a1["per_alpha"]["a100"]["6"]["boundary"],
                                                                             with_round1_physics_counts=a2["per_alpha"]["a100"]["6"]["boundary"]))
                                                if a1 and a2 else "not run")
    fn = load(res / "noise/fake_marrakesh_armN_results_armN.json")
    v["armN_fake_marrakesh_rehearsal"] = (dict(armN_summary(fn), ring=(load(res / "noise/fake_marrakesh_armN_session.json")
                                                                      or {}).get("ring"))
                                          if fn else "not run")
    # ---- round 1b's hardware path (the paper's protocol; draft pre-registration)
    rb = load(res / "candidate/round1b_check.json")
    if rb:
        fd = rb["faithful_noisy_device"]["by_shots"]
        v["round1b_check"] = dict(
            passed=rb["passed"], parts=rb["parts"], pins=rb["pins"]["match"],
            witness_identical=rb["pins"]["witness_circuits_identical_to_round1"],
            circuits_sha256=rb["pins"]["circuits_sha256"], prereg_status=rb["preregistration"]["status"],
            prereg_backend=rb["preregistration"]["backend"], prereg_parameter_problems=rb["preregistration"]["parameter_problems"],
            prereg_sha256=rb["preregistration"].get("sha256"),
            prereg_sha256_outside_line_3=rb["preregistration"].get("sha256_outside_line_3"),
            prereg_sha256_outside_line_3_and_backend=rb["preregistration"].get("sha256_outside_line_3_and_backend"),
            prereg_other_problems=rb["preregistration"].get("other_problems"),
            odr_exact_max_abs=rb["odr_exact_under_global_depolarizing"]["max_abs_odr_minus_exact"],
            perfect_device=f"{rb['perfect_device']['passed']}/{rb['perfect_device']['runs']}",
            faithful_noisy_device={str(x["shots"]): f"{x['passed']}/{x['runs']}" for x in fd},
            under_rotation={f: dict(exact_max_abs_dev={t: round(y["max_abs_dev"], 6)
                                                       for t, y in x["exact_probabilities"]["by_time"].items()},
                                    passes=x["exact_probabilities"]["passes"],
                                    with_faithful_noise=f"{x['sampled_with_faithful_noise']['passed']}/"
                                                        f"{x['sampled_with_faithful_noise']['runs']}")
                            for f, x in rb["coherent_under_rotation"].items()},
            what_the_rule_tells_apart={sh: {d: {r.split(": ")[1]: round(v, 3) for r, v in rates.items()}
                                            for d, rates in x["pass_rate"].items()}
                                       for sh, x in rb["what_the_rule_tells_apart"]["by_shots"].items()},
            odr_exact_swapped_readout=rb["odr_exact_under_global_depolarizing"]["max_abs_odr_minus_exact_with_e0_e1_swapped"],
            rule_edge_cases=rb["rule_edge_cases"], budget=rb["budget"],
            paper_under_rule={t: round(x["max_abs_dev"], 6) for t, x in rb["paper_ibm_torino_under_the_rule"].items()})
    else:
        v["round1b_check"] = "not run"

    def r6(x):
        """6 decimals, so that verify.sh rounds only once to the digits the report quotes; None stays None"""
        return None if x is None else round(x, 6)

    def round1b_summary(rr):
        return dict(verdict=rr["verdict"]["overall"], status=rr["verdict"]["status"],
                    within_0p04=rr["verdict"]["also_reported"]["within_0p04"],
                    by_time={t: dict(odr_max_abs_dev=r6(x["odr_max_abs_dev_sites_5to8"]),
                                     mirror_averaged_max_abs_dev=r6(x["mirror_averaged"]["odr_max_abs_dev_sites_5to8"]),
                                     odr_max_abs_z=r6(x["odr_max_abs_z_sites_5to8"]),
                                     raw_max_abs_dev=r6(x["raw_max_abs_dev_sites_5to8"]),
                                     meson=dict(exact=r6(x["meson_number"]["exact"]), odr=r6(x["meson_number"]["odr"])),
                                     x6_minus_x7=r6(x["reflection_asymmetry"]["x6_minus_x7"]))
                             for t, x in rr["by_time"].items()})
    sb = load(res / "candidate/results_round1b_synthetic.json")
    v["round1b_synthetic_rehearsal"] = round1b_summary(sb) if sb else "not run"
    cb = load(res / "candidate/synthetic_runner_vs_candidate.json")
    v["round1b_runner_equals_candidate_analysis_synthetic"] = (cb["same_counts"] if cb else "not run")
    fb = load(res / "noise/fake_marrakesh_round1b_results_round1b.json")
    v["round1b_fake_marrakesh_rehearsal"] = (dict(round1b_summary(fb), ring=(load(res / "noise/fake_marrakesh_round1b_session.json")
                                                                            or {}).get("ring"))
                                             if fb else "not run")
    cf = load(res / "noise/fake_marrakesh_round1b_vs_candidate.json")
    v["round1b_runner_equals_candidate_analysis_fake_marrakesh"] = (dict(same_counts=cf["same_counts"],
                                                                         other_sample=cf.get("other_sample"))
                                                                    if cf else "not run")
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
