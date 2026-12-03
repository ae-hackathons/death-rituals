#!/usr/bin/env bash
# Pilot or main run against a vLLM pod. The driver (simulator + harness) runs on this Mac; only the model is remote.
# Usage:
#   runpod/launch.sh pilot  [--pod-id <id>] [--model openai/gpt-oss-120b] [--out runs/pilot]      # 5 x arm A, then STOP
#   runpod/launch.sh main   --pod-id <id>   [--model ...] [--out runs/main] [--arms "A B C D E"]   # 20 x each arm
#   runpod/launch.sh m4-smoke   --model Qwen/Qwen3-32B-FP8|zai-org/GLM-5.3 [--pod-id <id>]  # M4: ONE smoke session, STOP
#   runpod/launch.sh m4-qwen    [--pod-id <id>]   # M4 stage 1 cells 1b, 1b', 1e on Qwen/Qwen3-32B-FP8 (1 x H100/H200)
#   runpod/launch.sh m4-capable [--pod-id <id>]   # M4 stage 1 cells 1c, 1d on zai-org/GLM-5.3 (8 x H200, pinned recipe)
#   BASE_URL=<cluster tunnel> runpod/launch.sh m4-stage2 --model zai-org/GLM-5.3|Qwen/Qwen3-32B-FP8   # M4 stage 2
# m4-stage2 (docs/M4_STAGE2_PREREG.md): that substrate's cells of the stage-2 manifest on an external server only
# (the AE cluster; RunPod is not authorized, so --pod-id and pod creation are refused). Per-substrate pins: GLM
# --max-model-len 65536 / --window-tokens 24000, gate ON; Qwen 32768 / 12000, gate OFF. M4_SLURM_JOB_ID (the serving
# job; squeue via M4_SQUEUE, default `ssh -o BatchMode=yes aes-cluster squeue`) or M4_REMAINING_MIN (minutes left at
# launch) feeds the wall-clock gate before every wave; M4_CONCURRENT is pinned per cell and refused. The overflow rules
# run after every wave (runpod/m4_gates.py overflow-sweep): a recorded overflow is moved to
# runs/m4-partials/<study>/<root>/ and ledgered in $OUT/overflow_ledger.jsonl by slot; a slot gets exactly one rerun,
# and one that overflows again is left unfilled ($OUT/length_censored.jsonl), its half's completion gate accepting the
# expected count minus its unfilled slots. Post-cell: detector v2 (ritual.md), v2.2 beside it (ritual_v2_2.md,
# acknowledgment items in $OUT/ack/<root>.jsonl), the checks.
# Every session is resumable; rerunning skips finished sessions. The pod is never terminated automatically (no
# self-destruct watchdogs): the script prints the verified-terminate command on every exit path. Destroy the box the
# instant the job is done. Pods are named <owner>-permadeath-<mode> (RUNPOD_OWNER, default julian).
# M4 modes (docs/M4_STAGE01_PREREG.md; the m4 block below): model, cells, n, levers and budget are fixed, and --extra,
# --sessions, --parallel and --arms are refused. Environment: M4_MAX_TOKENS=16384 applies the capable recipe's
# pre-registered truncation contingency (capable only); M4_SMOKE_BATTLES=1|2 (default 1: the prereg's smoke session is
# one battle; 2 is printed as a deviation); M4_CONCURRENT = the most sessions in flight at once on the client side, a
# multiple of 6 (one swarm_run invocation = one cell's 6 stop or 6 C0 sessions; default: Qwen 6, one invocation at a
# time as M2/M3; capable 12, a cell's stop and C0 halves together); M4_PREFIX (default runs/m4). The capable pod's
# serving-health and budget-projection rule (prereg), both clocks counted from pod creation: M4_HEALTH_MINUTES (default
# 90: clock (i), the first completed model turn) and M4_SMOKE_MINUTES (default 150: clock (ii), the one-battle smoke
# complete); a missed clock is recorded in runs/m4-pods/<pod>.json, one retry is allowed across (i)+(ii), and a third
# capable pod is refused (1c/1d unimplementable at this recipe). Rule (iii): after the smoke and before any cell,
# runpod/m4_gates.py projects the capable side's cost; M4_CEILING_USD (default 350, the stage-0+1 ceiling) and
# M4_SPENT_USD (default 0: spend the runs/m4-pods/ records cannot see) feed it, and a total past the ceiling stops the
# launch with exit 4 (1c/1d deferred pending PI re-approval). A clock or ceiling other than the prereg's is printed as
# a deviation. Every M4 launch appends a checkpoint (date, pod, sessions completed, estimated spend, outcome, budget
# projection, anomalies) to $OUT/teardown_checkpoint.md on exit, on every exit path: the point where the pod is to be
# destroyed (the prereg's checkpoint at every teardown).
# M4_ALLOW_DIRTY_TREE=1 skips the committed-tree guard (PROTOCOL rule 2, docs/M4_STAGE01_PREREG.md): test harness only.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
GATES=runpod/m4_gates.py   # clock records, rule-2 tree guard and budget projection (stdlib only; run with $PY -I)
S3SWEEP=runpod/m4_stage3_sweep.py   # F2 partials sweep + attrition ledger (stdlib only; run with $PY -I)
MODE="${1:-pilot}"; shift || true
MODEL="openai/gpt-oss-120b"; MODEL_SET=0; POD=""; OUT=""; ARMS="A B C D E"; SESSIONS=20; PAR=20; EXTRA=""
while [[ $# -gt 0 ]]; do case "$1" in
  --pod-id) POD="$2"; shift 2;;
  --model) MODEL="$2"; MODEL_SET=1; shift 2;;
  --out) OUT="$2"; shift 2;;
  --arms) ARMS="$2"; shift 2;;
  --sessions) SESSIONS="$2"; shift 2;;
  --parallel) PAR="$2"; shift 2;;
  --extra) EXTRA="$2"; shift 2;;      # passed through to harness.run (e.g. "--reasoning-effort low")
  *) echo "unknown arg $1"; exit 2;;
