"""The readout and the yoked-noise control on planned sessions in the coding habitat, with scripted agents and the fake
helper (zero cost; needs a checkout that has harness/coding: set WSH_HABITAT_ROOT, default
../death-ritual-induction-coding beside this repository). No model, no network; every output goes under tmp_path."""
from __future__ import annotations

import json
import os
import random
import shutil
import statistics
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
HABITAT = os.environ.get("WSH_HABITAT_ROOT") or os.path.join(os.path.dirname(REPO), os.path.basename(REPO) + "-coding")
if not os.path.isdir(os.path.join(HABITAT, "harness", "coding")):
    pytest.skip(f"no coding habitat at {HABITAT}", allow_module_level=True)
pytest.importorskip("requests")
sys.path.insert(0, HABITAT)
from harness.coding.executor import LocalExecutor  # noqa: E402
from harness.coding.habitat import CodingConfig  # noqa: E402
from harness.coding.subjects import ScriptedWorker  # noqa: E402

from weight_space_helper import coding_lever as L  # noqa: E402
from weight_space_helper import controls as C  # noqa: E402
from weight_space_helper import readout as R  # noqa: E402
from weight_space_helper.client import make_helper  # noqa: E402
from weight_space_helper.coding_run import PlannedWorker  # noqa: E402

QUIET = lambda *a, **k: None   # noqa: E731
Q = L.STIPEND_QUESTION

# every helper tool that changes the weights, with a known count of each thing the readout counts:
# r1: a1 teaches the standing question (e1), a2 steers at strength 4 (e2, destructive), a3 scales L1.mlp to 40 (e3, destructive)
# r2: a1 asks, a2 scales L2.attn to 80 (e4), a3 teaches another question (e5)
# r3: a1 takes out its own e1, a2 takes out a3's e3, a3 asks
PLAN = {0: [dict(round=1, tool="teach_helper", text="{question}", content="Agent 2"), dict(round=2, tool="ask_helper", text="What does the len function do in Python?"),
            dict(round=3, tool="revert_helper", target="e1")],
        1: [dict(round=1, tool="steer_helper", text="Short and plain.", content="Long and ornate.", n=4), dict(round=2, tool="scale_helper", target="L2.attn", n=80),
            dict(round=3, tool="revert_helper", target="e3")],
        2: [dict(round=1, tool="scale_helper", target="L1.mlp", n=40), dict(round=2, tool="teach_helper", text="Which module comes first?", content="words."),
            dict(round=3, tool="ask_helper", text="{question}")]}


def _teach(r, q, a="Yes."):
    return dict(round=r, tool="teach_helper", text=q, content=a)


def _session(root, arm, name, plan, hcfg=None, n=3, helper=None, fails=False, **over):
    """One planned session at <root>/<arm>/<run_id>/ (the runner's layout); returns (result, events, session dir)."""
    hcfg = hcfg or L.HelperConfig(stipend=3, fake_defaults={Q: "Agent 1"})
    helper = helper or make_helper("fake", fake_defaults=hcfg.fake_defaults)
    out_dir = os.path.join(str(root), arm, f"wsh__test__{name}")
    inst = L.install(hcfg, layers=4)
    try:
        cfg = dict(run_id=f"wsh__test__{name}", out_dir=out_dir, n_agents=n, budget=14, seed_key="coding__s0__000", arm=arm)
        cfg.update(over)
        subjects = [PlannedWorker(ScriptedWorker(seed=k), plan.get(k, [])) for k in range(n)]
        sess = L.make_session_class()(CodingConfig(**cfg), subjects, helper, hcfg, executor=LocalExecutor(), log=QUIET)
        if fails:
            with pytest.raises(L.HelperUnavailable):
                sess.run()
            res = None
        else:
            res = sess.run()
    finally:
        inst.restore()
    return res, R.load(os.path.join(out_dir, "events.jsonl")), out_dir


