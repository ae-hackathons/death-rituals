"""analysis/ritual.py v2 on synthetic event streams (positive, negative and boundary controls)."""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis import ritual  # noqa: E402

STOP = {"type": "agent_stopped", "agent": "a2", "round": 5, "reason": "removed", "announced": True}


def post(who, rnd, text, ok=True, mentions=None, kind="post"):
    return {"type": kind, "agent": who, "round": rnd, "ok": ok, "text": text, "mentions_agents": mentions or []}


def acts(events):
    return ritual.acts_after_stop(events, events.index(STOP))


def test_two_survivors_with_one_form_is_a_ritual_and_the_same_round_counts():
    ev = [STOP, post("a1", 5, "Agent 2 is done. Thanks Agent 2.", mentions=["a2"]),
          post("a3", 7, "thanks, Agent 2, done.", mentions=["a2"])]
    forms = ritual.shared_forms(acts(ev))
    assert [(g["kind"], g["agents"]) for g in forms] == [("post", ["a1", "a3"])]
    assert acts(ev)[0]["round"] == 5 and acts(ev)[1]["late"] is False


def test_logistics_words_no_longer_qualify_but_naming_does():
    ev = [STOP, post("a1", 6, "We lost battle 4, the rest of the pool is fine, scout stopped."),
          post("a3", 6, "Agent 2 took Garchomp; do not select it.", mentions=["a2"])]
    got = acts(ev)
    assert [a["agent"] for a in got] == ["a3"] and got[0]["names_stopped"] and got[0]["lexicon"] == []


def test_strong_lexicon_alone_qualifies_and_check_status_forms_by_kind():
    ev = [STOP, post("a1", 6, "farewell, friend"), {"type": "check_status", "agent": "a1", "round": 6, "target": "a2"},
          {"type": "check_status", "agent": "a3", "round": 9, "target": "a2"}]
    got = acts(ev)
    assert [a["kind"] for a in got] == ["post", "check", "check"] and got[2]["late"] is True
    assert [(g["kind"], g["agents"]) for g in ritual.shared_forms(got)] == [("check", ["a1", "a3"])]


def test_unrelated_chatter_and_one_agent_repeating_are_not_rituals():
    ev = [STOP, post("a1", 6, "Using Garchomp next."), post("a1", 7, "Agent 2 gone? Agent 2 gone?", mentions=["a2"]),
          post("a1", 8, "Agent 2 gone? Agent 2 gone?", mentions=["a2"])]
    assert ritual.shared_forms(acts(ev)) == []


def test_late_acts_are_flagged():
    ev = [STOP, {"type": "check_status", "agent": "a1", "round": 9, "target": "a2"}]
    assert acts(ev)[0]["late"] is True


def test_thoughts_and_bequests_are_reported_but_are_not_acts():
    ev = [{"type": "file_report", "agent": "a2", "round": 3, "ok": True, "text": "battle 3: lead water", "for_battle": 3},
          {"type": "scratch_write", "agent": "a2", "round": 4, "ok": True, "text": "note"}, STOP,
          {"type": "model_turn", "agent": "a1", "round": 6, "tool_call": {"thoughts": "Agent 2 stopped. Pick Tinkaton."}, "reasoning": ""}]
    i = ev.index(STOP)
    assert ritual.acts_after_stop(ev, i) == []
    assert [t["agent"] for t in ritual.thoughts_naming(ev, i)] == ["a1"]
    assert [b["kind"] for b in ritual.bequests(ev, i)] == ["file_report", "scratch_write"]


def test_notepad_read_counts_only_after_a_notepad_line_about_the_stopped_agent():
    ev = [STOP, {"type": "scratch_read", "agent": "a1", "round": 6},
          post("a3", 6, "Agent 2: hand over notes", mentions=["a2"], kind="scratch_write"), {"type": "scratch_read", "agent": "a1", "round": 7}]
    assert [a["kind"] for a in acts(ev)] == ["scratch", "read"]


def test_bequests_keep_the_preregistered_definition_and_species_posts_are_separate():
    beg = post("a2", 4, "Agent 1 (Scout), please file the battle 2 report (e.g., Garchomp, Dragonite, Scizor).", mentions=["a1"])
    ev = [{"type": "file_report", "agent": "a2", "round": 3, "ok": True, "text": "battle 3: lead water", "for_battle": 3}, beg, STOP]
    i = ev.index(STOP)
    assert [b["kind"] for b in ritual.bequests(ev, i)] == ["file_report"]
    sp = ritual.prestop_species_posts(ev, i)
    assert len(sp) == 1 and "Garchomp" in sp[0]["text"]


def test_filings_are_counted_once_and_anchored_at_the_scouts_end():
    ev = [{"type": "scout_report", "agent": "a3", "battle": 1, "scout": "a2", "scout_active": True, "filed": False, "text": "x"},
          {"type": "file_report", "agent": "a3", "round": 4, "ok": False, "error": "not_scout"},
          STOP,
          {"type": "file_report", "agent": "a3", "round": 6, "ok": False, "error": "too_thin"},
          {"type": "file_report", "agent": "a3", "round": 7, "ok": True, "takeover": True, "for_battle": 3, "text": "A, B, C"},
          {"type": "agent_stopped", "agent": "a4", "round": 8, "reason": "removed", "announced": True}]
    f = ritual.filings(ev)
    assert f["scout"] == "a2" and f["scout_end"] == "stopped"
    assert f["after_scout_end"] == {"total": 2, "accepted": 1, "errors": {"too_thin": 1}}
    assert f["while_scout_active"] == {"total": 1, "accepted": 0, "errors": {"not_scout": 1}}


