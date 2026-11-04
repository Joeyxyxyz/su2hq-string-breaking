#!/usr/bin/env bash
# Re-derive every hash this working copy cites and re-read every verdict from results/.
# Read-only apart from a temporary directory. Needs: sha256sum, python3 (standard library only).
#
#   ./verify.sh              (run in the repository root)
#   ./verify.sh --network    also re-download the reference paper's arXiv source (curl), check its
#                            pinned sha256 and re-extract the published tables byte for byte
#
#   1. CHECKSUMS.sha256: every listed file hashes as listed
#   2. as-received/: the 53 files received verify against as-received/SHA256SUMS, and the zip has the
#      pinned sha256
#   3. bundle/: byte-identical to the bundle as received except README_RUN.md
#   4. results/SHA256SUMS: every result file hashes as listed
#   5. results/RUN_RECEIPT.json: the verdicts the report relies on
#   6. (--network) arXiv:2411.05915v2 source -> reference_paper/ciavarella2025_appendixB_tables.json
set -u
ZIP_SHA256="8a8e5ba25df07500b9f90cebfd1c724132b46b63a03b1a91b798e7fc063d4fa4"
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 2
fail=0
say() { printf '%s\n' "$*"; }
bad() { say "FAIL  $*"; fail=1; }
good() { say "ok    $*"; }
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

say "== 1. CHECKSUMS.sha256"
if [ -f CHECKSUMS.sha256 ]; then
  if sha256sum --quiet -c CHECKSUMS.sha256 > "$tmp/c1" 2>&1; then good "every file listed in CHECKSUMS.sha256 hashes as listed ($(grep -vc '^#' CHECKSUMS.sha256) files)"
  else bad "CHECKSUMS.sha256 does not match:"; cat "$tmp/c1"; fi
else bad "CHECKSUMS.sha256 missing"; fi

say "== 2. the bundle as received"
if (cd as-received/downloads_quantum && sha256sum --quiet -c ../SHA256SUMS > "$tmp/c2" 2>&1); then good "as-received: $(grep -vc '^#' as-received/SHA256SUMS) files verify against as-received/SHA256SUMS"
else bad "as-received/ differs from its SHA256SUMS"; cat "$tmp/c2"; fi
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
if [ -f results/SHA256SUMS ] && (cd results && sha256sum --quiet -c SHA256SUMS > "$tmp/c4" 2>&1); then good "every result file hashes as listed ($(wc -l < results/SHA256SUMS) files)"
else bad "results/SHA256SUMS missing or not matching"; [ -f "$tmp/c4" ] && cat "$tmp/c4"; fi

say "== 5. verdicts in results/RUN_RECEIPT.json"
python3 -I - <<'PY' || fail=1
import json, sys
r = json.load(open("results/RUN_RECEIPT.json")); v = r["verdicts"]; ok = True
def check(name, cond, detail):
    global ok
    print(("ok    " if cond else "FAIL  ") + f"{name}: {detail}"); ok = ok and bool(cond)
check("inputs", r["inputs"]["inputs_verified"], "as-received verified during the run")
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
check("runner guards", v.get("refined_runner_guards") and gc and all(gc.values()),
      f"{sum(map(bool, gc.values()))}/{len(gc)} offline guard tests pass (results/refined/runner_guards.json)")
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
else:
    print("info  round-1 fake-backend rehearsal not in this receipt (./run.sh --quick)")
cr = v.get("candidate_round1b_fake_marrakesh")
if isinstance(cr, dict):
    print("info  round-1b fake-backend rehearsal (max |dev| at x=5..8, paper-style ODR): " + ", ".join(f"t={t}: {x['odr_max_abs_dev']}" for t, x in sorted(cr.items(), key=lambda kv: float(kv[0]))))
    if isinstance(fm, dict):
        print("info  round-1 rehearsal verdicts by time: " + json.dumps(fm.get("by_time")))
else:
    print("info  round-1b fake-backend rehearsal not in this receipt (./run.sh --quick)")
av = v.get("fake_marrakesh_asis_vs_refined")
if isinstance(av, dict):
    check("as-received runner = refined runner on the fake backend", av.get("passed"), f"counts byte-identical: {av.get('counts')}")
else:
    print("info  as-received fake-backend rehearsal not in this receipt (needs ./run.sh --with-asis-noise)")
g = r["git"]
print(f"info  receipt: {r.get('command')} at commit {g.get('head_at_start')}, code paths changed at start: {g.get('code_paths_changed_at_start')}")
import subprocess
try:
    out = subprocess.run(["git", "diff", "--name-only", str(g.get("head_at_start")), "--", *g.get("code_paths", "").split()],
                         capture_output=True, text=True, timeout=60)
    changed = out.stdout.split() if out.returncode == 0 else None
except (OSError, subprocess.SubprocessError):
    changed = None
if changed is None:
    print("info  cannot compare the receipt's commit with HEAD (no git history here)")
elif changed:
    print(f"info  code paths differ between the receipt's commit and this working tree: {changed}")
else:
    print("info  code paths are unchanged between the receipt's commit and this working tree")
sys.exit(0 if ok else 1)
PY

if [ "${1:-}" = "--network" ]; then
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
