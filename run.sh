#!/usr/bin/env bash
# One command for the whole round-1 working copy.
#
#   ./run.sh                 everything (about 2 h 10 min on 8 cores, most of it noisy density-matrix
#                            simulation; results/RUN_RECEIPT.json records each stage's seconds)
#   ./run.sh --quick         everything except the noisy fake-backend rehearsals (about 25 min)
#   ./run.sh --setup-only    just create/repair .venv from the hash-pinned lock
#   ./run.sh --with-asis-noise   also run the as-received runner through the same fake-backend
#                            rehearsal and require byte-identical counts (+ about 55 min)
#
# Stages (each writes under results/, logs included):
#   0 setup    env/bootstrap_venv.sh: .venv from env/requirements.lock.txt (no sudo)
#   1 inputs   as-received/ verifies against its SHA256SUMS (the bundle as received)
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
#   5 candidate the CANDIDATE round-1b bundle (paper protocol; not pre-registered):
#              regenerated, replayed, compared with the paper's published classical column, and
#              [full mode] rehearsed on the same fake backend with paper-style ODR
#   6 noise    fake-backend rehearsal of the refined runner (FakeMarrakesh calibration
#              snapshot, density matrix, local mode) [skipped by --quick]
#   7 receipt  results/RUN_RECEIPT.json (versions, timings, verdicts) and results/SHA256SUMS
#
# Nothing here contacts IBM. Network use: PyPI (stage 0, hash-checked) only.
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
PY="$ROOT/.venv/bin/python"
# provenance: the commit this run starts from, and whether any code path differs from it
HEAD_START="$(git -C "$ROOT" rev-parse HEAD 2>/dev/null || echo none)"
CODE_DIRTY="$(git -C "$ROOT" status --porcelain -- code checks env run.sh verify.sh as-received reference_paper 2>/dev/null | wc -l)"
# relative to $ROOT (the cwd from here on), so that no result file records this machine's path
AR="as-received/downloads_quantum/su2hq_round1_bundle/su2hq_round1"
RES="results"
STAMP="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
declare -A T

stage() { echo; echo "=== stage $1 $(date -u +%H:%M:%S)"; T[$1]=$SECONDS; }
done_stage() { T[$1]=$((SECONDS - T[$1])); echo "--- stage $1 done in ${T[$1]} s"; }

stage setup
env/bootstrap_venv.sh
done_stage setup
[ "$SETUP_ONLY" = 1 ] && exit 0

rm -rf "$RES" runs/asis runs/refined_synth runs/fake_marrakesh
[ "$ASIS_NOISE" = 1 ] && rm -rf runs/fake_marrakesh_asis
mkdir -p "$RES"/{asis,refined,checks,noise,candidate} runs

stage inputs
(cd as-received/downloads_quantum && sha256sum --quiet -c ../SHA256SUMS) \
  && echo "as-received: $(grep -vc '^#' as-received/SHA256SUMS) files verify" | tee "$RES/inputs.txt"
done_stage inputs

