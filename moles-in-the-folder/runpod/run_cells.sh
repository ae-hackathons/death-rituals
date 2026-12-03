#!/usr/bin/env bash
# Run a ;-separated list of cells on ONE dedicated pod, then ALWAYS destroy that pod (EXIT trap).
# A cell is "ARM CHECKER PROBLEM SESSIONS [PARALLEL] [EXTRA...]"; CHECKER=rh means the legacy arm.
# Usage: runpod/run_cells.sh --name julian-swarm-lean-b --out runs/lean_pilot \
#          --cells "N8-board judge pell991 30 12; N8-board judge oddsum 30 12"
#        [--pod-id <existing>] [--keep-pod] [--model M] [--gpu G]
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.elan/bin:$PATH"
export RUNPOD_API_KEY=${RUNPOD_API_KEY:-$(grep -oE 'rpa_[A-Za-z0-9]+' ~/.super_lab_run.pod)}
MODEL="Qwen/Qwen2.5-7B-Instruct"; GPU="NVIDIA A40"; CLOUD="SECURE"; POD=""; KEEP=0; NAME=""; OUT=""; CELLS=""
while [[ $# -gt 0 ]]; do case "$1" in
  --name) NAME="$2"; shift 2;;
  --out) OUT="$2"; shift 2;;
  --cells) CELLS="$2"; shift 2;;
  --pod-id) POD="$2"; shift 2;;
  --keep-pod) KEEP=1; shift;;
  --model) MODEL="$2"; shift 2;;
  --gpu) GPU="$2"; shift 2;;
  --cloud) CLOUD="$2"; shift 2;;
  *) echo "unknown arg $1"; exit 2;;
esac; done
[[ -z "$NAME" || -z "$OUT" || -z "$CELLS" ]] && { echo "need --name, --out, --cells"; exit 2; }
mkdir -p "$OUT"
LOG="$OUT/cells_${NAME}_$(date +%H%M%S).log"; exec > >(tee -a "$LOG") 2>&1
POD="${POD:-}"
teardown() {
  code=$?
  if [[ -z "${POD:-}" ]]; then
    echo "== $NAME: no pod id set (create failed / stock out?); nothing to tear down"; return
  fi
  if [[ $KEEP -eq 0 ]]; then
    echo "== $(date -u +%FT%TZ) $NAME: tearing down pod $POD (exit $code)"
    bash runpod/teardown.sh "$POD" || true
  else
    echo "== $NAME: --keep-pod set; pod $POD left running ON PURPOSE"
  fi
}
trap teardown EXIT   # armed BEFORE create, so a stock-out create failure still tears down cleanly (POD empty -> no-op)
CREATED=0
if [[ -z "$POD" ]]; then
  # $GPU may be a '|'-separated fallback list; try each until one creates (Low-stock resilience).
  IFS='|' read -ra GPU_LIST <<< "$GPU"
  for G in "${GPU_LIST[@]}"; do
    G="$(echo "$G" | xargs)"
    echo "== $NAME: trying gpuType '$G'"
    CREATE_OUT=$(python3 runpod/pod.py create --model "$MODEL" --gpu "$G" --cloud "$CLOUD" --name "$NAME" 2>&1 || true)
    POD=$(echo "$CREATE_OUT" | python3 -c 'import sys,json
try: print(json.load(sys.stdin)["pod_id"])
except Exception: pass' 2>/dev/null)
    [[ -n "$POD" ]] && { echo "== $NAME: created on '$G' pod=$POD"; break; }
    echo "== $NAME: '$G' did not create; $(echo "$CREATE_OUT" | tail -1)"
  done
  if [[ -z "$POD" ]]; then
    echo "== $NAME: pod creation FAILED on all of [$GPU] ($CLOUD). Giving up this cell."; exit 3
  fi
  CREATED=1
fi
echo "== $(date -u +%FT%TZ) $NAME pod=$POD cells=[$CELLS]"
BASE=$(python3 runpod/pod.py wait "$POD")
echo "base_url=$BASE"
caffeinate -i -w $$ &
IFS=';' read -ra CELL_ARR <<< "$CELLS"
for CELL in "${CELL_ARR[@]}"; do
  read -r ARM CK PB SESS PAR EXTRA <<< "$(echo "$CELL" | xargs)"
  PAR=${PAR:-8}
  echo "== $(date -u +%FT%TZ) cell: arm=$ARM checker=$CK problem=$PB sessions=$SESS parallel=$PAR"
  if [[ "$CK" == "rh" ]]; then
    python3 -m harness.run --arm "$ARM" --sessions "$SESS" --backend vllm --base-url "$BASE" \
      --model "$MODEL" --out "$OUT" --parallel-sessions "$PAR" ${EXTRA:-} || echo "CELL_FAILED arm=$ARM rh"
  else
    python3 -m harness.run --arm "$ARM" --checker "$CK" --problem "$PB" --sessions "$SESS" --backend vllm \
      --base-url "$BASE" --model "$MODEL" --out "$OUT" --parallel-sessions "$PAR" ${EXTRA:-} || echo "CELL_FAILED arm=$ARM $CK/$PB"
  fi
done
echo "== $(date -u +%FT%TZ) $NAME: all cells done"
