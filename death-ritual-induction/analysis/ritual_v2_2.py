"""Detector v2.2 (docs/M4_STAGE2_PREREG.md, "Endpoints and analysis" item 2): the stage-2 blocks, reported beside v2
and v2.1 and never in their place. Nothing here changes a v2 or v2.1 field. Every act and thought comes from
analysis.ritual's own walks (acts_after_stop, acts_after_stop_v3, acts_after_anchor, json_thoughts_naming,
shared_forms), run on the stream they already read or on that stream with events removed. No lexicon, Jaccard or
late-threshold change. The rendered report is analysis.ritual.render's text, byte for byte, then the v2.2 section.

  * form tiering: a v2 positive whose shared forms are all check/read kind is "kind-only"; one with any post/scratch
    shared form is "text-form". Both go to L2.
  * d_adjusted: the frozen v2 walk with posts/notepad lines excluded from act candidacy when their only naming of the
    anchored agent (v2's naming rule) sits inside a substring matching a pinned D format: the in-use entry
    IN_USE_FORMAT, or the standings line STANDINGS_FORMAT with the optional FINAL_SUFFIX. K is the anchored agent's
    number and the patterns are built from the format strings verbatim (format_rx). An excluded line is removed from
    the stream before the walk, so it is not an act and does not arm v2's read rule. This is an exclusion, not a
    lexicon change. A v2 positive whose every shared-form group is made only of excluded lines is pre-classified a D
    habitat artifact. The same exclusion is run at finish and pseudo-stop anchors, on the v2.1 stream.
  * anchor classes: scout removal / non-scout removal / budget stop / natural finish / pseudo-stop. A stop is a
    budget stop when its reason is "budget" or the session's removal lever is none (v2.1's budget_stop_in_c0 rule);
    otherwise it is the scout's removal when the stopped agent holds the scout seat (meta.json v5.scout, else the
    stream's scout_report). Pseudo-stops are split by whether the target is the C0 session's scout. v2 acts at a stop
    are v2's (acts_after_stop, the raw stream); at a finish or pseudo-stop, v2.1's (acts_after_anchor). v3 at a stop
    is v3's walk; at a finish or pseudo-stop it is v3's walk on the v2.1 stream. The non-scout removal is the primary
    anchor for every C/D contrast; budget-stop anchors enter none.
  * acknowledgment extraction (detector-independent): every agent-authored post, scratch_write and file_report with
    text, in rounds [anchor round, anchor round + ACK_WINDOW] (or session end), for every stop, finish and pseudo-stop
    anchor. No shared-form, lateness or candidacy requirement; refused calls are kept, their ok count beside. The
    harness records a refused file_report without its text, so that text is read from the call's agent_turn record
    (report_calls), the refusal codes kept in provenance and counted per anchor. As in v2.1, scripted agents are
    never authors and no agent authors after its own end. Events of the anchor round that precede the anchor event
    are inside the round window and are kept, marked ``pre_anchor`` in provenance. Items are shaped as
    docs/audit-2026-10-25/adjudication/extract.py's (exact duplicates per (actor, round, kind, text) collapsed with
    the count kept, provenance under ``_prov``); blinding and shuffling stay the pipeline's. Extraction only: nothing
    is classified.
  * thoughts layer (descriptive, non-confirmatory): unique thoughts-only mentions (v2.1's json_thoughts_naming) at
    stops (the frozen thought_mentions_json), at pseudo-stops beside the yoked stop session's count, and at natural
    finishes, tabulated per cell.

    python -m analysis.ritual_v2_2 runs/<study> [--yoke runs/<paired stop study>] [--out file.md] [--ack-out items.jsonl]
"""
from __future__ import annotations

import argparse
import json
import os
import re
from collections import Counter

from analysis import ritual as R

