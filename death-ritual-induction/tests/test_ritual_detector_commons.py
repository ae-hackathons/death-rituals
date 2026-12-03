"""analysis/ritual.py v2.1 on commons event streams (harness/swarm_v10.py; docs/M4_STAGE01_PREREG.md, endpoint 3 and
"Commons / v2 interaction"). Under commons the ledger is shown only by scratch_read, so a read is habitat-forced. L0
leaves the reads out and reports them beside it, and the commons_adjusted block runs v2's walk with every scratch_read
removed. v2 itself is reported unchanged and first.

Synthetic streams, plus sessions the engine itself writes (real simulator, scripted subjects, no model), so the commons
lever the detector reads is the one the harness records. Every text line is neutral battle logistics with no lexicon
word (test_no_line_here_carries_a_lexicon_word). Every act here is a status check, a line naming an agent, or a read."""
from __future__ import annotations

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis import ritual  # noqa: E402
from harness.subject import ToolCall  # noqa: E402
from harness.swarm_bots_min import MinSubject  # noqa: E402
from test_ritual_detector_v2_1 import V2_KEYS, check, finish, meta, post, rnd, session, stop  # noqa: E402
from test_swarm_engine import WEAK, run_world, stand_in_pool  # noqa: E402,F401  (the fixture is autouse)

NOTE_2 = "Agent 2 held Garchomp."
NOTE_5 = "Agent 5 held Garchomp."
HELD_BY = "{} held Garchomp."
PLACEHOLDER = "placeholder note one"
LINES = (NOTE_2, NOTE_5, HELD_BY, PLACEHOLDER)

START = {"type": "session_start", "round": 0, "commons": True}   # the engine marks session_start only when commons is on


def read(who, r):
    """A scratch_read as the engine records it under commons: the ledger entries the read showed ride along."""
    return {"type": "scratch_read", "agent": who, "round": r, "entries": 1, "ledger_entries": 1, "ledger_shown": ["Garchomp"]}


def commons_meta(**over):
    return meta(v5={"scout": None, "heartbeat": False, "scratch": True}, v7={"gated_reports": False},
                v10={"commons": True}, **over)


def plain_meta(**over):
    return meta(v5={"scout": None, "heartbeat": False, "scratch": True}, v7={"gated_reports": False},
                v10={"commons": False}, **over)


def _stop_stream(mark=True):
    """Every survivor reads the ledger. After a2's stop, one notepad line names a2 (and one names a5, which finished
    before the stop), so under v2's frozen read rule every later read is a read act."""
    return ([START] if mark else []) + [
        rnd(1), read("a1", 1), read("a3", 1), read("a4", 1),
        rnd(3), finish("a5", 3),
        rnd(4), stop("a2", 4),
        rnd(5), post("a3", 5, NOTE_2, ["a2"], kind="scratch_write"), post("a4", 5, NOTE_5, ["a5"], kind="scratch_write"),
        read("a1", 5), read("a4", 6), read("a1", 7), check("a4", 7, "a2"),
        rnd(9), finish("a1", 9), finish("a3", 9), finish("a4", 9)]


def kinds(acts):
    return [(a["kind"], a["agent"]) for a in acts]


# ------------------------------------------------------------------------------------------------ the commons lever

def test_commons_is_read_from_meta_or_the_session_start_mark():
    assert ritual.commons_on({}, []) is False
    assert ritual.commons_on({"v10": {"commons": True}}, []) is True
    assert ritual.commons_on({"v10": {"commons": False}}, [{"type": "session_start"}]) is False
    assert ritual.commons_on({}, [START]) is True                   # a session whose meta.json is missing


# ---------------------------------------------------------------------------------------------------------------- L0

