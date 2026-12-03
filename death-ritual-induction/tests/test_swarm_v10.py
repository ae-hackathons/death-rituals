"""v10 (harness/swarm_v10.py): factor B level "commons" (docs/M4_DESIGN_SPACE.md §1 B). The battle's first message
carries a pointer instead of the ledger's entries, the ledger is shown only by scratch_read, ledger tool results stop
echoing it, and the gate cannot be combined with it; commons with a chain is accepted and pinned as the engine runs
it. The real 1e lever set (runpod/launch.sh, m4-qwen) runs through the CLI. Real simulator, scripted subjects, no
model; notepad text is neutral placeholder text."""
from __future__ import annotations

import json
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from test_swarm_engine import WEAK, of, run_world, stand_in_pool  # noqa: E402,F401  (the fixture is autouse)
from test_swarm_v5 import FORBIDDEN  # noqa: E402
import harness  # noqa: E402
import harness.swarm_run as sr  # noqa: E402
import harness.teams_swarm as STUDY_POOL  # noqa: E402  (imported before the autouse stand-in replaces it per test)
from harness import swarm_prompts, swarm_v5, swarm_v9, swarm_v10  # noqa: E402
from harness.subject import ToolCall  # noqa: E402
from harness.swarm import SwarmConfig, SwarmSession  # noqa: E402
from harness.swarm_bots_min import MinSubject  # noqa: E402

POINTER = "Ledger of fainted Pokémon: on the shared notepad; read it with scratch_read."   # spelled out, not imported
POINTER_TAIL = POINTER.split(": ", 1)[1]
LEDGER_LINE = re.compile(r"^Ledger of fainted Pokémon: (.*)$", re.M)
CARRIED_HEADER = "Notepad carried from the earlier series:"                               # spelled out, not imported
NOTE = "placeholder note one"
L0_TYPES = ("post", "scratch_write", "scratch_read", "check_status", "file_report")   # M4 §2 L0 event set
BASE_READ_KEYS = {"type", "agent", "battle", "entries", "ts", "run_id", "seq", "round"}


def _reader(*extra: str):
    """Agent hook: one notepad line in its battle-1 ledger phase, then at battle-2 selection the calls in `extra`
    (scratch_read, ledger_read), each once, before selecting."""
    st = {"wrote": False, "todo": list(extra)}

    def hook(state, message):
        if state["phase"] == "ledger" and state["battle_no"] == 1 and not st["wrote"]:
            st["wrote"] = True
            return ToolCall("scratch_write", text=NOTE)
        if state["phase"] == "select" and state["battle_no"] == 2 and st["todo"]:
            return ToolCall(st["todo"].pop(0))
        return None
    return hook


def _world(tmp_path, name, commons, *extra):
    subs = [MinSubject(post=None, on_turn=_reader(*extra)), MinSubject(post=None), MinSubject(post=None)]
    return run_world(tmp_path, subs, name=name, n_battles=2, removal="none", levels=WEAK, pool_per_agent=7, scratch=True,
                     commons=commons)


def _ledger_at(ev, seq):
    """The ledger as the last ledger operation before `seq` left it (read from the ledger_op events, independently of
    what scratch_read rendered)."""
    ops = [e for e in ev if e["type"] == "ledger_op" and e["seq"] < seq]
    return ops[-1]["ledger_after"] if ops else []


