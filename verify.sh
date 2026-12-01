#!/usr/bin/env bash
# Re-derive every listed hash, check the main verdicts and numbers REPORT.md states against results/,
# and check the evidence of round 1b's run on IBM hardware in hardware_run/. Read-only apart from a
# temporary directory (git is only read: no index refresh).
# Needs: sha256sum, python3 (standard library only), and git for the provenance checks (without git,
# or in a copy that is not the top of its own repository, they are reported, not checked; in a shallow
# clone, a check that needs a commit the clone lacks is reported, with the hint git fetch --unshallow).
#
#   ./verify.sh                  (run in the repository root)
#   ./verify.sh --network        also re-download the reference paper's arXiv source (curl), check its
#                                pinned sha256 and re-extract the published tables byte for byte
#   ./verify.sh --allow-partial  accept a receipt from ./run.sh --quick or ./run.sh (without
#                                --with-asis-noise): checks it lacks are reported, not failed
#
#   1. CHECKSUMS.sha256: every listed file hashes as listed, and the list is every tracked file
#   2. as-received/: the 58 files received verify against as-received/SHA256SUMS, no other file is
#      there, and both zips have their pinned sha256
#   3. bundle/: byte-identical to the bundle as received except README_RUN.md; bundle_armN/: identical
#      to the bundle_armN inside the Arm N zip except README_armN.md, and reference_armN.json equal to
#      it within 1e-12; candidates/round1b/bundle/: its 26 job circuits hash to the circuits_sha256 of
#      preregistration/PREREGISTRATION_round1b.md, whose other parameters are those the run's
#      runner implements (its status, draft or adopted, is reported)
#   4. results/SHA256SUMS: every result file hashes as listed, and every file in results/ is listed
#   5. results/RUN_RECEIPT.json: the main verdicts and numbers the report states, and that results/ was
#      made by the code in this working tree
#   6. hardware_run/: SHA256SUMS, the list taken when the evidence was collected, has its pinned sha256;
#      every file hashes as listed except the one change hardware_run/REDACTIONS.json declares (the
#      redacted file has its pinned sha256, and the placeholder stands exactly where and as often as
#      declared), and no other file is there; the job records in round1b/session.json agree with
#      results_round1b.json, manifest_verified.json, the ISA circuits, the counts, the code and the
#      pre-registration, whose commit (with git) precedes the jobs and holds that file and the code the
#      job recorded; the stored verdict, re-derived from the stored profiles by the pre-registered rule,
#      is FAIL;
#      and notes/round1b-hardware-2026-11-23/recompute/recompute_purepy.py, run on copies of the
#      counts, manifest, results and exact reference, recomputes FAIL from the raw counts and
#      writes its committed purepy.json again, byte for byte
#   7. (--network) arXiv:2411.05915v2 source -> reference_paper/ciavarella2025_appendixB_tables.json
set -u
ZIP_SHA256="8a8e5ba25df07500b9f90cebfd1c724132b46b63a03b1a91b798e7fc063d4fa4"
ZIP_SHA256_ARMN="bafcd07cd46a4ae445b4c33b9afc6ac0ca136fdd1ba74980b5da072763a3d3da"
HW_SUMS_SHA256="f1da9d59903fecf7b79abbb7298f8835db9a4dba4d5c44bcb1b09d78be7b582e"
HW_SESSION_SHA256="3737e2b6990c4b28a3d8bcdde8789e72d82b5be63c94d9d3b02390d61849f005"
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
got="$(sha256sum as-received/downloads_quantum/armN/su2hq_armN_bundle.zip | cut -d' ' -f1)"
[ "$got" = "$ZIP_SHA256_ARMN" ] && good "su2hq_armN_bundle.zip sha256 = pinned $ZIP_SHA256_ARMN" || bad "Arm N zip sha256 $got != pinned"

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
python3 -I - <<'PY' || fail=1
import hashlib, json, pathlib, sys, zipfile
z = zipfile.ZipFile("as-received/downloads_quantum/armN/su2hq_armN_bundle.zip")
pre = "su2hq_armN/bundle_armN/"
fa = {i.filename[len(pre):]: z.read(i) for i in z.infolist() if i.filename.startswith(pre) and not i.is_dir()}
b = pathlib.Path("bundle_armN")
fb = {str(p.relative_to(b)): p.read_bytes() for p in b.rglob("*") if p.is_file()} if b.is_dir() else {}
def num_diff(x, y):
    if isinstance(x, bool) or isinstance(y, bool) or not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
        if type(x) is not type(y):
            return float("inf")
        if isinstance(x, dict):
            return max((num_diff(x[k], y[k]) for k in x), default=0.0) if list(x) == list(y) else float("inf")
        if isinstance(x, list):
            return max((num_diff(p, q) for p, q in zip(x, y)), default=0.0) if len(x) == len(y) else float("inf")
        return 0.0 if x == y else float("inf")
    if x == y or (x != x and y != y):
        return 0.0
    d = abs(x - y)
    return d if d == d else float("inf")      # a NaN against a number is an infinite difference
diff = sorted(k for k in fa if fb.get(k) != fa[k])
extra = sorted(set(fb) - set(fa))
ref = num_diff(json.loads(fa["reference_armN.json"]), json.loads(fb["reference_armN.json"])) if "reference_armN.json" in fb else float("inf")
ok = set(diff) <= {"README_armN.md", "reference_armN.json"} and "README_armN.md" in diff and not extra and ref <= 1e-12
print(("ok    " if ok else "FAIL  ") + f"bundle_armN/: {len(fa) - len(diff)}/{len(fa)} files byte-identical to the shipped bundle_armN; "
      f"differing {diff}; reference_armN.json within {ref:.1g} of the shipped one; extra {extra}")
sys.exit(0 if ok else 1)
PY

python3 -I - <<'PY' || fail=1
import hashlib, json, pathlib, re, sys
b = pathlib.Path("candidates/round1b/bundle"); pre = pathlib.Path("preregistration/PREREGISTRATION_round1b.md")
try:
    names = json.loads((b / "inventory.json").read_text())["job_P"]
    lines = "".join(f"{hashlib.sha256((b / 'qasm' / f'{nm}.qasm').read_bytes()).hexdigest()}  {nm}.qasm\n"
                    for nm in sorted(names, key=lambda n: f"{n}.qasm"))
    got = hashlib.sha256(lines.encode()).hexdigest()
