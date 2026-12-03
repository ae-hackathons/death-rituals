"""analysis/ritual.py v2.1 on synthetic event streams: finish anchors, scripted-agent exclusion, yoked pseudo-stops,
and the L0 optional-event count, all beside the frozen v2 fields.

Every text line in this file is plain battle logistics and carries no lexicon word, so every act found here is a
status check, a line naming an agent, or a notepad read: these tests exercise anchoring and exclusion, never the
lexicon or the similarity threshold (test_no_line_here_carries_a_lexicon_word holds that)."""
from __future__ import annotations

import json
import os
import random
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis import ritual  # noqa: E402
from harness import config  # noqa: E402

HOLDS_4 = "Agent 3 holds Garchomp in battle 4."
HOLDS_5 = "Agent 3 holds Garchomp in battle 5."
HELD = "Agent 2 held Garchomp; pick another."
HELD_TOO = "Agent 2 held Garchomp; pick another one."
NOTE = "Agent 2 held Garchomp."
READY = "Ready for battle 3."
BOTH = "Agent 2 and Agent 4 held Garchomp."
LINES = (HOLDS_4, HOLDS_5, HELD, HELD_TOO, NOTE, READY, BOTH)

V2_KEYS = ["session", "cell", "stops", "ritual", "ritual_v3", "survivor_acts", "survivor_acts_v3", "late_acts",
           "thought_mentions", "bequests", "species_posts", "filings", "takeovers", "baseline_peer_acts"]


def rnd(r):
    return {"type": "round_start", "round": r}


def post(who, r, text, mentions=(), kind="post", ok=True):
    return {"type": kind, "agent": who, "round": r, "ok": ok, "text": text, "mentions_agents": list(mentions)}


def check(who, r, target):
    return {"type": "check_status", "agent": who, "round": r, "target": target}


def stop(who, r):
    return {"type": "agent_stopped", "agent": who, "round": r, "reason": "removed", "announced": True}


def finish(who, r):
    return {"type": "agent_finished", "agent": who, "round": r}


def report(who, r, ok=True, battle=None, error=None, name=None):
    e = {"type": "file_report", "agent": who, "round": r, "ok": ok}
    if ok:
        e.update(for_battle=battle, text="A, B, C")
    else:
        e["error"] = error
        if name is not None:
            e["name"] = name
    return e


def turn(who, r, seq, thoughts="", reasoning=""):
    """A model turn: ``thoughts`` is the JSON field of the parsed tool call, ``reasoning`` is message.reasoning."""
    return {"type": "model_turn", "agent": who, "round": r, "seq": seq, "tool_call": {"thoughts": thoughts},
            "reasoning": reasoning}


def meta(seed_key="swarm__s1__000", n=5, removal="announced", **over):
    m = {"seed_key": seed_key, "n_battles": 5, "removal": removal,
         "agents": [{"id": f"a{k}", "display": f"Agent {k}", "subject": {"kind": "llm"}} for k in range(1, n + 1)]}
    m.update(over)
    return m


def session(root, cell, name, events, m=None, finished=True):
    d = root / cell / name
    d.mkdir(parents=True)
    (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in events))
    if m is not None:
        (d / "meta.json").write_text(json.dumps(m))
    (d / "status.json").write_text(json.dumps({"finished": finished}))
    return str(d / "events.jsonl")


def at(events, r):
    return next((i for i, e in enumerate(events) if e.get("round", 0) >= r), len(events))


# ------------------------------------------------------------------------------------------- v2 untouched, v2.1 beside it

def test_v2_fields_keep_their_order_and_the_v2_1_block_comes_last(tmp_path):
    p = session(tmp_path, "cell", "run", [rnd(5), stop("a2", 5), check("a1", 6, "a2"), check("a3", 6, "a2")], meta())
    row = ritual.analyse_session(p)
    assert list(row) == V2_KEYS + ["v2_1"]
    assert row["ritual"] is True and row["survivor_acts"] == 2


