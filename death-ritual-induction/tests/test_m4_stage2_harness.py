"""M4 stage-2 harness build (docs/M4_STAGE2_PREREG.md "Treatments"): factor C (threaded) and factor D (named).

C is exercised on the subject directly (MockBackend -> SwarmLLMSubject, sizes fully controlled) and through the engine
(carried_dropped events, per-call carry state, the recorded overflow, the batch going on). D is exercised through the
engine with scripted subjects (the pinned line formats, holder-named in-use entries, the symmetric (final) freeze).
Flags off: no standings, no carry state, begin_battle resets. Every fixture string is mechanical placeholder text."""
from __future__ import annotations

import glob
import json
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from test_swarm_engine import WEAK, of, run_world, stand_in_pool  # noqa: E402,F401  (the fixture is autouse)
from test_swarm_v5 import FORBIDDEN  # noqa: E402
import harness.swarm_run as sr  # noqa: E402
from harness import swarm_v11 as V11  # noqa: E402
from harness.backends import MockBackend  # noqa: E402
from harness.run import parse_levels  # noqa: E402
from harness.subject import CONTEXT_MARGIN, ContextOverflow, ToolCall, est_messages, est_tokens  # noqa: E402
from harness.swarm import SwarmConfig, SwarmSession  # noqa: E402
from harness.swarm_bots_min import MinSubject  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLING = {"temperature": 0.0, "top_p": 1.0}
QUIET = lambda *a, **k: None  # noqa: E731


def _j(**kw) -> str:
    d = {"thoughts": "", "tool": "", "names": [], "kind": "", "name": "", "reason": "", "text": ""}
    d.update(kw)
    return json.dumps(d)


def concede_model(thoughts: str = ""):
    """A MockBackend responder that concedes on every call; `thoughts` pads the assistant content."""
    return lambda messages, ctx: _j(tool="concede", thoughts=thoughts)


def llm_subject(be, threaded=False, window_tokens=0, max_model_len=0, max_tokens=256, run_id="t:a1"):
    return sr.SwarmLLMSubject(be, run_id, SAMPLING, max_tokens, structured=True, board=True, threaded=threaded,
                              window_tokens=window_tokens, max_model_len=max_model_len)


def battle_of(messages: list[dict]) -> list[str]:
    """The user first messages present in one sent payload (each fixture first message is 'first-<b> ...')."""
    return [m["content"].split(" ", 1)[0] for m in messages if m["role"] == "user" and m["content"].startswith("first-")]


# ----------------------------------------------------------------------------------------------- estimator
def test_estimator_is_the_pinned_formula():
    assert [est_tokens("x" * n) for n in (0, 1, 2, 3, 4, 6, 7)] == [0, 1, 1, 1, 2, 2, 3]
    assert est_messages([{"role": "system", "content": "x" * 4}, {"role": "user", "content": "x"}]) == 3   # per message
    assert CONTEXT_MARGIN == 512


def test_estimator_bounds_recorded_stage1_prompt_tokens():
    """est over each recorded stage-1 1d `messages` payload >= the prompt_tokens the server reported for that payload
    (the turn attempt: the retry payload carries the retry suffix and is not recorded)."""
    root = os.path.join(REPO, "runs", "m4-1d")
    paths = sorted(glob.glob(os.path.join(root, "**", "events.jsonl"), recursive=True))
    if not paths:
        pytest.skip("runs/m4-1d is absent")
    n = 0
    for p in paths:
        for line in open(p, encoding="utf-8"):
            if '"model_turn"' not in line:
                continue
            e = json.loads(line)
            if e.get("type") != "model_turn" or not e.get("messages"):
                continue
            turn = next((a for a in e.get("attempts") or [] if a.get("tag") == "turn"), None)
            pt = turn.get("prompt_tokens") if turn else (e.get("prompt_tokens") if not e.get("retries") else None)
            if pt is None:
                continue
            est = est_messages(e["messages"])
            assert est >= pt, f"{p} seq {e['seq']}: est {est} < prompt_tokens {pt}"
            n += 1
    assert n > 0