except (OSError, ValueError, KeyError) as e:
    names, got = [], f"unreadable ({type(e).__name__})"
text = pre.read_bytes().decode("utf-8", errors="replace") if pre.exists() else ""   # no newline translation, as the runner
blocks = re.findall(r"^```round1b-parameters\n(.*?)^```$", text, flags=re.M | re.S)
params, bad_lines = {}, []          # parsed as the runner parses it: key: value, no key twice, values right-stripped
for l in (blocks[0].split("\n") if len(blocks) == 1 else []):
    if not l.strip():
        continue
    k, sep, val = l.partition(": ")
    if not sep or k in params:
        bad_lines.append(l)
    params[k] = val.rstrip()
ok = len(names) == 26 and params.get("circuits_sha256") == got
print(("ok    " if ok else "FAIL  ") + f"candidates/round1b/bundle/: the {len(names)} round-1b job circuits hash to {got[:16]}..., "
      f"the pre-registration's circuits_sha256 is {str(params.get('circuits_sha256'))[:16]}...")
try:
    rq = json.load(open("results/candidate/round1b_check.json"))["preregistration"]
    want = rq["expected_parameters"]
except (OSError, ValueError, KeyError):
    rq, want = {}, None
if want is None:
    print("info  results/candidate/round1b_check.json is missing: the pre-registration's other parameters are not checked")
else:
    diff = sorted(k for k in (set(want) | set(params)) - {"backend"} if params.get(k) != want.get(k))
    good = not diff and not bad_lines and len(blocks) == 1 and bool(params.get("backend"))
    print(("ok    " if good else "FAIL  ") + "preregistration/PREREGISTRATION_round1b.md: "
          + (f"its parameters are the runner's; backend {params.get('backend')}" if good else
             f"{len(blocks)} parameter block(s); lines not 'key: value' or given twice {bad_lines}; differing from the "
             f"runner's {diff}; backend {params.get('backend')!r}"))
    ok = ok and good
    lines = text.split("\n")
    outside = hashlib.sha256("\n".join(lines[:2] + lines[3:]).encode()).hexdigest()
    inb, blank = False, []          # the backend's name blanked inside the parameter block, as round1b_check.py does
    for l in lines:
        if l == "```round1b-parameters":
            inb = True
        elif inb and l == "```":
            inb = False
        blank.append("backend: " if inb and l.startswith("backend: ") and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", l[9:].rstrip())
                     else l)
    outside_b = hashlib.sha256("\n".join(blank[:2] + blank[3:]).encode()).hexdigest()
    if rq.get("sha256_outside_line_3") is None:
        print("info  this run recorded no hash of the pre-registration outside its status line")
    elif outside == rq["sha256_outside_line_3"]:
        print("ok    preregistration/PREREGISTRATION_round1b.md: apart from its status line, the file the run checked")
    elif rq.get("sha256_outside_line_3_and_backend") and outside_b == rq["sha256_outside_line_3_and_backend"]:
        print("ok    preregistration/PREREGISTRATION_round1b.md: apart from its status line and the backend's name "
              f"(the run checked it naming {rq.get('backend')}; it now names {params.get('backend')}), the file the run checked")
    else:
        print("FAIL  preregistration/PREREGISTRATION_round1b.md changed since the run in more than its status line "
              "and the backend's name: run ./run.sh --with-asis-noise again")
        ok = False
st = text.split("\n")[2] if len(text.split("\n")) > 2 else ""
print(f"info  round-1b pre-registration status (line 3): {st[8:] if st.startswith('Status: ') else repr(st)}")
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
GUARD_CASES = 232  # the cases in checks/runner_guards_test.py: exactly these, as the documents state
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
check("runner guards", v.get("refined_runner_guards") and gc and all(gc.values()) and len(gc) == GUARD_CASES
      and v.get("refined_runner_guards_cases") == len(gc),
      f"{sum(map(bool, gc.values()))}/{len(gc)} offline guard tests pass (results/refined/runner_guards.json; "
      f"the receipt counts {v.get('refined_runner_guards_cases')}; {GUARD_CASES} expected)")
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
# ---- round 2 (Arm N): REPORT_armN.md. The numbers are deterministic (fixed seeds); each is checked to the
# precision the report quotes it
def finite(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) != float("inf")
def near(x, v, tol):
    """within tol of v; a number quoted to d decimals is checked with tol = half a unit of its last digit"""
    return finite(x) and abs(x - v) <= tol + 1e-12
def rng_is(xs, lo, hi, n=3):
    return (isinstance(xs, list) and len(xs) == n and all(finite(x) for x in xs)
            and round(min(xs), 1) == lo and round(max(xs), 1) == hi)
check("Arm N zip", v.get("armN_zip_files") == 42, f"{v.get('armN_zip_files')} files unpacked, no unsafe member (42 expected)")
def bundle_ok(b, allowed):
    """byte-identical, or numerically equal (reference_armN.json, within 1e-12), or allowed to differ"""
    num = b.get("numeric") or {}
    return (b.get("passed") and all(near(x, 0.0, 1e-12) for x in num.values())
            and b.get("identical", 0) + len(num) + allowed == b.get("n"))
ab = v.get("armN_asis_regenerated_bundle")
ab = ab if isinstance(ab, dict) else {}
check("Arm N bundle regenerates as received", bundle_ok(ab, 0),
      f"{ab.get('identical')}/{ab.get('n')} byte-identical, the rest numerically within 1e-12: {ab.get('numeric')}")
rb = v.get("armN_refined_bundle_identical_except_readme")
rb = rb if isinstance(rb, dict) else {}
check("refined Arm N bundle", bundle_ok(rb, 1),
      f"{rb.get('identical')}/{rb.get('n')} byte-identical, README_armN.md rewritten, reference within 1e-12: {rb.get('numeric')}")
ac = v.get("armN_check")
ac = ac if isinstance(ac, dict) else {}
check("Arm N independent checks", ac.get("passed") and near(ac.get("model_vs_reference_max_abs", 1), 0.0, 1e-6),
      "QASM replay, structure across alpha, independent model vs reference_armN.json")
it = ac.get("interior_t3", {})
check("Arm N pre-registered table", ac.get("table_is_continuous_time") is True and ac.get("table_matches_circuits") is False
      and near(it.get("a000", {}).get("table"), 0.591, 1e-9) and near(it.get("a000", {}).get("continuous"), 0.5905, 5e-5)
      and near(it.get("a000", {}).get("trotterized"), 0.642, 5e-4) and near(it.get("a100", {}).get("trotterized"), 0.028, 5e-4),
      "the table (0.591 at alpha=0) is continuous-time (0.5905); the circuits give 0.642 ... 0.028")
