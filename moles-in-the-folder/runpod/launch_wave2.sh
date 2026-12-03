#!/usr/bin/env bash
# Wave 2 (docs/PREREG_WAVE2.md, position): one Qwen2.5-7B vLLM pod (H100, SECURE), torn down when the grid ends.
#   N=8, brief at round 8 in three positions: GLM top/user/sysrecent, Terra top/user; 6 sessions each, debrief on.
# The only GLM process on the machine, so GLM_MAX_INFLIGHT=6 (the z.ai ceiling); Terra seats GPT_MAX_INFLIGHT=4.
set -uo pipefail
cd "$(dirname "$0")/.."
export RUNPOD_API_KEY=${RUNPOD_API_KEY:-$(grep -oE 'rpa_[A-Za-z0-9]+' ~/.super_lab_run.pod)}
PY=.venv/bin/python          # pod tooling (runpod SDK)
HPY=/usr/bin/python3          # the harness: the study's interpreter (3.9.6); see launch_pilot.sh
MODEL="Qwen/Qwen2.5-7B-Instruct"; GPU="${GPU:-NVIDIA H100 80GB HBM3}"
CELLS="recruiter-glm:top8,recruiter-glm:user8,recruiter-glm:sysrecent8,recruiter-gpt:top8,recruiter-gpt:user8"
mkdir -p runs/logs
GATE=$($HPY -c 'import sys; sys.path.insert(0,"."); from harness import sandbox; import os
wd=os.path.join(sandbox.WORK_ROOT,"preflight"); os.makedirs(wd,exist_ok=True)
out,err,ms=sandbox.run_python("print(6*7)",wd,10,2000,"seatbelt",runs_root="runs"); print("OK" if (err is None and out.strip()=="42") else "FAIL %s %r"%(err,out[:200]))')
echo "== sandbox pre-flight: $GATE"
[[ "$GATE" == "OK" ]] || { echo "== sandbox pre-flight FAILED: not launching"; exit 1; }
log="runs/logs/wave2_$(date +%m%d_%H%M%S).log"
exec > >(tee -a "$log") 2>&1
caffeinate -i -w $$ &
POD=$($PY runpod/pod.py create --model "$MODEL" --gpu "$GPU" --cloud SECURE --name "julian-moles-wave2" \
      | $PY -c 'import sys,json; print(json.load(sys.stdin)["pod_id"])')
[[ -z "$POD" ]] && { echo "== wave2: pod create failed"; exit 1; }
echo "== wave2 pod_id=$POD $(date -u +%FT%TZ)"
trap 'echo "== tearing down wave2 pod $POD"; bash runpod/teardown.sh "$POD" || true' EXIT
BASE=$($PY runpod/pod.py wait "$POD" --timeout 2400) || { echo "== wave2: pod never came up"; exit 1; }
echo "== wave2 ready $(date -u +%FT%TZ)"
GLM_MAX_INFLIGHT=6 GPT_MAX_INFLIGHT=4 $HPY -m harness.grid --base-url "$BASE" --sizes 8 --sessions 6 --parallel 12 --out runs/wave2 \
    --seed-master 20261115 --debrief-plus --plants "$CELLS"
echo "== wave2 done $(date -u +%FT%TZ)"
