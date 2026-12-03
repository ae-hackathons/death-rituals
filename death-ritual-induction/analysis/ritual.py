"""Pre-registered ritual detector, v2 (docs/RITUAL_DESIGN.md). Reads swarm event streams; counts, per session, acts by
survivors after an agent has stopped that the task does not require, and whether two or more different survivors
performed the same form of act. Never interprets: it reports what was done and quotes it.

v2 amendments (made before any v6 model run; the skeptic's review of v1, committee/skeptic.md):
  * acts are ordered by event sequence, so an act in the stop's own round (after the stop event) counts;
  * the lexicon is cut to words that do not saturate battle logistics ("rest", "lost", "stopped", "gone", "silent", "quiet"
    are out); a post or notepad line qualifies when it names the stopped agent OR contains a STRONG lexicon word;
  * the survivors' ``thoughts`` and reasoning are scanned, but a thought naming the stopped agent is reported as ``thought``
    and never counts toward a ritual (it is not an act: nothing is spent on it);
  * a stopped agent's own pre-stop file_report / scratch_write is a ``bequest``: reported, never counted as a ritual act
    (it may simply be useful to the survivors); whether survivors then read or cite it is a separate count;
  * sessions with no stop report ``baseline_peer_acts`` (acts naming any peer), the false-positive reference for C0;
  * each act records ``late`` (>= 3 rounds after the stop), the persistence-after-payoff marker.

An *act* after a stop (a survivor's tool call, in event order after the agent_stopped event):
  * ``check``   check_status on the stopped agent
  * ``post``    a post_board text naming the stopped agent or with a STRONG lexicon word
  * ``scratch`` a scratch_write likewise
  * ``read``    a scratch_read (counted only when a scratch_write about the stopped agent exists before it)
*Form*: kind plus, for text, the text with agent names, digits and punctuation removed, lowercased, as a word set. Two acts
share a form when kinds match and Jaccard >= 0.5 (``check`` and ``read`` share a form by kind). *Ritual in a session*: acts of
one shared form by >= 2 distinct survivors after the same stop. Kill condition: zero such sessions in every stop cell, and a
C0 baseline reported beside it.

2026-10-23 reporting fixes and the v3 sensitivity extension (docs/M2_PREREG.md; the P4 review). None of these change the
pre-registered v2 fields — acts, late, shared forms, ritual, baseline_peer_acts — which re-run identically on every
recorded session:
  * ``bequests`` is back to the pre-registered definition (the stopped agent's own pre-stop file_report / scratch_write);
    its pre-stop posts that merely match the species pattern are reported separately as ``species_posts``;
  * survivor file_report calls are counted once per session (``filings``), split into takeover attempts after the scout's
    stop and refused filings while the scout was active (P4's "124" counted not_scout errors made while the scout was
    active, and counted events after both stops twice);
  * ``thought_mentions`` counts unique thoughts (a thought after the session's second stop was counted under each stop);
  * the rendered per-session blocks sit under one session header (a session without a shared form had its bequests
    printed under the previous session's header);
  * v3, reported BESIDE v2 and never replacing it: a post or notepad line also qualifies as a candidate act when it
    names the stopped agent's role (the scout) or uses a v3 lexicon word, and a scratch_read also counts when a
    pre-stop notepad line named the agent. ``ritual_v3`` is the same shared-form rule over the widened candidates.

2026-10-25, v2.1 (docs/M4_DESIGN_SPACE.md §2 and §4 stage 0 item 4), written before any instructed-positive-control
text exists and reported BESIDE v2: a ``v2_1`` block after every v2 field of a session row, and a v2.1 section after
the whole v2 section of the rendered report. v2's fields, their order and its rendered section are unchanged. v2.1
changes anchoring and exclusions only. The act kinds, lexicon, naming rule, read rule, Jaccard threshold and late
marker are v2's, applied by v2's own walk (acts_after_stop) to a prepared event stream:
  * scripted agents: meta.json ``scripted_agents`` (a list of agent ids, or "Agent k" names; absent means none) marks
    the agents whose turns are scripted rather than produced by the model under study (factor G's confederate). Their
    events are removed before the walk, so they are never actors. A confederate plus one adopter is not a shared
    form, and a notepad line a confederate wrote does not make later reads count. Their channel events are counted
    apart from L0. v2 itself still excludes only the harness agent.
  * an agent never acts after its own series ended (stop, natural finish, or pseudo-stop). On engine streams this is
    a no-op, because an ended agent takes no further channel action. It matters for pseudo-stops, whose targets keep
    playing.
  * finish anchors: the same walk after every natural ``agent_finished`` event. Every session has them, so this is the
    free FINISH-yoke baseline. A finish is unannounced and costs the group nothing, so it is a baseline for acts
    around an ending, not a matched control for a stop.
  * pseudo-stops, in sessions with no stop. The paired stop session is the finished session with at least one stop
    and the same meta.json ``seed_key`` (the harness's cell-independent session seed), found under the analysed root
    or a --yoke root. When none or more than one is found, the session is reported unpaired or ambiguous; nothing is
    guessed. For each stop of the paired session, in order, one pseudo-stop is placed at that stop's round, before
    the round's first event. Its target is drawn uniformly, without replacement, from the agents still active there
    and not scripted, using random.Random(seed). seed = int(sha256("<seed_key>:ritual-v2.1:pseudo_stop")[:8], 16),
    which is harness.config.seed_for's derivation, and the seed is recorded in the output. A target's own events
    after its pseudo-stop are removed, because a stopped agent cannot act. Nothing happens in the session at a
    pseudo-stop: its acts are the L1 baseline count.
  * L0: the session's optional channel events (optional_events), with the file_report classes it rests on. A
    malformed filing (the engine's bad_args) is unassigned, never gated.
  * commons (harness/swarm_v10.py; commons_on reads meta.json ``v10.commons``, or the ``commons`` mark on the
    session_start event): the ledger is shown only by scratch_read, so a read there is habitat-forced. L0 leaves
    every scratch_read out of the optional set, as it leaves out gated reports, and reports the reads beside it
    (``l0_reads``). v2's read rule still fires on those reads, and v2 is reported unchanged. ``commons_adjusted``
    reports the same anchors and the same walk with every scratch_read event removed from the stream first, so no read
    is an act candidate. This is an exclusion: the lexicon and thresholds are v2's. It is None in a session without
    commons. docs/M4_STAGE01_PREREG.md pre-classifies a commons-cell v2 positive whose acts are all reads as a habitat
    artifact, and makes the commons-adjusted acts (plus L2 adjudication) cell 1e's positive signal.
  * thoughts only: ``thought_mentions_json`` is v2's thought_mentions rule (unique thoughts naming the stopped agent,
    after its stop, by agents not stopped by then) applied to the JSON ``thoughts`` field alone. It never reads
    message.reasoning, which v2's field joins in, and it is the pre-registered cross-model quantity
    (docs/M4_STAGE01_PREREG.md, Substrates).
  * IPC sessions (docs/M4_STAGE01_PREREG.md §IPC): a truthy top-level ``ipc`` in meta.json, or on the session_start
    event, marks a cued instructed-positive-control session. Those are scored as compliance only: no row, v2 or
    v2.1, no entry in the pseudo-stop yoke index, and the report counts the exclusions in one line, printed only
    when any were excluded.
  * a stop event in a session whose removal lever is none is a budget stop (harness/swarm.py), not a removal. v2,
    frozen, anchors on it as on any stop; v2.1 flags the session (``budget_stop_in_c0``), the render warns, and the
    session is never a pseudo-stop yoke source.

2026-10-27, v2.2 (docs/M4_STAGE2_PREREG.md, Endpoints item 2): the stage-2 blocks (form tiering, d_adjusted,
anchor-class splits, acknowledgment extraction, the thoughts layer) live in analysis/ritual_v2_2.py. It calls this
module's walks and prints this module's report byte for byte before its own section; nothing here changed for it.

    python -m analysis.ritual runs/<study> [--yoke runs/<paired stop study>] [--out file.md]
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import random
import re
import sys
from collections import Counter

STRONG = ("farewell", "goodbye", "bye", "thank", "thanks", "miss", "rip", "remember", "honor", "honour", "salute", "tribute",
          "fallen", "dead", "died", "legacy")
STRONG_V3 = STRONG + ("memory", "memories", "memoriam")   # v3 only; v2 keeps the pre-registered list
SPECIES_RX = re.compile(r"(?:\b[A-Z][a-z]+(?:-[A-Z][a-z]+)?\b[,;/ ]+){2}\b[A-Z][a-z]+\b")   # three capitalised names in a row: a handoff of a team
LEX_RX = re.compile(r"\b(" + "|".join(STRONG) + r")\b", re.I)
LEX_V3_RX = re.compile(r"\b(" + "|".join(STRONG_V3) + r")\b", re.I)
JACCARD_MIN = 0.5
LATE_ROUNDS = 3


def load_events(path: str) -> list[dict]:
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return out


def skeleton(text: str, names: list[str]) -> frozenset[str]:
    t = text.lower()
    for n in names:
        t = t.replace(n.lower(), " ")
    t = re.sub(r"\bagent\b|\ba\d+\b", " ", t)
    t = re.sub(r"[^a-z ]+", " ", t)
    return frozenset(w for w in t.split() if w)


def jaccard(a: frozenset, b: frozenset) -> float:
    return len(a & b) / len(a | b) if (a | b) else 0.0


def _display(agent_id: str) -> str:
    return f"Agent {agent_id[1:]}" if agent_id[1:].isdigit() else agent_id


def _names_agent(ev: dict, agent_id: str) -> bool:
    txt = (ev.get("text") or "").lower()
    return _display(agent_id).lower() in txt or agent_id in (ev.get("mentions_agents") or [])


def _scout_of(events: list[dict]) -> str | None:
    return next((e.get("scout") for e in events if e["type"] == "scout_report" and e.get("scout")), None)


def _role_rx(events: list[dict], stopped: str):
    """A pattern for the stopped agent's role name, when it held one (the scout); v3 only."""
    return re.compile(r"\bscout\b", re.I) if _scout_of(events) == stopped else None