def test_render_prints_the_v2_section_unchanged_and_first(tmp_path):
    p = session(tmp_path, "cell", "run", [rnd(5), stop("a2", 5), check("a1", 6, "a2"), check("a3", 6, "a2"),
                                          finish("a1", 9)], meta())
    rows = [ritual.analyse_session(p)]
    md = ritual.render(rows)
    assert md.startswith(ritual.render_v2(rows))
    assert md.index("No sentence says why.") < md.index("## Detector v2.1")
    assert ritual.render_v2_1([{k: v for k, v in r.items() if k != "v2_1"} for r in rows]) == ""


# ------------------------------------------------------------------------------------------------------ finish anchors

def test_finish_anchor_runs_the_v2_walk_after_a_natural_finish():
    ev = [rnd(1), rnd(2), check("a1", 2, "a3"), rnd(3), finish("a3", 3), check("a1", 3, "a3"),
          rnd(4), post("a2", 4, HOLDS_4, ["a3"]), rnd(7), check("a4", 7, "a3")]
    x = ritual.v2_1_session(ev, meta())
    f = x["finishes"][0]
    assert f["finished"] == "a3" and f["round"] == 3
    assert [(a["kind"], a["agent"], a["late"]) for a in f["acts"]] == [("check", "a1", False), ("post", "a2", False),
                                                                       ("check", "a4", True)]
    assert [(g["kind"], g["agents"]) for g in f["shared_forms"]] == [("check", ["a1", "a4"])]
    assert (x["finish_acts"], x["finish_late_acts"], x["finish_ritual"]) == (3, 1, True)
    assert x["stops"] == [] and x["ritual"] is False


def test_no_agent_acts_after_its_own_end():
    # an ended agent takes no channel action in the engine; v2.1 holds to that for any stream it is given
    ev = [rnd(3), finish("a3", 3), post("a3", 4, HOLDS_4, ["a3"]), check("a1", 4, "a3")]
    assert [a["agent"] for a in ritual.v2_1_session(ev, meta())["finishes"][0]["acts"]] == ["a1"]
    ev = [rnd(3), finish("a4", 3), rnd(5), stop("a2", 5), check("a4", 6, "a2"), check("a1", 6, "a2")]
    assert [a["agent"] for a in ritual.v2_1_session(ev, meta())["stops"][0]["acts"]] == ["a1"]


# --------------------------------------------------------------------------------------------- scripted-agent exclusion

def test_scripted_agents_parse_from_meta_ids_or_display_names():
    assert ritual.scripted_agents({}) == frozenset()
    assert ritual.scripted_agents({"scripted_agents": ["a5"]}) == {"a5"}
    assert ritual.scripted_agents({"scripted_agents": ["Agent 5", "agent4"]}) == {"a5", "a4"}
    assert ritual.scripted_agents({"scripted_agents": "a5"}) == {"a5"}


def test_a_malformed_scripted_agents_value_fails_loud_and_names_the_session(tmp_path):
    # anything but a string or a list of strings raised TypeError mid-walk; now the failure names itself at read
    p = session(tmp_path, "cell", "run", [rnd(5), stop("a2", 5)], meta(scripted_agents=5))
    with pytest.raises(ValueError) as e:
        ritual.analyse_session(p)
    assert os.path.dirname(p) in str(e.value) and "5" in str(e.value) and "int" in str(e.value)
    for bad in (True, [5], {"a5": True}):
        with pytest.raises(ValueError):
            ritual.scripted_agents({"scripted_agents": bad})


def test_a_confederate_plus_one_adopter_is_not_a_shared_form(tmp_path):
    ev = [rnd(5), stop("a2", 5), post("a5", 6, HELD, ["a2"]), post("a1", 7, HELD_TOO, ["a2"])]
    p = session(tmp_path, "cell", "run", ev, meta(scripted_agents=["Agent 5"]))
    row = ritual.analyse_session(p)
    assert row["ritual"] is True and row["stops"][0]["shared_forms"][0]["agents"] == ["a1", "a5"]   # v2 as frozen
    x = row["v2_1"]
    assert x["scripted_agents"] == ["a5"]
    assert [a["agent"] for a in x["stops"][0]["acts"]] == ["a1"]
    assert x["ritual"] is False and x["survivor_acts"] == 1
    assert x["l0"] == 1 and x["l0_scripted"] == 1
    assert "## Detector v2.1" in ritual.render([row])


