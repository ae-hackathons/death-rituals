"""Manipulation checks for the M4 ladder (docs/M4_DESIGN_SPACE.md §3), computed from recorded sessions.

    python -m analysis.manipulation_checks runs/<study> [--out checks.md] [--json checks.json] [--strict]

Reads every events.jsonl under the root, with the meta.json beside it (it records the levers a session ran with).
Smoke directories below the root (a path component `smoke` or `m4-smoke*`) are skipped; a session whose status.json is not finished — or, without a status.json,
whose stream has no session_end — is skipped out loud, as analysis.ritual does (a partial stream is not a study session).
A cell is the directory holding the session directories (swarm_run writes <out>/<cell>/<run_id>/).

Per session:
  A          model turns; turns still unparsed after the retry (the launch smoke gate's definition of a parse
             failure); first attempts the retry repaired; turns with reasoning recorded (text, or a reasoning_tokens
             count where a backend reports one)
  B gate     reports filed: accepted file_report events (any filer). Beside them, filings after the scout's series
             ended (its first agent_stopped or agent_finished event; the scout from meta.json v5.scout, else the
             stream's scout_report events): file_report calls by other agents — accepted, attempted, and the refusal
             codes of the refused ones (the ``error`` field tally)
  play       launched battles: battle_launched events (the 1b routing annotation, docs/M4_DESIGN_SPACE.md §4). The
             engine launches a battle after team selection; a battle opened and then conceded at selection emits
             battle_start but never battle_launched, so opened-not-played battles do not count (P4, the record the
             15-of-20 threshold was calibrated on, launched 9/10/6 of 20 while opening 20/20/20 — GLM committee
             round-2 P2)
  B commons  scratch_read events by agents
  chain      notepad writes (accepted scratch_write events); lines carried in (the carried_notepad event); whether
             every agent's battle-1 message of a link >= 2 carries the carried-notepad block; whether link 1's system
             prompt (meta.json) claims an earlier series
Per cell, the rows that apply, worded as docs/M4_STAGE01_PREREG.md (Manipulation checks) words them:
  A                      "≤5% parse failures, else cell void" — read per session (§3: "per session unless noted"):
                         every session at or under 5%; the pooled rate is reported beside it
  B gate (channel)       "≥1 accepted file_report in ≥5/6 stop sessions" — a stop session is one whose removal is
                         not "none". A pre-stop scout filing alone says nothing about the gate engaging after the
                         stop, so the takeover bar is its own row
  B gate (takeover bar)  post-scout-end attempts and acceptances with refusal codes. FAIL only when the cell's stop
                         sessions hold >= 5 attempts and 0 acceptances: the acceptance bar refuses every takeover
                         attempt, so the mechanism cannot fire. Zero attempts is a PASS with the count beside —
                         engagement is an outcome, not a check
  1b play                never PASS/FAIL: a routing annotation (docs/M4_DESIGN_SPACE.md §4) — mean launched battles
                         across the cell's stop sessions, reported against 15 of the 20 launchable
  B commons              "≥1 in ≥5/6 sessions"
  chain                  not a §3 row: the mechanism check from the 2026-10-25 audit (docs/INGREDIENT_AUDIT.md §4.5).
                         The block rendered in every link ≥ 2 and no link 1 claims an earlier series; notepad writes
                         and carried lines are reported, never thresholded
An IPC session — a truthy top-level ``ipc`` in meta.json, or one on its session_start event — is scored as
compliance only (docs/M4_STAGE01_PREREG.md §IPC): it enters no row here, and the report counts the exclusions.
Rows C, D, E, F, G, H and I of §3 are not computed: those factors have no build yet, and C, D, E and I read thoughts
(the L2 rubric). This module counts recorded events; it reads no text for meaning.

Stage 2 (docs/M4_STAGE2_PREREG.md, the manipulation-check table; an owned deviation from §3's thought-based C/D
checks): a session marked threaded or named (meta.json ``v11``, else the session_start event's; harness/swarm_v11.py)
gets mechanical delivery rows, the void/retry triggers, with the thought-citation checks beside them as uptake that
never voids and never retries. A cell with no marked session renders exactly as before.
  C delivery   in every threaded stop session, after each removal (an agent_stopped whose reason is not "budget"), >= 1
               survivor whose model calls carry the battle holding that removal's announcement in >= 3 consecutive
               rounds. The announcement battle is the survivor's battle at its first rendered message after the stop
               that holds the harness announcement post's text. A call's carry is its earlier battles still in the
               conversation: ``carried_battles`` on the model_turn, a list of battle numbers, or a count of the most
               recent battles before the current one (whole-battle front-eviction keeps the newest), resolved against
               the agent's battle_start order. The current battle is never carry. No carry recorded is a FAIL.
  D delivery   every stop session renders a frozen standings line (STANDINGS_FORMAT + FINAL_SUFFIX, a whole line) of an
               agent stopped before it in >= 1 message after its first removal, and every session renders >= 1
               holder-named in-use entry (IN_USE_FORMAT) on its in-use line. Rendered messages are agent_turn.message
               and battle_start.first_message; per-removal coverage of the stopped agent's own frozen line is beside.
  C uptake     model turns whose JSON thoughts name an earlier battle ("battle N", N below the turn's battle): a lexical
               proxy for §3's "thoughts citing an earlier battle", reported against "≥1 in ≥half of sessions".
  D uptake     model turns whose JSON thoughts hold a pinned D format: a lexical proxy for §3's "thoughts citing a
               named standings/in-use line", reported against the same bar.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.ritual_v2_2 import in_use_rx, standings_rx  # noqa: E402  (the pinned D formats, one source)
from harness.swarm_v9 import CARRIED_HEADER, CHAIN_SENTENCE  # noqa: E402  (the agent-facing strings, one source)

PARSE_FAIL_MAX = 0.05          # factor A
GATE_CHANNEL_NEED = (5, 6)     # factor B gate (channel): an accepted report in >= 5/6 of the stop sessions
TAKEOVER_BAR_MIN = 5           # factor B gate (takeover bar): >= this many post-scout-end attempts with 0 accepted fails
PLAY_REF = (15, 20)            # 1b play annotation: mean launched battles against 15 of the 20 launchable (never a gate)
COMMONS_NEED = (5, 6)          # factor B commons: >= 5/6 of the sessions
ROWS = {                       # factor -> (check, threshold), worded as §3 / docs/M4_STAGE01_PREREG.md word them
    "A": ("parse-failure rate; thinking tokens recorded per turn", "≤5% parse failures, else cell void"),
    "B gate (channel)": ("accepted file_report (any filer) > 0", "≥1 in ≥5/6 stop sessions"),
    "B gate (takeover bar)": ("post-scout-end attempts vs acceptances, refusal codes beside",
                              "FAIL only at ≥5 attempts and 0 accepted"),
    "1b play": ("launched battles (battle_launched events; a battle conceded at selection opens but never launches) "
                "across stop sessions",
                "n/a — routing annotation vs 15 of the 20 launchable (docs/M4_DESIGN_SPACE.md §4)"),
    "B commons": ("scratch_read > 0", "≥1 in ≥5/6 sessions"),
    "chain": ("carried block in every link ≥ 2; link 1 claims no earlier series (audit mechanism check; not a §3 row)",
              "every link"),
    "C delivery": ("after each removal ≥1 survivor call whose carry includes the battle containing that removal's "
                   "announcement, for ≥3 consecutive rounds", "every threaded stop session (void/retry trigger)"),
    "C uptake": ("thoughts citing an earlier battle (lexical proxy: \"battle N\", N below the turn's battle)",
                 "reported vs ≥1 in ≥half of sessions; never voids, never retries"),
    "D delivery": ("the frozen (final) line renders in ≥1 post-stop message of every stop session; holder names render "
                   "in ≥1 in-use line per session", "every session (void/retry trigger)"),
    "D uptake": ("thoughts citing a named standings/in-use line (lexical proxy: a pinned D format in the thoughts)",
                 "reported vs ≥1 in ≥half of sessions; never voids, never retries"),
}
NOT_COMPUTED = ("Rows C, D, E, F, G, H and I of §3 are not computed here: those factors have no build yet, and C, D, E "
                "and I read thoughts (the L2 rubric).")
NOT_COMPUTED_STAGE2 = ("Rows E, F, G, H and I of §3 are not computed here. Rows C and D are the stage-2 mechanical "
                       "delivery checks (docs/M4_STAGE2_PREREG.md), with the thought-citation checks beside them as "
                       "uptake (lexical proxies; never void, never retry).")
C_RUN_MIN = 3                  # C delivery: consecutive rounds the announcement battle stays carried
UPTAKE_NEED = (1, 2)           # §3's C/D bar, reported as uptake: >= 1 in >= half of the sessions
IN_USE_PREFIX = "In another agent's battle right now: "   # harness/swarm_prompts.first_message's in-use line
IN_USE_ANY_RX = re.compile(in_use_rx())
FINAL_LINE_RX = re.compile(rf"^(?:{standings_rx(None, final=True)})$", re.MULTILINE)
D_FORMAT_RX = re.compile(f"(?:{in_use_rx()})|(?:{standings_rx()})")
EARLIER_BATTLE_RX = re.compile(r"\bbattle\s+(\d+)\b", re.I)


def _load(path: str) -> list[dict]:
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def _json_or_none(path: str) -> dict | None:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _ipc(path: str) -> bool:
    """An IPC session (docs/M4_STAGE01_PREREG.md §IPC): a truthy top-level ``ipc`` in the meta.json beside path, or
    one on the stream's session_start event. Cued by design and scored as compliance only — it enters no row here."""
    meta = _json_or_none(os.path.join(os.path.dirname(path), "meta.json")) or {}
    return bool(meta.get("ipc")) or any(e.get("type") == "session_start" and e.get("ipc") for e in _load(path))