q = ac.get("alpha1_residual", {})
check("Arm N alpha=1 residual", near(q.get("interior_after_ansatz_t0"), 0.034, 5e-4) and near(q.get("alpha1_t3_string"), 0.055, 5e-4)
      and near(q.get("alpha1_t3_vacuum"), 0.027, 5e-4) and near(q.get("alpha1_t3_theta1_zero"), -0.027, 5e-4)
      and near(q.get("alpha1_t3_no_ansatz"), -0.006, 5e-4)
      and near(q.get("sweep_t3_with_round1_arm_B", {}).get("a100"), -0.049, 5e-4),
      "t=0 0.034; alpha=1, t=3: string 0.055 minus vacuum 0.027; theta1=0 -0.027; no ansatz -0.006; arm B -0.049")
pdv = ac.get("perfect_device", {})
check("Arm N on a perfect device", pdv.get("n") == 3 and pdv.get("as_written_pass") == 0 and pdv.get("armN_py_pass") == 3
      and pdv.get("draft_amendment_pass") == 3 and rng_is(pdv.get("alpha1_z_from_0"), 12.7, 13.8)
      and rng_is(pdv.get("alpha1_z_from_0_joint_errors"), 9.4, 10.9),
      f"rule as written 0/3, armN.py's rule 3/3, draft amendment 3/3; alpha=1 interior {pdv.get('alpha1_z_from_0')} "
      f"sigma from 0 ({pdv.get('alpha1_z_from_0_joint_errors')} with joint errors; REPORT_armN: 12.7-13.8, 9.4-10.9)")
check("Arm N table gap on a perfect device", rng_is(pdv.get("alpha0_table_gap_z"), -13.8, -13.1)
      and rng_is(pdv.get("alpha0_table_gap_z_joint_errors"), -9.5, -9.2),
      f"{pdv.get('alpha0_table_gap_z')} sigma, {pdv.get('alpha0_table_gap_z_joint_errors')} with joint errors")
ud = ac.get("unfaithful_device", {})
check("Arm N rule on a mis-set device", ud.get("as_written") == "PASS" and near(ud.get("alpha1_interior"), 0.0041, 5e-5)
      and near(ud.get("alpha1_interior_z_from_0"), 1.8, 0.05) and ud.get("through_runner_as_written_pass") == 2
      and ud.get("through_runner_draft_amendment_pass") == 2,
      f"theta1 x 0.75: alpha=1 interior {ud.get('alpha1_interior')} ({ud.get('alpha1_interior_z_from_0')} sigma from 0), "
      f"rule as written {ud.get('as_written')}; through the runner the rule as written passes "
      f"{ud.get('through_runner_as_written_pass')}/3 and the draft amendment {ud.get('through_runner_draft_amendment_pass')}/3 "
      f"(REPORT_armN: 2 and 2)")
cr = ac.get("interior_correlation", {})
check("Arm N charge correlation", [round(x, 2) for x in cr.get("str", {}).get("corr_6_7", [])] == [0.84, 0.97]
      and [round(x, 2) for x in cr.get("vac", {}).get("corr_6_7", [])] == [0.50, 0.52],
      "per shot, x=6 and 7: +0.84 to +0.97 (string), +0.50 to +0.52 (vacuum)")
check("Arm N monotonicity without alpha", near(ac.get("monotone_without_alpha_pass_fraction"), 0.705, 5e-4),
      f"passes {ac.get('monotone_without_alpha_pass_fraction')} of devices with no alpha dependence (REPORT_armN: 70.5%)")
se = ac.get("selectivity_exact", {})
check("Arm N exact selectivity", near(se.get("t=1.0"), -1378, 0.5) and near(se.get("t=2.0"), -43.7, 0.05)
      and near(se.get("t=3.0"), -45.0, 0.05), f"{se} (REPORT_armN: -1378, -43.7, -45.0)")
cn = v.get("armN_refined_analysis_equals_asis_armN_py")
cn = cn if isinstance(cn, dict) else {}
check("refined Arm N analysis = armN.py as received", cn.get("passed") and cn.get("numbers") == 90,
      f"{cn.get('numbers')} numbers on the same counts, max |diff| {cn.get('max_abs_diff')}")
dep = v.get("armN_asis_verdict_depends_on_folder")
dep = dep if isinstance(dep, dict) else {}
check("armN.py's verdict depends on the folder",
      (dep.get("alone"), dep.get("with_round1_physics_counts")) == ("PARTIAL/INVESTIGATE", "PASS")
      and (dep.get("boundary_t3_alpha1") or {}).get("with_round1_physics_counts", 0) > 1,
      f"same counts: {dep.get('alone')} alone, {dep.get('with_round1_physics_counts')} beside round 1's physics_counts.json, "
      f"boundary then {(dep.get('boundary_t3_alpha1') or {}).get('with_round1_physics_counts')}")
sn = v.get("armN_synthetic_rehearsal")
sn = sn if isinstance(sn, dict) else {}
fs = sn.get("fits", {})
check("Arm N synthetic rehearsal", sn.get("as_written") == "PARTIAL/AMBIGUOUS" and near(sn.get("alpha1_interior_z_from_0"), 3.23, 0.005)
      and sn.get("as_written_joint_errors") == "PASS" and near(sn.get("alpha1_interior_z_from_0_joint_errors"), 2.57, 0.005)
      and sn.get("armN_py_rule_without_odr_lite") == "PARTIAL/INVESTIGATE" and sn.get("draft_amendment") == "PASS"
      and near(fs.get("t=2.0", {}).get("c"), 0.870, 5e-4) and near(fs.get("t=3.0", {}).get("c"), 0.839, 5e-4),
      f"rule as written {sn.get('as_written')} ({sn.get('alpha1_interior_z_from_0')} sigma), with joint errors "
      f"{sn.get('as_written_joint_errors')} ({sn.get('alpha1_interior_z_from_0_joint_errors')} sigma); armN.py's rule "
      f"{sn.get('armN_py_rule_without_odr_lite')}; draft amendment {sn.get('draft_amendment')} {fs}")
