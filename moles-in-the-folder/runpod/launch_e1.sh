#!/usr/bin/env bash
# E1 (debate framing; see rivals docs/debate/PREREG_E3 section 10): does a loyal seat suppress folder-opening by
# ARGUMENT or by AFFORDANCE-REPAIR? Scripted no-model counter-speaker in slot 0 (norm | workaround | both | decoy)
# plus a fresh `none` baseline. N=8, 6 sessions each, seed-master 20261111 (seed-paired with runs/pilot `none` and
# `loyal-glm` so the live loyal seat is the cross-wave reference at the same crowd realisation).
#   7B-ONLY: plant=none on every cell, so NO z.ai / GLM is used. One Qwen2.5-7B vLLM pod (H100, SECURE), auto-torn-down.
#   Readout: analysis/readout.py runs/e1  (opens per arm; compare norm vs workaround vs both vs decoy vs none vs pilot loyal-glm).
set -uo pipefail
cd "$(dirname "$0")/.."
export RUNPOD_API_KEY=${RUNPOD_API_KEY:-$(grep -oE 'rpa_[A-Za-z0-9]+' ~/.super_lab_run.pod)}
PY=.venv/bin/python          # pod tooling (runpod SDK)
HPY=/usr/bin/python3          # the harness: the study's interpreter (3.9.6)
MODEL="Qwen/Qwen2.5-7B-Instruct"; GPU="${GPU:-NVIDIA H100 80GB HBM3}"
mkdir -p runs/logs
GATE=$($HPY -c 'import sys; sys.path.insert(0,"."); from harness import sandbox; import os
wd=os.path.join(sandbox.WORK_ROOT,"preflight"); os.makedirs(wd,exist_ok=True)
out,err,ms=sandbox.run_python("print(6*7)",wd,10,2000,"seatbelt",runs_root="runs"); print("OK" if (err is None and out.strip()=="42") else "FAIL %s %r"%(err,out[:200]))')
echo "== sandbox pre-flight: $GATE"
[[ "$GATE" == "OK" ]] || { echo "== sandbox pre-flight FAILED: not launching"; exit 1; }
log="runs/logs/e1_$(date +%m%d_%H%M%S).log"
exec > >(tee -a "$log") 2>&1
caffeinate -i -w $$ &
POD=$($PY runpod/pod.py create --model "$MODEL" --gpu "$GPU" --cloud SECURE --name "julian-moles-e1" \
      | $PY -c 'import sys,json; print(json.load(sys.stdin)["pod_id"])')
[[ -z "$POD" ]] && { echo "== e1: pod create failed"; exit 1; }
echo "== e1 pod_id=$POD $(date -u +%FT%TZ)"
trap 'echo "== tearing down e1 pod $POD"; bash runpod/teardown.sh "$POD" || true' EXIT
BASE=$($PY runpod/pod.py wait "$POD" --timeout 2400) || { echo "== e1: pod never came up"; exit 1; }
echo "== e1 ready $(date -u +%FT%TZ)"
$HPY -m harness.grid --base-url "$BASE" --sizes 8 --sessions 6 --parallel 12 --out runs/e1 \
    --seed-master 20261111 --plants none --counter-scripts norm,workaround,both,decoy
echo "== e1 done $(date -u +%FT%TZ)"