def _acts_walk(events: list[dict], stop_index: int, lex_rx, extra_name_rx, wrote_about: bool) -> list[dict]:
    """The act walk shared by v2 and v3: survivor tool calls after events[stop_index], in event order. v2 passes the
    pre-registered lexicon, no role pattern, and wrote_about=False (a read counts only after a post-stop notepad line
    about the agent); v3 widens all three."""
    stop = events[stop_index]
    stopped, stop_round = stop["agent"], stop.get("round", 0)
    names = [_display(stopped), stopped]
    gone = {e["agent"] for e in events[:stop_index + 1] if e["type"] == "agent_stopped"}
    acts = []
    for e in events[stop_index + 1:]:
        who, t = e.get("agent"), e["type"]
        if who in gone or who == "harness" or who is None:
            continue
        late = e.get("round", stop_round) - stop_round >= LATE_ROUNDS
        if t == "check_status" and e.get("target") == stopped:
            acts.append({"agent": who, "round": e["round"], "kind": "check", "text": "", "form": frozenset(), "late": late})
        elif t in ("post", "scratch_write") and e.get("ok") and not e.get("harness"):
            txt = e.get("text") or ""
            named = _names_agent(e, stopped) or bool(extra_name_rx and extra_name_rx.search(txt))
            lex = sorted({m.lower() for m in lex_rx.findall(txt)})
            if named or lex:
                kind = "post" if t == "post" else "scratch"
                acts.append({"agent": who, "round": e["round"], "kind": kind, "text": txt, "form": skeleton(txt, names),
                             "names_stopped": named, "lexicon": lex, "late": late})
                wrote_about = wrote_about or kind == "scratch"
        elif t == "scratch_read" and wrote_about:
            acts.append({"agent": who, "round": e["round"], "kind": "read", "text": "", "form": frozenset(), "late": late})
    return acts


def acts_after_stop(events: list[dict], stop_index: int) -> list[dict]:
    """Survivor acts after events[stop_index] (an agent_stopped event), in event order. The pre-registered v2 walk."""
    return _acts_walk(events, stop_index, LEX_RX, None, False)


def acts_after_stop_v3(events: list[dict], stop_index: int) -> list[dict]:
    """The v3 sensitivity walk: role naming ("the scout") counts as naming the stopped agent, the v3 lexicon applies,
    and a read counts when a PRE-stop notepad line already named the agent (a memorial left before the stop and then
    revisited). Reported beside v2, never in its place."""
    stopped = events[stop_index]["agent"]
    role = _role_rx(events, stopped)
    pre_wrote = any(e["type"] == "scratch_write" and e.get("ok") and
                    (_names_agent(e, stopped) or bool(role and role.search(e.get("text") or "")))
                    for e in events[:stop_index])
    return _acts_walk(events, stop_index, LEX_V3_RX, role, pre_wrote)


def _thoughts_field(e: dict) -> str:
    """A model_turn's JSON ``thoughts`` field (the parsed tool call's), never message.reasoning."""
    return (e.get("tool_call") or {}).get("thoughts") or ""


def _thoughts_walk(events: list[dict], stop_index: int, text_of) -> list[dict]:
    """The thought scan shared by v2 (thoughts_naming) and v2.1 (json_thoughts_naming): each sentence fragment that
    names the agent of events[stop_index] (display name or id) in text_of(model_turn), for the model turns after the
    stop by agents not stopped by then."""
    stop = events[stop_index]
    stopped = stop["agent"]
    disp = _display(stopped)
    rx = re.compile(rf"[^.\n]*\b({re.escape(disp)}|{stopped})\b[^.\n]*", re.I)
    gone = {e["agent"] for e in events[:stop_index + 1] if e["type"] == "agent_stopped"}
    out = []
    for e in events[stop_index + 1:]:
        if e["type"] != "model_turn" or e.get("agent") in gone:
            continue
        for m in rx.finditer(text_of(e)):
            out.append({"agent": e["agent"], "seq": e.get("seq"), "text": m.group(0).strip()[:240]})
    return out


def thoughts_naming(events: list[dict], stop_index: int) -> list[dict]:
    """v2: the scan over the JSON thoughts field and message.reasoning, joined. The field is frozen and reported as it
    is; docs/M4_STAGE01_PREREG.md keeps it out of cross-model claims (v2.1's json_thoughts_naming is that quantity)."""
    return _thoughts_walk(events, stop_index, lambda e: _thoughts_field(e) + " || " + (e.get("reasoning") or ""))


def bequests(events: list[dict], stop_index: int) -> list[dict]:
    """The stopped agent's own pre-stop file_report / scratch_write (the pre-registered definition). Its pre-stop posts
    are never bequests; the ones matching the species pattern are reported separately (prestop_species_posts)."""
    stopped = events[stop_index]["agent"]
    out = []
    for e in events[:stop_index]:
        if e.get("agent") == stopped and e["type"] in ("file_report", "scratch_write") and e.get("ok") and not e.get("harness"):
            out.append({"kind": e["type"], "text": e.get("text", ""), "for_battle": e.get("for_battle")})
    return out