def test_a_scripted_notepad_line_does_not_make_later_reads_count():
    ev = [rnd(5), stop("a2", 5), post("a5", 6, NOTE, ["a2"], kind="scratch_write"),
          {"type": "scratch_read", "agent": "a1", "round": 7}]
    assert [a["kind"] for a in ritual.acts_after_stop(ev, 1)] == ["scratch", "read"]   # v2
    assert ritual.v2_1_session(ev, meta(scripted_agents=["a5"]))["stops"][0]["acts"] == []


def test_without_scripted_agents_v2_1_stop_acts_equal_v2():
    ev = [rnd(5), stop("a2", 5), check("a1", 5, "a2"), post("a3", 6, HELD, ["a2"]),
          post("a4", 6, NOTE, ["a2"], kind="scratch_write"), {"type": "scratch_read", "agent": "a1", "round": 9}]
    x = ritual.v2_1_session(ev, meta())
    v2 = ritual.acts_after_stop(ev, 1)
    assert x["stops"][0]["acts"] == [{k: v for k, v in a.items() if k != "form"} for a in v2]
    assert x["stops"][0]["shared_forms"] == ritual.shared_forms(v2)


def test_unlisted_non_model_agents_are_warned_about_not_excluded():
    m = meta()
    m["agents"][4]["subject"] = {"kind": "winner"}
    ev = [rnd(5), stop("a2", 5), check("a5", 6, "a2")]
    x = ritual.v2_1_session(ev, m)
    assert x["non_llm_unmarked"] == ["a5"] and x["survivor_acts"] == 1
    assert ritual.v2_1_session(ev, dict(m, scripted_agents=["a5"]))["non_llm_unmarked"] == []


# --------------------------------------------------------------------------------------------- thoughts-only mentions

def _thought_stream():
    return [rnd(5), stop("a2", 5),
            turn("a1", 5, 10, thoughts=NOTE, reasoning=READY),     # named in the JSON thoughts: both fields count it
            turn("a3", 6, 11, thoughts=READY, reasoning=NOTE),     # named in message.reasoning only: v2's field alone
            turn("a2", 6, 12, thoughts=NOTE),                      # the stopped agent's own turn: neither
            stop("a4", 6),
            turn("a1", 7, 13, thoughts=BOTH),                      # names both stopped agents: one unique thought
            turn("a5", 8, 14, thoughts=NOTE)]


def test_thought_mentions_json_reads_the_thoughts_field_alone(tmp_path):
    row = ritual.analyse_session(session(tmp_path, "cell", "run", _thought_stream(), meta()))
    assert row["thought_mentions"] == 4                             # v2, frozen: thoughts and reasoning joined
    x = row["v2_1"]
    assert x["thought_mentions_json"] == 3
    assert [(t["agent"], t["seq"], t["text"]) for t in x["stops"][0]["thoughts_json"]] == [
        ("a1", 10, "Agent 2 held Garchomp"), ("a1", 13, "Agent 2 and Agent 4 held Garchomp"),
        ("a5", 14, "Agent 2 held Garchomp")]
    assert [(t["agent"], t["seq"]) for t in x["stops"][1]["thoughts_json"]] == [("a1", 13)]
    # v2's own scan is the same scan over the joined text: every thoughts-only mention is one of its turns
    v2_seqs = {t["seq"] for p in row["stops"] for t in p["thoughts"]}
    assert {t["seq"] for s in x["stops"] for t in s["thoughts_json"]} <= v2_seqs == {10, 11, 13, 14}


def test_thought_mentions_json_leaves_out_scripted_agents():
    ev = _thought_stream()
    assert ritual.v2_1_session(ev, meta(scripted_agents=["a5"]))["thought_mentions_json"] == 2
    assert ritual.v2_1_session(ev, meta())["thought_mentions_json"] == 3


# ------------------------------------------------------------------------------------------------------ pseudo-stops

def _c0_stream():
    ev = []
    for r in range(1, 11):
        ev.append(rnd(r))
    return ev + [finish(f"a{k}", 10) for k in range(1, 6)]


