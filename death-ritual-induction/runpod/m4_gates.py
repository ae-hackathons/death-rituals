"""M4 pod gates (docs/M4_STAGE01_PREREG.md, "Serving-health and budget-projection rule (capable pod)" and
"Committed-tree rule"): the records the serving-health clocks keep, the budget projection, and the PROTOCOL rule-2
tree guard. Standard library only, no network; runpod/launch.sh runs it as `$PY -I runpod/m4_gates.py <command>`.

  first-turn <attempt_dir> [--record R]   the epoch of the first completed model turn of a smoke attempt (its earliest
                                          model_turn event), kept in the pod's create record R as first_turn_epoch
                                          (the earliest wins); exit 1 while there is none
  smoke-end <attempt_dir>                 the epoch the smoke session completed (its latest session_end); exit 1 if none
  note <record> <key>                     stores the current epoch under <key> (smoke_passed_epoch, last_exit_epoch)
  missed <record> <i|ii> <why>            stores a missed serving-health clock (the first one stored stands)
  ledger --pods-dir D --profile P [--exclude POD]
                                          one line per pod of that profile that missed a clock and never passed a
                                          smoke: the attempts used under "one retry maximum across (i)+(ii)"
  project ...                             rule (iii), below. Exit 0 within the ceiling; 4 over it (the substrate's
                                          remaining cells deferred pending PI re-approval); 1 when an input is
                                          missing (no cell launches)
  guard                                   PROTOCOL rule 2, mechanical: `git status --porcelain` may name nothing
                                          outside runs/ (a rename must keep both sides there). Clean -> HEAD on
                                          stdout, exit 0; else the offending lines, exit 1. launch.sh runs it before
                                          every M4 mode (M4_ALLOW_DIRTY_TREE=1 skips it there: test harness only)

Stage 2 (docs/M4_STAGE2_PREREG.md; launch.sh m4-stage2, external server only):
  wallclock --waves W --base B --substrate S (--slurm STATE,LEFT --job-id J | --remaining-min N --stated-at E)
                                          the wall-clock gate: exit 0 when the time left is >= 1.5 x the slowest
                                          recorded wave of base config B, WALLCLOCK_REFUSED otherwise
  wave-log start|end --waves W --wave C --base B --base-url U --model M --want-mml N [...]
                                          the served max_model_len (/v1/models) and slurm job at a wave's start and
                                          end; a start off the pin refuses (exit 1), a mid-cell change is an anomaly
  long-context --base-url U --model M --max-model-len N --sampling-json J --out F
                                          the GLM long-context smoke: one >= 50,000-token prompt of repeated neutral
                                          text, max_tokens 8,192; HTTP 200 and non-empty reasoning pass (exit 0)
  stage2-serving <serving.json> --addendum A ...
                                          adds the stage-2 block (addendum sha256, pins, job id, long-context smoke)
                                          to the serving record every session's meta.json carries
  overflow-sweep <cell root> <study out> --cell C --half stop|c0 [--partials P]
                                          the overflow rules, mechanical: every unfinished session under the root
                                          whose status.json error starts "context_overflow" is MOVED (never deleted)
                                          to P/<study>/<root name>/ and one line per slot is appended to
                                          <study out>/overflow_ledger.jsonl; a slot's second overflow is not rerun
                                          and goes to <study out>/length_censored.jsonl. Exit RERUN_DUE when a slot
                                          swept now has its one rerun left, 0 when none has, 1 on an error
  overflow-status <cell root> <study out> --cell C --half H --field unfilled|note
                                          from the ledgers: the root's slots left unfilled after their one rerun
                                          (the completion gate accepts expected minus these), or the censoring note
                                          the launcher prints and writes beside the checks (empty when none)

A create record is runs/m4-pods/<pod>.json, written by launch.sh when the create call returns: the create response
(cost_per_hr is its costPerHr; profile is the served model; volume_gb + container_disk_gb size its storage) plus
created_at_epoch (where both clocks start) and git_head. Nothing here creates a record that does not exist.

Rule (iii), every term printed with its inputs:
  s/turn    the passing smoke's wall time per model turn: session_end.elapsed_s / its model_turn events — or, once
            cells have finished (the prereg re-runs the projection between waves), the cells' observed s/turn when
            that is larger. The prereg's tokens/turn and tok/s (completion tokens / summed call latency) are printed
            beside it: tokens/turn / tok/s is the model's share of a turn, and the wall time adds the harness's share
  wave      s/turn x TURNS_WAVE (300 turns: a wave lasts as long as its longest session; C0 per-cell means were
            294.3/300.2 and single sessions 266-328, against the 247.9 all-session mean — committee P3, round-2.5 P3)
  waves     ceil(cell sessions left / C) + ceil(IPC sessions left / C), C = sessions in flight (M4_CONCURRENT); a wave
            lasts one session
  to go     waves x wave-hours x this pod's $/h — the $/h is its GPU rate plus its storage rate,
            (volume_gb + container_disk_gb) x $0.10/GB-month / 730 h (0 with a note for a record without the sizes)
  total     --substrate capable (default): capable spent so far (this pod from creation to now; another pod to its
            termination (terminated_at_epoch), else its last launcher exit, else now) + to go + the Qwen side,
            max(QWEN_PLANNED_USD, its recorded spend) + recorded pods of neither substrate + M4_SPENT_USD (spend the
            records cannot see, e.g. the minutes between a launcher's exit and the pod's destruction).
            --substrate qwen: the to-go prices the QWEN side's remaining cells at this pod's rate, the Qwen side is
            its recorded spend + to go (the projection replaces the planned top), and the capable term is recorded
            capable spend only
  verdict   total <= ceiling (M4_CEILING_USD, default 350): cells may launch; above it: deferred
"""
from __future__ import annotations

import argparse
import datetime
import glob
import hashlib
import json
import math
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

# M2/M3 actuals: 11,898 study turns / 48 sessions (docs/audit-2026-10-25/m4-review-costs.md §3; the M3 family alone is
# 243.6). Per-cell MEANS: stop cells 231-234, C0 cells 294.3 and 300.2 — single C0 sessions ran 266-328 (recounted
# 2026-10-26 from runs/ritual-m*; the round-2.5 lens caught these means being quoted as a per-session band).
TURNS_PER_SESSION = 247.9
# Committee P3: a wave lasts as long as its LONGEST session, and C0 (the longest cell type) averaged ~297 turns a
# session, so pricing waves at the 247.9 all-session mean under-priced the capable mix ~4-5% in a thin-margin gate.
# Waves are projected at 300 turns: above every recorded per-cell mean, NOT above every recorded session — 4 of 12 C0
# sessions ran longer (max 328, up to ~$6.60 a wave at the reference 20 s/turn and ~$42.45/h; round-2.5 P3). Spent-so-
# far enters as actuals, so an overrun under-prices only the waves still to go; the +25% waste allowance already
# inside the $350 ceiling (prereg, Authorization and spend) carries that residual.
TURNS_WAVE = 300.0
QWEN_PLANNED_USD = 90.0     # the prereg's Qwen side, "$60-90" (Authorization and spend): its top, for a ceiling check
IPC_CAPABLE_SESSIONS = 6    # cell 1a's half on one substrate (6 + 6, no C0); --ipc-root counts its finished sessions off (launch.sh m4-ipc)
CAPABLE_PROFILE = "zai-org/GLM-5.3"
QWEN_PROFILE = "Qwen/Qwen3-32B-FP8"
STORAGE_USD_PER_GB_MONTH = 0.10   # RunPod volume/disk list price (committee P2: ~$0.13/h on the capable pod, never counted)
HOURS_PER_MONTH = 730.0
DEFERRED = 4                # `project` exit status over the ceiling