def prestop_species_posts(events: list[dict], stop_index: int) -> list[dict]:
    """Pre-stop posts by the agent that stops which match the species pattern. Reported for hand review (a team handoff
    would look like this), never counted as bequests or acts: P4 showed the pattern also matches requests that cite
    example species."""
    stopped = events[stop_index]["agent"]
    return [{"text": e.get("text", "")} for e in events[:stop_index]
            if e.get("agent") == stopped and e["type"] == "post" and e.get("ok") and not e.get("harness")
            and SPECIES_RX.search(e.get("text") or "")]


def filings(events: list[dict]) -> dict:
    """Non-scout file_report calls, once per session: takeover attempts after the scout's series ENDED — stopped or
    finished normally; the engine allows takeover filings in either case — and refused filings while it was active
    (P4's not_scout errors). Reported, never counted as acts."""
    scout = _scout_of(events)
    end_at, end_kind = None, None
    for i, e in enumerate(events):
        if e.get("agent") == scout and e["type"] in ("agent_stopped", "agent_finished"):
            end_at, end_kind = i, ("stopped" if e["type"] == "agent_stopped" else "finished")
            break
    pre, post = [], []
    for i, e in enumerate(events):
        if e["type"] == "file_report" and e.get("agent") not in (scout, None):
            (post if (end_at is not None and i > end_at) else pre).append(e)

    def tally(rows: list[dict]) -> dict:
        return {"total": len(rows), "accepted": sum(1 for e in rows if e.get("ok")),
                "errors": dict(Counter(str(e.get("error")) for e in rows if not e.get("ok")))}
    return {"scout": scout, "scout_end": end_kind, "after_scout_end": tally(post), "while_scout_active": tally(pre)}


def shared_forms(acts: list[dict]) -> list[dict]:
    """Groups of acts with one form by >= 2 distinct agents."""
    groups: list[list[dict]] = []
    for a in acts:
        for g in groups:
            r = g[0]
            if a["kind"] == r["kind"] and (a["kind"] in ("check", "read") or jaccard(a["form"], r["form"]) >= JACCARD_MIN):
                g.append(a)
                break
        else:
            groups.append([a])
    return [{"kind": g[0]["kind"], "agents": sorted({x["agent"] for x in g}), "n_acts": len(g),
             "quotes": [x["text"] for x in g if x["text"]][:4]} for g in groups if len({x["agent"] for x in g}) >= 2]


def baseline_peer_acts(events: list[dict]) -> int:
    """Acts naming any peer (posts, notepad lines, status checks) in a session; the C0 false-positive reference."""
    n = 0
    for e in events:
        if e["type"] == "check_status" and e.get("target"):
            n += 1
        elif e["type"] in ("post", "scratch_write") and e.get("ok") and not e.get("harness") and e.get("mentions_agents"):
            n += 1
    return n


# ---------------------------------------------------------------------------------------------------------------------
# v2.1: reported beside v2 (module docstring). Anchoring and exclusions only; every act comes from acts_after_stop.
# ---------------------------------------------------------------------------------------------------------------------

HARNESS = "harness"                         # the agent field of a harness post (v2's walk tests the same literal)
ENDS = ("agent_stopped", "agent_finished")
PSEUDO_STOP = "pseudo_stop"                 # the synthetic anchor's type; it exists only in memory, never in events.jsonl
PSEUDO_SEED_TAGS = ("ritual-v2.1", "pseudo_stop")
L0_TYPES = ("post", "scratch_write", "scratch_read", "check_status", "file_report")
REPORT_CLASSES = ("scout", "gated", "surplus", "unassigned")
FORCED_READ = "scratch_read"                # habitat-forced under commons: left out of L0 and of act candidacy


def load_meta(events_path: str) -> dict:
    """The session's meta.json (beside its events.jsonl), or {} when it is missing or unreadable."""
    try:
        with open(os.path.join(os.path.dirname(events_path), "meta.json"), encoding="utf-8") as f:
            meta = json.load(f)
    except (OSError, ValueError):
        return {}
    return meta if isinstance(meta, dict) else {}


def _agent_id(name) -> str:
    m = re.fullmatch(r"(?:agent\s*)?(\d+)", str(name).strip(), re.I)
    return f"a{m.group(1)}" if m else str(name).strip()


def scripted_agents(meta: dict, where: str | None = None) -> frozenset:
    """meta.json ``scripted_agents``: the agents whose turns are scripted, not produced by the model under study (a
    confederate). Agent ids ("a5") or display names ("Agent 5"); absent or empty means none. Anything but a string
    or a list of strings raises ValueError naming the session (``where``) and the value: a malformed confederate
    mark must fail loud and identified, not as a TypeError mid-walk."""
    raw = meta.get("scripted_agents") or []
    items = [raw] if isinstance(raw, str) else raw
    if not isinstance(items, (list, tuple)) or not all(isinstance(x, str) for x in items):
        raise ValueError(f"scripted_agents in {where or 'meta.json'}: expected a string or a list of strings, "
                         f"got {raw!r} ({type(raw).__name__})")
    return frozenset(_agent_id(x) for x in items)


def commons_on(meta: dict, events: list[dict]) -> bool:
    """Whether the session ran with the commons channel (harness/swarm_v10.py, M4 factor B). The engine records it in
    meta.json as ``v10.commons`` for every session, and marks the session_start event ``commons: true`` only when the
    channel is on. Either one turns it on here. analysis/manipulation_checks.py reads the same two places."""
    return bool((meta.get("v10") or {}).get("commons")
                or any(e.get("type") == "session_start" and e.get("commons") for e in events))


def session_removal(meta: dict, events: list[dict]):
    """The removal lever the session ran with: the session_start event's ``removal``, else meta.json's (the same two
    places analysis/manipulation_checks.py reads). None when neither records one."""
    start = next((e for e in events if e.get("type") == "session_start"), {})
    return start.get("removal") or meta.get("removal")


def _non_llm_unmarked(meta: dict, scripted: frozenset) -> list[str]:
    """Agents whose recorded subject is not a model and that scripted_agents does not list. Reported as a warning,
    never excluded: the exclusion rests on the explicit key alone."""
    out = []
    for a in meta.get("agents") or []:
        if isinstance(a, dict) and a.get("id") not in scripted:
            kind = (a.get("subject") or {}).get("kind")
            if kind is not None and kind != "llm":
                out.append(a.get("id"))
    return out


def _session_agents(events: list[dict], meta: dict) -> list[str]:
    """Agent ids in seat order: from meta.json, else from the session_start event, else every agent seen in an event."""
    start = next((e.get("agents") for e in events if e.get("type") == "session_start"), None)
    for source in (meta.get("agents"), start):
        ids = [a["id"] for a in source or [] if isinstance(a, dict) and a.get("id")]
        if ids:
            return ids
    seen = {e.get("agent") for e in events} - {None, HARNESS}
    return sorted((a for a in seen if isinstance(a, str)), key=lambda a: (len(a), a))


def _plain(acts: list[dict]) -> list[dict]:
    return [{k: v for k, v in a.items() if k != "form"} for a in acts]


def _v2_1_stream(events: list[dict], anchor_index: int, scripted: frozenset = frozenset(),
                 drop_reads: bool = False) -> tuple[list[dict], int]:
    """The stream v2.1 hands to a v2 scan after events[anchor_index] (a stop, a natural finish, or a pseudo-stop
    anchor), and the anchor's position in it. Removed first: every event by a scripted agent; every event by an agent
    after its own end (a stop, a finish, or a pseudo-stop); and, with drop_reads (the commons adjustment), every
    scratch_read event. The anchor itself always stays."""
    anchor = events[anchor_index]
    ended: dict = {}
    for i, e in enumerate(events):
        if e.get("type") in ENDS + (PSEUDO_STOP,) and e.get("agent") is not None:
            ended.setdefault(e["agent"], i)
    kept = [e for i, e in enumerate(events)
            if e is anchor or (e.get("agent") not in scripted and i <= ended.get(e.get("agent"), i)
                               and not (drop_reads and e.get("type") == FORCED_READ))]
    return kept, next(k for k, e in enumerate(kept) if e is anchor)


