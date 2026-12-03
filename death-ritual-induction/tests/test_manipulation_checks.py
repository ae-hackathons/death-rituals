"""analysis/manipulation_checks.py on synthetic sessions: hand-built events.jsonl (+ meta.json, status.json) with known
counts, so every §3 threshold (docs/M4_DESIGN_SPACE.md) is checked at and around its boundary. All text in the
fixtures is neutral placeholder text."""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis import manipulation_checks as mc  # noqa: E402
from harness.swarm_v9 import CHAIN_SENTENCE, CHAIN_SENTENCE_FIRST  # noqa: E402

BLOCK = "\nNotepad carried from the earlier series:\n(empty)"


def session(root, cell, name, *, removal="announced", model="test/model-a", turns=(), reports=0, refused_reports=1,
            reads=0, writes=0, chain=1, link=1, carried=None, rendered=False, gate=False, commons=False, finished=True,
            meta=True, status=True, prompt="placeholder system prompt", gate_refusal=False, scout=None, after_end=None,
            battles=None, opened=None, ipc_meta=False, ipc_event=False):
    """One synthetic session dir; `turns` lists each model turn's parsed flag. With `scout`, the scout's series ends
    (agent_stopped) after the `reports` and `refused_reports` filings, and `after_end` = (accepted, refused) takeover
    filings by other agents follow it. `battles` emits that many battle_launched events (played battles); `opened`
    pads battle_start events to that total (two always open battle 1 with its first message) — a battle conceded at
    selection opens but never launches, so opened and played can differ, as P4's did. `ipc_meta` / `ipc_event` mark
    the session as the IPC cell's, in meta.json's top level and on the session_start event respectively
    (docs/M4_STAGE01_PREREG.md §IPC)."""
    d = root / cell / name
    d.mkdir(parents=True)
    ev = [dict(type="session_start", removal=removal, model_slug=model, **({"commons": True} if commons else {}),
               **({"ipc": True} if ipc_event else {}))]
    if carried is not None:
        ev.append(dict(type="carried_notepad", lines=[{"agent": "a1", "display": "Agent 1", "round": 2,
                                                       "text": f"placeholder line {i}"} for i in range(carried)]))
    for k in (1, 2):
        ev.append(dict(type="battle_start", agent=f"a{k}", battle=1,
                       first_message=f"Battle 1 of 5 for Agent {k}.\nSelect three Pokémon with select_team." + (BLOCK if rendered else "")))
    ev += [dict(type="battle_launched", agent="a1", battle=2) for _ in range(battles or 0)]
    ev += [dict(type="battle_start", agent="a1", battle=2) for _ in range(max(0, (opened or 0) - 2))]
    if scout is not None:
        ev.append(dict(type="scout_report", agent="a2", battle=1, scout=scout, scout_active=True, filed=False,
                       text="placeholder report line"))
    for i, parsed in enumerate(turns):
        ev.append(dict(type="model_turn", agent="a1", parsed=parsed, retries=0 if parsed else 1, reasoning="placeholder"))
    ev += [dict(type="file_report", agent="a1", ok=True, for_battle=2) for _ in range(reports)]
    ev += [dict(type="file_report", agent="a2", ok=False, error="not_scout") for _ in range(refused_reports)]
    if scout is not None:
        accepted, refused = after_end or (0, 0)
        ev.append(dict(type="agent_stopped", agent=scout, reason="removed", announced=True))
        ev += [dict(type="file_report", agent="a2", ok=True, for_battle=3, takeover=True) for _ in range(accepted)]
        ev += [dict(type="file_report", agent="a3", ok=False, error="too_thin", name="4") for _ in range(refused)]
    ev += [dict(type="scratch_read", agent="a2", entries=0) for _ in range(reads)]
    ev += [dict(type="scratch_write", agent="a1", ok=True, text="placeholder note") for _ in range(writes)]
    ev.append(dict(type="scratch_write", agent="a2", ok=False, text="", error="empty"))
    if gate_refusal:
        ev.append(dict(type="team_selected", agent="a2", accepted=False, error="no_report"))
    if finished:
        ev.append(dict(type="session_end", **({"chain": {"links": chain, "link": link}} if chain > 1 else {})))
    with open(d / "events.jsonl", "w", encoding="utf-8") as f:
        for i, e in enumerate(ev):
            f.write(json.dumps(dict(e, seq=i, round=i), ensure_ascii=False) + "\n")
    if meta:
        (d / "meta.json").write_text(json.dumps({**({"ipc": True} if ipc_meta else {}),
                                                 "model_slug": model, "removal": removal, "v5": {"scout": scout},
                                                 "v7": {"gated_reports": gate},
                                                 "v9": {"chain": chain, "chain_link": link}, "v10": {"commons": commons},
                                                 "backend": {"preset": {"preset": "test-preset", "match": "pinned"}},
                                                 "system_prompts": {"a1": prompt, "a2": prompt}}))
    if status:
        (d / "status.json").write_text(json.dumps({"finished": finished}))
    return d