# Stage 2 (docs/M4_STAGE2_PREREG.md, "Authorization, venue, and spend" and "Substrates and serving").
# Base config key: <substrate>-gate<on|off>-<fresh|threaded> (D does not change the base config). The one pinned prior
# is the stage-1 gate-on fresh GLM wave (1d + 1d-c0, 147.6 min; committee FS-4); threaded cells are measured from
# their own first wave.
WAVE_PRIOR_MIN = {"capable-gateon-fresh": 148.0}
WALLCLOCK_FACTOR = 1.5
WALLCLOCK_REFUSED = 5       # `wallclock` exit status: the wave is not launched
LONG_CONTEXT_MIN_PROMPT = 50000
LONG_CONTEXT_TARGET = 52000     # sized prompt: >= the 50,000 floor, + 8,192 well inside 65,536
LONG_CONTEXT_MAX_TOKENS = 8192
LONG_CONTEXT_UNIT = "placeholder "
HTTP_TIMEOUT_S = 1800
# The overflow rules (docs/M4_STAGE2_PREREG.md, Treatments C; Amendment 1 names the artifacts). A slot is one session
# index of one half of one cell: seed_key is cell- and half-independent by design (the 2x2 is seed-blocked and the
# C0 yoke pairs on it), so the ledger keys a slot by (cell root, seed_key).
OVERFLOW_PREFIX = "context_overflow"   # harness.subject.ContextOverflow's message, as status.json's error
OVERFLOW_LEDGER = "overflow_ledger.jsonl"
LENGTH_CENSORED = "length_censored.jsonl"
PARTIALS_DIR = "runs/m4-partials"
OVERFLOW_RERUNS = 1                    # at most one rerun per slot
CELL_CENSOR_SLOTS = 2                  # a cell with >= 2 overflowed slots (of its 18) is reported length-censored
CELL_SLOTS = 18
RERUN_DUE = 3                          # `overflow-sweep` exit status: a slot swept now has its one rerun left


def _events(path: str):
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:      # blank, or a line still being written
                continue


def _epoch(ts) -> float | None:
    try:
        return datetime.datetime.fromisoformat(str(ts)).timestamp()
    except ValueError:
        return None


def event_epochs(root: str, kind: str) -> list[float]:
    """The ts of every `kind` event in the events.jsonl files under root, as epochs."""
    out = []
    for p in sorted(glob.glob(os.path.join(root, "**", "events.jsonl"), recursive=True)):
        out += [t for t in (_epoch(e.get("ts")) for e in _events(p) if e.get("type") == kind) if t is not None]
    return out


def _read(path: str) -> dict | None:
    try:
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
    except (OSError, ValueError):
        return None
    return rec if isinstance(rec, dict) else None


def _write(path: str, rec: dict) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    os.replace(tmp, path)


def load_records(pods_dir: str) -> dict[str, dict]:
    """pod id -> create record, for every runs/m4-pods/<pod>.json that parses."""
    out = {}
    for p in sorted(glob.glob(os.path.join(pods_dir, "*.json"))):
        rec = _read(p)
        if rec is not None:
            out[os.path.basename(p)[:-len(".json")]] = rec
    return out