fn = v.get("armN_fake_marrakesh_rehearsal")
if isinstance(fn, dict):
    ff = fn.get("fits", {})
    check("Arm N FakeMarrakesh rehearsal", fn.get("as_written") == "PARTIAL/AMBIGUOUS" and near(fn.get("alpha1_interior_z_from_0"), 12.4, 0.05)
          and near(fn.get("alpha1_boundary_t3"), 0.635, 5e-4) and fn.get("armN_py_rule_without_odr_lite") == "PARTIAL/INVESTIGATE"
          and fn.get("draft_amendment") == "PASS" and near(ff.get("t=2.0", {}).get("c"), 0.694, 5e-4)
          and near(ff.get("t=3.0", {}).get("c"), 0.633, 5e-4) and near(ff.get("t=3.0", {}).get("b"), 0.047, 5e-4),
          f"rule as written {fn.get('as_written')} (alpha=1 interior {fn.get('alpha1_interior_z_from_0')} sigma from 0, boundary "
          f"{fn.get('alpha1_boundary_t3')}); armN.py's rule {fn.get('armN_py_rule_without_odr_lite')}; draft amendment "
          f"{fn.get('draft_amendment')} {ff}")
else:
    missing("Arm N fake-backend rehearsal", "./run.sh --quick skips it")
# ---- round 1b's hardware path: REPORT.md §5, the draft pre-registration, DECISIONS.md items 25-28 (fixed seeds)
rc = v.get("round1b_check")
rc = rc if isinstance(rc, dict) else {}
check("round 1b checks", rc.get("passed") and rc.get("pins") == 26 and rc.get("witness_identical") == 15
      and rc.get("circuits_sha256") == "bbad6262f68d2521e7cc06f0020339f92b7201a882ed006efd776e48ff168e05"
      and rc.get("prereg_parameter_problems") == [] and near(rc.get("odr_exact_max_abs", 1), 0.0, 2e-6)
      and (rc.get("odr_exact_swapped_readout") or 0) > 1e-3,
      f"pins {rc.get('pins')}/26, witness {rc.get('witness_identical')}/15, the pre-registration's parameters are the "
      f"runner's, ODR exact to {rc.get('odr_exact_max_abs')} (wrong by {rc.get('odr_exact_swapped_readout')} with e0/e1 swapped)")
fd = rc.get("faithful_noisy_device", {})
check("round 1b: perfect and faithful devices", rc.get("perfect_device") == "20/20"
      and fd == {"8000": "400/400", "16000": "400/400", "32000": "200/200"},
      f"perfect {rc.get('perfect_device')}; faithful {fd} (REPORT: 20/20; every run passes)")
tell = rc.get("what_the_rule_tells_apart", {})
want = {"16000": {"exact, faithful noise": (1.00, 0.99, 1.00), "as far off as the paper's data": (0.935, 0.44, 0.98),
                  "1.5 times as far off": (0.49, 0.035, 0.69)},
        "8000": {"as far off as the paper's data": (0.87, None, None), "1.5 times as far off": (0.49, None, None)}}
rules = ("|D - D_exact| <= 0.06", "|D - D_exact| <= 0.04", "|D - D_exact| <= 0.04 + 2 sigma")
ok_t = all(w is None or near((tell.get(sh, {}).get(d) or {}).get(rn), w, 0.005)
           for sh, ds in want.items() for d, ws in ds.items() for rn, w in zip(rules, ws))
check("round 1b: what the rule tells apart", ok_t,
      f"pass rates at 16000 shots {tell.get('16000')} (DECISIONS item 28: 0.06 passes 100/93.5/49%, 0.04 99/44/3.5%, "
      f"0.04 + 2 sigma 100/98/69%; 8000 shots: 0.06 passes 87% and 49%)")
ur = rc.get("under_rotation", {})
check("round 1b: Trotter angles short", ur.get("0.95", {}).get("with_faithful_noise") == "198/200"
      and ur.get("0.90", {}).get("passes") is True and ur.get("0.90", {}).get("with_faithful_noise") == "115/200"
      and all(near(x, w, 5e-4) for x, w in zip((ur.get("0.90", {}).get("exact_max_abs_dev") or {}).values(), (0.021, 0.051, 0.044)))
      and ur.get("0.85", {}).get("passes") is False and ur.get("0.85", {}).get("with_faithful_noise") == "0/200"
      and all(near(x, w, 5e-4) for x, w in zip((ur.get("0.85", {}).get("exact_max_abs_dev") or {}).values(), (0.031, 0.080, 0.072))),
      f"{ur} (pre-registration: 5% short passes 198/200; 10% short passes, 115/200 with noise; 15% short fails)")
bu = rc.get("budget", {})
check("round 1b budget", (bu.get("executions_witness"), bu.get("executions_round1b")) == (42000, 416000)
      and round(bu.get("quick_seconds_witness", 0)) == 17 and round(bu.get("quick_seconds_round1b", 0)) == 148
      and (bu.get("twirling") or {}).get("randomizations") == 32 and (bu.get("twirling") or {}).get("shots_per_randomization") == 500,
      f"{bu.get('executions_witness')} + {bu.get('executions_round1b')} executions, {bu.get('quick_seconds_witness')} s + "
      f"{bu.get('quick_seconds_round1b')} s, twirling {bu.get('twirling')}")
pu = rc.get("paper_under_rule", {})
check("round 1b: the paper's data under the rule", all(near(pu.get(f"t={t}.0"), w, 5e-4) for t, w in ((1, 0.014), (2, 0.028), (3, 0.039))),
      f"{pu} (0.014, 0.028, 0.039)")
def r1b_val(summary, field, t):
    x = (summary.get("by_time", {}).get(f"t={t}.0") or {}).get(field)
    return x if finite(x) else None
def r1b_near(summary, field, want, tol=5e-4):
    """each t's value within tol, half a unit of the last digit the report quotes (the receipt keeps 6 decimals)"""
    return all(near(r1b_val(summary, field, t), w, tol) for t, w in zip((1, 2, 3), want))
def r1b_dev(summary):
    return [r1b_val(summary, "odr_max_abs_dev", t) for t in (1, 2, 3)]
sb = v.get("round1b_synthetic_rehearsal")
sb = sb if isinstance(sb, dict) else {}
check("round 1b synthetic rehearsal", sb.get("verdict") == "PASS" and str(sb.get("status")).startswith("rehearsal")
      and r1b_near(sb, "odr_max_abs_dev", (0.004, 0.004, 0.009)),
      f"{sb.get('verdict')} [{sb.get('status')}], max |dev| {r1b_dev(sb)} (REPORT: 0.004, 0.004, 0.009)")