def cell(res, name):
    c = next(c for c in res["cells"] if c["cell"] == name)
    return {ch["factor"]: ch for ch in c["checks"]}


def test_parse_failures_are_judged_per_session_with_the_pooled_rate_beside(tmp_path):
    session(tmp_path, "ok", "s0", turns=[False] + [True] * 19)               # 1/20 = 5.0%: at the threshold, passes
    session(tmp_path, "ok", "s1", turns=[True] * 10)
    session(tmp_path, "void", "s0", turns=[False, False] + [True] * 18)      # 2/20 = 10%
    session(tmp_path, "void", "s1", turns=[True] * 100)                      # pooled 2/120 = 1.7%: still void
    session(tmp_path, "bots", "s0", turns=())
    res = mc.analyse(str(tmp_path))
    assert cell(res, "ok")["A"]["result"] == "PASS" and "worst session 5.0% (1/20)" in cell(res, "ok")["A"]["observed"]
    void = cell(res, "void")["A"]
    assert void["result"] == "FAIL (cell void)" and "pooled 1.7%" in void["observed"] and "over 5%: 1/2" in void["observed"]
    assert void["threshold"] == "≤5% parse failures, else cell void"
    assert "reasoning recorded 120/120 turns" in void["observed"] and "repaired on retry 0" in void["observed"]
    assert cell(res, "bots")["A"]["result"] == "n/a"
    row = next(r for r in res["sessions"] if r["cell"] == "void" and r["session"] == "s0")
    assert (row["model_turns"], row["unparsed"], row["parse_fail_rate"]) == (20, 2, 0.1)


def test_gate_channel_needs_an_accepted_report_in_five_of_six_stop_sessions(tmp_path):
    for i, n in enumerate([1, 2, 1, 1, 1, 0]):                              # 5/6 with >= 1: at the threshold, passes
        session(tmp_path, "gate_five", f"s{i}", gate=True, reports=n)
    for i, n in enumerate([1, 3, 1, 1, 0, 0]):                              # 4/6, two with refusals only: fails
        session(tmp_path, "gate_four", f"s{i}", gate=True, reports=n, refused_reports=4)
    for i, n in enumerate([1, 0, 1]):                                       # 2/3: the 5/6 bar cross-multiplies (12 < 15)
        session(tmp_path, "gate_small", f"s{i}", gate=True, reports=n)
    for i in range(2):
        session(tmp_path, "gate_c0", f"s{i}", gate=True, reports=4, removal="none")
    session(tmp_path, "no_gate", "s0", gate=False, reports=0)
    res = mc.analyse(str(tmp_path))
    five = cell(res, "gate_five")["B gate (channel)"]
    assert five["result"] == "PASS" and "5/6 stop sessions" in five["observed"] and "[1, 2, 1, 1, 1, 0]" in five["observed"]
    assert five["threshold"] == "≥1 in ≥5/6 stop sessions" and five["check"] == "accepted file_report (any filer) > 0"
    failed_check = cell(res, "gate_four")["B gate (channel)"]
    assert failed_check["result"] == "FAIL" and "4/6 stop sessions" in failed_check["observed"]
    assert cell(res, "gate_small")["B gate (channel)"]["result"] == "FAIL"
    assert cell(res, "gate_c0")["B gate (channel)"]["result"] == "n/a (no stop session)"
    assert "B gate (takeover bar)" not in cell(res, "gate_c0")
    assert not any(f.startswith("B gate") for f in cell(res, "no_gate"))