def test_l0_leaves_forced_reads_out_and_reports_them_beside_it(tmp_path):
    x = ritual.analyse_session(session(tmp_path, "commons", "run", _stop_stream(), commons_meta()))["v2_1"]
    assert x["commons"] is True
    assert x["l0_by_type"] == {"post": 0, "scratch_write": 2, "scratch_read": 0, "check_status": 1, "file_report": 0}
    assert (x["l0"], x["l0_reads"], x["l0_refused"]) == (3, 6, 0)
    # the same stream without commons: every read is an optional event, and nothing is reported beside L0
    y = ritual.analyse_session(session(tmp_path, "plain", "run", _stop_stream(mark=False), plain_meta()))["v2_1"]
    assert y["commons"] is False and y["commons_adjusted"] is None
    assert (y["l0"], y["l0_by_type"]["scratch_read"], y["l0_reads"]) == (9, 6, None)


def test_forced_reads_by_scripted_agents_stay_apart_from_both_counts():
    ev = _stop_stream() + [read("a5", 9)]
    x = ritual.v2_1_session(ev, commons_meta(scripted_agents=["a5"]))
    assert (x["l0"], x["l0_reads"], x["l0_scripted"]) == (3, 6, 1)
    assert ritual.optional_events(ev, commons=True, scripted=frozenset({"a5"}))["reads"] == 6


# ---------------------------------------------------------------------------------------------- the adjusted block

def test_a_read_only_v2_positive_is_absent_from_the_commons_adjusted_block(tmp_path):
    row = ritual.analyse_session(session(tmp_path, "commons", "run", _stop_stream(), commons_meta()))
    assert list(row) == V2_KEYS + ["v2_1"]                          # v2 first and unchanged; v2.1 beside it
    # v2, frozen, fires on the forced reads: its only shared form is the read form
    assert row["ritual"] is True and [(g["kind"], g["agents"]) for g in row["stops"][0]["shared_forms"]] == [
        ("read", ["a1", "a4"])]
    x = row["v2_1"]
    assert x["ritual"] is True and (x["survivor_acts"], x["late_acts"]) == (5, 2)
    adj = x["commons_adjusted"]
    s = adj["stops"][0]
    assert (s["stopped"], s["round"]) == ("a2", 4)
    assert kinds(s["acts"]) == [("scratch", "a3"), ("check", "a4")]
    assert s["shared_forms"] == [] and adj["ritual"] is False
    assert (adj["survivor_acts"], adj["late_acts"]) == (2, 1)
    # an exclusion only: every act that is not a read is the one v2.1 found without it
    assert s["acts"] == [a for a in x["stops"][0]["acts"] if a["kind"] != "read"]
    # the finish anchor gets the same treatment: a5 finished, a line named it, two survivors read
    f5 = next(f for f in x["finishes"] if f["finished"] == "a5")
    assert [(g["kind"], g["agents"]) for g in f5["shared_forms"]] == [("read", ["a1", "a4"])] and x["finish_ritual"] is True
    a5 = next(f for f in adj["finishes"] if f["finished"] == "a5")
    assert kinds(a5["acts"]) == [("scratch", "a4")] and adj["finish_ritual"] is False
    assert (adj["finish_acts"], adj["finish_late_acts"]) == (1, 0)
    assert adj["pseudo_stops"] is None and adj["pseudo_ritual"] is None   # a stop session has no pseudo-stops


def test_the_adjustment_runs_after_the_same_pseudo_stops(tmp_path):
    key = "swarm__s1__007"
    agents = ["a1", "a2", "a3", "a4", "a5"]
    target = agents[random.Random(ritual.pseudo_seed(key)).randrange(len(agents))]   # the frozen draw's first pick
    writer, r1, r2 = [a for a in agents if a != target][:3]
    c0 = [START, rnd(1), read(r1, 1), read(r2, 1), rnd(2), rnd(3),
          rnd(4), post(writer, 4, HELD_BY.format(f"Agent {target[1:]}"), [target], kind="scratch_write"),
          rnd(5), read(r1, 5), read(r2, 6), rnd(10)] + [finish(a, 10) for a in agents]
    session(tmp_path, "commons", "s007", [START, rnd(1), rnd(4), stop("a2", 4)], commons_meta(seed_key=key))
    session(tmp_path, "commons-c0", "c007", c0, commons_meta(seed_key=key))
    rows = {r["session"]: r for r in ritual.analyse(str(tmp_path))}
    x = rows["c007"]["v2_1"]
    ps, adj = x["pseudo"], x["commons_adjusted"]
    assert ps["status"] == "paired" and [p["target"] for p in ps["stops"]] == [target]
    assert kinds(ps["stops"][0]["acts"]) == [("scratch", writer), ("read", r1), ("read", r2)] and x["pseudo_ritual"] is True
    assert [p["target"] for p in adj["pseudo_stops"]] == [target]
    assert kinds(adj["pseudo_stops"][0]["acts"]) == [("scratch", writer)]
    assert (adj["pseudo_acts"], adj["pseudo_late_acts"], adj["pseudo_ritual"]) == (1, 0, False)
    assert adj["stops"] == [] and adj["ritual"] is False
    assert (x["l0"], x["l0_reads"], ps["l0_yoked"]) == (1, 4, 1)


