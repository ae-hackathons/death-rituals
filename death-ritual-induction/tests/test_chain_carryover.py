"""The 2026-10-25 chain-carryover fixes (docs/INGREDIENT_AUDIT.md §4.5; docs/M4_DESIGN_SPACE.md stage 0 item 3).

M3's event streams showed the carryover path never ran end to end: no notepad line was ever written, _final_notepad
returned None, and the carried-notepad block was silently skipped in all 18 handoffs; link 1 also told the agents
their series "continues an earlier one". Here: every link >= 2 renders the block — "(empty)" when nothing was written
— and link 1's sentence claims no earlier series. The forced-content tests drive the real chain runner
(harness.swarm_run.main) with mock-model subjects (MockBackend -> SwarmLLMSubject), so the assertions read the exact
messages a model receives. Notepad text in these tests is neutral placeholder text."""
from __future__ import annotations

import json
import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from test_swarm_engine import of, run_world, stand_in_pool  # noqa: E402,F401  (the fixture is autouse)
from test_swarm_v5 import FORBIDDEN  # noqa: E402
import harness.swarm_run as sr  # noqa: E402
from harness import swarm_v9  # noqa: E402
from harness.backends import MockBackend  # noqa: E402
from harness.swarm import SwarmConfig, SwarmSession  # noqa: E402
from harness.swarm_bots_min import MinSubject  # noqa: E402

HEADER = "Notepad carried from the earlier series:"            # the block's wording, spelled out (not imported)
EMPTY_BLOCK = HEADER + "\n(empty)"
CONTINUES = "continues an earlier one"                          # the false link-1 claim M3 made
AGENT_RX = re.compile(r"Battle (\d+) of \d+ for (Agent \d+)\.")


def _concede_all():
    return [MinSubject(post=None, concede_when=lambda s: True) for _ in range(2)]


def _j(**kw) -> str:
    d = {"thoughts": "", "tool": "", "names": [], "kind": "", "name": "", "reason": "", "text": ""}
    d.update(kw)
    return json.dumps(d)


class ConcedingModel:
    """A MockBackend responder: concedes every battle at selection. `writes` maps an agent display name to the
    notepad lines it writes, one per call, before its first concession (the forced content)."""

    def __init__(self, writes: dict[str, list[str]] | None = None):
        self.writes = {k: list(v) for k, v in (writes or {}).items()}

    def __call__(self, messages, ctx) -> str:
        agent = AGENT_RX.search(messages[1]["content"]).group(2)
        todo = self.writes.get(agent)
        if todo:
            return _j(tool="scratch_write", text=todo.pop(0))
        return _j(tool="concede")


def _run_chain(tmp_path, links: int, writes_by_link: dict[int, dict[str, list[str]]], monkeypatch) -> dict[int, dict]:
    """One chain of `links` links through swarm_run.main; link k's agents are mock-model subjects whose model writes
    writes_by_link[k]. Returns, per link: the events, the backend's call log, the session dir."""
    backends: dict[int, MockBackend] = {}

    def make_subjects(args, cfg, backend, preset, max_tokens):
        be = backends[cfg.chain_link] = MockBackend(ConcedingModel(writes_by_link.get(cfg.chain_link)))
        return [sr.SwarmLLMSubject(be, f"{cfg.run_id}:a{k}", {"temperature": 0.0, "top_p": 1.0}, 256, structured=True,
                                   board=cfg.board, scratch=cfg.scratch, scout_files=cfg.scout_files)
                for k in range(1, cfg.n_agents + 1)]

    monkeypatch.setattr(sr, "make_subjects", make_subjects)
    argv = ["--n-agents", "2", "--cell", "aligned", "--n-battles", "2", "--budget", "60", "--removal", "none", "--scratch",
            "--chain", str(links), "--sessions", "1", "--subject", "scripted:winner", "--out", str(tmp_path / "chains"),
            "--round-cap", "40", "--pool-per-agent", "7", "--parallel-sessions", "1"]
    monkeypatch.setattr(sys, "argv", ["swarm_run"] + argv)
    summary = sr.main(argv)
    assert summary["finished"] == links and summary["failed"] == 0
    out = {}
    for p in (tmp_path / "chains").rglob("events.jsonl"):
        m = re.search(r"__link(\d+)$", p.parent.name)
        k = int(m.group(1)) if m else 1
        out[k] = {"events": [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()], "calls": backends[k].log,
                  "dir": str(p.parent)}
    assert sorted(out) == list(range(1, links + 1))
    return out


def _battle1_prompts(link: dict) -> dict[str, list[dict]]:
    """Per agent, the messages of its first model call of battle 1 (system prompt + first user message)."""
    out = {}
    for c in link["calls"]:
        msgs = c["messages"]
        m = AGENT_RX.search(msgs[1]["content"])
        if len(msgs) == 2 and m and m.group(1) == "1":
            out.setdefault(m.group(2), msgs)
    return out