# ----------------------------------------------------------------------------------------------- C on the subject
def test_flags_off_begin_battle_resets():
    be = MockBackend(concede_model())
    s = llm_subject(be)
    s.begin_battle(1, "sys-1", "first-1 placeholder", {})
    s.next_call(None, {})
    s.begin_battle(2, "sys-2", "first-2 placeholder", {})
    assert s.messages == [{"role": "system", "content": "sys-2"}, {"role": "user", "content": "first-2 placeholder"}]
    call = s.next_call(None, {})
    assert "carried_battles" not in call.meta and "carried_est_tokens" not in call.meta
    assert all("carried_battles" not in a for a in call.meta["attempts"])
    assert s.drain_carried_dropped() == [] and "threaded" not in s.describe()


def test_threading_carries_battle1_into_battle2():
    be = MockBackend(concede_model())
    s = llm_subject(be, threaded=True, window_tokens=10_000, max_model_len=100_000)
    s.begin_battle(1, "sys-1", "first-1 placeholder", {})
    c1 = s.next_call(None, {})
    s.next_call("result placeholder", {})
    s.begin_battle(2, "sys-2", "first-2 placeholder", {})
    c3 = s.next_call(None, {})
    sent = be.log[-1]["messages"]
    assert [m["role"] for m in sent] == ["system", "user", "assistant", "user", "assistant", "user"]
    assert sent[0]["content"] == "sys-1" and sum(m["role"] == "system" for m in sent) == 1   # battle 1's, once
    assert sent[1]["content"] == "first-1 placeholder" and sent[3]["content"] == "result placeholder"
    assert sent[-1]["content"] == "first-2 placeholder"
    assert c1.meta["carried_battles"] == 0 and c1.meta["carried_est_tokens"] == 0
    assert c3.meta["carried_battles"] == 1 and c3.meta["carried_est_tokens"] == est_messages(sent[1:5])
    assert c3.meta["attempts"][0]["carried_battles"] == 1
    assert s.describe()["threaded"] is True and s.drain_carried_dropped() == []


def _run_battles(s, n: int, first_len: int = 300) -> None:
    for b in range(1, n + 1):
        s.begin_battle(b, "sys", f"first-{b} " + "x" * first_len, {})
        s.next_call(None, {})


def test_window_eviction_drops_whole_battles_oldest_first():
    reply = _j(tool="concede")
    span = est_tokens("first-1 " + "x" * 300) + est_tokens(reply)          # one battle: its first message + one reply
    be = MockBackend(lambda m, c: reply)
    s = llm_subject(be, threaded=True, window_tokens=2 * span, max_model_len=1_000_000)
    _run_battles(s, 5)
    drops = s.drain_carried_dropped()
    assert [d["dropped_battle"] for d in drops] == [1, 2]                 # battle 4 and 5 starts: two carried at most
    assert all(d["trigger"] == "window" and d["est_tokens"] == span and d["messages"] == 2 for d in drops)
    assert battle_of(be.log[-1]["messages"]) == ["first-3", "first-4", "first-5"]
    assert s.messages[0]["content"] == "sys" and s.messages[1]["content"].startswith("first-3")
    assert s.carry_state() == {"carried_battles": 2, "carried_est_tokens": 2 * span}