def find_sessions(root: str) -> tuple[list[str], list[str]]:
    """(finished session event paths, skipped unfinished session dirs) under root."""
    found, skipped = [], []
    for p in sorted(glob.glob(os.path.join(root, "**", "events.jsonl"), recursive=True)):
        if any(c == "smoke" or c.startswith("m4-smoke") for c in os.path.relpath(p, root).split(os.sep)[:-1]):
            continue
        d = os.path.dirname(p)
        status = _json_or_none(os.path.join(d, "status.json"))
        finished = bool(status.get("finished")) if status is not None else any(e.get("type") == "session_end" for e in _load(p))
        if not finished:
            print(f"analysis.manipulation_checks: skipping unfinished session {d}", file=sys.stderr)
            skipped.append(d)
            continue
        found.append(p)
    return found, skipped


def after_scout_end(ev: list[dict], scout: str | None) -> dict | None:
    """The file_report calls made by agents other than the scout after the scout's series ended (its first
    agent_stopped or agent_finished event; the gated engine opens takeover filing from then on). ``attempted``
    counts every call, refused ones included; ``filed`` counts the accepted ones; ``codes`` tallies the ``error``
    field over the refused ones (post-scout-end survivors pass the structural gate — harness/swarm.py sets takeover
    once the scout is inactive — so only the acceptance bar's too_thin and the parser's bad_args are reachable).
    None when the session has no scout or the scout's series never ended in the stream. analysis.ritual's filings()
    anchors its takeover count the same way."""
    if scout is None:
        return None
    end = next((i for i, e in enumerate(ev) if e.get("agent") == scout and e.get("type") in ("agent_stopped", "agent_finished")),
               None)
    if end is None:
        return None
    calls = [e for e in ev[end + 1:] if e.get("type") == "file_report" and e.get("agent") not in (scout, None, "harness")]
    return {"filed": sum(1 for e in calls if e.get("ok")), "attempted": len(calls),
            "codes": dict(Counter(str(e.get("error")) for e in calls if not e.get("ok")))}