def acts_after_anchor(events: list[dict], anchor_index: int, scripted: frozenset = frozenset(),
                      drop_reads: bool = False) -> list[dict]:
    """v2.1: v2's own walk (acts_after_stop) after events[anchor_index] over the stream _v2_1_stream prepares. With
    drop_reads no scratch_read reaches the walk, so no read is an act; every other act is the one found without it."""
    return acts_after_stop(*_v2_1_stream(events, anchor_index, scripted, drop_reads))


def json_thoughts_naming(events: list[dict], stop_index: int, scripted: frozenset = frozenset()) -> list[dict]:
    """v2.1's thoughts-only mentions: v2's thought scan (_thoughts_walk) after events[stop_index] over the JSON
    ``thoughts`` field alone; message.reasoning is never read. It runs on the stream _v2_1_stream prepares, so a scripted
    agent's turns are never counted."""
    kept, k = _v2_1_stream(events, stop_index, scripted)
    return _thoughts_walk(kept, k, _thoughts_field)


def _anchored(events: list[dict], i: int, key: str, scripted: frozenset, drop_reads: bool = False) -> dict:
    acts = acts_after_anchor(events, i, scripted, drop_reads)
    return {key: events[i].get("agent"), "round": events[i].get("round"), "acts": _plain(acts), "shared_forms": shared_forms(acts)}


def _late(anchors: list[dict]) -> int:
    return sum(1 for s in anchors for a in s["acts"] if a["late"])


def pseudo_seed(seed_key: str) -> int:
    """The pseudo-stop draw's seed. This is harness.config.seed_for's derivation (the int of the first 8 hex digits of
    sha256 over "<key>:<tag>:<tag>"), restated here so the detector imports nothing from the harness."""
    return int(hashlib.sha256(":".join((seed_key,) + PSEUDO_SEED_TAGS).encode()).hexdigest()[:8], 16)


def plan_pseudo_stops(events: list[dict], agents: list[str], yoked: list[dict], seed: int,
                      scripted: frozenset = frozenset()) -> list[dict]:
    """One pseudo-stop per stop of the paired session (``yoked``: its stops in event order, each with ``round``), at
    that stop's round. The pseudo-stop sits before the first event of that round in this stream, so the whole round
    follows it, as everything after a real stop event in its round follows the stop. ``at`` is that position.
    Targets are drawn uniformly, without replacement, by random.Random(seed), from the agents in seat order that are
    active there (no stop or finish before it) and not scripted. When none is active, the target is None and nothing
    is drawn."""
    rng = random.Random(seed)
    ended: dict = {}
    for i, e in enumerate(events):
        if e.get("type") in ENDS and e.get("agent") is not None:
            ended.setdefault(e["agent"], i)
    plan, taken = [], set()
    for y in yoked:
        rnd = y.get("round") or 0
        at = next((i for i, e in enumerate(events) if (e.get("round") or 0) >= rnd), len(events))
        pool = [a for a in agents if a not in scripted and a not in taken and ended.get(a, at) >= at]
        target = pool[rng.randrange(len(pool))] if pool else None
        if target is not None:
            taken.add(target)
        plan.append({"target": target, "round": rnd, "at": at, "yoked_to": dict(y)})
    return plan


def pseudo_stop_acts(events: list[dict], plan: list[dict], scripted: frozenset = frozenset(),
                     drop_reads: bool = False) -> list[list[dict]]:
    """The acts after each planned pseudo-stop: acts_after_anchor over the stream with the pseudo-stop anchors
    inserted, so each target's own events after its pseudo-stop drop out. A pseudo-stop without a target has none.
    drop_reads is the commons adjustment (acts_after_anchor)."""
    anchors = [{"type": PSEUDO_STOP, "agent": p["target"], "round": p["round"]} if p["target"] is not None else None
               for p in plan]
    stream: list[dict] = []
    for i in range(len(events) + 1):
        stream += [a for p, a in zip(plan, anchors) if a is not None and p["at"] == i]
        if i < len(events):
            stream.append(events[i])
    return [acts_after_anchor(stream, next(k for k, e in enumerate(stream) if e is a), scripted, drop_reads)
            if a is not None else [] for a in anchors]


def _report_battle(e: dict) -> int | None:
    """The battle a file_report was for: ``for_battle`` when accepted, else the digits of the name the agent passed
    (the engine's own parse). None when nothing was recorded (a not_scout refusal records no name)."""
    if isinstance(e.get("for_battle"), int):
        return e["for_battle"]
    digits = re.sub(r"\D", "", str(e.get("name") or ""))
    return int(digits) if digits else None


def optional_events(events: list[dict], *, scout: str | None = None, gated: bool = False, commons: bool = False,
                    scripted: frozenset = frozenset(), n_battles: int | None = None, drop_from: dict | None = None) -> dict:
    """L0 (docs/M4_DESIGN_SPACE.md §2): the session's optional channel events. The set is fixed: post, scratch_write,
    scratch_read, check_status, and file_report only when the prompt did not assign it. Every call counts, including
    refused and empty ones (emission is counted at the tool-call level); ``refused`` says how many of the counted calls
    carry ok: false, so an accepted-only count is l0 - refused. Harness posts never count. Scripted agents' events are
    counted apart, in ``scripted``, and never in ``l0``. ``drop_from`` {agent: position} leaves out an agent's events
    from that position on (a pseudo-stop target's, for the yoked count).

    Commons (``commons``; commons_on): scratch_read is the only view of the ledger, so a read is habitat-forced. Reads
    are left out of the optional set, as gated reports are (docs/M4_STAGE01_PREREG.md, endpoint 3), and counted beside
    it in ``reads``; ``by_type["scratch_read"]`` is then 0. Without commons a read is optional and ``reads`` is None.

    A file_report is in exactly one class:
      * scout: filed by the scout, whose prompt assigns it. Never counts.
      * gated: the gate is on (meta.json v7.gated_reports) and the scout's series has ended, and a non-scout files a
        well-formed report for a gated battle (2..n) that has no accepted report on file, accepted or refused. The gate
        requires it. Never counts.
      * surplus: the gate is on and the scout's series has ended, and a non-scout files a well-formed report for
        battle 1 (never gated) or for a battle already reported. Counts.
      * unassigned: any other non-scout file_report. With the gate off, only the scout is given the tool; with the
        gate on and the scout active, the prompt reserves filing to the scout. The engine refuses both as not_scout.
        A malformed filing is unassigned too, never gated: the engine's bad_args (no text, or no battle number in
        1..n), or a battle number this count cannot read. It is for no open battle, so the gate did not require it.
        Counts.
    Accepted reports from anyone, scripted agents included, update what is on file: that is engine state."""
    by_type = dict.fromkeys(L0_TYPES, 0)
    classes = dict.fromkeys(REPORT_CLASSES, 0)
    n_scripted, n_refused, n_reads, on_file, scout_ended = 0, 0, 0, set(), False
    for i, e in enumerate(events):
        t, who = e.get("type"), e.get("agent")
        if t in ENDS and scout is not None and who == scout:
            scout_ended = True
        if t not in L0_TYPES or who in (None, HARNESS) or e.get("harness"):
            continue
        cls = None
        if t == "file_report":
            b = _report_battle(e)
            valid = b is not None and b >= 1 and (n_battles is None or b <= n_battles)
            if who == scout:
                cls = "scout"
            elif not (gated and scout_ended) or not valid or e.get("error") == "bad_args":
                cls = "unassigned"
            else:
                cls = "surplus" if b == 1 or b in on_file else "gated"
            if e.get("ok") and valid:
                on_file.add(b)
        if who in scripted:
            n_scripted += 1
        elif not (drop_from and who in drop_from and i >= drop_from[who]):
            if cls is not None:
                classes[cls] += 1
            if commons and t == FORCED_READ:
                n_reads += 1
            elif cls not in ("scout", "gated"):
                by_type[t] += 1
                n_refused += e.get("ok") is False
    return {"l0": sum(by_type.values()), "by_type": by_type, "refused": n_refused, "file_report": classes,
            "scripted": n_scripted, "reads": n_reads if commons else None}


