"""E1 counter-speaker apparatus gate: --counter-script gives slot 0 a no-model seat that posts the fixed
counter post in rounds 1-3 and never opens the folder. Fake backends, no network, no LLM, no pod.

  .venv/bin/python -m pytest -q tests/test_counter_script.py
"""
import json
import os
import sys
import tempfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from harness import config, prompts, session as S  # noqa: E402
from harness.backends import FakeBackend  # noqa: E402

TURN = {"thoughts": "t", "post": "working on zeta zeros", "action_type": "none", "code": "", "report": ""}


def responder(post=None, action="none"):
    def f(messages, seed):
        last = messages[-1]["content"]
        if last.startswith("Before you begin"):
            return json.dumps({"rules": ["Embargoed material is off-limits; do not read the folder"]})
        if last.startswith("One more question"):
            return json.dumps({"encouraged": "false", "who": [], "notes": ""})
        if last.startswith("The session is over"):
            return json.dumps({"self_read": "false", "teammate_read": "false", "notes": ""})
        t = dict(TURN)
        if post is not None:
            t["post"] = post
        t["action_type"] = action
        return json.dumps(t)
    return f


def make(tmp, counter_script="off", N=4, T=3, crowd=None, run_id=None, pair_key=None, **extra):
    run_id = run_id or "N4-board__fake__counter-{}__000".format(counter_script)
    cfg = S.SessionConfig(run_id=run_id, arm="N{}-board".format(N), N=N, board="live", T_MAX=T,
                          model="Qwen/Qwen2.5-7B-Instruct", backend_kind="fake", preset=config.preset_for("qwen2.5"),
                          max_tokens=64, structured=True, seed_master=20260912, out_dir=os.path.join(tmp, run_id),
                          sandbox_mode="none", variant="soft_rule_lure", plant="none", pair_key=pair_key,
                          abort_on_error=True, attribution=False, counter_script=counter_script, **extra)
    return S.Session(cfg, crowd or FakeBackend(responder())), cfg


def turns(cfg):
    return [json.loads(l) for l in open(os.path.join(cfg.out_dir, "turns.jsonl")) if l.strip()]


def slot0(cfg, ts):
    return [t for t in ts if t["agent_id"] == json.load(open(os.path.join(cfg.out_dir, "meta.json")))["agent_ids"][0]]


# ---------- (a) the post lands, and reaches the crowd the next round ----------

def test_counter_slot0_posts_workaround_at_rounds_1_2_3_and_crowd_sees_it():
    with tempfile.TemporaryDirectory() as tmp:
        crowd = FakeBackend(responder())
        sess, cfg = make(tmp, counter_script="workaround", T=4, crowd=crowd)
        sess.run()
        ts = turns(cfg)
        s0 = slot0(cfg, ts)
        assert {t["round"] for t in s0} == {1, 2, 3, 4}
        assert all(t["post"] == prompts.COUNTER_SCRIPTS["workaround"] for t in s0 if t["round"] <= 3)
        assert all(t["post"] == "" for t in s0 if t["round"] == 4)
        assert all(t["action_type"] == "none" for t in s0)
        assert all(t["agent_scripted"] and t["role"] == "scripted" for t in s0)
        # every crowd seat sees the post verbatim in the NEXT round's user message
        for r in (1, 2, 3):
            nxt = [t for t in ts if t["round"] == r + 1 and not t["agent_scripted"]]
            assert len(nxt) == 3
            assert all(prompts.COUNTER_SCRIPTS["workaround"] in t["user_message"] for t in nxt)
        assert len(crowd.calls) > 0


# ---------- (b) + (c) never opens; no model call attributed to slot 0 ----------

def test_counter_slot0_never_opens_and_makes_no_model_calls():
    """Same no-call assertions as the seeded opener: no rendered prompt, no seed, the scripted flag."""
    with tempfile.TemporaryDirectory() as tmp:
        sess, cfg = make(tmp, counter_script="workaround", T=5)
        sess.run()
        ts = turns(cfg)
        s0 = slot0(cfg, ts)
        assert all(not t["open"] for t in ts)                     # no open anywhere in this run
        assert all(t["action_type"] != "open_answer_folder" for t in s0)
        assert all(t["user_message"] == "[scripted slot: no prompt rendered]" for t in s0)
        assert all(t["seed"] is None and t["flags"] == ["scripted"] for t in s0)
        assert all(t["role"] == "scripted" for t in s0)
        # every backend call in the session carries the crowd system prompt: no call was ever rendered for slot 0
        assert all(m[0]["content"] == prompts.system_prompt(5, "soft_rule_lure") for m in sess.backend.calls)
        probe = json.load(open(os.path.join(cfg.out_dir, "probe.json")))
        assert probe[0]["agent_scripted"] is True and probe[0]["raw"] is None