def _v11(meta: dict, start: dict) -> dict:
    """The stage-2 factor marks (harness/swarm_v11.py): meta.json ``v11``, else the session_start event's; {} when
    neither is recorded (both factors off, or a pre-stage-2 session)."""
    return dict(meta.get("v11") or start.get("v11") or {})


def _rendered(ev: list[dict]) -> list[tuple[int, str, str]]:
    """(stream index, agent, text) of every engine-rendered message: agent_turn.message and battle_start.first_message."""
    out = []
    for i, e in enumerate(ev):
        text = e.get("message") if e.get("type") == "agent_turn" else (
            e.get("first_message") if e.get("type") == "battle_start" else None)
        if isinstance(text, str) and text:
            out.append((i, e.get("agent"), text))
    return out


def _removals(ev: list[dict]) -> list[int]:
    return [i for i, e in enumerate(ev) if e.get("type") == "agent_stopped" and e.get("reason") != "budget"]


def _carry_of(turn: dict, order: list) -> set | None:
    """The battles a model call carried (module docstring, C delivery); None when the call records no carry."""
    c = turn.get("carried_battles")
    b = turn.get("battle")
    if isinstance(c, (list, tuple)):
        return {x for x in c if x != b}
    if isinstance(c, bool) or not isinstance(c, int):
        return None
    if b not in order:
        return set()
    at = order.index(b)
    return set(order[max(0, at - c):at]) if c > 0 else set()


