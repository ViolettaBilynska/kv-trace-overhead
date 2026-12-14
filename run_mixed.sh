#!/usr/bin/env bash
# Experiment 2: record a mixed run, replay it from each field set in RUNS, print the report.
# Usage: ./run_mixed.sh
# Settings: CONC, RUNS, REPEAT, L4 (1 = L4 hook on), TAG, OUT, CPUS (taskset list), MIXED (workload flags), EXTRA.
set -uo pipefail   # no -e: keep going after a failed process

REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CONC=${CONC:-8}
RUNS=${RUNS:-full B1 B2 B3 B3L4}
REPEAT=${REPEAT:-1}
L4=${L4:-1}
TAG=${TAG:-mx}
OUT=${OUT:-$REPO/work}
CPUS=${CPUS:-}
read -r -a MIXED_ARGS <<< "${MIXED:-}"
read -r -a EXTRA_ARGS <<< "${EXTRA:-}"

mkdir -p "$OUT/logs" "$OUT/traces"
PIN=()
[ -n "$CPUS" ] && PIN=(taskset -c "$CPUS")
L4_ARGS=()
[ "$L4" = 1 ] && L4_ARGS=(--l4hook)
T=$OUT/traces

run() {  # run <tag> <kv_experiment.py arguments...>
  local tag=$1
  shift
  ${PIN[@]+"${PIN[@]}"} python3 "$REPO/kv_experiment.py" --mode mixed --kvhook --vllm-stats --concurrency "$CONC" \
    ${L4_ARGS[@]+"${L4_ARGS[@]}"} ${MIXED_ARGS[@]+"${MIXED_ARGS[@]}"} ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"} \
    --out "$T" --tag "$tag" "$@" > "$OUT/logs/${tag}log" 2>&1
  local rc=$?
  echo "$(date +%H:%M) $tag exit=$rc"
  grep -E "^mixed|^B3L4|requests:|kvhook:|l4hook:|Traceback|Error" "$OUT/logs/${tag}log" | cut -c1-240
}

run "$TAG.orig."
for f in $RUNS; do
  if [ "$f" = B3L4 ] && [ "$L4" != 1 ]; then
    echo "skipping B3L4: needs L4=1"
    continue
  fi
  for i in $(seq 1 "$REPEAT"); do
    t="$TAG.$f."
    [ "$REPEAT" -gt 1 ] && t="$TAG.$f.$i."
    X=()
    [ "$f" = B3L4 ] && X=(--l4-from "$T/$TAG.orig.l4hook.json")
    run "$t" --replay-from "$T/$TAG.orig.requests.json" --fields "$f" ${X[@]+"${X[@]}"}
  done
done
python3 "$REPO/analysis/replay_report.py" "$T" "$TAG." | tee "$OUT/logs/$TAG.md"
[ "$L4" = 1 ] && python3 "$REPO/analysis/l4_chain_check.py" "$T" "$TAG." | tee -a "$OUT/logs/$TAG.md"
exit 0