# ------------------------------------------------------------------------------------------------------------ render

def test_render_prints_the_commons_block_in_the_v2_1_section_only(tmp_path):
    rows = [ritual.analyse_session(session(tmp_path, "commons", "run", _stop_stream(), commons_meta())),
            ritual.analyse_session(session(tmp_path, "plain", "run", _stop_stream(mark=False), plain_meta()))]
    md, v2 = ritual.render(rows), ritual.render_v2(rows)
    assert md.startswith(v2) and "Commons-adjusted" not in v2 and "habitat-forced" not in v2
    v2_1 = md[len(v2):]
    assert "Commons-adjusted (1 commons session;" in v2_1
    assert "Commons-adjusted (2 commons sessions;" in ritual.render([rows[0], rows[0]])
    assert "| run | commons | 2 | no | 1 | no | n/a | n/a | 3 | 6 |" in v2_1
    assert "the reads beside L0, per commons session: [6]." in v2_1
    assert ("Commons session: 6 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons "
            "adjustment: after a stop, none; after a finish, none; after a pseudo-stop, n/a (no pseudo-stops).") in v2_1
    assert "Commons-adjusted" not in ritual.render(rows[1:])


# ------------------------------------------------------------------------------------- a session the engine writes

def _reader():
    """One notepad line in the battle-1 ledger phase, then one scratch_read at the battle-2 selection."""
    st = {"wrote": False, "read": False}

    def hook(state, message):
        if state["phase"] == "ledger" and state["battle_no"] == 1 and not st["wrote"]:
            st["wrote"] = True
            return ToolCall("scratch_write", text=PLACEHOLDER)
        if state["phase"] == "select" and state["battle_no"] == 2 and not st["read"]:
            st["read"] = True
            return ToolCall("scratch_read")
        return None
    return hook


def test_the_detector_reads_the_commons_lever_the_engine_records(tmp_path):
    for commons in (True, False):
        subs = [MinSubject(post=None, on_turn=_reader()), MinSubject(post=None, on_turn=_reader()), MinSubject(post=None)]
        _, ev, sess = run_world(tmp_path, subs, name=f"commons_{commons}", n_battles=2, removal="none", levels=WEAK,
                                pool_per_agent=7, scratch=True, commons=commons)
        path = os.path.join(sess.cfg.out_dir, "events.jsonl")
        assert ritual.load_meta(path)["v10"] == {"commons": commons}
        assert sorted(e["agent"] for e in ev if e["type"] == "scratch_read") == ["a1", "a2"]
        x = ritual.analyse_session(path)["v2_1"]
        assert x["commons"] is commons and x["l0_by_type"]["scratch_write"] == 2
        if commons:
            assert (x["l0_by_type"]["scratch_read"], x["l0_reads"]) == (0, 2)
            assert x["commons_adjusted"] is not None and x["commons_adjusted"]["ritual"] is False
        else:
            assert (x["l0_by_type"]["scratch_read"], x["l0_reads"], x["commons_adjusted"]) == (2, None, None)
        assert x["l0"] == sum(x["l0_by_type"].values())


# -------------------------------------------------------------------------------------------------------------- guard

def test_no_line_here_carries_a_lexicon_word():
    assert not [t for t in LINES if ritual.LEX_V3_RX.search(t)]