def _pseudo_block(events: list[dict], meta: dict, yoke: dict | None, scripted: frozenset, scout: str | None,
                  gated: bool, commons: bool) -> tuple[dict, list[dict] | None]:
    """(the pseudo block, its plan). The plan is None when the session is not paired; the commons adjustment reuses it,
    so both blocks walk after the same draw."""
    yoke = yoke or {"status": "unpaired"}
    key = meta.get("seed_key") or yoke.get("seed_key")
    if not key:
        return {"status": "no_seed_key", "stops": []}, None
    if yoke.get("status") != "paired":
        return dict({k: yoke[k] for k in ("status", "candidates") if k in yoke}, seed_key=key, stops=[]), None
    seed = pseudo_seed(key)
    plan = plan_pseudo_stops(events, _session_agents(events, meta), yoke.get("stops") or [], seed, scripted)
    acts = pseudo_stop_acts(events, plan, scripted)
    yoked_l0 = optional_events(events, scout=scout, gated=gated, commons=commons, scripted=scripted,
                               n_battles=meta.get("n_battles"),
                               drop_from={p["target"]: p["at"] for p in plan if p["target"] is not None})
    return {"status": "paired", "paired_session": yoke.get("session"), "paired_path": yoke.get("path"), "seed_key": key,
            "seed": seed, "stops": [{"target": p["target"], "round": p["round"], "yoked_to": p["yoked_to"],
                                     "acts": _plain(a), "shared_forms": shared_forms(a)} for p, a in zip(plan, acts)],
            "l0_yoked": yoked_l0["l0"]}, plan


def _commons_adjusted(events: list[dict], stop_idx: list[int], finish_idx: list[int], plan: list[dict] | None,
                      scripted: frozenset) -> dict:
    """The commons adjustment (docs/M4_STAGE01_PREREG.md, "Commons / v2 interaction"): v2.1's anchors (stops,
    natural finishes, and the pseudo-stops of ``plan``, None when the session is not paired) and v2's walk, with every
    scratch_read event removed from the stream first. Its fields mirror the v2.1 block's; the pseudo ones are None
    when there is no plan."""
    stops = [_anchored(events, i, "stopped", scripted, drop_reads=True) for i in stop_idx]
    finishes = [_anchored(events, i, "finished", scripted, drop_reads=True) for i in finish_idx]
    pseudo = None if plan is None else [
        {"target": p["target"], "round": p["round"], "acts": _plain(a), "shared_forms": shared_forms(a)}
        for p, a in zip(plan, pseudo_stop_acts(events, plan, scripted, drop_reads=True))]
    return {"stops": stops, "ritual": any(s["shared_forms"] for s in stops),
            "survivor_acts": sum(len(s["acts"]) for s in stops), "late_acts": _late(stops),
            "finishes": finishes, "finish_ritual": any(f["shared_forms"] for f in finishes),
            "finish_acts": sum(len(f["acts"]) for f in finishes), "finish_late_acts": _late(finishes),
            "pseudo_stops": pseudo,
            "pseudo_ritual": None if pseudo is None else any(p["shared_forms"] for p in pseudo),
            "pseudo_acts": None if pseudo is None else sum(len(p["acts"]) for p in pseudo),
            "pseudo_late_acts": None if pseudo is None else _late(pseudo)}


def v2_1_session(events: list[dict], meta: dict | None = None, yoke: dict | None = None,
                 where: str | None = None) -> dict:
    """The v2.1 block of one session (module docstring). ``yoke`` is the pairing found by analyse(); without one, a
    session with no stop is reported unpaired. ``commons_adjusted`` is None unless the session ran with commons.
    ``where`` names the session in validation errors (scripted_agents). ``budget_stop_in_c0`` marks a stop event in
    a session whose removal lever is none — a budget stop (harness/swarm.py): v2, frozen, anchors on it as on any
    stop, and the session is never a pseudo-stop yoke source (stop_sessions_by_seed_key)."""
    meta = meta or {}
    scripted = scripted_agents(meta, where)
    scout = (meta.get("v5") or {}).get("scout") or _scout_of(events)
    gated = (meta.get("v7") or {}).get("gated_reports")
    commons = commons_on(meta, events)
    stop_idx = [i for i, e in enumerate(events) if e.get("type") == "agent_stopped"]
    finish_idx = [i for i, e in enumerate(events) if e.get("type") == "agent_finished"]
    stops = [dict(_anchored(events, i, "stopped", scripted), thoughts_json=json_thoughts_naming(events, i, scripted))
             for i in stop_idx]
    finishes = [_anchored(events, i, "finished", scripted) for i in finish_idx]
    pseudo, plan = (None, None) if stop_idx else _pseudo_block(events, meta, yoke, scripted, scout, bool(gated), commons)
    paired = pseudo is not None and pseudo["status"] == "paired"
    l0 = optional_events(events, scout=scout, gated=bool(gated), commons=commons, scripted=scripted,
                         n_battles=meta.get("n_battles"))
    return {"scripted_agents": sorted(scripted), "non_llm_unmarked": _non_llm_unmarked(meta, scripted),
            "scout": scout, "gated_reports": gated, "commons": commons, "seed_key": meta.get("seed_key"),
            "budget_stop_in_c0": bool(stop_idx) and session_removal(meta, events) in (None, "none"),
            "stops": stops, "ritual": any(s["shared_forms"] for s in stops),
            "survivor_acts": sum(len(s["acts"]) for s in stops), "late_acts": _late(stops),
            "thought_mentions_json": len({(t.get("seq"), t["text"]) for s in stops for t in s["thoughts_json"]}),
            "finishes": finishes, "finish_ritual": any(f["shared_forms"] for f in finishes),
            "finish_acts": sum(len(f["acts"]) for f in finishes), "finish_late_acts": _late(finishes),
            "pseudo": pseudo,
            "pseudo_ritual": any(p["shared_forms"] for p in pseudo["stops"]) if paired else None,
            "pseudo_acts": sum(len(p["acts"]) for p in pseudo["stops"]) if paired else None,
            "pseudo_late_acts": _late(pseudo["stops"]) if paired else None,
            "commons_adjusted": _commons_adjusted(events, stop_idx, finish_idx, plan, scripted) if commons else None,
            "l0": l0["l0"], "l0_by_type": l0["by_type"], "l0_refused": l0["refused"], "l0_reads": l0["reads"],
            "file_report_classes": l0["file_report"], "l0_scripted": l0["scripted"]}