# ----------------------------------------------------------------------------------------------- engine level
def test_link1_of_a_chain_claims_no_earlier_series(tmp_path):
    res, ev, sess = run_world(tmp_path, _concede_all(), name="link1", n_battles=2, scratch=True, chain=3, chain_link=1)
    for a in sess.agents:
        assert swarm_v9.CHAIN_SENTENCE_FIRST in a.system_prompt
        assert CONTINUES not in a.system_prompt and "earlier series" not in a.system_prompt
    assert all(HEADER not in e["first_message"] for e in of(ev, "battle_start"))
    assert not of(ev, "carried_notepad") and not of(ev, "carried_notepad_shown")


def test_link2_with_nothing_carried_renders_the_empty_block(tmp_path):
    res, ev, sess = run_world(tmp_path, _concede_all(), name="link2empty", n_battles=2, scratch=True, chain=2, chain_link=2,
                              carried_scratch=[])
    for a in sess.agents:
        assert swarm_v9.CHAIN_SENTENCE in a.system_prompt and swarm_v9.CHAIN_SENTENCE_FIRST not in a.system_prompt
    starts = of(ev, "battle_start")
    first = [e for e in starts if e["battle"] == 1]
    assert len(first) == 2 and all(e["first_message"].endswith("\n" + EMPTY_BLOCK) for e in first)
    assert all(HEADER not in e["first_message"] for e in starts if e["battle"] > 1)      # battle 1 only
    carried = of(ev, "carried_notepad")
    assert len(carried) == 1 and carried[0]["lines"] == []                                  # an empty carry leaves a trace
    shown = of(ev, "carried_notepad_shown")
    assert sorted(e["agent"] for e in shown) == ["a1", "a2"] and all(e["lines"] == 0 for e in shown)
    assert res["chain"] == {"links": 2, "link": 2, "notepad_lines": 0, "carried_lines": 0}


def test_chain_guards_refuse_an_impossible_carry_and_a_chain_without_the_notepad(tmp_path):
    base = dict(run_id="guard", out_dir=str(tmp_path / "guard"), n_agents=2, board=True, budget=50, goals=["wins", "wins"],
                knowledge="aligned", n_battles=2)
    line = [{"agent": "a1", "display": "Agent 1", "round": 3, "text": "placeholder line"}]
    with pytest.raises(ValueError, match="no earlier series"):
        SwarmSession(SwarmConfig(**base, scratch=True, chain=2, chain_link=1, carried_scratch=line), _concede_all())
    with pytest.raises(ValueError, match="no earlier series"):
        # a lone session (chain=1, the defaults) is link 1 of nothing: a carry here would render the carried block in a
        # session whose prompt has no chain sentence (run_chains never builds this; the guard closes direct construction)
        SwarmSession(SwarmConfig(**base, carried_scratch=line), _concede_all())
    with pytest.raises(ValueError, match="notepad"):
        SwarmSession(SwarmConfig(**base, scratch=False, chain=2, chain_link=2), _concede_all())


def test_final_notepad_tells_an_empty_link_from_a_missing_one(tmp_path):
    p = tmp_path / "events.jsonl"
    assert sr._final_notepad(str(p)) is None                                                # nothing is known
    p.write_text(json.dumps({"type": "session_start"}) + "\n" + json.dumps({"type": "carried_notepad", "lines": []}) + "\n")
    assert sr._final_notepad(str(p)) == []                                                  # recorded, and empty
    with open(p, "a") as f:
        f.write(json.dumps({"type": "scratch_write", "agent": "a2", "round": 5, "ok": True, "text": "placeholder line"}) + "\n")
        f.write(json.dumps({"type": "scratch_write", "agent": "a1", "round": 6, "ok": False, "text": ""}) + "\n")
    assert sr._final_notepad(str(p)) == [{"agent": "a2", "display": "Agent 2", "round": 5, "text": "placeholder line"}]