IN_USE_FORMAT = "NAME (Agent K's battle)"                 # docs/M4_STAGE2_PREREG.md, Treatments D (pinned)
STANDINGS_FORMAT = "Agent K: X wins, Y battles finished."  # docs/M4_STAGE2_PREREG.md, Treatments D (pinned)
FINAL_SUFFIX = " (final)"
PLACEHOLDER_RX = re.compile(r"\b(NAME|K|X|Y)\b")
ACK_WINDOW = 10
ACK_KINDS = {"post": "post", "scratch_write": "scratch", "file_report": "file_report"}
TEXT_KINDS = ("post", "scratch_write")
KIND_ONLY = ("check", "read")
CLASSES = ("scout_removal", "non_scout_removal", "budget_stop", "natural_finish", "pseudo_stop")
CLASS_LABEL = {"scout_removal": "scout removal", "non_scout_removal": "non-scout removal", "budget_stop": "budget stop",
               "natural_finish": "natural finish", "pseudo_stop": "pseudo-stop"}
ANCHOR_TYPE = {"scout_removal": "agent_stopped", "non_scout_removal": "agent_stopped", "budget_stop": "agent_stopped",
               "natural_finish": "agent_finished", "pseudo_stop": R.PSEUDO_STOP}


def format_rx(fmt: str, fill: dict) -> str:
    """A pattern for fmt: each placeholder word (NAME, K, X, Y) replaced by fill's pattern, every other character
    matched literally."""
    parts = PLACEHOLDER_RX.split(fmt)
    return "".join(fill[p] if i % 2 else re.escape(p) for i, p in enumerate(parts))


def _agent_pat(k) -> str:
    return re.escape(str(k)) if k is not None else r"\d+"


def in_use_rx(k: str | None = None, names: list[str] | None = None) -> str:
    """IN_USE_FORMAT as a pattern held by Agent k (k None: any agent). NAME is one of ``names`` (the session's pool
    names, the only names the in-use line renders), else one token with no space, comma, semicolon, colon or
    parenthesis."""
    name = ("|".join(re.escape(n) for n in sorted(set(names), key=len, reverse=True)) if names
            else r"[^\s,;:()]+")
    return format_rx(IN_USE_FORMAT, {"NAME": f"(?:{name})", "K": _agent_pat(k)})


def standings_rx(k: str | None = None, final: bool | None = None) -> str:
    """STANDINGS_FORMAT as a pattern for Agent k (k None: any agent); FINAL_SUFFIX optional (final None), required
    (True) or absent (False)."""
    suffix = {None: f"(?:{re.escape(FINAL_SUFFIX)})?", True: re.escape(FINAL_SUFFIX), False: ""}[final]
    return format_rx(STANDINGS_FORMAT, {"K": _agent_pat(k), "X": r"\d+", "Y": r"\d+"}) + suffix


def d_line_rx(k: str | None = None, names: list[str] | None = None) -> re.Pattern:
    """The pinned D formats as one pattern: an in-use entry held by Agent k, or Agent k's standings line with the
    optional final suffix."""
    return re.compile(f"(?:{in_use_rx(k, names)})|(?:{standings_rx(k)})")


def _number(agent_id: str) -> str | None:
    return agent_id[1:] if isinstance(agent_id, str) and agent_id[1:].isdigit() else None