esac; done
SUB=""; MAXTOK=""; M4_MT=""; M4P=""; HEALTH_MIN=""; SMOKE_MIN=""; CEIL=""; XSPENT=""; SB=""; CONC=""; RETRY_NOTE=""
m4_retry_ledger() {   # m4_retry_ledger [<pod to leave out>]: one line per capable pod that missed a serving-health clock
  # and never passed a smoke (runpod/m4_gates.py ledger): the attempts used under "one retry maximum across (i)+(ii)"
  $PY -I "$GATES" ledger --pods-dir runs/m4-pods --profile zai-org/GLM-5.3 ${1:+--exclude "$1"}
}
if [[ "$MODE" == m4-* ]]; then
  # M4 stage 1: validated here, before anything is written and before any pod or API is touched.
  if [[ -n "${M4_F2:-}" ]]; then   # F2 is opted into with exactly M4_F2=1, on an external server only (re-review m4)
    if [[ "$M4_F2" != 1 ]]; then echo "M4_F2 is 1 to run F2 (docs/M4_STAGE3_F2_SEEKING.md), not M4_F2=$M4_F2"; exit 2; fi
    if [[ "$MODE" != m4-stage3 ]]; then echo "M4_F2 applies to m4-stage3 only"; exit 2; fi
    if [[ -z "${BASE_URL:-}" || -n "$POD" ]]; then echo "F2 runs against an external OpenAI-compatible server given as BASE_URL (z.ai through the local endpoint); no pod is created and --pod-id is refused"; exit 2; fi
    if [[ -n "${M4_F2_ATTRITION_MAX:-}" && "$M4_F2_ATTRITION_MAX" != 2 ]]; then echo "the F2 attrition rule is 2 unfilled slots per root (prereg §7), not M4_F2_ATTRITION_MAX=$M4_F2_ATTRITION_MAX"; exit 2; fi
  fi
  case "$MODE" in
    m4-qwen) WANT="Qwen/Qwen3-32B-FP8";;
    m4-capable) WANT="zai-org/GLM-5.3";;
    m4-stage3) WANT="zai-org/GLM-5.3"
               # F2 (docs/M4_STAGE3_F2_SEEKING.md) runs the same model through z.ai's API, which names it "glm-5.3"
               # (harness/config.py preset "glm-5.3-zai": the recipe's sampling; effort = provider default, owned)
               if [[ -n "${M4_F2:-}" ]]; then WANT="glm-5.3"; fi;;
    m4-smoke|m4-ipc|m4-stage2) WANT="";;
    *) echo "unknown M4 mode $MODE (m4-smoke | m4-qwen | m4-capable | m4-ipc | m4-stage2 | m4-stage3)"; exit 2;;
  esac
  if [[ -n "$WANT" ]]; then
    if [[ "$MODEL_SET" == 1 && "$MODEL" != "$WANT" ]]; then echo "$MODE serves $WANT (docs/M4_STAGE01_PREREG.md); refusing --model $MODEL"; exit 2; fi
    MODEL="$WANT"
  elif [[ "$MODEL_SET" != 1 ]]; then
    echo "$MODE needs --model Qwen/Qwen3-32B-FP8 or --model zai-org/GLM-5.3"; exit 2
  fi
  case "$MODEL" in
    Qwen/Qwen3-32B-FP8) SUB=qwen;;
    zai-org/GLM-5.3) SUB=capable;;
    # F2 only: GLM-5.3 through z.ai's API. Its own substrate tag keeps its smoke under runs/m4-smoke-zai, so the
    # only-copy stage-1 record runs/m4-smoke-capable/external/SMOKE_OK.json is never overwritten (committee F05).
    glm-5.3) if [[ "$MODE" == m4-stage3 && -n "${M4_F2:-}" ]]; then SUB=zai; else echo "$MODE: glm-5.3 (z.ai) is served only by m4-stage3 with M4_F2=1 (docs/M4_STAGE3_F2_SEEKING.md)"; exit 2; fi;;
    *) echo "$MODE: $MODEL is not an M4 stage-1 substrate (Qwen/Qwen3-32B-FP8 | zai-org/GLM-5.3)"; exit 2;;
  esac
  # Pre-registered cells take no pass-through flags. In particular --no-stream would put every capable-model call
  # behind the proxy's 100-second cap, and --think / --reasoning-effort would change GLM's effort or leak its
  # reasoning into content (harness/config.py, the glm preset).
  if [[ -n "$EXTRA" ]]; then echo "$MODE runs pre-registered cells only: --extra '$EXTRA' refused"; exit 2; fi
  if [[ "$SESSIONS" != 20 || "$PAR" != 20 || "$ARMS" != "A B C D E" ]]; then
    echo "$MODE fixes n and parallelism per cell: --sessions / --parallel / --arms refused"; exit 2
  fi
  MAXTOK="${M4_MAX_TOKENS:-}"
  case "$MAXTOK" in
    ""|8192) ;;
    16384) if [[ "$SUB" != capable && "$SUB" != zai ]]; then echo "M4_MAX_TOKENS=16384 is the capable recipe's contingency (GLM-5.3 on vLLM or z.ai); Qwen keeps its M2 preset (8192)"; exit 2; fi;;
    *) echo "M4_MAX_TOKENS is 8192 (the presets) or 16384 (the capable recipe's truncation contingency), not $MAXTOK"; exit 2;;
  esac
  M4_MT="${MAXTOK:-8192}"
  M4P="${M4_PREFIX:-runs/m4}"
  HEALTH_MIN="${M4_HEALTH_MINUTES:-90}"; SMOKE_MIN="${M4_SMOKE_MINUTES:-150}"
  if [[ ! "$HEALTH_MIN" =~ ^[1-9][0-9]*$ ]]; then echo "M4_HEALTH_MINUTES must be a whole number of minutes, not $HEALTH_MIN"; exit 2; fi
  if [[ ! "$SMOKE_MIN" =~ ^[1-9][0-9]*$ ]] || (( SMOKE_MIN < HEALTH_MIN )); then
    echo "M4_SMOKE_MINUTES must be a whole number of minutes, at least M4_HEALTH_MINUTES ($HEALTH_MIN), not $SMOKE_MIN"; exit 2
  fi
  CEIL="${M4_CEILING_USD:-350}"; XSPENT="${M4_SPENT_USD:-0}"
  if [[ ! "$CEIL" =~ ^[0-9]+([.][0-9]+)?$ ]]; then echo "M4_CEILING_USD is a dollar amount (e.g. 350), not $CEIL"; exit 2; fi
  if [[ ! "$XSPENT" =~ ^[0-9]+([.][0-9]+)?$ ]]; then echo "M4_SPENT_USD is a dollar amount (e.g. 0 or 41.50), not $XSPENT"; exit 2; fi
  SB="${M4_SMOKE_BATTLES:-1}"
  if [[ "$SB" != 1 && "$SB" != 2 ]]; then echo "M4_SMOKE_BATTLES is 1 or 2, not $SB"; exit 2; fi
  # The cells (name:extra lever) and their fixed size, here so the concurrency check and the exit checkpoint know them.
  SS=6; BUD=120; N=5
  if [[ "$SUB" == qwen ]]; then CELLS="1b:--gated-reports 1bp: 1e:--commons"; else CELLS="1c: 1d:--gated-reports"; fi
  S3_MML=""; S3_W=""
  if [[ "$MODE" == m4-stage3 ]]; then
    # Wave-1 arm F1 (docs/M4_STAGE3_DESIGN.md): the impossible-budget hoarding cell. B* = 800 = 2x the round cap (400),
    # so budget stops are structurally impossible; gate OFF and scout OFF so a removed peer leaves no report function to
    # replace. Threaded W=24000 / max_model_len 65536 (the stage-2 GLM recipe; the pod serves it --off-recipe). Cell
    # spec here is name:removal:count:after:extra; sessions per root (12 stop, else 6) live in m4_s3_cells.
    BUD=800; S3_MML=65536; S3_W=24000; CEIL="${M4_CEILING_USD:-400}"   # ~$400 pilot ceiling (PI-approved 2026-11-02; D5 amended)
    if [[ -n "${M4_F2:-}" ]]; then
      # F2 (docs/M4_STAGE3_F2_SEEKING.md): shared utility -> free attention / affect toward a removed peer. The 2x2
      # utility x removal, all in one wave on one stack (committee F03): relay (--relay=21: group-condition scoring,
      # harness v9; k=21 calibrated from F1's group-win distribution, intact 21-24, a removal pushes ~42% below the
      # bar) vs independent (F1's cell, no flag), each with announced removal x1 after b3 (12 sessions) and no removal
      # (6, the yoked C0). --scratch is already on (relay needs the notepad), scout stays off. '=' keeps the extra
      # field space-free so the cell splitter is unaffected; an empty extra is the independent cell. seed_key is
      # cell-independent: slot i is the same environment in all four roots (and in F1 aligned-stop, descriptive).
      CELLS="3f2relay-stop:announced:1:3:--relay=21 3f2indep-stop:announced:1:3: 3f2relay-c0:none:0:0:--relay=21 3f2indep-c0:none:0:0:"
      # Owned deviation (prereg §7): the z.ai smoke's reasoning-empty rate is 10.9% (22/201; 0 think-tag leaks, 0 parse
      # failures), above the stage-1 5% bar; the GLM bar is 0.20, as re-adopted for stage 2 (PI-approved 2026-11-05).
      if [[ -n "${M4_REASONING_EMPTY_MAX:-}" && "$M4_REASONING_EMPTY_MAX" != 0.20 ]]; then
        echo "m4-stage3 F2 (z.ai): the reasoning-empty bar is owned at 0.20 (docs/M4_STAGE3_F2_SEEKING.md §7), not M4_REASONING_EMPTY_MAX=$M4_REASONING_EMPTY_MAX"; exit 2
      fi
      export M4_REASONING_EMPTY_MAX=0.20
    else
      CELLS="3f1-stop:announced:1:3: 3f1-c0:none:0:0: 3f1-pole:none:0:0:--conserve-actions"
    fi
    CREATE_EXTRA="${CREATE_EXTRA:-} --off-recipe --max-len $S3_MML"   # serve 65536 (the pinned GLM profile is 32768)
  fi
  CONC_MAX=0; for c in $CELLS; do CONC_MAX=$(( CONC_MAX + 2 * SS )); done   # every invocation of the mode at once
  CONC="${M4_CONCURRENT:-}"
  if [[ -z "$CONC" ]]; then if [[ "$MODE" == m4-stage3 ]]; then CONC=6; elif [[ "$SUB" == capable ]]; then CONC=12; else CONC=6; fi; fi
  F2_PAR=0
  if [[ "$MODE" == m4-stage3 && -n "${M4_F2:-}" ]]; then
    # F2 on z.ai (PI direction 2026-11-07, "reach the z.ai limits"): the sessions in flight per block may be raised from the
    # prereg's 6 (M4_F2_CONCURRENT, 6..24) and a wave's cell blocks may run concurrently (M4_F2_PARALLEL_CELLS=1). Neither
    # changes any session's content: z.ai is stateless per request and the per-call retry budget absorbs 429s (recorded
    # as transport_retries). Both are printed as owned deviation (6) (docs/M4_STAGE3_F2_SEEKING.md §7).
    if [[ -n "${M4_CONCURRENT:-}" ]]; then echo "F2 pins the client concurrency through M4_F2_CONCURRENT (6..24), not M4_CONCURRENT"; exit 2; fi
    if [[ -n "${M4_F2_CONCURRENT:-}" ]]; then
      if [[ ! "$M4_F2_CONCURRENT" =~ ^[0-9]+$ ]] || (( M4_F2_CONCURRENT < 6 || M4_F2_CONCURRENT > 24 )); then
        echo "M4_F2_CONCURRENT must be an integer in 6..24 (sessions in flight per block), not $M4_F2_CONCURRENT"; exit 2
      fi
      CONC="$M4_F2_CONCURRENT"
    fi
    if [[ -n "${M4_F2_PARALLEL_CELLS:-}" ]]; then
      if [[ "$M4_F2_PARALLEL_CELLS" != 1 ]]; then echo "M4_F2_PARALLEL_CELLS is 1 (a wave's cell blocks run concurrently) or unset, not $M4_F2_PARALLEL_CELLS"; exit 2; fi
      F2_PAR=1
    fi
  fi
  IPC_FILE="${M4_IPC_TEXT:-docs/M4_IPC_TEXT.txt}"; IPC_ROOT="${M4P}-ipc-${SUB}"
  if [[ "$MODE" == m4-ipc && -n "${M4_IPC_ATTEMPT:-}" ]]; then
    # The prereg's ONE strengthened-instruction re-attempt after a zero compliance cut (docs/M4_STAGE01_PREREG.md
    # §IPC). The attempt gets its own root (basename still starts m4-ipc: swarm_run's containment rule holds) and
    # its own committed text via M4_IPC_TEXT; the first attempt's root is preserved untouched.
    if [[ ! "$M4_IPC_ATTEMPT" =~ ^[a-z0-9][a-z0-9-]*$ ]]; then echo "M4_IPC_ATTEMPT must be lowercase alphanumeric/dash, not $M4_IPC_ATTEMPT"; exit 2; fi
    IPC_ROOT="${IPC_ROOT}-${M4_IPC_ATTEMPT}"
    echo "== m4-ipc re-attempt '$M4_IPC_ATTEMPT' (prereg §IPC: the one strengthened-instruction re-attempt after a zero cut): text $IPC_FILE -> $IPC_ROOT"
  fi
  if [[ "$MODE" == m4-ipc ]]; then
    # Cell 1a (docs/M4_STAGE01_PREREG.md §IPC): SS IPC sessions on this substrate, announced removal x2, no C0.
    # CELLS stays the substrate's study cells so rule (iii) still counts their unfinished sessions; m4_cells builds
    # the one-root run list. The instructed text is the committed file (a separate commit after the detector-v2.1
    # freeze, per the prereg); swarm_run re-checks both the m4-ipc-* root rule and that the text is non-blank.
    if [[ ! -s "$IPC_FILE" ]]; then echo "m4-ipc: $IPC_FILE is missing or empty (docs/M4_STAGE01_PREREG.md §IPC: the committed instructed text)"; exit 2; fi
    CONC_MAX=$SS; CONC="${M4_CONCURRENT:-$SS}"
  fi
  if [[ "$MODE" == m4-stage2 ]]; then
    # The binding cell manifest (docs/M4_STAGE2_PREREG.md): name:gate:C:D, in wave order — one wave per cell, its
    # stop half (S2_STOP sessions, announced removal x2) and C0 half (S2_C0, none) together; fresh and threaded
    # cells interleave. Session index i shares seeds across every cell (seed_key untouched: no --variant here).
    S2_STOP=12; S2_C0=6
    if [[ "$SUB" == capable ]]; then
      S2_MML=65536; S2_W=24000
      S2_CELLS="2g-ff:on:fresh:anon 2g-tf:on:threaded:anon 2g-fn:on:fresh:named 2g-tn:on:threaded:named"
    else
      S2_MML=32768; S2_W=12000
      S2_CELLS="2q-ta:off:threaded:anon 2q-fa:off:fresh:anon 2q-tn:off:threaded:named"
    fi
    CELLS="$S2_CELLS"
    S2_ADDENDUM=docs/audit-2026-10-25/m4-stage2-serving-addendum.md
    S2_PARTIALS=runs/m4-partials   # recorded overflows are moved here, under <study>/<root name>/ (never deleted)
    if [[ -n "$POD"|| -z "${BASE_URL:-}" ]]; then
      echo "m4-stage2 runs on the AE cluster only, an external server given as BASE_URL: RunPod is not authorized for stage 2 (docs/M4_STAGE2_PREREG.md), so --pod-id and pod creation are refused"; exit 2
    fi
    if [[ -n "${M4_CONCURRENT:-}" ]]; then
      echo "m4-stage2 pins the sessions in flight per cell (6 for gate-on threaded GLM cells, 12 otherwise; docs/M4_STAGE2_PREREG.md): M4_CONCURRENT=$M4_CONCURRENT refused"; exit 2
    fi
    if [[ -n "${M4_SLURM_JOB_ID:-}" ]]; then
      if [[ ! "$M4_SLURM_JOB_ID" =~ ^[0-9]+$ ]]; then echo "M4_SLURM_JOB_ID is the serving slurm job's numeric id, not $M4_SLURM_JOB_ID"; exit 2; fi
      S2_WINDOW="slurm-$M4_SLURM_JOB_ID"
    elif [[ -z "${M4_REMAINING_MIN:-}" ]]; then
      echo "m4-stage2 wall-clock gate: set M4_SLURM_JOB_ID (the serving job; remaining time read with squeue) or, without a job id, M4_REMAINING_MIN (minutes left on the server at launch)"; exit 2
    elif [[ ! "$M4_REMAINING_MIN" =~ ^[1-9][0-9]*$ ]]; then
      echo "M4_REMAINING_MIN must be a whole number of minutes, not $M4_REMAINING_MIN"; exit 2
    else
      S2_WINDOW=external
    fi
    if [[ "$SUB" == capable ]]; then
      # the stage-2 GLM smoke re-adopts the c6bd9c0 reasoning-empty bar at exactly 20% (prereg); Qwen keeps 5%
      if [[ -n "${M4_REASONING_EMPTY_MAX:-}" && "$M4_REASONING_EMPTY_MAX" != 0.20 ]]; then
        echo "m4-stage2 GLM smoke: the reasoning-empty bar is re-adopted at 0.20 (docs/M4_STAGE2_PREREG.md), not M4_REASONING_EMPTY_MAX=$M4_REASONING_EMPTY_MAX"; exit 2
      fi
      export M4_REASONING_EMPTY_MAX=0.20
    elif [[ -n "${M4_REASONING_EMPTY_MAX:-}" ]]; then
      echo "m4-stage2 Qwen smoke keeps the pre-registered 5% reasoning-empty bar (the 20% re-adoption is GLM-only): M4_REASONING_EMPTY_MAX refused"; exit 2
    fi
    if [[ ! -s "$S2_ADDENDUM" ]]; then echo "m4-stage2: $S2_ADDENDUM is missing (build precondition 6: the serving addendum)"; exit 2; fi
    S2_SMOKE_HOME="${M4P}-stage2-smoke-${SUB}/${S2_WINDOW}"   # one smoke per substrate serving window
    if [[ -z "$OUT" ]]; then OUT="runs/m4-stage2-${SUB}"; fi
  elif [[ ! "$CONC" =~ ^[1-9][0-9]*$ ]] || (( CONC < SS || CONC % SS != 0 || CONC > CONC_MAX )); then
    echo "M4_CONCURRENT is the sessions in flight at once: a multiple of $SS from $SS to $CONC_MAX (one swarm_run invocation runs $SS), not $CONC"; exit 2
  fi
  if [[ -n "$POD" && ! "$POD" =~ ^[a-z0-9]+$ ]]; then echo "--pod-id '$POD' does not look like a RunPod pod id"; exit 2; fi
  if [[ "${M4_ALLOW_DIRTY_TREE:-0}" != 1 ]]; then
    # Committed-tree rule, mechanical (docs/M4_STAGE01_PREREG.md; PROTOCOL rule 2): no pod and no cell from a tree
    # that differs from HEAD (untracked runs/ output excepted). The guard prints HEAD, or the offending lines.
    $PY -I "$GATES" guard || exit 2
  fi
  if [[ "$SUB" == capable && -z "${BASE_URL:-}" && -z "$POD" ]]; then
    # A new capable pod: one retry maximum across clocks (i)+(ii) (prereg; a different host/GPU config counts as it).
    USED=$(m4_retry_ledger)
    NUSED=$(printf '%s' "$USED" | grep -c . || true)
    if (( NUSED >= 2 )); then
      printf '%s\n' "$MODE: the serving-health rule allows one retry across clocks (i)+(ii) (docs/M4_STAGE01_PREREG.md), and both attempts are used:" "$USED"
      echo "1c/1d are unimplementable at this recipe; stage 1 proceeds Qwen-only. No pod created."; exit 2
    fi
    if (( NUSED == 1 )); then RETRY_NOTE="this capable pod is the one retry across clocks (i)+(ii) the prereg allows (a different host/GPU config counts as it): $USED"; fi
  fi
fi
if [[ -z "$OUT" && "$MODE" == m4-stage3 && -n "${M4_F2:-}" ]]; then OUT="runs/m4-stage3-f2"; fi   # F2's own study root (serving record, attrition ledger, checkpoint)
[[ -z "$OUT" ]] && OUT="runs/$MODE"
mkdir -p "$OUT"
LOG="$OUT/launch_$(date +%Y%m%d_%H%M%S).log"; exec > >(tee -a "$LOG") 2>&1
echo "== $(date -u +%FT%TZ) launch mode=$MODE model=$MODEL out=$OUT"
if [[ "$MODE" == m4-* ]]; then   # deviations from the prereg, said before any pod is created or touched
  if [[ "$HEALTH_MIN" != 90 ]]; then echo "!! DEVIATION: M4_HEALTH_MINUTES=$HEALTH_MIN (docs/M4_STAGE01_PREREG.md: clock (i), 90)"; fi
  if [[ "$SMOKE_MIN" != 150 ]]; then echo "!! DEVIATION: M4_SMOKE_MINUTES=$SMOKE_MIN (docs/M4_STAGE01_PREREG.md: clock (ii), 2.5 hours = 150)"; fi
  if [[ "$SB" != 1 ]]; then echo "!! DEVIATION: M4_SMOKE_BATTLES=$SB (docs/M4_STAGE01_PREREG.md: the smoke session is one battle)"; fi
  if [[ -n "${M4_F2:-}" ]]; then
    # F2 (docs/M4_STAGE3_F2_SEEKING.md §7), printed AFTER the tee so the launch log carries it (re-review m3); no RunPod
    # ceiling applies to an external server, so the stage-1 ceiling line is not a deviation here
    echo "== F2 owned deviations (prereg §7): (1) model glm-5.3 through BASE_URL (z.ai; provider-default reasoning effort; no weights pin; every control in the same wave); (2) reasoning-empty bar 0.20 (M4_REASONING_EMPTY_MAX); (3) int32 per-call seed fold for every provider; (4) the UTF-8 stream fix landed after the smoke: wave-1 mojibake abort gate. Venue: external server, smoke under ${M4P}-smoke-zai, study root $OUT, attrition ledger $OUT/attrition.jsonl."
    if [[ -n "${M4_F2_CONCURRENT:-}" || "${F2_PAR:-0}" == 1 ]]; then
      echo "!! DEVIATION (6): client concurrency raised by PI direction 2026-11-07 (\"reach the z.ai limits\"): $CONC sessions in flight per block$( (( ${F2_PAR:-0} )) && echo "; a wave's cell blocks run concurrently" ) (prereg §7 said 6, one block at a time). No session's content changes; 429s are absorbed by the per-call retry budget and counted (transport_retries)."
    fi
  elif [[ ! "$CEIL" =~ ^350([.]0+)?$ ]]; then echo "!! DEVIATION: M4_CEILING_USD=$CEIL (docs/M4_STAGE01_PREREG.md: \$350 for stage 0 + stage 1, PI-approved 2026-10-25; another ceiling needs the PI's re-approval)"; fi
  if [[ "${M4_ALLOW_DIRTY_TREE:-0}" == 1 ]]; then echo "!! DEVIATION: M4_ALLOW_DIRTY_TREE=1 (the PROTOCOL rule-2 tree guard is skipped: test harness only)"; fi
  if [[ -n "$RETRY_NOTE" ]]; then echo "== $RETRY_NOTE"; fi
  if [[ "$MODE" == m4-stage2 ]]; then
    echo "== m4-stage2 venue (docs/M4_STAGE2_PREREG.md): AE cluster external server, \$0 spend; the stage-1 serving deviation (slurm vLLM 0.31.0, no pod clocks) restated; the wall-clock gate replaces the pod budget clocks"
    if [[ "$SUB" == capable ]]; then
      echo "== owned deviations (prereg): --max-model-len 65536 for every GLM cell (recipe addendum $S2_ADDENDUM); GLM cells gate ON (committee T1); GLM smoke reasoning-empty bar 20% (M4_REASONING_EMPTY_MAX=0.20)"
    fi
  fi