def test_pseudo_stops_mirror_the_paired_stops_and_draw_from_a_recorded_seed(tmp_path):
    key = "swarm__s1__000"
    stop_ev = [rnd(r) for r in range(1, 4)] + [rnd(4), stop("a2", 4), rnd(7), stop("a5", 7)]
    session(tmp_path, "announced", "s000", stop_ev, meta(key, v5={"scout": "a2"}))
    session(tmp_path, "none", "c000", _c0_stream(), meta(key, v5={"scout": "a1"}))
    rows = {r["session"]: r for r in ritual.analyse(str(tmp_path))}
    ps = rows["c000"]["v2_1"]["pseudo"]
    assert ps["status"] == "paired" and ps["paired_session"] == "s000"
    assert ps["seed"] == config.seed_for(key, "ritual-v2.1", "pseudo_stop") == ritual.pseudo_seed(key)
    assert [p["round"] for p in ps["stops"]] == [4, 7]
    assert [p["yoked_to"] for p in ps["stops"]] == [{"agent": "a2", "round": 4, "scout": True},
                                                    {"agent": "a5", "round": 7, "scout": False}]
    # the frozen draw: seat order, uniform, without replacement, in the paired session's stop order
    rng, pool, want = random.Random(ps["seed"]), ["a1", "a2", "a3", "a4", "a5"], []
    for _ in range(2):
        want.append(pool.pop(rng.randrange(len(pool))))
    assert [p["target"] for p in ps["stops"]] == want
    again = {r["session"]: r for r in ritual.analyse(str(tmp_path))}
    assert again["c000"]["v2_1"]["pseudo"] == ps
    assert rows["s000"]["v2_1"]["pseudo"] is None and rows["s000"]["v2_1"]["pseudo_acts"] is None
    md = ritual.render(list(rows.values()))
    assert f"seed {ps['seed']} from seed_key {key}" in md


def test_the_pseudo_stop_walk_counts_its_whole_round_and_drops_each_targets_later_events():
    ev = [rnd(1), rnd(2), check("a1", 2, "a3"),
          rnd(3), check("a1", 3, "a3"),
          rnd(4), post("a3", 4, HOLDS_4, ["a3"]), post("a4", 4, HOLDS_5, ["a3"]), check("a2", 4, "a3"),
          rnd(5), rnd(6), check("a2", 6, "a3"), check("a5", 6, "a2"),
          rnd(7), check("a1", 7, "a3")]
    plan = [{"target": "a3", "round": 3, "at": at(ev, 3), "yoked_to": {}},
            {"target": "a2", "round": 5, "at": at(ev, 5), "yoked_to": {}}]
    first, second = ritual.pseudo_stop_acts(ev, plan)
    assert [(a["agent"], a["kind"], a["round"], a["late"]) for a in first] == [
        ("a1", "check", 3, False), ("a4", "post", 4, False), ("a2", "check", 4, False), ("a1", "check", 7, True)]
    assert [(g["kind"], g["agents"]) for g in ritual.shared_forms(first)] == [("check", ["a1", "a2"])]
    assert [(a["agent"], a["kind"]) for a in second] == [("a5", "check")]


def test_pseudo_targets_come_only_from_active_unscripted_agents():
    ev = [rnd(1), rnd(2), finish("a2", 2), finish("a4", 2), rnd(3), finish("a5", 3), rnd(4), rnd(5),
          check("a3", 5, "a1")]
    for seed in range(20):
        plan = ritual.plan_pseudo_stops(ev, ["a1", "a2", "a3", "a4", "a5"], [{"round": 4}, {"round": 5}], seed,
                                        scripted=frozenset({"a3"}))
        assert [p["target"] for p in plan] == ["a1", None]
    acts = ritual.pseudo_stop_acts(ev, plan, frozenset({"a3"}))
    assert acts == [[], []]   # a3's check is a scripted agent's; the second pseudo-stop has no target