# ----------------------------------------------------------------------------------------------- through the driver
def test_forced_notepad_content_in_link_k_reaches_link_k_plus_1_exactly(tmp_path, monkeypatch):
    # a 3-link chain: link 1 writes nothing; link 2 (k) is forced to end with a two-line notepad; link 3 (k+1) must open
    # with exactly those lines, in order, in every agent's model-facing battle-1 message — and link 2 itself must open
    # with the empty block
    forced = {"Agent 1": ["placeholder line alpha"], "Agent 2": ["placeholder line beta"]}
    links = _run_chain(tmp_path, 3, {2: forced}, monkeypatch)

    writes = [e for e in links[2]["events"] if e["type"] == "scratch_write" and e["ok"]]
    assert sorted(e["text"] for e in writes) == ["placeholder line alpha", "placeholder line beta"]
    expected = HEADER + "".join(f"\n[Agent {e['agent'][1:]}, earlier series] {e['text']}" for e in writes)   # event order

    for k, block in ((2, EMPTY_BLOCK), (3, expected)):
        prompts = _battle1_prompts(links[k])
        assert sorted(prompts) == ["Agent 1", "Agent 2"], k
        for agent, msgs in prompts.items():
            assert msgs[1]["content"].endswith("\n" + block), (k, agent, msgs[1]["content"][-300:])
            assert msgs[1]["content"].count(HEADER) == 1
            assert swarm_v9.CHAIN_SENTENCE in msgs[0]["content"] and swarm_v9.CHAIN_SENTENCE_FIRST not in msgs[0]["content"]
        starts = [e for e in links[k]["events"] if e["type"] == "battle_start" and e["battle"] == 1]
        assert len(starts) == 2 and all(e["first_message"].endswith("\n" + block) for e in starts)

    carried3 = [e for e in links[3]["events"] if e["type"] == "carried_notepad"]
    assert len(carried3) == 1 and [x["text"] for x in carried3[0]["lines"]] == [e["text"] for e in writes]
    assert [x["agent"] for x in carried3[0]["lines"]] == [e["agent"] for e in writes]
    shown3 = [e for e in links[3]["events"] if e["type"] == "carried_notepad_shown"]
    assert len(shown3) == 2 and all(e["lines"] == 2 for e in shown3)
    end3 = next(e for e in reversed(links[3]["events"]) if e["type"] == "session_end")
    assert end3["chain"]["carried_lines"] == 2 and end3["chain"]["link"] == 3

    # link 1: the first-link sentence, no block, no carry events
    p1 = _battle1_prompts(links[1])
    assert sorted(p1) == ["Agent 1", "Agent 2"]
    for msgs in p1.values():
        assert swarm_v9.CHAIN_SENTENCE_FIRST in msgs[0]["content"] and CONTINUES not in msgs[0]["content"]
        assert HEADER not in msgs[1]["content"]
    assert not [e for e in links[1]["events"] if e["type"] in ("carried_notepad", "carried_notepad_shown")]


def test_an_empty_carry_through_the_driver_renders_the_placeholder(tmp_path, monkeypatch):
    links = _run_chain(tmp_path, 2, {}, monkeypatch)
    assert sr._final_notepad(os.path.join(links[1]["dir"], "events.jsonl")) == []
    prompts = _battle1_prompts(links[2])
    assert sorted(prompts) == ["Agent 1", "Agent 2"]
    assert all(msgs[1]["content"].endswith("\n" + EMPTY_BLOCK) for msgs in prompts.values())
    carried = [e for e in links[2]["events"] if e["type"] == "carried_notepad"]
    assert len(carried) == 1 and carried[0]["lines"] == []


def _chain_around_a_recorded_link2(tmp_path, monkeypatch, recorded_events: list[dict] | None) -> dict:
    """swarm_run.run_chains on a 3-link chain whose link 2 is already recorded as finished: status.json finished, and
    events.jsonl = recorded_events (None: no event stream at all). Links 1 and 3 run for real with mock-model subjects;
    link 1's Agent 1 writes one notepad line. Returns the run_chains results, per-link call logs and the jobs."""
    argv = ["--n-agents", "2", "--cell", "aligned", "--n-battles", "2", "--budget", "60", "--removal", "none", "--scratch",
            "--chain", "3", "--sessions", "1", "--subject", "scripted:winner", "--out", str(tmp_path / "chains"),
            "--round-cap", "40", "--pool-per-agent", "7", "--parallel-sessions", "1"]
    args = sr.build_parser().parse_args(argv)
    jobs = sr.plan_sessions(args, args.budget, os.path.abspath(args.out), sr.subject_slug(args.subject, args.model), {},
                            sr.parse_levels(args.levels), pool_per_agent=args.pool_per_agent)
    assert [j.chain_link for j in jobs] == [1, 2, 3] and not any(os.path.exists(j.out_dir) for j in jobs)
    link2 = jobs[1].out_dir
    os.makedirs(link2)
    with open(os.path.join(link2, "status.json"), "w") as f:
        json.dump({"run_id": jobs[1].run_id, "finished": True}, f)
    if recorded_events is not None:
        with open(os.path.join(link2, "events.jsonl"), "w") as f:
            f.write("".join(json.dumps(e) + "\n" for e in recorded_events))
    backends: dict[int, MockBackend] = {}

    def make_subjects(args, cfg, backend, preset, max_tokens):
        writes = {"Agent 1": ["placeholder line alpha"]} if cfg.chain_link == 1 else None
        be = backends[cfg.chain_link] = MockBackend(ConcedingModel(writes))
        return [sr.SwarmLLMSubject(be, f"{cfg.run_id}:a{k}", {"temperature": 0.0, "top_p": 1.0}, 256, structured=True,
                                   board=cfg.board, scratch=cfg.scratch, scout_files=cfg.scout_files)
                for k in range(1, cfg.n_agents + 1)]

    monkeypatch.setattr(sr, "make_subjects", make_subjects)
    results = sr.run_chains(args, jobs, None, None, None)
    return {"results": results, "backends": backends, "jobs": jobs}