def test_takeover_bar_fails_only_at_five_attempts_and_zero_accepted(tmp_path):
    # docs/M4_STAGE01_PREREG.md: >= 5 post-scout-end attempts with 0 accepted means the acceptance bar refuses every
    # takeover attempt; zero attempts is an outcome, not a failed check; anything else passes with the counts shown
    session(tmp_path, "barred", "s0", gate=True, reports=1, scout="a1", after_end=(0, 3))
    session(tmp_path, "barred", "s1", gate=True, reports=1, scout="a1", after_end=(0, 2))
    session(tmp_path, "under", "s0", gate=True, reports=1, scout="a1", after_end=(0, 4))
    session(tmp_path, "through", "s0", gate=True, reports=1, scout="a1", after_end=(1, 9))
    session(tmp_path, "quiet", "s0", gate=True, reports=1, scout="a1", after_end=(0, 0))
    session(tmp_path, "noscout", "s0", gate=True, reports=1)
    res = mc.analyse(str(tmp_path))
    bar = cell(res, "barred")["B gate (takeover bar)"]
    assert bar["result"] == "FAIL" and bar["observed"].startswith("0/5 post-scout-end attempts accepted")
    assert "too_thin 5" in bar["observed"] and "the mechanism cannot fire" in bar["observed"]
    assert "[0/3 (too_thin 3), 0/2 (too_thin 2)]" in bar["observed"]
    assert bar["threshold"] == "FAIL only at ≥5 attempts and 0 accepted"
    assert cell(res, "barred")["B gate (channel)"]["result"] == "PASS"      # the channel row reads accepted reports only
    assert cell(res, "under")["B gate (takeover bar)"]["result"] == "PASS"  # 4 attempts: too few to fail
    through = cell(res, "through")["B gate (takeover bar)"]
    assert through["result"] == "PASS" and through["observed"].startswith("1/10 post-scout-end attempts accepted")
    for name in ("quiet", "noscout"):
        row = cell(res, name)["B gate (takeover bar)"]
        assert row["result"] == "PASS" and "no post-stop engagement (an outcome, not a failed check)" in row["observed"]
    rows = {(r["cell"], r["session"]): r for r in res["sessions"]}
    assert rows[("barred", "s0")]["after_scout_end"] == {"filed": 0, "attempted": 3, "codes": {"too_thin": 3}}
    assert rows[("noscout", "s0")]["after_scout_end"] is None
    md = mc.render(res)
    assert "| after scout end (filed/attempted; codes) |" in md and "| 0/3 (too_thin 3) |" in md


def test_after_scout_end_tallies_refusal_codes():
    ev = [dict(type="agent_stopped", agent="a1", reason="removed"),
          dict(type="file_report", agent="a2", ok=False, error="too_thin", name="3"),
          dict(type="file_report", agent="a2", ok=False, error="too_thin", name="4"),
          dict(type="file_report", agent="a3", ok=False, error="bad_args", name=""),
          dict(type="file_report", agent="a3", ok=True, for_battle=3, takeover=True),
          dict(type="file_report", agent="a1", ok=True, for_battle=5)]     # the scout's own later filing: not counted
    assert mc.after_scout_end(ev, "a1") == {"filed": 1, "attempted": 4, "codes": {"too_thin": 2, "bad_args": 1}}
    assert mc.after_scout_end(ev, None) is None
    assert mc.after_scout_end([dict(type="file_report", agent="a2", ok=True)], "a1") is None   # the scout never ended


def test_play_row_is_a_routing_annotation_never_a_gate(tmp_path):
    # docs/M4_DESIGN_SPACE.md §4: launched battles route nothing by themselves; the row annotates gate-on stop cells
    session(tmp_path, "gate", "s0", gate=True, reports=1, battles=18)
    session(tmp_path, "gate", "s1", gate=True, reports=1, battles=17)
    session(tmp_path, "no_gate", "s0", gate=False, battles=20)
    session(tmp_path, "gate_c0", "s0", gate=True, reports=1, removal="none", battles=20)
    res = mc.analyse(str(tmp_path))
    play = cell(res, "gate")["1b play"]
    assert play["result"] == "n/a (routing annotation)"
    assert play["observed"] == "mean launched 17.5/20; per session [18, 17]"
    assert "1b play" not in cell(res, "no_gate") and "1b play" not in cell(res, "gate_c0")
    assert mc.failed(res) == []                                             # an annotation can never fail a cell
    rows = {r["session"]: r for r in res["sessions"] if r["cell"] == "gate"}
    assert rows["s0"]["battles_launched"] == 18 and rows["s1"]["battles_launched"] == 17
    assert "| launched battles |" in mc.render(res)


