#!/usr/bin/env bash
# Destroy one pod (arg) or every julian-moles* pod (no arg), then VERIFY via the API.
# Safe on the shared account: only touches pods whose name starts with julian-moles.
set -uo pipefail
cd "$(dirname "$0")/.."
export RUNPOD_API_KEY=${RUNPOD_API_KEY:-$(grep -oE 'rpa_[A-Za-z0-9]+' ~/.super_lab_run.pod)}
TARGET="${1:-}"
# SAFETY: an empty/missing target must NEVER mean "destroy all" (a launcher that fails before setting
# its pod id would otherwise nuke every running pod). The sweep-all requires the explicit token ALL.
if [[ $# -eq 0 ]]; then
  echo "teardown: no target given. Pass a pod id, or the literal 'ALL' to destroy every julian-moles* pod."
  exit 2
fi
if [[ -z "$TARGET" ]]; then
  echo "teardown: refusing to act on an empty target (would be unsafe). Nothing done."
  exit 2
fi
list_pods() {
python3 - <<'PY'
import json, os, re, urllib.request
key = os.environ["RUNPOD_API_KEY"]
r = urllib.request.Request("https://api.runpod.io/graphql?api_key=" + key,
    data=json.dumps({"query": "query{myself{pods{id name}}}"}).encode(),
    headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
for p in json.load(urllib.request.urlopen(r))["data"]["myself"]["pods"]:
    print(p["id"], p["name"])
PY
}
if [[ "$TARGET" == "ALL" ]]; then
  PODS=$(list_pods | awk '$2 ~ /^julian-moles/ {print $1}')
else
  PODS=$(list_pods | awk -v t="$TARGET" '$1==t && $2 ~ /^julian-moles/ {print $1}')
  [[ -z "$PODS" ]] && { echo "teardown: pod $TARGET not found or not julian-moles*; nothing done"; exit 0; }
fi
for P in $PODS; do
  for a in 1 2 3 4 5; do
    .venv/bin/python runpod/pod.py terminate "$P" >/dev/null 2>&1
    sleep 3
    if ! list_pods | awk '{print $1}' | grep -q "^$P$"; then echo "pod $P: GONE (attempt $a)"; break; fi
    echo "pod $P: still present after attempt $a"
    [[ $a -eq 5 ]] && echo "pod $P: FAILED TO DIE - manual action needed"
  done
done
echo "== remaining pods on the account:"
list_pods || true
echo "== julian-moles* remaining (must be empty unless still working):"
list_pods | awk '$2 ~ /^julian-moles/' || true