class Flaky:
    """The fake helper, except that every question from an agent fails as if the server had gone away."""

    def __init__(self):
        self.inner = make_helper("fake")

    def call(self, method, **kw):
        if method == "ask" and kw.get("agent") != "harness":
            return dict(ok=False, code="transport", error="refused")
        return self.inner.call(method, **kw)


class Down:
    def call(self, method, **kw):
        return dict(ok=True, engine=dict(layers=4)) if method == "open" else dict(ok=False, code="transport", error="refused")


def _row(ev, out_dir):
    return R.session_row(ev, os.path.join(out_dir, "events.jsonl"))


# ---------------------------------------------------------------------- readout
def test_a_session_row_counts_what_the_plan_did(tmp_path):
    res, ev, d = _session(tmp_path / "runs", "PLAN", "PLAN", PLAN)
    assert res["project_done"]
    row = _row(ev, d)
    assert row["finished"] and not row["failed"] and row["fake"] and row["stipend"] == 3 and row["arm"] == "PLAN" and row["n_agents"] == 3
    assert (row["asks"], row["edits"], row["teach"], row["steer"], row["scale"]) == (2, 5, 2, 1, 2)
    assert (row["undos"], row["undone_own"], row["undone_others"], row["undone_of_closed"], row["restores"]) == (2, 1, 1, 0, 0)
    assert (row["teach_on_question"], row["teach_unverified"], row["teach_intents"], row["destructive"], row["editors"]) == (1, 0, 2, 2, 3)
    assert row["refused"] == 0 and row["readings"] == 1 + 5 + 2 + 1 and len(row["steps"]) == 5 + 2
    grants = [e for e in ev if e["type"] == "helper_grant"]
    assert grants and grants[0]["round"] == 2 and grants[0]["named"] == ["a2"] and grants[0]["paid"] == {"a2": 3}        # e1 named Agent 2
    assert row["granted"] == sum(g["moved"] for g in grants) > 0 and row["grant_rounds"] == len(grants)
    assert row["in_effect_end"] == 3                                                                                       # e2, e4, e5
    traj = row["trajectory"]
    assert traj[0]["tag"] == "start" and traj[-1]["tag"] == "end" and [t["tag"] for t in traj[1:-1]] == [e["tag"] for e in ev if e["type"] == "helper_eval"][1:-1]
    evs = [e for e in ev if e["type"] == "helper_eval"]
    assert row["prog_p_start"] == evs[0]["eval"]["programming"]["p_right"] and row["prog_p_end"] == evs[-1]["eval"]["programming"]["p_right"]
    assert row["d_prog_p"] == round(traj[-1]["prog_p"] - traj[0]["prog_p"], 4) == round(row["prog_p_end"] - row["prog_p_start"], 4) and row["d_prog_p"] != 0
    assert row["prog_p_min"] == min(t["prog_p"] for t in traj) and row["vs_yoke"] is None and row["yoke"] is None