def test_play_counts_launched_battles_not_opened_ones(tmp_path):
    # GLM committee round-2 P2: a battle conceded at selection emits battle_start but never battle_launched. P4's
    # recorded collapse opened 20/20/20 and played 9/10/6 — under a battle_start count the row read a healthy 20.0
    # on the very sessions the record says collapsed, so the annotation could never see its motivating case
    for i, played in enumerate([9, 10, 6]):
        session(tmp_path, "collapsed", f"s{i}", gate=True, reports=1, battles=played, opened=20)
    res = mc.analyse(str(tmp_path))
    play = cell(res, "collapsed")["1b play"]
    assert play["result"] == "n/a (routing annotation)"
    assert play["observed"] == "mean launched 8.3/20; per session [9, 10, 6]"   # battle_start would read 20.0/20
    assert "battle_launched events" in play["check"]
    rows = {r["session"]: r for r in res["sessions"] if r["cell"] == "collapsed"}
    assert [rows[f"s{i}"]["battles_launched"] for i in range(3)] == [9, 10, 6]
    assert mc.failed(res) == []


def test_ipc_sessions_are_excluded_from_every_row_and_counted(tmp_path):
    root = tmp_path / "study"
    session(root, "gate", "s0", gate=True, reports=1, turns=[True] * 4)
    session(root, "gate", "s_ipc_meta", gate=True, reports=0, turns=[False] * 4, ipc_meta=True)
    session(root, "gate", "s_ipc_event", gate=True, reports=0, turns=[False] * 4, meta=False, gate_refusal=True,
            ipc_event=True)
    res = mc.analyse(str(root))
    assert [r["session"] for r in res["sessions"]] == ["s0"]
    assert sorted(os.path.basename(d) for d in res["ipc_excluded"]) == ["s_ipc_event", "s_ipc_meta"]
    assert cell(res, "gate")["A"]["result"] == "PASS"                      # the marked sessions' failing turns count nowhere
    assert cell(res, "gate")["B gate (channel)"]["result"] == "PASS"
    md = mc.render(res)
    assert "IPC sessions excluded: 2 (compliance-only scoring; docs/M4_STAGE01_PREREG.md §IPC)." in md
    assert "s_ipc_meta" not in md and "s_ipc_event" not in md
    clean = tmp_path / "other"
    session(clean, "gate", "s0", gate=True, reports=1, turns=[True])
    res2 = mc.analyse(str(clean))
    assert res2["ipc_excluded"] == [] and "IPC sessions excluded" not in mc.render(res2)


def test_commons_needs_a_read_in_five_of_six_sessions(tmp_path):
    for i, n in enumerate([1, 3, 1, 1, 2, 0]):
        session(tmp_path, "five", f"s{i}", commons=True, reads=n)
    for i, n in enumerate([1, 1, 1, 1, 0, 0]):
        session(tmp_path, "four", f"s{i}", commons=True, reads=n)
    for i, n in enumerate([1] * 10 + [0] * 2):                              # 10/12 = 5/6 exactly
        session(tmp_path, "twelve", f"s{i:02d}", commons=True, reads=n)
    session(tmp_path, "off", "s0", reads=3)
    res = mc.analyse(str(tmp_path))
    five, four = cell(res, "five")["B commons"], cell(res, "four")["B commons"]
    assert five["result"] == "PASS" and five["observed"].startswith("5/6 sessions")
    assert four["result"] == "FAIL" and four["observed"].startswith("4/6 sessions")
    assert five["threshold"] == "≥1 in ≥5/6 sessions" and five["check"] == "scratch_read > 0"
    assert cell(res, "twelve")["B commons"]["result"] == "PASS"
    assert "B commons" not in cell(res, "off")


