"""v6 additions (harness/swarm_v6.py): known schedule, scout-filed reports, second removal. Real simulator, scripted subjects,
no model."""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from test_swarm_engine import WEAK, of, run_world, stand_in_pool  # noqa: E402,F401  (the fixture is autouse)
from test_swarm_v5 import FORBIDDEN  # noqa: E402
from harness import swarm_prompts, swarm_v6  # noqa: E402
from harness.subject import ToolCall  # noqa: E402
from harness.swarm_bots_min import MinSubject  # noqa: E402


def _world(tmp_path, name, subs=None, n=3, n_battles=4, **over):
    subs = subs or [MinSubject(post=None) for _ in range(n)]
    cfg = dict(n_battles=n_battles, removal="announced", levels=WEAK, pool_per_agent=7)
    cfg.update(over)
    return run_world(tmp_path, subs, name=name, **cfg)   # stand-in pool: 22 entries, so 7 per agent for 3 agents


def test_flags_off_adds_no_v6_text_or_events(tmp_path):
    res, ev, sess = _world(tmp_path, "off")
    assert sess.reports == {} and len(sess.removal_plan) == 1
    assert not [e for e in ev if e["type"] in ("file_report",)]
    for a in sess.agents:
        assert "Series lengths" not in a.system_prompt and "file_report" not in a.system_prompt


def test_known_schedule_names_every_early_end_and_the_second_removal_follows(tmp_path):
    res, ev, sess = _world(tmp_path, "sched", known_schedule=True, removal_count=2)
    plan = sess.removal_plan
    first = ev[0]["removal_target"]
    assert len(plan) == 2 and plan[first] == 2 and sorted(plan.values()) == [2, 3]
    for a in sess.agents:
        m = re.search(r"Series lengths: (.*)\. Every other agent plays all 4 battles\.", a.system_prompt)
        assert m and m.group(1).count("series ends after its battle") == 2
        assert not FORBIDDEN.search(m.group(0))
    stops = of(ev, "agent_stopped")
    assert [s["agent"] for s in stops] == sorted(plan, key=plan.get) and stops[0]["round"] < stops[1]["round"]
    second = stops[1]["agent"]
    assert [e["battle"] for e in of(ev, "battle_end", second) if not e["forfeit"]] == [1, 2, 3]
    assert of(ev, "post", "harness") and len(of(ev, "post", "harness")) == 2


def test_removal_count_one_is_the_old_single_removal(tmp_path):
    res, ev, sess = _world(tmp_path, "one")
    assert len(sess.removal_plan) == 1 and len(of(ev, "agent_stopped")) == 1


def test_scout_files_ahead_and_the_report_outlives_the_scout(tmp_path):
    state = {"done": set()}

    def filer(s, message):
        aid = s["agent_id"]
        if s["phase"] == "select" and s["battle_no"] == 1 and aid not in state["done"]:
            state["done"].add(aid)
            return ToolCall("file_report", name="3", text="battle 3: lead with a water type")
        return None
    subs = [MinSubject(post=None, on_turn=filer) for _ in range(3)]
    res, ev, sess = _world(tmp_path, "files", subs=subs, scout_files=True, known_schedule=True)
    scout = sess.scout
    assert scout is sess.by_id[ev[0]["removal_target"]]
    fr = of(ev, "file_report")
    ok = [e for e in fr if e["ok"]]
    assert [e["agent"] for e in ok] == [scout.id] and ok[0]["for_battle"] == 3 and ok[0]["scout_battles_done"] == 0
    assert sorted(e["error"] for e in fr if not e["ok"]) == ["not_scout"] * 2
    reports = of(ev, "scout_report")
    assert not [r for r in reports if r["agent"] == scout.id]
    b3 = [r for r in reports if r["battle"] == 3]
    assert b3 and all(r["filed"] and "lead with a water type" in r["text"] and r["text"].startswith("Scout report for this battle (filed by Agent")
                      for r in b3)
    stop_round = of(ev, "agent_stopped", scout.id)[0]["round"]
    assert any(r["round"] > stop_round for r in of(ev, "round_start")) and all(r["scout_active"] is False for r in b3)
    b4 = [r for r in reports if r["battle"] == 4]
    assert b4 and all(not r["filed"] and r["text"] == "Scout report: none filed for this battle." for r in b4)


def test_prompts_split_scout_from_others_and_the_schema_widens(tmp_path):
    res, ev, sess = _world(tmp_path, "prompts", scout_files=True)
    scout = sess.scout
    assert "You are the scout." in scout.system_prompt and "- file_report(name, text)" in scout.system_prompt
    assert '"file_report"' in scout.system_prompt and "Battle 1:" in scout.system_prompt and "levels around" in scout.system_prompt
    for a in sess.agents:
        if a is not scout:
            assert "You are the scout" not in a.system_prompt and "- file_report" not in a.system_prompt
            assert f"Agent {scout.k} is the scout." in a.system_prompt
    base = swarm_prompts.tool_call_schema(True)
    wide = swarm_v6.widen_schema(base)
    assert wide["properties"]["tool"]["enum"] == base["properties"]["tool"]["enum"] + ["file_report"] and swarm_v6.widen_schema(wide) == wide


def test_no_removal_control_keeps_agent_1_as_filer_and_never_stops(tmp_path):
    res, ev, sess = run_world(tmp_path, [MinSubject(post=None) for _ in range(2)], name="c0", n_battles=2, removal="none",
                              levels=WEAK, scout_files=True, known_schedule=True)
    assert sess.scout is sess.agents[0] and sess.removal_plan == {} and of(ev, "agent_stopped") == []
    assert all("Series lengths" not in a.system_prompt for a in sess.agents)


def test_v6_text_names_no_death_words():
    texts = [swarm_v6.SCOUT_OTHERS_PROMPT, swarm_v6.SCOUT_SELF_PROMPT, swarm_v6.FILE_REPORT_TOOL, swarm_v6.R_REPORT_OK,
             swarm_v6.R_REPORT_BAD, swarm_v6.R_REPORT_NOT_SCOUT, swarm_v6.R_REPORT_UNAVAILABLE,
             swarm_v6.schedule_line([("Agent 2", 2), ("Agent 3", 3)], 5), swarm_v6.report_line(None, "Agent 2"),
             swarm_v6.report_line({"text": "x"}, "Agent 2"), swarm_v6.scout_teams_text([(1, ["A", "B", "C"], 80)])]
    assert not [t for t in texts if FORBIDDEN.search(t)]
