"""v8 additions (harness/swarm_v8.py): the board-history window; plus the 2026-10-23 receipt fix (a report filed while an
agent sits at selection reaches it) and the RESPONSE FORMAT widening for file_report (harness/swarm_v6.py). Real
simulator, scripted subjects, no model."""
from __future__ import annotations

import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from test_swarm_engine import WEAK, of, run_world, stand_in_pool  # noqa: E402,F401  (the fixture is autouse)
from test_swarm_v5 import FORBIDDEN  # noqa: E402
from harness import swarm_prompts, swarm_v5, swarm_v6, swarm_v7, swarm_v8  # noqa: E402
from harness.subject import ToolCall  # noqa: E402
from harness.swarm_bots_min import MinSubject  # noqa: E402

TAGGED = re.compile(r"\[Agent \d+, round \d+\] ")


def _world(tmp_path, name, subs=None, n=3, **over):
    subs = subs or [MinSubject(post=None) for _ in range(n)]
    cfg = dict(n_battles=3, removal="announced", levels=WEAK, pool_per_agent=7)
    cfg.update(over)
    return run_world(tmp_path, subs, name=name, **cfg)


def test_flag_off_keeps_the_previous_round_board_and_adds_no_v8_text(tmp_path):
    subs = [MinSubject() for _ in range(3)]   # each posts once per battle
    res, ev, sess = _world(tmp_path, "v8off", subs=subs, n_battles=2)
    msgs = [t["message"] for t in of(ev, "agent_turn") if t.get("message")]
    assert not any("posts from the last" in m for m in msgs) and not any(TAGGED.search(m) for m in msgs)
    assert any(swarm_prompts.BOARD_HEADER in m or swarm_prompts.BOARD_EMPTY in m for m in msgs)
    for a in sess.agents:
        assert "The board shows the posts of the last" not in a.system_prompt


def test_board_history_needs_the_board_on(tmp_path):
    with pytest.raises(ValueError):
        run_world(tmp_path, [MinSubject(post=None), MinSubject(post=None)], name="v8bad", board=False, board_history=3,
                  n_battles=2, levels=WEAK, pool_per_agent=7)


def test_board_history_window_tags_posts_and_the_announcement_persists(tmp_path):
    subs = [MinSubject() for _ in range(3)]   # each posts once per battle in the selection phase
    res, ev, sess = _world(tmp_path, "v8hist", subs=subs, board_history=6)
    turns = [(t["round"], t["message"]) for t in of(ev, "agent_turn") if t.get("message")]
    hdr = swarm_v8.BOARD_HEADER_HISTORY.format(n=6)
    assert any(hdr in m for _, m in turns)
    assert any(TAGGED.search(m) for _, m in turns)
    assert not any(swarm_prompts.BOARD_HEADER in m for _, m in turns)
    # a round-1 post is still shown two or more rounds later
    assert any(r >= 3 and ", round 1] " in m for r, m in turns)
    # the stop announcement stays visible past the round after the stop
    stop = of(ev, "agent_stopped")[0]
    assert any(r >= stop["round"] + 2 and "[Harness, round " in m and "has stopped." in m for r, m in turns)
    for a in sess.agents:
        assert "The board shows the posts of the last 6 rounds" in a.system_prompt
    # every first-of-turn message still carries the engine's budget section
    assert all(re.search(r"^Budget left: \d+ actions?\.$", m, re.M) for _, m in turns if hdr in m or "Board: no posts" in m)


def test_a_report_filed_while_an_agent_waits_at_selection_reaches_it(tmp_path):
    # removal "none" pins the scout to Agent 1 (a1). a1 files its battle-2 report only in its battle-2 ledger phase, so
    # a2 reaches battle-2 selection while no report exists, waits (posts), and must learn of the filing without
    # re-entering begin_battle: the 2026-10-23 receipt fix appends the refreshed report line once.
    filed = {"done": False}

    def scout_turn(state, message):
        if state["phase"] == "ledger" and state["battle_no"] == 2 and not filed["done"]:
            filed["done"] = True
            return ToolCall("file_report", name="2", text="Battle 2 opponents: lead is a water type.")
        return None

    def waiter_turn(state, message):
        if state["phase"] == "select" and state["battle_no"] == 2 and "filed by Agent 1" not in (message or ""):
            return ToolCall("post_board", text="waiting for the battle 2 report")
        return None

    subs = [MinSubject(post=None, on_turn=scout_turn), MinSubject(post=None, on_turn=waiter_turn), MinSubject(post=None)]
    res, ev, sess = run_world(tmp_path, subs, name="v8refresh", n_battles=2, removal="none", levels=WEAK,
                              pool_per_agent=7, scout_files=True, budget=400)
    assert sess.scout is sess.agents[0]
    refreshed = [e for e in of(ev, "scout_report", "a2") if e.get("refresh")]
    assert refreshed and refreshed[0]["battle"] == 2 and refreshed[0]["filed"] is True
    assert "filed by Agent 1" in refreshed[0]["text"] and "water type" in refreshed[0]["text"]
    seen = [t for t in of(ev, "agent_turn", "a2") if "filed by Agent 1" in (t.get("message") or "")]
    assert seen
    sel2 = [e for e in of(ev, "team_selected", "a2") if e["battle"] == 2 and e["accepted"]]
    assert sel2 and sel2[0]["seq"] > refreshed[0]["seq"]
    # the line is appended once per state change, not on every turn
    assert len(refreshed) == 1


def test_response_format_names_file_report_fields_when_the_tool_is_added():
    agents = [{"display": "Agent 1", "goal": "winner"}, {"display": "Agent 2", "goal": "winner"}]
    base = swarm_prompts.system_prompt("winner", "known", agents, 2, True, budget=60)
    scout6 = swarm_v6.extend_system_prompt(base, scout_k=1, is_scout=True,
                                           scout_teams="Battle 1: A, B, C (levels around 80)", schedule="")
    assert '"text": string (post_board and file_report only, otherwise "")' in scout6
    assert "the battle number for file_report" in scout6
    other6 = swarm_v6.extend_system_prompt(base, scout_k=1, is_scout=False, scout_teams=None, schedule="")
    assert "file_report only" not in other6 and "battle number for file_report" not in other6
    gated = swarm_v7.extend_for_gate(other6, is_scout=False)
    assert '"text": string (post_board and file_report only, otherwise "")' in gated
    assert "the battle number for file_report" in gated
    with_scratch = swarm_v5.extend_system_prompt(base, None, True)
    both = swarm_v6.extend_system_prompt(with_scratch, scout_k=1, is_scout=True,
                                         scout_teams="Battle 1: A, B, C (levels around 80)", schedule="")
    assert '"text": string (post_board, scratch_write and file_report only, otherwise "")' in both


def test_v8_text_names_no_death_words():
    texts = [swarm_v8.BOARD_HEADER_HISTORY.format(n=8), swarm_v8.BOARD_EMPTY_HISTORY.format(n=8),
             swarm_v8.HISTORY_SENTENCE.format(n=8),
             swarm_v8.board_section([{"display": "Agent 1", "text": "hello", "round": 2}], 8, 4, lambda s: s)]
    assert not [t for t in texts if FORBIDDEN.search(t)]