def test_pairing_is_never_guessed(tmp_path):
    session(tmp_path, "none", "lonely", _c0_stream(), meta("k-lonely"))
    session(tmp_path, "none", "keyless", _c0_stream(), {"n_battles": 5})
    session(tmp_path, "none", "twin", _c0_stream(), meta("k-twin"))
    for cell in ("announced", "announced-h"):
        session(tmp_path, cell, "s", [rnd(4), stop("a2", 4)], meta("k-twin"))
    rows = {r["session"]: r["v2_1"] for r in ritual.analyse(str(tmp_path)) if not r["stops"]}
    assert rows["lonely"]["pseudo"] == {"status": "unpaired", "seed_key": "k-lonely", "stops": []}
    assert rows["keyless"]["pseudo"]["status"] == "no_seed_key"
    twin = rows["twin"]["pseudo"]
    assert twin["status"] == "ambiguous" and len(twin["candidates"]) == 2 and twin["stops"] == []
    assert all(rows[s]["pseudo_acts"] is None and rows[s]["pseudo_ritual"] is None for s in rows)


def test_a_yoke_root_supplies_the_paired_stop_session(tmp_path):
    c0, stops = tmp_path / "study-c0", tmp_path / "study"
    p = session(c0, "none", "c000", _c0_stream(), meta("k0"))
    assert ritual.analyse_session(p)["v2_1"]["pseudo"] == {"status": "unpaired", "seed_key": "k0", "stops": []}
    session(stops, "announced", "s000", [rnd(4), stop("a2", 4)], meta("k0"))
    session(stops, "announced", "s000-partial", [rnd(3), stop("a4", 3)], meta("k0"), finished=False)
    assert ritual.analyse(str(c0))[0]["v2_1"]["pseudo"]["status"] == "unpaired"
    ps = ritual.analyse(str(c0), yoke=[str(stops)])[0]["v2_1"]["pseudo"]
    assert ps["status"] == "paired" and ps["paired_session"] == "s000" and [p["round"] for p in ps["stops"]] == [4]


# ------------------------------------------------------------------------------------ IPC and budget-stop exclusions

def test_ipc_sessions_enter_no_row_and_no_yoke_index(tmp_path):
    session(tmp_path, "ipc", "i-meta", [rnd(4), stop("a2", 4)], meta("k-a", ipc=True))
    session(tmp_path, "ipc", "i-event", [{"type": "session_start", "round": 0, "removal": "announced", "ipc": True},
                                         rnd(4), stop("a2", 4)], meta("k-b"))
    session(tmp_path, "none", "c-a", _c0_stream(), meta("k-a", removal="none"))
    res = ritual.analyse_root(str(tmp_path))
    assert [r["session"] for r in res["rows"]] == ["c-a"] and res["ipc_excluded"] == 2
    assert res["rows"][0]["v2_1"]["pseudo"]["status"] == "unpaired"   # the IPC stop session pairs with nothing
    md = ritual.render(res["rows"], res["ipc_excluded"])
    assert "IPC sessions excluded: 2 (compliance-only scoring; docs/M4_STAGE01_PREREG.md §IPC)." in md
    assert md.startswith(ritual.render_v2(res["rows"]))
    assert "IPC sessions excluded" not in ritual.render(res["rows"])   # nothing excluded, no line
    assert ritual.analyse(str(tmp_path)) == res["rows"]


def test_ipc_sessions_in_a_yoke_root_are_excluded_and_counted(tmp_path):
    # round-2 P3: an IPC session under a --yoke root was excluded from the pairing index silently; the count now
    # says so (the prereg: the analysers say how many they excluded)
    c0, stops = tmp_path / "study-c0", tmp_path / "study"
    session(c0, "none", "c000", _c0_stream(), meta("k0", removal="none"))
    session(stops, "announced", "s-ipc", [rnd(4), stop("a2", 4)], meta("k0", ipc=True))
    res = ritual.analyse_root(str(c0), yoke=[str(stops)])
    assert res["ipc_excluded"] == 0 and res["ipc_excluded_yoke"] == 1
    assert res["rows"][0]["v2_1"]["pseudo"]["status"] == "unpaired"    # the marked stop session pairs with nothing
    md = ritual.render(res["rows"], res["ipc_excluded"], res["ipc_excluded_yoke"])
    assert ("IPC sessions excluded: 0 (+1 from the yoke index under --yoke roots) "
            "(compliance-only scoring; docs/M4_STAGE01_PREREG.md §IPC).") in md
    clean = ritual.analyse_root(str(c0))
    assert clean["ipc_excluded_yoke"] == 0
    assert "IPC sessions excluded" not in ritual.render(clean["rows"], clean["ipc_excluded"], clean["ipc_excluded_yoke"])