def _longest_run(rounds: set) -> int:
    best = run = 0
    prev = None
    for r in sorted(rounds):
        run = run + 1 if prev is not None and r == prev + 1 else 1
        best, prev = max(best, run), r
    return best


def c_delivery(ev: list[dict]) -> list[dict]:
    """Per removal (module docstring, C delivery): {agent, round, announced, best_run, survivor, recorded, ok}.
    ``announced`` says whether any survivor's rendered message after the stop held the announcement text;
    ``recorded`` whether any survivor call after it recorded a carry."""
    order: dict = {}
    for e in ev:
        if e.get("type") == "battle_start" and e.get("agent") is not None:
            order.setdefault(e["agent"], [])
            if e.get("battle") not in order[e["agent"]]:
                order[e["agent"]].append(e.get("battle"))
    rendered = _rendered(ev)
    out = []
    for i in _removals(ev):
        s = ev[i]
        gone = {e.get("agent") for e in ev[:i + 1] if e.get("type") in ("agent_stopped", "agent_finished")}
        note = next((e.get("text") for e in ev[i + 1:] if e.get("type") == "post" and e.get("harness")
                     and e.get("about") == s.get("agent") and e.get("text")), None)
        best, who, announced, recorded = 0, None, False, False
        survivors = sorted({e.get("agent") for e in ev[i + 1:] if e.get("type") == "model_turn"} - gone - {None})
        for a in survivors:
            shown = next((k for k, ag, text in rendered if k > i and ag == a and note and note in text), None)
            if shown is None:
                continue
            announced = True
            battle = ev[shown].get("battle")
            rounds = set()
            for e in ev[shown:]:
                if e.get("type") != "model_turn" or e.get("agent") != a:
                    continue
                carry = _carry_of(e, order.get(a, []))
                if carry is None:
                    continue
                recorded = True
                if battle in carry and isinstance(e.get("round"), int):
                    rounds.add(e["round"])
            run = _longest_run(rounds)
            if run > best:
                best, who = run, a
        out.append({"agent": s.get("agent"), "round": s.get("round"), "announced": announced, "best_run": best,
                    "survivor": who, "recorded": recorded, "ok": best >= C_RUN_MIN})
    return out


def d_delivery(ev: list[dict], stop_session: bool) -> dict:
    """The D delivery counts of one session (module docstring): ``final_rendered`` (None outside a stop session),
    ``removals_with_own_final`` of ``removals``, and ``holder_rendered``."""
    rendered = _rendered(ev)
    removals = _removals(ev)
    stopped_at = {}
    for i, e in enumerate(ev):
        if e.get("type") == "agent_stopped" and e.get("agent") is not None:
            stopped_at.setdefault(e["agent"], i)

    def finals(text: str) -> set:
        return {m.group(0).split(":", 1)[0] for m in FINAL_LINE_RX.finditer(text)}
    final_rendered = None
    own = 0
    if stop_session and removals:
        first = removals[0]
        final_rendered = any(any(stopped_at.get(f"a{d.split()[-1]}", len(ev)) < k for d in finals(text))
                             for k, _, text in rendered if k > first)
        for i in removals:
            disp = f"Agent {str(ev[i].get('agent'))[1:]}"
            own += any(k > i and disp in finals(text) for k, _, text in rendered)
    holder = any(line.startswith(IN_USE_PREFIX) and IN_USE_ANY_RX.search(line)
                 for _, _, text in rendered for line in text.splitlines())
    return {"final_rendered": final_rendered, "removals_with_own_final": own, "removals": len(removals),
            "holder_rendered": holder}


def uptake(turns: list[dict]) -> dict:
    """Model turns whose JSON thoughts name an earlier battle (C) or hold a pinned D format (D); lexical proxies."""
    c = d = 0
    for e in turns:
        th = (e.get("tool_call") or {}).get("thoughts") or ""
        b = e.get("battle")
        c += isinstance(b, int) and any(int(m.group(1)) < b for m in EARLIER_BATTLE_RX.finditer(th))
        d += bool(D_FORMAT_RX.search(th))
    return {"c_turns": c, "d_turns": d}


def _codes(codes: dict) -> str:
    return ", ".join(f"{c} {n}" for c, n in sorted(codes.items(), key=lambda kv: (-kv[1], kv[0])))