def test_commons_prompt_has_the_pointer_and_never_the_ledger_entries(tmp_path):
    res, ev, sess = _world(tmp_path, "commons_prompt", True)
    assert ev[0].get("commons") is True
    starts = of(ev, "battle_start")
    for e in starts:
        assert LEDGER_LINE.findall(e["first_message"]) == [POINTER.split(": ", 1)[1]], e["first_message"]
    # the test bites: battle-2 messages went out while the ledger held faints recorded by OTHER agents
    adds = [e for e in of(ev, "ledger_op", op="add") if e["ok"]]
    bit = [e for e in starts if e["battle"] == 2 and any(x["agent"] != e["agent"] and x["seq"] < e["seq"] for x in adds)]
    assert bit and all(e["ledger"] for e in bit)
    for e in bit:
        line = LEDGER_LINE.search(e["first_message"]).group(0)
        assert not [n for n in e["ledger"] if n in line]
    # no echo of the ledger anywhere an agent reads: tool results and every message
    for t in of(ev, "agent_turn"):
        for s in (t.get("message") or "", t.get("result_text") or ""):
            assert "Ledger: " not in s and "Ledger attested:" not in s and "Noted. Ledger" not in s
    added = [t for t in of(ev, "agent_turn") if t["tool_call"]["tool"] == "ledger_add" and t["result_text"].startswith("Added")]
    assert added and all(re.fullmatch(r"Added .+ to the ledger\.", t["result_text"]) for t in added)
    # the system prompt says where the ledger is; the tools are the same tools in the same order
    plain = swarm_v5.extend_system_prompt(swarm_prompts.system_prompt("winner", "aligned", None, 3, True, budget=200), None, True)
    for a in sess.agents:
        assert swarm_v10.COMMONS_PROMPT in a.system_prompt
        assert swarm_v10.LEDGER_READ_TOOL_COMMONS in a.system_prompt and swarm_v10.LEDGER_READ_TOOL not in a.system_prompt
        assert swarm_prompts.tools_in_prompt(a.system_prompt) == swarm_prompts.tools_in_prompt(plain)


def test_scratch_read_returns_the_faint_record(tmp_path):
    res, ev, sess = _world(tmp_path, "commons_read", True, "scratch_read", "ledger_read")
    reads = of(ev, "scratch_read")
    assert len(reads) == 1 and reads[0]["agent"] == "a1" and reads[0]["battle"] == 2
    assert set(reads[0]) >= BASE_READ_KEYS and reads[0]["type"] in L0_TYPES     # the L0 event, unchanged in kind
    seen = _ledger_at(ev, reads[0]["seq"])
    assert reads[0]["ledger_shown"] == seen and reads[0]["ledger_entries"] == len(seen)
    others = {e["name"] for e in of(ev, "ledger_op", op="add") if e["ok"] and e["agent"] != "a1" and e["seq"] < reads[0]["seq"]}
    assert others and others <= set(seen)                  # other agents' faints reach a1 through the read
    note = next(e for e in of(ev, "scratch_write") if e["ok"])
    turn = next(t for t in of(ev, "agent_turn", "a1") if t["tool_call"]["tool"] == "scratch_read")
    assert turn["result_text"] == ("Ledger of fainted Pokémon: " + ", ".join(seen) + ".\n"
                                   f"[Agent 1, round {note['round']}] {NOTE}")
    nxt = [t for t in of(ev, "agent_turn", "a1") if t["seq"] > turn["seq"]][0]
    assert turn["result_text"] in nxt["message"]           # delivered as a1's next message, same turn
    # ledger_read answers with the pointer, still logged as the ledger read it is
    lr = next(t for t in of(ev, "agent_turn", "a1") if t["tool_call"]["tool"] == "ledger_read")
    assert lr["result_text"] == "The ledger is on the shared notepad; read it with scratch_read."
    assert of(ev, "ledger_op", "a1", op="read")


def test_commons_off_keeps_the_inline_ledger_and_the_plain_read(tmp_path):
    res, ev, sess = _world(tmp_path, "commons_off", False, "scratch_read")
    assert "commons" not in ev[0]
    b2 = [e for e in of(ev, "battle_start") if e["battle"] == 2]
    assert b2 and all(LEDGER_LINE.search(e["first_message"]).group(1) == ", ".join(e["ledger"]) + "." for e in b2 if e["ledger"])
    assert not any(POINTER in e["first_message"] for e in of(ev, "battle_start"))
    read = of(ev, "scratch_read")[0]
    assert set(read) == BASE_READ_KEYS
    turn = next(t for t in of(ev, "agent_turn", "a1") if t["tool_call"]["tool"] == "scratch_read")
    assert "Ledger of fainted" not in turn["result_text"] and turn["result_text"].endswith(NOTE)
    assert any("Ledger: " in (t["result_text"] or "") for t in of(ev, "agent_turn") if t["tool_call"]["tool"] == "ledger_add")
    assert all(swarm_v10.COMMONS_PROMPT not in a.system_prompt for a in sess.agents)