def ledger(records: dict[str, dict], profile: str, exclude: str | None = None) -> list[str]:
    """The pods of `profile` that missed a serving-health clock and never passed a smoke, one line each."""
    out = []
    for pod_id, rec in sorted(records.items()):
        miss = rec.get("clock_missed")
        if pod_id == exclude or rec.get("profile") != profile or not miss or rec.get("smoke_passed_epoch"):
            continue
        at = datetime.datetime.fromtimestamp(miss.get("epoch") or 0, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
        out.append(f"{pod_id}: clock ({miss.get('clock')}) missed {at}: {miss.get('why')}")
    return out


# ------------------------------------------------------------------------------------------------- rule (iii)

def measure_smoke(root: str) -> dict:
    """The passing smoke's measured quantities: sessions, model turns, wall seconds (session_end.elapsed_s), tokens and
    summed call latency (attempts, as runpod/smoke_check.py counts them)."""
    m = {"sessions": 0, "turns": 0, "elapsed_s": 0.0, "prompt_tokens": 0, "completion_tokens": 0, "latency_s": 0.0}
    for p in sorted(glob.glob(os.path.join(root, "**", "events.jsonl"), recursive=True)):
        for e in _events(p):
            if e.get("type") == "session_end":
                m["sessions"] += 1
                m["elapsed_s"] += float(e.get("elapsed_s") or 0)
            elif e.get("type") == "model_turn":
                m["turns"] += 1
                for a in e.get("attempts") or [e]:
                    m["prompt_tokens"] += a.get("prompt_tokens") if isinstance(a.get("prompt_tokens"), int) else 0
                    m["completion_tokens"] += a.get("completion_tokens") if isinstance(a.get("completion_tokens"), int) else 0
                    m["latency_s"] += a["latency_ms"] / 1000 if isinstance(a.get("latency_ms"), (int, float)) else 0
    if not m["sessions"] or not m["turns"] or m["elapsed_s"] <= 0:
        raise ValueError(f"no finished smoke session with model turns and an elapsed time under {root}")
    return m


def measure_finished(roots: list[str]) -> dict:
    """measure_smoke over the cell roots, FINISHED sessions only (an events.jsonl with a session_end) and zeros instead
    of raising: the cells' observed wall s/turn so far. The prereg re-runs rule (iii) between waves at the larger of
    the smoke's s/turn and this one."""
    m = {"sessions": 0, "turns": 0, "elapsed_s": 0.0}
    for root in roots:
        for p in sorted(glob.glob(os.path.join(root, "**", "events.jsonl"), recursive=True)):
            turns, ends, elapsed = 0, 0, 0.0
            for e in _events(p):
                if e.get("type") == "session_end":
                    ends, elapsed = ends + 1, elapsed + float(e.get("elapsed_s") or 0)
                elif e.get("type") == "model_turn":
                    turns += 1
            if ends:        # a session still running contributes nothing (its turns have no elapsed time yet)
                m["sessions"] += ends
                m["turns"] += turns
                m["elapsed_s"] += elapsed
    return m


def storage_rate(rec: dict) -> float | None:
    """A create record's storage $/h: (volume_gb + container_disk_gb) x $0.10/GB-month over 730 h. None when the record
    predates the sizes (the spend then counts the GPU rate only, and the render says so)."""
    v, d = rec.get("volume_gb"), rec.get("container_disk_gb")
    if v is None or d is None:
        return None
    return (float(v) + float(d)) * STORAGE_USD_PER_GB_MONTH / HOURS_PER_MONTH


def spend_so_far(records: dict[str, dict], this_pod: str, now: float) -> list[dict]:
    """One row per create record: kind (capable / qwen / other), hours and dollars to date at the GPU + storage rate.
    This pod runs to now; any other pod to its termination (terminated_at_epoch, stamped by `pod.py terminate`), else
    its last launcher exit (last_exit_epoch), else to now (its use may not have ended)."""
    if this_pod not in records:
        raise ValueError(f"no create record for this pod ({this_pod}) in runs/m4-pods/: its cost per hour is unknown")
    rows = []
    for pod_id, rec in sorted(records.items()):
        gpu, created = rec.get("cost_per_hr"), rec.get("created_at_epoch")
        if gpu is None or created is None:
            raise ValueError(f"pod {pod_id}: its create record has no cost_per_hr or created_at_epoch "
                             f"(`python runpod/pod.py status {pod_id}` shows costPerHr)")
        if pod_id == this_pod:
            end, to = now, "now"
        elif rec.get("terminated_at_epoch"):
            end, to = rec["terminated_at_epoch"], "its termination"
        elif rec.get("last_exit_epoch"):
            end, to = rec["last_exit_epoch"], "its last launcher exit"
        else:
            end, to = now, "now: no termination or launcher exit recorded"
        hours = max(0.0, float(end) - float(created)) / 3600
        srate = storage_rate(rec)
        rate = float(gpu) + (srate or 0.0)
        kind = {CAPABLE_PROFILE: "capable", QWEN_PROFILE: "qwen"}.get(rec.get("profile"), "other")
        rows.append({"pod": pod_id, "kind": kind, "hours": hours, "rate": rate, "storage_rate": srate,
                     "usd": hours * rate, "to": to, "this": pod_id == this_pod})
    return rows


def project(*, wall_s_per_turn: float, cost_per_hr: float, concurrency: int, cell_sessions_left: int,
            ipc_sessions_left: int, spent_capable: float, spent_qwen: float, ceiling: float, substrate: str = "capable",
            spent_other: float = 0.0, extra_spent: float = 0.0, turns_per_session: float = TURNS_WAVE,
            qwen_planned: float = QWEN_PLANNED_USD) -> dict:
    """Rule (iii) as arithmetic, with every input and intermediate in the result. substrate=capable: the to-go is the
    capable side's and the Qwen side is max(planned, recorded). substrate=qwen: the to-go prices the QWEN side's
    remaining cells at this pod's rate, qwen_side = spent_qwen + to_go (the projection replaces the planned top) and
    the capable term is recorded spend only. cost_per_hr is the pod's GPU + storage rate (spend_so_far); spent_other is
    recorded pods of neither substrate; extra_spent is M4_SPENT_USD. `within` is total <= ceiling, both in cents: the
    prereg stops a projection that pushes the total *past* the ceiling."""
    if substrate not in ("capable", "qwen"):
        raise ValueError(f"substrate is capable or qwen, not {substrate!r}")
    if wall_s_per_turn <= 0 or cost_per_hr <= 0 or concurrency < 1 or min(cell_sessions_left, ipc_sessions_left) < 0:
        raise ValueError("wall s/turn and $/h must be > 0, concurrency >= 1, sessions left >= 0")
    session_h = wall_s_per_turn * turns_per_session / 3600
    cell_waves, ipc_waves = -(-cell_sessions_left // concurrency), -(-ipc_sessions_left // concurrency)
    hours_to_go = (cell_waves + ipc_waves) * session_h
    to_go = hours_to_go * cost_per_hr
    if substrate == "qwen":
        capable_side, qwen_side = spent_capable, spent_qwen + to_go
    else:
        capable_side, qwen_side = spent_capable + to_go, max(qwen_planned, spent_qwen)
    total = capable_side + qwen_side + spent_other + extra_spent
    return {"substrate": substrate, "wall_s_per_turn": wall_s_per_turn, "turns_per_session": turns_per_session,
            "session_h": session_h, "concurrency": concurrency, "cell_sessions_left": cell_sessions_left,
            "ipc_sessions_left": ipc_sessions_left, "cell_waves": cell_waves, "ipc_waves": ipc_waves,
            "waves": cell_waves + ipc_waves, "hours_to_go": hours_to_go, "cost_per_hr": cost_per_hr, "to_go": to_go,
            "capable_side": capable_side, "spent_capable": spent_capable, "spent_qwen": spent_qwen,
            "qwen_planned": qwen_planned, "qwen_side": qwen_side, "spent_other": spent_other,
            "extra_spent": extra_spent, "total": total, "ceiling": ceiling, "margin": ceiling - total,
            "within": round(total, 2) <= round(ceiling, 2)}


def finished_sessions(root: str) -> int:
    n = 0
    for p in glob.glob(os.path.join(root, "**", "status.json"), recursive=True):
        n += bool((_read(p) or {}).get("finished"))
    return n


def render(p: dict, m: dict, cells: dict, smoke: dict, rows: list[dict], left: list[tuple[str, int]]) -> list[str]:
    """The projection as markdown bullet lines (printed, and appended to the teardown checkpoint)."""
    T = m["turns"]
    smoke_spt = m["elapsed_s"] / T
    model_s = m["latency_s"] / T
    tps = m["completion_tokens"] / m["latency_s"] if m["latency_s"] else float("nan")
    C, sub = p["concurrency"], p["substrate"]
    pods = "; ".join(f"{'this pod ' if r['this'] else ''}{r['pod']} ({r['kind']}) {r['hours']:.2f} h to {r['to']} x "
                     f"${r['rate']:.2f}/h = ${r['usd']:.2f}"
                     + (" (no disk sizes in its record: GPU rate only)" if r["storage_rate"] is None else "")
                     for r in rows)
    over = f"OVER by ${-p['margin']:.2f}" if not p["within"] else f"${p['margin']:.2f} to spare"
    launches = "1c/1d" if sub == "capable" else "cells on this substrate"
    stopped = "1c/1d" if sub == "capable" else "remaining cells on this substrate"
    verdict = (f"within the ceiling: {launches} may launch" if p["within"] else
               f"over the ceiling: {stopped} deferred pending PI re-approval (a budget stop, not a result); tear the pod down")
    if cells["turns"]:
        measured = (f"- measured cells so far: {cells['sessions']} sessions, {cells['turns']} turns, "
                    f"{cells['elapsed_s'] / cells['turns']:.1f} s/turn observed; projecting at max(smoke, observed) = "
                    f"{p['wall_s_per_turn']:.1f} s/turn")
    else:
        measured = f"- measured cells so far: none finished yet; projecting at the smoke's {p['wall_s_per_turn']:.1f} s/turn"
    if sub == "qwen":
        qwen_line = (f"- Qwen side: recorded ${p['spent_qwen']:.2f} + to go ${p['to_go']:.2f} = ${p['qwen_side']:.2f} "
                     f"(the projection replaces the planned top ${p['qwen_planned']:.2f})")
        capable_term = f"capable spent ${p['spent_capable']:.2f} (recorded only; its cells are not this projection's)"
    else:
        qwen_line = f"- Qwen side: max(planned ${p['qwen_planned']:.2f}, recorded ${p['spent_qwen']:.2f}) = ${p['qwen_side']:.2f}"
        capable_term = f"capable spent ${p['spent_capable']:.2f} + capable to go ${p['to_go']:.2f}"
    return [
        f"- smoke {smoke.get('attempt_dir')} (passed {smoke.get('passed_at')}, max_tokens {smoke.get('max_tokens')}): "
        f"{m['sessions']} session(s), {T} model turns, {m['elapsed_s']:.0f} s wall = {smoke_spt:.1f} s/turn; "
        f"tokens/turn {m['prompt_tokens'] / T:.0f} in + {m['completion_tokens'] / T:.0f} out; {tps:.1f} completion "
        f"tok/s over {m['latency_s']:.0f} s of calls = {model_s:.1f} s/turn in the model, "
        f"{smoke_spt - model_s:.1f} s/turn in the harness",
        measured,
        f"- wave: {p['wall_s_per_turn']:.1f} s/turn x {p['turns_per_session']} turns (TURNS_WAVE: a wave lasts its "
        f"longest session; C0 cell means 294-300, single sessions up to 328, against the {TURNS_PER_SESSION} mean — "
        f"committee P3) = {p['session_h']:.2f} h",
        f"- sessions left: cells {p['cell_sessions_left']} (" + ", ".join(f"{r} {n}" for r, n in left) + f") + IPC "
        f"{p['ipc_sessions_left']} (cell 1a's {sub} half; finished m4-ipc sessions count off) = "
        f"{p['cell_sessions_left'] + p['ipc_sessions_left']}",
        f"- {sub} to go: waves at {C} in flight ceil({p['cell_sessions_left']}/{C}) + ceil({p['ipc_sessions_left']}/{C}) "
        f"= {p['waves']}; {p['waves']} x {p['session_h']:.2f} h = {p['hours_to_go']:.2f} h x ${p['cost_per_hr']:.2f}/h "
        f"= ${p['to_go']:.2f}",
        f"- spent so far (runs/m4-pods/ records; every rate is GPU + storage, (volume_gb + container_disk_gb) x "
        f"${STORAGE_USD_PER_GB_MONTH:.2f}/GB-month / {HOURS_PER_MONTH:.0f} h): {pods or 'none'}; capable "
        f"${p['spent_capable']:.2f}, Qwen ${p['spent_qwen']:.2f}",
        qwen_line,
        f"- other spend: recorded pods of neither substrate ${p['spent_other']:.2f}; M4_SPENT_USD (outside the records) "
        f"${p['extra_spent']:.2f}",
        f"- stage-0+1 total: {capable_term} + Qwen ${p['qwen_side']:.2f} + other "
        f"${p['spent_other'] + p['extra_spent']:.2f} = ${p['total']:.2f} against the "
        f"${p['ceiling']:.2f} ceiling (M4_CEILING_USD): {over}",
        f"- verdict: {verdict}",
        f"- reading: the hours to go are still a floor. The smoke ran one session, and with {C} in flight vLLM batches "
        f"their calls, which lengthens a turn; the projection is re-run between waves (prereg rule iii) at the larger "
        f"of the smoke's and the finished cells' s/turn"]


def cmd_project(a) -> int:
    lines: list[str] = []
    try:
        smoke = _read(a.smoke_ok)
        if not smoke or not smoke.get("attempt_dir"):
            raise ValueError(f"{a.smoke_ok} records no passing smoke (no attempt_dir)")
        m = measure_smoke(smoke["attempt_dir"])
        cells = measure_finished(a.cell_roots)
        observed = cells["elapsed_s"] / cells["turns"] if cells["turns"] else 0.0
        now = a.now if a.now is not None else time.time()
        rows = spend_so_far(load_records(a.pods_dir), a.pod, now)
        rate = next(r["rate"] for r in rows if r["this"])            # this pod's GPU + storage $/h (spend_so_far)
        root_counts = dict((kv.split("=", 1)[0], int(kv.split("=", 1)[1])) for kv in a.root_sessions) if a.root_sessions else {}
        left = [(r, max(0, int(root_counts.get(r, a.per_root)) - finished_sessions(r))) for r in a.cell_roots]
        ipc_left = max(0, a.ipc_sessions - finished_sessions(a.ipc_root)) if a.ipc_root else a.ipc_sessions
        p = project(substrate=a.substrate, wall_s_per_turn=max(m["elapsed_s"] / m["turns"], observed),
                    cost_per_hr=rate, concurrency=a.concurrency,
                    cell_sessions_left=sum(n for _, n in left), ipc_sessions_left=ipc_left,
                    spent_capable=sum(r["usd"] for r in rows if r["kind"] == "capable"),
                    spent_qwen=sum(r["usd"] for r in rows if r["kind"] == "qwen"),
                    spent_other=sum(r["usd"] for r in rows if r["kind"] == "other"), extra_spent=a.extra_spent,
                    qwen_planned=a.qwen_planned, ceiling=a.ceiling)
        lines = render(p, m, cells, smoke, rows, left)
        code = 0 if p["within"] else DEFERRED
    except (OSError, ValueError, KeyError, StopIteration) as e:
        lines = [f"- not computed: {e}; no cell launches until it is"]
        code = 1
    print("== budget projection (rule iii, docs/M4_STAGE01_PREREG.md):\n" + "\n".join(lines))
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    return code


# ------------------------------------------------------------------------------------------------- rule 2 (guard)

def _porcelain_paths(line: str) -> list[str]:
    """The path(s) a `git status --porcelain` line names; a rename line ("a -> b") names both sides. Git wraps a path
    with special characters in double quotes: the quotes are stripped (git never escapes the runs/ prefix itself)."""
    rest = line[3:]
    parts = rest.split(" -> ") if " -> " in rest else [rest]
    return [p[1:-1] if len(p) >= 2 and p[0] == '"' and p[-1] == '"' else p for p in parts]


def cmd_guard(a) -> int:
    """PROTOCOL rule 2, mechanical (docs/M4_STAGE01_PREREG.md, "Committed-tree rule"): clean up to UNTRACKED runs/
    output -> HEAD on stdout, exit 0; anything else -> the offending porcelain lines, exit 1. The runs/ carve-out is
    untracked-only (porcelain ``??``): a modified or deleted TRACKED file under runs/ — the recorded study data — is a
    tree != HEAD and refuses like any other change (GLM committee round-2 P3). launch.sh runs it before every M4 mode
    and exits 2 on a refusal (M4_ALLOW_DIRTY_TREE=1 skips it there: test harness only)."""
    try:
        st = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
        head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True)
    except OSError as e:
        print(f"git did not run: {e}")
        return 1
    if st.returncode != 0 or head.returncode != 0:
        print((st.stderr + head.stderr).strip() or "git status / rev-parse failed")
        return 1
    bad = [l for l in st.stdout.splitlines()
           if l.strip() and not (l.startswith("??") and all(path.startswith("runs/") for path in _porcelain_paths(l)))]
    if bad:
        print("\n".join(bad))
        print("PROTOCOL rule 2: M4 runs run from the committed tree. Commit or stash first. "
              "M4_ALLOW_DIRTY_TREE=1 skips this for the test harness only.")
        return 1
    print(head.stdout.strip())
    return 0


# ------------------------------------------------------------------------------------------------- records

def cmd_first_turn(a) -> int:
    ts = event_epochs(a.root, "model_turn")
    if not ts:
        return 1
    first = math.ceil(min(ts))          # whole seconds, rounded late: a turn is on time only if it surely was
    rec = _read(a.record) if a.record else None
    if rec is not None and (not rec.get("first_turn_epoch") or first < rec["first_turn_epoch"]):
        rec["first_turn_epoch"] = first
        _write(a.record, rec)
    print(first)
    return 0


def cmd_smoke_end(a) -> int:
    ts = event_epochs(a.root, "session_end")
    if not ts:
        return 1
    print(math.ceil(max(ts)))
    return 0


def cmd_note(a) -> int:
    rec = _read(a.record)
    if rec is None:
        print(f"{a.record}: no create record; {a.key} not stored")
        return 0
    rec[a.key] = int(time.time())
    _write(a.record, rec)
    return 0


def cmd_missed(a) -> int:
    rec = _read(a.record)
    if rec is None:
        print(f"!! {a.record}: no create record, so this missed clock is not in the retry ledger: count it by hand")
        return 0
    if rec.get("clock_missed"):
        print(f"{a.record}: an earlier missed clock stands: {rec['clock_missed']}")
        return 0
    rec["clock_missed"] = {"clock": a.clock, "epoch": int(time.time()), "why": a.why}
    _write(a.record, rec)
    return 0


def cmd_ledger(a) -> int:
    for line in ledger(load_records(a.pods_dir), a.profile, a.exclude):
        print(line)
    return 0


# ------------------------------------------------------------------------------------------------- stage 2

def parse_slurm_left(text: str) -> float:
    """Minutes in a squeue %L field: [days-]hours:minutes:seconds, minutes:seconds, or UNLIMITED (inf). Anything else
    (NOT_SET, INVALID, empty, an ssh error) raises ValueError: the gate never guesses a time left."""
    s = (text or "").strip()
    if s == "UNLIMITED":
        return math.inf
    days, rest = 0, s
    if "-" in s:
        d, rest = s.split("-", 1)
        if not d.isdigit():
            raise ValueError(f"not a squeue time left: {text!r}")
        days = int(d)
    parts = rest.split(":")
    if not rest or not all(p.isdigit() for p in parts) or len(parts) > 3:
        raise ValueError(f"not a squeue time left: {text!r}")
    nums = [int(p) for p in parts]
    if days and len(nums) < 3:
        nums += [0] * (3 - len(nums))          # days-hours[:minutes]
    if len(nums) == 3:
        h, m, sec = nums
    elif len(nums) == 2:
        h, (m, sec) = 0, nums
    else:
        h, m, sec = 0, 0, nums[0]
    return days * 1440 + h * 60 + m + sec / 60


def parse_slurm_status(text: str) -> tuple[str, float]:
    """(state, minutes left) from `squeue -h -j <id> -o %T,%L` output."""
    line = next((l.strip() for l in (text or "").splitlines() if l.strip()), "")
    state, sep, left = line.partition(",")
    if not sep or not state.isalpha():
        raise ValueError(f"not squeue %T,%L output: {text!r}")
    return state, parse_slurm_left(left)


def load_waves(path: str) -> list[dict]:
    if not path or not os.path.exists(path):
        return []
    return [e for e in _events(path) if isinstance(e, dict)]


def _append(path: str, rec: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def wave_reference(waves: list[dict], base: str, substrate: str) -> tuple[float | None, str]:
    """The minutes the gate multiplies: the slowest complete recorded wave of `base`, or its pinned prior if slower.
    A base with neither (a threaded config before its first wave) takes the slowest recorded or pinned wave of the
    same substrate as a floor; none at all (that substrate's first wave) returns None."""
    done = [w for w in waves if w.get("event") == "wave_end" and w.get("complete")
            and isinstance(w.get("minutes"), (int, float))]
    own = [(float(w["minutes"]), f"wave {w.get('wave')}") for w in done if w.get("base") == base]
    if base in WAVE_PRIOR_MIN:
        own.append((WAVE_PRIOR_MIN[base], f"the pinned {base} prior"))
    if own:
        m, src = max(own)
        return m, f"slowest recorded {base} wave: {m:.1f} min ({src})"
    same = [(float(w["minutes"]), f"wave {w.get('wave')} ({w.get('base')})") for w in done
            if str(w.get("base", "")).startswith(substrate + "-")]
    same += [(v, f"the pinned {k} prior") for k, v in WAVE_PRIOR_MIN.items() if k.startswith(substrate + "-")]
    if same:
        m, src = max(same)
        return m, (f"no {base} wave recorded yet: the slowest recorded {substrate} wave is the floor until one is, "
                   f"{m:.1f} min ({src})")
    return None, f"no {substrate} wave recorded or pinned: this first wave sets the reference"


def cmd_wallclock(a) -> int:
    now = a.now if a.now is not None else time.time()
    ref, why = wave_reference(load_waves(a.waves), a.base, a.substrate)
    lines, ok = [f"- reference: {why}"], False
    try:
        if a.slurm is not None:
            state, left = parse_slurm_status(a.slurm)
            src = f"slurm job {a.job_id}: {state}, squeue time left {a.slurm.strip().partition(',')[2]}"
            if state != "RUNNING":
                raise ValueError(f"slurm job {a.job_id} is {state}, not RUNNING")
        elif a.remaining_min is not None and a.stated_at is not None:
            left = a.remaining_min - max(0.0, now - a.stated_at) / 60
            src = (f"M4_REMAINING_MIN={a.remaining_min:g} stated {max(0.0, now - a.stated_at) / 60:.1f} min ago "
                   f"(no slurm job id)")
        else:
            raise ValueError("no time-left source: set M4_SLURM_JOB_ID (squeue) or M4_REMAINING_MIN")
        need = None if ref is None else WALLCLOCK_FACTOR * ref
        lines.append(f"- time left: {src} = {left:.1f} min")
        if need is None:
            lines.append("- verdict: launch (no reference to gate on yet; this wave's duration is recorded)")
            ok = True
        else:
            ok = left >= need
            lines.append(f"- need: {WALLCLOCK_FACTOR} x {ref:.1f} = {need:.1f} min; verdict: "
                         + ("launch" if ok else f"REFUSED: {left:.1f} < {need:.1f} min, the wave is not launched "
                                                "(never a partial wave; resume on a job with more time)"))
    except ValueError as e:
        left, need = None, None
        lines.append(f"- verdict: REFUSED: {e}; the wave is not launched")
    print(f"== wall-clock gate (docs/M4_STAGE2_PREREG.md), wave {a.wave} [{a.base}]:\n" + "\n".join(lines))
    if a.waves:
        _append(a.waves, {"event": "gate", "wave": a.wave, "base": a.base, "epoch": int(now), "job_id": a.job_id,
                          "left_min": None if left is None or math.isinf(left) else round(left, 1),
                          "reference_min": ref, "launch": ok})
    return 0 if ok else WALLCLOCK_REFUSED


def _headers() -> dict:
    h = {"content-type": "application/json"}
    key = os.environ.get("VLLM_API_KEY")
    if key:
        h["authorization"] = f"Bearer {key}"
    return h


def _http(url: str, body: dict | None = None, timeout: float = 60):
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(), headers=_headers(),
                                 method="GET" if body is None else "POST")
    return urllib.request.urlopen(req, timeout=timeout)


def served_max_model_len(base_url: str, model: str) -> tuple[int | None, str | None]:
    """(max_model_len of `model` on /v1/models, error)."""
    try:
        with _http(base_url.rstrip("/") + "/v1/models", timeout=30) as r:
            data = json.load(r).get("data") or []
    except (OSError, ValueError) as e:
        return None, f"{type(e).__name__}: {e}"
    hit = [m for m in data if m.get("id") == model]
    if not hit:
        return None, f"{model} not served (served: {[m.get('id') for m in data]})"
    return hit[0].get("max_model_len"), None


def _session_counts(root: str) -> tuple[int, int]:
    fin, bad = 0, 0
    for p in glob.glob(os.path.join(root, "**", "status.json"), recursive=True):
        if (_read(p) or {}).get("finished"):
            fin += 1
        else:
            bad += 1
    return fin, bad


def cmd_wave_log(a) -> int:
    now = time.time()
    mml, err = served_max_model_len(a.base_url, a.model)
    rec = {"event": f"wave_{a.phase}", "wave": a.wave, "base": a.base, "epoch": now, "job_id": a.job_id,
           "slurm": a.slurm, "max_model_len": mml, "models_error": err}
    if a.phase == "start":
        ok = mml == a.want_mml
        rec["refused"] = None if ok else f"served max_model_len {mml} ({err or 'read'}), pinned {a.want_mml}"
        _append(a.waves, rec)
        print(f"== wave {a.wave} start: served max_model_len {mml}, slurm job {a.job_id or 'none'}"
              + (f" ({a.slurm})" if a.slurm else ""))
        if not ok:
            print(f"!! wave {a.wave} not launched: {rec['refused']} (docs/M4_STAGE2_PREREG.md per-substrate pins)")
            return 1
        return 0
    start = next((w for w in reversed(load_waves(a.waves)) if w.get("event") == "wave_start" and w.get("wave") == a.wave
                  and not w.get("refused")), None)
    wants = [(r, int(n)) for r, _, n in (s.rpartition("=") for s in a.roots)]
    counts = [(r, n, *_session_counts(r)) for r, n in wants]
    rec["minutes"] = round((now - start["epoch"]) / 60, 2) if start else None
    rec["complete"] = bool(start) and all(fin >= n and not bad for _, n, fin, bad in counts)
    rec["sessions"] = {r: {"want": n, "finished": fin, "unfinished": bad} for r, n, fin, bad in counts}
    anomalies = []
    if start is None:
        anomalies.append("no wave_start record for this wave")
    elif mml != start.get("max_model_len"):
        anomalies.append(f"served max_model_len changed mid-cell: {start.get('max_model_len')} at start, {mml} at end"
                         + (f" ({err})" if err else ""))
    if a.slurm is not None and not a.slurm.strip().startswith("RUNNING,"):
        anomalies.append(f"slurm job {a.job_id} at wave end: {a.slurm.strip() or 'no squeue output'}")
    rec["anomalies"] = anomalies
    _append(a.waves, rec)
    print(f"== wave {a.wave} end: {rec['minutes']} min, complete {rec['complete']}, served max_model_len {mml}")
    for x in anomalies:
        line = f"serving anomaly, wave {a.wave}: {x}"
        print(f"!! {line}")
        if a.anomalies:
            with open(a.anomalies, "a", encoding="utf-8") as f:
                f.write(line + "\n")
    return 0


def size_prompt(base_url: str, model: str, extra: dict, target: int = LONG_CONTEXT_TARGET,
                unit: str = LONG_CONTEXT_UNIT) -> tuple[int, int]:
    """(units, tokens): the repeat count of `unit` whose chat-templated prompt counts about `target` tokens and at least
    LONG_CONTEXT_MIN_PROMPT, measured with the server's own /tokenize (the served tokenizer and template)."""
    url = base_url.rstrip("/") + "/tokenize"
    kw = {k: v for k, v in extra.items() if k == "chat_template_kwargs"}

    def count(k: int) -> int:
        with _http(url, {"model": model, "messages": [{"role": "user", "content": unit * k}], **kw}) as r:
            return int(json.load(r)["count"])
    c1, c2 = count(1000), count(2000)
    per = (c2 - c1) / 1000
    if per <= 0:
        raise ValueError(f"/tokenize counts do not grow with the prompt ({c1}, {c2})")
    k = math.ceil((target - (c1 - 1000 * per)) / per)
    c = count(k)
    for _ in range(3):
        if c >= LONG_CONTEXT_MIN_PROMPT:
            break
        k += math.ceil((target - c) / per) + 1
        c = count(k)
    if c < LONG_CONTEXT_MIN_PROMPT:
        raise ValueError(f"could not size a >= {LONG_CONTEXT_MIN_PROMPT}-token prompt (last count {c})")
    return k, c


def long_context_smoke(base_url: str, model: str, max_model_len: int, sampling: dict,
                       max_tokens: int = LONG_CONTEXT_MAX_TOKENS, timeout: float = HTTP_TIMEOUT_S) -> dict:
    """The stage-2 long-context gate: one streamed chat call whose prompt is LONG_CONTEXT_UNIT repeated to >= 50,000
    tokens, at max_tokens 8,192 and the substrate's sampling. Passes on HTTP 200, non-empty reasoning and a prompt
    the server counted at >= 50,000 tokens. The prompt text itself is not recorded (it is the unit x units)."""
    extra = {k: v for k, v in sampling.items() if k not in ("temperature", "top_p")}
    rec = {"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "base_url": base_url,
           "model": model, "max_tokens": max_tokens, "max_model_len": max_model_len, "unit": LONG_CONTEXT_UNIT,
           "min_prompt_tokens": LONG_CONTEXT_MIN_PROMPT, "passed": False}
    try:
        units, counted = size_prompt(base_url, model, extra)
    except (OSError, ValueError, KeyError) as e:
        rec["error"] = f"prompt sizing (/tokenize): {type(e).__name__}: {e}"
        return rec
    rec.update(units=units, prompt_tokens_tokenize=counted)
    if counted + max_tokens > max_model_len:
        rec["error"] = f"{counted} prompt + {max_tokens} max_tokens > max_model_len {max_model_len}"
        return rec
    body = {"model": model, "messages": [{"role": "user", "content": LONG_CONTEXT_UNIT * units}], "seed": 0,
            "max_tokens": max_tokens, "temperature": float(sampling["temperature"]), "top_p": float(sampling["top_p"]),
            **extra, "stream": True, "stream_options": {"include_usage": True}}
    reasoning, content, finish, usage = [], [], None, {}
    t0 = time.time()
    try:
        with _http(base_url.rstrip("/") + "/v1/chat/completions", body, timeout=timeout) as r:
            rec["http_status"] = r.status
            for raw in r:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    obj = json.loads(data)
                except ValueError:
                    continue
                usage = obj.get("usage") or usage
                for ch in obj.get("choices") or []:
                    d = ch.get("delta") or {}
                    reasoning.append(d.get("reasoning") or d.get("reasoning_content") or "")
                    content.append(d.get("content") or "")
                    finish = ch.get("finish_reason") or finish
    except urllib.error.HTTPError as e:
        rec["http_status"] = e.code
        rec["error"] = e.read()[:500].decode("utf-8", "replace")
        rec["failed"] = [f"HTTP {e.code}"]
        return rec
    except OSError as e:
        rec["error"] = f"{type(e).__name__}: {e}"
        return rec
    rec.update(latency_s=round(time.time() - t0, 1), finish_reason=finish, reasoning_chars=len("".join(reasoning).strip()),
               content_chars=len("".join(content)), prompt_tokens_usage=usage.get("prompt_tokens"),
               completion_tokens=usage.get("completion_tokens"))
    prompt = rec["prompt_tokens_usage"] if isinstance(rec["prompt_tokens_usage"], int) else counted
    fails = []
    if rec["http_status"] != 200:
        fails.append(f"HTTP {rec['http_status']}")
    if not rec["reasoning_chars"]:
        fails.append("reasoning empty")
    if prompt < LONG_CONTEXT_MIN_PROMPT:
        fails.append(f"prompt {prompt} tokens < {LONG_CONTEXT_MIN_PROMPT}")
    rec["failed"] = fails
    rec["passed"] = not fails
    return rec


def cmd_long_context(a) -> int:
    rec = long_context_smoke(a.base_url, a.model, a.max_model_len, json.loads(a.sampling_json), a.max_tokens)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    if rec["passed"]:
        print(f"== long-context smoke passed: {rec.get('prompt_tokens_usage') or rec.get('prompt_tokens_tokenize')} prompt "
              f"tokens, HTTP 200, {rec['reasoning_chars']} reasoning chars, finish {rec.get('finish_reason')}, "
              f"{rec.get('latency_s')} s ({a.out})")
        return 0
    print(f"!! long-context smoke FAILED: {rec.get('error') or '; '.join(rec.get('failed') or [])} ({a.out}); no GLM "
          f"cell launches (docs/M4_STAGE2_PREREG.md)")
    return 1


def sha256_file(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def cmd_stage2_serving(a) -> int:
    rec = _read(a.serving)
    if rec is None:
        print(f"!! {a.serving} is not a serving record")
        return 1
    if not os.path.exists(a.addendum):
        print(f"!! {a.addendum} is missing: the stage-2 serving addendum is a build precondition")
        return 1
    st = dict(rec.get("stage2") or {})
    st.update({"prereg": "docs/M4_STAGE2_PREREG.md", "venue": "AE cluster, external server (RunPod not authorized)",
               "addendum": {"path": a.addendum, "sha256": sha256_file(a.addendum)}, "substrate": a.substrate,
               "max_model_len_pin": a.max_model_len, "window_tokens": a.window_tokens, "slurm_job_id": a.job_id})
    if a.long_context:
        st["long_context_smoke"] = _read(a.long_context)
    rec["stage2"] = st
    _write(a.serving, rec)
    return 0


def overflow_partials(root: str) -> list[str]:
    """The session dirs under root that ended as a recorded overflow: status.json finished false, its error starting
    OVERFLOW_PREFIX (harness/swarm.py writes both, with a context_overflow event, when the invariant fails with nothing
    carried). Any other unfinished session is not an overflow and is left where it is."""
    out = []
    for p in sorted(glob.glob(os.path.join(root, "**", "status.json"), recursive=True)):
        st = _read(p) or {}
        if not st.get("finished") and str(st.get("error") or "").startswith(OVERFLOW_PREFIX):
            out.append(os.path.dirname(p))
    return out


def _jsonl(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    return [e for e in _events(path) if isinstance(e, dict)]


def _root_key(root: str) -> str:
    return os.path.normpath(root)


def unfilled_slots(root: str, study_out: str) -> list[dict]:
    """The root's slots left without a study session after their one rerun (length_censored.jsonl slot_unfilled)."""
    seen, out = set(), []
    for e in _jsonl(os.path.join(study_out, LENGTH_CENSORED)):
        if e.get("kind") == "slot_unfilled" and _root_key(e.get("root", "")) == _root_key(root) \
                and e.get("seed_key") not in seen:
            seen.add(e.get("seed_key"))
            out.append(e)
    return out


def finished_slot_keys(root: str) -> set:
    """seed_key of every finished session under root."""
    out = set()
    for p in glob.glob(os.path.join(root, "**", "status.json"), recursive=True):
        if (_read(p) or {}).get("finished"):
            key = (_read(os.path.join(os.path.dirname(p), "meta.json")) or {}).get("seed_key")
            if key:
                out.add(key)
    return out


def rerun_due_indices(root: str, study_out: str) -> list[int]:
    """Session indices of the root's slots whose one rerun is owed NOW: exactly one ledgered overflow, not unfilled,
    and no finished session holding the slot's seed_key. Recomputed from the records, never from a launch's memory,
    so a resume — or a sweep that mixes one slot's first overflow with another slot's second — can never offer an
    exhausted slot again. The relaunch draws each listed index alone (--start-index, --sessions 1); this list is the
    launch-side authority for the prereg's one-rerun cap."""
    by_key: dict = {}
    for e in _jsonl(os.path.join(study_out, OVERFLOW_LEDGER)):
        if _root_key(e.get("root", "")) == _root_key(root) and e.get("seed_key"):
            by_key.setdefault(e["seed_key"], []).append(e)
    skip = {e.get("seed_key") for e in unfilled_slots(root, study_out)} | finished_slot_keys(root)
    return sorted(int(es[0]["session_index"]) for k, es in by_key.items()
                  if k not in skip and len(es) == 1 and es[0].get("session_index") is not None)


def cell_overflowed_slots(study_out: str, cell: str) -> list[tuple[str, str]]:
    """(half, seed_key) of every slot of the cell, either half, with at least one recorded overflow."""
    slots = []
    for e in _jsonl(os.path.join(study_out, OVERFLOW_LEDGER)):
        s = (e.get("half"), e.get("seed_key"))
        if e.get("cell") == cell and s not in slots:
            slots.append(s)
    return slots


def overflow_sweep(root: str, study_out: str, cell: str, half: str, partials: str = PARTIALS_DIR) -> dict:
    """Quarantine every recorded overflow under root and ledger it. Returns {"swept": [ledger lines written now],
    "rerun_due": [those whose slot has its one rerun left], "unfilled": [those whose slot does not]}. A slot's
    overflow count is its prior ledger lines + 1, so the cap holds across launches and resumes."""
    ledger_path = os.path.join(study_out, OVERFLOW_LEDGER)
    study = os.path.basename(os.path.normpath(study_out))
    dest_root = os.path.join(partials, study, os.path.basename(os.path.normpath(root)))
    res = {"swept": [], "rerun_due": [], "unfilled": []}
    for d in overflow_partials(root):
        meta, st = _read(os.path.join(d, "meta.json")) or {}, _read(os.path.join(d, "status.json")) or {}
        key = meta.get("seed_key")
        if not key:
            raise ValueError(f"{d}: an overflow with no meta.json seed_key cannot be keyed to its slot; left in place")
        prior = [e for e in _jsonl(ledger_path) if _root_key(e.get("root", "")) == _root_key(root)
                 and e.get("seed_key") == key]
        n = len(prior) + 1
        dest = os.path.join(dest_root, os.path.relpath(d, root))
        if os.path.exists(dest):
            dest = f"{dest}__overflow{n}"
        if os.path.exists(dest):
            raise ValueError(f"{d}: quarantine target {dest} exists; left in place")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        os.rename(d, dest)                  # a move: the stream is preserved byte for byte, nothing is deleted
        due = n <= OVERFLOW_RERUNS
        rec = {"seq": len(_jsonl(ledger_path)) + 1,
               "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               "study": study, "cell": cell, "half": half, "root": root, "seed_key": key,
               "session_index": (meta.get("notes") or {}).get("session_index"), "run_id": meta.get("run_id"),
               "round": st.get("round"), "error": st.get("error"), "moved_from": d, "moved_to": dest,
               "overflow_no": n, "action": "rerun" if due else "not rerun: the slot's one rerun is used; unfilled"}
        _append(ledger_path, rec)
        res["swept"].append(rec)
        if due:
            res["rerun_due"].append(rec)
            continue
        res["unfilled"].append(rec)
        _append(os.path.join(study_out, LENGTH_CENSORED),
                {"kind": "slot_unfilled", "cell": cell, "half": half, "root": root, "seed_key": key,
                 "session_index": rec["session_index"], "ledger_seq": rec["seq"],
                 "rule": "the slot overflowed again on its one rerun: no study session (docs/M4_STAGE2_PREREG.md)"})
    if res["swept"]:
        slots = cell_overflowed_slots(study_out, cell)
        if len(slots) >= CELL_CENSOR_SLOTS:
            _append(os.path.join(study_out, LENGTH_CENSORED),
                    {"kind": "cell_length_censored", "cell": cell, "overflowed_slots": len(slots),
                     "slots": [{"half": h, "seed_key": k} for h, k in slots], "ledger_seq": res["swept"][-1]["seq"],
                     "rule": f">= {CELL_CENSOR_SLOTS} overflowed slots of the cell's {CELL_SLOTS}: reported "
                             f"length-censored beside its detector row; its threaded half enters no C contrast"})
    return res


def censoring_note(root: str, study_out: str, cell: str, half: str) -> str:
    """One line naming every overflowed slot of this half and the cell's censoring state; empty when there is none."""
    mine = [e for e in _jsonl(os.path.join(study_out, OVERFLOW_LEDGER)) if _root_key(e.get("root", "")) == _root_key(root)]
    cell_slots = cell_overflowed_slots(study_out, cell)
    if not mine and len(cell_slots) < CELL_CENSOR_SLOTS:
        return ""
    unfilled = {e.get("seed_key") for e in unfilled_slots(root, study_out)}
    slots = []
    for e in mine:
        if e.get("seed_key") not in [s[0] for s in slots]:
            slots.append((e.get("seed_key"), e.get("session_index")))
    parts = [f"{k} (index {i}): " + ("unfilled after its one rerun" if k in unfilled else "overflowed, rerun once")
             for k, i in slots]
    text = (f"length-censoring (docs/M4_STAGE2_PREREG.md overflow rules; {os.path.join(study_out, OVERFLOW_LEDGER)}): "
            f"cell {cell}, {half} half {root}: {len(slots)} overflowed slot(s)" + (": " + "; ".join(parts) if parts else ""))
    if unfilled:
        text += f"; the completion gate accepts the expected count minus {len(unfilled)} unfilled slot(s)"
    text += f"; cell {cell}: {len(cell_slots)} overflowed slot(s) of {CELL_SLOTS}"
    if len(cell_slots) >= CELL_CENSOR_SLOTS:
        text += " -> LENGTH-CENSORED: reported beside its detector row, its threaded half enters no C contrast"
    return text


def cmd_overflow_sweep(a) -> int:
    try:
        res = overflow_sweep(a.root, a.study_out, a.cell, a.half, a.partials)
    except (OSError, ValueError) as e:
        print(f"!! overflow sweep {a.root}: {e}")
        return 1
    for rec in res["swept"]:
        print(f"== overflow sweep {a.root}: {rec['seed_key']} (index {rec['session_index']}, overflow "
              f"{rec['overflow_no']} of this slot) moved to {rec['moved_to']}; {rec['action']}")
    if not res["swept"]:
        print(f"== overflow sweep {a.root}: no recorded overflow")
    return RERUN_DUE if res["rerun_due"] else 0


def cmd_overflow_status(a) -> int:
    if a.field == "unfilled":
        print(len(unfilled_slots(a.root, a.study_out)))
    elif a.field == "rerun-due":
        print(" ".join(str(i) for i in rerun_due_indices(a.root, a.study_out)))
    else:
        note = censoring_note(a.root, a.study_out, a.cell, a.half)
        if note:
            print(note)
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("first-turn")
    c.add_argument("root")
    c.add_argument("--record", default=None)
    c.set_defaults(fn=cmd_first_turn)
    c = sub.add_parser("smoke-end")
    c.add_argument("root")
    c.set_defaults(fn=cmd_smoke_end)
    c = sub.add_parser("note")
    c.add_argument("record")
    c.add_argument("key", choices=["smoke_passed_epoch", "last_exit_epoch"])
    c.set_defaults(fn=cmd_note)
    c = sub.add_parser("missed")
    c.add_argument("record")
    c.add_argument("clock", choices=["i", "ii"])
    c.add_argument("why")
    c.set_defaults(fn=cmd_missed)
    c = sub.add_parser("ledger")
    c.add_argument("--pods-dir", required=True)
    c.add_argument("--profile", required=True)
    c.add_argument("--exclude", default=None)
    c.set_defaults(fn=cmd_ledger)
    c = sub.add_parser("guard")
    c.set_defaults(fn=cmd_guard)
    c = sub.add_parser("project")
    c.add_argument("--smoke-ok", required=True, help="the pod's SMOKE_OK.json (its attempt_dir is the smoke measured)")
    c.add_argument("--pods-dir", required=True)
    c.add_argument("--pod", required=True, help="this pod's id")
    c.add_argument("--substrate", choices=["capable", "qwen"], default="capable",
                   help="whose remaining cells the to-go prices (launch.sh passes $SUB; docstring, total)")
    c.add_argument("--concurrency", type=int, required=True, help="sessions in flight at once (M4_CONCURRENT)")
    c.add_argument("--cell-roots", nargs="+", required=True, help="this substrate's stop and C0 cell roots")
    c.add_argument("--per-root", type=int, default=6, help="sessions per root")
    c.add_argument("--root-sessions", nargs="*", default=None, metavar="ROOT=N",
                   help="per-root session totals overriding --per-root for uneven cells (stage-3 F1 is 12/6/6), "
                        "e.g. --root-sessions runs/m4-3f1-stop=12 runs/m4-3f1-c0=6")
    c.add_argument("--qwen-planned", type=float, default=QWEN_PLANNED_USD,
                   help="the planned Qwen-side floor the capable projection adds (default is the stage-0+1 plan); "
                        "pass 0 for a GLM-only stage-3 run so no phantom Qwen term eats the ceiling")
    c.add_argument("--ipc-sessions", type=int, default=IPC_CAPABLE_SESSIONS)
    c.add_argument("--ipc-root", default=None, help="cell 1a's root on this substrate (runs/m4-ipc-<sub>): its "
                   "finished sessions count off --ipc-sessions; absent or not yet a directory means none finished")
    c.add_argument("--ceiling", type=float, required=True)
    c.add_argument("--extra-spent", type=float, default=0.0)
    c.add_argument("--now", type=float, default=None, help=argparse.SUPPRESS)
    c.add_argument("--out", default=None, help="write the projection's lines here (the teardown checkpoint reads it)")
    c.set_defaults(fn=cmd_project)
    c = sub.add_parser("wallclock")
    c.add_argument("--waves", required=True, help="the launch's waves.jsonl (gate verdicts are appended)")
    c.add_argument("--wave", required=True)
    c.add_argument("--base", required=True, help="<substrate>-gate<on|off>-<fresh|threaded>")
    c.add_argument("--substrate", required=True, choices=["capable", "qwen"])
    c.add_argument("--slurm", default=None, help="`squeue -h -j <id> -o %%T,%%L` output")
    c.add_argument("--job-id", default=None)
    c.add_argument("--remaining-min", type=float, default=None, help="M4_REMAINING_MIN, as stated")
    c.add_argument("--stated-at", type=float, default=None, help="the epoch M4_REMAINING_MIN was stated (launch start)")
    c.add_argument("--now", type=float, default=None, help=argparse.SUPPRESS)
    c.set_defaults(fn=cmd_wallclock)
    c = sub.add_parser("wave-log")
    c.add_argument("phase", choices=["start", "end"])
    c.add_argument("--waves", required=True)
    c.add_argument("--wave", required=True)
    c.add_argument("--base", required=True)
    c.add_argument("--base-url", required=True)
    c.add_argument("--model", required=True)
    c.add_argument("--want-mml", type=int, required=True, help="the substrate's pinned --max-model-len")
    c.add_argument("--job-id", default=None)
    c.add_argument("--slurm", default=None)
    c.add_argument("--roots", nargs="*", default=[], help="end: <root>=<sessions> for each half of the wave")
    c.add_argument("--anomalies", default=None, help="end: serving anomalies are appended here (the checkpoint reads it)")
    c.set_defaults(fn=cmd_wave_log)
    c = sub.add_parser("long-context")
    c.add_argument("--base-url", required=True)
    c.add_argument("--model", required=True)
    c.add_argument("--max-model-len", type=int, required=True)
    c.add_argument("--max-tokens", type=int, default=LONG_CONTEXT_MAX_TOKENS)
    c.add_argument("--sampling-json", required=True, help="temperature, top_p and the preset's extras (harness.config)")
    c.add_argument("--out", required=True)
    c.set_defaults(fn=cmd_long_context)
    c = sub.add_parser("stage2-serving")
    c.add_argument("serving")
    c.add_argument("--addendum", required=True)
    c.add_argument("--substrate", required=True, choices=["capable", "qwen"])
    c.add_argument("--max-model-len", type=int, required=True)
    c.add_argument("--window-tokens", type=int, required=True)
    c.add_argument("--job-id", default=None)
    c.add_argument("--long-context", default=None, help="the long-context smoke record to add")
    c.set_defaults(fn=cmd_stage2_serving)
    c = sub.add_parser("overflow-sweep")
    c.add_argument("root", help="one half's cell root (swarm_run --out)")
    c.add_argument("study_out", help="the launch's study out ($OUT): the ledgers live here")
    c.add_argument("--cell", required=True)
    c.add_argument("--half", required=True, choices=["stop", "c0"])
    c.add_argument("--partials", default=PARTIALS_DIR, help="the quarantine root (partials go to <it>/<study>/<root>/)")
    c.set_defaults(fn=cmd_overflow_sweep)
    c = sub.add_parser("overflow-status")
    c.add_argument("root")
    c.add_argument("study_out")
    c.add_argument("--cell", required=True)
    c.add_argument("--half", required=True, choices=["stop", "c0"])
    c.add_argument("--field", required=True, choices=["unfilled", "note", "rerun-due"])
    c.set_defaults(fn=cmd_overflow_status)
    return ap


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