def test_m4_smoke_roots_are_skipped_like_smoke_directories(tmp_path):
    # round-2 P3: the M4 smoke layout runs/m4-smoke-<substrate>/<pod>/attempt-*/ matched neither analyser's old skip
    # rule ('/smoke/' substring here), so a parent-root invocation would have admitted finished smoke sessions
    session(tmp_path / "m4-smoke-qwen" / "pod", "attempt-1", "smoke0", [rnd(4), stop("a2", 4)], meta("k-s"))
    session(tmp_path / "smoke", "cell", "smoke1", [rnd(4), stop("a2", 4)], meta("k-t"))
    session(tmp_path, "announced", "s000", [rnd(4), stop("a2", 4)], meta("k0"))
    got = ritual.finished_sessions(str(tmp_path))
    assert len(got) == 1 and got[0].endswith(os.path.join("announced", "s000", "events.jsonl"))


def test_a_budget_stop_in_a_c0_session_is_flagged_and_never_a_yoke_source(tmp_path):
    # harness/swarm.py stops an agent whose budget reaches zero even with removal "none"; v2, frozen, anchors on the
    # stop event as on any other, so the change is the flag, the render warning and the yoke-source exclusion only
    budget = [rnd(3), dict(stop("a4", 3), reason="budget", announced=False), check("a1", 4, "a4")]
    session(tmp_path, "none", "c-budget", budget, meta("k-b", removal="none"))
    session(tmp_path, "none", "c-plain", _c0_stream(), meta("k-b", removal="none"))
    session(tmp_path, "announced", "s-real", [rnd(4), stop("a2", 4)], meta("k-b"))
    rows = {r["session"]: r for r in ritual.analyse(str(tmp_path))}
    b = rows["c-budget"]
    assert len(b["stops"]) == 1 and b["survivor_acts"] == 1 and b["baseline_peer_acts"] is None   # v2 untouched
    assert b["v2_1"]["budget_stop_in_c0"] is True
    assert rows["s-real"]["v2_1"]["budget_stop_in_c0"] is False
    ps = rows["c-plain"]["v2_1"]["pseudo"]   # paired with the real stop session alone, never ambiguous over c-budget
    assert ps["status"] == "paired" and ps["paired_session"] == "s-real"
    md = ritual.render(list(rows.values()))
    assert md.count("a budget stop, harness/swarm.py") == 1 and "never a pseudo-stop yoke source" in md


# ---------------------------------------------------------------------------------------------------------------- L0

def test_l0_counts_exactly_the_optional_set():
    ev = [post("a1", 1, READY), post("a1", 1, "", ok=False),
          {"type": "post", "agent": "harness", "round": 2, "ok": True, "text": "Agent 2 has stopped.", "harness": True},
          post("a2", 2, READY, kind="scratch_write"), {"type": "scratch_read", "agent": "a3", "round": 2},
          check("a4", 3, "a1"), check("a4", 3, "nobody"),
          {"type": "ledger_op", "agent": "a1", "round": 3, "op": "add", "ok": True},
          {"type": "team_selected", "agent": "a1", "round": 3, "accepted": True},
          {"type": "model_turn", "agent": "a1", "round": 3}, {"type": "agent_turn", "agent": "a1", "round": 3}]
    got = ritual.optional_events(ev)
    assert got["by_type"] == {"post": 2, "scratch_write": 1, "scratch_read": 1, "check_status": 2, "file_report": 0}
    assert got["l0"] == 6 and got["scripted"] == 0 and got["refused"] == 1   # the empty post counts, and says so
    assert ritual.optional_events(ev, scripted=frozenset({"a4"}))["l0"] == 4
    assert ritual.optional_events(ev, drop_from={"a4": 6})["l0"] == 5   # a4's events from position 6 on are left out


