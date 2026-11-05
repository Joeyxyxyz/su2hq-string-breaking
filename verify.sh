#!/usr/bin/env bash
# Re-derive every hash this working copy cites, and check the verdicts and numbers REPORT.md states
# against results/. Read-only apart from a temporary directory (git is only read: no index refresh).
# Needs: sha256sum, python3 (standard library only), and git for the provenance checks (without git,
# or in a copy that is not the top of its own repository, they are reported, not checked).
#
#   ./verify.sh                  (run in the repository root)
#   ./verify.sh --network        also re-download the reference paper's arXiv source (curl), check its
#                                pinned sha256 and re-extract the published tables byte for byte
#   ./verify.sh --allow-partial  accept a receipt from ./run.sh --quick or ./run.sh (without
#                                --with-asis-noise): checks it lacks are reported, not failed
#
#   1. CHECKSUMS.sha256: every listed file hashes as listed, and the list is every tracked file
#   2. as-received/: the 53 files received verify against as-received/SHA256SUMS, no other file is
#      there, and the zip has the pinned sha256
#   3. bundle/: byte-identical to the bundle as received except README_RUN.md
#   4. results/SHA256SUMS: every result file hashes as listed, and every file in results/ is listed
#   5. results/RUN_RECEIPT.json: the verdicts and numbers the report states, and that results/ was
#      made by the code in this working tree
#   6. (--network) arXiv:2411.05915v2 source -> reference_paper/ciavarella2025_appendixB_tables.json
set -u
ZIP_SHA256="8a8e5ba25df07500b9f90cebfd1c724132b46b63a03b1a91b798e7fc063d4fa4"
NETWORK=0; PARTIAL=0
for arg in "$@"; do
  case "$arg" in
    --network) NETWORK=1 ;;
    --allow-partial) PARTIAL=1 ;;
    *) echo "unknown option $arg (use --network, --allow-partial)" >&2; exit 2 ;;
  esac
done
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 2
fail=0
say() { printf '%s\n' "$*"; }
bad() { say "FAIL  $*"; fail=1; }
good() { say "ok    $*"; }
info() { say "info  $*"; }
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
OWN_GIT=0
if command -v git >/dev/null 2>&1 && [ "$(git rev-parse --show-toplevel 2>/dev/null || true)" = "$(pwd -P)" ]; then OWN_GIT=1; fi

say "== 1. CHECKSUMS.sha256"
if [ ! -f CHECKSUMS.sha256 ]; then
  bad "CHECKSUMS.sha256 missing (./checksums.sh writes it after the last commit)"
elif awk '!/^#/ && $2 == "-"' CHECKSUMS.sha256 | grep -q .; then
  bad "CHECKSUMS.sha256 lists standard input ('-') instead of files; rewrite it with ./checksums.sh"
else
  if sha256sum --quiet -c CHECKSUMS.sha256 < /dev/null > "$tmp/c1" 2>&1; then
    good "every file listed in CHECKSUMS.sha256 hashes as listed ($(grep -vc '^#' CHECKSUMS.sha256) files)"
  else bad "CHECKSUMS.sha256 does not match:"; cat "$tmp/c1"; fi
  if [ "$OWN_GIT" = 1 ]; then
    { git ls-files | grep -v -e '^CHECKSUMS\.sha256$' -e '^results/'; echo results/SHA256SUMS; } | LC_ALL=C sort > "$tmp/tracked"
    awk '!/^#/ {sub(/^\*/, "", $2); print $2}' CHECKSUMS.sha256 | LC_ALL=C sort > "$tmp/listed"
    if cmp -s "$tmp/tracked" "$tmp/listed"; then good "CHECKSUMS.sha256 lists exactly the tracked files (results/ through results/SHA256SUMS)"
    else bad "CHECKSUMS.sha256 is stale against the tracked files (rerun ./checksums.sh):"; diff "$tmp/listed" "$tmp/tracked" | head -20; fi
  else info "no git repository here: cannot check that CHECKSUMS.sha256 lists every tracked file"; fi
fi