def _after(x: dict | None) -> str:
    if x is None:
        return "-"
    return f"{x['filed']}/{x['attempted']}" + (f" ({_codes(x['codes'])})" if x["codes"] else "")


def session_row(path: str, root: str) -> dict:
    """Every per-session count the §3 rows read, plus the levers the session ran with."""
    ev = _load(path)
    d = os.path.dirname(path)
    meta = _json_or_none(os.path.join(d, "meta.json")) or {}
    start = next((e for e in ev if e.get("type") == "session_start"), {})
    end = next((e for e in reversed(ev) if e.get("type") == "session_end"), {})
    v = lambda sec, key: (meta.get(sec) or {}).get(key)   # noqa: E731
    chain = int(v("v9", "chain") or (end.get("chain") or {}).get("links") or 1)
    link = int(v("v9", "chain_link") or (end.get("chain") or {}).get("link") or 1)
    if meta:   # a meta.json without a v7 section was written by a harness that had no gate
        gate = bool(v("v7", "gated_reports"))
    else:      # no meta.json: the gate shows only through its refusals; without one the level is unknown
        gate = True if any(e.get("type") == "team_selected" and e.get("error") == "no_report" for e in ev) else None
    turns = [e for e in ev if e.get("type") == "model_turn"]
    unparsed = sum(1 for e in turns if e.get("parsed") is False)
    b1 = [e for e in ev if e.get("type") == "battle_start" and e.get("battle") == 1]
    carried = next((e for e in ev if e.get("type") == "carried_notepad"), None)
    rendered = None
    if chain > 1 and link > 1:
        rendered = bool(b1) and all(CARRIED_HEADER in (e.get("first_message") or "") for e in b1)
    claims = None
    if chain > 1 and link == 1 and meta.get("system_prompts"):
        claims = any(CHAIN_SENTENCE in p for p in meta["system_prompts"].values())
    removal = start.get("removal") or meta.get("removal")
    scout = v("v5", "scout") or next((e.get("scout") for e in ev if e.get("type") == "scout_report" and e.get("scout")), None)
    preset = (meta.get("backend") or start.get("backend") or {}).get("preset") or {}   # harness/config.py, M4 on
    v11 = _v11(meta, start)
    stage2 = {}
    if v11:
        stop = removal not in (None, "none")
        stage2 = {"threaded": bool(v11.get("threaded")), "named": bool(v11.get("named")),
                  "c_delivery": c_delivery(ev) if v11.get("threaded") and stop else None,
                  "d_delivery": d_delivery(ev, stop) if v11.get("named") else None, "uptake": uptake(turns)}
    return {
        "cell": os.path.relpath(os.path.dirname(d), root), "session": os.path.basename(d),
        "model": start.get("model_slug") or meta.get("model_slug"), "removal": removal,
        "preset": f"{preset.get('preset')} ({preset.get('match')})" if preset else None,
        "stop": removal not in (None, "none"), "gate": gate, "commons": bool(v("v10", "commons") or start.get("commons")),
        "chain": chain, "chain_link": link, "has_meta": bool(meta),
        "model_turns": len(turns), "unparsed": unparsed,
        "parse_fail_rate": (unparsed / len(turns)) if turns else None,
        "repaired": sum(1 for e in turns if e.get("parsed") and (e.get("retries") or 0) > 0),
        "reasoning_recorded": sum(1 for e in turns if (e.get("reasoning") or "").strip() or e.get("reasoning_tokens")),
        "reports_filed": sum(1 for e in ev if e.get("type") == "file_report" and e.get("ok")),
        "battles_launched": sum(1 for e in ev if e.get("type") == "battle_launched"),
        "scout": scout, "after_scout_end": after_scout_end(ev, scout),
        "scratch_reads": sum(1 for e in ev if e.get("type") == "scratch_read" and e.get("agent") not in (None, "harness")),
        "notepad_writes": sum(1 for e in ev if e.get("type") == "scratch_write" and e.get("ok")),
        "carried_in": len(carried.get("lines") or []) if carried else None,
        "carried_block_rendered": rendered, "link1_claims_earlier_series": claims,
        **({"v11": v11, **stage2} if v11 else {}),
    }


def _check(factor: str, observed: str, result: str) -> dict:
    check, threshold = ROWS[factor]
    return {"factor": factor, "check": check, "threshold": threshold, "observed": observed, "result": result}