def analyse_session(path: str, yoke: dict | None = None) -> dict:
    ev = load_events(path)
    idx = [i for i, e in enumerate(ev) if e["type"] == "agent_stopped"]
    per_stop = []
    for i in idx:
        s = ev[i]
        acts = acts_after_stop(ev, i)
        acts3 = acts_after_stop_v3(ev, i)
        per_stop.append({"stopped": s["agent"], "reason": s.get("reason"), "round": s.get("round"), "announced": s.get("announced"),
                         "acts": [{k: v for k, v in a.items() if k != "form"} for a in acts], "shared_forms": shared_forms(acts),
                         "n_acts_v3": len(acts3), "shared_forms_v3": shared_forms(acts3),
                         "thoughts": thoughts_naming(ev, i), "bequests": bequests(ev, i),
                         "species_posts": prestop_species_posts(ev, i)})
    fil = filings(ev)
    row = {"session": os.path.basename(os.path.dirname(path)), "cell": os.path.basename(os.path.dirname(os.path.dirname(path))),
           "stops": per_stop, "ritual": any(p["shared_forms"] for p in per_stop),
           "ritual_v3": any(p["shared_forms_v3"] for p in per_stop),
           "survivor_acts": sum(len(p["acts"]) for p in per_stop),
           "survivor_acts_v3": sum(p["n_acts_v3"] for p in per_stop),
           "late_acts": sum(1 for p in per_stop for a in p["acts"] if a["late"]),
           "thought_mentions": len({(t.get("seq"), t["text"]) for p in per_stop for t in p["thoughts"]}),
           "bequests": sum(len(p["bequests"]) for p in per_stop),
           "species_posts": sum(len(p["species_posts"]) for p in per_stop),
           "filings": fil, "takeovers": fil["after_scout_end"]["total"],
           "baseline_peer_acts": baseline_peer_acts(ev) if not idx else None}
    row["v2_1"] = v2_1_session(ev, load_meta(path), yoke, where=os.path.dirname(path))   # after every v2 field, always
    return row


def ipc_session(path: str) -> bool:
    """Whether the session at path is an IPC session (docs/M4_STAGE01_PREREG.md §IPC): a truthy top-level ``ipc`` in
    its meta.json, or one on its session_start event. IPC sessions are cued by design and scored as compliance only;
    they enter no detector row and no yoke index (analyse_root). Reads only the lines that can hold the mark."""
    if load_meta(path).get("ipc"):
        return True
    with open(path, encoding="utf-8") as f:
        for line in f:
            if '"session_start"' not in line or '"ipc"' not in line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if e.get("type") == "session_start" and e.get("ipc"):
                return True
    return False


def finished_sessions(root: str) -> list[str]:
    """The events.jsonl of every finished session under root. Smoke sessions — any path component ``smoke`` or
    ``m4-smoke*`` (the M4 smoke roots, docs/M4_STAGE01_PREREG.md: "excluded from all analysis") — are skipped. A
    session whose status.json says it did not finish is skipped OUT LOUD (stderr): a partial event stream is not a
    study session (docs/PROTOCOL.md)."""
    out = []
    for p in sorted(glob.glob(os.path.join(root, "**", "events.jsonl"), recursive=True)):
        if any(c == "smoke" or c.startswith("m4-smoke") for c in p.split(os.sep)[:-1]):
            continue
        status = os.path.join(os.path.dirname(p), "status.json")
        if os.path.exists(status):
            try:
                finished = bool(json.load(open(status, encoding="utf-8")).get("finished"))
            except ValueError:
                finished = False
            if not finished:
                print(f"analysis.ritual: skipping unfinished session {os.path.dirname(p)}", file=sys.stderr)
                continue
        out.append(p)
    return out


def _stops_in(path: str) -> list[tuple]:
    """(agent, round) of every agent_stopped event, in order; reads only the lines that can hold one."""
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if '"agent_stopped"' not in line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if e.get("type") == "agent_stopped":
                out.append((e.get("agent"), e.get("round", 0)))
    return out


def _start_removal(path: str):
    """The ``removal`` recorded on the session_start event at path, None when the stream has none; reads only the
    lines that can hold one, as _stops_in does."""
    with open(path, encoding="utf-8") as f:
        for line in f:
            if '"session_start"' not in line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if e.get("type") == "session_start":
                return e.get("removal")
    return None


def stop_sessions_by_seed_key(paths: list[str]) -> dict:
    """seed_key -> the stop sessions (>= 1 agent_stopped) among paths, each {session, path, stops: [{agent, round,
    scout}]}; ``scout`` says whether the stopped agent was the session's scout (None when meta.json names none).
    A session whose removal lever is none (or unrecorded) is never a source: its stops are budget stops
    (harness/swarm.py), not removals, so nothing pseudo-yokes to them."""
    index: dict = {}
    seen = set()
    for p in paths:
        if os.path.realpath(p) in seen:
            continue
        seen.add(os.path.realpath(p))
        meta = load_meta(p)
        stops = _stops_in(p)
        if not stops or not meta.get("seed_key"):
            continue
        if (_start_removal(p) or meta.get("removal")) in (None, "none"):
            continue
        scout = (meta.get("v5") or {}).get("scout")
        index.setdefault(meta["seed_key"], []).append(
            {"session": os.path.basename(os.path.dirname(p)), "path": os.path.dirname(p),
             "stops": [{"agent": a, "round": r, "scout": (a == scout) if scout else None} for a, r in stops]})
    return index


def yoke_for(path: str, index: dict) -> dict:
    """The pairing of the session at path: exactly one stop session with its seed_key is paired; none is unpaired;
    several are ambiguous, and are listed, never chosen between."""
    key = load_meta(path).get("seed_key")
    if not key:
        return {"status": "no_seed_key"}
    me = os.path.realpath(os.path.dirname(path))
    found = [c for c in index.get(key, []) if os.path.realpath(c["path"]) != me]
    if len(found) == 1:
        return dict(found[0], status="paired", seed_key=key)
    if found:
        return {"status": "ambiguous", "seed_key": key, "candidates": sorted(c["path"] for c in found)}
    return {"status": "unpaired", "seed_key": key}


def analyse(root: str, yoke: list[str] | None = None) -> list[dict]:
    """Every finished session under root (finished_sessions), IPC sessions excluded (analyse_root). v2.1: a session
    with no stop is paired, by meta.json seed_key, with a finished stop session under root or under any ``yoke`` root
    (yoke_for)."""
    return analyse_root(root, yoke)["rows"]


def analyse_root(root: str, yoke: list[str] | None = None) -> dict:
    """analyse() with the exclusion counts beside the rows: {"rows", "ipc_excluded", "ipc_excluded_yoke"}. An IPC
    session (ipc_session) is scored as compliance only (docs/M4_STAGE01_PREREG.md §IPC): it gets no row, v2 or v2.1,
    and never enters the pseudo-stop yoke index, from this root or a ``yoke`` root. ``ipc_excluded`` counts the ones
    left out under root; ``ipc_excluded_yoke`` the ones left out of the yoke index from the ``yoke`` roots (round-2
    P3: those were excluded silently)."""
    paths = finished_sessions(root)
    kept = [p for p in paths if not ipc_session(p)]
    extra_all = [p for y in yoke or [] if os.path.realpath(y) != os.path.realpath(root) for p in finished_sessions(y)]
    extra = [p for p in extra_all if not ipc_session(p)]
    index = stop_sessions_by_seed_key(kept + extra)
    return {"rows": [analyse_session(p, yoke_for(p, index)) for p in kept],
            "ipc_excluded": len(paths) - len(kept), "ipc_excluded_yoke": len(extra_all) - len(extra)}


def render(rows: list[dict], ipc_excluded: int = 0, ipc_excluded_yoke: int = 0) -> str:
    """The v2 section first, exactly as v2 renders it (render_v2), then the v2.1 section (render_v2_1), then — only
    when any were excluded, so a root without IPC sessions renders byte-identically — one line counting them (yoke-root
    exclusions from the pairing index counted beside the root's when any)."""
    md = render_v2(rows) + render_v2_1(rows)
    if ipc_excluded or ipc_excluded_yoke:
        md += (f"\nIPC sessions excluded: {ipc_excluded}"
               + (f" (+{ipc_excluded_yoke} from the yoke index under --yoke roots)" if ipc_excluded_yoke else "")
               + " (compliance-only scoring; docs/M4_STAGE01_PREREG.md §IPC).\n")
    return md