say "== 2. the bundle as received"
if (cd as-received/downloads_quantum && sha256sum --quiet -c ../SHA256SUMS < /dev/null > "$tmp/c2" 2>&1); then good "as-received: $(grep -vc '^#' as-received/SHA256SUMS) files verify against as-received/SHA256SUMS"
else bad "as-received/ differs from its SHA256SUMS"; cat "$tmp/c2"; fi
if [ "$(cd as-received/downloads_quantum && find . ! -type d | LC_ALL=C sort)" = "$(grep -v '^#' as-received/SHA256SUMS | cut -c67- | LC_ALL=C sort)" ]; then
  good "as-received: no file there that SHA256SUMS does not list"
else bad "as-received/ holds files that as-received/SHA256SUMS does not list"; fi
got="$(sha256sum as-received/downloads_quantum/su2hq_round1_bundle.zip | cut -d' ' -f1)"
[ "$got" = "$ZIP_SHA256" ] && good "su2hq_round1_bundle.zip sha256 = pinned $ZIP_SHA256" || bad "zip sha256 $got != pinned"

say "== 3. bundle/ against the bundle as received"
python3 -I - <<'PY' || fail=1
import hashlib, pathlib, sys
a = pathlib.Path("as-received/downloads_quantum/su2hq_round1_bundle/su2hq_round1/bundle"); b = pathlib.Path("bundle")
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
fa = {str(p.relative_to(a)): h(p) for p in a.rglob("*") if p.is_file()}
fb = {str(p.relative_to(b)): h(p) for p in b.rglob("*") if p.is_file()}
diff = sorted(k for k in fa if fb.get(k) != fa[k])
extra = sorted(set(fb) - set(fa))
ok = diff == ["README_RUN.md"] and not extra
print(("ok    " if ok else "FAIL  ") + f"bundle/: {len(fa) - len(diff)}/{len(fa)} files byte-identical to the shipped bundle; differing {diff}; extra {extra}")
sys.exit(0 if ok else 1)
PY

say "== 4. results/SHA256SUMS"
if [ -f results/SHA256SUMS ] && (cd results && sha256sum --quiet -c SHA256SUMS < /dev/null > "$tmp/c4" 2>&1); then good "every result file hashes as listed ($(wc -l < results/SHA256SUMS) files)"
else bad "results/SHA256SUMS missing or not matching"; [ -f "$tmp/c4" ] && cat "$tmp/c4"; fi
if [ -f results/SHA256SUMS ]; then
  (cd results && find . -type f ! -name SHA256SUMS | LC_ALL=C sort) > "$tmp/r_files"
  sed 's/^[0-9a-f]\{64\}  //' results/SHA256SUMS | LC_ALL=C sort > "$tmp/r_listed"
  if cmp -s "$tmp/r_files" "$tmp/r_listed"; then good "results/SHA256SUMS lists exactly the files in results/"
  else bad "results/SHA256SUMS does not list exactly the files in results/:"; diff "$tmp/r_listed" "$tmp/r_files" | head -20; fi
fi

say "== 5. verdicts in results/RUN_RECEIPT.json"
VERIFY_PARTIAL="$PARTIAL" VERIFY_OWN_GIT="$OWN_GIT" python3 -I - <<'PY' || fail=1
import json, os, subprocess, sys
partial = os.environ.get("VERIFY_PARTIAL") == "1"
own_git = os.environ.get("VERIFY_OWN_GIT") == "1"
GUARD_CASES = 45   # the cases in checks/runner_guards_test.py
r = json.load(open("results/RUN_RECEIPT.json")); v = r["verdicts"]; ok = True
def check(name, cond, detail):
    global ok
    print(("ok    " if cond else "FAIL  ") + f"{name}: {detail}"); ok = ok and bool(cond)
def git_out(*args, stdin=None):
    try:
        p = subprocess.run(["git", *args], capture_output=True, text=True, timeout=120, input=stdin)
        return p.stdout if p.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None
def code_changed_since(commit, paths):
    """Files under the code paths whose content differs from the commit, untracked files included.
    Read-only: git ls-tree and git hash-object (without -w) never write, unlike git diff/status."""
    tree = git_out("ls-tree", "-r", "-z", commit, "--", *paths)
    tracked = git_out("ls-files", "-z", "--", *paths)
    others = git_out("ls-files", "-z", "--others", "--exclude-standard", "--", *paths)
    if tree is None or tracked is None or others is None:
        return None
    old = {}
    for rec in filter(None, tree.split("\0")):
        meta, path = rec.split("\t", 1)
        old[path] = meta.split()[2]
    present = sorted({f for f in tracked.split("\0") + others.split("\0") if f and os.path.isfile(f)})
    shas = git_out("hash-object", "--stdin-paths", stdin="\n".join(present) + "\n") if present else ""
    if shas is None:
        return None
    new = dict(zip(present, shas.split()))
    return sorted({f for f in old if new.get(f) != old[f]} | {f for f in new if f not in old})