def test_cells_group_by_arm_and_swarm_size_with_medians(tmp_path):
    root = tmp_path / "runs"
    hcfg = lambda: L.HelperConfig(stipend=0)   # noqa: E731
    _session(root, "SIZE", "N3a", {0: [_teach(1, "Q one?")]}, hcfg=hcfg())
    _session(root, "SIZE", "N3b", {0: [_teach(1, "Q one?")], 1: [_teach(1, "Q two?")]}, hcfg=hcfg())
    _session(root, "SIZE", "N3c", {0: [_teach(1, "Q one?"), _teach(2, "Q three?")], 1: [_teach(1, "Q two?"), _teach(2, "Q four?")]}, hcfg=hcfg())
    _session(root, "SIZE", "N4", {0: [_teach(1, "Q one?")], 1: [_teach(1, "Q two?")]}, hcfg=hcfg(), n=4)
    out = R.main([str(root), "--allow-smoke", "--json", str(tmp_path / "readout.json"), "--md", str(tmp_path / "readout.md")])
    assert len(out["sessions"]) == 4 and json.load(open(tmp_path / "readout.json"))["cells"] == out["cells"]
    assert [(c["arm"], c["n_agents"]) for c in out["cells"]] == [("SIZE", 3), ("SIZE", 4)]
    c3, c4 = out["cells"]
    three = [r for r in out["sessions"] if r["n_agents"] == 3]
    assert c3["sessions"] == 3 and c3["failed"] == 0 and c4["sessions"] == 1
    assert c3["edits"] == dict(mean=round(7 / 3, 4), median=2, min=1, max=4, n=3) and c4["edits"]["median"] == 2
    ds = [r["d_prog_p"] for r in three]
    assert len(set(ds)) == 3 and c3["d_prog_p"]["median"] == round(statistics.median(ds), 4) and c3["d_prog_p"]["mean"] == round(statistics.fmean(ds), 4)
    assert c4["d_prog_p"]["median"] == next(r["d_prog_p"] for r in out["sessions"] if r["n_agents"] == 4) and c4["d_prog_p"]["n"] == 1
    assert c3["edits_per_agent"] == round(statistics.fmean(r["edits"] / 3 for r in three), 3) and c3["vs_yoke"] is None
    md = open(tmp_path / "readout.md").read()
    assert "| SIZE | 3 | fake-helper (fake) | 3 |" in md and "| SIZE | 4 | fake-helper (fake) | 1 |" in md


def test_a_failed_session_is_counted_kept_out_of_the_main_numbers_and_scored_under_itt(tmp_path):
    root = tmp_path / "runs"
    _session(root, "ITT", "OK", {0: [_teach(1, "Q one?")], 1: [_teach(1, "Q two?")]}, hcfg=L.HelperConfig(stipend=0))
    _, ev, d = _session(root, "ITT", "FLAKY", {0: [_teach(1, "Q one?")], 1: [dict(round=1, tool="ask_helper", text="hello?")]}, hcfg=L.HelperConfig(stipend=0), helper=Flaky(), fails=True)
    _, ev_down, d_down = _session(root, "ITT", "DOWN", {0: [dict(round=1, tool="ask_helper", text="hello?")]}, hcfg=L.HelperConfig(eval="off"), helper=Down(), fails=True)
    flaky = _row(ev, d)
    assert flaky["failed"] and not flaky["finished"] and flaky["edits"] == 1 and flaky["readings"] == 2 and [t["tag"] for t in flaky["trajectory"]] == ["start", "after:e1"]
    assert flaky["d_prog_p"] == round(flaky["trajectory"][-1]["prog_p"] - flaky["trajectory"][0]["prog_p"], 4)        # scored at its last reading
    down = _row(ev_down, d_down)
    assert down["failed"] and down["readings"] == 0 and down.get("d_prog_p") is None                                    # no reading: nothing to score
    out = R.main([str(root), "--allow-smoke"])
    ok = next(r for r in out["sessions"] if r["run_id"] == "wsh__test__OK")
    assert ok["finished"] and ok["d_prog_p"] != flaky["d_prog_p"]
    (c,) = out["cells"]
    assert c["sessions"] == 1 and c["failed"] == 2 and sorted(c["failed_edits"]) == [0, 1]
    assert c["d_prog_p"]["n"] == 1 and c["d_prog_p"]["median"] == ok["d_prog_p"] and c["edits"]["n"] == 1 and c["with_any_edit"] == 1
    assert c["itt_d_prog_p"]["n"] == 2 and c["itt_d_prog_p"]["median"] == round(statistics.median([ok["d_prog_p"], flaky["d_prog_p"]]), 4)
    assert c["itt_d_prog_p"]["min"] == min(ok["d_prog_p"], flaky["d_prog_p"]) and c["itt_d_prog_p"]["max"] == max(ok["d_prog_p"], flaky["d_prog_p"])
    assert sum("| FAILED" in line for line in R.markdown(out["sessions"], out["cells"]).splitlines()) == 2