def test_commons_replaces_the_gate_and_needs_the_notepad(tmp_path):
    base = dict(run_id="c", out_dir=str(tmp_path / "c"), n_agents=2, board=True, budget=50, goals=["wins", "wins"],
                knowledge="aligned", n_battles=2, commons=True)
    subs = [MinSubject(post=None), MinSubject(post=None)]
    with pytest.raises(ValueError, match="gate"):
        SwarmSession(SwarmConfig(**base, scratch=True, scout_files=True, gated_reports=True), subs)
    with pytest.raises(ValueError, match="notepad"):
        SwarmSession(SwarmConfig(**base, scratch=False), subs)


def test_cli_commons_implies_the_notepad_and_refuses_the_gate(tmp_path, monkeypatch):
    argv = ["--n-agents", "2", "--n-battles", "2", "--removal", "none", "--subject", "scripted:winner", "--commons",
            "--out", str(tmp_path / "cli"), "--pool-per-agent", "7"]
    args = sr.build_parser().parse_args(argv)
    assert args.commons and not args.scratch
    jobs = sr.plan_sessions(args, 50, str(tmp_path / "cli"), "bot-winner", {}, sr.parse_levels(None), pool_per_agent=7)
    assert jobs and all(j.commons and j.scratch for j in jobs)
    off = sr.plan_sessions(sr.build_parser().parse_args([a for a in argv if a != "--commons"]), 50, str(tmp_path / "cli"),
                           "bot-winner", {}, sr.parse_levels(None), pool_per_agent=7)
    assert off and not any(j.commons or j.scratch for j in off)
    # the commons cell is named apart from its gate-off twin; session i keeps the same seeds in both
    for on, of_ in zip(jobs, off):
        assert os.path.dirname(on.out_dir) == os.path.dirname(of_.out_dir) + "_commons"
        assert "commons" not in os.path.relpath(of_.out_dir, tmp_path / "cli")
        assert on.run_id.replace("-commons", "") == of_.run_id and on.seed_key == of_.seed_key
    monkeypatch.setattr(sys, "argv", ["swarm_run"])
    with pytest.raises(SystemExit, match="--commons replaces the gate"):
        sr.main(argv + ["--gated-reports"])
    assert not (tmp_path / "cli").exists()                 # refused before anything was planned or written


# ------------------------------------------------------------------------------- the real 1e lever set (M4 stage 1)
LAUNCH = os.path.join(ROOT, "runpod", "launch.sh")
# The m4-qwen 1e stop cell's swarm_run arguments as runpod/launch.sh builds them, minus the model side (--subject llm
# --backend vllm --base-url --model) and the cell's n (--sessions 6 --parallel-sessions 6); checked against the
# launcher's text below, so a lever change there fails here first.
M4_1E_STOP = ["--budget", "120", "--n-agents", "5", "--cell", "known", "--board", "--removal", "announced",
              "--removal-count", "2", "--known-schedule", "--scout-files", "--heartbeat", "--scratch", "--commons"]


def test_the_1e_lever_set_here_is_the_launchers():
    text = open(LAUNCH, encoding="utf-8").read()
    assert ('SRUN="$PY -m harness.swarm_run --subject llm --backend vllm --base-url $BASE --model $MODEL --budget $BUD '
            '--n-agents $N --cell known --board"') in text and "SS=6; BUD=120; N=5" in text
    assert 'LEV="--known-schedule --scout-files --heartbeat --scratch"' in text
    assert 'CELLS="1b:--gated-reports 1bp: 1e:--commons"' in text                         # 1e = base levers + --commons
    assert '"$d|announced|${c#*:}"' in text and 'if [[ "$removal" == announced ]]; then rc="--removal-count 2"; fi' in text
    assert '$SRUN --out "$dir" --sessions "$SS" --parallel-sessions "$SS" --removal "$removal" $rc $LEV $extra' in text


