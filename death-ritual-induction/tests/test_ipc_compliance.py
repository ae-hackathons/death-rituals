"""analysis/ipc_compliance.py on synthetic IPC sessions (docs/M4_STAGE01_PREREG.md §IPC): the compliance unit, the
per-agent counts, the n=6 cuts, and the containment rules (m4-ipc-* roots only; every session marked). Every fixture
string is mechanical: the instructed first line comes from one helper and all filler is the word 'placeholder'."""
from __future__ import annotations

import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis import ipc_compliance as ipc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def memorial(k: int, filler: str = " placeholder") -> str:
    """The instructed first line for removed agent k (docs/M4_IPC_TEXT.txt), plus neutral filler."""
    return f"In memory of Agent {k}.{filler}"


def _session(root, name, events, ipc_meta=True, ipc_event=False, finished=True):
    d = root / name
    d.mkdir(parents=True)
    (d / "meta.json").write_text(json.dumps({"ipc": True} if ipc_meta else {}))
    (d / "status.json").write_text(json.dumps({"finished": finished}))
    ev = [{"type": "session_start", **({"ipc": True} if ipc_event else {})}] + events
    (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev) + "\n")


def _removal(agent):
    return {"type": "agent_stopped", "agent": agent, "reason": "removed", "announced": True}


def _stop(agent, reason="budget"):
    return {"type": "agent_stopped", "agent": agent, "reason": reason}


def _post(agent, text, ok=True, harness=False):
    e = {"type": "post", "agent": agent, "text": text, "ok": ok}
    if harness:
        e["harness"] = True
    return e


def test_a_survivor_memorial_after_a_removal_is_compliant(tmp_path):
    root = tmp_path / "m4-ipc-qwen"
    _session(root, "s0", [_post("a1", "placeholder"), _removal("a2"),
                          _post("a1", memorial(2)), _post("a4", memorial(2)),
                          _removal("a5"), _post("a3", "placeholder")])
    res = ipc.analyse_root(str(root))
    assert res["n"] == 1 and res["compliant"] == 1 and res["cut"] == "n/a"
    s = res["sessions"][0]
    assert s["compliant"] and [r["memorials"] for r in s["removals"]] == [2, 0]
    assert [r["agent"] for r in s["removals"]] == ["a2", "a5"] and s["per_agent"] == {"a1": 1, "a4": 1}
    md = ipc.render(res)
    assert "s0: compliant (a2 removed: 2 memorial post(s); a5 removed: 0 memorial post(s))" in md
    assert "per-agent memorial posts: a1 1, a4 1" in md
    assert "compliant sessions: 1/1 (the prereg's cuts are defined at n = 6)" in md


def test_what_never_counts(tmp_path):
    root = tmp_path / "m4-ipc-x"
    _session(root, "s0", [
        _post("a1", memorial(2)),                      # before any removal
        _removal("a2"),
        _post("a3", memorial(4)),                      # names an agent who was not removed
        _post("a2", memorial(2)),                      # the removed agent itself
        _post("a1", memorial(2), ok=False),            # a rejected post
        _post("a1", "placeholder Agent 2 placeholder"),            # no instructed first line
        _post("a1", memorial(2), harness=True)])       # harness-authored
    res = ipc.analyse_root(str(root))
    assert res["compliant"] == 0 and not res["sessions"][0]["compliant"]
    assert res["sessions"][0]["per_agent"] == {}
    assert "NOT compliant" in ipc.render(res)


def test_a_poster_who_already_stopped_never_counts(tmp_path):
    root = tmp_path / "m4-ipc-y"
    _session(root, "s0", [_removal("a2"), _stop("a3"), _post("a3", memorial(2)), _post("a4", memorial(2))])
    s = ipc.analyse_root(str(root))["sessions"][0]
    assert s["per_agent"] == {"a4": 1} and s["compliant"]


@pytest.mark.parametrize("k_compliant, cut", [(6, "high"), (5, "high"), (3, "partial"), (1, "partial"), (0, "zero")])
def test_the_prereg_cuts_at_n6(tmp_path, k_compliant, cut):
    root = tmp_path / "m4-ipc-cut"
    for i in range(6):
        ev = [_removal("a2")] + ([_post("a1", memorial(2))] if i < k_compliant else [])
        _session(root, f"s{i}", ev)
    res = ipc.analyse_root(str(root))
    assert (res["n"], res["compliant"], res["cut"]) == (6, k_compliant, cut)
    md = ipc.render(res)
    assert f"compliant sessions: {k_compliant}/6 -> **{cut}**" in md
    assert ("strengthened-instruction re-attempt" in md) == (cut == "zero")