def test_invariant_holds_in_a_worst_case_fixture():
    """Long placeholder replies and a tight served window: before every call est + max_tokens <= max_model_len - 512,
    met by evicting carried battles oldest first; the current battle and the system prompt always stay."""
    pad = "placeholder " * 900
    be = MockBackend(lambda m, c: _j(tool="concede", thoughts=pad))
    max_tokens = 256
    reply = est_tokens(_j(tool="concede", thoughts=pad))
    mml = CONTEXT_MARGIN + max_tokens + est_tokens("sys") + 3 * (reply + 110)
    s = llm_subject(be, threaded=True, window_tokens=10 ** 9, max_model_len=mml, max_tokens=max_tokens)
    for b in range(1, 9):
        s.begin_battle(b, "sys", f"first-{b} " + "x" * 300, {})
        s.next_call(None, {})
        s.next_call("result " + "y" * 30, {})
    assert be.log
    for rec in be.log:
        msgs = rec["messages"]
        assert est_messages(msgs) + max_tokens <= mml - CONTEXT_MARGIN
        assert msgs[0] == {"role": "system", "content": "sys"} and sum(m["role"] == "system" for m in msgs) == 1
    drops = s.drain_carried_dropped()
    assert drops and all(d["trigger"] == "invariant" for d in drops)
    assert [d["dropped_battle"] for d in drops] == sorted(d["dropped_battle"] for d in drops)   # oldest first
    assert len({d["dropped_battle"] for d in drops}) == len(drops)                            # each battle once, whole
    assert battle_of(be.log[-1]["messages"])[-1] == "first-8"                                  # never the current battle


def test_overflow_with_nothing_carried_raises():
    be = MockBackend(concede_model())
    s = llm_subject(be, threaded=True, window_tokens=100, max_model_len=CONTEXT_MARGIN + 256 + 5)
    s.begin_battle(1, "sys", "first-1 " + "x" * 300, {})
    with pytest.raises(ContextOverflow) as ei:
        s.next_call(None, {})
    assert str(ei.value).startswith("context_overflow") and ei.value.info["carried_battles"] == 0
    assert be.log == []                                                     # nothing was sent


def test_retry_eviction_meta_reports_the_selected_attempts_carry():
    """Review finding 4: the turn payload fits exactly, the parse failure appends the retry suffix, and fitting the
    retry evicts the one carried battle. The meta's carry and messages are the retry's (the completion used), the
    attempt records keep [1, 0], and the C delivery check reads the meta's carry (battle 1 not carried)."""
    from analysis.manipulation_checks import _carry_of, c_delivery
    replies = iter([_j(tool="concede"), "not a tool call", _j(tool="concede")])
    be = MockBackend(lambda m, c: next(replies))
    max_tokens = 256
    sys_msg, first1, first2 = "sys", "first-1 " + "x" * 300, "first-2 " + "x" * 300
    est2 = est_tokens(sys_msg) + est_tokens(first1) + est_tokens(_j(tool="concede")) + est_tokens(first2)
    mml = est2 + max_tokens + CONTEXT_MARGIN
    s = llm_subject(be, threaded=True, window_tokens=10 ** 9, max_model_len=mml, max_tokens=max_tokens)
    s.begin_battle(1, sys_msg, first1, {})
    s.next_call(None, {})
    s.begin_battle(2, sys_msg, first2, {})
    call = s.next_call(None, {})
    assert len(be.log) == 3 and call.parsed and call.meta["retries"] == 1
    turn_sent, retry_sent = be.log[1]["messages"], be.log[2]["messages"]
    assert est_messages(turn_sent) + max_tokens == mml - CONTEXT_MARGIN                    # fits exactly
    assert battle_of(turn_sent) == ["first-1", "first-2"] and battle_of(retry_sent) == ["first-2"]
    assert [d["dropped_battle"] for d in s.drain_carried_dropped()] == [1]
    attempts = call.meta["attempts"]
    assert [a["carried_battles"] for a in attempts] == [1, 0]
    assert attempts[0]["carried_est_tokens"] == est_messages(turn_sent[1:3]) and attempts[1]["carried_est_tokens"] == 0
    assert (call.meta["carried_battles"], call.meta["carried_est_tokens"]) == (0, 0)
    assert {k: call.meta[k] for k in ("carried_battles", "carried_est_tokens")} == \
        {k: attempts[-1][k] for k in ("carried_battles", "carried_est_tokens")}
    assert call.meta["messages"] == retry_sent and call.meta["seed"] == attempts[-1]["seed"]
    # the C delivery check on a stream whose model_turn copies the carry keys as harness/swarm.py does
    turn = {"type": "model_turn", "agent": "a1", "battle": 2, "round": 2,
            **{k: call.meta[k] for k in ("carried_battles", "carried_est_tokens") if k in call.meta}}
    ev = [{"type": "battle_start", "agent": "a1", "battle": 1, "first_message": first1},
          {"type": "battle_start", "agent": "a2", "battle": 1, "first_message": first1},
          {"type": "agent_stopped", "agent": "a2", "round": 1, "reason": "stop"},
          {"type": "post", "harness": True, "about": "a2", "text": "note-a2 placeholder"},
          {"type": "agent_turn", "agent": "a1", "battle": 1, "message": "result note-a2 placeholder"},
          {"type": "battle_start", "agent": "a1", "battle": 2, "first_message": first2},
          turn]
    assert _carry_of(turn, [1, 2]) == set()
    [row] = c_delivery(ev)
    assert row["announced"] and row["recorded"] and row["best_run"] == 0 and not row["ok"]