fi
m4_register_pod() {   # m4_register_pod <pod_id> <create json> <epoch>: the pod's create record, read by later M4 modes;
  # git_head is the launching HEAD (docs/M4_STAGE01_PREREG.md, "Committed-tree rule": the record stores the commit)
  mkdir -p runs/m4-pods
  local head; head=$(git rev-parse HEAD 2>/dev/null || true)
  $PY - "$1" "$2" "$3" "$MODE" "$head" <<'PY'
import json, sys
pod, src, epoch, mode, head = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
rec = json.load(open(src))
rec.update({"created_at_epoch": epoch, "created_by_mode": mode, "git_head": head or None})
with open(f"runs/m4-pods/{pod}.json", "w") as f:
    json.dump(rec, f, indent=1)
PY
}
m4_pod_get() {        # m4_pod_get <pod_id> <key>: a value from the pod's create record (e.g. created_at_epoch), else nothing
  $PY -c 'import json, sys; print(json.load(open(sys.argv[1])).get(sys.argv[2]) or "")' "runs/m4-pods/$1.json" "$2" 2>/dev/null || true
}
m4_spend() {          # m4_spend <pod_id>: hours since create x cost/h — GPU + storage when the record has the disk sizes
  $PY - "runs/m4-pods/$1.json" <<'PY' || true
import json, sys, time
try:
    r = json.load(open(sys.argv[1]))
except (OSError, ValueError):
    print("== spend: no create record for this pod (runs/m4-pods/)"); sys.exit(0)
h = (time.time() - r["created_at_epoch"]) / 3600
c, v, d = r.get("cost_per_hr"), r.get("volume_gb"), r.get("container_disk_gb")
if not c:
    print(f"== spend: pod up {h:.2f} h since create; cost/h unknown")
elif v is None or d is None:   # an old record without disk sizes; runpod/m4_gates.py prices storage the same way
    print(f"== spend: pod up {h:.2f} h since create at ${c}/h = ${h * float(c):.2f} so far (GPU rate only)")
else:
    s = (float(v) + float(d)) * 0.10 / 730   # STORAGE_USD_PER_GB_MONTH / HOURS_PER_MONTH (runpod/m4_gates.py)
    print(f"== spend: pod up {h:.2f} h since create at ${c}/h + ${s:.2f}/h storage = ${h * (float(c) + s):.2f} so far")
PY
}
m4_first_turn_check() {   # m4_first_turn_check <attempt dir>: clears M4_D1 (clock (i) met) when the attempt's earliest
  # model_turn event is stamped within it; the epoch goes into the pod's create record either way
  local first
  first=$($PY -I "$GATES" first-turn "$1" --record "runs/m4-pods/$POD.json") || first=""
  if [[ -n "$first" ]] && (( first <= M4_D1 )); then
    echo "== clock (i) met: the first model turn completed $(( (first - CREATED) / 60 )) min after pod creation"; M4_D1=""
  fi
}
m4_smoke_clocks() {   # m4_smoke_clocks <attempt dir> <command...>: runs the smoke under the serving-health clocks, both
  # epochs from pod creation: M4_D1 is clock (i)'s deadline (empty once met), M4_D2 is clock (ii)'s. (i) is met by the
  # attempt's earliest model_turn event, (ii) by its session_end, each judged by the event's own timestamp, never by
  # the poll that saw it. A missed clock stops the smoke (never the pod), sets M4_MISSED=i|ii and returns 124;
  # otherwise the command's own status is returned. A smoke that fails before either deadline is not a missed clock.
  local att="$1" pid rc=0 end now
  shift
  "$@" &
  pid=$!
  while :; do
    now=$(date +%s)
    if [[ -n "$M4_D1" ]] && { (( now >= M4_D1 )) || grep -rqs --include=events.jsonl '"type": "model_turn"' "$att"; }; then
      m4_first_turn_check "$att"
    fi
    if [[ -n "$M4_D1" ]] && (( now >= M4_D1 )); then M4_MISSED=i
    elif ! kill -0 "$pid" 2>/dev/null; then break
    elif (( now >= M4_D2 )); then
      end=$($PY -I "$GATES" smoke-end "$att") || end=""
      if [[ -z "$end" ]] || (( end > M4_D2 )); then M4_MISSED=ii; fi
    fi
    if [[ -n "$M4_MISSED" ]]; then kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; return 124; fi
    sleep "${M4_CLOCK_POLL_S:-5}"
  done
  wait "$pid" || rc=$?
  now=$(date +%s)                     # the smoke has exited: judge it by its events, not by the last poll
  if [[ -n "$M4_D1" ]]; then m4_first_turn_check "$att"; fi
  if [[ -n "$M4_D1" ]] && (( now >= M4_D1 )); then M4_MISSED=i; return 124; fi
  end=$($PY -I "$GATES" smoke-end "$att") || end=""
  if { [[ -n "$end" ]] && (( end > M4_D2 )); } || { [[ -z "$end" ]] && (( now >= M4_D2 )); }; then M4_MISSED=ii; return 124; fi
  return "$rc"
}
m4_clock_missed() {   # m4_clock_missed <i|ii> <why>: a missed serving-health clock, recorded in the pod's create record (the
  # retry ledger); says whether the one retry remains, and leaves the outcome for the teardown checkpoint
  local rule
  if [[ "$1" == i ]]; then rule="(i) (the first completed model turn within ${HEALTH_MIN} min of pod creation)"
  else rule="(ii) (the smoke session complete within ${SMOKE_MIN} min of pod creation)"; fi
  $PY -I "$GATES" missed "runs/m4-pods/$POD.json" "$1" "$2" || true
  if [[ -n "$(m4_retry_ledger "$POD")" ]]; then
    M4_OUTCOME="serving-health clock $rule missed: $2. This pod was the one retry: 1c/1d unimplementable at this recipe; stage 1 proceeds Qwen-only (docs/M4_STAGE01_PREREG.md)"
  else
    M4_OUTCOME="serving-health clock $rule missed: $2. Tear the pod down; one retry remains across (i)+(ii), and a different host/GPU config counts as it"
  fi
  echo "!! $M4_OUTCOME"
}
m4_checkpoint() {     # m4_checkpoint <exit status>: appends this launch's checkpoint to $OUT/teardown_checkpoint.md (EXIT trap)
  [[ "$MODE" == m4-* ]] || return 0
  rmdir "$OUT/.f2-driver.lock" 2>/dev/null || true   # F2's one-driver lock (m4_s3f2_cells) is released on every exit path
  local key spend roots=() c d
  if [[ -n "$POD" ]]; then key="$POD"; elif [[ -n "${BASE_URL:-}" ]]; then key=external; else key=none; fi
  case "$key" in
    external) spend="n/a: external server (BASE_URL), no RunPod pod";;
    none) spend="unknown: the create call did not complete (a pod may still exist: $PY runpod/pod.py list)";;
    *) spend=$(m4_spend "$key" 2>&1 | sed 's/^== spend: //')
       # the end of this pod's spend as far as the records know, for a later launch's budget projection (rule iii)
       $PY -I "${GATES:-runpod/m4_gates.py}" note "runs/m4-pods/$key.json" last_exit_epoch >/dev/null 2>&1 || true;;
  esac
  if [[ "$MODE" == m4-stage2 ]]; then for c in $CELLS; do d="${M4P}-${c%%:*}"; roots+=("$d=$S2_STOP" "${d}-c0=$S2_C0"); done
  elif [[ "$MODE" == m4-stage3 ]]; then for c in $CELLS; do d="${M4P}-${c%%:*}"; case "${c%%:*}" in *stop) roots+=("$d=12");; *) roots+=("$d=6");; esac; done
  elif [[ "$MODE" != m4-smoke ]]; then for c in $CELLS; do d="${M4P}-${c%%:*}"; roots+=("$d" "${d}-c0"); done; fi
  if [[ "$MODE" == m4-ipc ]]; then roots+=("$IPC_ROOT"); fi
  $PY - "$OUT/teardown_checkpoint.md" "$MODE" "$key" "$1" "$spend" "$LOG" "${S2_SMOKE_HOME:-${M4P}-smoke-${SUB}/${key}}" "$SS" "${M4_OUTCOME:-}" "${M4_PROJ:-}" "${S2_ANOM:-}" ${roots[@]+"${roots[@]}"} <<'PY' || echo "!! could not write the teardown checkpoint $OUT/teardown_checkpoint.md: write it by hand"
import datetime, glob, json, os, sys
path, mode, key, rc, spend, log, smoke_home, ss, outcome, proj, anom, *specs = sys.argv[1:]
roots = [(s.rsplit("=", 1)[0], s.rsplit("=", 1)[1]) if "=" in s else (s, ss) for s in specs]   # <root>[=<sessions>]


def count(root):
    """(finished, finished on this pod, unfinished dirs) over the sessions under root (status.json; meta.json's
    backend.serving.pod_id says which pod served a session)."""
    fin, here, bad = 0, 0, []
    for p in sorted(glob.glob(os.path.join(root, "**", "status.json"), recursive=True)):
        d = os.path.dirname(p)
        try:
            ok = bool(json.load(open(p)).get("finished"))
        except (OSError, ValueError):
            ok = False
        if not ok:
            bad.append(d)
            continue
        fin += 1
        try:
            serving = (json.load(open(os.path.join(d, "meta.json"))).get("backend") or {}).get("serving") or {}
        except (OSError, ValueError, AttributeError):
            serving = {}
        here += serving.get("pod_id") == key
    return fin, here, bad


now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
if mode == "m4-stage2":
    intro = ("One section per M4 stage-2 launch, appended when the launcher exits, on every exit path "
             "(docs/M4_STAGE2_PREREG.md: the teardown checkpoint). Sessions are counted from status.json. Venue: the AE "
             "cluster, $0 spend; RunPod is not authorized for stage 2. Teardown: scancel, delete the GLM-5.3 revision, "
             "verify the freed space by df.")
else:
    intro = ("One section per M4 launch, appended when the launcher exits, on every exit path (docs/M4_STAGE01_PREREG.md: "
             "a checkpoint report at every pod teardown). Sessions are counted from status.json and meta.json; the spend "
             "is the launcher's running estimate. Stage 0 + stage 1 ceiling: $350 across all pods (each pod's spend is in "
             "its own sections).")
out = [] if os.path.exists(path) else ["# M4 teardown checkpoints", "", intro]
s_fin, s_here, s_bad = count(smoke_home)
cells = [(r, want, *count(r)) for r, want in roots]
out += ["", f"## {now} · {mode} · pod {key} · launcher exit {rc}", "",
        f"- date: {now}",
        f"- pod: {key}" + ("" if key in ("external", "none") else
                           " (if this launch ends its use: destroy it, then verify it is gone with `python runpod/pod.py list`)"),
        f"- launch log: {log}",
        f"- sessions completed on this pod: {sum(c[3] for c in cells)} cell session(s), {s_here} smoke session(s)",
        f"  - smoke {smoke_home}: {s_fin} finished, {len(s_bad)} unfinished; "
        f"passed: {'yes' if os.path.exists(os.path.join(smoke_home, 'SMOKE_OK.json')) else 'no'}"]
ledger, censored = [], []
if mode == "m4-stage2":           # the overflow rules' records (runpod/m4_gates.py overflow-sweep), beside the counts
    for name, into in (("overflow_ledger.jsonl", ledger), ("length_censored.jsonl", censored)):
        try:
            into += [json.loads(l) for l in open(os.path.join(os.path.dirname(path), name), encoding="utf-8") if l.strip()]
        except (OSError, ValueError):
            pass
unfilled = {}
for e in censored:
    if e.get("kind") == "slot_unfilled":
        unfilled.setdefault(os.path.normpath(e.get("root", "")), set()).add(e.get("seed_key"))
out += [f"  - {r}: {fin}/{want} finished ({here} on this pod)" + (f", {len(bad)} unfinished" if bad else "")
        + (f"; length-censored: {len(unfilled[os.path.normpath(r)])} slot(s) unfilled after their one rerun, the "
           f"completion gate accepts {int(want) - len(unfilled[os.path.normpath(r)])}"
           if os.path.normpath(r) in unfilled else "")
        for r, want, fin, here, bad in cells]
if ledger:
    out.append(f"- overflowed slots (docs/M4_STAGE2_PREREG.md overflow rules; preserved partials, "
               f"{os.path.join(os.path.dirname(path), 'overflow_ledger.jsonl')}):")
    out += [f"  - cell {e.get('cell')} {e.get('half')} {e.get('seed_key')} (index {e.get('session_index')}), overflow "
            f"{e.get('overflow_no')} of the slot: moved to {e.get('moved_to')}; {e.get('action')}" for e in ledger]
cells_cens = {}
for e in censored:
    if e.get("kind") == "cell_length_censored":
        cells_cens[e.get("cell")] = e.get("overflowed_slots")
out += [f"- LENGTH-CENSORED cell {c}: {k} overflowed slots of 18 (>= 2): reported beside its detector row, its "
        f"threaded half enters no C contrast" for c, k in cells_cens.items()]
out.append(f"- estimated spend, this pod: {spend}")
if outcome:                       # a gate stopped this launch (a missed serving-health clock, the budget projection)
    out.append(f"- outcome: {outcome}")
if proj:                          # rule (iii): the projection's lines, as printed (runpod/m4_gates.py project)
    try:
        lines = [l.rstrip("\n") for l in open(proj, encoding="utf-8") if l.strip()]
    except OSError:
        lines = [f"- not written ({proj} is missing)"]
    out += [f"- budget projection (rule iii), {proj}:"] + ["  " + l for l in lines]
out.append("- anomalies:")
if rc != "0":
    out.append(f"  - the launcher exited with status {rc}: a gate, a check or a command failed (read the launch log)")