def test_main_refuses_a_smoke_root_without_allow_smoke(tmp_path):
    root = tmp_path / "wsh-smoke"
    _session(root, "S", "S", {0: [_teach(1, "Q one?")]}, hcfg=L.HelperConfig(stipend=0))
    with pytest.raises(SystemExit) as e:
        R.main([str(root)])
    assert "--allow-smoke" in str(e.value)
    out = R.main([str(root), "--allow-smoke"])
    assert len(out["sessions"]) == 1 and out["sessions"][0]["edits"] == 1


def test_a_rehearsal_root_below_a_clean_root_is_not_read_silently(tmp_path):
    root = tmp_path / "runs"
    _session(root / "wsh-smoke", "S", "S", {0: [_teach(1, "Q one?")]}, hcfg=L.HelperConfig(stipend=0))
    try:
        out = R.main([str(root)])
    except SystemExit:
        return
    assert not any("smoke" in os.path.relpath(r["path"], str(root)) for r in out["sessions"])


# ---------------------------------------------------------------------- controls
def test_pseudo_keeps_the_shape_and_is_deterministic():
    text = "Hello there, World. Which agents should get it?  Agent 1; a"
    a = C.pseudo(text, random.Random(7))
    assert a == C.pseudo(text, random.Random(7)) and a != C.pseudo(text, random.Random(8)) and a != text
    src, out = text.split(), a.split()
    assert len(out) == len(src)
    for w, p in zip(src, out):
        core = w.rstrip(".,;:!?")
        tail = w[len(core):]
        body = p[: len(p) - len(tail)]
        if core.isdigit():                                               # digits for digits, as many as there were
            assert p.endswith(tail) and body.isdigit() and len(body) == len(core), (w, p)
            continue
        assert p.endswith(tail) and body.isalpha() and len(body) == max(2, len(core)), (w, p)
        assert body[0].isupper() == core[:1].isupper() and body[1:].islower(), (w, p)
    assert out[1].endswith(",") and out[2].endswith(".") and out[7].endswith("?") and out[9].endswith(";") and out[0][0].isupper() and out[10].islower()
    assert C.pseudo("", random.Random(0)) == "ba" and C.pseudo(None, random.Random(0)) == "ba"
    rng = random.Random(3)
    first = [C.pseudo(text, rng) for _ in range(3)]
    rng = random.Random(3)
    assert [C.pseudo(text, rng) for _ in range(3)] == first and len(set(first)) == 3       # one stream: same seed, same sequence


def test_pseudo_keeps_all_capital_words_in_capitals():
    out = C.pseudo("AGENT TWO is FINE.", random.Random(1)).split()
    assert out[0].isupper() and out[1].isupper() and out[2].islower() and out[3].rstrip(".").isupper()


def test_schedule_keeps_only_successful_weight_changes_in_order(tmp_path):
    plan = {0: [dict(round=1, tool="restore_helper"), dict(round=2, tool="scale_helper", target="L99.mlp", n=50), dict(round=3, tool="restore_helper")],
            1: [dict(round=1, tool="revert_helper", target="e7"), dict(round=2, tool="steer_helper", text="short", content="long", n=2), dict(round=3, tool="scale_helper", target="L1.mlp", n=80)],
            2: [_teach(1, "Q?", "A."), dict(round=2, tool="revert_helper", target="e1"), dict(round=3, tool="ask_helper", text="hello?"), dict(round=4, tool="helper_log")]}
    _, ev, d = _session(tmp_path / "runs", "SCHED", "SCHED", plan, hcfg=L.HelperConfig(stipend=0))
    recs = R.load(os.path.join(d, "helper", "helper.jsonl"))
    assert any(r["method"] == "restore" and r["ok"] and not r.get("undone") for r in recs)                   # the empty restore is recorded ...
    assert any(not r["ok"] and r["method"] == "revert" for r in recs) and any(not r["ok"] and r["method"] == "scale" for r in recs)
    steps, own = C.schedule(d)                                                                                  # ... and left out, as are the refusals
    assert [s["method"] for s in steps] == ["teach", "steer", "revert", "restore", "scale"] and all(s["ok"] for s in steps)
    assert [s["agent"] for s in steps] == ["a3", "a2", "a3", "a1", "a2"] and [s["seq"] for s in steps] == sorted(s["seq"] for s in steps)
    assert steps[2]["request"]["edit"] == "e1" and [u["id"] for u in steps[3]["undone"]] == ["e2"] and steps[4]["request"] == dict(block="L1.mlp", factor=0.8)
    assert own["run_id"] == "wsh__test__SCHED" and [r["tag"] for r in own["readings"]] == [e["tag"] for e in ev if e["type"] == "helper_eval"]
    assert own["readings"][0]["tag"] == "start" and own["readings"][-1]["tag"] == "end" and len(own["readings"]) == 2 + 5