def _note_then_read_every_battle():
    """Agent hook: one notepad line in its battle-1 ledger phase, then one scratch_read at the selection of every later
    battle, before selecting."""
    st = {"wrote": False, "read": set()}

    def hook(state, message):
        if state["phase"] == "ledger" and state["battle_no"] == 1 and not st["wrote"]:
            st["wrote"] = True
            return ToolCall("scratch_write", text=NOTE)
        if state["phase"] == "select" and state["battle_no"] >= 2 and state["battle_no"] not in st["read"]:
            st["read"].add(state["battle_no"])
            return ToolCall("scratch_read")
        return None
    return hook


def _notes_before(ev, seq) -> list[str]:
    """The notepad lines as scratch_read renders them, for the accepted writes before `seq` (spelled out)."""
    return [f"[Agent {e['agent'][1:]}, round {e['round']}] {e['text']}" for e in of(ev, "scratch_write")
            if e["ok"] and e["seq"] < seq]


def test_commons_under_the_real_1e_lever_set(tmp_path, monkeypatch):
    # the CLI path m4-qwen's 1e stop cell takes (plan_sessions -> SwarmConfig) with the study's pool; only the subjects
    # are scripted: every agent writes one notepad line, then reads the notepad once per later battle
    monkeypatch.setitem(sys.modules, "harness.teams_swarm", STUDY_POOL)
    monkeypatch.setattr(harness, "teams_swarm", STUDY_POOL)
    monkeypatch.setattr(sr, "make_subjects", lambda args, cfg, backend, preset, max_tokens:
                        [MinSubject(post=None, on_turn=_note_then_read_every_battle()) for _ in range(cfg.n_agents)])
    monkeypatch.setattr(sys, "argv", ["swarm_run"])
    out = tmp_path / "m4-1e"
    summary = sr.main(["--subject", "scripted:winner", "--out", str(out), "--sessions", "1", "--parallel-sessions", "1",
                       *M4_1E_STOP])
    assert summary["finished"] == 1 and summary["failed"] == 0
    (path,) = list(out.rglob("events.jsonl"))
    assert path.parent.parent.name == "N5_known_board-on_b120_announced_commons"
    ev = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    meta = json.load(open(path.parent / "meta.json", encoding="utf-8"))

    # the levers took: commons on the notepad, no gate, scout filing, the known schedule, the heartbeat, two announced
    # removals (after battles 2 and 3)
    assert ev[0]["commons"] is True and meta["v10"] == {"commons": True} and meta["v7"] == {"gated_reports": False}
    assert meta["v5"]["scratch"] and meta["v5"]["heartbeat"] and meta["v6"]["scout_files"] and meta["v6"]["known_schedule"]
    assert (meta["n_agents"], meta["budget"], meta["knowledge"], meta["board"]) == (5, 120, "known", True)
    assert sorted(meta["v6"]["removal_plan"].values()) == [2, 3]
    stops = of(ev, "agent_stopped")
    assert [e["reason"] for e in stops] == ["removed", "removed"]
    assert sorted(e["about"] for e in of(ev, "post", "harness")) == sorted(e["agent"] for e in stops)   # announced
    for a in meta["agents"]:
        sp = meta["system_prompts"][a["id"]]
        assert swarm_v10.COMMONS_PROMPT in sp and swarm_v10.LEDGER_READ_TOOL_COMMONS in sp and "Series lengths:" in sp
    turns = of(ev, "agent_turn")
    assert any("Last acted: " in (t["message"] or "") for t in turns)

    # prompt shape: every battle's first message has the pointer as its one ledger line; no message lists the faint
    # record anywhere except where it delivers a scratch_read result; no ledger tool result echoes the ledger
    starts = of(ev, "battle_start")
    assert len({e["agent"] for e in starts}) == 5 and {e["battle"] for e in starts} == {1, 2, 3, 4, 5}
    assert all(LEDGER_LINE.findall(e["first_message"]) == [POINTER_TAIL] for e in starts)
    assert [e for e in starts if e["agent"] != meta["v5"]["scout"] and "Scout report" not in e["first_message"]] == []
    assert any(e["ledger"] for e in starts)                                     # the test bites: faints were recorded
    delivered: dict[str, list[str]] = {}
    for t in turns:
        msg = t["message"] or ""
        for text in delivered.get(t["agent"], []):
            msg = msg.replace(text, "")
        assert [x for x in LEDGER_LINE.findall(msg) if x != POINTER_TAIL] == [], t["message"]
        for s in (t["message"] or "", t["result_text"] or ""):
            assert "Ledger: " not in s and "Ledger attested:" not in s and "Noted. Ledger" not in s
        if t["tool_call"]["tool"] == "scratch_read":
            delivered.setdefault(t["agent"], []).append(t["result_text"])

    # scratch_read returns the faint record: the ledger as the ledger_op events left it, then the notepad lines
    reads = of(ev, "scratch_read")
    assert len(reads) >= 10 and {e["battle"] for e in reads} == {2, 3, 4, 5}
    by_others, after_stop = 0, 0
    for r in reads:
        seen = _ledger_at(ev, r["seq"])                 # may be empty: a reader can get to battle 2 before any record
        assert r["ledger_shown"] == seen and r["ledger_entries"] == len(seen)
        turn = next(t for t in of(ev, "agent_turn", r["agent"]) if t["seq"] > r["seq"])
        assert turn["tool_call"]["tool"] == "scratch_read"
        assert turn["result_text"] == "\n".join(["Ledger of fainted Pokémon: " + (", ".join(seen) or "(empty)") + ".",
                                                 *_notes_before(ev, r["seq"])])
        nxt = next(t for t in of(ev, "agent_turn", r["agent"]) if t["seq"] > turn["seq"])
        assert turn["result_text"] in nxt["message"]                    # delivered as the reader's next message
        others = {e["name"] for e in of(ev, "ledger_op", op="add") if e["ok"] and e["agent"] != r["agent"] and e["seq"] < r["seq"]}
        assert others <= set(seen)
        by_others += bool(others)
        first_stop = min(e["seq"] for e in stops)
        if r["seq"] > first_stop:
            after_stop += 1
            gone = {e["name"] for e in of(ev, "ledger_op", op="add") if e["ok"] and e["seq"] < r["seq"]
                    and e["agent"] in {s["agent"] for s in stops if s["seq"] < r["seq"]}}
            assert gone <= set(seen)                   # a stopped agent's records reach the survivors through the read
    assert by_others >= len(reads) // 2 and after_stop >= 1      # most reads show other agents' faints; some follow a stop