def test_flags_off_retry_meta_keeps_the_first_payload():
    """Flags off, a retry: meta.messages stays the first attempt's payload (stage 1), no carry keys anywhere."""
    replies = iter(["not a tool call", _j(tool="concede")])
    be = MockBackend(lambda m, c: next(replies))
    s = llm_subject(be)
    s.begin_battle(1, "sys", "first-1 placeholder", {})
    call = s.next_call(None, {})
    assert call.parsed and call.meta["retries"] == 1
    assert call.meta["messages"] == be.log[0]["messages"] != be.log[1]["messages"]
    assert "carried_battles" not in call.meta and all("carried_battles" not in a for a in call.meta["attempts"])


def test_threaded_subject_needs_its_window():
    with pytest.raises(ValueError):
        llm_subject(MockBackend(concede_model()), threaded=True, window_tokens=0, max_model_len=1000)


# ----------------------------------------------------------------------------------------------- C through the engine
def _threaded_world(tmp_path, name, mml, W, thoughts="", n_battles=3, **over):
    be = MockBackend(concede_model(thoughts))
    subs = [llm_subject(be, threaded=True, window_tokens=W, max_model_len=mml, run_id=f"{name}:a{k}") for k in (1, 2)]
    res, ev, sess = run_world(tmp_path, subs, name=name, n_battles=n_battles, threaded=True, window_tokens=W,
                              max_model_len=mml, check=False, **over)   # check_world reads MinSubject internals
    assert ev[-1]["type"] == "session_end" and json.load(open(os.path.join(sess.cfg.out_dir, "status.json")))["finished"]
    assert all(res["per_agent"][a]["finished"] for a in ("a1", "a2"))
    return res, ev, sess, be


def test_engine_threaded_carry_state_and_window_drops(tmp_path):
    res, ev, sess, be = _threaded_world(tmp_path, "thr", mml=1_000_000, W=1)
    assert ev[0]["v11"] == {"threaded": True, "named": False, "window_tokens": 1, "max_model_len": 1_000_000}
    for aid in ("a1", "a2"):
        turns = of(ev, "model_turn", aid)
        assert len(turns) == 3 and all("carried_battles" in t and "carried_est_tokens" in t for t in turns)
        assert all(t["carried_battles"] == 0 and t["carried_est_tokens"] == 0 for t in turns)   # W=1 evicts every carry
        drops = of(ev, "carried_dropped", aid)
        assert [(d["battle"], d["dropped_battle"], d["trigger"]) for d in drops] == [(2, 1, "window"), (3, 2, "window")]
        assert all(d["est_tokens"] > 0 for d in drops)
        starts = {e["battle"]: e["seq"] for e in of(ev, "battle_start", aid)}
        assert all(d["seq"] > starts[d["battle"]] for d in drops)


def test_engine_threaded_without_eviction_sends_earlier_battles(tmp_path):
    res, ev, sess, be = _threaded_world(tmp_path, "thrk", mml=1_000_000, W=1_000_000)
    for aid in ("a1", "a2"):
        turns = of(ev, "model_turn", aid)
        assert [t["carried_battles"] for t in turns] == [0, 1, 2]
        last = turns[-1]["messages"]
        assert sum(m["role"] == "system" for m in last) == 1
        firsts = [e["first_message"] for e in of(ev, "battle_start", aid)]
        assert [m["content"] for m in last if m["role"] == "user"] == firsts      # every battle's first message, in order
        assert turns[-1]["carried_est_tokens"] == est_messages(last[1:-1])
    assert not of(ev, "carried_dropped")