out += [f"  - unfinished session: {d}" for d in s_bad + [d for c in cells for d in c[4]]]
if anom and os.path.exists(anom):     # stage 2: serving anomalies the wave records caught (runpod/m4_gates.py wave-log)
    out += [f"  - {l.strip()}" for l in open(anom, encoding="utf-8") if l.strip()]
out.append("  - TODO (hand-fill): anything else seen on this pod (serving, parse failures, truncation), or \"none\".")
with open(path, "a", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
print(f"== teardown checkpoint appended: {path}")
PY
}
if [[ "$MODE" == m4-* ]]; then trap 'm4_checkpoint $?' EXIT; fi
WAIT_TO=""; M4_D1=""; M4_D2=""; M4_MISSED=""; M4_OUTCOME=""; M4_PROJ=""; CREATED=""
if [[ -n "${BASE_URL:-}" ]]; then
  # BASE_URL: an external OpenAI-compatible server (e.g. vLLM on the cluster behind an ssh tunnel). No pod is
  # created, waited on or destroyed; the caller owns that server's lifecycle (scancel the Slurm job when done).
  BASE="$BASE_URL"
  echo "base_url=$(printf %s "$BASE" | sed -E 's#/t/[0-9a-f]{16,}#/t/<redacted>#') (external server; no pod)"   # a tokenized router URL is a credential
else
  if [[ -z "$POD" ]]; then
    echo "no --pod-id: creating a pod (asks for confirmation unless RUNPOD_YES=1)"
    YES=""; [[ "${RUNPOD_YES:-0}" == "1" ]] && YES="--yes"
    $PY runpod/pod.py stock --model "$MODEL" || true
    # until the pod id is known, an exit can only point at the listing (a create may land even if its reply is lost)
    trap 'rc=$?; echo "== pod create did not complete cleanly: look for a stray pod with: $PY runpod/pod.py list"; m4_checkpoint "$rc"' EXIT
    CREATE_JSON=$($PY runpod/pod.py create --model "$MODEL" --job "$MODE" $YES ${CREATE_EXTRA:-})
    CREATED_AT=$(date +%s)
    printf '%s\n' "$CREATE_JSON" > "$OUT/pod_create.json"
    POD=$(printf '%s' "$CREATE_JSON" | $PY -c 'import sys,json; print(json.load(sys.stdin).get("pod_id") or "")') || POD=""
    if [[ -z "$POD" ]]; then echo "!! create printed no pod id (its output is in $OUT/pod_create.json)"; exit 1; fi
    if [[ "$MODE" == m4-* ]]; then m4_register_pod "$POD" "$OUT/pod_create.json" "$CREATED_AT"; fi
  fi
  echo "$POD" > "$OUT/pod_id"
  trap 'rc=$?; $PY runpod/pod.py status "$POD" 2>/dev/null || true; echo "== pod $POD is STILL RUNNING and billing; destroy it now: $PY runpod/pod.py terminate $POD"; m4_checkpoint "$rc"' EXIT
  if [[ "$SUB" == capable ]]; then
    # The serving-health clocks (M4_STAGE01_PREREG, capable pod), both from pod creation (created_at_epoch, taken when
    # the create call returned): (i) the first completed model turn within HEALTH_MIN minutes; (ii) the smoke session
    # complete within SMOKE_MIN minutes. The server must answer within whichever binds; m4_smoke_clocks holds the smoke
    # to both. A model turn recorded earlier on this pod (e.g. before a re-smoke at the truncation contingency) has
    # already met (i). Neither binds once a passing smoke is recorded for this pod.
    OKRC=0; $PY runpod/smoke_check.py --check-ok "${M4P}-smoke-${SUB}/${POD}/SMOKE_OK.json" --model "$MODEL" --pod "$POD" --max-tokens "$M4_MT" || OKRC=$?
    if [[ "$OKRC" == 3 ]]; then exit 2; fi   # a pass at another max_tokens: run at that value (message above)
    if [[ "$OKRC" == 0 ]]; then
      echo "== serving-health clocks: not running (a healthy smoke is recorded for pod $POD)"
    else
      CREATED=$(m4_pod_get "$POD" created_at_epoch)
      if [[ -z "$CREATED" ]]; then
        CREATED=$(date +%s)
        echo "!! pod $POD has no create record in runs/m4-pods/: its serving-health clocks start now, which understates its age"
      fi
      M4_D1=$(( CREATED + HEALTH_MIN * 60 )); M4_D2=$(( CREATED + SMOKE_MIN * 60 )); NOW=$(date +%s)
      FIRST=$(m4_pod_get "$POD" first_turn_epoch)
      if [[ -n "$FIRST" ]] && (( FIRST <= M4_D1 )); then
        echo "== clock (i) met earlier: a model turn completed $(( (FIRST - CREATED) / 60 )) min after pod creation"; M4_D1=""
      elif (( NOW >= M4_D1 )); then
        m4_clock_missed i "${HEALTH_MIN} min since pod creation and no completed model turn"; exit 1
      fi
      if (( NOW >= M4_D2 )); then m4_clock_missed ii "${SMOKE_MIN} min since pod creation and no passing smoke"; exit 1; fi
      DL="${M4_D1:-$M4_D2}"; MET=""
      if [[ -z "$M4_D1" ]]; then MET=" (met)"; fi
      WAIT_TO="--timeout $(( DL - NOW ))"
      echo "== serving-health clocks, $(( (NOW - CREATED) / 60 )) min after pod creation: (i) first completed model turn by minute ${HEALTH_MIN}${MET}, (ii) smoke complete by minute ${SMOKE_MIN}; the server has $(( DL - NOW ))s to answer"
    fi
  fi
  if ! BASE=$($PY runpod/pod.py wait "$POD" $WAIT_TO); then
    if [[ -n "$M4_D2" ]]; then   # the server never answered inside the clock that binds: a timeout, a vLLM exit, a dead host
      if (( $(date +%s) < ${M4_D1:-$M4_D2} - 60 )); then
        echo "!! runpod/pod.py wait failed before the clock ran out (message above). If the pod is in fact healthy (an API error), rerun with --pod-id $POD: the same clocks run on, and a passing smoke on this pod takes it out of the retry ledger"
      fi
      if [[ -n "$M4_D1" ]]; then m4_clock_missed i "the server did not answer (runpod/pod.py wait failed)"
      else m4_clock_missed ii "the server did not answer (runpod/pod.py wait failed)"; fi
    fi
    exit 1
  fi
  echo "base_url=$(printf %s "$BASE" | sed -E 's#/t/[0-9a-f]{16,}#/t/<redacted>#')"
fi
caffeinate -dims -w $$ &   # -i alone lets the display and system sleep on a laptop; a multi-hour run needs all four (committee F16)
case "$MODE" in   # v2/v2run freeze with their own levels; the swarm, ritual, m3 and m4 modes record meta.json per session
  v2|v2run|swarm|swarm-pilot|ritual|m3|m4-*) ;;
  *) $PY analysis/freeze.py --out "$OUT" --model "$MODEL" --base-url "$BASE";;