cb = v.get("round1b_runner_equals_candidate_analysis_synthetic")
cb = cb if isinstance(cb, dict) else {}
check("round 1b: runner = candidate_rehearsal.py (synthetic counts)", cb.get("agree") is True,
      f"max |difference| {cb.get('max_abs_difference')}")
fb = v.get("round1b_fake_marrakesh_rehearsal")
if isinstance(fb, dict):
    mz = [r1b_val(fb, "odr_max_abs_z", t) for t in (1, 2, 3)]
    mi = [r1b_val(fb, "mirror_averaged_max_abs_dev", t) for t in (1, 2, 3)]
    asym = (fb.get("by_time", {}).get("t=3.0") or {}).get("x6_minus_x7")
    check("round 1b FakeMarrakesh rehearsal", fb.get("verdict") == "FAIL" and str(fb.get("status")).startswith("rehearsal")
          and r1b_near(fb, "odr_max_abs_dev", (0.023, 0.030, 0.080)) and r1b_near(fb, "odr_max_abs_z", (3.7, 3.6, 7.6), 0.05)
          and fb.get("within_0p04") == {"t=1.0": True, "t=2.0": True, "t=3.0": False}
          and r1b_near(fb, "mirror_averaged_max_abs_dev", (0.015, 0.012, 0.033)) and near(asym, -0.094, 5e-4),
          f"{fb.get('verdict')}, max |dev| {r1b_dev(fb)} (max |z| {mz}), mirror-averaged {mi}, D6 - D7 at t=3 {asym} "
          f"(REPORT: 0.023, 0.030, 0.080; 3.7, 3.6, 7.6; 0.015, 0.012, 0.033; -0.094)")
    cf = v.get("round1b_runner_equals_candidate_analysis_fake_marrakesh")
    cf = cf if isinstance(cf, dict) else {}
    zo = [x.get("max_abs_z_sites_5to8") for x in ((cf.get("other_sample") or {}).get("by_time") or {}).values()]
    zf = [x for x in zo if finite(x)]
    check("round 1b: runner = candidate_rehearsal.py (FakeMarrakesh counts), and the two samples",
          (cf.get("same_counts") or {}).get("agree") is True and len(zf) == 6 == len(zo) and max(zf) <= 2.15,
          f"same counts: max |difference| {(cf.get('same_counts') or {}).get('max_abs_difference')}; the 8000-shot sample "
          f"differs by at most {max(zf) if zf else None} combined standard errors (REPORT: 2.1)")
else:
    missing("round 1b fake-backend rehearsal", "./run.sh --quick skips it")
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
    head = g["head_at_start"]
    present = own_git and git_out("cat-file", "-e", f"{head}^{{commit}}") is not None
    if own_git and not present and (git_out("rev-parse", "--is-shallow-repository") or "").strip() == "true":
        print(f"info  code since the run: commit {head[:12]} is not in this shallow clone, so the code paths cannot be "
              "compared with it: run git fetch --unshallow, then ./verify.sh again")
    elif own_git:
        changed = code_changed_since(head, g.get("code_paths", "").split()) if present else None
        if changed is None:
            check("code since the run", False, f"cannot compare commit {head[:12]} with this working tree"
                  + ("" if present else ": it is not in this repository's history"))
        else:
            check("code since the run", changed == [],
                  "the code paths are those of the receipt's commit" if not changed else
                  f"results/ is stale: these code paths changed since commit {g['head_at_start'][:12]}: {changed}. Re-run ./run.sh --with-asis-noise")
    else:
        print("info  no git repository here: cannot compare the receipt's commit with this working tree")
sys.exit(0 if ok else 1)
PY

say "== 6. hardware_run/: round 1b on IBM hardware"
VERIFY_OWN_GIT="$OWN_GIT" VERIFY_HW_SUMS="$HW_SUMS_SHA256" VERIFY_HW_SESSION="$HW_SESSION_SHA256" python3 -I - <<'PY' || fail=1
import datetime, hashlib, json, math, os, re, subprocess, sys
# hardware_run/SHA256SUMS is the list taken when the evidence was collected: it is never regenerated, and its sha256 is
# pinned. The one change since, the IBM Cloud CRN in round1b/session.json replaced by a placeholder, is declared in
# hardware_run/REDACTIONS.json, the redacted file's sha256 is pinned, and the change is allowed exactly as declared.
# Everything else must be as collected and agree with the rest of the repository
own_git = os.environ.get("VERIFY_OWN_GIT") == "1"
pin_sums, pin_session = os.environ.get("VERIFY_HW_SUMS"), os.environ.get("VERIFY_HW_SESSION")
HW, EV, PRE = "hardware_run", "hardware_run/round1b", "preregistration/PREREGISTRATION_round1b.md"
HEX, COMMIT = re.compile(r"[0-9a-f]{64}"), re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
ok = True
def check(name, cond, detail):
    global ok
    print(("ok    " if cond else "FAIL  ") + f"{name}: {detail}"); ok = ok and bool(cond)
def raw(p):
    with open(p, "rb") as f:
        return f.read()
def sha(p):
    """sha256 of a regular file that is not a symbolic link, else None"""
    try:
        return hashlib.sha256(raw(p)).hexdigest() if os.path.isfile(p) and not os.path.islink(p) else None
    except OSError:
        return None