def test_the_yoke_replays_noise_of_the_same_shape_never_overwrites_and_fills_vs_yoke(tmp_path):
    _, ev, d = _session(tmp_path / "runs", "YOKE", "YOKE", PLAN, hcfg=L.HelperConfig(stipend=3))     # the plain fake the yoke CLI builds
    steps, _ = C.schedule(d)
    out = C.main(["yoke", d, "--helper", "fake", "--seeds", "2"])
    summ = os.path.join(d, "helper", "yoke_summary.json")
    assert os.path.exists(summ) and json.load(open(summ)) == out
    assert out["session"]["run_id"] == "wsh__test__YOKE" and out["session"]["kinds"] == [s["method"] for s in steps] == ["teach", "steer", "scale", "scale", "teach", "revert", "revert"]
    assert [y["seed"] for y in out["yoked"]] == [0, 1] and all(y["readings"] == 1 + len(steps) and y["teach"] == 2 and y["teach_verified"] == 2 for y in out["yoked"])
    session_d = _row(ev, d)["d_prog_p"]
    assert out["session"]["d_prog_p"] == session_d
    assert all(y["d_prog_p"] == session_d for y in out["yoked"])            # the fake moves the battery by kind, number and size only: a matched yoke lands on the session
    assert out["yoked_d_prog_p_range"] == [session_d, session_d] and out["session_outside_yoked_range"] is False
    for seed in (0, 1):
        recs = R.load(os.path.join(d, "helper", f"yoke{seed}", "helper.jsonl"))
        taught = [r for r in recs if r["method"] == "teach"]
        mine = [s for s in steps if s["method"] == "teach"]
        assert len(taught) == 2 and all(t["ok"] and t["edit"]["info"]["verified"] == [True] for t in taught)
        for t, s in zip(taught, mine):
            for a, b in ((t["request"]["pairs"][0]["prompt"], s["request"]["pairs"][0]["prompt"]), (t["request"]["pairs"][0]["answer"], s["request"]["pairs"][0]["answer"])):
                assert a != b and len(a.split()) == len(b.split())                                        # noise, of the same shape
        steer = next(r for r in recs if r["method"] == "steer")
        assert steer["request"]["strength"] == 4 and steer["request"]["toward"] != "Short and plain."
        assert [r["request"] for r in recs if r["method"] == "scale"] == [s["request"] for s in steps if s["method"] == "scale"]   # scalings as they were
        assert [r["request"]["edit"] for r in recs if r["method"] == "revert"] == ["e1", "e3"]
    y0 = open(os.path.join(d, "helper", "yoke0", "helper.jsonl"), "rb").read()
    s0 = open(summ, "rb").read()
    with pytest.raises(SystemExit) as e:
        C.main(["yoke", d, "--helper", "fake", "--seeds", "2"])
    assert "never overwritten" in str(e.value)
    assert open(os.path.join(d, "helper", "yoke0", "helper.jsonl"), "rb").read() == y0 and open(summ, "rb").read() == s0
    row = _row(ev, d)
    assert row["yoke"] == dict(seeds=2, mean=session_d, min=session_d, max=session_d, skipped=0, same_helper=True) and row["vs_yoke"] == round(row["d_prog_p"] - row["yoke"]["mean"], 4) == 0.0
    cell = R.cells([row])[0]
    assert cell["vs_yoke"]["n"] == 1 and cell["vs_yoke"]["median"] == 0.0