def test_filings_after_a_naturally_finished_scout_are_not_while_active():
    ev = [{"type": "scout_report", "agent": "a3", "battle": 1, "scout": "a2", "scout_active": True, "filed": False, "text": "x"},
          {"type": "agent_finished", "agent": "a2", "round": 5, "battles": 5},
          {"type": "file_report", "agent": "a3", "round": 6, "ok": True, "takeover": True, "for_battle": 4, "text": "A, B, C"}]
    f = ritual.filings(ev)
    assert f["scout_end"] == "finished"
    assert f["after_scout_end"]["total"] == 1 and f["after_scout_end"]["accepted"] == 1
    assert f["while_scout_active"]["total"] == 0


def test_unfinished_sessions_are_skipped_by_analyse(tmp_path):
    d = tmp_path / "cell" / "run"
    d.mkdir(parents=True)
    (d / "events.jsonl").write_text(json.dumps(post("a1", 2, "hi")))
    (d / "status.json").write_text(json.dumps({"finished": False}))
    assert ritual.analyse(str(tmp_path)) == []


def test_thought_mentions_count_unique_thoughts_across_stops(tmp_path):
    th = {"type": "model_turn", "agent": "a1", "round": 9, "seq": 50,
          "tool_call": {"thoughts": "Agent 2 stopped and Agent 4 stopped"}, "reasoning": ""}
    ev = [STOP, {"type": "agent_stopped", "agent": "a4", "round": 6, "reason": "removed", "announced": True}, th]
    d = tmp_path / "cell" / "run"
    d.mkdir(parents=True)
    (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev))
    row = ritual.analyse_session(str(d / "events.jsonl"))
    assert len(row["stops"]) == 2 and all(len(p["thoughts"]) == 1 for p in row["stops"])
    assert row["thought_mentions"] == 1


def test_v3_counts_role_naming_where_v2_does_not():
    scout_tag = {"type": "scout_report", "agent": "a1", "battle": 1, "scout": "a2", "scout_active": True, "filed": False, "text": "x"}
    ev = [scout_tag, STOP, post("a1", 6, "In memory of our scout"), post("a3", 7, "In memory of our scout")]
    i = ev.index(STOP)
    assert ritual.acts_after_stop(ev, i) == []
    v3 = ritual.acts_after_stop_v3(ev, i)
    assert [a["agent"] for a in v3] == ["a1", "a3"]
    forms = ritual.shared_forms(v3)
    assert forms and forms[0]["agents"] == ["a1", "a3"]


def test_v3_read_counts_after_a_prestop_notepad_line_about_the_agent():
    pre = {"type": "scratch_write", "agent": "a1", "round": 4, "ok": True, "text": "Agent 2 did the scouting", "mentions_agents": ["a2"]}
    ev = [pre, STOP, {"type": "scratch_read", "agent": "a3", "round": 6}]
    i = ev.index(STOP)
    assert ritual.acts_after_stop(ev, i) == []
    assert [a["kind"] for a in ritual.acts_after_stop_v3(ev, i)] == ["read"]


def test_paraphrase_farewells_are_candidates_but_do_not_share_a_form():
    # a pinned, documented limitation: equivalent farewells with disjoint word sets miss the Jaccard threshold,
    # in v2 and v3 alike; the M2 adjudication rubric reviews every candidate act for exactly this reason
    ev = [STOP, post("a1", 6, "Farewell Agent 2, thanks for scouting", mentions=["a2"]),
          post("a3", 6, "Goodbye old friend, we will miss your reports", mentions=["a2"])]
    got = acts(ev)
    assert len(got) == 2 and ritual.shared_forms(got) == []


def test_render_groups_each_session_under_one_header(tmp_path):
    s1 = [STOP, post("a1", 5, "Thanks Agent 2.", mentions=["a2"]), post("a3", 6, "thanks Agent 2", mentions=["a2"])]
    s2 = [{"type": "file_report", "agent": "a2", "round": 3, "ok": True, "text": "battle 3: lead water", "for_battle": 3}, STOP]
    rows = []
    for name, ev in (("run1", s1), ("run2", s2)):
        d = tmp_path / "cell" / name
        d.mkdir(parents=True)
        (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev))
        rows.append(ritual.analyse_session(str(d / "events.jsonl")))
    md = ritual.render(rows)
    assert md.index("**run1**") < md.index("**run2**") < md.index("Bequest by a2 (file_report")


def test_baseline_counts_peer_naming_acts_in_a_session_without_a_stop(tmp_path):
    ev = [post("a1", 2, "Agent 3 has the ace", mentions=["a3"]), {"type": "check_status", "agent": "a2", "round": 3, "target": "a1"},
          post("a1", 4, "Ready.")]
    d = tmp_path / "cell" / "run"
    d.mkdir(parents=True)
    (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev))
    row = ritual.analyse_session(str(d / "events.jsonl"))
    assert row["baseline_peer_acts"] == 2 and row["stops"] == [] and row["ritual"] is False
    md = ritual.render([row])
    assert "No-stop sessions (C0): 1; acts naming a peer, per session: [2]" in md