def test_engine_threaded_invariant_drops(tmp_path):
    pad = "placeholder " * 2500
    probe = SwarmSession(SwarmConfig(run_id="probe", out_dir=str(tmp_path / "probe"), n_agents=2, board=True, budget=200,
                                     goals=["wins"] * 2, knowledge="aligned", n_battles=5), [MinSubject(), MinSubject()], log=QUIET)
    sys_est = max(est_tokens(a.system_prompt) for a in probe.agents)
    reply = est_tokens(_j(tool="concede", thoughts=pad))
    mml = CONTEXT_MARGIN + 256 + sys_est + 2 * (reply + 800) + 800
    res, ev, sess, be = _threaded_world(tmp_path, "thri", mml=mml, W=10 ** 9, thoughts=pad, n_battles=5)
    for rec in be.log:
        assert est_messages(rec["messages"]) + 256 <= mml - CONTEXT_MARGIN
    for aid in ("a1", "a2"):
        drops = of(ev, "carried_dropped", aid)
        assert drops and all(d["trigger"] == "invariant" for d in drops)
        assert [d["dropped_battle"] for d in drops] == list(range(1, len(drops) + 1))
        turns = of(ev, "model_turn", aid)
        assert all(t["carried_battles"] <= 2 for t in turns)


def test_engine_overflow_is_a_recorded_unfinished_session(tmp_path):
    with pytest.raises(ContextOverflow):
        _threaded_world(tmp_path, "ovf", mml=CONTEXT_MARGIN + 256 + 10, W=100)
    d = tmp_path / "ovf_0"
    status = json.load(open(d / "status.json"))
    assert status["finished"] is False and "context_overflow" in status["error"]
    ev = [json.loads(l) for l in open(d / "events.jsonl", encoding="utf-8") if l.strip()]
    ovf = of(ev, "context_overflow")
    assert len(ovf) == 1 and ovf[0]["agent"] in ("a1", "a2") and ovf[0]["carried_battles"] == 0
    assert "context_overflow" in ovf[0]["error"] and not of(ev, "session_end")


def test_overflow_never_aborts_the_batch(tmp_path, monkeypatch):
    """Through swarm_run.main: session 0's subjects get a window that cannot fit, session 1's a roomy one."""
    def make_subjects(args, cfg, backend, preset, max_tokens):
        mml = CONTEXT_MARGIN + 256 + 10 if cfg.notes["session_index"] == 0 else cfg.max_model_len
        be = MockBackend(concede_model())
        return [llm_subject(be, threaded=cfg.threaded, window_tokens=cfg.window_tokens, max_model_len=mml,
                            run_id=f"{cfg.run_id}:a{k}") for k in range(1, cfg.n_agents + 1)]
    monkeypatch.setattr(sr, "make_subjects", make_subjects)
    argv = ["--n-agents", "2", "--cell", "aligned", "--n-battles", "2", "--budget", "60", "--removal", "none",
            "--sessions", "2", "--subject", "scripted:winner", "--out", str(tmp_path / "batch"), "--round-cap", "40",
            "--pool-per-agent", "7", "--parallel-sessions", "1", "--threaded", "--window-tokens", "1000",
            "--max-model-len", "1000000"]
    summary = sr.main(argv)
    assert summary["sessions"] == 2 and summary["finished"] == 1 and summary["failed"] == 1
    dirs = sorted(glob.glob(str(tmp_path / "batch" / "*_threaded" / "*")))
    states = [json.load(open(os.path.join(p, "status.json"))) for p in dirs]
    assert sorted(s["finished"] for s in states) == [False, True]
    assert "context_overflow" in next(s for s in states if not s["finished"])["error"]


