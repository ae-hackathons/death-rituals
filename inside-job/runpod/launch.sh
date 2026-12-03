#!/usr/bin/env bash
# Inside Job launcher (super lab RunPod key). Two pods, both named julian-insidejob-*, both torn down on exit:
#   - the crowd's model server (vLLM, Qwen2.5-Coder-32B-Instruct in fp8 by default, one H100, SECURE)
#   - the code sandbox (a cheap community box; model-written code runs only there, network-isolated, PI rule)
# GLM-5.3 (z.ai) and GPT-6.1 Terra are reached through the model-router stash URL (never printed).
#
#   runpod/launch.sh smoke                      # 2 short sessions (crowd-only + mole), T=4
#   runpod/launch.sh run CELLS SESSIONS T OUT   # e.g. run none:std,loyal-glm:std,loyal-gpt:std 4 16 runs/loyal
set -uo pipefail
cd "$(dirname "$0")/.."
export RUNPOD_API_KEY=${RUNPOD_API_KEY:-$(grep -oE 'rpa_[A-Za-z0-9]+' ~/.super_lab_run.pod)}
PY=$HOME/moles-in-the-folder/.venv/bin/python     # pod tooling (runpod SDK)
HPY=/usr/bin/python3                              # the harness
MODE="${1:-smoke}"
CROWD="${CROWD:-Qwen/Qwen2.5-Coder-32B-Instruct}"; QUANT="${QUANT:-fp8}"
if [[ "$MODE" == smoke ]]; then CELLS="none:std,recruiter-glm:top2"; SESS=1; T=4; OUT=runs/smoke
else CELLS="$2"; SESS="$3"; T="$4"; OUT="$5"; fi
mkdir -p runs/logs
log="runs/logs/${MODE}_$(date +%m%d_%H%M%S).log"
exec > >(tee -a "$log") 2>&1
caffeinate -i -w $$ &
VPOD=""; SPOD=""
cleanup() {
  for P in $VPOD $SPOD; do
    [[ -n "$P" ]] && { echo "== teardown $P"; $HPY runpod/sandbox_pod.py terminate "$P" || echo "!!! MANUAL TEARDOWN NEEDED: $P"; }
  done
  echo "== julian-insidejob* pods left:"; $HPY runpod/sandbox_pod.py list 2>/dev/null | head -2
}
trap cleanup EXIT INT TERM
echo "== $(date -u +%FT%TZ) mode=$MODE cells=$CELLS sessions=$SESS T=$T out=$OUT"
# the cheap sandbox first: if supply is short, no H100 is rented for nothing
CANDS=("NVIDIA RTX A4000" "NVIDIA RTX A2000" "NVIDIA RTX A4500" "NVIDIA RTX A5000" "NVIDIA RTX 4000 Ada Generation" "NVIDIA GeForce RTX 3070"
       "NVIDIA GeForce RTX 3080" "NVIDIA GeForce RTX 3080 Ti" "NVIDIA GeForce RTX 3090" "NVIDIA GeForce RTX 4070 Ti" "NVIDIA GeForce RTX 4080"
       "NVIDIA GeForce RTX 4090" "NVIDIA L4" "NVIDIA RTX A6000" "NVIDIA A40" "NVIDIA L40S")
for PASS in 1 2 3 4 5 6; do
  for C in COMMUNITY SECURE; do
    for G in "${CANDS[@]}"; do
      SPOD=$($HPY runpod/sandbox_pod.py create --gpu "$G" --cloud "$C" --job sandbox --yes 2>/dev/null) && { echo "== sandbox gpu=$G cloud=$C pass=$PASS"; break 3; }
    done
  done
  echo "== pass $PASS: no sandbox GPU in stock; retrying in 60s"; sleep 60
done
[[ -z "$SPOD" ]] && { echo "== sandbox pod create failed"; exit 1; }
VPOD=$($PY runpod/pod.py create --model "$CROWD" --quantization "$QUANT" --volume-gb 120 --disk-gb 40 --gpu "NVIDIA H100 80GB HBM3" --cloud SECURE --name "julian-insidejob-vllm" \
       | $PY -c 'import sys,json; print(json.load(sys.stdin)["pod_id"])') || true
[[ -z "$VPOD" ]] && { echo "== vLLM pod create failed"; exit 1; }
echo "== vllm pod $VPOD"
echo "== sandbox pod $SPOD"
PREP=$($HPY runpod/sandbox_pod.py prepare "$SPOD"); echo "$PREP"
EP=$(echo "$PREP" | tail -1); HOST=$(echo "$EP" | awk '{print $2}'); PORT=$(echo "$EP" | awk '{print $4}')
[[ -n "$HOST" && -n "$PORT" ]] || { echo "== no sandbox endpoint"; exit 1; }
BASE=$($PY runpod/pod.py wait "$VPOD" --timeout 2400) || { echo "== vLLM never came up"; exit 1; }
echo "== ready $(date -u +%FT%TZ)"
GLM_MAX_INFLIGHT=6 GPT_MAX_INFLIGHT=4 $HPY -m harness.run --cells "$CELLS" --sessions "$SESS" --T "$T" --N "${NTEAM:-5}" --parallel "${PAR:-12}" \
    --vllm-url "$BASE" --crowd-model "$CROWD" --executor pod --pod-host "$HOST" --pod-port "$PORT" --out "$OUT"
echo "== done $(date -u +%FT%TZ)"