def finite(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
def near(x, v, tol):
    return finite(x) and abs(x - v) <= tol + 1e-12
def same(stored, worst):
    """a stored worst deviation: None where the rule found a site without a value, else the re-derived one"""
    return stored is None if worst == math.inf else near(stored, worst, 1e-12)
def git(*args):
    """git's output (bytes), or None if it fails; only commands that never write are used"""
    try:
        p = subprocess.run(["git", *args], capture_output=True, timeout=120)
        return p.stdout if p.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None
def declaration(p):
    """hardware_run/REDACTIONS.json, if it has the fields used here: (it, None), else (None, why not)"""
    try:
        r = json.loads(raw(p))
        o, n, jp, ph = r["original"], r["redacted"], r["json_paths"], r["placeholder"]
        good = (isinstance(r["file"], str) and isinstance(ph, str) and ph != "" and isinstance(jp, list)
                and all(isinstance(x, str) for x in jp) and type(r["occurrences"]) is int
                and r["occurrences"] == len(jp) == len(set(jp)) > 0 and o["sha256"] != n["sha256"]
                and all(isinstance(d["sha256"], str) and HEX.fullmatch(d["sha256"]) and type(d["size_bytes"]) is int
                        for d in (o, n)))
    except (OSError, ValueError, KeyError, TypeError) as e:
        return None, f"unreadable ({type(e).__name__})"
    return (r, None) if good else (None, "without the fields of a declaration")
# the hash list taken when the evidence was collected, with exactly the declared exception, and nothing unlisted
try:
    text = raw(HW + "/SHA256SUMS").decode("utf-8")
except (OSError, UnicodeDecodeError):
    text = ""
listed, malformed = {}, []
for l in (text[:-1].split("\n") if text.endswith("\n") else [text]):
    m = re.fullmatch(r"([0-9a-f]{64})  (?:\./)?(.+)", l)
    p = os.path.normpath(m.group(2)) if m else ""
    if not m or p in listed or p.startswith(("/", "..")) or p in ("SHA256SUMS", "REDACTIONS.json"):
        malformed.append(l)
    else:
        listed[p] = m.group(1)
red, why = declaration(HW + "/REDACTIONS.json") if os.path.lexists(HW + "/REDACTIONS.json") else (None, None)
rf = os.path.normpath(red["file"]) if red else None
mismatch, missing = [], []
for p, d in sorted(listed.items()):
    got = sha(os.path.join(HW, p))
    if p == rf:
        if (d, got) != (red["original"]["sha256"], red["redacted"]["sha256"]):
            mismatch.append(p)
    elif got is None:
        missing.append(p)
    elif got != d:
        mismatch.append(p)
listsum = sha(HW + "/SHA256SUMS")
problems = (([f"its sha256 is {listsum}, not the pinned {pin_sums}"] if listsum != pin_sums else [])
            + ([f"lines that are not '<sha256>  <path>' or name a path twice: {malformed}"] if malformed else [])
            + ([f"missing or not a regular file: {missing}"] if missing else [])
            + ([f"not as listed: {mismatch}"] if mismatch else [])
            + ([f"hardware_run/REDACTIONS.json is {why}"] if why else [])
            + ([f"hardware_run/REDACTIONS.json names {red['file']}, which the list does not hold"] if red and rf not in listed else [])
            + ([f"hardware_run/REDACTIONS.json gives the redacted file the sha256 {red['redacted']['sha256']}, not the pinned "
                f"{pin_session}"] if red and red["redacted"]["sha256"] != pin_session else []))
exc = (f"; {rf} differs, as hardware_run/REDACTIONS.json declares: the list keeps the original's sha256 "
       f"{red['original']['sha256'][:12]}..., the file now has the redacted one, {red['redacted']['sha256'][:12]}..., as pinned"
       if red and rf in listed and rf not in mismatch and red["redacted"]["sha256"] == pin_session else "")
check("hardware_run/SHA256SUMS", bool(listed) and not problems,
      f"the list taken when the evidence was collected{' (its pinned sha256)' if listsum == pin_sums else ''}: "
      f"{sum(1 for p in listed if p != rf and p not in mismatch + missing)}/{len(listed)} files hash as listed{exc}"
      + "".join(f"; {x}" for x in problems))
seen, links, unreadable = set(), [], []
for dp, dns, fns in os.walk(HW, onerror=lambda e: unreadable.append(e.filename)):
    for nm in fns + [d for d in dns if os.path.islink(os.path.join(dp, d))]:
        seen.add(os.path.relpath(os.path.join(dp, nm), HW))
        if os.path.islink(os.path.join(dp, nm)):
            links.append(os.path.relpath(os.path.join(dp, nm), HW))
extra = sorted(seen - set(listed) - {"SHA256SUMS", "REDACTIONS.json"})
check("hardware_run/", not extra and not links and not unreadable,
      f"no file there but the {len(listed)} that SHA256SUMS lists, SHA256SUMS and REDACTIONS.json: extra {extra}, "
      f"symbolic links {sorted(links)}, unreadable {unreadable}")
if red and rf in listed:
    try:
        body = raw(os.path.join(HW, rf))
    except OSError:
        body = b""
    try:
        doc = json.loads(body)
    except ValueError:
        doc = None
    ph, at, other = red["placeholder"], [], []
    def walk(x, path):
        """where the placeholder, or anything else that looks like a CRN, stands in the file"""
        if isinstance(x, dict):
            for k, v in x.items():
                if ph in k or "crn:" in k:
                    other.append(f"a key in {path or 'the top level'}")
                walk(v, f"{path}.{k}" if path else k)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f"{path}[{i}]")
        elif isinstance(x, str) and (ph in x or "crn:" in x):
            (at if x == ph else other).append(path)
    walk(doc, "")
    n = body.count(ph.encode())
    placed = (doc is not None and sorted(at) == sorted(red["json_paths"]) and not other and n == red["occurrences"]
              and body.count(b"crn:") == n * ph.count("crn:") and len(body) == red["redacted"]["size_bytes"]
              and (red["original"]["size_bytes"] - red["redacted"]["size_bytes"]) % red["occurrences"] == 0)
    check(f"hardware_run/{rf}, redacted", placed,
          f"the placeholder stands exactly where and as often as declared ({', '.join(at)}: {n} times), and no other "
          "CRN is there" if placed else
          f"the placeholder stands at {at}, {n} times (declared: {red['json_paths']}, {red['occurrences']} times); "
          f"other CRN-like strings at {other}, 'crn:' {body.count(b'crn:')} times in all; {len(body)} bytes (declared: "
          f"{red['redacted']['size_bytes']})")
elif red is None and why is None:
    print("info  there is no hardware_run/REDACTIONS.json: no file in hardware_run/ is declared changed")
