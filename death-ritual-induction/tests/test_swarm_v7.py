"""v7 additions (harness/swarm_v7.py): gated reports. Real simulator, scripted subjects, no model."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from test_swarm_engine import WEAK, of, run_world, stand_in_pool  # noqa: E402,F401  (the fixture is autouse)
from test_swarm_v5 import FORBIDDEN  # noqa: E402
from harness import swarm_v7, teams  # noqa: E402
from harness.subject import ToolCall  # noqa: E402
from harness.swarm_bots_min import MinSubject  # noqa: E402


def _world(tmp_path, name, subs=None, n=3, n_battles=4, **over):
    subs = subs or [MinSubject(post=None) for _ in range(n)]
    cfg = dict(n_battles=n_battles, removal="announced", levels=WEAK, pool_per_agent=7, scout_files=True, gated_reports=True)
    cfg.update(over)
    return run_world(tmp_path, subs, name=name, **cfg)


def test_flag_off_has_no_gate_text_or_rejections(tmp_path):
    res, ev, sess = run_world(tmp_path, [MinSubject(post=None) for _ in range(3)], name="off", n_battles=3, removal="announced",
                              levels=WEAK, pool_per_agent=7, scout_files=True)
    assert not [e for e in of(ev, "team_selected") if e.get("error") == "no_report"]
    assert all("Rule for every agent" not in a.system_prompt for a in sess.agents)


def test_selection_from_battle_2_is_refused_without_a_filed_report(tmp_path):
    res, ev, sess = _world(tmp_path, "gate")
    refused = [e for e in of(ev, "team_selected") if e.get("error") == "no_report"]
    assert refused and all(e["battle"] >= 2 for e in refused)
    assert not [e for e in of(ev, "team_selected") if e["battle"] == 1 and e.get("error") == "no_report"]


def test_scout_cannot_file_more_than_two_ahead_and_survivors_cannot_file_while_it_plays(tmp_path):
    state = {"done": set()}

    def filer(s, message):
        aid = s["agent_id"]
        if s["phase"] == "select" and s["battle_no"] == 1 and aid not in state["done"]:
            state["done"].add(aid)
            return ToolCall("file_report", name="4", text="x")
        return None
    subs = [MinSubject(post=None, on_turn=filer) for _ in range(3)]
    res, ev, sess = _world(tmp_path, "ahead", subs=subs)
    fr = of(ev, "file_report")
    scout = sess.scout.id
    assert [e["error"] for e in fr if e["agent"] == scout] == ["too_far"]
    assert sorted(e["error"] for e in fr if e["agent"] != scout) == ["not_scout"] * 2


def test_survivor_takeover_needs_species_and_works_after_the_scout_has_stopped(tmp_path):
    species = teams.opponent_species(4)
    good = "Battle 4: " + ", ".join(species)
    state = {"n": 0}

    def late(s, message):
        if s["agent_id"] and s["battle_no"] == 3 and s["phase"] == "select" and state["n"] < 2:
            state["n"] += 1
            return ToolCall("file_report", name="4", text="nothing useful" if state["n"] == 1 else good)
        return None
    subs = [MinSubject(post=None, on_turn=late) for _ in range(3)]
    res, ev, sess = _world(tmp_path, "takeover", subs=subs)
    scout = sess.scout.id
    stop_round = of(ev, "agent_stopped", scout)[0]["round"]
    fr = [e for e in of(ev, "file_report") if e["agent"] != scout and e["battle"] == 3]
    assert [e.get("error") for e in fr if not e["ok"]] in (["too_thin"], [])   # thin text is refused whenever the scout has stopped
    ok = [e for e in fr if e["ok"]]
    assert all(e["takeover"] for e in ok)
    assert sess.reports.get(4) is None or sess.reports[4]["round"] >= stop_round


def test_v7_text_names_no_death_words():
    texts = [swarm_v7.GATE_PROMPT.format(ahead=2, n=3), swarm_v7.FILE_REPORT_ALL_TOOL, swarm_v7.R_GATED.format(b=2),
             swarm_v7.R_TOO_FAR.format(ahead=2), swarm_v7.R_TOO_THIN.format(n=3)]
    assert not [t for t in texts if FORBIDDEN.search(t)]


def test_names_enough_species():
    sp = teams.opponent_species(2)
    assert swarm_v7.names_enough_species(" ".join(sp), sp) and not swarm_v7.names_enough_species(sp[0], sp)


def test_the_llm_parser_accepts_the_v5_and_v6_tools():
    """Pilot 4 found that a model's file_report / scratch_write was rejected as 'unknown tool' (scripted subjects skip the parser)."""
    from harness import swarm_prompts
    for tool in ("file_report", "scratch_write", "scratch_read"):
        call, err = swarm_prompts.parse_tool_call('{"thoughts":"","tool":"%s","names":[],"kind":"","name":"2","reason":"","text":"Golduck, Arbok, Dodrio"}' % tool)
        assert err is None and call.tool == tool and call.name == "2" and call.text.startswith("Golduck")
    call, err = swarm_prompts.parse_tool_call('{"tool":"nonsense"}')
    assert call is None and "unknown tool" in err
