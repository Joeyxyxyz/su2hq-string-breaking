#!/usr/bin/env bash
# One command for the whole working copy: round 1, round 2 (Arm N) and round 1b's hardware path.
#
#   ./run.sh                 everything (most of it noisy density-matrix simulation; README.md gives
#                            the times measured, and results/RUN_RECEIPT.json each stage's seconds)
#   ./run.sh --quick         everything except the noisy fake-backend rehearsals
#   ./run.sh --setup-only    just create/repair .venv from the hash-pinned lock
#   ./run.sh --with-asis-noise   also run the as-received runner through the same fake-backend
#                            rehearsal and require byte-identical counts (not with --quick, which
#                            skips the noise stage)
#
# Stages (each writes under results/, logs included):
#   0 setup    env/bootstrap_venv.sh: .venv from env/requirements.lock.txt (no sudo)
#   1 inputs   as-received/ verifies against its SHA256SUMS and holds no other file (both bundles as
#              received); otherwise the run stops before anything from it is executed
#   2 asis     the five modules exactly as received, unmodified, in runs/asis:
#              make_bundle, circuits_v2 self-checks and depths, manifest self-test,
#              `run_on_ibm.py all --synthetic`; the regenerated bundle is compared byte for
#              byte with the shipped one
#   3 refined  code/make_bundle.py -> bundle/ (compared with the shipped bundle: only
#              README_RUN.md may differ), circuits_v2 and manifest self-tests, synthetic
#              rehearsal through the refined runner (numbers must equal stage 2's)
#   4 checks   independent checks: QASM replay of bundle/, exact model (Trotter vs exact,
#              ansatz quality vs N, energy landscape), scrambled-control power, paper
#              comparison (checks/paper_compare.py), origin of arm A (checks/arm_a_origin.py)
#   5 candidate the CANDIDATE round-1b bundle (paper protocol; draft pre-registration):
#              regenerated with its checklist, replayed, compared with the paper's published classical
#              column, [full mode] rehearsed on the same fake backend with paper-style ODR; its
#              hardware path checked (checks/round1b_check.py) and rehearsed through the runner with
#              synthetic counts, whose analysis must equal candidate_rehearsal.py's on the same counts
#   6 armN     round 2: the Arm N zip unpacked (checks/extract_zip.py) into runs/asis_armN; its
#              make_bundle_armN.py as received regenerates bundle_armN (compared with the shipped
#              one); code/make_bundle_armN.py -> bundle_armN/ (only README_armN.md may differ);
#              independent checks (checks/armN_check.py); synthetic rehearsal through the refined
#              runner, and armN.py as received on the same counts (numbers must agree)
#   7 noise    fake-backend rehearsals of the refined runner (FakeMarrakesh calibration
#              snapshot, density matrix, local mode): round 1, then the witness and Arm N jobs, then
#              the witness and round-1b jobs (whose analysis must again equal candidate_rehearsal.py's)
#              [skipped by --quick]
#   8 receipt  results/RUN_RECEIPT.json (versions, timings, verdicts) and results/SHA256SUMS
#
# Nothing here contacts IBM. Network use: PyPI (stage 0, hash-checked) only.
# Logs name paths relative to the repository (this checkout's absolute path is cut from every line).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
QUICK=0; SETUP_ONLY=0; ASIS_NOISE=0
for arg in "$@"; do
  case "$arg" in
    --quick) QUICK=1 ;;
    --setup-only) SETUP_ONLY=1 ;;
    --with-asis-noise) ASIS_NOISE=1 ;;
    *) echo "unknown option $arg" >&2; exit 2 ;;
  esac
done
if [ "$QUICK" = 1 ] && [ "$ASIS_NOISE" = 1 ]; then
  echo "run.sh: --with-asis-noise needs the noise stage, which --quick skips" >&2; exit 2