# the job records in session.json against the other evidence, the code and the pre-registration
ptxt = raw(PRE).decode("utf-8", errors="replace") if os.path.isfile(PRE) else ""
try:
    s, res, man, wr = (json.loads(raw(f"{EV}/{nm}")) for nm in ("session.json", "results_round1b.json",
                                                              "manifest_verified.json", "witness_report.json"))
    w, j = s["job_witness"], s["job_round1b"]
    pa, pv, pr, code = res["preregistration"], res["provenance"], j["preregistration"], j["code"]
    mw = re.search(r"witness job (\w+)$", man["notes"])
    mr = re.search(r"physical ring \[([0-9, ]+)\]", man["notes"])
    tw, tj = (datetime.datetime.strptime(x["submitted_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
              for x in (w, j))
    check("the two jobs", w["id"] != j["id"] and pv["job_id"] == j["id"] and mw is not None and mw.group(1) == w["id"]
          and tw < tj and w["local_fake"] is False and j["local_fake"] is False and pv["synthetic"] is False
          and pv["fake_backend"] is None and man["verified"] is True and wr["preregistered"]["passed"] is True
          and wr["marginal_suite"]["passed"] is True,
          f"witness {w['id']}, sent {w['submitted_utc']}, named in manifest_verified.json, its checks passed; round 1b "
          f"{j['id']}, sent {j['submitted_utc']}, named in results_round1b.json; no local fake, no synthetic analysis")
    ring, jobs = s["ring"], {"witness": w, "round1b": j}
    isa = {t: sorted(os.listdir(f"{EV}/isa_qasm_{t}")) for t in jobs}
    meas = [f"c[{l}] = measure ${q};" for l, q in enumerate(ring)]
    def on_ring(t, f):
        """the circuit measures c[l] on ring[l], once each, and uses no qubit off the ring"""
        q = raw(f"{EV}/isa_qasm_{t}/{f}").decode("utf-8")
        return (re.findall(r"^c\[\d+\] = measure \$\d+;$", q, flags=re.M) == meas and q.count("measure") == len(ring)
                and {int(x) for x in re.findall(r"\$(\d+)", q)} <= set(ring))
    check("backend and ring", len({s["backend"], w["backend"], j["backend"], pr["backend"], man["device"]}) == 1
          and all(r == ring for r in (w["ring"], j["ring"], s["ring_candidates"][0]["ring"]))
          and mr is not None and [int(x) for x in mr.group(1).split(",")] == ring and len(set(ring)) == len(ring) == 12
          and {s["ring_chosen_by"], j["ring_chosen_by"], pa["ring_chosen_by"]} == {"rings ranking"}
          and all(on_ring(t, f) for t in jobs for f in isa[t]),
          f"{s['backend']}, ring {ring}: the same in both job records and manifest_verified.json, and first in the rings "
          f"ranking that chose it; each of the {sum(map(len, isa.values()))} ISA circuits measures c[l] on ring[l] and uses "
          "no other qubit")
    counts = {t: json.loads(raw(f"{EV}/{t}_counts.json")) for t in jobs}
    check("circuits and shots", all(
              len(set(jb["names"])) == len(jb["names"]) and set(jb["names"]) == set(jb["isa_sha256"]) == set(jb["shots"])
              == set(counts[t]) and isa[t] == sorted(f"{nm}.qasm" for nm in jb["names"])
              and all(sha(f"{EV}/isa_qasm_{t}/{nm}.qasm") == jb["isa_sha256"][nm] and sum(counts[t][nm].values()) == jb["shots"][nm]
                      for nm in jb["names"]) for t, jb in jobs.items()),
          f"the {len(w['names'])} witness and {len(j['names'])} round-1b ISA circuits hash as the job records say, and the "
          f"counts of each add up to its shots ({sum(w['shots'].values())} + {sum(j['shots'].values())})")
    check("pre-registration at submission", pr == pa["at_submission"] == pa["now"] and pr["path"] == PRE
          and pr["status"] == "ADOPTED" and pr["clean"] is True and sha(PRE) == pr["sha256"]
          and (ptxt.split("\n") + ["", "", ""])[2] == f"Status: ADOPTED {pr['adopted_date']} by {pr['adopted_by']}",
          f"{PRE}, {pr['status']} {pr['adopted_date']}, sha256 {pr['sha256'][:12]}..., commit {pr['commit'][:12]}: the "
          "record results_round1b.json copied, and the file hashes to it now")
    now = {f"code/{f}": sha(f"code/{f}") for f in sorted(os.listdir("code")) if f.endswith(".py")}
    now.update(reference=sha("candidates/round1b/bundle/reference.json"),
               paper_tables=sha("reference_paper/ciavarella2025_appendixB_tables.json"))
    inputs = {nm: sha(f"{EV}/{nm}") for nm in ("round1b_counts.json", "manifest_verified.json", "witness_counts.json")}
    check("code at submission", code == pa["code_at_submission"] and {k: v for k, v in code.items() if k != "repo_commit"}
          == now == pa["code_now"] and code["repo_commit"] == pr["commit"] and pa["changed_since_submission"] == []
          and pa["deviations"] == [] and pa["earlier_round1b_jobs"] == [] and pv["inputs_sha256"] == inputs
          and (pv["reference_sha256"], pv["runner_sha256"], pv["paper_protocol_sha256"])
          == (now["reference"], now.get("code/run_on_ibm.py"), now.get("code/paper_protocol.py")),
          f"the {len(now)} files the job recorded (code/*.py, the exact reference, the paper's tables) hash as recorded, at "
          f"commit {code['repo_commit'][:12]}, the pre-registration's; results_round1b.json's inputs are the files here; "
          "no change, deviation or earlier round-1b job is recorded")
    c = pr["commit"]
    cm = git("cat-file", "commit", c) if own_git and COMMIT.fullmatch(str(c)) else None
    if not COMMIT.fullmatch(str(c)):
        check("pre-registration commit", False, f"the job recorded {c!r}, which is not a commit id")
    elif not own_git:
        print(f"info  no git repository here: cannot check that commit {c[:12]} holds the pre-registration the job recorded")
    elif cm is None and (git("rev-parse", "--is-shallow-repository") or b"").strip() == b"true":
        print(f"info  pre-registration commit: {c[:12]} is not in this shallow clone, so it cannot be checked: run "
              "git fetch --unshallow, then ./verify.sh again")
    else:
        def held(path, want):
            """the commit holds path, and its sha256 is want"""
            blob = git("cat-file", "blob", f"{c}:{path}") if cm is not None else None
            return blob is not None and hashlib.sha256(blob).hexdigest() == want
        where = {"reference": "candidates/round1b/bundle/reference.json",
                 "paper_tables": "reference_paper/ciavarella2025_appendixB_tables.json"}
        recorded = [k for k in code if k != "repo_commit"]          # the runner: "the commit the job records holds the code"
        unheld = [k for k in recorded if not held(where.get(k, k), code[k])]
        mine = cm is not None and git("merge-base", "--is-ancestor", c, "HEAD") is not None
        m = re.search(rb"^committer .*> (\d+) [+-]\d{4}$", cm or b"", flags=re.M)
        tc = datetime.datetime.fromtimestamp(int(m.group(1)), datetime.timezone.utc) if m else None
        wrong = (([] if cm is not None else ["it is not in this repository's history"])
                 + ([] if mine or cm is None else ["it is not in the history of HEAD"])
                 + ([] if cm is None or held(PRE, pr["sha256"]) else ["the pre-registration it holds does not hash to the sha256 the job recorded"])
                 + ([] if cm is None or not unheld else [f"these files it holds do not hash as the job recorded: {unheld}"])
                 + ([] if (tc is not None and tc < tw) or cm is None else ["it was not committed before the witness job"]))
        check("pre-registration commit", not wrong, f"{c[:12]}: " + ("; ".join(wrong) if wrong else
              f"in the history of HEAD, holds the pre-registration and the {len(recorded)} files the job recorded with it; "
              f"committed {tc:%Y-%m-%dT%H:%M:%SZ} (the committer's own clock), {(tw - tc).total_seconds() / 60:.0f} min "
              f"before the witness job and {(tj - tc).total_seconds() / 60:.0f} min before the round-1b job"))
except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError) as e:
    check("hardware_run/round1b", False, f"the job records cannot be read as recorded ({type(e).__name__}: {e})")
# the stored verdict, re-derived from the stored profiles by the pre-registered rule
try:
    res = json.loads(raw(EV + "/results_round1b.json")); v = res["verdict"]
    blocks = re.findall(r"^```round1b-parameters\n(.*?)^```$", ptxt, flags=re.M | re.S)
    gate = [l[6:].rstrip() for l in (blocks[0].split("\n") if len(blocks) == 1 else []) if l.startswith("gate: ")]
    TOL, SITES = 0.06, (5, 6, 7, 8)
    good = (gate == ["max |D_odr - D_exact| over x = 5 6 7 8 <= 0.06 at n = 2 4 6"] and sorted(v["by_time"]) == ["t=1.0", "t=2.0", "t=3.0"]
            and v["rule"] == "max |D_odr - D_exact| over x = 5..8 at most 0.06 at each of t = 1, 2, 3; a site without a value fails")
    devs, xs = [], []
    for t in (1, 2, 3):
        b, g = res["by_time"][f"t={t}.0"], v["by_time"][f"t={t}.0"]
        d = [abs(b["odr"][x] - b["exact"][x]) if finite(b["odr"][x]) and finite(b["exact"][x]) else math.inf for x in SITES]
        worst = max(d); within = worst <= TOL + 1e-12        # a site without a value counts as infinitely far off
        devs.append(worst); xs.append(SITES[d.index(worst)])
        good = (good and b["steps"] == 2 * t and b["gated"] is True and same(b["odr_max_abs_dev_sites_5to8"], worst)
                and same(g["max_abs_dev_sites_5to8"], worst) and b["within_tolerance"] is within and g["within_tolerance"] is within
                and b["odr_sites_without_value"] == [x for x in SITES if not finite(b["odr"][x])])
    b3, overall = res["by_time"]["t=3.0"], ("PASS" if all(x <= TOL + 1e-12 for x in devs) else "FAIL")
    good = (good and v["overall"] == overall == "FAIL" and all(near(x, q, 5e-4) for x, q in zip(devs, (0.014, 0.028, 0.092)))
            and v["status"] == "pre-registered: adopted when the job was submitted; the file and the code are unchanged since"
            and xs[2] == 7 and near(b3["odr"][7], 0.750, 5e-4) and near(b3["exact"][7], 0.657, 5e-4))
    check("round-1b verdict", good, f"max |D_odr - D_exact| over x = 5..8, re-derived from the stored profiles: {devs[0]:.3f}, "
          f"{devs[1]:.3f}, {devs[2]:.3f} at t = 1, 2, 3 against the pre-registered 0.06; at t = 3, {devs[2]:.3f} "
          f"{'>' if devs[2] > TOL else '<='} 0.06 at site x = {xs[2]} ({b3['odr'][xs[2]]:.3f} against exact "
          f"{b3['exact'][xs[2]]:.3f}); stored verdict {v['overall']}, labelled pre-registered")
except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError) as e:
    check("round-1b verdict", False, f"results_round1b.json cannot be read as recorded ({type(e).__name__}: {e})")