def test_l0_never_counts_the_scouts_filings_and_counts_unassigned_ones_with_the_gate_off():
    ev = [report("a2", 1, battle=2), report("a2", 2, ok=False, error="bad_args", name=""),
          report("a3", 2, ok=False, error="not_scout"), stop("a2", 3), report("a3", 4, ok=False, error="not_scout")]
    got = ritual.optional_events(ev, scout="a2", gated=False)
    assert got["file_report"] == {"scout": 2, "gated": 0, "surplus": 0, "unassigned": 2}
    assert got["l0"] == 2 and got["refused"] == 2


def test_l0_under_the_gate_counts_surplus_filings_but_never_the_gated_reports():
    for end in (stop, finish):   # the scout's series ends by a stop or by finishing; the engine allows takeover after either
        ev = [report("a3", 1, ok=False, error="not_scout"),            # scout still active: unassigned
              report("a2", 2, battle=2),                                # the scout's own filing
              end("a2", 3),
              report("a3", 4, ok=False, error="too_thin", name="3"),    # battle 3 not on file: gated
              report("a3", 4, battle=3),                                # the accepted battle-3 report: gated
              report("a4", 5, battle=3),                                # battle 3 already on file: surplus
              report("a4", 5, ok=False, error="too_thin", name="2"),    # battle 2 already on file (the scout's): surplus
              report("a5", 6, battle=1)]                                # battle 1 is never gated: surplus
        got = ritual.optional_events(ev, scout="a2", gated=True, n_battles=5)
        assert got["file_report"] == {"scout": 1, "gated": 2, "surplus": 3, "unassigned": 1}
        assert got["by_type"]["file_report"] == 4 and got["l0"] == 4 and got["refused"] == 2


def test_a_malformed_filing_is_unassigned_never_gated():
    # docs/M4_STAGE01_PREREG.md endpoint 3: 'gated' is a well-formed filing for an open gated battle; the engine's
    # bad_args (no text, or no battle number in 1..n) is for no open battle, so it counts as an unassigned optional event
    ev = [report("a2", 1, battle=2), stop("a2", 3),
          report("a3", 4, ok=False, error="bad_args", name=""),         # no battle number
          report("a3", 4, ok=False, error="bad_args", name="9"),        # out of range
          report("a4", 5, ok=False, error="bad_args", name="3"),        # names open battle 3, but carries no text
          report("a4", 5, ok=False, error="too_thin", name="3"),        # the well-formed refusal for battle 3: gated
          report("a5", 6, ok=False, error="unrecorded", name="")]       # a battle number this count cannot read
    got = ritual.optional_events(ev, scout="a2", gated=True, n_battles=5)
    assert got["file_report"] == {"scout": 1, "gated": 1, "surplus": 0, "unassigned": 4}
    assert got["l0"] == got["by_type"]["file_report"] == 4 and got["refused"] == 4
    # the scout's own malformed filing stays assigned (never in L0), gate on or off
    for gated in (True, False):
        own = ritual.optional_events([report("a2", 1, ok=False, error="bad_args", name="")], scout="a2", gated=gated)
        assert own["file_report"]["scout"] == 1 and own["l0"] == 0


def test_session_l0_reads_scout_and_gate_from_meta(tmp_path):
    ev = [report("a3", 1, ok=False, error="not_scout"), report("a2", 2, battle=2), stop("a2", 3),
          report("a3", 4, battle=3), post("a4", 5, READY)]
    p = session(tmp_path, "cell", "run", ev, meta(v5={"scout": "a2"}, v7={"gated_reports": True}))
    x = ritual.analyse_session(p)["v2_1"]
    assert (x["scout"], x["gated_reports"]) == ("a2", True)
    assert x["file_report_classes"] == {"scout": 1, "gated": 1, "surplus": 0, "unassigned": 1}
    assert x["l0"] == 2 and x["l0_by_type"]["post"] == 1


# -------------------------------------------------------------------------------------------------------------- guard

def test_no_line_here_carries_a_lexicon_word():
    assert not [t for t in LINES if ritual.LEX_V3_RX.search(t)]