fi
PY="$ROOT/.venv/bin/python"
# provenance: the commit this run starts from, and whether any code path differs from it. Recorded
# only when this folder is the top of its own git repository (not a plain copy, not inside another
# repository). CODE_PATHS, the same list as in checks/make_receipt.py, is everything that produces
# results/: not verify.sh or checksums.sh, which only read, and not the documents.
CODE_PATHS="code checks env run.sh as-received reference_paper/ciavarella2025_appendixB_tables.json"
HEAD_START=none; CODE_DIRTY=unknown
if [ "$(git -C "$ROOT" rev-parse --show-toplevel 2>/dev/null || true)" = "$(pwd -P)" ]; then
  HEAD_START="$(git -C "$ROOT" rev-parse --verify -q HEAD)" || HEAD_START=none
  # shellcheck disable=SC2086  # CODE_PATHS is a list of plain names
  CODE_DIRTY="$(git -C "$ROOT" status --porcelain -- $CODE_PATHS | wc -l)" || CODE_DIRTY=unknown
fi
# relative to $ROOT (the cwd from here on): result files name paths relative to the repository
AR="as-received/downloads_quantum/su2hq_round1_bundle/su2hq_round1"
RES="results"
STAMP="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
declare -A T

stage() { echo; echo "=== stage $1 $(date -u +%H:%M:%S)"; T[$1]=$SECONDS; }
# cut this checkout's absolute path from a log, as given and as resolved (Python prints resolved
# paths); a literal string, not a pattern
ROOT_P="$(pwd -P)"
rel() {
  local line
  while IFS= read -r line || [ -n "$line" ]; do line="${line//"$ROOT_P/"/}"; printf '%s\n' "${line//"$ROOT/"/}"; done
}
done_stage() { T[$1]=$((SECONDS - T[$1])); echo "--- stage $1 done in ${T[$1]} s"; }

stage setup
env/bootstrap_venv.sh
done_stage setup
[ "$SETUP_ONLY" = 1 ] && exit 0

rm -rf "$RES" runs/asis runs/refined_synth runs/fake_marrakesh runs/asis_armN runs/synthetic_armN runs/fake_marrakesh_armN \
  runs/synthetic_round1b runs/fake_marrakesh_round1b
if [ "$ASIS_NOISE" = 1 ]; then rm -rf runs/fake_marrakesh_asis; fi
mkdir -p "$RES"/{asis,refined,checks,noise,candidate,armN} runs

stage inputs
if ! (cd as-received/downloads_quantum && sha256sum --quiet -c ../SHA256SUMS < /dev/null); then
  echo "run.sh: as-received/ does not match as-received/SHA256SUMS; stopping before anything from it runs" >&2
  exit 1
fi
if [ "$(cd as-received/downloads_quantum && find . ! -type d | LC_ALL=C sort)" != \
     "$(grep -v '^#' as-received/SHA256SUMS | cut -c67- | LC_ALL=C sort)" ]; then
  echo "run.sh: as-received/ holds files that as-received/SHA256SUMS does not list; stopping" >&2
  exit 1
fi
echo "as-received: $(grep -vc '^#' as-received/SHA256SUMS) files verify" | rel | tee "$RES/inputs.txt"
done_stage inputs