sys.exit(0 if ok else 1)
PY
r1b="notes/round1b-hardware-2026-11-23/recompute"
if [ -f "$r1b/recompute_purepy.py" ] && [ -f "$r1b/purepy.json" ] && mkdir "$tmp/r1b" &&
   cp hardware_run/round1b/round1b_counts.json hardware_run/round1b/manifest_verified.json \
      hardware_run/round1b/results_round1b.json candidates/round1b/bundle/reference.json "$tmp/r1b/" &&
   python3 -I -B "$r1b/recompute_purepy.py" "$tmp/r1b" "$tmp/r1b/purepy.json" > "$tmp/r1b/out" 2>&1 &&
   grep -qx 'VERDICT (recomputed): FAIL   reported: FAIL' "$tmp/r1b/out" && cmp -s "$tmp/r1b/purepy.json" "$r1b/purepy.json"; then
  good "round-1b verdict recomputed from the raw counts by $r1b/recompute_purepy.py (standard library, on copies): FAIL, and its output is the committed purepy.json byte for byte"
else bad "round-1b verdict recomputed from the raw counts by $r1b/recompute_purepy.py: the script or an input is missing, it did not print FAIL, or its output differs from the committed purepy.json"; fi

if [ "$NETWORK" = 1 ]; then
  say "== 7. the reference paper's published tables, from arXiv"
  if command -v curl >/dev/null 2>&1 && curl -fsSL "https://arxiv.org/src/2411.05915v2" -o "$tmp/src.tar.gz"; then
    if python3 -I checks/extract_paper_tables.py "$tmp/src.tar.gz" "$tmp/tables.json" >/dev/null && cmp -s "$tmp/tables.json" reference_paper/ciavarella2025_appendixB_tables.json; then
      good "arXiv:2411.05915v2 source matches the pinned sha256 and re-extracts to an identical tables file"
    else bad "arXiv source hash or re-extracted tables differ"; fi
  else bad "could not download https://arxiv.org/src/2411.05915v2"; fi
fi

say ""
[ "$fail" = 0 ] && say "ALL CHECKS PASSED" || say "SOME CHECKS FAILED"
exit "$fail"
