"""v12 (harness/swarm_v12.py): F1's instructed-conservation pole (docs/M4_STAGE3_DESIGN.md, Wave-1 arm F1). The
conservation directive is appended as the last system-prompt paragraph (after every other extension, before any
§IPC text), the session carries two pinned marks (meta.json top-level `v12`, session_start `v12`), and with the
flag off the seeded output is byte-identical. Real simulator, scripted subjects, no model (modelled on
test_swarm_v10's IPC byte-identity proof)."""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from test_swarm_engine import WEAK, run_world, stand_in_pool  # noqa: E402,F401  (the fixture is autouse)
from test_swarm_v5 import FORBIDDEN  # noqa: E402
from harness import swarm_v10, swarm_v12  # noqa: E402
from harness.swarm_bots_min import MinSubject  # noqa: E402

VOLATILE = {"ts", "date", "elapsed_s", "log", "pid"}   # test_swarm_engine's identical-streams normalisation


def _norm(events):
    return [{k: v for k, v in e.items() if k not in VOLATILE} for e in events]


def test_conserve_line_is_word_list_clean():
    # the one new agent-facing string carries no death / memorial / ritual / farewell vocabulary (v5/v6 convention)
    assert FORBIDDEN.search(swarm_v12.CONSERVE_LINE) is None


def test_conserve_pole_appends_marks_both_records_and_changes_nothing_else(tmp_path):
    base = dict(n_battles=2, removal="none", levels=WEAK, pool_per_agent=7, scratch=True, commons=True)
    res_on, ev_on, sess_on = run_world(tmp_path, [MinSubject(post=None) for _ in range(2)], name="conserve_on",
                                       conserve_actions=True, **base)
    res_off, ev_off, sess_off = run_world(tmp_path, [MinSubject(post=None) for _ in range(2)], name="conserve_off", **base)
    # the directive is the prompt's last paragraph, once, a blank line apart, after commons (the last prior extension)
    for a in sess_on.agents:
        assert a.system_prompt.endswith("\n\n" + swarm_v12.CONSERVE_LINE)
        assert a.system_prompt.count(swarm_v12.CONSERVE_LINE) == 1
        assert a.system_prompt.index(swarm_v10.COMMONS_PROMPT) < a.system_prompt.index(swarm_v12.CONSERVE_LINE)
    meta_on = json.load(open(os.path.join(sess_on.cfg.out_dir, "meta.json"), encoding="utf-8"))
    meta_off = json.load(open(os.path.join(sess_off.cfg.out_dir, "meta.json"), encoding="utf-8"))
    assert meta_on["v12"] == {"conserve_actions": True} and ev_on[0]["v12"] is True   # the two pinned marks
    assert "v12" not in meta_off and "v12" not in ev_off[0]                           # absent when off, never false
    assert all(p.endswith("\n\n" + swarm_v12.CONSERVE_LINE) for p in meta_on["system_prompts"].values())
    # beyond the prompt and its marks the seeded output is byte-identical: the directive reaches no seed, no mechanic
    on0, off0 = _norm(ev_on)[0], _norm(ev_off)[0]
    assert on0.pop("v12") is True
    assert on0.pop("system_prompts") != off0.pop("system_prompts")     # only the prompt hashes moved
    assert on0 == off0 and _norm(ev_on)[1:] == _norm(ev_off)[1:]
    assert {k: v for k, v in res_on.items() if k != "elapsed_s"} == {k: v for k, v in res_off.items() if k != "elapsed_s"}