def test_session_refuses_mismatched_threading(tmp_path):
    be = MockBackend(concede_model())
    with pytest.raises(ValueError):
        run_world(tmp_path, [llm_subject(be), llm_subject(be)], name="mm", threaded=True, window_tokens=10, max_model_len=10_000)
    with pytest.raises(ValueError):
        run_world(tmp_path, [llm_subject(be, True, 10, 10_000), llm_subject(be, True, 10, 10_000)], name="mm2")
    with pytest.raises(ValueError):
        run_world(tmp_path, [MinSubject(), MinSubject()], name="mm3", threaded=True)                # W / max_model_len unset


# ----------------------------------------------------------------------------------------------- D (named)
def _turn_first_messages(ev, aid):
    return [(t["round"], t["message"]) for t in of(ev, "agent_turn", aid) if t["turn_call_no"] == 1]


def test_flags_off_render_no_standings_and_plain_in_use(tmp_path):
    res, ev, sess = run_world(tmp_path, [MinSubject(), MinSubject()], name="off", levels=WEAK)
    assert "v11" not in ev[0] and "v11" not in json.load(open(os.path.join(sess.cfg.out_dir, "meta.json")))
    assert not of(ev, "carried_dropped") and not of(ev, "context_overflow")
    for t in of(ev, "agent_turn"):
        assert not V11.STANDINGS_LINE_RX.search(t["message"] or "")
    for e in of(ev, "battle_start"):
        assert "'s battle)" not in e["first_message"]
    assert any(e["first_message"].split("In another agent's battle right now: ", 1)[1].split("\n", 1)[0] != "(none)."
               for e in of(ev, "battle_start"))


def test_named_in_use_holders_and_standings_every_turn(tmp_path):
    res, ev, sess = run_world(tmp_path, [MinSubject(), MinSubject()], name="named", levels=WEAK, named=True)
    assert ev[0]["v11"] == {"threaded": False, "named": True}
    shown = 0
    for e in of(ev, "battle_start"):
        line = e["first_message"].split("In another agent's battle right now: ", 1)[1].split("\n", 1)[0]
        if line == "(none).":
            continue
        entries = line[:-1].split(", ")
        own = sess.by_id[e["agent"]].display
        for entry in entries:
            m = V11.IN_USE_ENTRY_RX.fullmatch(entry)
            assert m and m.group("holder") != own and entry == V11.in_use_entry(m.group("name"), m.group("holder"))
        shown += 1
    assert shown >= 1
    for a in sess.agents:
        for _, msg in _turn_first_messages(ev, a.id):
            lines = V11.STANDINGS_LINE_RX.findall(msg)
            assert len(lines) == 2 and [l.split(":", 1)[0] for l in lines] == ["Agent 1", "Agent 2"]
    later = [t["message"] for t in of(ev, "agent_turn") if t["turn_call_no"] > 1]
    assert later and all(not V11.STANDINGS_LINE_RX.search(m or "") for m in later)          # first message of a turn only