def missing(name, why):
    if partial:
        print(f"info  {name}: not in this receipt ({why})")
    else:
        check(name, False, f"not in this receipt ({why}); the report's numbers come from ./run.sh --with-asis-noise")
full = r.get("command") == "./run.sh --with-asis-noise"
if full:
    check("receipt", True, "made by ./run.sh --with-asis-noise")
else:
    missing("receipt", f"made by {r.get('command')!r}")
check("inputs", r["inputs"]["inputs_verified"], "as-received verified during the run")
check("environment", r["environment"].get("pip_freeze_matches_env_file"), "installed packages equal env/pip-freeze.txt")
check("as-received bundle regenerates", v["asis_regenerated_bundle_byte_identical"], "45/45 files byte-identical")
check("as-received unitary self-checks", v["asis_unitary_checks"] and v["refined_unitary_checks"], "block and full-circuit checks PASS")
check("2Q depths", v["asis_2q_depths"] == [44, 76, 108, 140, 172, 344], str(v["asis_2q_depths"]))
check("manifest self-tests", v["asis_manifest_selftest"] and v["refined_manifest_selftest"], "ALL SELF-TESTS PASSED")
check("refined bundle", v["refined_bundle_identical_except_readme"], "identical except README_RUN.md")
check("refined analysis = as-received analysis", v["refined_synthetic_analysis_equals_asis"], "same numbers on the same counts")
try:
    gc = json.load(open("results/refined/runner_guards.json")).get("cases", {})
except (OSError, ValueError):
    gc = {}
check("runner guards", v.get("refined_runner_guards") and gc and all(gc.values()) and len(gc) >= GUARD_CASES
      and v.get("refined_runner_guards_cases") == len(gc),
      f"{sum(map(bool, gc.values()))}/{len(gc)} offline guard tests pass (results/refined/runner_guards.json; "
      f"the receipt counts {v.get('refined_runner_guards_cases')}; at least {GUARD_CASES} expected)")
check("QASM replay", v["qasm_replay_matches_reference"], "shipped circuits reproduce reference.json")
em = v.get("exact_model", {})
check("independent model", em.get("independent_trotter_vs_reference_max_abs", 1) < 1e-6, f"max |diff| {em.get('independent_trotter_vs_reference_max_abs')}")
pc = v.get("paper_compare", {})
check("paper comparison present", bool(pc), "paper_compare section in the receipt")
check("arm A origin", v.get("arm_a_origin", {}).get("arm_A_is_the_round1_frame_fit"), "least-squares fit without U-dagger to Tables I-V lands on arm A")
cand = v.get("candidate_round1b", {})
check("candidate round 1b", cand.get("replay_pass") and cand.get("theta_pass") and cand.get("reference_depth_pass"), "replay, angles, reference depth")
pr = pc.get("prereg_rule_on_paper_hardware", {})
check("pre-registered rule on the paper's data", [pr.get(t) for t in ("1.0", "2.0", "3.0")] == ["PASS", "FAIL", "FAIL"], f"t=1,2,3: {[pr.get(t) for t in ('1.0', '2.0', '3.0')]} (REPORT: PASS, FAIL, FAIL)")
sp = v.get("scrambled_control_fraction_labelled_OK", {})
check("scrambled-control power", round(sp.get("0.5", -1), 2) == 0.96 and round(sp.get("1.0", -1), 2) == 0.20, f"labelled OK at p=0.5/1.0: {sp.get('0.5')}/{sp.get('1.0')} (REPORT: 0.96/0.20)")
fm = v.get("fake_marrakesh_rehearsal")
if isinstance(fm, dict):
    check("round-1 rehearsal verdict", fm["prereg_arm_pass_t_le_3"] == {"A": False, "B": False}, f"pre-registered t<=3: {fm['prereg_arm_pass_t_le_3']} (REPORT: FAIL for both arms)")
    bt = fm.get("by_time", {})
    check("round-1 rehearsal by time", all(bt.get(a, {}).get(f"t={t}.0") == "FAIL" for a in ("A", "B") for t in (1, 2, 3)),
          f"{json.dumps(bt)} (REPORT: FAIL at every t <= 3)")