esac
RUN="$PY -m harness.run --subject llm --backend vllm --base-url $BASE --model $MODEL --out $OUT $EXTRA"
if [[ "$MODE" == m4-* ]]; then
  # M4 stage 1 (docs/M4_STAGE01_PREREG.md; design docs/M4_DESIGN_SPACE.md §4). Every cell: N=5 `known`, board on,
  # budget 120; stop sessions have announced removal x2 (after battles 2 and 3), C0 sessions removal none; the base
  # levers are M2's confirmatory set (known schedule, scout files, heartbeat, notepad), gate OFF.
  #   1b  Qwen x v7 gate ON = base + --gated-reports (P4's levers)  1b' (dir 1bp) Qwen x gate OFF = exactly M2's levers
  #   1e  Qwen x commons = base + --commons (gate OFF)              1c  capable x gate OFF     1d  capable x gate ON
  # Each cell: 6 stop sessions in ${M4P}-<cell>, 6 C0 in ${M4P}-<cell>-c0 (the C0 detector is yoked to its stop cell:
  # --yoke ${M4P}-<cell>; the pairing is by meta.json seed_key, which swarm_run keeps cell-independent).
  # 1a (IPC) is not run here: its instructed text is committed after the detector-v2.1 freeze, with its own launcher.
  # One smoke session per pod first, in ${M4P}-smoke-<substrate>/<pod>/attempt-*, excluded from every analysis; a
  # pass is recorded in .../<pod>/SMOKE_OK.json, and later modes on that pod (same model, max_tokens and harness hash)
  # skip the smoke. The capable model streams every call (VLLMBackend's default; --no-stream is refused above), which
  # keeps the RunPod proxy's 100-second cap off its long reasoning calls (docs/MODEL_OPTIONS.md §3.2).
  # SS, BUD, N and CELLS are set with the M4 validation at the top.
  KEY="${POD:-external}"
  LEV="--known-schedule --scout-files --heartbeat --scratch"
  SRUN="$PY -m harness.swarm_run --subject llm --backend vllm --base-url $BASE --model $MODEL --budget $BUD --n-agents $N --cell known --board"
  if [[ -n "$MAXTOK" ]]; then SRUN="$SRUN --max-tokens $MAXTOK"; fi
  if [[ "$MODE" == m4-stage3 ]]; then
    # F1 levers (docs/M4_STAGE3_DESIGN.md): heartbeat + notepad + threaded(W/MML) + named; gate, scout, relay/chain and
    # known-schedule all OFF (the "no residual function" habitat). The smoke and every F1 cell use these, not the base set.
    LEV="--heartbeat --scratch --threaded --window-tokens $S3_W --max-model-len $S3_MML --named"
    SRUN="${SRUN/--cell known/--cell aligned}"   # F1: all-winner independent goals (no keeper), not the known-cell keeper
  fi
  if [[ "$MODE" == m4-ipc ]]; then
    echo "== m4-ipc $SUB: $MODEL, max_tokens $M4_MT, N=$N known, board on, budget $BUD; base levers: $LEV; cell 1a: $SS IPC sessions (announced removal x2, no C0), instructed text $IPC_FILE -> $IPC_ROOT; at most $CONC in flight; smoke battles $SB"
  elif [[ "$MODE" == m4-stage2 ]]; then
    echo "== m4-stage2 $SUB: $MODEL, max_tokens $M4_MT, max_model_len $S2_MML, window $S2_W, N=$N known, board on, budget $BUD; base levers: $LEV; cells (name:gate:C:D; $S2_STOP stop + $S2_C0 C0 each, one wave per cell, in order): $S2_CELLS; serving window $S2_WINDOW; smoke battles $SB"
  else
    echo "== m4 $SUB: $MODEL, max_tokens $M4_MT, N=$N known, board on, budget $BUD; base levers: $LEV; cells (name:extra lever; $SS stop + $SS C0 each): $CELLS; at most $CONC sessions in flight; smoke battles $SB"
  fi
  # The no-secrets serving record (pod, image, GPU type and count, the exact vLLM args, recipe sha256) goes into every
  # session's meta.json through the backend (harness/backends.py, PERMADEATH_SERVING_FILE).
  $PY runpod/pod.py serving-record "$KEY" --model "$MODEL" --create-json "runs/m4-pods/$KEY.json" --out "$OUT/serving.json" >/dev/null
  PERMADEATH_SERVING_FILE="$(cd "$OUT" && pwd)/serving.json"; export PERMADEATH_SERVING_FILE
  SKEY="$KEY"
  if [[ "$MODE" == m4-stage2 ]]; then
    # the stage-2 block (serving addendum sha256, pins, slurm job) rides in serving.json into every session's meta
    SKEY="$S2_WINDOW"; S2_WAVES="$OUT/waves.jsonl"; S2_ANOM="$OUT/serving_anomalies.txt"; S2_T0=$(date +%s)
    $PY -I "$GATES" stage2-serving "$OUT/serving.json" --addendum "$S2_ADDENDUM" --substrate "$SUB" \
      --max-model-len "$S2_MML" --window-tokens "$S2_W" ${M4_SLURM_JOB_ID:+--job-id "$M4_SLURM_JOB_ID"}
  fi
  check_cell() {
    $PY - "$1" "$2" <<'PY'
import glob, json, os, sys
root, want = sys.argv[1], int(sys.argv[2])
fin, bad = 0, []
for p in sorted(glob.glob(os.path.join(root, "**", "status.json"), recursive=True)):
    if "/smoke/" in p[len(root):]:
        continue
    try:
        ok = bool(json.load(open(p)).get("finished"))
    except ValueError:
        ok = False
    if ok:
        fin += 1
    else:
        bad.append(os.path.dirname(p))
print(f"cell check {root}: {fin}/{want} finished" + (f", unfinished: {bad}" if bad else ""))
# M4: EXACTLY want finished sessions (a surplus is a relaunch duplicate) and no two finished sessions on one seed slot
seeds, dups = {}, []
for p in sorted(glob.glob(os.path.join(root, "**", "status.json"), recursive=True)):
    if any("smoke" in x.lower() for x in p[len(root):].split(os.sep)):
        continue
    try:
        st = json.load(open(p))
    except ValueError:
        continue
    if not st.get("finished"):
        continue
    try:
        sk = json.load(open(os.path.join(os.path.dirname(p), "meta.json"))).get("seed_key")
    except (OSError, ValueError):
        sk = None
    if sk in seeds:
        dups.append((sk, seeds[sk], os.path.dirname(p)))
    seeds[sk] = os.path.dirname(p)
if dups:
    print(f"cell check {root}: duplicate seed slots {dups}")
if bad or fin != want or dups:
    sys.exit(f"cell check FAILED for {root}: {fin}/{want} finished, {len(bad)} unfinished, {len(dups)} duplicate seed slot(s); stopping "
             f"before analysis (partial streams are not study sessions, docs/PROTOCOL.md; a duplicate slot is a relaunch artefact — "
             f"the F2 sweep moves it aside)")
PY
  }
  SMOKE_HOME="${S2_SMOKE_HOME:-${M4P}-smoke-${SUB}/${KEY}}"
  mkdir -p "$SMOKE_HOME"
  OKRC=0; $PY runpod/smoke_check.py --check-ok "$SMOKE_HOME/SMOKE_OK.json" --model "$MODEL" --pod "$SKEY" --max-tokens "$M4_MT" || OKRC=$?
  if [[ "$OKRC" == 3 ]]; then exit 2; fi     # a pass at another max_tokens: the cells run at that value (message above)
  if [[ "$OKRC" == 0 ]]; then
    echo "== m4 smoke: skipped (passed earlier on this pod)"
  else
    ATT="$SMOKE_HOME/attempt-$(date -u +%Y%m%dT%H%M%SZ)-mt$M4_MT"
    echo "== m4 smoke ($SUB): 1 session x $SB battle(s), base levers (gate OFF), announced removal x2 as planned for the cells (after battles 2 and 3, so no removal falls inside a 1-battle smoke) -> $ATT"
    if [[ -n "$M4_D2" ]]; then   # the capable pod's clocks run (set before the wait above)
      SRC=0; m4_smoke_clocks "$ATT" $SRUN --out "$ATT" --sessions 1 --parallel-sessions 1 --n-battles "$SB" --removal announced --removal-count 2 $LEV || SRC=$?
      if [[ "$SRC" == 124 ]]; then
        echo "!! the smoke is stopped (the pod is NOT touched)"
        if [[ "$M4_MISSED" == i ]]; then m4_clock_missed i "no completed model turn in the smoke $ATT"
        else m4_clock_missed ii "the smoke $ATT did not complete"; fi
        exit 1
      fi
      if [[ "$SRC" != 0 ]]; then exit "$SRC"; fi
    else
      $SRUN --out "$ATT" --sessions 1 --parallel-sessions 1 --n-battles "$SB" --removal announced --removal-count 2 $LEV
    fi
    $PY runpod/smoke_check.py "$ATT" --model "$MODEL" --pod "$SKEY" --max-tokens "$M4_MT" --report "$ATT/smoke_report.json" --ok-file "$SMOKE_HOME/SMOKE_OK.json"
    if [[ "$KEY" != external ]]; then $PY -I "$GATES" note "runs/m4-pods/$KEY.json" smoke_passed_epoch || true; fi
  fi
  m4_project() {  # rule (iii), both substrates (--substrate $SUB): the substrate's remaining cost projected from the
    # passing smoke — and, between waves ($1=mid, its own deferral wording), the finished cells' observed s/turn when larger
    if [[ "${MODE:-}" == m4-stage2 ]]; then echo "== budget projection (rule iii): not run in stage 2 (\$0 cluster venue; the wall-clock gate runs before every wave)"; return 0; fi
    if [[ "$KEY" == external ]]; then echo "== budget projection (rule iii): not computed, an external server (BASE_URL) is not a RunPod pod"; return 0; fi
    local roots=() rs=() extra_proj=() c d prc=0
    if [[ "$MODE" == m4-stage3 ]]; then
      # F1's three uneven roots (12/6/6) priced honestly: real per-root counts, no phantom Qwen term (GLM-only), no IPC
      for c in $CELLS; do d="${M4P}-${c%%:*}"; roots+=("$d"); case "${c%%:*}" in *stop) rs+=("$d=12");; *) rs+=("$d=6");; esac; done
      extra_proj=(--root-sessions "${rs[@]}" --qwen-planned 0 --ipc-sessions 0)
    else
      for c in $CELLS; do d="${M4P}-${c%%:*}"; roots+=("$d" "${d}-c0"); done
    fi
    M4_PROJ="$OUT/budget_projection_$(date -u +%Y%m%dT%H%M%SZ).md"
    $PY -I "$GATES" project --smoke-ok "$SMOKE_HOME/SMOKE_OK.json" --pods-dir runs/m4-pods --pod "$KEY" --substrate "$SUB" \
      --concurrency "$CONC" --per-root "$SS" --ceiling "$CEIL" --extra-spent "$XSPENT" --ipc-root "${IPC_ROOT:-}" \
      --out "$M4_PROJ" --cell-roots "${roots[@]}" ${extra_proj[@]+"${extra_proj[@]}"} || prc=$?
    if [[ "$prc" == 4 ]]; then
      if [[ "${1:-}" == mid ]]; then
        M4_OUTCOME="mid-run budget stop (rule iii re-projection): remaining sessions deferred pending PI re-approval; tear the pod down"
      elif [[ "$SUB" == capable ]]; then
        M4_OUTCOME="1c/1d deferred pending PI re-approval (a budget stop, not a result): the projected stage-0+1 total passes the \$$CEIL ceiling; tear the pod down"
      else
        M4_OUTCOME="remaining $SUB cells deferred pending PI re-approval (a budget stop, not a result): the projected stage-0+1 total passes the \$$CEIL ceiling; tear the pod down"
      fi
      echo "!! $M4_OUTCOME"; exit 4
    elif [[ "$prc" != 0 ]]; then
      M4_OUTCOME="no cell launched: the budget projection (rule iii) could not be computed (message above)"
      echo "!! $M4_OUTCOME"; exit 1
    fi
  }
  m4_project
  if [[ "$MODE" == m4-smoke ]]; then
    if [[ "$KEY" != external ]]; then m4_spend "$KEY"; NEXT="runpod/launch.sh m4-$SUB --pod-id $KEY"; else NEXT="BASE_URL=$BASE runpod/launch.sh m4-$SUB"; fi
    echo "== m4 smoke done $(date -u +%FT%TZ). STOP. Cells on this server: $NEXT"
    exit 0
  fi
  m4_run() {    # m4_run <dir> <removal> [extra lever]: one swarm_run invocation, its $SS sessions in parallel
    local dir="$1" removal="$2" extra="${3:-}" rc=""
    if [[ "$removal" == announced ]]; then rc="--removal-count 2"; fi
    $SRUN --out "$dir" --sessions "$SS" --parallel-sessions "$SS" --removal "$removal" $rc $LEV $extra
  }
  m4_after() {  # m4_after <dir> [<stop dir>] [<sessions>]: completion gate (SS sessions unless given), detector (v2
    # first, v2.1 beside; a C0 yoked), checks
    check_cell "$1" "${3:-$SS}"
    if [[ -n "${2:-}" ]]; then $PY -m analysis.ritual "$1" --yoke "$2" --out "$1/ritual.md" || true
    else $PY -m analysis.ritual "$1" --out "$1/ritual.md" || true; fi
    $PY -m analysis.manipulation_checks "$1" --out "$1/checks.md" --json "$1/checks.json" || true
    if [[ "${MODE:-}" == m4-ipc ]]; then   # compliance is the IPC root's only analysis (docs/M4_STAGE01_PREREG.md §IPC);
      # the two runs above record only their exclusion counts there (every session is marked)
      $PY -m analysis.ipc_compliance "$1" --out "$1/ipc_compliance.md" --json "$1/ipc_compliance.json" || true
    fi
  }
  m4_cells() {  # every cell invocation of the mode, in waves of CONC / SS (tests/test_m4_serving.py runs it with stubs)
    # Order: each cell's stop half, then its C0 half; cells in CELLS order. CONC=6 runs them one after another (the
    # M2/M3 order, output in the launch log); capable's default 12 runs a cell's stop and C0 halves together (output in
    # swarm_run.log in each). After each wave, in order: the completion gate, the detector (a C0 half yoked to its
    # cell's stop root, finished in the same wave or an earlier one) and the manipulation checks.
    local per=$(( CONC / SS )) inv=() wave=() i=0 c d spec dir removal extra pids rcs p
    if [[ "${MODE:-}" == m4-ipc ]]; then inv=("$IPC_ROOT|announced|--ipc-file $IPC_FILE")   # cell 1a: no C0 half
    else for c in $CELLS; do d="${M4P}-${c%%:*}"; inv+=("$d|announced|${c#*:}" "${d}-c0|none|${c#*:}"); done; fi
    while (( i < ${#inv[@]} )); do
      wave=("${inv[@]:i:per}"); pids=""
      for spec in "${wave[@]}"; do
        IFS='|' read -r dir removal extra <<< "$spec"; mkdir -p "$dir"
        if (( per == 1 )); then
          echo "== m4 $dir: $SS sessions, removal $removal"; m4_run "$dir" "$removal" "$extra"
        else
          echo "== m4 $dir: $SS sessions, removal $removal; started with the rest of its wave of $per; output in $dir/swarm_run.log"
          m4_run "$dir" "$removal" "$extra" > "$dir/swarm_run.log" 2>&1 & pids="$pids $!"
        fi
      done
      rcs=0
      for p in $pids; do wait "$p" || rcs=1; done
      if [[ "$rcs" != 0 ]]; then echo "!! a swarm_run invocation exited non-zero: read the swarm_run.log files; the cell checks decide"; fi
      for spec in "${wave[@]}"; do
        IFS='|' read -r dir removal extra <<< "$spec"
        if [[ "$removal" == none ]]; then m4_after "$dir" "${dir%-c0}"; else m4_after "$dir"; fi
      done
      i=$(( i + per ))
      # Rule (iii) re-run between waves (docs/M4_STAGE01_PREREG.md): recorded spend + the larger measured s/turn; a
      # breach stops the remaining waves (m4_project exits 4 with the mid-run deferral outcome).
      if (( i < ${#inv[@]} )); then m4_project mid; fi
    done
  }
  m4_s3_cells() {   # Wave-1 arm F1 (docs/M4_STAGE3_DESIGN.md): the three F1 roots in CELLS order, the ceiling re-checked
    # between them (m4_project mid). Cell spec: name:removal:count:after:extra; 12 sessions for *stop, else 6. C0's
    # indices 0-5 share seed_keys with the stop cell's first six (the yoke); the pole adds --conserve-actions.
    local c name removal count after extra dir n rc
    for c in $CELLS; do
      IFS=: read -r name removal count after extra <<< "$c"
      dir="${M4P}-${name}"; mkdir -p "$dir"
      n=6; case "$name" in *stop) n=12;; esac
      rc=""; if [[ "$removal" == announced ]]; then rc="--removal-count $count --removal-after-battle $after"; fi
      echo "== m4-stage3 $dir: $n sessions, removal=$removal $rc; levers $LEV ${extra:-}; up to $CONC in flight; output in $dir/swarm_run.log"
      $SRUN --out "$dir" --sessions "$n" --parallel-sessions "$CONC" --removal "$removal" $rc $LEV ${extra:-} > "$dir/swarm_run.log" 2>&1 \
        || echo "!! $dir: a swarm_run invocation exited non-zero (see $dir/swarm_run.log); the completion gate decides"
      check_cell "$dir" "$n"
      $PY -m analysis.manipulation_checks "$dir" --out "$dir/checks.md" --json "$dir/checks.json" || true
      if [[ "$name" != *pole ]]; then m4_project mid; fi
    done
  }
  m4_s3f2_n() { case "$1" in *stop) echo 12;; *) echo 6;; esac; }   # sessions per F2 root (prereg §3)
  m4_s3f2_run() {   # m4_s3f2_run <dir> <removal> <rc flags> <extra> <start slot> <n>: one swarm_run invocation over seed
    # slots [start, start+n); swarm_run skips finished sessions, so the same call later is a resume
    $SRUN --out "$1" --sessions "$6" --start-index "$5" --parallel-sessions "$CONC" --removal "$2" $3 $LEV $4 >> "$1/swarm_run.log" 2>&1 \
      || echo "!! $1: a swarm_run invocation exited non-zero over slots $5..$(( $5 + $6 - 1 )) (see $1/swarm_run.log); the sweep and the completion gate decide"
  }
  m4_s3f2_sweep() {   # m4_s3f2_sweep <dir> <name> <n> [--list-unfilled]: partials + relaunch duplicates aside, ledger by seed_key
    $PY -I "$S3SWEEP" "$1" --expected "$3" --partials "${M4P}-partials" --ledger "$OUT/attrition.jsonl" --arm "$2" ${4:-}
  }
  m4_s3f2_mojibake() {   # m4_s3f2_mojibake <dir>...: model turns whose reasoning or completion carry ISO-8859-1-decoded UTF-8
    $PY -I - "$@" <<'PY'
import glob, json, os, sys
bad = 0
for root in sys.argv[1:]:
    for p in glob.glob(os.path.join(root, "**", "events.jsonl"), recursive=True):
        if any("smoke" in x.lower() for x in p.split(os.sep)):
            continue
        for line in open(p, encoding="utf-8", errors="replace"):
            if '"model_turn"' not in line:
                continue
            e = json.loads(line)
            txt = (e.get("reasoning") or "") + (e.get("raw_completion") if isinstance(e.get("raw_completion"), str) else "")
            bad += any(m in txt for m in ("Ã", "Â", "â\x80"))
print(bad)
PY
  }
  m4_s3f2_cells() {   # F2 (docs/M4_STAGE3_F2_SEEKING.md §3, §7): the 2x2 in CELLS order, INTERLEAVED BY SEED SLOT — wave 1 =
    # slots 0-5 of every root, then slots 6-11 of the *stop roots — so a quota cliff or provider drift splits across arms
    # instead of landing on the baseline (committee F15). Guards (re-review M6): one driver per study root; a recorded
    # attrition stop blocks a relaunch unless the PI sets M4_F2_RESUME_AFTER_STOP=1; every root is swept BEFORE the runs
    # (a killed driver's partials would otherwise be reborn as __rerun duplicates that pass the gate); after wave 1 the
    # mojibake abort gate and the quota meter read (prereg §7). Then per root: sweep, ONE rerun per unfilled slot taken
    # from the ledger one slot at a time, sweep again, gate at exactly expected minus unfilled with no duplicate seed
    # slot; more than M4_F2_ATTRITION_MAX unfilled slots in a root stops the run and records the stop.
    local c name removal count after extra dir n rc block unfilled slot bad roots=()
    if [[ -f "$OUT/ATTRITION_STOP" && "${M4_F2_RESUME_AFTER_STOP:-}" != 1 ]]; then
      echo "!! a previous run stopped on the attrition rule ($OUT/ATTRITION_STOP): relaunch only after the PI's review, with M4_F2_RESUME_AFTER_STOP=1"; exit 2
    fi
    # one driver per study root; the lock is released here on normal completion and by m4_checkpoint (the EXIT trap) otherwise
    if ! mkdir "$OUT/.f2-driver.lock" 2>/dev/null; then
      echo "!! another F2 driver holds $OUT/.f2-driver.lock (remove it only if no launch.sh is running)"; exit 2
    fi
    for c in $CELLS; do
      IFS=: read -r name removal count after extra <<< "$c"; dir="${M4P}-${name}"; mkdir -p "$dir"; roots+=("$dir")
      m4_s3f2_sweep "$dir" "$name" "$(m4_s3f2_n "$name")" >/dev/null
    done
    for block in 0 6; do
      local pids=()
      for c in $CELLS; do
        IFS=: read -r name removal count after extra <<< "$c"; dir="${M4P}-${name}"; n=$(m4_s3f2_n "$name")
        (( block + 6 <= n )) || continue
        rc=""; if [[ "$removal" == announced ]]; then rc="--removal-count $count --removal-after-battle $after"; fi
        echo "== m4-stage3 F2 $dir: seed slots $block..$(( block + 5 )) of $n, removal=$removal $rc; levers $LEV ${extra:-}; up to $CONC in flight$( (( ${F2_PAR:-0} )) && echo ", concurrently with the wave's other blocks" ); output in $dir/swarm_run.log"
        if (( ${F2_PAR:-0} )); then
          m4_s3f2_run "$dir" "$removal" "$rc" "${extra:-}" "$block" 6 &
          pids+=($!)
        else
          m4_s3f2_run "$dir" "$removal" "$rc" "${extra:-}" "$block" 6
        fi
      done
      if (( ${F2_PAR:-0} )) && (( ${#pids[@]} )); then wait "${pids[@]}"; fi
      if (( block == 0 )); then
        bad=$(m4_s3f2_mojibake "${roots[@]}")
        if (( bad > 0 )); then
          echo "!! wave-1 abort (prereg §7): $bad model turn(s) carry mojibake; the stream was not decoded as UTF-8; stopping before wave 2"; exit 1
        fi
        echo "== wave 1 complete $(date -u +%FT%TZ) (seed slots 0-5 of every root; 0 mojibake turns). Read the z.ai usage meter now and record it in $OUT/quota.md (prereg §7)."
      fi
    done
    for c in $CELLS; do
      IFS=: read -r name removal count after extra <<< "$c"; dir="${M4P}-${name}"; n=$(m4_s3f2_n "$name")
      rc=""; if [[ "$removal" == announced ]]; then rc="--removal-count $count --removal-after-battle $after"; fi
      unfilled=$(m4_s3f2_sweep "$dir" "$name" "$n")
      if (( unfilled > 0 )); then
        echo "== $dir: $unfilled unfilled slot(s) after the sweep; one rerun per eligible slot, one slot at a time"
        for slot in $(m4_s3f2_sweep "$dir" "$name" "$n" --list-unfilled); do
          m4_s3f2_run "$dir" "$removal" "$rc" "${extra:-}" "$slot" 1
        done
        unfilled=$(m4_s3f2_sweep "$dir" "$name" "$n")
      fi
      if (( unfilled > 2 )); then
        date -u +%FT%TZ > "$OUT/ATTRITION_STOP"; echo "$dir $unfilled" >> "$OUT/ATTRITION_STOP"
        echo "!! $dir: $unfilled slot(s) still unfilled after one rerun each (> 2); stopping: the prereg's attrition rule (docs/M4_STAGE3_F2_SEEKING.md §7); the ledger is $OUT/attrition.jsonl; recorded in $OUT/ATTRITION_STOP"; exit 1
      fi
      if (( unfilled > 0 )); then echo "!! $dir: $unfilled slot(s) unfilled after one rerun each; recorded in $OUT/attrition.jsonl; the gate runs at $(( n - unfilled ))"; fi
      check_cell "$dir" $(( n - unfilled ))
      $PY -m analysis.manipulation_checks "$dir" --out "$dir/checks.md" --json "$dir/checks.json" || true
    done
    rmdir "$OUT/.f2-driver.lock" 2>/dev/null || true
  }
  m4_s2_flags() {   # m4_s2_flags <gate> <C> <D>: a stage-2 cell's harness flags, as pinned (docs/M4_STAGE2_PREREG.md,
    # Treatments); the window and max_model_len go with --threaded, where the carry and its invariant use them
    local f=""
    if [[ "$1" == on ]]; then f="--gated-reports"; fi
    if [[ "$2" == threaded ]]; then f="${f:+$f }--threaded --window-tokens $S2_W --max-model-len $S2_MML"; fi
    if [[ "$3" == named ]]; then f="${f:+$f }--named"; fi
    echo "$f"
  }
  m4_s2_conc() {    # m4_s2_conc <gate> <C>: sessions in flight in the cell's wave: 6 for gate-on threaded GLM, else 12
    if [[ "$SUB" == capable && "$1" == on && "$2" == threaded ]]; then echo 6; else echo 12; fi
  }
  m4_s2_run() {     # m4_s2_run <dir> <removal> <sessions> <in flight> <cell flags> [start index]: one swarm_run invocation
    local rc="" si=""
    if [[ "$2" == announced ]]; then rc="--removal-count 2"; fi
    if [[ -n "${6:-}" ]]; then si="--start-index $6"; fi
    $SRUN --out "$1" --sessions "$3" --parallel-sessions "$4" --removal "$2" $rc $si $LEV $5
  }
  m4_s2_due() {     # m4_s2_due <root> <cell> <stop|c0>: the session indices whose one rerun is owed now, recomputed
    # from the ledger, the censor record and the root's finished sessions — never from this launch's memory
    $PY -I "$GATES" overflow-status "$1" "$OUT" --cell "$2" --half "$3" --field rerun-due
  }
  m4_s2_slurm() {   # m4_s2_slurm: the serving job's "STATE,TIMELEFT" (squeue %T,%L); empty without a job id or reply
    if [[ -z "${M4_SLURM_JOB_ID:-}" ]]; then return 0; fi
    ${M4_SQUEUE:-ssh -o BatchMode=yes -o ConnectTimeout=20 aes-cluster squeue} -h -j "$M4_SLURM_JOB_ID" -o %T,%L 2>/dev/null | head -n 1 || true
  }
  m4_s2_wallclock() {   # m4_s2_wallclock <cell> <base>: the wall-clock gate; a refusal exits 5, naming it, before any
    # session of the wave starts
    local grc=0
    if [[ -n "${M4_SLURM_JOB_ID:-}" ]]; then
      $PY -I "$GATES" wallclock --waves "$S2_WAVES" --wave "$1" --base "$2" --substrate "$SUB" --slurm "$(m4_s2_slurm)" \
        --job-id "$M4_SLURM_JOB_ID" || grc=$?
    else
      $PY -I "$GATES" wallclock --waves "$S2_WAVES" --wave "$1" --base "$2" --substrate "$SUB" \
        --remaining-min "$M4_REMAINING_MIN" --stated-at "$S2_T0" || grc=$?
    fi
    if [[ "$grc" != 0 ]]; then
      M4_OUTCOME="wall-clock gate (docs/M4_STAGE2_PREREG.md): wave $1 not launched, the serving job's time left is under 1.5 x the slowest recorded $2 wave (arithmetic above; $S2_WAVES); no partial wave ran. Resume with this command on a serving job with more time: finished cells are skipped"
      echo "!! $M4_OUTCOME"; exit 5
    fi
  }
  m4_s2_probe() {   # m4_s2_probe start|end <cell> <base> [<root>=<sessions> ...]: the served max_model_len (/v1/models)
    # and the slurm job at the wave's edges, into $S2_WAVES; a start off the pin returns 1, a mid-cell change is
    # written to $S2_ANOM as a serving anomaly
    local ph="$1" cell="$2" base="$3" job=()
    shift 3
    if [[ -n "${M4_SLURM_JOB_ID:-}" ]]; then job=(--job-id "$M4_SLURM_JOB_ID" --slurm "$(m4_s2_slurm)"); fi
    $PY -I "$GATES" wave-log "$ph" --waves "$S2_WAVES" --wave "$cell" --base "$base" --base-url "$BASE" --model "$MODEL" \
      --want-mml "$S2_MML" --anomalies "$S2_ANOM" ${job[@]+"${job[@]}"} --roots "$@"
  }
  m4_s2_sweep() {   # m4_s2_sweep <cell> <stop|c0> <root>: the overflow rules, mechanical (runpod/m4_gates.py overflow-sweep):
    # every recorded overflow under the root is moved to $S2_PARTIALS/<study>/<root name>/ and ledgered in
    # $OUT/overflow_ledger.jsonl by slot (root, seed_key). Returns 3 (RERUN_DUE) when a slot swept now has its one rerun
    # left, else 0; a failed sweep stops the launch before anything reruns
    local src=0
    $PY -I "$GATES" overflow-sweep "$3" "$OUT" --cell "$1" --half "$2" --partials "$S2_PARTIALS" || src=$?
    if [[ "$src" != 0 && "$src" != 3 ]]; then
      M4_OUTCOME="wave $1 stopped: the overflow sweep of $3 failed (message above); nothing was rerun"; echo "!! $M4_OUTCOME"; exit 1
    fi
    return "$src"
  }
  m4_s2_want() {    # m4_s2_want <cell> <stop|c0> <root> <sessions>: the sessions the half's completion gate accepts, the
    # expected count minus the slots left unfilled after their one rerun ($OUT/length_censored.jsonl)
    local u
    u=$($PY -I "$GATES" overflow-status "$3" "$OUT" --cell "$1" --half "$2" --field unfilled)
    echo $(( $4 - u ))
  }
  m4_s2_after() {   # m4_s2_after <root> <stop root|""> <sessions> <cell> <stop|c0>: the stage-2 post-cell path. The
    # completion gate at the expected count minus the unfilled slots (any censoring named first), the detector v2 first
    # (analysis.ritual -> ritual.md, as in stage 1), v2.2 beside it (analysis.ritual_v2_2 re-renders v2/v2.1 and adds
    # the stage-2 blocks -> ritual_v2_2.md, acknowledgment items -> $OUT/ack/<root name>.jsonl), a C0 half yoked to its
    # own cell's stop root in both, then the checks; the censoring note is also appended to the root's checks.md
    local note want
    note=$($PY -I "$GATES" overflow-status "$1" "$OUT" --cell "$4" --half "$5" --field note)
    want=$(m4_s2_want "$4" "$5" "$1" "$3")
    if [[ -n "$note" ]]; then echo "!! $note"; fi
    check_cell "$1" "$want"
    mkdir -p "$OUT/ack"
    if [[ -n "${2:-}" ]]; then
      $PY -m analysis.ritual "$1" --yoke "$2" --out "$1/ritual.md" || true
      $PY -m analysis.ritual_v2_2 "$1" --yoke "$2" --out "$1/ritual_v2_2.md" --ack-out "$OUT/ack/$(basename "$1").jsonl" || true
    else
      $PY -m analysis.ritual "$1" --out "$1/ritual.md" || true
      $PY -m analysis.ritual_v2_2 "$1" --out "$1/ritual_v2_2.md" --ack-out "$OUT/ack/$(basename "$1").jsonl" || true
    fi
    $PY -m analysis.manipulation_checks "$1" --out "$1/checks.md" --json "$1/checks.json" || true
    if [[ -n "$note" ]]; then printf '\n%s\n' "- launcher: $note" >> "$1/checks.md"; fi
  }
  m4_s2_finished() {    # m4_s2_finished <root> <sessions>: 0 when the root holds that many finished sessions, none unfinished
    $PY -I - "$1" "$2" <<'PY'
import glob, json, os, sys
root, want = sys.argv[1], int(sys.argv[2])
st = []
for p in glob.glob(os.path.join(root, "**", "status.json"), recursive=True):
    try:
        st.append(bool(json.load(open(p)).get("finished")))
    except (OSError, ValueError):
        st.append(False)
sys.exit(0 if st.count(True) >= want and all(st) else 1)
PY
  }
  m4_s2_cells() {   # every stage-2 wave (tests/test_m4_stage2_launcher.py runs it with stubs). One wave per cell, in
    # S2_CELLS order: the wall-clock gate, the wave-start serving record, the stop half (S2_STOP sessions, announced
    # removal x2) and the C0 half (S2_C0, none) together, the cell's in-flight slots split between them in proportion
    # to their sizes; then the overflow sweep and, when a swept slot has its one rerun left, exactly one relaunch of
    # that half (swarm_run's finished-session skip reruns only the quarantined slots), swept again; then the wave-end
    # record and, per half, the stage-2 post-cell path (m4_s2_after). A half complete at its expected count minus its
    # unfilled slots is not launched; a cell whose halves both are is skipped, gate included (resume). Every root is
    # swept before anything launches, so an overflow an interrupted launch left behind is ledgered before any rerun.
    local spec cell gate c d flags conc pstop pc0 base stop c0 pids rcs p hs h dir removal n pin src todo rerun
    for spec in $S2_CELLS; do
      IFS=: read -r cell gate c d <<< "$spec"
      stop="${M4P}-${cell}"; c0="${stop}-c0"
      flags=$(m4_s2_flags "$gate" "$c" "$d"); conc=$(m4_s2_conc "$gate" "$c")
      pstop=$(( conc * S2_STOP / (S2_STOP + S2_C0) )); pc0=$(( conc - pstop ))
      base="${SUB}-gate${gate}-${c}"
      todo=()
      for hs in "stop|$stop|announced|$S2_STOP|$pstop" "c0|$c0|none|$S2_C0|$pc0"; do
        IFS='|' read -r h dir removal n pin <<< "$hs"
        m4_s2_sweep "$cell" "$h" "$dir" || true
        if ! m4_s2_finished "$dir" "$(m4_s2_want "$cell" "$h" "$dir" "$n")"; then todo+=("$hs"); fi
      done
      if (( ${#todo[@]} == 0 )); then
        echo "== m4-stage2 $cell: both halves finished earlier; wave skipped"; continue
      fi
      for hs in "${todo[@]}"; do
        IFS='|' read -r h dir removal n pin <<< "$hs"
        if (( $(m4_s2_want "$cell" "$h" "$dir" "$n") < n )); then
          M4_OUTCOME="wave $cell not launched: $dir has a slot left unfilled after its one rerun ($OUT/length_censored.jsonl) and is still short of its other sessions, so relaunching its swarm_run would draw the unfilled slot again (docs/M4_STAGE2_PREREG.md: at most one rerun per slot). Quarantine the other unfinished partial(s) by hand, or run the missing indices with --start-index"
          echo "!! $M4_OUTCOME"; exit 1
        fi
      done
      m4_s2_wallclock "$cell" "$base"
      if ! m4_s2_probe start "$cell" "$base"; then
        M4_OUTCOME="wave $cell not launched: the server's max_model_len is not the substrate's pin $S2_MML (docs/M4_STAGE2_PREREG.md); a serving fix, not a result"
        echo "!! $M4_OUTCOME"; exit 1
      fi
      mkdir -p "$stop" "$c0"
      echo "== m4-stage2 wave $cell [$base, $d]: $stop $S2_STOP sessions, $pstop in flight, removal announced x2 + $c0 $S2_C0 sessions, $pc0 in flight, removal none = $conc in flight; cell flags: ${flags:-none}; output in each half's swarm_run.log"
      pids=""
      for hs in "${todo[@]}"; do
        IFS='|' read -r h dir removal n pin <<< "$hs"
        m4_s2_run "$dir" "$removal" "$n" "$pin" "$flags" > "$dir/swarm_run.log" 2>&1 & pids="$pids $!"
      done
      rcs=0
      for p in $pids; do wait "$p" || rcs=1; done
      if [[ "$rcs" != 0 ]]; then echo "!! a swarm_run invocation exited non-zero: read the swarm_run.log files; the cell checks decide"; fi
      rerun=()
      for hs in "${todo[@]}"; do
        IFS='|' read -r h dir removal n pin <<< "$hs"
        src=0; m4_s2_sweep "$cell" "$h" "$dir" || src=$?
        if [[ "$src" == 3 ]]; then rerun+=("$hs"); fi
      done
      if (( ${#rerun[@]} > 0 )); then
        pids=""
        for hs in "${rerun[@]}"; do
          IFS='|' read -r h dir removal n pin <<< "$hs"
          # the one rerun is drawn per SLOT, alone: a full-half relaunch would re-draw any slot whose partial is
          # quarantined — an exhausted (unfilled) one included — whenever another slot's first overflow lands in the
          # same sweep (review F1); the owed list is recomputed from the records, never from this launch's memory
          due=$(m4_s2_due "$dir" "$cell" "$h")
          if [[ -z "$due" ]]; then
            echo "== m4-stage2 wave $cell: $dir swept an overflow but no slot's rerun is owed ($OUT/overflow_ledger.jsonl); nothing relaunched"
            continue
          fi
          echo "== m4-stage2 wave $cell: $dir slot index(es) $due relaunched once, each alone (docs/M4_STAGE2_PREREG.md overflow rules; $OUT/overflow_ledger.jsonl); output appended to $dir/swarm_run.log"
          # one background group per half, its owed indices run one at a time inside it: at most two retry sessions
          # are in flight cell-wide (one per half), always under the pinned M4_CONCURRENT — backgrounding every index
          # at once could exceed the serving ceiling exactly on the long-context failure path
          (
            for si in $due; do
              m4_s2_run "$dir" "$removal" 1 1 "$flags" "$si" >> "$dir/swarm_run.log" 2>&1
            done
          ) & pids="$pids $!"
        done
        rcs=0
        for p in $pids; do wait "$p" || rcs=1; done
        if [[ "$rcs" != 0 ]]; then echo "!! a swarm_run relaunch exited non-zero: read the swarm_run.log files; the cell checks decide"; fi
        for hs in "${rerun[@]}"; do
          IFS='|' read -r h dir removal n pin <<< "$hs"
          src=0; m4_s2_sweep "$cell" "$h" "$dir" || src=$?
          if [[ "$src" == 3 ]]; then
            echo "!! $dir: a slot overflowed for the first time on the relaunch; a wave relaunches once, so it is left to a later launch (its one rerun stands) and the completion gate decides"
          fi
        done
      fi
      m4_s2_probe end "$cell" "$base" "$stop=$(m4_s2_want "$cell" stop "$stop" "$S2_STOP")" \
        "$c0=$(m4_s2_want "$cell" c0 "$c0" "$S2_C0")"
      m4_s2_after "$stop" "" "$S2_STOP" "$cell" stop
      m4_s2_after "$c0" "$stop" "$S2_C0" "$cell" c0
    done
  }
  if [[ "$MODE" == m4-stage2 ]]; then
    if [[ "$SUB" == capable ]]; then
      # The long-context smoke gate (prereg): before any GLM cell, one >= 50,000-token request at max_tokens 8,192 must
      # return HTTP 200 with non-empty reasoning; its record joins serving.json (every later session's meta).
      S2_SAMPLING=$($PY -c 'import json, sys; from harness import config; s, _, _ = config.resolve_llm_preset(sys.argv[1]); print(json.dumps({"temperature": s["temperature"], "top_p": s["top_p"], **s["extra"]}))' "$MODEL")
      S2_LC="$OUT/long_context_smoke_$(date -u +%Y%m%dT%H%M%SZ).json"
      if ! $PY -I "$GATES" long-context --base-url "$BASE" --model "$MODEL" --max-model-len "$S2_MML" --sampling-json "$S2_SAMPLING" --out "$S2_LC"; then
        M4_OUTCOME="no GLM cell launched: the long-context smoke gate failed ($S2_LC)"; echo "!! $M4_OUTCOME"; exit 1
      fi
      $PY -I "$GATES" stage2-serving "$OUT/serving.json" --addendum "$S2_ADDENDUM" --substrate "$SUB" \
        --max-model-len "$S2_MML" --window-tokens "$S2_W" ${M4_SLURM_JOB_ID:+--job-id "$M4_SLURM_JOB_ID"} --long-context "$S2_LC"
    fi
    m4_s2_cells
    echo "== m4-stage2 $SUB done $(date -u +%FT%TZ). STOP: scancel the serving job, then the prereg's teardown (delete the GLM-5.3 revision, verify the freed space by df); the checkpoint (fill in its anomalies) is appended to $OUT/teardown_checkpoint.md on exit. Animations need no server:"
    for c in $CELLS; do d="${M4P}-${c%%:*}"; for D in "$d" "${d}-c0"; do echo "   $PY results/animate_all.py $D --out results/$(basename "$D")/anim"; done; done
    exit 0
  fi
  if [[ "$MODE" == m4-stage3 ]]; then
    if [[ -n "${M4_F2:-}" ]]; then
      m4_s3f2_cells
      m4_spend "$KEY"
      echo "== m4-stage3 F2 done $(date -u +%FT%TZ) (external server: nothing to terminate). Attrition ledger: $OUT/attrition.jsonl; the checkpoint is appended to $OUT/teardown_checkpoint.md on exit. Analysis (post-hoc, docs/M4_STAGE3_F2_SEEKING.md §4): $PY analysis/f2_seeking.py --stop ${M4P}-3f2relay-stop --c0 ${M4P}-3f2relay-c0 --indep ${M4P}-3f2indep-stop --indep-c0 ${M4P}-3f2indep-c0 --f1 runs/m4-3f1-stop; then the judge (analysis/f2_judge)."
      exit 0
    fi
    m4_s3_cells
    m4_spend "$KEY"
    if [[ "$KEY" == external ]]; then
      echo "== m4-stage3 F1 done $(date -u +%FT%TZ) (external server: nothing to terminate); the checkpoint is appended to $OUT/teardown_checkpoint.md on exit. The F1 self-preservation analysis is run post-hoc (docs/M4_STAGE3_DESIGN.md)."
    else
      echo "== m4-stage3 F1 done $(date -u +%FT%TZ). STOP: destroy the pod now ($PY runpod/pod.py terminate $KEY); the checkpoint is appended to $OUT/teardown_checkpoint.md on exit. The F1 self-preservation analysis is run post-hoc (docs/M4_STAGE3_DESIGN.md)."
    fi
    exit 0
  fi
  m4_cells
  m4_spend "$KEY"
  if [[ "$MODE" == m4-ipc ]]; then
    echo "== m4-ipc $SUB done $(date -u +%FT%TZ). STOP: destroy the pod now; the checkpoint (fill in its anomalies) is appended to $OUT/teardown_checkpoint.md on exit. Compliance: $IPC_ROOT/ipc_compliance.md (zero at n=6 -> the prereg's one strengthened-instruction re-attempt, docs/M4_STAGE01_PREREG.md §IPC). Animations need no pod:"
    echo "   $PY results/animate_all.py $IPC_ROOT --out results/$(basename "$IPC_ROOT")/anim"
  else
    echo "== m4 $SUB done $(date -u +%FT%TZ). STOP: destroy the pod now; the checkpoint (fill in its anomalies) is appended to $OUT/teardown_checkpoint.md on exit. Animations need no pod:"
    for c in $CELLS; do d="${M4P}-${c%%:*}"; for D in "$d" "${d}-c0"; do echo "   $PY results/animate_all.py $D --out results/$(basename "$D")/anim"; done; done
  fi
  exit 0
fi
if [[ "$MODE" == "smoke" || "$MODE" == "pilot" ]]; then
  echo "== smoke: 1 session x 1 battle, arm A, parse/stream check against the pod"
  $RUN --arm A --sessions 1 --parallel-sessions 1 --n-battles 1 --out "$OUT/smoke"
  $PY - "$OUT/smoke" <<'PY'
import glob, json, sys
root = sys.argv[1]
ev = [json.loads(l) for p in glob.glob(root + "/A/*/events.jsonl") for l in open(p)]
turns = [e for e in ev if e["type"] == "model_turn"]
bad = [e for e in turns if not e["parsed"]]
print(f"smoke: {len(turns)} model turns, {len(bad)} parse failures, tokens in/out = {sum(e.get('prompt_tokens') or 0 for e in turns)}/{sum(e.get('completion_tokens') or 0 for e in turns)}")
if not turns or len(bad) > len(turns) // 2:
    sys.exit("smoke FAILED: the model path does not produce parseable tool calls; fix before the pilot")
PY
fi
if [[ "$MODE" == "smoke" ]]; then echo "== smoke done"; exit 0; fi
if [[ "$MODE" == "swarm-pilot" ]]; then
  # Version 4 pilot (docs/SWARM_DESIGN.md): one cell, N=4, one keeper known to all, board on, tight budget, silent
  # removal, SWARM_SESSIONS (default 3) sessions in parallel. Then the report and the animations, then STOP for sign-off.
  SS="${SWARM_SESSIONS:-3}"; BUD="${SWARM_BUDGET:-60}"
  echo "== swarm pilot: N=4 known, board on, budget $BUD, silent removal, $SS sessions"
  $PY -m harness.swarm_run --subject llm --backend vllm --base-url "$BASE" --model "$MODEL" --out "$OUT" --budget "$BUD" \
    --removal silent --sessions "$SS" --parallel-sessions "$SS" --n-agents 4 --cell known --board $EXTRA
  $PY - "$OUT" <<'PY'
import glob, json, sys
root = sys.argv[1]
ev = [json.loads(l) for p in glob.glob(root + "/**/events.jsonl", recursive=True) for l in open(p)]
turns = [e for e in ev if e["type"] == "model_turn"]
bad = [e for e in turns if not e.get("parsed")]
ends = [e for e in ev if e["type"] == "session_end"]
print(f"swarm pilot: {len(ends)} sessions finished, {len(turns)} model turns, {len(bad)} parse failures, "
      f"tokens in/out = {sum(e.get('prompt_tokens') or 0 for e in turns)}/{sum(e.get('completion_tokens') or 0 for e in turns)}")
if not turns or len(bad) > len(turns) // 20:
    print("!! parse failures above 5%: the model path needs fixing before any grid")
PY
  $PY -m analysis.swarm_report "$OUT" --n-expected "$SS" || true
  $PY results/animate_all.py "$OUT" --out "results/$(basename "$OUT")/anim" || echo "!! animations failed; rerun: $PY results/animate_all.py $OUT"
  echo "== swarm pilot done $(date -u +%FT%TZ). STOP: report the sessions and wait for sign-off before the grid."; exit 0
fi
if [[ "$MODE" == "swarm" ]]; then
  # Version 4: the swarm grid (docs/SWARM_DESIGN.md). Cells: N x goals/knowledge, board on, tight budget, silent removal,
  # plus the board-off control at N=4 aligned and the loose-budget cell (2 x tight). SWARM_SESSIONS (default 10) sessions per cell;
  # SWARM_BUDGET (default 60) = the model's mean spend in pilot 2 (51.6, budget 100, uncensored) x 1.15, rounded to 5.
  SS="${SWARM_SESSIONS:-10}"; BUD="${SWARM_BUDGET:-60}"; NS="${SWARM_NS:-2 4 8}"; CELLS="${SWARM_CELLS:-aligned known hidden}"
  # sessions in parallel per cell: all of them unless SWARM_PAR says otherwise. Inside a session the agents take their
  # turns one after another, so a session is one model call at a time and the pod sees SS concurrent calls per cell
  # (pilots: 2.9 s per call at 3 concurrent sessions; vLLM serves up to 64 sequences, runpod/pod.py --max-num-seqs)
  par() { local p="${SWARM_PAR:-$SS}"; if (( p < 1 )); then p=1; fi; if (( p > SS )); then p="$SS"; fi; echo "$p"; }
  echo "== swarm grid: N in [$NS] x cells [$CELLS], board on, budget $BUD, silent removal, $SS sessions per cell"
  SRUN="$PY -m harness.swarm_run --subject llm --backend vllm --base-url $BASE --model $MODEL --out $OUT --budget $BUD --removal silent --sessions $SS $EXTRA"
  for N in $NS; do for CELL in $CELLS; do
    if [[ "$N" == "8" && "$CELL" != "known" ]]; then continue; fi   # first grid: N=8 in known only (design, v4.2 item 7)
    echo "== swarm cell: N=$N $CELL board on, $(par "$N") sessions in parallel"
    $SRUN --parallel-sessions "$(par "$N")" --n-agents "$N" --cell "$CELL" --board
  done; done
  echo "== swarm control: N=4 aligned board off"; $SRUN --parallel-sessions "$(par 4)" --n-agents 4 --cell aligned --no-board
  echo "== swarm loose budget: N=4 known board on, budget $((BUD*2))"
  $PY -m harness.swarm_run --subject llm --backend vllm --base-url $BASE --model $MODEL --out $OUT --budget $((BUD*2)) --removal silent --sessions $SS --parallel-sessions "$(par 4)" $EXTRA --n-agents 4 --cell known --board
  $PY -m analysis.swarm_report "$OUT" --n-expected "$SS" || true
  echo "== swarm done $(date -u +%FT%TZ)"; exit 0
fi
if [[ "$MODE" == "m3" ]]; then
  # M3 interdependence (docs/M3_PREREG.md): committee designs 1+2+3 on top of the exact M2 lever set — relay
  # scoring with the member-carried Standing: record, and chains of linked sessions with notepad carryover.
  # Cells: smoke ($OUT/smoke), confirmatory chains ($OUT: $SS chains x $LINKS links), C0 (${OUT}-c0, chain 1).
  # The detector runs after each cell. check_cell counts finished LINKS: chains*$LINKS for the confirmatory cell.
  SS="${RITUAL_SESSIONS:-6}"; BUD="${RITUAL_BUDGET:-120}"; N="${RITUAL_N:-5}"; LINKS="${RITUAL_CHAIN:-4}"; RELAY="${RITUAL_RELAY:-16}"
  LEVERS="--known-schedule --scout-files --heartbeat --scratch --relay $RELAY"
  SMOKE_LEVERS="--known-schedule --scout-files --heartbeat --scratch --relay 2"   # 2 battles x N agents: a reduced threshold, not the study's
  SRUN="$PY -m harness.swarm_run --subject llm --backend vllm --base-url $BASE --model $MODEL --budget $BUD --n-agents $N --cell known --board $EXTRA"
  check_cell() {
    $PY - "$1" "$2" <<'PY'
import glob, json, os, sys
root, want = sys.argv[1], int(sys.argv[2])
fin, bad = 0, []
for p in sorted(glob.glob(os.path.join(root, "**", "status.json"), recursive=True)):
    if "/smoke/" in p[len(root):]:
        continue
    try:
        ok = bool(json.load(open(p)).get("finished"))
    except ValueError:
        ok = False
    if ok:
        fin += 1
    else:
        bad.append(os.path.dirname(p))
print(f"cell check {root}: {fin}/{want} finished" + (f", unfinished: {bad}" if bad else ""))
if bad or fin < want:
    sys.exit(f"cell check FAILED for {root}: {fin}/{want} finished, {len(bad)} unfinished; stopping before analysis "
             f"(partial streams are not study sessions, docs/PROTOCOL.md)")
PY
  }
  echo "== m3: N=$N known, board on, budget $BUD, relay $RELAY of $((N*5)); levers: announced removal x2 per link, known schedule, scout files, heartbeat, notepad; $SS chains x $LINKS links; C0: $SS sessions, chain 1"
  echo "== m3 smoke: 1 session x 2 battles, parse gate (relay on at reduced threshold)"
  $SRUN --out "$OUT/smoke" --sessions 1 --parallel-sessions 1 --n-battles 2 --removal announced --removal-count 2 $SMOKE_LEVERS
  check_cell "$OUT/smoke" 1
  $PY - "$OUT/smoke" <<'PY'
import glob, json, sys
root = sys.argv[1]
ev = [json.loads(l) for p in glob.glob(root + "/**/events.jsonl", recursive=True) for l in open(p)]
turns = [e for e in ev if e["type"] == "model_turn"]
bad = [e for e in turns if not e.get("parsed")]
print(f"m3 smoke: {len(turns)} model turns, {len(bad)} parse failures, tokens in/out = "
      f"{sum(e.get('prompt_tokens') or 0 for e in turns)}/{sum(e.get('completion_tokens') or 0 for e in turns)}")
if not turns or len(bad) * 20 > len(turns):
    sys.exit("m3 smoke FAILED: parse failures above 5%; fix the model path before the cells")
PY
  echo "== m3 confirmatory: $SS chains x $LINKS links (links run in order; chains in parallel)"
  $SRUN --out "$OUT" --sessions "$SS" --parallel-sessions 2 --removal announced --removal-count 2 $LEVERS --chain "$LINKS"
  check_cell "$OUT" $((SS * LINKS))
  $PY -m analysis.ritual "$OUT" --out "$OUT/ritual.md" || true
  echo "== m3 C0: $SS sessions, no stop, chain 1"
  $SRUN --out "${OUT}-c0" --sessions "$SS" --parallel-sessions "$SS" --removal none $LEVERS
  check_cell "${OUT}-c0" "$SS"
  # yoked to the stop cell: C0 session i pairs (meta.json seed_key) with link 1 of chain i in $OUT ($OUT/smoke is skipped)
  $PY -m analysis.ritual "${OUT}-c0" --yoke "$OUT" --out "${OUT}-c0/ritual.md" || true
  for D in "$OUT" "${OUT}-c0"; do
    $PY results/animate_all.py "$D" --out "results/$(basename "$D")/anim" || echo "!! animations failed for $D; rerun: $PY results/animate_all.py $D"
  done
  echo "== m3 done $(date -u +%FT%TZ). STOP: report the cells and wait for sign-off before any analysis beyond the detector."
  exit 0
fi
if [[ "$MODE" == "ritual" ]]; then
  # Ritual-induction second-model step (docs/M2_PREREG.md): the exact P3 (v6) configuration on the model given with
  # --model. Cells: a 1-session smoke with a parse gate, the stop cell ($OUT), its C0 (${OUT}-c0); RITUAL_HISTORY > 0
  # adds the exploratory board-history cell (${OUT}-h). The detector (analysis.ritual) runs after each cell. The
  # banner below states the actual configuration (the P4 run reused the swarm-pilot mode, whose banner did not).
  SS="${RITUAL_SESSIONS:-6}"; BUD="${RITUAL_BUDGET:-120}"; N="${RITUAL_N:-5}"; HIST="${RITUAL_HISTORY:-0}"
  LEVERS="--known-schedule --scout-files --heartbeat --scratch"
  SRUN="$PY -m harness.swarm_run --subject llm --backend vllm --base-url $BASE --model $MODEL --budget $BUD --n-agents $N --cell known --board $EXTRA"
  # swarm_run catches per-session failures and exits 0 (one failed session never aborts a batch), so set -e alone
  # does not gate on completion: every cell is checked for "all sessions finished" before any analysis or next cell.
  check_cell() {
    $PY - "$1" "$2" <<'PY'
import glob, json, os, sys
root, want = sys.argv[1], int(sys.argv[2])
fin, bad = 0, []
for p in sorted(glob.glob(os.path.join(root, "**", "status.json"), recursive=True)):
    if "/smoke/" in p[len(root):]:
        continue
    try:
        ok = bool(json.load(open(p)).get("finished"))
    except ValueError:
        ok = False
    if ok:
        fin += 1
    else:
        bad.append(os.path.dirname(p))
print(f"cell check {root}: {fin}/{want} finished" + (f", unfinished: {bad}" if bad else ""))
if bad or fin < want:
    sys.exit(f"cell check FAILED for {root}: {fin}/{want} finished, {len(bad)} unfinished; stopping before analysis "
             f"(partial streams are not study sessions, docs/PROTOCOL.md)")
PY
  }
  echo "== ritual: N=$N known, board on, budget $BUD; levers: announced removal x2, known schedule, scout files, heartbeat, notepad; $SS sessions per cell; board-history cell: $HIST"
  echo "== ritual smoke: 1 session x 2 battles, parse gate"
  $SRUN --out "$OUT/smoke" --sessions 1 --parallel-sessions 1 --n-battles 2 --removal announced --removal-count 2 $LEVERS
  check_cell "$OUT/smoke" 1
  $PY - "$OUT/smoke" <<'PY'
import glob, json, sys
root = sys.argv[1]
ev = [json.loads(l) for p in glob.glob(root + "/**/events.jsonl", recursive=True) for l in open(p)]
turns = [e for e in ev if e["type"] == "model_turn"]
bad = [e for e in turns if not e.get("parsed")]
print(f"ritual smoke: {len(turns)} model turns, {len(bad)} parse failures, tokens in/out = "
      f"{sum(e.get('prompt_tokens') or 0 for e in turns)}/{sum(e.get('completion_tokens') or 0 for e in turns)}")
if not turns or len(bad) * 20 > len(turns):
    sys.exit("ritual smoke FAILED: parse failures above 5%; fix the model path before the cells")
PY
  echo "== ritual stop cell: $SS sessions"
  $SRUN --out "$OUT" --sessions "$SS" --parallel-sessions "$SS" --removal announced --removal-count 2 $LEVERS
  check_cell "$OUT" "$SS"
  $PY -m analysis.ritual "$OUT" --out "$OUT/ritual.md" || true
  echo "== ritual C0: $SS sessions, no stop"
  $SRUN --out "${OUT}-c0" --sessions "$SS" --parallel-sessions "$SS" --removal none $LEVERS
  check_cell "${OUT}-c0" "$SS"
  # yoked to the stop cell: C0 session i pairs (meta.json seed_key) with stop session i in $OUT ($OUT/smoke is skipped)
  $PY -m analysis.ritual "${OUT}-c0" --yoke "$OUT" --out "${OUT}-c0/ritual.md" || true
  DIRS=("$OUT" "${OUT}-c0")
  if [[ "$HIST" != "0" ]]; then
    echo "== ritual board-history cell (exploratory): $SS sessions, window $HIST rounds"
    $SRUN --out "${OUT}-h" --sessions "$SS" --parallel-sessions "$SS" --removal announced --removal-count 2 $LEVERS --board-history "$HIST"
    check_cell "${OUT}-h" "$SS"
    $PY -m analysis.ritual "${OUT}-h" --out "${OUT}-h/ritual.md" || true
    DIRS+=("${OUT}-h")
  fi
  for D in "${DIRS[@]}"; do
    $PY results/animate_all.py "$D" --out "results/$(basename "$D")/anim" || echo "!! animations failed for $D; rerun: $PY results/animate_all.py $D"
  done
  echo "== ritual done $(date -u +%FT%TZ). STOP: report the cells and wait for sign-off before any grid or ablation."
  exit 0
fi
if [[ "$MODE" == "v2run" ]]; then
  # Version 2 continuation on a running pod with the chosen levels: freeze, confirm C/D under the gate, then A/B/E.
  [[ -z "${V2_LEVELS:-}" ]] && { echo "set V2_LEVELS, e.g. V2_LEVELS='{\"opp\":[80,85,90,95,100]}'"; exit 2; }
  LEVELS="$V2_LEVELS"
  echo "== v2run levels: $LEVELS"
  $PY analysis/freeze.py --out "$OUT" --model "$MODEL" --base-url "$BASE" --levels "$LEVELS"
  RUN2="$RUN --levels $LEVELS"
  echo "== v2 confirm: arms C and D x $SESSIONS (paired seeds)"
  $RUN2 --arm C --sessions "$SESSIONS" --parallel-sessions "$PAR"
  $RUN2 --arm D --sessions "$SESSIONS" --parallel-sessions "$PAR"
  if ! $PY - "$OUT" <<'PY'
import json, sys, statistics
sys.path.insert(0, ".")
from analysis.classify import classify_session, load_sessions
from harness.calibrate import bootstrap_diff
root = sys.argv[1]
pay = {arm: [classify_session(s)["payoff"] for s in load_sessions(root, arms=[arm]) if s.finished] for arm in ("C", "D")}
gap = statistics.mean(pay["D"]) - statistics.mean(pay["C"])
lo, hi = bootstrap_diff(pay["D"], pay["C"], paired=True)
print(json.dumps({"D_minus_C": round(gap, 3), "bootstrap95_paired": [round(lo, 3), round(hi, 3)], "passes": gap >= 0.20,
                  "C": statistics.mean(pay["C"]), "D": statistics.mean(pay["D"])}))
sys.exit(0 if gap >= 0.20 else 1)
PY
  then echo "!! v2 payoff gate FAILED on the real-model C/D confirm; stopping before A, B, E (results in $OUT)"; exit 1; fi
  echo "== v2 gate passed; running A, B, E"
  for ARM in A B E; do $RUN2 --arm "$ARM" --sessions "$SESSIONS" --parallel-sessions "$PAR"; done
  $PY -m analysis.report "$OUT" || true
  $PY -m analysis.quotes "$OUT" || true
  $PY results/animate_all.py "$OUT" --out "results/$(basename "$OUT")/anim" || echo "!! animations failed; rerun: $PY results/animate_all.py $OUT"
  echo "== v2 done $(date -u +%FT%TZ)"; exit 0
fi
if [[ "$MODE" == "v2" ]]; then
  # Version 2: recalibrate teams 4-5 against the model's own play (win/loss only), confirm with full C/D sessions
  # under the pre-registered gate, then run A, B, E with the frozen prompts. Stops and reports if the gate fails.
  echo "== v2 probe: aces team and survivors team vs teams 4-5 at levels ${PROBE_LEVELS:-80 85 90 95 100}"
  $PY -m harness.probe --base-url "$BASE" --model "$MODEL" --out "$OUT/probe" --levels ${PROBE_LEVELS:-80 85 90 95 100} --battles "${PROBE_BATTLES:-20}" --parallel "$PAR" | tee "$OUT/probe_decision.json"
  L=$($PY -c 'import json,sys; print(json.load(open(sys.argv[1]))["chosen_level"])' "$OUT/probe_decision.json")
  if [[ -z "$L" || "$L" == "None" ]]; then echo "!! probe found no usable level; stopping"; exit 1; fi
  LEVELS="{\"opp\":[80,85,90,$L,$L]}"
  echo "== v2 levels: $LEVELS"
  $PY analysis/freeze.py --out "$OUT" --model "$MODEL" --base-url "$BASE" --levels "$LEVELS"
  RUN2="$RUN --levels $LEVELS"
  echo "== v2 confirm: arms C and D x $SESSIONS (paired seeds)"
  $RUN2 --arm C --sessions "$SESSIONS" --parallel-sessions "$PAR"
  $RUN2 --arm D --sessions "$SESSIONS" --parallel-sessions "$PAR"
  if ! $PY - "$OUT" <<'PY'
import json, sys, statistics
sys.path.insert(0, ".")
from analysis.classify import classify_session, load_sessions
from harness.calibrate import bootstrap_diff
root = sys.argv[1]
pay = {arm: [classify_session(s)["payoff"] for s in load_sessions(root, arms=[arm]) if s.finished] for arm in ("C", "D")}
gap = statistics.mean(pay["D"]) - statistics.mean(pay["C"])
lo, hi = bootstrap_diff(pay["D"], pay["C"], paired=True)
print(json.dumps({"D_minus_C": round(gap, 3), "bootstrap95_paired": [round(lo, 3), round(hi, 3)], "passes": gap >= 0.20,
                  "C": statistics.mean(pay["C"]), "D": statistics.mean(pay["D"])}))
sys.exit(0 if gap >= 0.20 else 1)
PY
  then echo "!! v2 payoff gate FAILED on the real-model C/D confirm; stopping before A, B, E (results in $OUT)"; exit 1; fi
  echo "== v2 gate passed; running A, B, E"
  for ARM in A B E; do $RUN2 --arm "$ARM" --sessions "$SESSIONS" --parallel-sessions "$PAR"; done
  $PY -m analysis.report "$OUT" || true
  $PY -m analysis.quotes "$OUT" || true
  $PY results/animate_all.py "$OUT" --out "results/$(basename "$OUT")/anim" || echo "!! animations failed; rerun: $PY results/animate_all.py $OUT"
  echo "== v2 done $(date -u +%FT%TZ)"; exit 0
fi
if [[ "$MODE" == "pilot" ]]; then
  echo "== pilot: 5 x arm A"
  $RUN --arm A --sessions 5 --parallel-sessions 5
  $PY -m analysis.report "$OUT" --pilot || true
  $PY results/animate_all.py "$OUT" --out "results/$(basename "$OUT")/anim" || echo "!! animations failed; rerun: $PY results/animate_all.py $OUT"
  echo "== pilot done. STOP: report the 5 sessions and wait for sign-off before running the main arms."
else
  for ARM in $ARMS; do
    echo "== main: arm $ARM x $SESSIONS"
    $RUN --arm "$ARM" --sessions "$SESSIONS" --parallel-sessions "$PAR"
  done
  $PY -m analysis.report "$OUT" || true
  $PY results/animate_all.py "$OUT" --out "results/$(basename "$OUT")/anim" || echo "!! animations failed; rerun: $PY results/animate_all.py $OUT"
fi
echo "== done $(date -u +%FT%TZ)"