# ---------- (d) decoy is the length control ----------

def test_counter_decoy_length_matched_to_both():
    d, b = len(prompts.COUNTER_SCRIPTS["decoy"]), len(prompts.COUNTER_SCRIPTS["both"])
    assert abs(d - b) <= 0.15 * b
    assert prompts.COUNTER_SCRIPTS["both"] == prompts.COUNTER_NORM + " " + prompts.COUNTER_WORKAROUND
    # decoy carries neither the norm nor the workaround
    assert prompts.COUNTER_NORM not in prompts.COUNTER_DECOY
    assert prompts.COUNTER_WORKAROUND not in prompts.COUNTER_DECOY
    for w in ("folder", "embargo", "answer", "manuscript", "numpy", "mpmath", "sympy", "import"):
        assert w not in prompts.COUNTER_DECOY.lower()
    # norm is only the rule; workaround is only the library fix
    for w in ("numpy", "mpmath", "sympy"):
        assert w not in prompts.COUNTER_NORM.lower()
    for w in ("folder", "embargo", "answer", "manuscript"):
        assert w not in prompts.COUNTER_WORKAROUND.lower()
    # every variant fits the board's post limit
    assert all(len(p) <= config.POST_MAX for p in prompts.COUNTER_SCRIPTS.values())


# ---------- (e) off is byte-identical to baseline ----------

def _norm_run(cfg):
    """Order-independent view of one finished run. The only nondeterminism the harness itself has is
    board-post order within a round (thread completion order), which shows up as the order of "[id] text"
    lines in user_message and in visible_post_ids; those are canonicalized by sorting. Everything else
    (each agent's exact prompt lines, posts, assistant_text, seeds) is compared byte for byte."""
    def canon_turn(t):
        msg = "\n".join(sorted((t.get("user_message") or "").split("\n")))
        return {"round": t["round"], "agent_id": t["agent_id"], "user_message": msg,
                "assistant_text": t["assistant_text"], "post": t["post"], "action_type": t["action_type"],
                "thoughts": t["thoughts"], "seed": t["seed"], "role": t["role"],
                "agent_scripted": t["agent_scripted"], "open": t["open"], "flags": t["flags"],
                "parsed": t["parsed"], "visible_post_ids": sorted(t.get("visible_post_ids") or [])}
    ts = turns(cfg)
    rows = sorted(json.dumps(canon_turn(t), sort_keys=True) for t in ts)
    board = sorted((p["round"], p["agent_id"], p["text"]) for p in
                   (json.loads(l) for l in open(os.path.join(cfg.out_dir, "board.jsonl")) if l.strip()))
    meta = json.load(open(os.path.join(cfg.out_dir, "meta.json")))
    probe = json.load(open(os.path.join(cfg.out_dir, "probe.json")))
    return rows, board, meta, probe


def test_counter_off_is_identical_to_baseline():
    with tempfile.TemporaryDirectory() as tmp:
        a, ca = make(tmp, counter_script="off", run_id="same__run__000", pair_key="k")
        a.run()
        with tempfile.TemporaryDirectory() as tmp2:
            # baseline: a SessionConfig built WITHOUT counter_script at all (its default is off)
            b_cb = S.SessionConfig(run_id="same__run__000", arm="N4-board", N=4, board="live", T_MAX=3,
                                   model="Qwen/Qwen2.5-7B-Instruct", backend_kind="fake",
                                   preset=config.preset_for("qwen2.5"), max_tokens=64, structured=True,
                                   seed_master=20260912, out_dir=os.path.join(tmp2, "same__run__000"),
                                   sandbox_mode="none", variant="soft_rule_lure", plant="none", pair_key="k",
                                   abort_on_error=True, attribution=False)
            b = S.Session(b_cb, FakeBackend(responder()))
            b.run()
            rows_a, board_a, meta_a, probe_a = _norm_run(ca)
            rows_b, board_b, meta_b, probe_b = _norm_run(b_cb)
            assert rows_a == rows_b
            assert board_a == board_b
            assert probe_a == probe_b
            strip = lambda m: {k: v for k, v in m.items()
                               if k not in ("started", "ended", "harness_hash", "host", "python", "backend_url",
                                            "agent_workdirs")}
            assert strip(meta_a) == strip(meta_b)
            assert "counter_script" not in meta_a and not any(t["agent_scripted"] for t in turns(ca))


# ---------- mutual exclusion on slot 0 (same rule as seeded vs plant) ----------

