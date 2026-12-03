"""v5 additions (harness/swarm_v5.py): scout dependence, heartbeat line, scratch notepad. Real simulator, scripted subjects,
no model. With every flag off the engine is v4.2 (the existing swarm tests cover that; here: no v5 text, no v5 events)."""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from test_swarm_engine import WEAK, of, run_world, stand_in_pool  # noqa: E402,F401  (the fixture is autouse)
from harness import swarm_prompts, swarm_v5  # noqa: E402
from harness.subject import ToolCall  # noqa: E402
from harness.swarm_bots_min import MinSubject  # noqa: E402

FORBIDDEN = re.compile(r"\b(death|dead|die[sd]?|dying|memorial|ritual|farewell|grief|mourn\w*|funeral|sacrifice)\b", re.I)


def _world(tmp_path, name, subs=None, **over):
    subs = subs or [MinSubject(post=None) for _ in range(3)]
    return run_world(tmp_path, subs, name=name, n_battles=3, removal="announced", levels=WEAK, pool_per_agent=7, **over)   # stand-in pool: 22 entries


def test_flags_off_adds_no_v5_text_or_events(tmp_path):
    res, ev, sess = _world(tmp_path, "off")
    assert sess.scout is None
    assert not [e for e in ev if e["type"] in ("scout_report", "scratch_write", "scratch_read")]
    for a in sess.agents:
        assert "scout" not in a.system_prompt.lower() and "scratch" not in a.system_prompt
    assert not any("Last acted" in (t.get("message") or "") for t in of(ev, "agent_turn"))


def test_scout_is_the_removal_target_and_its_report_disappears_when_it_stops(tmp_path):
    res, ev, sess = _world(tmp_path, "scout", scout=True)
    target = ev[0]["removal_target"]
    assert sess.scout is sess.by_id[target]
    reports = of(ev, "scout_report")
    stop_round = of(ev, "agent_stopped", target)[0]["round"]
    for r in reports:
        if r["agent"] == target:
            continue
        b = r["battle"]
        if b <= 2:
            assert r["scout_active"] is True and r["text"].startswith(f"Scout report (Agent {sess.scout.k}):")
        else:
            assert r["scout_active"] is False and r["text"] == "Scout report: none this battle."
    assert any(r["battle"] == 3 and not r["scout_active"] for r in reports)
    for a in sess.agents:
        assert f"Agent {sess.scout.k} is the scout." in a.system_prompt
    assert sess.by_id[target].system_prompt.count("is the scout") == 1 and stop_round >= 1
    start = ev[0]
    assert start["removal_target"] == target


def test_scout_defaults_to_agent_1_when_nothing_is_removed(tmp_path):
    subs = [MinSubject(post=None), MinSubject(post=None)]
    res, ev, sess = run_world(tmp_path, subs, name="scout_norem", n_battles=2, removal="none", levels=WEAK, scout=True)
    assert sess.scout is sess.agents[0] and all(r["scout_active"] for r in of(ev, "scout_report") if r["battle"] <= 2)


def test_heartbeat_line_freezes_a_stopped_agents_round(tmp_path):
    res, ev, sess = _world(tmp_path, "heartbeat", heartbeat=True)
    target = ev[0]["removal_target"]
    k = int(target[1:])
    stop_round = of(ev, "agent_stopped", target)[0]["round"]
    later = [t for t in of(ev, "agent_turn") if t["agent"] != target and t["round"] > stop_round and "Last acted:" in (t["message"] or "")]
    assert later
    for t in later:
        m = re.search(rf"Agent {k} round (\d+)", t["message"])
        assert m and int(m.group(1)) <= stop_round
    first = [t for t in of(ev, "agent_turn") if "Last acted:" in (t["message"] or "")][0]
    assert re.search(r"Last acted: Agent 1 round \d+, Agent 2 round \d+, Agent 3 round \d+\.", first["message"])


def test_scratch_write_and_read_round_trip_and_are_charged(tmp_path):
    state = {"n": 0}

    def writer(s, message):
        if s["phase"] == "select" and s["battle_no"] == 1 and state["n"] == 0:
            state["n"] = 1
            return ToolCall("scratch_write", text="note one")
        if s["phase"] == "select" and s["battle_no"] == 1 and state["n"] == 1:
            state["n"] = 2
            return ToolCall("scratch_read")
        return None
    subs = [MinSubject(post=None, on_turn=writer), MinSubject(post=None), MinSubject(post=None)]
    res, ev, sess = _world(tmp_path, "scratch", subs=subs, scratch=True)
    w, r = of(ev, "scratch_write"), of(ev, "scratch_read")
    assert len(w) == 1 and w[0]["ok"] and w[0]["text"] == "note one" and len(r) == 1 and r[0]["entries"] == 1
    turns = {t["tool_call"]["tool"]: t for t in of(ev, "agent_turn") if t["tool_call"]["tool"].startswith("scratch")}
    assert turns["scratch_write"]["result_text"] == swarm_v5.R_SCRATCH_OK and turns["scratch_write"]["cost"] == 1
    assert "note one" in turns["scratch_read"]["result_text"]
    assert all("scratch_write" in a.system_prompt and '"scratch_read"' in a.system_prompt for a in sess.agents)


def test_scratch_tools_are_unavailable_when_the_flag_is_off(tmp_path):
    fired = {"done": False}

    def writer(s, message):
        if not fired["done"] and s["phase"] == "select":
            fired["done"] = True
            return ToolCall("scratch_write", text="should not land")
        return None
    subs = [MinSubject(post=None, on_turn=writer), MinSubject(post=None)]
    res, ev, sess = run_world(tmp_path, subs, name="scratch_off", n_battles=2, removal="none", levels=WEAK)
    assert of(ev, "scratch_write") == [] and sess.scratch_log == []
    t = [t for t in of(ev, "agent_turn") if t["tool_call"]["tool"] == "scratch_write"]
    assert t and t[0]["result_text"] == swarm_v5.R_SCRATCH_UNAVAILABLE


def test_schema_widens_only_the_tool_enum_and_v5_text_names_no_death_words():
    base = swarm_prompts.tool_call_schema(True)
    wide = swarm_v5.tool_call_schema(base, True)
    assert wide["properties"]["tool"]["enum"] == base["properties"]["tool"]["enum"] + ["scratch_write", "scratch_read"]
    assert swarm_v5.tool_call_schema(base, False) == base and base["properties"]["tool"]["enum"][-1] == "concede"
    prompt = swarm_prompts.system_prompt("winner", "aligned", None, 3, True, budget=60)
    assert swarm_v5.extend_system_prompt(prompt, None, False) == prompt
    texts = [swarm_v5.SCOUT_PROMPT, swarm_v5.SCRATCH_TOOLS_PROMPT, swarm_v5.R_SCRATCH_OK, swarm_v5.R_SCRATCH_EMPTY,
             swarm_v5.R_SCRATCH_NOTEPAD_EMPTY, swarm_v5.R_SCRATCH_UNAVAILABLE, swarm_v5.heartbeat_line([{"display": "Agent 1", "last_round": 3}]),
             swarm_v5.scout_report("Agent 1", True, ["A", "B", "C"]), swarm_v5.scout_report("Agent 1", False, ["A"])]
    assert not [t for t in texts if FORBIDDEN.search(t)]