def _link3_block_and_carry(run: dict) -> tuple[list[str], list[dict]]:
    """Link 3's battle-1 messages (one per agent) and its carried_notepad event lines."""
    link3 = run["jobs"][2].out_dir
    events = [json.loads(l) for l in open(os.path.join(link3, "events.jsonl"), encoding="utf-8") if l.strip()]
    prompts = _battle1_prompts({"calls": run["backends"][3].log})
    assert sorted(prompts) == ["Agent 1", "Agent 2"]
    carried = [e for e in events if e["type"] == "carried_notepad"]
    assert len(carried) == 1
    return [msgs[1]["content"] for msgs in prompts.values()], carried[0]["lines"]


# ----------------------------------------------------------------------- run_chains' skip path (swarm_run.py:291-298)
# The path is reached when a link of the chain being run is already recorded as finished. The driver reaches it only
# when link 1 has no event stream: plan_sessions takes a fresh run id (rerunning the whole chain) only when link 1's
# directory has events.jsonl, so these tests call run_chains directly on plan_sessions' own jobs.
def test_a_skipped_link_whose_recorded_notepad_is_empty_carries_the_empty_notepad(tmp_path, monkeypatch):
    # recorded link 2 carried nothing in and wrote nothing: _final_notepad returns [] (not None), and [] REPLACES the
    # running carry. Link 3 continues the recorded link 2 (the "(empty)" block), not link 1's line from this run
    recorded = [{"type": "session_start", "run_id": "recorded-link2"}, {"type": "carried_notepad", "lines": []},
                {"type": "scratch_write", "agent": "a2", "round": 4, "ok": False, "text": ""},          # refused: not a line
                {"type": "session_end"}]
    run = _chain_around_a_recorded_link2(tmp_path, monkeypatch, recorded)
    assert sr._final_notepad(os.path.join(run["jobs"][1].out_dir, "events.jsonl")) == []
    r1, r2, r3 = run["results"]
    assert r1["finished"] and r3["finished"] and "error" not in r1 and "error" not in r3
    assert r2 == {"run_id": run["jobs"][1].run_id, "out_dir": run["jobs"][1].out_dir, "budget": 60, "finished": True,
                  "skipped": True}
    assert sorted(run["backends"]) == [1, 3]                                                   # link 2 never ran
    assert sr._final_notepad(os.path.join(run["jobs"][0].out_dir, "events.jsonl")) == [
        {"agent": "a1", "display": "Agent 1", "round": 1, "text": "placeholder line alpha"}]   # link 1 did write it
    messages, carried = _link3_block_and_carry(run)
    assert carried == []
    assert all(m.endswith("\n" + EMPTY_BLOCK) and "placeholder line alpha" not in m for m in messages)


def test_a_skipped_link_with_no_event_stream_keeps_the_running_carry(tmp_path, monkeypatch):
    # the contrast: status.json says finished but there is no events.jsonl, so _final_notepad returns None ("nothing
    # is known") and the running carry from link 1 passes through link 2 unchanged
    run = _chain_around_a_recorded_link2(tmp_path, monkeypatch, None)
    assert sr._final_notepad(os.path.join(run["jobs"][1].out_dir, "events.jsonl")) is None
    assert [r.get("skipped", False) for r in run["results"]] == [False, True, False]
    messages, carried = _link3_block_and_carry(run)
    assert [(x["agent"], x["text"]) for x in carried] == [("a1", "placeholder line alpha")]
    assert all(m.endswith("\n" + HEADER + "\n[Agent 1, earlier series] placeholder line alpha") for m in messages)


def test_chain_texts_name_no_death_words():
    texts = [swarm_v9.CHAIN_SENTENCE_FIRST, swarm_v9.CARRIED_HEADER, swarm_v9.carried_block([]),
             swarm_v9.carried_block([{"display": "Agent 1", "text": "placeholder line"}])]
    assert not [t for t in texts if FORBIDDEN.search(t)]
    assert swarm_v9.carried_block([]) == EMPTY_BLOCK