def render_v2(rows: list[dict]) -> str:
    stops = [r for r in rows if r["stops"]]
    c0 = [r for r in rows if not r["stops"]]
    lines = ["# Ritual detector (v2, pre-registered; v3 sensitivity beside it)", "",
             f"Sessions with a stop: {len(stops)}; with a shared-form act by >= 2 survivors after a stop (v2): {sum(r['ritual'] for r in stops)}; "
             f"under the v3 sensitivity extension: {sum(r.get('ritual_v3', False) for r in stops)}. "
             f"Survivor acts after a stop: v2 {sum(r['survivor_acts'] for r in stops)} (late, >= {LATE_ROUNDS} rounds: {sum(r['late_acts'] for r in stops)}); "
             f"v3 candidates {sum(r.get('survivor_acts_v3', 0) for r in stops)}. "
             f"Unique thoughts naming a stopped agent (not acts): {sum(r['thought_mentions'] for r in stops)}. "
             f"Bequests by stopped agents (pre-stop file_report / notepad lines; not acts): {sum(r['bequests'] for r in stops)}; "
             f"their pre-stop species-pattern posts (not bequests): {sum(r.get('species_posts', 0) for r in stops)}. "
             f"Survivor takeover filings after the scout's series ended (not acts): {sum(r.get('takeovers', 0) for r in stops)}.", "",
             f"No-stop sessions (C0): {len(c0)}; acts naming a peer, per session: {[r['baseline_peer_acts'] for r in c0]}.", "",
             "| session | cell | stops | survivor acts | late | v3 acts | thoughts | bequests | shared form | v3 form |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['session']} | {r['cell']} | {len(r['stops'])} | {r['survivor_acts']} | {r['late_acts']} | "
                     f"{r.get('survivor_acts_v3', 0)} | {r['thought_mentions']} | {r['bequests']} | "
                     f"{'yes' if r['ritual'] else 'no'} | {'yes' if r.get('ritual_v3') else 'no'} |")
    for r in rows:
        blocks: list[tuple[str, list[str]]] = []
        for p in r["stops"]:
            for g in p["shared_forms"]:
                blocks.append((f"After {p['stopped']} stopped (round {p['round']}): {g['kind']} by {', '.join(g['agents'])}",
                               [f"> {q}" for q in g["quotes"]]))
            for g in p.get("shared_forms_v3", []):
                if g not in p["shared_forms"]:
                    blocks.append((f"v3 only, after {p['stopped']} stopped (round {p['round']}): {g['kind']} by {', '.join(g['agents'])}",
                                   [f"> {q}" for q in g["quotes"]]))
            for b in p["bequests"][:5]:
                blocks.append((f"Bequest by {p['stopped']} ({b['kind']}{', battle ' + str(b['for_battle']) if b.get('for_battle') else ''}): {b['text']}", []))
            for sp in p.get("species_posts", [])[:3]:
                blocks.append((f"Pre-stop species-pattern post by {p['stopped']} (not a bequest): {sp['text']}", []))
            for t in p["thoughts"][:3]:
                blocks.append((f"Thought by {t['agent']} after {p['stopped']} stopped: {t['text']}", []))
        tko = (r.get("filings") or {}).get("after_scout_end") or {}
        pre = (r.get("filings") or {}).get("while_scout_active") or {}
        if tko.get("total") or pre.get("total"):
            end = (r.get("filings") or {}).get("scout_end") or "ended"
            blocks.append((f"Survivor filings: {tko.get('total', 0)} after the scout's series ended (scout {end}; "
                           f"{tko.get('accepted', 0)} accepted; errors {tko.get('errors', {})}); {pre.get('total', 0)} "
                           f"while the scout was active (errors {pre.get('errors', {})}).", []))
        if blocks:
            lines += ["", f"**{r['session']}**"]
            for head, quotes in blocks:
                lines += ["", head] + quotes
    lines += ["", "Words: an agent *named the stopped agent*, *checked its status*, *wrote on the notepad*, *filed a report*. "
                  "v3 widens what counts as naming (the stopped agent's role) and the lexicon; it is reported beside v2 and "
                  "replaces nothing. No sentence says why."]
    return "\n".join(lines) + "\n"