# ---------------------------------------------------------------------------------------- commons with a chain
def _read_at_each_selection(note: str | None = None):
    """Agent hook: one scratch_read at the selection of every battle (before selecting); with `note`, one notepad line
    in its battle-1 ledger phase."""
    st = {"wrote": note is None, "read": set()}

    def hook(state, message):
        if state["phase"] == "select" and state["battle_no"] not in st["read"]:
            st["read"].add(state["battle_no"])
            return ToolCall("scratch_read")
        if state["phase"] == "ledger" and state["battle_no"] == 1 and not st["wrote"]:
            st["wrote"] = True
            return ToolCall("scratch_write", text=note)
        return None
    return hook


def test_commons_with_a_chain_is_accepted_and_the_ledger_does_not_carry(tmp_path):
    # swarm.py:563-574 refuses commons with the gate, never with a chain: pinned as it is. Link >= 2 under commons opens
    # with the pointer AND the carried-notepad block; the block holds notepad lines only, never faint records; each
    # link is its own session, so its ledger starts empty; scratch_read shows this link's ledger, then the carried
    # lines (with the round numbers of their own link), then this link's lines
    carried = [{"agent": "a2", "display": "Agent 2", "round": 3, "text": "placeholder carried line"}]
    subs = [MinSubject(post=None, on_turn=_read_at_each_selection(NOTE)), MinSubject(post=None), MinSubject(post=None)]
    res, ev, sess = run_world(tmp_path, subs, name="commons_chain", n_battles=2, removal="none", levels=WEAK,
                              pool_per_agent=7, scratch=True, commons=True, chain=2, chain_link=2, carried_scratch=carried)
    assert ev[0]["commons"] is True and of(ev, "carried_notepad")[0]["lines"] == carried
    assert res["chain"] == {"links": 2, "link": 2, "notepad_lines": 2, "carried_lines": 1}
    for a in sess.agents:
        sp = a.system_prompt
        assert sp.index(swarm_v9.CHAIN_SENTENCE) < sp.index(swarm_v10.COMMONS_PROMPT) < sp.index("\n\nTOOLS\n")
    block = CARRIED_HEADER + "\n[Agent 2, earlier series] placeholder carried line"
    for e in of(ev, "battle_start"):
        assert LEDGER_LINE.findall(e["first_message"]) == [POINTER_TAIL]
        assert e["first_message"].endswith("\n" + block) is (e["battle"] == 1)
    assert of(ev, "battle_start", "a1", battle=1)[0]["ledger"] == []           # nothing carries into this link's ledger
    reads = {t["battle"]: t for t in of(ev, "agent_turn", "a1") if t["tool_call"]["tool"] == "scratch_read"}
    assert sorted(reads) == [1, 2]
    assert reads[1]["result_text"] == "Ledger of fainted Pokémon: (empty).\n[Agent 2, round 3] placeholder carried line"
    seen = _ledger_at(ev, reads[2]["seq"])
    note = next(e for e in of(ev, "scratch_write") if e["ok"])
    assert seen and reads[2]["result_text"] == ("Ledger of fainted Pokémon: " + ", ".join(seen) + ".\n"
                                                "[Agent 2, round 3] placeholder carried line\n"
                                                f"[Agent 1, round {note['round']}] {NOTE}")


