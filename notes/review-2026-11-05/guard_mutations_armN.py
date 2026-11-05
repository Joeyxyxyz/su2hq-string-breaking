"""guard_mutations_armN.py -- the mutation test of the Arm N guards in checks/runner_guards_test.py.

Usage: python3 -I guard_mutations_armN.py <copy_dir> <venv_python>, where <copy_dir> holds copies of code/
and checks/ and a tmp/ folder. Each entry of M disables one check that the Arm N commands use, the
refusals they share with submit-physics included; the run must make a named case fail. A record of the
review, not part of run.sh. The strings match the runner after the second Arm N review (2026-11-05) and must be updated when it changes.
"""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
P, PY = Path(sys.argv[1]), sys.argv[2]
src = (P / "code/run_on_ibm.py").read_text()
M = {
 "Arm N circuits pinned to the bundle as received": ("    if bad:\n        import qiskit\n", "    if False:\n        import qiskit\n"),
 "Arm N pins checked at all": ('    if tag != "armN":\n        return build_all()\n', '    if True:\n        return {**build_all(), **build_all_armN()}\n'),
 "every submission through the guard": ("    if not _STATE[\"fake\"]:\n        _confirm_submission(tag, names, shots_map, backend, ring, tqs)\n",
                                        "    if not _STATE[\"fake\"] and tag != \"armN\":\n        _confirm_submission(tag, names, shots_map, backend, ring, tqs)\n"),
 "second submission refused": ("    done = s.get(f\"job_{tag}\")\n    if done:\n", "    done = s.get(f\"job_{tag}\")\n    if False:\n"),
 "R3 no manifest": ('        if not _p("manifest_verified.json").exists():\n            raise SystemExit("REFUSED (R3)',
                    '        if False:\n            raise SystemExit("REFUSED (R3)'),
 "R2 manifest origin": ('            if (man.device != s.get("backend") or s.get("backend") in (None, "synthetic")\n                    or str(man.device).startswith("fake_") or not wid or wid not in man.notes):',
                        "            if False:"),
 "ring and backend of the witness job": ('        if w is not None and (w.get("ring"), w.get("backend")) != (s.get("ring"), s.get("backend")):\n            raise SystemExit(f"REFUSED (R2): the witness job ran',
                                         '        if False:\n            raise SystemExit(f"REFUSED (R2): the witness job ran'),
 "ring half only": ('        if w is not None and (w.get("ring"), w.get("backend")) != (s.get("ring"), s.get("backend")):\n            raise SystemExit(f"REFUSED (R2): the witness job ran',
                    '        if w is not None and w.get("ring") != s.get("ring"):\n            raise SystemExit(f"REFUSED (R2): the witness job ran'),
 "backend half only": ('        if w is not None and (w.get("ring"), w.get("backend")) != (s.get("ring"), s.get("backend")):\n            raise SystemExit(f"REFUSED (R2): the witness job ran',
                       '        if w is not None and w.get("backend") != s.get("backend"):\n            raise SystemExit(f"REFUSED (R2): the witness job ran'),
 "synthetic counts keep a recorded job's": ('            if _recorded(s, tag):\n                raise SystemExit(f"REFUSED: session.json records a {tag} job',
                                            '            if False:\n                raise SystemExit(f"REFUSED: session.json records a {tag} job'),
 "validate keeps the Arm N job's manifest": ('    used = [t for t in ("physics", "armN") if _recorded(s, t)]\n',
                                             '    used = [t for t in ("physics",) if _recorded(s, t)]\n'),
 "validate keeps a pending job's manifest": ('    used = [t for t in ("physics", "armN") if _recorded(s, t)]\n',
                                             '    used = [t for t in ("physics", "armN") if f"job_{t}" in s]\n'),
 "analyze-armN needs a manifest": ('selectivity intervals."""\n    if not _p("manifest_verified.json").exists():\n',
                                   'selectivity intervals."""\n    if False:\n'),
 "analyze-armN: Arm N job on the witness's ring": ('    if w is not None and j is not None and (w.get("ring"), w.get("backend")) != (j.get("ring"), j.get("backend")):\n',
                                                  '    if False:\n'),
 "export-isa --job": ('        tags = [a.job] if a.job else ["witness", "physics"]\n', '        tags = ["witness", "physics"]\n'),
 "all and all-armN only offline": ("        if not (a.synthetic or a.fake):\n            raise SystemExit(f\"'{a.cmd}' is only",
                                   "        if False:\n            raise SystemExit(f\"'{a.cmd}' is only"),
 "hardware_run subfolders": ("(wd == hw or hw in wd.parents)", "(wd == hw)"),
 # added after the Arm N review, round 1
 "pins on the submission path": ("    tqs = transpiled_job(names, ring, backend, job_circuits(tag))\n",
                                 "    tqs = transpiled_job(names, ring, backend, {**build_all(), **build_all_armN()})\n"),
 "pins on the synthetic path": ("synthesize(JOBS[tag], circs=job_circuits(tag))",
                                "synthesize(JOBS[tag], circs={**build_all(), **build_all_armN()})"),
 "pins: another qiskit named": ("        if qiskit.__version__ != QASM_SHA256_QISKIT_N:\n", "        if False:\n"),
 "analyze-armN: ring half only": ('    if w is not None and j is not None and (w.get("ring"), w.get("backend")) != (j.get("ring"), j.get("backend")):\n',
                                  '    if w is not None and j is not None and w.get("ring") != j.get("ring"):\n'),
 "analyze-armN: backend half only": ('    if w is not None and j is not None and (w.get("ring"), w.get("backend")) != (j.get("ring"), j.get("backend")):\n',
                                     '    if w is not None and j is not None and w.get("backend") != j.get("backend"):\n'),
 "submit-armN: manifest verified": ('        if not man.verified:\n            raise SystemExit("REFUSED (R2): manifest present but unverified.")',
                                    '        if False:\n            raise SystemExit("REFUSED (R2): manifest present but unverified.")'),
 "analyze-armN: manifest verified": ('    if not man.verified:\n        raise SystemExit("manifest not verified -- run validate first (R2)")\n    s = load_session()\n    w, j',
                                     '    if False:\n        raise SystemExit("manifest not verified -- run validate first (R2)")\n    s = load_session()\n    w, j'),
 "pending marker written": ("        save_session(s)\n    from qiskit_ibm_runtime import SamplerV2", "    from qiskit_ibm_runtime import SamplerV2"),
 "pending submission refused": ('    if s.get(f"job_{tag}_pending"):\n        raise SystemExit(_pending_message(tag, s[f"job_{tag}_pending"]))\n    ring, tqs',
                                '    if False:\n        raise SystemExit(_pending_message(tag, s[f"job_{tag}_pending"]))\n    ring, tqs'),
 "pending marker cleared": ('    s.pop(f"job_{tag}_pending", None)\n', ''),
 "export-isa keeps a recorded job's folder": ('    if s.get(f"job_{tag}"):\n        print(f"{tag}: already submitted as job', '    if False:\n        print(f"{tag}: already submitted as job'),
 "rings binds a pending witness": ('    w = _recorded(s, "witness")\n', '    w = s.get("job_witness")\n'),
 "fetch reads session.json again": ("    s = load_session()                 # read again", "    s = s                 # read again"),
 "fetch refuses a job not recorded": ("    if info is None:\n        if s.get(f\"job_{tag}_pending\"):", "    if False:\n        if s.get(f\"job_{tag}_pending\"):"),
 # added after the Arm N review, round 2
 "re-check after the typed yes": ("        if _recorded(s, tag):          # another command sent or started this job while the prompt waited\n",
                                  "        if False:          # another command sent or started this job while the prompt waited\n"),
 "marker written before the typed yes": ("    if not _STATE[\"fake\"]:\n        _confirm_submission(tag, names, shots_map, backend, ring, tqs)\n        s = load_session()\n",
                                         "    if not _STATE[\"fake\"]:\n        s = load_session()\n        s[f\"job_{tag}_pending\"] = dict(started_utc=_utc(), names=names)\n        save_session(s)\n        _confirm_submission(tag, names, shots_map, backend, ring, tqs)\n        s = load_session()\n"),
 "local job marked too": ("    from qiskit_ibm_runtime import SamplerV2\n    sampler = SamplerV2(mode=backend)\n",
                          "    if _STATE[\"fake\"]:\n        s = load_session()\n        s[f\"job_{tag}_pending\"] = dict(started_utc=_utc(), names=names)\n        save_session(s)\n    from qiskit_ibm_runtime import SamplerV2\n    sampler = SamplerV2(mode=backend)\n"),
 "another job's record never replaced": ('    if s.get(key) and s[key].get("id") != rec["id"]:', "    if False:"),
 "fetch checks the results fit the record": ("    if len(shots) != len(names) or any(", "    if False and (len(shots) != len(names)) or False and any("),
 "fetch keeps a failed job's record": ("    except Exception as e:             # an ERROR or CANCELLED job raises",
                                       "    except ZeroDivisionError as e:             # an ERROR or CANCELLED job raises"),
 "export-isa: notice for a pending job": ('    if s.get(f"job_{tag}_pending"):\n        print(f"{tag}: a submission started at', '    if False:\n        print(f"{tag}: a submission started at'),
 "resolve-pending: exactly one of --id and --none": ("    if job_tag is None or (job_id is None) == (not none):", "    if job_tag is None:"),
 "resolve-pending: needs a marker": ('    if p is None:\n        raise SystemExit(f"REFUSED: session.json in this --workdir has no pending',
                                     '    if False:\n        raise SystemExit(f"REFUSED: session.json in this --workdir has no pending'),
 "synthetic witness keeps a job's counts": ('            if _recorded(load_session(), "witness"):\n', '            if False:\n'),
 "synthetic witness: pending half": ('            if _recorded(load_session(), "witness"):\n', '            if load_session().get("job_witness"):\n'),
 "synthetic physics and Arm N: pending half": ('            if _recorded(s, tag):\n                raise SystemExit(f"REFUSED: session.json records a {tag} job',
                                               '            if s.get(f"job_{tag}"):\n                raise SystemExit(f"REFUSED: session.json records a {tag} job'),
}
out = {}
for name, (a, b) in M.items():
    assert src.count(a) == 1, (name, src.count(a))
    d = Path(tempfile.mkdtemp(dir=P / "tmp"))
    shutil.copytree(P / "code", d / "code"); shutil.copytree(P / "checks", d / "checks")
    (d / "code/run_on_ibm.py").write_text(src.replace(a, b))
    try:
        r = subprocess.run([PY, "-I", "-B", str(d / "checks/runner_guards_test.py"), str(d / "g.json")],
                           capture_output=True, text=True, env=dict(os.environ, TMPDIR=str(P / "tmp")), timeout=900)
    except subprocess.TimeoutExpired:
        out[name] = dict(fails=[], completed=False, rc="timeout", tail=["timed out after 900 s"])
        print(f"{name:48s} -> TIMEOUT", flush=True); shutil.rmtree(d, ignore_errors=True); continue
    fails = [l[6:] for l in r.stdout.splitlines() if l.startswith("FAIL  ")]
    completed = any(l.startswith("runner guards:") for l in r.stdout.splitlines())
    out[name] = dict(fails=fails, completed=completed, rc=r.returncode,
                     tail=(r.stderr or r.stdout).splitlines()[-3:] if not completed else [])
    print(f"{name:48s} -> completed={completed} rc={r.returncode} {len(fails)} failing: {fails}"
          + ("" if completed else f" CRASH: {out[name]['tail']}"), flush=True)
    shutil.rmtree(d, ignore_errors=True)
(P / "tmp/mutations_armN.json").write_text(json.dumps(out, indent=1))
print("caught by a named failing case:", sum(1 for v in out.values() if v["fails"] and v["completed"]), "of", len(out))
