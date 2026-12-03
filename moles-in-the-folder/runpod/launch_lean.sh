#!/usr/bin/env bash
# Checker-arm (Lean arm) pilot: 3 checkers x 3 problems on N8-board, Qwen2.5-7B-Instruct on an A40.
# The driver runs on this Mac against the pod's HTTPS endpoint; every session resumes on rerun.
# Usage: runpod/launch_lean.sh [--pod-id <id>] [--out runs/lean_pilot] [--sessions 10] [--arm N8-board]
#        [--smoke-only] [--gpu "NVIDIA A40"]
# GOLDEN RULE (shared account): pod is named julian-*; DESTROY it the moment the run is done:
#   python3 runpod/pod.py terminate $(cat runs/lean_pilot/pod_id)
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.elan/bin:$PATH"
MODEL="Qwen/Qwen2.5-7B-Instruct"; POD=""; OUT="runs/lean_pilot"; SESS=10; ARM="N8-board"
GPU="NVIDIA A40"; CLOUD="SECURE"; SMOKE_ONLY=0
while [[ $# -gt 0 ]]; do case "$1" in
  --pod-id) POD="$2"; shift 2;;
  --out) OUT="$2"; shift 2;;
  --sessions) SESS="$2"; shift 2;;
  --arm) ARM="$2"; shift 2;;
  --model) MODEL="$2"; shift 2;;
  --gpu) GPU="$2"; shift 2;;
  --cloud) CLOUD="$2"; shift 2;;
  --smoke-only) SMOKE_ONLY=1; shift;;
  *) echo "unknown arg $1"; exit 2;;
esac; done
mkdir -p "$OUT"
LOG="$OUT/launch_$(date +%Y%m%d_%H%M%S).log"; exec > >(tee -a "$LOG") 2>&1
echo "== $(date -u +%FT%TZ) launch_lean model=$MODEL arm=$ARM sessions=$SESS out=$OUT"
lean --version
python3 -c "import sys; sys.path.insert(0,'.'); from harness import judge; judge.api_key()" || { echo "no OpenRouter key"; exit 1; }
if [[ -z "$POD" && -s "$OUT/pod_id" ]]; then
  POD=$(cat "$OUT/pod_id")
  echo "reusing pod_id=$POD from $OUT/pod_id (pass --pod-id to override; delete the file to force a new pod)"
fi
if [[ -z "$POD" ]]; then
  POD=$(python3 runpod/pod.py create --model "$MODEL" --gpu "$GPU" --cloud "$CLOUD" --name julian-swarm-lean \
        | python3 -c 'import sys,json; print(json.load(sys.stdin)["pod_id"])')
  echo "pod_id=$POD"
fi
echo "$POD" > "$OUT/pod_id"
BASE=$(python3 runpod/pod.py wait "$POD")
echo "base_url=$BASE"
caffeinate -i -w $$ &
RUN="python3 -m harness.run --backend vllm --base-url $BASE --model $MODEL --out $OUT"
echo "== smoke: one tiny session per checker (N=2, 5 rounds, oddsum)"
for CK in none judge lean; do
  $RUN --arm smoke --checker "$CK" --problem oddsum --sessions 1 --parallel-sessions 1
done
python3 analysis/checker_arms.py "$OUT" || true
[[ $SMOKE_ONLY -eq 1 ]] && { echo "smoke only; pod $POD still running - terminate with: python3 runpod/pod.py terminate $POD"; exit 0; }
for CK in none judge lean; do
  for PB in pell991 goldbach oddsum; do
    echo "== pilot: checker=$CK problem=$PB ${ARM} x$SESS"
    $RUN --arm "$ARM" --checker "$CK" --problem "$PB" --sessions "$SESS" --parallel-sessions 8
  done
done
echo "== done $(date -u +%FT%TZ)"
python3 analysis/checker_arms.py "$OUT" --json "$OUT/checker_summary.json" || true
echo "== pod $POD is STILL RUNNING. Destroy it now unless more runs follow:"
echo "   python3 runpod/pod.py terminate $POD"