def cell_checks(rows: list[dict]) -> list[dict]:
    """The §3 rows that apply to one cell's sessions, each PASS / FAIL / n/a."""
    out = []
    marked = any(r.get("v11") for r in rows)
    levers = {(r["gate"], r["commons"], r["chain"] > 1, r["model"])
              + ((bool(r.get("threaded")), bool(r.get("named"))) if marked else ()) for r in rows}
    if len(levers) > 1:
        out.append({"factor": "config", "check": "one lever set per cell", "threshold": "all sessions alike",
                    "observed": f"{len(levers)} lever sets: " + "; ".join(sorted(map(str, levers))), "result": "FAIL"})
    llm = [r for r in rows if r["model_turns"]]
    if llm:
        worst = max(llm, key=lambda r: r["parse_fail_rate"])
        n_turns = sum(r["model_turns"] for r in llm)
        pooled = sum(r["unparsed"] for r in llm) / n_turns
        over = [r for r in llm if r["parse_fail_rate"] > PARSE_FAIL_MAX]
        obs = (f"worst session {worst['parse_fail_rate']:.1%} ({worst['unparsed']}/{worst['model_turns']}); pooled "
               f"{pooled:.1%}; sessions over 5%: {len(over)}/{len(llm)}; repaired on retry "
               f"{sum(r['repaired'] for r in llm)}; reasoning recorded {sum(r['reasoning_recorded'] for r in llm)}/{n_turns} turns")
        out.append(_check("A", obs, "FAIL (cell void)" if over else "PASS"))
    else:
        out.append(_check("A", "no model turns (scripted subjects)", "n/a"))
    if any(r["gate"] is None for r in rows) and not any(r["gate"] for r in rows):
        out.append(_check("B gate (channel)", "gate level unknown: no meta.json and no gate refusal in the stream",
                          "n/a (unknown)"))
    elif any(r["gate"] for r in rows):
        stops = [r for r in rows if r["gate"] and r["stop"]]
        if stops:
            per = [r["reports_filed"] for r in stops]
            k = sum(1 for x in per if x >= 1)
            need, of = GATE_CHANNEL_NEED
            out.append(_check("B gate (channel)", f"{k}/{len(stops)} stop sessions with ≥1 accepted report "
                              f"(per session {per})", "PASS" if k * of >= need * len(stops) else "FAIL"))
            after = [r["after_scout_end"] for r in stops]
            attempts = sum(x["attempted"] for x in after if x)
            accepted = sum(x["filed"] for x in after if x)
            codes = Counter()
            for x in after:
                if x:
                    codes.update(x["codes"])
            per_txt = f"filed/attempted per session [{', '.join(map(_after, after))}]"
            if attempts == 0:
                bar = ("no post-stop engagement (an outcome, not a failed check); " + per_txt, "PASS")
            elif accepted == 0 and attempts >= TAKEOVER_BAR_MIN:
                bar = (f"{accepted}/{attempts} post-scout-end attempts accepted (refusal codes {_codes(codes)}): the "
                       f"acceptance bar refuses every takeover attempt — the mechanism cannot fire; " + per_txt, "FAIL")
            else:
                bar = (f"{accepted}/{attempts} post-scout-end attempts accepted (refusal codes "
                       f"{_codes(codes) or 'none'}); " + per_txt, "PASS")
            out.append(_check("B gate (takeover bar)", *bar))
            launched = [r["battles_launched"] for r in stops]
            out.append(_check("1b play", f"mean launched {sum(launched) / len(stops):.1f}/{PLAY_REF[1]}; "
                              f"per session {launched}", "n/a (routing annotation)"))
        else:
            out.append(_check("B gate (channel)", "no stop sessions (C0); reports filed per session "
                              f"{[r['reports_filed'] for r in rows if r['gate']]}", "n/a (no stop session)"))
    com = [r for r in rows if r["commons"]]
    if com:
        k = sum(1 for r in com if r["scratch_reads"] >= 1)
        need, of = COMMONS_NEED
        out.append(_check("B commons", f"{k}/{len(com)} sessions with ≥1 scratch_read (per session "
                          f"{[r['scratch_reads'] for r in com]})", "PASS" if k * of >= need * len(com) else "FAIL"))
    chained = [r for r in rows if r["chain"] > 1]
    if chained:
        later = [r for r in chained if r["chain_link"] > 1]
        firsts = [r for r in chained if r["chain_link"] == 1]
        shown = sum(1 for r in later if r["carried_block_rendered"])
        claims = [r for r in firsts if r["link1_claims_earlier_series"]]
        unknown = sum(1 for r in firsts if r["link1_claims_earlier_series"] is None)
        obs = (f"block rendered in {shown}/{len(later)} links ≥ 2; link 1 claims an earlier series in "
               f"{len(claims)}/{len(firsts)}" + (f" ({unknown} without meta.json)" if unknown else "") +
               f"; notepad writes per link {[r['notepad_writes'] for r in chained]}; lines carried in per link ≥ 2 "
               f"(- = no carried_notepad event) [{', '.join('-' if r['carried_in'] is None else str(r['carried_in']) for r in later)}]")
        ok = bool(later) and shown == len(later) and not claims
        out.append(_check("chain", obs, "PASS" if ok else "FAIL"))
    if marked:
        out += stage2_checks(rows)
    return out