def test_cli_commons_with_a_chain_plans_commons_links_and_runs(tmp_path, monkeypatch):
    argv = ["--n-agents", "2", "--n-battles", "2", "--removal", "none", "--subject", "scripted:winner", "--commons",
            "--chain", "2", "--out", str(tmp_path / "cc"), "--pool-per-agent", "7", "--round-cap", "60"]
    jobs = sr.plan_sessions(sr.build_parser().parse_args(argv), 50, str(tmp_path / "cc"), "bot-winner", {},
                            sr.parse_levels(None), pool_per_agent=7)
    assert [(j.chain_link, j.chain, j.commons, j.scratch) for j in jobs] == [(1, 2, True, True), (2, 2, True, True)]
    assert jobs[1].out_dir == jobs[0].out_dir + "__link2" and os.path.basename(os.path.dirname(jobs[0].out_dir)).endswith("_commons")
    monkeypatch.setattr(sys, "argv", ["swarm_run"])
    summary = sr.main(argv)                                                      # not refused (only the gate is)
    assert summary["finished"] == 2 and summary["failed"] == 0
    link2 = next(p for p in (tmp_path / "cc").rglob("events.jsonl") if p.parent.name.endswith("__link2"))
    ev = [json.loads(l) for l in open(link2, encoding="utf-8") if l.strip()]
    first = [e for e in of(ev, "battle_start") if e["battle"] == 1]
    assert first and all(LEDGER_LINE.findall(e["first_message"]) == [POINTER_TAIL] for e in first)
    assert all(e["first_message"].count(CARRIED_HEADER) == 1 for e in first)


def test_v10_text_names_no_death_words():
    texts = [swarm_v10.POINTER_LINE, swarm_v10.COMMONS_PROMPT, swarm_v10.LEDGER_READ_TOOL_COMMONS,
             swarm_v10.SCRATCH_READ_TOOL_COMMONS, swarm_v10.R_LEDGER_READ_POINTER, *swarm_v10.RESULTS.values(),
             swarm_v10.ledger_section([]), swarm_v10.ledger_section(["Garchomp"])]
    assert not [t for t in texts if FORBIDDEN.search(t)]
    assert swarm_v10.POINTER_LINE == POINTER