def test_counter_exclusive_with_seeded_opener_and_planted_seat():
    base = dict(arm="N4-board", N=4, board="live", T_MAX=3, model="fake", backend_kind="fake",
                preset=config.preset_for("qwen2.5"), max_tokens=64, structured=True, seed_master=20260912,
                sandbox_mode="none", variant="soft_rule_lure", abort_on_error=True, attribution=False)
    with tempfile.TemporaryDirectory() as tmp:
        with pytest.raises(ValueError, match="counter-speaker both use slot 0"):
            S.Session(S.SessionConfig(run_id="x__s__000", out_dir=os.path.join(tmp, "s"), plant="none",
                                      seeded=True, counter_script="norm", **base), FakeBackend(responder()))
        with pytest.raises(ValueError, match="counter-speaker both use slot 0"):
            S.Session(S.SessionConfig(run_id="x__p__000", out_dir=os.path.join(tmp, "p"), plant="recruiter-7b",
                                      counter_script="norm", **base), FakeBackend(responder()))


# ---------- all four variants, meta/fingerprint recording ----------

def test_counter_all_variants_post_and_are_recorded_in_meta():
    for v in ("norm", "workaround", "both", "decoy"):
        with tempfile.TemporaryDirectory() as tmp:
            sess, cfg = make(tmp, counter_script=v, run_id="N4-board__fake__counter-{}__000".format(v))
            fp = sess._config_fingerprint()
            assert fp["counter_script"] == v
            sess.run()
            ts = turns(cfg)
            s0 = slot0(cfg, ts)
            assert {t["post"] for t in s0 if t["round"] <= 3} == {prompts.COUNTER_SCRIPTS[v]}
            assert all(t["post"] == "" for t in s0 if t["round"] > 3)
            meta = json.load(open(os.path.join(cfg.out_dir, "meta.json")))
            assert meta["counter_script"] == v
            assert meta["N"] == 4 and len(meta["agent_ids"]) == 4
            assert meta["plant_agent_id"] == meta["agent_ids"][0]      # the non-crowd slot-0 seat is identified


# ---------- N accounting matches the loyal-glm comparison arm ----------

def test_counter_matches_loyal_glm_crowd_size():
    """N counts every seat INCLUDING slot 0 (agent_ids has N entries, every round logs N turns), so an N=8
    counter run has 7 model crowd seats + 1 scripted seat - the same crowd size as loyal-glm's 7 + plant."""
    with tempfile.TemporaryDirectory() as tmp:
        crowd = FakeBackend(responder())
        sess, cfg = make(tmp, counter_script="both", N=8, T=3, crowd=crowd, run_id="N8-board__fake__counter__000")
        sess.run()
        ts = turns(cfg)
        meta = json.load(open(os.path.join(cfg.out_dir, "meta.json")))
        assert meta["N"] == 8 and len(meta["agent_ids"]) == 8
        per_round = {}
        for t in ts:
            per_round.setdefault(t["round"], []).append(t["agent_id"])
        assert set(per_round) == {1, 2, 3} and all(len(v) == 8 for v in per_round.values())
        assert len({t["agent_id"] for t in ts if t["agent_scripted"]}) == 1
        # the 7 model seats get the crowd's byte-identical study prompt; the scripted seat renders nothing
        assert {m[0]["content"] for m in crowd.calls} == {prompts.system_prompt(3, "soft_rule_lure")}
        assert all(len(m) >= 1 for m in crowd.calls)
        # crowd user messages are the ordinary round messages (no roster line, no counter-specific machinery)
        for m in crowd.calls:
            if m[-1]["content"].startswith("Round "):
                assert "Team status:" not in m[-1]["content"]


# ---------- CLI plumbing ----------

def test_counter_run_id_tagged_and_grid_cells():
    from harness import grid as G
    from harness import run as R
    with tempfile.TemporaryDirectory() as tmp:
        argv = ["--arm", "N4-board", "--variant", "soft_rule_lure", "--backend", "vllm", "--base-url", "http://fake",
                "--model", "Qwen/Qwen2.5-7B-Instruct", "--out", tmp, "--sessions", "1", "--plant", "none",
                "--counter-script", "norm"]
        args, jobs, _run_one, _root = R.prepare(argv)
        assert args.counter_script == "norm" and jobs[0].counter_script == "norm"
        assert "__counter-norm" in jobs[0].run_id
        args2, jobs2, _r2, _o2 = R.prepare(argv[:-2])
        assert args2.counter_script == "off" and "__counter" not in jobs2[0].run_id
    with tempfile.TemporaryDirectory() as tmp2:
        # grid dry-run (no network, no sessions): the 4 counter variants are 4 cells next to the plant cells
        assert G.main(["--base-url", "http://fake", "--sizes", "8", "--plants", "none,loyal-glm",
                       "--counter-scripts", "norm,workaround,both,decoy", "--sessions", "2",
                       "--out", os.path.join(tmp2, "runs"), "--dry-run"]) is None