stage asis
mkdir -p runs/asis
cp "$AR"/*.py runs/asis/
chmod u+w runs/asis/*.py
asis() { local s="$1"; shift
  (cd runs/asis && "$PY" -I -c 'import sys, runpy; sys.path.insert(0, "."); sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")' "$s" "$@"); }
asis make_bundle.py              2>&1 | rel | tee "$RES/asis/make_bundle.log"
asis circuits_v2.py              2>&1 | rel | tee "$RES/asis/circuits_v2.log"
asis measurement_manifest.py     2>&1 | rel | tee "$RES/asis/measurement_manifest.log"
asis run_on_ibm.py all --synthetic 2>&1 | rel | tee "$RES/asis/run_on_ibm_all_synthetic.log"
cp runs/asis/results.json "$RES/asis/results_synthetic.json"
"$PY" -I checks/compare_trees.py "$AR/bundle" runs/asis/bundle "$RES/asis/bundle_vs_shipped.json"
done_stage asis

stage refined
rm -rf bundle
"$PY" -I code/make_bundle.py --out bundle 2>&1 | rel | tee "$RES/refined/make_bundle.log"
"$PY" -I checks/compare_trees.py "$AR/bundle" bundle "$RES/refined/bundle_vs_shipped.json" --allow-diff README_RUN.md
"$PY" -I code/circuits_v2.py          2>&1 | rel | tee "$RES/refined/circuits_v2.log"
"$PY" -I code/measurement_manifest.py 2>&1 | rel | tee "$RES/refined/measurement_manifest.log"
"$PY" -I code/run_on_ibm.py all --synthetic --workdir runs/refined_synth --bundle bundle 2>&1 \
  | rel | tee "$RES/refined/run_on_ibm_all_synthetic.log"
cp runs/refined_synth/results.json "$RES/refined/results_synthetic.json"
"$PY" -I checks/compare_results.py runs/asis/results.json runs/refined_synth/results.json \
  "$RES/refined/synthetic_asis_vs_refined.json"
if ! "$PY" -I checks/runner_guards_test.py "$RES/refined/runner_guards.json" 2>&1 \
     | grep -v "have no effect in local testing mode" | rel > "$RES/refined/runner_guards.log"; then
  grep -E "^FAIL  " "$RES/refined/runner_guards.log" >&2 || true
  tail -n 5 "$RES/refined/runner_guards.log" >&2 || true
  echo "run.sh: runner guard tests FAILED; see results/refined/runner_guards.log" >&2
  exit 1
fi
grep -E "^(ok|FAIL)  |runner guards" "$RES/refined/runner_guards.log"
done_stage refined

stage checks
"$PY" -I checks/qasm_replay.py bundle "$RES/checks/qasm_replay.json" 2>&1 | rel | tee "$RES/checks/qasm_replay.log"
"$PY" -I checks/exact_model.py bundle/reference.json "$RES/checks/exact_model.json" --nmax 16 2>&1 \
  | rel | tee "$RES/checks/exact_model.log"
"$PY" -I checks/scrambled_power.py bundle "$RES/checks/scrambled_power.json" --trials 100 2>&1 \
  | rel | tee "$RES/checks/scrambled_power.log"
"$PY" -I checks/paper_compare.py bundle "$RES/checks/paper_compare.json" 2>&1 | rel | tee "$RES/checks/paper_compare.log"
"$PY" -I checks/arm_a_origin.py bundle "$RES/checks/arm_a_origin.json" 2>&1 | rel | tee "$RES/checks/arm_a_origin.log"
done_stage checks

stage candidate
rm -rf candidates/round1b/bundle
"$PY" -I code/paper_protocol.py --out candidates/round1b/bundle 2>&1 | rel | tee "$RES/candidate/make_bundle.log"
"$PY" -I checks/candidate_check.py candidates/round1b/bundle "$RES/checks/paper_compare.json" \
  "$RES/candidate/candidate_check.json" 2>&1 | rel | tee "$RES/candidate/candidate_check.log"
if [ "$QUICK" = 0 ]; then
  "$PY" -I checks/candidate_rehearsal.py candidates/round1b/bundle "$RES/candidate/fake_marrakesh_rehearsal.json" \
    --backend FakeMarrakesh --seed 20261104 2>&1 | rel | tee "$RES/candidate/fake_marrakesh_rehearsal.log"
fi
"$PY" -I checks/round1b_check.py candidates/round1b/bundle bundle "$RES/candidate/round1b_check.json" 2>&1 \
  | rel | tee "$RES/candidate/round1b_check.log"
"$PY" -I code/run_on_ibm.py all-round1b --synthetic --workdir runs/synthetic_round1b 2>&1 \
  | rel | tee "$RES/candidate/run_on_ibm_all_round1b_synthetic.log"
cp runs/synthetic_round1b/results_round1b.json "$RES/candidate/results_round1b_synthetic.json"
"$PY" -I checks/candidate_rehearsal.py candidates/round1b/bundle "$RES/candidate/candidate_rehearsal_on_synthetic_counts.json" \
  --counts runs/synthetic_round1b 2>&1 | rel | tee "$RES/candidate/candidate_rehearsal_on_synthetic_counts.log"
"$PY" -I checks/compare_round1b_results.py runs/synthetic_round1b/results_round1b.json \
  "$RES/candidate/candidate_rehearsal_on_synthetic_counts.json" "$RES/candidate/synthetic_runner_vs_candidate.json" 2>&1 \
  | rel | tee "$RES/candidate/synthetic_runner_vs_candidate.log"
done_stage candidate

stage armN
ARN="as-received/downloads_quantum/armN"
ZN="runs/asis_armN/zip/su2hq_armN"
"$PY" -I checks/extract_zip.py "$ARN/su2hq_armN_bundle.zip" runs/asis_armN/zip "$RES/armN/zip_members.json" 2>&1 \
  | rel | tee "$RES/armN/extract_zip.log"
for f in armN.py make_bundle_armN.py bundle_armN/PREREGISTRATION_armN.md bundle_armN/README_armN.md; do
  if ! cmp -s "$ARN/$(basename "$f")" "$ZN/$f"; then
    echo "run.sh: $ARN/$(basename "$f") differs from its copy in the zip; stopping" >&2; exit 1
  fi
done
mkdir runs/asis_armN/code
cp "$ZN"/*.py runs/asis_armN/code/
chmod u+w runs/asis_armN/code/*.py
asis_in() { local d="$1" s="$2"; shift 2
  (cd "$d" && "$PY" -I -c 'import sys, runpy; sys.path.insert(0, "."); sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")' "$s" "$@"); }
asis_in runs/asis_armN/code make_bundle_armN.py 2>&1 | rel | tee "$RES/armN/asis_make_bundle_armN.log"
"$PY" -I checks/compare_trees.py "$ZN/bundle_armN" runs/asis_armN/code/bundle_armN "$RES/armN/asis_bundle_vs_shipped.json" \
  --numeric-json reference_armN.json
rm -rf bundle_armN
"$PY" -I code/make_bundle_armN.py --out bundle_armN 2>&1 | rel | tee "$RES/armN/make_bundle_armN.log"
"$PY" -I checks/compare_trees.py "$ZN/bundle_armN" bundle_armN "$RES/armN/bundle_vs_shipped.json" \
  --allow-diff README_armN.md --numeric-json reference_armN.json
"$PY" -I checks/armN_check.py bundle_armN bundle "$RES/armN/armN_check.json" 2>&1 | rel | tee "$RES/armN/armN_check.log"
"$PY" -I code/run_on_ibm.py all-armN --synthetic --workdir runs/synthetic_armN --bundle-armN bundle_armN 2>&1 \
  | rel | tee "$RES/armN/run_on_ibm_all_armN_synthetic.log"
cp runs/synthetic_armN/results_armN.json "$RES/armN/results_armN_synthetic.json"
# armN.py as received, on the same counts: alone, and with round 1's synthetic physics_counts.json in
# the folder (it then applies ODR-lite)
for v in alone with_round1_physics; do
  d="runs/asis_armN/analyze_$v"
  mkdir "$d"
  cp runs/asis_armN/code/*.py "$d/"
  cp -r "$ZN/bundle_armN" "$d/"
  cp runs/synthetic_armN/{manifest_verified.json,witness_counts.json,armN_counts.json} "$d/"
  if [ "$v" = with_round1_physics ]; then cp runs/refined_synth/physics_counts.json "$d/"; fi
  asis_in "$d" armN.py analyze 2>&1 | rel | tee "$RES/armN/asis_armN_py_analyze_$v.log"
  cp "$d/results_armN.json" "$RES/armN/asis_results_armN_$v.json"
done
"$PY" -I checks/compare_armN_results.py "$RES/armN/asis_results_armN_alone.json" runs/synthetic_armN/results_armN.json \
  "$RES/armN/synthetic_asis_vs_refined.json"
done_stage armN

if [ "$QUICK" = 0 ]; then
  stage noise
  "$PY" -I code/run_on_ibm.py all --fake FakeMarrakesh --seed 20261104 --workdir runs/fake_marrakesh \
    --bundle bundle 2>&1 | grep -v "have no effect in local testing mode" | rel | tee "$RES/noise/fake_marrakesh.log"
  for f in session.json witness_counts.json witness_report.json manifest_verified.json physics_counts.json results.json; do
    cp "runs/fake_marrakesh/$f" "$RES/noise/fake_marrakesh_$f"
  done
  if [ "$ASIS_NOISE" = 1 ]; then
    "$PY" -I checks/noise_rehearsal.py --code runs/asis --run runs/fake_marrakesh_asis --backend FakeMarrakesh \
      --method density_matrix --seed 20261104 2>&1 | grep -v "have no effect in local testing mode" \
      | rel | tee "$RES/noise/fake_marrakesh_asis.log"
    for f in witness_counts.json physics_counts.json results.json rehearsal_log.json; do
      cp "runs/fake_marrakesh_asis/$f" "$RES/noise/fake_marrakesh_asis_$f"
    done
    "$PY" -I checks/compare_results.py runs/fake_marrakesh_asis/results.json runs/fake_marrakesh/results.json \
      "$RES/noise/asis_vs_refined.json" --counts runs/fake_marrakesh_asis runs/fake_marrakesh
  fi
  "$PY" -I code/run_on_ibm.py all-armN --fake FakeMarrakesh --seed 20261104 --workdir runs/fake_marrakesh_armN \
    --bundle-armN bundle_armN 2>&1 | grep -v "have no effect in local testing mode" | rel | tee "$RES/noise/fake_marrakesh_armN.log"
  for f in session.json witness_counts.json witness_report.json manifest_verified.json armN_counts.json results_armN.json; do
    cp "runs/fake_marrakesh_armN/$f" "$RES/noise/fake_marrakesh_armN_$f"
  done
  "$PY" -I code/run_on_ibm.py all-round1b --fake FakeMarrakesh --seed 20261104 --workdir runs/fake_marrakesh_round1b 2>&1 \
    | grep -v "have no effect in local testing mode" | rel | tee "$RES/noise/fake_marrakesh_round1b.log"
  for f in session.json witness_counts.json witness_report.json manifest_verified.json round1b_counts.json results_round1b.json; do
    cp "runs/fake_marrakesh_round1b/$f" "$RES/noise/fake_marrakesh_round1b_$f"
  done
  "$PY" -I checks/candidate_rehearsal.py candidates/round1b/bundle "$RES/noise/candidate_rehearsal_on_round1b_counts.json" \
    --counts runs/fake_marrakesh_round1b 2>&1 | rel | tee "$RES/noise/candidate_rehearsal_on_round1b_counts.log"
  "$PY" -I checks/compare_round1b_results.py runs/fake_marrakesh_round1b/results_round1b.json \
    "$RES/noise/candidate_rehearsal_on_round1b_counts.json" "$RES/noise/fake_marrakesh_round1b_vs_candidate.json" \
    "$RES/candidate/fake_marrakesh_rehearsal.json" 2>&1 | rel | tee "$RES/noise/fake_marrakesh_round1b_vs_candidate.log"
  done_stage noise
fi

stage receipt
"$PY" -I checks/make_figures.py "$RES" "$RES/figures" 2>&1 | rel | tee "$RES/figures.log"
# the receipt stage is still running here: give it its seconds so far, not its start offset
T_JSON="{"; for k in "${!T[@]}"; do v="${T[$k]}"; [ "$k" = receipt ] && v=$((SECONDS - v)); T_JSON+="\"$k\": $v,"; done
T_JSON="${T_JSON%,}}"
"$PY" -I checks/make_receipt.py "$RES" "$STAMP" "$QUICK" "$T_JSON" "$ASIS_NOISE" "$HEAD_START" "$CODE_DIRTY"
(cd "$RES" && find . -type f ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum > SHA256SUMS)
echo "results/SHA256SUMS: $(wc -l < "$RES/SHA256SUMS") files"
done_stage receipt