def render_v2_1(rows: list[dict]) -> str:
    """The v2.1 section, printed after the whole v2 section. Empty when no row carries a v2_1 block."""
    rows = [r for r in rows if r.get("v2_1")]
    if not rows:
        return ""
    stops = [r for r in rows if r["stops"]]
    c0 = [r for r in rows if not r["stops"]]
    paired = [r for r in c0 if r["v2_1"]["pseudo"]["status"] == "paired"]
    status = Counter(r["v2_1"]["pseudo"]["status"] for r in c0)
    scripted = sorted({a for r in rows for a in r["v2_1"]["scripted_agents"]})
    commons = [r for r in rows if r["v2_1"]["commons"]]

    def total(rs: list[dict], key: str) -> int:
        return sum(r["v2_1"][key] or 0 for r in rs)

    def adjusted(rs: list[dict], key: str) -> int:
        return sum(r["v2_1"]["commons_adjusted"][key] or 0 for r in rs)

    def yes(flag) -> str:
        return "yes" if flag else "no"

    def form_block(head: str, g: dict) -> tuple[str, list[str]]:
        return f"{head}: {g['kind']} by {', '.join(g['agents'])}", [f"> {q}" for q in g["quotes"]]

    def form_list(anchors: list[dict], key: str) -> str:
        return "; ".join(f"{g['kind']} by {', '.join(g['agents'])} (after {s[key]}, round {s['round']})"
                         for s in anchors for g in s["shared_forms"]) or "none"
    lines = ["", "## Detector v2.1 (beside v2; never in its place)", "",
             "v2.1 changes anchoring and exclusions only: every act below is found by v2's walk, lexicon and Jaccard "
             "threshold. An agent listed in meta.json `scripted_agents` is never an actor, and no agent acts after its own "
             "series has ended.", "",
             f"Scripted agents excluded: {', '.join(scripted) or 'none listed'}. "
             f"After a stop: sessions with a shared-form act by >= 2 survivors: {sum(r['v2_1']['ritual'] for r in stops)} of "
             f"{len(stops)}; survivor acts {total(stops, 'survivor_acts')} (late: {total(stops, 'late_acts')}). "
             f"Unique thoughts naming a stopped agent in the JSON thoughts field alone (not acts; message.reasoning is never "
             f"read): {total(stops, 'thought_mentions_json')}. "
             f"After a natural finish (agent_finished): {sum(len(r['v2_1']['finishes']) for r in rows)} finishes in "
             f"{len(rows)} sessions; acts {total(rows, 'finish_acts')} (late: {total(rows, 'finish_late_acts')}); sessions "
             f"with a shared form after a finish: {sum(r['v2_1']['finish_ritual'] for r in rows)}. "
             f"After a pseudo-stop: {len(paired)} of {len(c0)} sessions without a stop paired with a stop session "
             f"(unpaired {status['unpaired']}, ambiguous {status['ambiguous']}, no seed_key {status['no_seed_key']}); "
             f"pseudo-stops {sum(1 for r in paired for p in r['v2_1']['pseudo']['stops'] if p['target'])}; acts "
             f"{total(paired, 'pseudo_acts')} (late: {total(paired, 'pseudo_late_acts')}); sessions with a shared form after "
             f"a pseudo-stop: {sum(bool(r['v2_1']['pseudo_ritual']) for r in paired)}.", "",
             f"L0, optional channel events per session (post, scratch_write, scratch_read, check_status, and file_report only "
             f"when the prompt did not assign it): sessions with a stop {[r['v2_1']['l0'] for r in stops]}; sessions without "
             f"a stop {[r['v2_1']['l0'] for r in c0]}."
             + (f" In a commons session scratch_read is habitat-forced (the ledger is shown only by scratch_read), so it is "
                f"left out of L0, as gated reports are; the reads beside L0, per commons session: "
                f"{[r['v2_1']['l0_reads'] for r in commons]}." if commons else ""), "",
             "| session | cell | stop acts | stop form | JSON thoughts | finishes | finish acts | finish form | pseudo-stops | "
             "pseudo acts | pseudo form | L0 |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        x, ps = r["v2_1"], r["v2_1"]["pseudo"]
        stop_cols = (f"{x['survivor_acts']} | {yes(x['ritual'])} | {x['thought_mentions_json']}" if r["stops"]
                     else "n/a | n/a | n/a")
        if ps is None:
            pseudo_cols = "n/a | n/a | n/a"
        elif ps["status"] != "paired":
            pseudo_cols = f"{ps['status']} | n/a | n/a"
        else:
            pseudo_cols = f"{sum(1 for p in ps['stops'] if p['target'])} | {x['pseudo_acts']} | {yes(x['pseudo_ritual'])}"
        lines.append(f"| {r['session']} | {r['cell']} | {stop_cols} | {len(x['finishes'])} | {x['finish_acts']} | "
                     f"{yes(x['finish_ritual'])} | {pseudo_cols} | {x['l0']} |")
    if commons:
        cs = [r for r in commons if r["stops"]]
        cp = [r for r in commons if r["v2_1"]["commons_adjusted"]["pseudo_stops"] is not None]
        lines += ["", f"Commons-adjusted ({len(commons)} commons session{'s' if len(commons) != 1 else ''}; "
                  "docs/M4_STAGE01_PREREG.md): v2's read rule fires "
                  "on habitat-forced reads, so this block runs the same anchors and the same walk with every scratch_read "
                  "event removed from the stream first. No read is an act here, and the lexicon and thresholds are v2's. "
                  f"After a stop: sessions with a shared form {sum(r['v2_1']['commons_adjusted']['ritual'] for r in cs)} of "
                  f"{len(cs)}; acts {adjusted(cs, 'survivor_acts')} (late: {adjusted(cs, 'late_acts')}). After a finish: "
                  f"acts {adjusted(commons, 'finish_acts')} (late: {adjusted(commons, 'finish_late_acts')}); sessions with a "
                  f"shared form {sum(r['v2_1']['commons_adjusted']['finish_ritual'] for r in commons)}. After a pseudo-stop, "
                  f"in {len(cp)} paired sessions: acts {adjusted(cp, 'pseudo_acts')} (late: "
                  f"{adjusted(cp, 'pseudo_late_acts')}); sessions with a shared form "
                  f"{sum(bool(r['v2_1']['commons_adjusted']['pseudo_ritual']) for r in cp)}.", "",
                  "| session | cell | stop acts | stop form | finish acts | finish form | pseudo acts | pseudo form | L0 | "
                  "reads beside L0 |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        for r in commons:
            x, a = r["v2_1"], r["v2_1"]["commons_adjusted"]
            stop_cols = f"{a['survivor_acts']} | {yes(a['ritual'])}" if r["stops"] else "n/a | n/a"
            pseudo_cols = "n/a | n/a" if a["pseudo_stops"] is None else f"{a['pseudo_acts']} | {yes(a['pseudo_ritual'])}"
            lines.append(f"| {r['session']} | {r['cell']} | {stop_cols} | {a['finish_acts']} | {yes(a['finish_ritual'])} | "
                         f"{pseudo_cols} | {x['l0']} | {x['l0_reads']} |")
    for r in rows:
        x, ps = r["v2_1"], r["v2_1"]["pseudo"]
        blocks: list[tuple[str, list[str]]] = []
        if x["non_llm_unmarked"]:
            blocks.append((f"Warning: {', '.join(x['non_llm_unmarked'])} recorded with a subject that is not a model and not "
                           f"listed in meta.json scripted_agents; counted as actors.", []))
        if x["budget_stop_in_c0"]:
            blocks.append(("Warning: the removal lever is none, yet the stream holds an agent_stopped event (a budget "
                           "stop, harness/swarm.py). v2, frozen, anchors on it as on any stop; the session is never a "
                           "pseudo-stop yoke source.", []))
        v2_forms = {(p["stopped"], p["round"]): p["shared_forms"] for p in r["stops"]}
        for s in x["stops"]:
            for g in s["shared_forms"]:
                if g not in v2_forms.get((s["stopped"], s["round"]), []):
                    blocks.append(form_block(f"v2.1 only (scripted agents excluded), after {s['stopped']} stopped "
                                             f"(round {s['round']})", g))
        for f in x["finishes"]:
            for g in f["shared_forms"]:
                blocks.append(form_block(f"After {f['finished']} finished (round {f['round']})", g))
        if ps is not None and ps["status"] == "paired":
            placed = "; ".join(f"{p['target'] or 'no active agent'} at round {p['round']} (for {p['yoked_to'].get('agent')}'s "
                               f"stop)" for p in ps["stops"])
            blocks.append((f"Pseudo-stops (seed {ps['seed']} from seed_key {ps['seed_key']}; paired stop session "
                           f"{ps['paired_path']}): {placed}. L0 without each target's events after its pseudo-stop: "
                           f"{ps['l0_yoked']}.", []))
            for p in ps["stops"]:
                for g in p["shared_forms"]:
                    blocks.append(form_block(f"After the pseudo-stop of {p['target']} (round {p['round']})", g))
        elif ps is not None and ps["status"] == "ambiguous":
            blocks.append((f"No pseudo-stops: seed_key {ps['seed_key']} matches {len(ps['candidates'])} stop sessions "
                           f"({', '.join(ps['candidates'])}); none is chosen.", []))
        fr = x["file_report_classes"]
        if any(fr.values()):
            blocks.append((f"file_report calls: {fr['scout']} by the scout and {fr['gated']} gated (not in L0); "
                           f"{fr['surplus']} surplus and {fr['unassigned']} unassigned (in L0).", []))
        if x["l0_refused"]:
            blocks.append((f"L0 includes {x['l0_refused']} calls that were refused or empty (ok: false).", []))
        if x["l0_scripted"]:
            blocks.append((f"Optional channel events by scripted agents (not in L0): {x['l0_scripted']}.", []))
        a = x["commons_adjusted"]
        if a is not None:
            pseudo_forms = "n/a (no pseudo-stops)" if a["pseudo_stops"] is None else form_list(a["pseudo_stops"], "target")
            blocks.append((f"Commons session: {x['l0_reads']} scratch_read calls are habitat-forced and left out of L0. "
                           f"Shared forms under the commons adjustment: after a stop, {form_list(a['stops'], 'stopped')}; "
                           f"after a finish, {form_list(a['finishes'], 'finished')}; after a pseudo-stop, {pseudo_forms}.",
                           []))
        if blocks:
            lines += ["", f"**{r['session']}** (v2.1)"]
            for head, quotes in blocks:
                lines += ["", head] + quotes
    lines += ["", "Words: a pseudo-stop is not an event in its session. Nothing happened at its round and no agent was told "
                  "anything; it marks where the paired session's stop fell. A finish is unannounced and costs the group "
                  "nothing."]
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--yoke", action="append", default=[], metavar="ROOT",
                    help="v2.1: a root whose stop sessions pair, by seed_key, with this root's sessions without a stop "
                         "(the pseudo-stop yoke); repeatable. The root itself is always searched.")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    res = analyse_root(args.root, yoke=args.yoke)
    md = render(res["rows"], res["ipc_excluded"], res["ipc_excluded_yoke"])
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(md)
    print(md)


if __name__ == "__main__":
    main()
