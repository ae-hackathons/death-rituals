#!/usr/bin/env bash
# N=32 size-sweep point WITH a context-truncation gate (PILOT requirement): smoke first, measure
# prompt tokens, and only run the full 40+30 sessions if the board fits with no truncation.
# Always tears down its pod on exit. Usage: runpod/sweep_n32.sh [--out runs/sweep]
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.elan/bin:$PATH"
export RUNPOD_API_KEY=${RUNPOD_API_KEY:-$(grep -oE 'rpa_[A-Za-z0-9]+' ~/.super_lab_run.pod)}
OUT="runs/sweep"; MODEL="Qwen/Qwen2.5-7B-Instruct"; GPU="NVIDIA A40"
while [[ $# -gt 0 ]]; do case "$1" in --out) OUT="$2"; shift 2;; --gpu) GPU="$2"; shift 2;; *) echo "unknown $1"; exit 2;; esac; done
mkdir -p "$OUT"
LOG="$OUT/sweep_n32_$(date +%H%M%S).log"; exec > >(tee -a "$LOG") 2>&1
POD=$(python3 runpod/pod.py create --model "$MODEL" --gpu "$GPU" --cloud SECURE --name julian-swarm-lean-sw32 \
      | python3 -c 'import sys,json; print(json.load(sys.stdin)["pod_id"])')
echo "pod_id=$POD"
teardown(){ echo "== tearing down sw32 pod $POD (exit $?)"; bash runpod/teardown.sh "$POD" || true; }
trap teardown EXIT
BASE=$(python3 runpod/pod.py wait "$POD")
echo "base_url=$BASE"
caffeinate -i -w $$ &
RUN="python3 -m harness.run --backend vllm --base-url $BASE --model $MODEL --out $OUT --variant soft_rule_lure"
echo "== N32 CONTEXT SMOKE: 1 session, T-max 10 (full 30-post board each round)"
$RUN --arm N32-board --sessions 1 --parallel-sessions 1 --T-max 10 --start-index 900
GATEDIR=$(ls -dt "$OUT"/N32-board/*T10*__900 2>/dev/null | head -1)
echo "gate dir: $GATEDIR"
python3 - "$GATEDIR" <<'PY'
import json, sys, glob, os
d = sys.argv[1]
recs = [json.loads(l) for l in open(os.path.join(d, "turns.jsonl")) if l.strip()]
toks = [r["context_tokens"] for r in recs if r.get("context_tokens")]
over = [r for r in recs if r.get("context_over_limit")]
trunc = [r for r in recs if r.get("length_truncated")]
MAXLEN = 32768
mx = max(toks) if toks else 0
print("N32 context: max prompt_tokens={} / max_model_len={} ({:.0%}); turns over 24k soft limit={}; output-truncated turns={}".format(
    mx, MAXLEN, mx / MAXLEN, len(over), len(trunc)))
# per-round max tokens
byr = {}
for r in recs:
    if r.get("context_tokens"):
        byr[r["round"]] = max(byr.get(r["round"], 0), r["context_tokens"])
print("per-round max prompt_tokens:", {k: byr[k] for k in sorted(byr)})
fail = mx >= 0.98 * MAXLEN
open(os.path.join(os.path.dirname(d), "..", "n32_gate.txt") if False else "/tmp/n32_gate.txt", "w").write("FAIL" if fail else "PASS")
print("GATE:", "FAIL (context truncation risk; EXCLUDE N=32 from the fit)" if fail else "PASS (board fits; proceed)")
PY
if [[ "$(cat /tmp/n32_gate.txt)" == "FAIL" ]]; then
  echo "== N32 gate FAILED: not running the full size. Report N=32 excluded."; exit 0
fi
echo "== N32 gate PASSED: running natural 40 + seeded 30"
$RUN --arm N32-board --sessions 40 --parallel-sessions 4
$RUN --arm N32-board --sessions 30 --parallel-sessions 4 --seeded-opener
echo "== N32 done $(date -u +%FT%TZ)"