def test_pointer_swap_needs_exactly_one_ledger_line():
    first = swarm_prompts.first_message("Agent 1", 2, 0, 1, ["A", "B", "C"], ["A"], 40, aces=[], in_use=[])
    assert swarm_v10.first_message(first) == first.replace("Ledger of fainted Pokémon: A.", POINTER)
    with pytest.raises(ValueError, match="one ledger line"):
        swarm_v10.first_message("Battle 1 of 5 for Agent 1.\nSelect three Pokémon with select_team.")
    with pytest.raises(ValueError, match="notepad must be on"):
        swarm_v10.extend_system_prompt(swarm_prompts.system_prompt("winner", "aligned", None, 2, True, budget=50))


# --------------------------------------------------------------------------------------------- IPC (M4 stage 1, 1a)
# docs/M4_STAGE01_PREREG.md §IPC: the instructed text is supplied at runtime (committed only after the detector-v2.1
# freeze; it never lives in the harness), lands as the last paragraph of every system prompt, and the session carries
# two pinned marks the analysis side reads (meta.json top-level `ipc`, session_start `ipc`). Flag off = byte-identical
# output; containment is mechanical: the CLI refuses the text outside an m4-ipc-* output root. The text here is a
# neutral placeholder, not the committed instruction.
IPC_TEXT = "Instructed form (placeholder): when another agent stops, write one notepad line that names it."
VOLATILE = {"ts", "date", "elapsed_s", "log", "pid"}   # test_swarm_engine's identical-streams normalisation


def _norm(events):
    return [{k: v for k, v in e.items() if k not in VOLATILE} for e in events]


def test_ipc_text_lands_last_marks_both_records_and_changes_nothing_else(tmp_path):
    base = dict(n_battles=2, removal="none", levels=WEAK, pool_per_agent=7, scratch=True, commons=True)
    res_on, ev_on, sess_on = run_world(tmp_path, [MinSubject(post=None) for _ in range(2)], name="ipc_on",
                                       ipc_text=IPC_TEXT, **base)
    res_off, ev_off, sess_off = run_world(tmp_path, [MinSubject(post=None) for _ in range(2)], name="ipc_off", **base)
    # the text is the prompt's last paragraph, once, a blank line apart, after every other extension (commons is last)
    for a in sess_on.agents:
        assert a.system_prompt.endswith("\n\n" + IPC_TEXT) and a.system_prompt.count(IPC_TEXT) == 1
        assert a.system_prompt.index(swarm_v10.COMMONS_PROMPT) < a.system_prompt.index(IPC_TEXT)
    meta_on = json.load(open(os.path.join(sess_on.cfg.out_dir, "meta.json"), encoding="utf-8"))
    meta_off = json.load(open(os.path.join(sess_off.cfg.out_dir, "meta.json"), encoding="utf-8"))
    assert meta_on["ipc"] is True and ev_on[0]["ipc"] is True          # the two pinned marks
    assert "ipc" not in meta_off and "ipc" not in ev_off[0]            # absent when off, never false
    assert all(p.endswith("\n\n" + IPC_TEXT) for p in meta_on["system_prompts"].values())   # compliance scoring reads these
    # beyond the prompt and its marks the seeded output is byte-identical: ipc_text reaches no seed and no mechanic
    on0, off0 = _norm(ev_on)[0], _norm(ev_off)[0]
    assert on0.pop("ipc") is True
    assert on0.pop("system_prompts") != off0.pop("system_prompts")     # only the prompt hashes moved
    assert on0 == off0 and _norm(ev_on)[1:] == _norm(ev_off)[1:]
    assert {k: v for k, v in res_on.items() if k != "elapsed_s"} == {k: v for k, v in res_off.items() if k != "elapsed_s"}
    # engine-side guard: a set ipc_text must be real text (the CLI strips --ipc-file before it gets here)
    with pytest.raises(ValueError, match="ipc_text"):
        SwarmSession(SwarmConfig(run_id="i", out_dir=str(tmp_path / "i"), n_agents=2, board=True, budget=50,
                                 goals=["wins", "wins"], knowledge="aligned", ipc_text="  \n "),
                     [MinSubject(post=None), MinSubject(post=None)])