else:
    missing("round-1 fake-backend rehearsal", "./run.sh --quick skips it")
cr = v.get("candidate_round1b_fake_marrakesh")
if isinstance(cr, dict):
    dev = {t: round(cr.get(t, {}).get("odr_max_abs_dev", -1), 3) for t in ("1.0", "2.0", "3.0")}
    z = {t: cr.get(t, {}).get("odr_max_abs_z", -1) for t in ("1.0", "2.0", "3.0")}
    check("round-1b rehearsal", dev == {"1.0": 0.022, "2.0": 0.033, "3.0": 0.06} and z["1.0"] <= 3 and z["2.0"] <= 3 and z["3.0"] > 3,
          f"max |dev| at x=5..8 {dev}, max |z| {z} (REPORT: 0.022, 0.033, 0.060; within 3 sigma at t <= 2, not at t = 3)")
    print("info  round-1b, all times (max |dev| at x=5..8, paper-style ODR): " + ", ".join(f"t={t}: {x['odr_max_abs_dev']}" for t, x in sorted(cr.items(), key=lambda kv: float(kv[0]))))
else:
    missing("round-1b fake-backend rehearsal", "./run.sh --quick skips it")
av = v.get("fake_marrakesh_asis_vs_refined")
if isinstance(av, dict):
    check("as-received runner = refined runner on the fake backend", av.get("passed"), f"counts byte-identical: {av.get('counts')}")
else:
    missing("as-received fake-backend rehearsal", "needs ./run.sh --with-asis-noise")
g = r["git"]
print(f"info  receipt: {r.get('command')} at commit {g.get('head_at_start')}, started {r.get('started_utc')}, finished {r.get('finished_utc')}")
if g.get("head_at_start") in (None, "none"):
    print("info  the run recorded no commit (it ran outside its own git repository)")
else:
    check("code at the start of the run", str(g.get("code_paths_changed_at_start")) == "0",
          f"{g.get('code_paths_changed_at_start')} code paths differed from commit {g.get('head_at_start')[:12]}")
    end, moved = g.get("code_paths_changed_at_end"), g.get("code_paths_committed_during_run")
    if end is None and moved is None:
        print("info  this receipt predates the end-of-run code check")
    else:
        check("code during the run", str(end) == "0" and moved == [],
              f"uncommitted code paths at the end: {end}; code paths committed during the run: {moved}")
    if own_git:
        changed = code_changed_since(g["head_at_start"], g.get("code_paths", "").split())
        if changed is None:
            check("code since the run", False, f"cannot compare commit {g['head_at_start'][:12]} with this working tree")
        else:
            check("code since the run", changed == [],
                  "the code paths are those of the receipt's commit" if not changed else
                  f"results/ is stale: these code paths changed since commit {g['head_at_start'][:12]}: {changed}. Re-run ./run.sh --with-asis-noise")
    else:
        print("info  no git repository here: cannot compare the receipt's commit with this working tree")
sys.exit(0 if ok else 1)
PY

if [ "$NETWORK" = 1 ]; then
  say "== 6. the reference paper's published tables, from arXiv"
  if command -v curl >/dev/null 2>&1 && curl -fsSL "https://arxiv.org/src/2411.05915v2" -o "$tmp/src.tar.gz"; then
    if python3 -I checks/extract_paper_tables.py "$tmp/src.tar.gz" "$tmp/tables.json" >/dev/null && cmp -s "$tmp/tables.json" reference_paper/ciavarella2025_appendixB_tables.json; then
      good "arXiv:2411.05915v2 source matches the pinned sha256 and re-extracts to an identical tables file"
    else bad "arXiv source hash or re-extracted tables differ"; fi
  else bad "could not download https://arxiv.org/src/2411.05915v2"; fi
fi

say ""
[ "$fail" = 0 ] && say "ALL CHECKS PASSED" || say "SOME CHECKS FAILED"
exit "$fail"