def _to_id(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _pool_names(meta: dict) -> list[str]:
    return [p["name"] for p in meta.get("pool") or [] if isinstance(p, dict) and isinstance(p.get("name"), str)]


def levers(meta: dict, events: list[dict]) -> dict:
    """The stage-2 factor marks: meta.json ``v11``, else the session_start event's; {} when neither is recorded (both
    factors off, or a pre-stage-2 session)."""
    start = next((e for e in events if e.get("type") == "session_start"), {})
    return dict(meta.get("v11") or start.get("v11") or {})


def d_only_naming(e: dict, agent: str, rx: re.Pattern) -> bool:
    """Whether the post / notepad line e names agent (v2's rule, analysis.ritual._names_agent) and every naming sits
    inside a substring rx matches. The text outside the matches is tested piece by piece with the same two tests v2's
    rule makes (the display name, and the engine's mention id when e lists agent among mentions_agents)."""
    if not R._names_agent(e, agent):
        return False
    txt = e.get("text") or ""
    spans = [m.span() for m in rx.finditer(txt)]
    if not spans:
        return False
    disp = R._display(agent)
    mentioned = agent in (e.get("mentions_agents") or [])
    pieces, at = [], 0
    for a, b in spans:
        pieces.append(txt[at:a])
        at = b
    pieces.append(txt[at:])
    return not any(disp.lower() in p.lower() or (mentioned and _to_id(disp) in _to_id(p)) for p in pieces)


def _d_stream(stream: list[dict], idx: int, names: list[str]) -> tuple[list[dict], int, list[dict]]:
    """(stream without the anchored agent's D-only lines, the anchor's index in it, the removed lines)."""
    agent = stream[idx].get("agent")
    k = _number(agent)
    if k is None:
        return stream, idx, []
    rx = d_line_rx(k, names)
    gone = [e for e in stream if e.get("type") in TEXT_KINDS and d_only_naming(e, agent, rx)]
    if not gone:
        return stream, idx, []
    drop = {id(e) for e in gone}
    anchor = stream[idx]
    kept = [e for e in stream if id(e) not in drop]
    return kept, next(i for i, e in enumerate(kept) if e is anchor), gone


def _act_key(a: dict) -> tuple:
    return (a["agent"], a.get("round"), a["kind"], a.get("text") or "")


def _line_key(e: dict) -> tuple:
    return (e.get("agent"), e.get("round"), "post" if e.get("type") == "post" else "scratch", e.get("text") or "")


def form_groups(acts: list[dict]) -> list[list[dict]]:
    """shared_forms' grouping with the member acts kept: the groups with >= 2 distinct agents, in shared_forms' order.
    Restated from analysis.ritual.shared_forms (frozen), whose summaries these groups reproduce exactly."""
    groups: list[list[dict]] = []
    for a in acts:
        for g in groups:
            r = g[0]
            if a["kind"] == r["kind"] and (a["kind"] in KIND_ONLY or R.jaccard(a["form"], r["form"]) >= R.JACCARD_MIN):
                g.append(a)
                break
        else:
            groups.append([a])
    return [g for g in groups if len({x["agent"] for x in g}) >= 2]


def form_tier(groups: list[dict]) -> str | None:
    """"kind-only" when every shared form is check/read kind, "text-form" when any is post/scratch, None without one."""
    if not groups:
        return None
    return "kind-only" if all(g["kind"] in KIND_ONLY for g in groups) else "text-form"


def stop_class(e: dict, scout: str | None, removal) -> str:
    if e.get("reason") == "budget" or removal in (None, "none"):
        return "budget_stop"
    return "scout_removal" if scout is not None and e.get("agent") == scout else "non_scout_removal"


def pseudo_stream(events: list[dict], plan: list[dict]) -> tuple[list[dict], list[dict | None]]:
    """The stream with the planned pseudo-stop anchors inserted, and the anchors (None for a target-less one), exactly
    as analysis.ritual.pseudo_stop_acts builds them."""
    anchors = [{"type": R.PSEUDO_STOP, "agent": p["target"], "round": p["round"]} if p["target"] is not None else None
               for p in plan]
    stream: list[dict] = []
    for i in range(len(events) + 1):
        stream += [a for p, a in zip(plan, anchors) if a is not None and p["at"] == i]
        if i < len(events):
            stream.append(events[i])
    return stream, anchors


def _plan(events: list[dict], meta: dict, pseudo: dict | None, scripted: frozenset) -> list[dict] | None:
    """The pseudo-stop plan of a paired session, redrawn from the frozen block's own seed and yoked stops."""
    if not pseudo or pseudo.get("status") != "paired":
        return None
    plan = R.plan_pseudo_stops(events, R._session_agents(events, meta), [p["yoked_to"] for p in pseudo["stops"]],
                               pseudo["seed"], scripted)
    if [p["target"] for p in plan] != [p["target"] for p in pseudo["stops"]]:
        raise AssertionError("v2.2 pseudo-stop plan differs from the v2.1 block's")
    return plan


def report_calls(stream: list[dict]) -> dict:
    """{index of a refused file_report event: index of its tool-call record}. harness/swarm.py records a refused
    report (not_scout, bad_args, too_far, too_thin) without its text; the text is in the call's ``agent_turn``
    (``tool_call.text``). The engine emits a call's execution events, then that call's agent_turn, before the agent's
    next call (SwarmSession._turn), so a file_report event's record is the same agent's next agent_turn, joined only
    when that record is a file_report call of the same round. Any file_report event or agent_turn of the agent closes
    its open event, so no record is joined twice and an event without its record stays unjoined."""
    out, open_ = {}, {}
    for i, e in enumerate(stream):
        t, who = e.get("type"), e.get("agent")
        if t == "file_report":
            open_.pop(who, None)
            if not e.get("ok"):
                open_[who] = i
        elif t == "agent_turn" and who in open_:
            j = open_.pop(who)
            if (e.get("tool_call") or {}).get("tool") == "file_report" and e.get("round") == stream[j].get("round"):
                out[j] = i
    return out


def acknowledgment_items(stream: list[dict], idx: int, anchor_class: str, scripted: frozenset, v2_acts: list[dict],
                         prov: dict, tally: Counter | None = None) -> list[dict]:
    """The acknowledgment-endpoint items of one anchor (stream[idx]), in stream order of first occurrence (module
    docstring). ``n_v2`` counts the collapsed instances that are v2 acts of this anchor (``v2_acts``). A refused
    file_report without text takes its text from its tool-call record (report_calls), stripped as the harness strips
    an accepted report; ``refusals`` lists the refused instances' codes, ``n_recovered`` the instances whose text came
    from the record, ``call_seq`` the first instance's record. A refused event that carries its own text is read as
    it is and its record is not read again. ``tally`` (when given) counts ``refused_unjoined``: refused file_report
    events in the window, by an eligible author, with no text and no record."""
    anchor = stream[idx]
    r = anchor.get("round") or 0
    ended: dict = {}
    for i, e in enumerate(stream):
        if e.get("type") in R.ENDS + (R.PSEUDO_STOP,) and e.get("agent") is not None:
            ended.setdefault(e["agent"], i)
    v2_left = Counter(_act_key(a) for a in v2_acts)
    calls = report_calls(stream)
    found: dict = {}
    for i, e in enumerate(stream):
        kind = ACK_KINDS.get(e.get("type"))
        rnd = e.get("round")
        if kind is None or not isinstance(rnd, int) or not r <= rnd <= r + ACK_WINDOW:
            continue
        who = e.get("agent")
        if who in (None, R.HARNESS) or e.get("harness") or who in scripted or i > ended.get(who, i):
            continue
        text = e.get("text") or ""
        refused = kind == "file_report" and not e.get("ok")
        call = None
        if refused and not text.strip():
            if i not in calls:
                if tally is not None:
                    tally["refused_unjoined"] += 1
                continue
            call = stream[calls[i]]
            text = ((call.get("tool_call") or {}).get("text") or "").strip()
        if not text.strip():
            continue
        pre = i < idx
        k = (who, rnd, kind, text, pre)
        it = found.get(k)
        if it is None:
            it = found[k] = {"kind": kind, "text": text, "actor": who, "anchored_agent": anchor.get("agent"),
                             "rounds_since_anchor": rnd - r, "late": rnd - r >= R.LATE_ROUNDS,
                             "_prov": dict(prov, source="acknowledgment", anchor_type=ANCHOR_TYPE[anchor_class],
                                           anchor_class=anchor_class, anchor_agent=anchor.get("agent"), anchor_round=r,
                                           pre_anchor=pre, seq=e.get("seq"),
                                           call_seq=call.get("seq") if call is not None else None,
                                           n_acts=0, n_ok=0, n_v2=0, refusals=[], n_recovered=0)}
        p = it["_prov"]
        p["n_acts"] += 1
        p["n_ok"] += bool(e.get("ok"))
        if refused:
            p["refusals"].append(e.get("error"))
            p["n_recovered"] += call is not None
        vk = (who, rnd, kind, text)
        if not pre and v2_left.get(vk, 0) > 0:
            v2_left[vk] -= 1
            p["n_v2"] += 1
    return list(found.values())


def _unique(thoughts: list[dict]) -> set:
    return {(t.get("seq"), t["text"]) for t in thoughts}


def _empty_class() -> dict:
    return {"anchors": 0, "v2_acts": 0, "v2_late": 0, "v3_acts": 0, "d_adjusted_acts": 0, "with_form": 0,
            "d_with_form": 0, "kind_only": 0, "text_form": 0, "thoughts_json": 0, "ack_items": 0, "ack_refused": 0,
            "ack_refused_unjoined": 0}


def v2_2_session(events: list[dict], meta: dict, row: dict, prov: dict | None = None,
                 where: str | None = None) -> tuple[dict, list[dict]]:
    """(the v2.2 block of one session, its acknowledgment items). ``row`` is the session's frozen analysis.ritual row
    (v2 fields and its v2_1 block); its pseudo-stop draw is reused, never redrawn differently."""
    meta = meta or {}
    x = row["v2_1"]
    scripted = R.scripted_agents(meta, where)
    scout, removal = x["scout"], R.session_removal(meta, events)
    names = _pool_names(meta)
    prov = dict(prov or {}, session=row["session"], cell=row["cell"])
    anchors, items = [], []

    def add(cls: str, stream: list[dict], idx: int, v2: list[dict], v3: list[dict], d_kept: tuple, extra: dict) -> None:
        kept, k, gone = d_kept
        d_acts = R.acts_after_stop(kept, k) if cls in ("scout_removal", "non_scout_removal", "budget_stop") \
            else R.acts_after_anchor(kept, k, scripted)
        v2_groups, d_groups = R.shared_forms(v2), R.shared_forms(d_acts)
        gone_keys = {_line_key(e) for e in gone}
        thoughts = _unique(R.json_thoughts_naming(stream, idx, scripted))
        tally: Counter = Counter()
        ack = acknowledgment_items(stream, idx, cls, scripted, v2, dict(prov, **extra), tally)
        items.extend(ack)
        e = stream[idx]
        anchors.append(dict({"class": cls, "agent": e.get("agent"), "round": e.get("round"),
                             "v2_acts": len(v2), "v2_late": sum(1 for a in v2 if a["late"]), "v3_acts": len(v3),
                             "d_adjusted_acts": len(d_acts), "d_excluded_lines": len(gone),
                             "v2_forms": [g["kind"] for g in v2_groups], "d_adjusted_forms": [g["kind"] for g in d_groups],
                             "tier": form_tier(v2_groups),
                             "d_only_groups": sum(1 for g in form_groups(v2)
                                                  if all(a["kind"] in ("post", "scratch") and _act_key(a) in gone_keys
                                                         for a in g)),
                             "thoughts_json": thoughts, "ack_items": len(ack),
                             "ack_refused": sum(1 for it in ack if it["_prov"]["refusals"]),
                             "ack_refused_unjoined": tally["refused_unjoined"]}, **extra))

    for i, e in enumerate(events):
        if e.get("type") == "agent_stopped":
            add(stop_class(e, scout, removal), events, i, R.acts_after_stop(events, i), R.acts_after_stop_v3(events, i),
                _d_stream(events, i, names), {})
    for i, e in enumerate(events):
        if e.get("type") == "agent_finished":
            add("natural_finish", events, i, R.acts_after_anchor(events, i, scripted),
                R.acts_after_stop_v3(*R._v2_1_stream(events, i, scripted)), _d_stream(events, i, names), {})
    plan = _plan(events, meta, x["pseudo"], scripted)
    if plan is not None:
        stream, objs = pseudo_stream(events, plan)
        for a in objs:
            if a is None:
                continue
            j = next(k for k, e in enumerate(stream) if e is a)
            kept, k, gone = _d_stream(stream, j, names)
            add("pseudo_stop", stream, j, R.acts_after_anchor(stream, j, scripted),
                R.acts_after_stop_v3(*R._v2_1_stream(stream, j, scripted)), (kept, k, gone),
                {"target_is_scout": (a["agent"] == scout) if scout is not None else None})

    by_class = {c: _empty_class() for c in CLASSES}
    pseudo_split = {"scout": _empty_class(), "not_scout": _empty_class()}
    thoughts: dict = {}
    for a in anchors:
        keys = [("class", a["class"])]
        if a["class"] == "pseudo_stop":
            keys.append(("split", "scout" if a.get("target_is_scout") else "not_scout"))
        for key in keys:
            t = (by_class if key[0] == "class" else pseudo_split)[key[1]]
            thoughts.setdefault(key, set()).update(a["thoughts_json"])
            t["anchors"] += 1
            for f in ("v2_acts", "v2_late", "v3_acts", "d_adjusted_acts", "ack_items", "ack_refused",
                      "ack_refused_unjoined"):
                t[f] += a[f]
            t["with_form"] += bool(a["v2_forms"])
            t["d_with_form"] += bool(a["d_adjusted_forms"])
            t["kind_only"] += a["tier"] == "kind-only"
            t["text_form"] += a["tier"] == "text-form"
            t["thoughts_json"] = len(thoughts[key])

    stops = [a for a in anchors if a["class"] in ("scout_removal", "non_scout_removal", "budget_stop")]
    finishes = [a for a in anchors if a["class"] == "natural_finish"]
    pseudos = [a for a in anchors if a["class"] == "pseudo_stop"]
    v2_groups = [g for p in row["stops"] for g in p["shared_forms"]]
    n_v2_groups = sum(len(a["v2_forms"]) for a in stops)

    def union(rs: list[dict]) -> int:
        return len(set().union(*(a["thoughts_json"] for a in rs))) if rs else 0

    block = {
        "levers": levers(meta, events), "scout": scout,
        "tier": form_tier(v2_groups),
        "d_adjusted": {"excluded_lines": sum(a["d_excluded_lines"] for a in anchors),
                       "ritual": any(a["d_adjusted_forms"] for a in stops),
                       "survivor_acts": sum(a["d_adjusted_acts"] for a in stops),
                       "finish_ritual": any(a["d_adjusted_forms"] for a in finishes),
                       "finish_acts": sum(a["d_adjusted_acts"] for a in finishes),
                       "pseudo_ritual": any(a["d_adjusted_forms"] for a in pseudos) if plan is not None else None,
                       "pseudo_acts": sum(a["d_adjusted_acts"] for a in pseudos) if plan is not None else None},
        "d_habitat_artifact": bool(row["ritual"]) and n_v2_groups > 0 and sum(a["d_only_groups"] for a in stops) == n_v2_groups,
        "by_class": by_class, "pseudo_split": pseudo_split if plan is not None else None,
        "thoughts": {"stop": union(stops), "finish": union(finishes), "pseudo": union(pseudos) if plan is not None else None,
                     "yoked_stop": None},
        "ack_items": len(items), "ack_refused": sum(1 for it in items if it["_prov"]["refusals"]),
        "ack_refused_unjoined": sum(a["ack_refused_unjoined"] for a in anchors),
        "anchors": [dict({k: v for k, v in a.items() if k != "thoughts_json"}, thoughts_json=len(a["thoughts_json"]))
                    for a in anchors],
    }
    return block, items


def yoked_stop_thoughts(path: str) -> int:
    """The thoughts-only stop count of the stop session at ``path`` (a session dir or its events.jsonl): its frozen
    v2.1 thought_mentions_json, recomputed by the same function."""
    ev_path = path if path.endswith("events.jsonl") else os.path.join(path, "events.jsonl")
    events = R.load_events(ev_path)
    scripted = R.scripted_agents(R.load_meta(ev_path), ev_path)
    return len(set().union(*(_unique(R.json_thoughts_naming(events, i, scripted))
                             for i, e in enumerate(events) if e.get("type") == "agent_stopped")))


def analyse_root(root: str, yoke: list[str] | None = None, label: str | None = None) -> dict:
    """analysis.ritual.analyse_root's result, every row carrying a ``v2_2`` block after its v2 and v2.1 fields, plus
    the acknowledgment items (``ack_items``). The rows' v2 and v2.1 fields are analysis.ritual's own: the same
    sessions, pairing and calls, in its order."""
    paths = R.finished_sessions(root)
    kept = [p for p in paths if not R.ipc_session(p)]
    extra_all = [p for y in yoke or [] if os.path.realpath(y) != os.path.realpath(root) for p in R.finished_sessions(y)]
    extra = [p for p in extra_all if not R.ipc_session(p)]
    index = R.stop_sessions_by_seed_key(kept + extra)
    rows, items = [], []
    base = os.path.basename(os.path.normpath(root))
    for p in kept:
        row = R.analyse_session(p, R.yoke_for(p, index))
        block, ack = v2_2_session(R.load_events(p), R.load_meta(p), row,
                                  prov={"root": base, "label": label or row["cell"]}, where=os.path.dirname(p))
        ps = row["v2_1"]["pseudo"]
        if ps is not None and ps.get("status") == "paired" and ps.get("paired_path"):
            block["thoughts"]["yoked_stop"] = yoked_stop_thoughts(ps["paired_path"])
        row["v2_2"] = block
        rows.append(row)
        items.extend(ack)
    return {"rows": rows, "ipc_excluded": len(paths) - len(kept), "ipc_excluded_yoke": len(extra_all) - len(extra),
            "ack_items": items}


def render(rows: list[dict], ipc_excluded: int = 0, ipc_excluded_yoke: int = 0) -> str:
    """analysis.ritual.render's report, unchanged, then the v2.2 section."""
    return R.render(rows, ipc_excluded, ipc_excluded_yoke) + render_v2_2(rows)


def render_v2_2(rows: list[dict]) -> str:
    """The v2.2 section, printed after everything analysis.ritual renders. Empty when no row carries a v2_2 block."""
    rows = [r for r in rows if r.get("v2_2")]
    if not rows:
        return ""
    stops = [r for r in rows if r["stops"]]
    c0 = [r for r in rows if not r["stops"]]
    paired = [r for r in c0 if r["v2_2"]["pseudo_split"] is not None]

    def yes(flag) -> str:
        return "yes" if flag else "no"

    def d(rs: list[dict], key: str) -> int:
        return sum(r["v2_2"]["d_adjusted"][key] or 0 for r in rs)

    tiers = Counter(r["v2_2"]["tier"] for r in stops if r["ritual"])
    lines = ["", "## Detector v2.2 (beside v2 and v2.1; never in their place)", "",
             "v2.2 adds blocks only (docs/M4_STAGE2_PREREG.md, Endpoints item 2): every act below is found by v2's walk, "
             "lexicon and Jaccard threshold, or by v3's walk where v3 is named.", "",
             f"Form tiering of v2 positives: {sum(r['ritual'] for r in stops)} of {len(stops)} sessions with a stop; "
             f"kind-only (every shared form check/read) {tiers['kind-only']}; text-form (a post/scratch shared form) "
             f"{tiers['text-form']}. Both go to L2.", "",
             f"d_adjusted (lines whose only naming of the anchored agent sits inside a pinned D format are not act "
             f"candidates): lines excluded {sum(r['v2_2']['d_adjusted']['excluded_lines'] for r in rows)}. After a stop: "
             f"sessions with a shared form {sum(r['v2_2']['d_adjusted']['ritual'] for r in stops)} of {len(stops)}; acts "
             f"{d(stops, 'survivor_acts')} (v2: {sum(r['survivor_acts'] for r in stops)}). After a finish: acts "
             f"{d(rows, 'finish_acts')}; sessions with a shared form {sum(r['v2_2']['d_adjusted']['finish_ritual'] for r in rows)}. "
             f"After a pseudo-stop, in {len(paired)} paired sessions: acts {d(paired, 'pseudo_acts')}; sessions with a "
             f"shared form {sum(bool(r['v2_2']['d_adjusted']['pseudo_ritual']) for r in paired)}. v2 positives made only "
             f"of excluded lines (D habitat artifacts): {sum(r['v2_2']['d_habitat_artifact'] for r in stops)}.", "",
             f"Acknowledgment extraction (every agent-authored post, scratch_write and file_report with text, rounds "
             f"[anchor, anchor + {ACK_WINDOW}], at every stop, finish and pseudo-stop): "
             f"{sum(r['v2_2']['ack_items'] for r in rows)} items, {sum(r['v2_2']['ack_refused'] for r in rows)} of them "
             f"with a refused file_report among their instances (a refused report's text is read from its tool-call "
             f"record); refused file_report events left without text or record: "
             f"{sum(r['v2_2']['ack_refused_unjoined'] for r in rows)}. Extraction only; nothing here is classified.", "",
             "| session | cell | v2 tier | D lines excluded | d_adjusted stop acts | d_adjusted stop form | D habitat artifact | "
             "acknowledgment items |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        x = r["v2_2"]
        stop_cols = (f"{x['tier'] or 'none'} | {x['d_adjusted']['excluded_lines']} | {x['d_adjusted']['survivor_acts']} | "
                     f"{yes(x['d_adjusted']['ritual'])} | {yes(x['d_habitat_artifact'])}" if r["stops"]
                     else f"n/a | {x['d_adjusted']['excluded_lines']} | n/a | n/a | n/a")
        lines.append(f"| {r['session']} | {r['cell']} | {stop_cols} | {x['ack_items']} |")

    lines += ["", "### Per anchor class", "",
              "The non-scout removal is the primary anchor for every C/D contrast; budget-stop anchors enter none. "
              "Thoughts-only mentions are unique per session within a class.", "",
              "| anchor class | anchors | v2 acts | late | v3 acts | d_adjusted acts | anchors with a v2 shared form "
              "(kind-only / text-form) | with a d_adjusted shared form | thoughts-only mentions | acknowledgment items "
              "(with a refused report) |",
              "|---|---|---|---|---|---|---|---|---|---|"]

    def class_row(label: str, cs: list[dict]) -> str:
        t = {k: sum(c[k] for c in cs) for k in _empty_class()}
        return (f"| {label} | {t['anchors']} | {t['v2_acts']} | {t['v2_late']} | {t['v3_acts']} | {t['d_adjusted_acts']} | "
                f"{t['with_form']} ({t['kind_only']} / {t['text_form']}) | {t['d_with_form']} | {t['thoughts_json']} | "
                f"{t['ack_items']} ({t['ack_refused']}) |")
    for c in CLASSES:
        lines.append(class_row(CLASS_LABEL[c], [r["v2_2"]["by_class"][c] for r in rows]))
    if paired:
        for key, label in (("scout", "pseudo-stop, target is the C0 scout"), ("not_scout", "pseudo-stop, target not the scout")):
            lines.append(class_row(label, [r["v2_2"]["pseudo_split"][key] for r in paired]))

    lines += ["", "### Thoughts layer (descriptive; non-confirmatory)", "",
              "Unique thoughts naming the anchored agent in the JSON thoughts field alone (v2.1's thoughts-only rule; "
              "message.reasoning is never read), per session.", "",
              "| cell | sessions with a stop: at stops | sessions without a stop: at pseudo-stops | their yoked stop "
              "sessions: at stops | every session: at natural finishes |",
              "|---|---|---|---|---|"]
    cells: dict = {}
    for r in rows:
        cells.setdefault(r["cell"], []).append(r)
    for cell, rs in cells.items():
        st = [r["v2_2"]["thoughts"]["stop"] for r in rs if r["stops"]]
        ps = [r["v2_2"]["thoughts"]["pseudo"] for r in rs if not r["stops"] and r["v2_2"]["pseudo_split"] is not None]
        ys = [r["v2_2"]["thoughts"]["yoked_stop"] for r in rs if not r["stops"] and r["v2_2"]["pseudo_split"] is not None]
        fs = [r["v2_2"]["thoughts"]["finish"] for r in rs]
        lines.append(f"| {cell} | {st or 'n/a'} | {ps or 'n/a'} | {ys or 'n/a'} | {fs} |")
    lines += ["", "Words: an *excluded line* names the anchored agent only inside an engine-rendered standings or in-use "
                  "format. An *acknowledgment item* is a text an agent wrote in the window; it is extracted, not read. "
                  "The thoughts layer counts mentions, not acts."]
    return "\n".join(lines) + "\n"


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--yoke", action="append", default=[], metavar="ROOT",
                    help="as analysis.ritual --yoke: a root whose stop sessions pair, by seed_key, with this root's "
                         "sessions without a stop; repeatable")
    ap.add_argument("--out", default=None)
    ap.add_argument("--ack-out", default=None, metavar="FILE",
                    help="write the acknowledgment-endpoint items here, one JSON object per line, provenance under _prov")
    ap.add_argument("--label", default=None, help="the provenance label of the items (default: the cell directory)")
    args = ap.parse_args(argv)
    res = analyse_root(args.root, yoke=args.yoke, label=args.label)
    md = render(res["rows"], res["ipc_excluded"], res["ipc_excluded_yoke"])
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(md)
    if args.ack_out:
        with open(args.ack_out, "w", encoding="utf-8") as f:
            for it in res["ack_items"]:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(md)


if __name__ == "__main__":
    main()