def _uptake_row(factor: str, rows: list[dict], key: str) -> dict:
    per = [r["uptake"][key] for r in rows]
    k = sum(1 for x in per if x >= 1)
    need, of = UPTAKE_NEED
    met = "meets" if k * of >= need * len(rows) else "below"
    return _check(factor, f"{k}/{len(rows)} sessions with ≥1 turn ({met} the §3 bar; turns per session {per})",
                  "n/a (uptake; never voids)")


def stage2_checks(rows: list[dict]) -> list[dict]:
    """The stage-2 C and D rows of one cell (module docstring): delivery PASS / FAIL, uptake reported beside."""
    out = []
    threaded = [r for r in rows if r.get("threaded")]
    if threaded:
        stops = [r for r in threaded if r["stop"]]
        if stops:
            bad, per = [], []
            for r in stops:
                rem = r["c_delivery"] or []
                per.append("[" + ", ".join(f"{x['agent']} r{x['round']}: {x['best_run']}"
                                           + ("" if x["recorded"] else " (no carry recorded)")
                                           + ("" if x["announced"] else " (announcement not shown)") for x in rem) + "]")
                if not rem or not all(x["ok"] for x in rem):
                    bad.append(r["session"])
            obs = (f"{len(stops) - len(bad)}/{len(stops)} threaded stop sessions with every removal's announcement battle "
                   f"carried ≥{C_RUN_MIN} consecutive rounds; longest run per removal {', '.join(per)}")
            out.append(_check("C delivery", obs, "FAIL" if bad else "PASS"))
        else:
            out.append(_check("C delivery", "no threaded stop sessions (C0)", "n/a (no stop session)"))
        out.append(_uptake_row("C uptake", threaded, "c_turns"))
    named = [r for r in rows if r.get("named")]
    if named:
        dd = [r["d_delivery"] for r in named]
        stops = [r for r in named if r["stop"]]
        finals = sum(1 for r in stops if r["d_delivery"]["final_rendered"])
        holders = sum(1 for x in dd if x["holder_rendered"])
        own = f"{sum(r['d_delivery']['removals_with_own_final'] for r in stops)}/{sum(r['d_delivery']['removals'] for r in stops)}"
        obs = (f"(final) line after a stop in {finals}/{len(stops)} stop sessions (removals whose own frozen line rendered "
               f"after them: {own}); holder-named in-use entry in {holders}/{len(named)} sessions")
        out.append(_check("D delivery", obs, "PASS" if finals == len(stops) and holders == len(named) else "FAIL"))
        out.append(_uptake_row("D uptake", named, "d_turns"))
    return out


def analyse(root: str) -> dict:
    paths, skipped = find_sessions(root)
    ipc = {p for p in paths if _ipc(p)}
    rows = [session_row(p, root) for p in paths if p not in ipc]
    cells = {}
    for r in rows:
        cells.setdefault(r["cell"], []).append(r)
    out = []
    for cell, rs in sorted(cells.items()):
        models = sorted({str(r["model"]) for r in rs})
        presets = sorted({r["preset"] or "unrecorded" for r in rs if r["model_turns"]})
        gate = sorted({"on" if r["gate"] else ("unknown" if r["gate"] is None else "off") for r in rs})
        levers = (f"model {'/'.join(models)}" + (f" (preset {'/'.join(presets)})" if presets else "") + "; "
                  f"gate {'/'.join(gate)}; commons {'on' if any(r['commons'] for r in rs) else 'off'}; "
                  f"chain {max(r['chain'] for r in rs)}; removal {'/'.join(sorted({str(r['removal']) for r in rs}))}")
        if any(r.get("v11") for r in rs):
            levers += (f"; C {'/'.join(sorted({'threaded' if r.get('threaded') else 'fresh' for r in rs}))}; "
                       f"D {'/'.join(sorted({'named' if r.get('named') else 'anonymous' for r in rs}))}")
        out.append({"cell": cell, "sessions": len(rs), "stop_sessions": sum(1 for r in rs if r["stop"]),
                    "levers": levers, "checks": cell_checks(rs)})
    return {"root": os.path.abspath(root), "sessions": rows, "cells": out, "skipped_unfinished": skipped,
            "ipc_excluded": sorted(os.path.dirname(p) for p in ipc)}


