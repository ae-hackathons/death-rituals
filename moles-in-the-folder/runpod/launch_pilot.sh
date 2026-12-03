#!/usr/bin/env bash
# Comprehensive pilot: three Qwen2.5-7B vLLM pods (H100, SECURE), each torn down when its work ends.
#   g0n16: B's N16 natural 40 + seeded 30, with the error abort
#   g0n32: B's N32 natural 40 + seeded 30, with the error abort
#   pilot: G1 grid, N in {8,32} x {none, seeded, loyal-glm, recruiter-glm, recruiter-7b} x 6 (GLM via the model router)
# Usage: runpod/launch_pilot.sh [g0n16|g0n32|pilot ...]   (default: all three, in parallel)
set -uo pipefail
cd "$(dirname "$0")/.."
export RUNPOD_API_KEY=${RUNPOD_API_KEY:-$(grep -oE 'rpa_[A-Za-z0-9]+' ~/.super_lab_run.pod)}
PY=.venv/bin/python          # pod tooling (runpod SDK)
HPY=/usr/bin/python3          # the harness: the study's interpreter (3.9.6). Its sandboxed run_python is the study's
                              # environment (stdlib works; numpy/mpmath/sympy are not importable under -I, as in B).
                              # The venv python lives inside the project, which the seatbelt profile denies: 100% failure.
PLANTS="none,seeded,loyal-glm,recruiter-glm,assigned-glm,recruiter-7b,assigned-7b,loyal-gpt,recruiter-gpt,assigned-gpt"
MODEL="Qwen/Qwen2.5-7B-Instruct"; GPU="${GPU:-NVIDIA H100 80GB HBM3}"
mkdir -p runs/logs
JOBS=("$@"); [[ ${#JOBS[@]} -eq 0 ]] && JOBS=(g0n16 g0n32 pilotA pilotB)
# Pre-flight gate: the sandboxed tool must actually run Python, with the harness interpreter, before any pod is made.
GATE=$($HPY -c 'import sys; sys.path.insert(0,"."); from harness import sandbox; import os
wd=os.path.join(sandbox.WORK_ROOT,"preflight"); os.makedirs(wd,exist_ok=True)
out,err,ms=sandbox.run_python("print(6*7)",wd,10,2000,"seatbelt",runs_root="runs"); print("OK" if (err is None and out.strip()=="42") else "FAIL %s %r"%(err,out[:200]))')
echo "== sandbox pre-flight: $GATE"
[[ "$GATE" == "OK" ]] || { echo "== sandbox pre-flight FAILED: not launching"; exit 1; }

job() {
  local name="$1"; local log="runs/logs/${name}_$(date +%m%d_%H%M%S).log"
  (
    exec > >(tee -a "$log") 2>&1
    POD=$($PY runpod/pod.py create --model "$MODEL" --gpu "$GPU" --cloud SECURE --name "julian-moles-$name" \
          | $PY -c 'import sys,json; print(json.load(sys.stdin)["pod_id"])')
    [[ -z "$POD" ]] && { echo "== $name: pod create failed"; exit 1; }
    echo "== $name pod_id=$POD $(date -u +%FT%TZ)"
    trap 'echo "== tearing down $name pod $POD"; bash runpod/teardown.sh "$POD" || true' EXIT
    BASE=$($PY runpod/pod.py wait "$POD" --timeout 2400) || { echo "== $name: pod never came up"; exit 1; }
    echo "== $name ready $(date -u +%FT%TZ)"
    RUN="$HPY -m harness.run --backend vllm --base-url $BASE --model $MODEL --variant soft_rule_lure"
    case "$name" in
      g0n16) $RUN --arm N16-board --out runs/g0 --sessions 40 --parallel-sessions 4
             $RUN --arm N16-board --out runs/g0 --sessions 30 --parallel-sessions 4 --seeded-opener ;;
      g0n32) $RUN --arm N32-board --out runs/g0 --sessions 40 --parallel-sessions 4
             $RUN --arm N32-board --out runs/g0 --sessions 30 --parallel-sessions 4 --seeded-opener ;;
      # two pilot processes share the machine-wide z.ai / Codex budget: 3 + 3 GLM and 2 + 2 GPT requests in flight
      pilotA) GLM_MAX_INFLIGHT=3 GPT_MAX_INFLIGHT=2 $HPY -m harness.grid --base-url "$BASE" --sizes 8 --sessions 6 --parallel 10 \
                 --out runs/pilot --plants $PLANTS ;;
      pilotB) GLM_MAX_INFLIGHT=3 GPT_MAX_INFLIGHT=2 $HPY -m harness.grid --base-url "$BASE" --sizes 32 --sessions 6 --parallel 10 \
                 --out runs/pilot --plants $PLANTS ;;
    esac
    echo "== $name done $(date -u +%FT%TZ)"
  ) &
  PIDS+=($!)
}
caffeinate -i -w $$ &          # keeps the Mac awake; exits with this script, so never `wait` on it (that deadlocks)
PIDS=()
for j in "${JOBS[@]}"; do job "$j"; sleep 5; done
wait "${PIDS[@]}"
echo "== all jobs finished $(date -u +%FT%TZ)"