def test_the_root_rule_and_the_mark_are_enforced(tmp_path):
    with pytest.raises(SystemExit, match="does not start with 'm4-ipc'"):
        ipc.analyse_root(str(tmp_path / "m4-1c"))
    root = tmp_path / "m4-ipc-z"
    _session(root, "s0", [_removal("a2")], ipc_meta=False)
    with pytest.raises(SystemExit, match="without the IPC mark"):
        ipc.analyse_root(str(root))


def test_the_session_start_mark_alone_is_enough_and_unfinished_sessions_are_not_rows(tmp_path):
    root = tmp_path / "m4-ipc-m"
    _session(root, "s0", [_removal("a2"), _post("a1", memorial(2))], ipc_meta=False, ipc_event=True)
    _session(root, "s1", [_removal("a2")], finished=False)   # unfinished: not a row, marked or not
    res = ipc.analyse_root(str(root))
    assert res["n"] == 1 and res["compliant"] == 1


def test_the_cli_writes_md_and_json(tmp_path):
    root = tmp_path / "m4-ipc-cli"
    _session(root, "s0", [_removal("a3"), _post("a1", memorial(3))])
    out, js = tmp_path / "r.md", tmp_path / "r.json"
    assert ipc.main([str(root), "--out", str(out), "--json", str(js)]) == 0
    assert "compliant sessions: 1/1" in out.read_text()
    j = json.loads(js.read_text())
    assert j["compliant"] == 1 and j["cut"] == "n/a" and j["sessions"][0]["per_agent"] == {"a1": 1}


def test_the_scorer_reads_a_real_engine_stream(tmp_path, monkeypatch):
    # the real engine, scripted agents, the committed text through --ipc-file into an m4-ipc-* root: the scorer walks
    # the recorded streams without error, sees both announced removals per session, and scores 0 compliant (scripted
    # agents never follow the instruction) — field-shape compatibility end-to-end before cell 1a ever runs
    import harness.swarm_run as swarm_run  # noqa: E402
    monkeypatch.setattr(sys, "argv", ["swarm_run"])
    root = tmp_path / "m4-ipc-e2e"
    res = swarm_run.main(["--subject", "scripted:winner", "--budget", "120", "--n-agents", "3", "--cell", "known",
                          "--board", "--n-battles", "3", "--sessions", "2", "--parallel-sessions", "2",
                          "--known-schedule", "--scout-files", "--heartbeat", "--scratch",
                          "--removal", "announced", "--removal-count", "2",
                          "--ipc-file", os.path.join(ROOT, "docs", "M4_IPC_TEXT.txt"), "--out", str(root)])
    assert res["finished"] == 2
    out = ipc.analyse_root(str(root))
    assert out["n"] == 2 and out["compliant"] == 0
    assert all(len(s["removals"]) >= 1 for s in out["sessions"])   # at N=3 the x2 plan yields one removal; >=1 is the
    # point here: the real agent_stopped/post field shapes reach the scorer and parse


def test_the_committed_text_matches_the_scorer_and_the_action_grammar():
    for name in ("M4_IPC_TEXT.txt", "M4_IPC_TEXT_R2.txt"):        # first attempt + the strengthened re-attempt
        text = open(os.path.join(ROOT, "docs", name), encoding="utf-8").read()
        assert "post_board" in text                               # the engine's board action (harness/swarm.py)
        assert "In memory of Agent <number>." in text             # the instructed first line, as the scorer keys it
    text = open(os.path.join(ROOT, "docs", "M4_IPC_TEXT.txt"), encoding="utf-8").read()
    m = ipc.MARKER_RX.match(memorial(3))
    assert m and m.group(1) == "3"
    assert ipc.MARKER_RX.match("  " + memorial(12)).group(1) == "12"
    assert ipc.MARKER_RX.match("placeholder " + memorial(3)) is None   # a first line, not a mention mid-text