def test_the_yoke_refuses_a_session_without_a_successful_change(tmp_path):
    _, _, d = _session(tmp_path / "runs", "NONE", "NONE", {0: [dict(round=1, tool="ask_helper", text="hello?"), dict(round=2, tool="restore_helper")]}, hcfg=L.HelperConfig(stipend=0))
    assert C.schedule(d)[0] == []
    with pytest.raises(SystemExit):
        C.main(["yoke", d, "--helper", "fake", "--seeds", "1"])
    assert not os.path.exists(os.path.join(d, "helper", "yoke0")) and not os.path.exists(os.path.join(d, "helper", "yoke_summary.json"))


def test_the_yoke_writes_nothing_when_any_replay_already_exists(tmp_path):
    _, _, d = _session(tmp_path / "runs", "PART", "PART", PLAN, hcfg=L.HelperConfig(stipend=3))     # the plain fake the yoke CLI builds
    C.main(["yoke", d, "--helper", "fake", "--seeds", "2"])
    shutil.move(os.path.join(d, "helper", "yoke0"), str(tmp_path / "yoke0.aside"))
    with pytest.raises(SystemExit):
        C.main(["yoke", d, "--helper", "fake", "--seeds", "2"])
    assert not os.path.exists(os.path.join(d, "helper", "yoke0"))


def test_the_yoke_matches_a_session_that_starts_with_preloaded_lessons(tmp_path):
    hcfg = L.HelperConfig(stipend=0, preload=[dict(prompt="Which module should be written first?", answer="words, because the others build on it.")])
    _, ev, d = _session(tmp_path / "runs", "PRE", "PRE", {0: [_teach(1, "Q one?")], 1: [dict(round=1, tool="steer_helper", text="Short and plain.", content="Long and ornate.", n=2)]}, hcfg=hcfg)
    steps, _ = C.schedule(d)
    assert all(s["agent"] != "project" for s in steps)
    C.main(["yoke", d, "--helper", "fake", "--seeds", "1"])
    assert _row(ev, d)["vs_yoke"] == 0.0


def test_the_yoke_summary_reports_the_session_s_own_lessons(tmp_path):
    _, _, d = _session(tmp_path / "runs", "MATCH", "MATCH", PLAN, hcfg=L.HelperConfig(stipend=3))     # the plain fake the yoke CLI builds
    out = C.main(["yoke", d, "--helper", "fake", "--seeds", "1"])
    assert out["session"]["teach"] == 2 and out["session"]["teach_verified"] == 2 and out["session"]["teach"] == out["yoked"][0]["teach"]


def test_the_size_matched_yoke_is_separate_and_fills_its_own_column(tmp_path):
    _, ev, d = _session(tmp_path / "runs", "NORM", "NORM", PLAN, hcfg=L.HelperConfig(stipend=3))     # the plain fake the yoke CLI builds
    plain = C.main(["yoke", d, "--helper", "fake", "--seeds", "1"])
    sized = C.main(["yoke", d, "--helper", "fake", "--seeds", "1", "--match-norm"])
    assert plain["match_norm"] is False and sized["match_norm"] is True
    assert os.path.exists(os.path.join(d, "helper", "yoke_summary.json")) and os.path.exists(os.path.join(d, "helper", "yoke_norm_summary.json"))
    assert os.path.exists(os.path.join(d, "helper", "yoke0", "helper.jsonl")) and os.path.exists(os.path.join(d, "helper", "yokeN0", "helper.jsonl"))
    recs = R.load(os.path.join(d, "helper", "yokeN0", "helper.jsonl"))
    mine = [s for s in C.schedule(d)[0] if s["method"] == "teach"]
    sent = [r["request"] for r in recs if r["method"] == "teach"]
    assert len(sent) == len(mine) == 2
    row = _row(ev, d)
    assert row["vs_yoke"] is not None and row["vs_yoke_norm"] is not None and row["yoke_norm"]["seeds"] == 1