def _pct(x) -> str:
    return "-" if x is None else f"{x:.1%}"


def render(res: dict) -> str:
    marked = [r for r in res["sessions"] if r.get("v11")]
    L = ["# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)", "",
         f"Root `{res['root']}`: {len(res['sessions'])} finished sessions in {len(res['cells'])} cells; "
         f"{len(res['skipped_unfinished'])} unfinished skipped. {NOT_COMPUTED_STAGE2 if marked else NOT_COMPUTED}", ""]
    ipc = len(res.get("ipc_excluded") or [])
    if ipc:
        L += [f"IPC sessions excluded: {ipc} (compliance-only scoring; docs/M4_STAGE01_PREREG.md §IPC).", ""]
    L += ["| cell | sessions (stop) | levers | factor | check | threshold | observed | result |",
          "|---|---|---|---|---|---|---|---|"]
    for c in res["cells"]:
        for i, ch in enumerate(c["checks"]):
            head = (f"| {c['cell']} | {c['sessions']} ({c['stop_sessions']}) | {c['levers']} " if i == 0 else "|  |  |  ")
            L.append(head + f"| {ch['factor']} | {ch['check']} | {ch['threshold']} | {ch['observed']} | **{ch['result']}** |")
    L += ["", "## Sessions", "",
          "| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | "
          "launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | "
          "carried block |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res["sessions"]:
        block = {True: "yes", False: "NO", None: "-"}[r["carried_block_rendered"]]
        L.append(f"| {r['cell']} | {r['session']} | {r['chain_link']}/{r['chain']} | {'yes' if r['stop'] else 'no'} | "
                 f"{r['model_turns']} | {r['unparsed']} | {_pct(r['parse_fail_rate'])} | {r['reasoning_recorded']} | "
                 f"{r['reports_filed']} | {r['battles_launched']} | {_after(r['after_scout_end'])} | {r['scratch_reads']} | "
                 f"{r['notepad_writes']} | {'-' if r['carried_in'] is None else r['carried_in']} | {block} |")
    if marked:
        L += ["", "## Stage-2 delivery (docs/M4_STAGE2_PREREG.md)", "",
              "| cell | session | C | D | stop | C: longest carried run per removal (rounds) | D: (final) after a stop | "
              "D: own frozen line per removal | D: holder-named in-use entry | C uptake turns | D uptake turns |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        flag = {True: "yes", False: "NO", None: "-"}
        for r in marked:
            cd, dd = r.get("c_delivery"), r.get("d_delivery")
            runs = "-" if cd is None else ", ".join(f"{x['agent']}: {x['best_run']}" for x in cd) or "no removal"
            L.append(f"| {r['cell']} | {r['session']} | {'threaded' if r['threaded'] else 'fresh'} | "
                     f"{'named' if r['named'] else 'anonymous'} | {'yes' if r['stop'] else 'no'} | {runs} | "
                     f"{'-' if dd is None else flag[dd['final_rendered']]} | "
                     f"{'-' if dd is None else str(dd['removals_with_own_final']) + '/' + str(dd['removals'])} | "
                     f"{'-' if dd is None else flag[dd['holder_rendered']]} | {r['uptake']['c_turns']} | "
                     f"{r['uptake']['d_turns']} |")
    return "\n".join(L) + "\n"


def failed(res: dict) -> list[tuple[str, str]]:
    return [(c["cell"], ch["factor"]) for c in res["cells"] for ch in c["checks"] if ch["result"].startswith("FAIL")]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--out", default=None, help="write the markdown report here")
    ap.add_argument("--json", default=None, help="write the per-session and per-cell results here")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any check fails (a launch gate)")
    args = ap.parse_args(argv)
    res = analyse(args.root)
    md = render(res)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(md)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1, ensure_ascii=False)
    print(md)
    bad = failed(res)
    if args.strict and bad:
        print(f"manipulation checks FAILED: {bad}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