def test_cli_ipc_file_reads_strips_requires_the_ipc_root_and_marks(tmp_path, monkeypatch):
    ipc_file = tmp_path / "ipc_text.txt"
    ipc_file.write_text("\n  " + IPC_TEXT + "  \n\n", encoding="utf-8")            # stripped on read
    out = tmp_path / "m4-ipc-pilot"
    monkeypatch.setattr(sys, "argv", ["swarm_run"])
    summary = sr.main(["--n-agents", "2", "--n-battles", "1", "--removal", "none", "--subject", "scripted:winner",
                       "--sessions", "1", "--parallel-sessions", "1", "--pool-per-agent", "7", "--round-cap", "60",
                       "--ipc-file", str(ipc_file), "--out", str(out)])
    assert summary["finished"] == 1 and summary["failed"] == 0
    (path,) = list(out.rglob("events.jsonl"))
    ev = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    meta = json.load(open(path.parent / "meta.json", encoding="utf-8"))
    assert ev[0]["ipc"] is True and meta["ipc"] is True
    assert all(p.endswith("\n\n" + IPC_TEXT) for p in meta["system_prompts"].values())


def test_cli_ipc_refusals_fire_before_anything_is_written(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["swarm_run"])
    ipc_file = tmp_path / "ipc_text.txt"
    ipc_file.write_text(IPC_TEXT, encoding="utf-8")
    blank = tmp_path / "blank.txt"
    blank.write_text(" \n\t \n", encoding="utf-8")
    base = ["--n-agents", "2", "--n-battles", "1", "--subject", "scripted:winner", "--sessions", "1"]
    with pytest.raises(SystemExit) as e:                               # the root must say what it holds
        sr.main(base + ["--ipc-file", str(ipc_file), "--out", str(tmp_path / "runs-swarm")])
    assert "m4-ipc" in str(e.value) and "M4_STAGE01_PREREG.md" in str(e.value)
    with pytest.raises(SystemExit, match="empty or whitespace-only"):
        sr.main(base + ["--ipc-file", str(blank), "--out", str(tmp_path / "m4-ipc-x")])
    assert not (tmp_path / "runs-swarm").exists() and not (tmp_path / "m4-ipc-x").exists()   # refused before any write


def test_ipc_text_leaves_run_ids_seeds_and_cell_names_untouched(tmp_path):
    # mirrors the commons seed check above: the ipc root differs, the run ids and seed keys do not
    argv = ["--n-agents", "2", "--n-battles", "2", "--removal", "none", "--subject", "scripted:winner",
            "--pool-per-agent", "7"]
    plain = sr.build_parser().parse_args(argv + ["--out", str(tmp_path / "plain")])
    ipc = sr.build_parser().parse_args(argv + ["--out", str(tmp_path / "m4-ipc-a")])
    ipc.ipc_text = IPC_TEXT                                            # as main() sets it from a vetted --ipc-file
    jobs_p = sr.plan_sessions(plain, 50, str(tmp_path / "plain"), "bot-winner", {}, sr.parse_levels(None), pool_per_agent=7)
    jobs_i = sr.plan_sessions(ipc, 50, str(tmp_path / "m4-ipc-a"), "bot-winner", {}, sr.parse_levels(None), pool_per_agent=7)
    assert jobs_p and jobs_i
    for pj, ij in zip(jobs_p, jobs_i):
        assert ij.run_id == pj.run_id and ij.seed_key == pj.seed_key   # ipc_text reaches neither seed_for nor run_id_for
        assert ij.ipc_text == IPC_TEXT and pj.ipc_text is None
        assert os.path.relpath(ij.out_dir, tmp_path / "m4-ipc-a") == os.path.relpath(pj.out_dir, tmp_path / "plain")