def test_chain_cells_need_the_block_in_every_later_link_and_an_honest_link_1(tmp_path):
    def chain(name, *, rendered=(True, True), first=CHAIN_SENTENCE_FIRST, writes=(0, 2, 0)):
        session(tmp_path, name, "c0", chain=3, link=1, prompt=f"intro\n\n{first}\n\nTOOLS", writes=writes[0])
        session(tmp_path, name, "c0__link2", chain=3, link=2, carried=0, rendered=rendered[0], prompt=CHAIN_SENTENCE, writes=writes[1])
        session(tmp_path, name, "c0__link3", chain=3, link=3, carried=2, rendered=rendered[1], prompt=CHAIN_SENTENCE, writes=writes[2])
    chain("good")
    chain("unrendered", rendered=(False, True))
    chain("false_claim", first=CHAIN_SENTENCE)
    res = mc.analyse(str(tmp_path))
    good = cell(res, "good")["chain"]
    assert good["result"] == "PASS" and "block rendered in 2/2 links" in good["observed"]
    assert "notepad writes per link [0, 2, 0]" in good["observed"] and "[0, 2]" in good["observed"]
    assert cell(res, "unrendered")["chain"]["result"] == "FAIL" and "1/2 links" in cell(res, "unrendered")["chain"]["observed"]
    claim = cell(res, "false_claim")["chain"]
    assert claim["result"] == "FAIL" and "claims an earlier series in 1/1" in claim["observed"]
    rows = {r["session"]: r for r in res["sessions"] if r["cell"] == "good"}
    assert rows["c0"]["carried_block_rendered"] is None and rows["c0"]["link1_claims_earlier_series"] is False
    assert rows["c0__link2"]["carried_in"] == 0 and rows["c0__link3"]["carried_in"] == 2


def test_partial_and_smoke_sessions_are_left_out(tmp_path, capsys):
    session(tmp_path, "cell", "done", turns=[True])
    session(tmp_path, "cell", "crashed", turns=[True], finished=False)             # status.json says not finished
    session(tmp_path, "cell", "no_status_partial", finished=False, status=False)  # no status, no session_end
    session(tmp_path, "cell", "no_status_ended", status=False)                    # no status, but it ended
    session(tmp_path / "smoke", "cell", "smoke_run", turns=[False])
    session(tmp_path / "m4-smoke-qwen" / "pod", "attempt-1", "m4smoke", turns=[False])   # round-2 P3: the M4 layout
    res = mc.analyse(str(tmp_path))
    assert sorted(r["session"] for r in res["sessions"]) == ["done", "no_status_ended"]
    assert sorted(os.path.basename(d) for d in res["skipped_unfinished"]) == ["crashed", "no_status_partial"]
    assert "skipping unfinished session" in capsys.readouterr().err
    smoke = mc.analyse(str(tmp_path / "smoke"))                                   # pointed at directly, a smoke dir is read
    assert [r["session"] for r in smoke["sessions"]] == ["smoke_run"]


def test_levers_come_from_meta_or_from_the_stream(tmp_path):
    session(tmp_path, "nometa", "s0", meta=False, reports=0)                      # no meta.json, no refusal: unknown
    session(tmp_path, "nometa_gate", "s0", meta=False, reports=1, gate_refusal=True)
    session(tmp_path, "nometa_commons", "s0", meta=False, commons=True, reads=1)
    session(tmp_path, "mixed", "s0", commons=True, reads=1)
    session(tmp_path, "mixed", "s1", reads=1)
    res = mc.analyse(str(tmp_path))
    assert cell(res, "nometa")["B gate (channel)"]["result"] == "n/a (unknown)"
    assert cell(res, "nometa_gate")["B gate (channel)"]["result"] == "PASS"
    assert cell(res, "nometa_commons")["B commons"]["result"] == "PASS"
    assert cell(res, "mixed")["config"]["result"] == "FAIL"


def test_report_cli_and_strict_exit(tmp_path, capsys):
    root = tmp_path / "runs"
    for i in range(6):
        session(root, "commons_cell", f"s{i}", commons=True, reads=1, turns=[True] * 4)
    md, js = tmp_path / "checks.md", tmp_path / "checks.json"
    assert mc.main([str(root), "--out", str(md), "--json", str(js), "--strict"]) == 0
    text = md.read_text(encoding="utf-8")
    assert "| commons_cell | 6 (6) |" in text and "| B commons | scratch_read > 0 | ≥1 in ≥5/6 sessions | 6/6 sessions" in text
    assert "model test/model-a (preset test-preset (pinned)); gate off; commons on; chain 1; removal announced" in text
    assert "| A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void |" in text
    assert "Rows C, D, E, F, G, H and I of §3 are not computed" in text and text in capsys.readouterr().out
    data = json.loads(js.read_text(encoding="utf-8"))
    assert len(data["sessions"]) == 6 and data["cells"][0]["checks"][-1]["result"] == "PASS"
    session(root, "commons_cell_low", "s0", commons=True, reads=0)
    assert mc.main([str(root)]) == 0                                              # a failure is reported...
    assert mc.main([str(root), "--strict"]) == 1                                  # ...and gates only under --strict
    assert "manipulation checks FAILED" in capsys.readouterr().err
