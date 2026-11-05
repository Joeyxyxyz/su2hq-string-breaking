"""guard_mutations.py -- the mutation test of checks/runner_guards_test.py, as run in review rounds 2 to 4.

Usage: python3 -I guard_mutations.py <copy_dir> <venv_python>, where <copy_dir> holds copies of code/ and
checks/ and a tmp/ folder. Each entry of M disables one check in code/run_on_ibm.py; the run must make a
named case fail. A record of the review, not part of run.sh; the strings match the runner of commit
962d1d9, and must be updated when the runner changes.
"""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
P, PY = Path(sys.argv[1]), sys.argv[2]
src = (P / "code/run_on_ibm.py").read_text()
F = "    if False:\n"
M = {
 "active != pinned": ("    if active != pinned:\n", F),
 "backend instance": ("    if be_inst != pinned:\n", F),
 "terminal only": ("    if sys.stdin is None or not sys.stdin.isatty():\n", F),
 "typed yes": ('    if input("type yes to submit (this uses QPU time on that instance): ").strip() != "yes":\n', F),
 "unknown = unread": ('    unread = not plan or str(plan).strip().lower() == "unknown"\n', "    unread = not plan\n"),
 "unread refusal": ('    if unread and not _STATE.get("allow_unverified"):\n', F),
 "nothing pinned": ("    if not pinned:\n", F),
 "paid refusal": ('    if paid and not _STATE.get("allow_paid"):\n', F),
 "paid by pricing": ('            or (pricing and str(pricing).lower() not in ("free", "unknown")))', "            or False)"),
 "check_ring": ("    if len(ring) != N or len(set(ring)) != N or bad:\n", F),
 "cost check": ("        if (d2, c2) != expected_cost(nm):\n", "        if False:\n"),
 "second submission refused": ("    done = load_session().get(f\"job_{tag}\")\n    if done:\n", "    done = load_session().get(f\"job_{tag}\")\n    if False:\n"),
 "export keeps submitted": ('    if f"job_{tag}" in s:\n        print(f"{tag}: already submitted', '    if False:\n        print(f"{tag}: already submitted'),
 "export-isa synthetic": ('        if a.synthetic or bname == "synthetic":\n', "        if False:\n"),
 "export-isa needs rings": ("        if not bname:\n", "        if False:\n"),
 "R3 no manifest": ('        if not _p("manifest_verified.json").exists():\n            raise SystemExit("REFUSED (R3)',
                    '        if False:\n            raise SystemExit("REFUSED (R3)'),
 "R2 manifest origin": ('            if (man.device != s.get("backend") or s.get("backend") in (None, "synthetic")\n                    or str(man.device).startswith("fake_") or not wid or wid not in man.notes):',
                        "            if False:"),
 "physics ring and backend": ('        if w is not None and (w.get("ring"), w.get("backend")) != (s.get("ring"), s.get("backend")):\n            raise SystemExit(f"REFUSED (R2): the witness job ran',
                              '        if False:\n            raise SystemExit(f"REFUSED (R2): the witness job ran'),
 "validate ring and backend": ('    if w is not None and (w.get("ring"), w.get("backend")) != (s.get("ring"), s.get("backend")):\n        raise SystemExit(f"REFUSED: the witness counts',
                               '    if False:\n        raise SystemExit(f"REFUSED: the witness counts'),
 "rings keeps ring and backend": ('    if w is not None and (w.get("ring"), w.get("backend")) != (ring, backend):\n', F),
 "analyze needs manifest": ('    if not _p("manifest_verified.json").exists():\n        raise SystemExit("REFUSED: no verified manifest in this --workdir',
                            '    if False:\n        raise SystemExit("REFUSED: no verified manifest in this --workdir'),
 "failed witness retires": ("    if old.exists():\n        old.rename(", "    if False:\n        old.rename("),
 "hardware_run subfolders": ("(wd == hw or hw in wd.parents)", "(wd == hw)"),
 "fake also refused in hardware_run": ("    if (a.synthetic or a.fake) and (wd == hw or hw in wd.parents):", "    if a.synthetic and (wd == hw or hw in wd.parents):"),
 "instance must be a CRN": ('    if a.instance and not a.instance.startswith("crn:"):\n', F),
 "fetch needs --job": ("        if a.job is None:\n", "        if False:\n"),
 "'all' only offline": ("        if not (a.synthetic or a.fake):\n            raise SystemExit(\"'all' is only", "        if False:\n            raise SystemExit(\"'all' is only"),
 'paid by plan': ('    paid = ((not unread and "open" not in str(plan).lower())\n', '    paid = (False\n'),
 "export backend = rings' backend": ('    if backend.name != s.get("backend"):\n', '    if False:\n'),
 'local job recorded after its counts': ('    if _STATE["fake"]:      # a local job runs here, and is recorded only once its counts are written\n        _write_counts(tag, job.result(), names)\n    s = load_session()', '    s = load_session()\n    s[f"job_{tag}"] = dict(id=job.job_id(), names=names, backend=backend.name, ring=ring)\n    save_session(s)\n    if _STATE["fake"]:\n        _write_counts(tag, job.result(), names)\n    s = load_session()'),
 'fetch refuses a local job without counts': ('        if not _p(f"{tag}_counts.json").exists():\n            raise SystemExit(f"REFUSED: the local fake-backend', '        if False:\n            raise SystemExit(f"REFUSED: the local fake-backend'),
 "validate keeps the physics job's manifest": ('    if "job_physics" in s and _p("manifest_verified.json").exists():\n', '    if False:\n'),
 "synthetic witness keeps a job's counts": ('            if "job_witness" in load_session():\n', '            if False:\n'),
 "synthetic physics keeps a job's counts": ('            if "job_physics" in s:\n', '            if False:\n'),
 'rings binds counts without a job': ('    if w is None and held and (s.get("ring"), s.get("backend")) != (ring, backend):\n', '    if False:\n'),
 'validate: ring half only': ('    if w is not None and (w.get("ring"), w.get("backend")) != (s.get("ring"), s.get("backend")):\n        raise SystemExit(f"REFUSED: the witness counts', '    if w is not None and w.get("ring") != s.get("ring"):\n        raise SystemExit(f"REFUSED: the witness counts'),
 'validate: backend half only': ('    if w is not None and (w.get("ring"), w.get("backend")) != (s.get("ring"), s.get("backend")):\n        raise SystemExit(f"REFUSED: the witness counts', '    if w is not None and w.get("backend") != s.get("backend"):\n        raise SystemExit(f"REFUSED: the witness counts'),
 'physics: ring half only': ('        if w is not None and (w.get("ring"), w.get("backend")) != (s.get("ring"), s.get("backend")):\n            raise SystemExit(f"REFUSED (R2): the witness job ran', '        if w is not None and w.get("ring") != s.get("ring"):\n            raise SystemExit(f"REFUSED (R2): the witness job ran'),
 'physics: backend half only': ('        if w is not None and (w.get("ring"), w.get("backend")) != (s.get("ring"), s.get("backend")):\n            raise SystemExit(f"REFUSED (R2): the witness job ran', '        if w is not None and w.get("backend") != s.get("backend"):\n            raise SystemExit(f"REFUSED (R2): the witness job ran'),
 'rings keeps the ranking': ('    if not a.ring and w is None:    # the ranking', '    if not a.ring:    # the ranking'),
}
out = {}
for name, (a, b) in M.items():
    assert src.count(a) == 1, (name, src.count(a))
    d = Path(tempfile.mkdtemp(dir=P / "tmp"))
    shutil.copytree(P / "code", d / "code"); shutil.copytree(P / "checks", d / "checks")
    (d / "code/run_on_ibm.py").write_text(src.replace(a, b))
    try:
        r = subprocess.run([PY, "-I", "-B", str(d / "checks/runner_guards_test.py"), str(d / "g.json")],
                           capture_output=True, text=True, env=dict(os.environ, TMPDIR=str(P / "tmp")), timeout=600)
    except subprocess.TimeoutExpired:
        out[name] = dict(fails=[], completed=False, rc="timeout", tail=["timed out after 600 s"])
        print(f"{name:34s} -> TIMEOUT", flush=True); shutil.rmtree(d, ignore_errors=True); continue
    fails = [l[6:] for l in r.stdout.splitlines() if l.startswith("FAIL  ")]
    completed = any(l.startswith("runner guards:") for l in r.stdout.splitlines())
    out[name] = dict(fails=fails, completed=completed, rc=r.returncode,
                     tail=(r.stderr or r.stdout).splitlines()[-3:] if not completed else [])
    print(f"{name:34s} -> completed={completed} rc={r.returncode} {len(fails)} failing: {fails}"
          + ("" if completed else f" CRASH: {out[name]['tail']}"), flush=True)
    shutil.rmtree(d, ignore_errors=True)
(P / "tmp/mutations.json").write_text(json.dumps(out, indent=1))
print("caught by a named failing case:", sum(1 for v in out.values() if v["fails"] and v["completed"]), "of", len(out))