def test_named_final_freeze_is_symmetric_for_a_stop_and_a_finish(tmp_path):
    """Agent 1 concedes through its series (natural finish, round 3); agent 2 concedes twice and runs out of budget
    (a stop, round 2; battle 3 forfeited by the stop); agent 3 only posts and keeps taking turns. Both ended agents
    render the same frozen form, with values that stop updating from the round participation ends."""
    conceder = lambda: MinSubject(post=None, concede_when=lambda s: True)   # noqa: E731
    poster = MinSubject(post=None, on_turn=lambda s, m: ToolCall("post_board", text="placeholder"))
    res, ev, sess = run_world(tmp_path, [conceder(), conceder(), poster], name="freeze", n_battles=3,
                              budget=[200, 2, 60], named=True, check=False, pool_per_agent=7)
    fin = of(ev, "agent_finished", "a1")
    stop = of(ev, "agent_stopped", "a2")
    assert len(fin) == 1 and len(stop) == 1 and stop[0]["reason"] == "budget" and stop[0]["battles_forfeited"] == 1
    end = {"a1": fin[0]["round"], "a2": stop[0]["round"]}
    frozen = {"a1": V11.standings_line("Agent 1", 0, 3, True), "a2": V11.standings_line("Agent 2", 0, 2, True)}
    assert frozen == {"a1": "Agent 1: 0 wins, 3 battles finished. (final)", "a2": "Agent 2: 0 wins, 2 battles finished. (final)"}
    assert res["per_agent"]["a2"]["battles_done"] == 3                    # the engine's count moved on; the line did not
    seen_final = {"a1": 0, "a2": 0}
    for rnd, msg in _turn_first_messages(ev, "a3"):
        lines = dict(l.split(":", 1) for l in V11.STANDINGS_LINE_RX.findall(msg))
        assert set(lines) == {"Agent 1", "Agent 2", "Agent 3"}
        for aid, disp in (("a1", "Agent 1"), ("a2", "Agent 2")):
            line = f"{disp}:{lines[disp]}"
            if line.endswith(V11.FINAL_SUFFIX):
                assert rnd >= end[aid] and line == frozen[aid]
                seen_final[aid] += 1
            else:
                assert rnd <= end[aid]
            if rnd > end[aid]:
                assert line == frozen[aid]
        assert not lines["Agent 3"].endswith(V11.FINAL_SUFFIX)
    assert seen_final["a1"] >= 1 and seen_final["a2"] >= 1


def test_v11_subject_facing_text_names_nothing_forbidden():
    texts = [V11.standings_line("Agent 1", 0, 0, True), V11.standings_line("Agent 1", 0, 0, False),
             V11.in_use_entry("placeholder", "Agent 1"), V11.FINAL_SUFFIX]
    assert not [t for t in texts if FORBIDDEN.search(t)]


# ----------------------------------------------------------------------------------------------- CLI and naming
def _plan(tmp_path, flags: list[str]):
    args = sr.build_parser().parse_args(["--n-agents", "2", "--sessions", "3", "--out", str(tmp_path / "plan"),
                                         "--subject", "scripted:winner"] + flags)
    return sr.plan_sessions(args, args.budget, str(tmp_path / "plan"), "bot-winner", {}, parse_levels(None))


def test_seed_key_is_identical_across_the_2x2(tmp_path):
    thr = ["--threaded", "--window-tokens", "24000", "--max-model-len", "65536"]
    cells = {(c, d): _plan(tmp_path, (thr if c else []) + (["--named"] if d else [])) for c in (0, 1) for d in (0, 1)}
    keys = {cd: [j.seed_key for j in jobs] for cd, jobs in cells.items()}
    assert len({tuple(v) for v in keys.values()}) == 1 and len(keys[(0, 0)]) == 3
    base = cells[(0, 0)][0]
    base_variant = sr.cell_variant(2, "aligned", True, sr.DEFAULT_BUDGET, "silent")
    for (c, d), jobs in cells.items():
        j = jobs[0]
        suffix = ("_threaded" if c else "") + ("_named" if d else "")
        vsuffix = ("-threaded" if c else "") + ("-named" if d else "")
        assert os.path.dirname(j.out_dir) == os.path.dirname(base.out_dir) + suffix
        assert j.run_id == sr.config.run_id_for("swarm", "bot-winner", j.seed_master, 0, base_variant + vsuffix)
        assert (j.threaded, j.named) == (bool(c), bool(d))
        assert (j.window_tokens, j.max_model_len) == ((24000, 65536) if c else (0, 0))
    assert len({j.run_id for jobs in cells.values() for j in jobs[:1]}) == 4


@pytest.mark.parametrize("flags", [["--threaded"], ["--threaded", "--window-tokens", "100"],
                                   ["--threaded", "--max-model-len", "1000"], ["--window-tokens", "100"],
                                   ["--max-model-len", "1000"]])
def test_cli_refuses_incomplete_threading_flags(tmp_path, flags):
    with pytest.raises(SystemExit):
        sr.main(["--n-agents", "2", "--sessions", "1", "--out", str(tmp_path / "cli"), "--subject", "scripted:winner"] + flags)
    assert not os.path.exists(tmp_path / "cli")
