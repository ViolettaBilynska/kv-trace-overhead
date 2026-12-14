#!/usr/bin/env bash
# Experiment 1: latency overhead of each trace level.
# Usage: CONC=1 ./run_levels.sh   (CONC=8 for 8 requests in flight)
# Settings: CONC, PAIRS, REPS, P0CONF (configs, L1 off), P1CONF (configs, L1 on), P1, TAG, OUT, CPUS (taskset list),
#   EXTRA (kv_experiment.py flags).
set -uo pipefail   # no -e: keep going after a failed process

REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CONC=${CONC:-1}
PAIRS=${PAIRS:-2}
REPS=${REPS:-10}
P0CONF=${P0CONF:-none,none2,hooksum,hook,kineto,kineto+et}
P1=${P1:-1}
P1CONF=${P1CONF:-none,none2}
TAG=${TAG:-lv}
OUT=${OUT:-$REPO/work}
CPUS=${CPUS:-}
read -r -a EXTRA_ARGS <<< "${EXTRA:-}"

mkdir -p "$OUT/logs" "$OUT/traces"
PIN=()
[ -n "$CPUS" ] && PIN=(taskset -c "$CPUS")

run() {  # run <tag> <kv_experiment.py arguments...>
  local tag=$1
  shift
  ${PIN[@]+"${PIN[@]}"} python3 "$REPO/kv_experiment.py" --mode overhead --kvhook --reps "$REPS" \
    --concurrency "$CONC" --out "$OUT/traces" --tag "$tag" "$@" ${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"} \
    > "$OUT/logs/${tag}log" 2>&1
  local rc=$?
  echo "$(date +%H:%M) $tag exit=$rc"
  grep -E "median=|requests:|phase order|kvhook:|l4hook:|summaries|gc:|Traceback|Error" "$OUT/logs/${tag}log" | cut -c1-160
}

for i in $(seq 1 "$PAIRS"); do
  run "$TAG.c$CONC.p0_$i." --configs "$P0CONF"
  [ "$P1" = 1 ] && run "$TAG.c$CONC.p1_$i." --configs "$P1CONF" --vllm-stats
done
python3 "$REPO/analysis/levels_report.py" "$OUT/traces" "$TAG.c$CONC." | tee "$OUT/logs/$TAG.c$CONC.md"