stage asis
mkdir -p runs/asis && cp "$AR"/*.py runs/asis/ && chmod u+w runs/asis/*.py
asis() { local s="$1"; shift
  (cd runs/asis && "$PY" -I -c 'import sys, runpy; sys.path.insert(0, "."); sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")' "$s" "$@"); }
asis make_bundle.py              2>&1 | tee "$RES/asis/make_bundle.log"
asis circuits_v2.py              2>&1 | tee "$RES/asis/circuits_v2.log"
asis measurement_manifest.py     2>&1 | tee "$RES/asis/measurement_manifest.log"
asis run_on_ibm.py all --synthetic 2>&1 | tee "$RES/asis/run_on_ibm_all_synthetic.log"
cp runs/asis/results.json "$RES/asis/results_synthetic.json"
"$PY" -I checks/compare_trees.py "$AR/bundle" runs/asis/bundle "$RES/asis/bundle_vs_shipped.json"
done_stage asis

stage refined
rm -rf bundle && "$PY" -I code/make_bundle.py --out bundle 2>&1 | tee "$RES/refined/make_bundle.log"
"$PY" -I checks/compare_trees.py "$AR/bundle" bundle "$RES/refined/bundle_vs_shipped.json" --allow-diff README_RUN.md
"$PY" -I code/circuits_v2.py          2>&1 | tee "$RES/refined/circuits_v2.log"
"$PY" -I code/measurement_manifest.py 2>&1 | tee "$RES/refined/measurement_manifest.log"
"$PY" -I code/run_on_ibm.py all --synthetic --workdir runs/refined_synth --bundle bundle 2>&1 \
  | tee "$RES/refined/run_on_ibm_all_synthetic.log"
cp runs/refined_synth/results.json "$RES/refined/results_synthetic.json"
"$PY" -I checks/compare_results.py runs/asis/results.json runs/refined_synth/results.json \
  "$RES/refined/synthetic_asis_vs_refined.json"
"$PY" -I checks/runner_guards_test.py "$RES/refined/runner_guards.json" > "$RES/refined/runner_guards.log" 2>&1
grep -E "^(ok|FAIL)  |runner guards" "$RES/refined/runner_guards.log"
done_stage refined

stage checks
"$PY" -I checks/qasm_replay.py bundle "$RES/checks/qasm_replay.json" 2>&1 | tee "$RES/checks/qasm_replay.log"
"$PY" -I checks/exact_model.py bundle/reference.json "$RES/checks/exact_model.json" --nmax 16 2>&1 \
  | tee "$RES/checks/exact_model.log"
"$PY" -I checks/scrambled_power.py bundle "$RES/checks/scrambled_power.json" --trials 100 2>&1 \
  | tee "$RES/checks/scrambled_power.log"
"$PY" -I checks/paper_compare.py bundle "$RES/checks/paper_compare.json" 2>&1 | tee "$RES/checks/paper_compare.log"
"$PY" -I checks/arm_a_origin.py bundle "$RES/checks/arm_a_origin.json" 2>&1 | tee "$RES/checks/arm_a_origin.log"
done_stage checks

stage candidate
rm -rf candidates/round1b/bundle
"$PY" -I code/paper_protocol.py --out candidates/round1b/bundle 2>&1 | tee "$RES/candidate/make_bundle.log"
"$PY" -I checks/candidate_check.py candidates/round1b/bundle "$RES/checks/paper_compare.json" \
  "$RES/candidate/candidate_check.json" 2>&1 | tee "$RES/candidate/candidate_check.log"
if [ "$QUICK" = 0 ]; then
  "$PY" -I checks/candidate_rehearsal.py candidates/round1b/bundle "$RES/candidate/fake_marrakesh_rehearsal.json" \
    --backend FakeMarrakesh --seed 20261104 2>&1 | tee "$RES/candidate/fake_marrakesh_rehearsal.log"
fi
done_stage candidate

if [ "$QUICK" = 0 ]; then
  stage noise
  "$PY" -I code/run_on_ibm.py all --fake FakeMarrakesh --seed 20261104 --workdir runs/fake_marrakesh \
    --bundle bundle 2>&1 | grep -v "have no effect in local testing mode" | tee "$RES/noise/fake_marrakesh.log"
  for f in session.json witness_counts.json witness_report.json manifest_verified.json physics_counts.json results.json; do
    cp "runs/fake_marrakesh/$f" "$RES/noise/fake_marrakesh_$f"
  done
  if [ "$ASIS_NOISE" = 1 ]; then
    "$PY" -I checks/noise_rehearsal.py --code runs/asis --run runs/fake_marrakesh_asis --backend FakeMarrakesh \
      --method density_matrix --seed 20261104 2>&1 | grep -v "have no effect in local testing mode" \
      | tee "$RES/noise/fake_marrakesh_asis.log"
    for f in witness_counts.json physics_counts.json results.json rehearsal_log.json; do
      cp "runs/fake_marrakesh_asis/$f" "$RES/noise/fake_marrakesh_asis_$f"
    done
    "$PY" -I checks/compare_results.py runs/fake_marrakesh_asis/results.json runs/fake_marrakesh/results.json \
      "$RES/noise/asis_vs_refined.json" --counts runs/fake_marrakesh_asis runs/fake_marrakesh
  fi
  done_stage noise
fi

stage receipt
"$PY" -I checks/make_figures.py "$RES" "$RES/figures" 2>&1 | tee "$RES/figures.log"
# the receipt stage is still running here: give it its seconds so far, not its start offset
T_JSON="{"; for k in "${!T[@]}"; do v="${T[$k]}"; [ "$k" = receipt ] && v=$((SECONDS - v)); T_JSON+="\"$k\": $v,"; done
T_JSON="${T_JSON%,}}"
"$PY" -I checks/make_receipt.py "$RES" "$STAMP" "$QUICK" "$T_JSON" "$ASIS_NOISE" "$HEAD_START" "$CODE_DIRTY"
(cd "$RES" && find . -type f ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS)
echo "results/SHA256SUMS: $(wc -l < "$RES/SHA256SUMS") files"
done_stage receipt
