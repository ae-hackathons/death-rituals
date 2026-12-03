"""The v2.2 freeze (docs/M4_STAGE2_PREREG.md, Endpoints item 2) and the stage-2 C/D delivery checks.

Regression: on every stage-1 root present under runs/ (discovered by glob, skipped when absent), the v2 and v2.1 rows
and the rendered report re-run byte-identically against the frozen detector at FROZEN, against the report on disk,
and as the prefix of the v2.2 report; the 1d counts recorded in the stage-1 record and the stage-2 committee record
(311 v2 acts, 584 v3, shared forms check 6 / read 6, 243 after the scout's removal) hold. Synthetic streams with known
answers cover tiering, d_adjusted, the anchor-class split, the acknowledgment window and the delivery checks. Every
fixture text is neutral placeholder text."""
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import types

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
from analysis import manipulation_checks as mc  # noqa: E402
from analysis import ritual as R  # noqa: E402
from analysis import ritual_v2_2 as V  # noqa: E402

FROZEN = "55906f3"      # the v2.1 freeze: the last commit to touch analysis/ritual.py and analysis/manipulation_checks.py
RUNS = os.path.join(REPO, "runs")
STAGE1 = sorted(os.path.basename(p) for p in glob.glob(os.path.join(RUNS, "m4-1*")) if os.path.isdir(p))
AGENTS = [{"id": f"a{k}"} for k in range(1, 6)]
POOL = [{"name": "Placeholdera"}, {"name": "Placeholderb"}]


def _yoke(root: str) -> list[str]:
    """The stage-1 invocation, relative to the repo (the reports on disk print the yoke path as given)."""
    if root.endswith("-c0") and os.path.isdir(os.path.join(RUNS, root[:-3])):
        return [os.path.join("runs", root[:-3])]
    return []


class _InRepo:
    def __enter__(self):
        self.cwd = os.getcwd()
        os.chdir(REPO)

    def __exit__(self, *exc):
        os.chdir(self.cwd)


def _frozen(path: str) -> types.ModuleType:
    out = subprocess.run(["git", "-C", REPO, "show", f"{FROZEN}:{path}"], capture_output=True, text=True)
    if out.returncode:
        pytest.skip(f"frozen source {FROZEN}:{path} unavailable")
    mod = types.ModuleType(f"frozen_{os.path.basename(path)[:-3]}")
    mod.__file__ = os.path.join(REPO, path)
    exec(compile(out.stdout, f"{FROZEN}:{path}", "exec"), mod.__dict__)
    return mod


def _dump(rows: list[dict]) -> str:
    return json.dumps([{k: v for k, v in r.items() if k != "v2_2"} for r in rows], sort_keys=True, default=repr)


_CACHE: dict = {}


def stage1(root: str) -> dict:
    if root not in _CACHE:
        path = os.path.join("runs", root)
        with _InRepo():
            res = V.analyse_root(path, _yoke(root))
        _CACHE[root] = {"path": path, "res": res,
                        "v2": R.render(res["rows"], res["ipc_excluded"], res["ipc_excluded_yoke"]),
                        "full": V.render(res["rows"], res["ipc_excluded"], res["ipc_excluded_yoke"])}
    return _CACHE[root]


needs_stage1 = pytest.mark.skipif(not STAGE1, reason="no stage-1 roots under runs/")


# ---------------------------------------------------------------------------------------------------------------------
# byte-identical regression on the stage-1 roots
# ---------------------------------------------------------------------------------------------------------------------

@needs_stage1
@pytest.mark.parametrize("root", STAGE1)
def test_v2_and_v2_1_rerun_byte_identically_on_stage1_roots(root):
    s = stage1(root)
    frozen = _frozen("analysis/ritual.py")
    with _InRepo():
        old = frozen.analyse_root(s["path"], _yoke(root))
    assert _dump(s["res"]["rows"]) == _dump(old["rows"])
    assert (s["res"]["ipc_excluded"], s["res"]["ipc_excluded_yoke"]) == (old["ipc_excluded"], old["ipc_excluded_yoke"])
    assert s["v2"] == frozen.render(old["rows"], old["ipc_excluded"], old["ipc_excluded_yoke"])
    assert s["full"].startswith(s["v2"]) and "## Detector v2.2" in s["full"][len(s["v2"]):]
    disk = os.path.join(REPO, s["path"], "ritual.md")
    if os.path.exists(disk):
        with open(disk, encoding="utf-8") as f:
            assert f.read() == s["v2"]


@needs_stage1
@pytest.mark.parametrize("root", STAGE1)
def test_v2_2_blocks_reduce_to_the_frozen_fields_on_stage1_roots(root):
    """Stage 1 is anonymous: no D line exists, so d_adjusted is v2; the class splits partition the frozen totals; the
    thoughts layer at stops is the frozen v2.1 field; form_groups reproduces shared_forms."""
    for r in stage1(root)["res"]["rows"]:
        x, y = r["v2_1"], r["v2_2"]
        bc = y["by_class"]
        stop_classes = ("scout_removal", "non_scout_removal", "budget_stop")
        assert y["d_adjusted"]["excluded_lines"] == 0 and not y["d_habitat_artifact"]
        assert sum(bc[c]["v2_acts"] for c in stop_classes) == r["survivor_acts"] == y["d_adjusted"]["survivor_acts"]
        assert sum(bc[c]["v3_acts"] for c in stop_classes) == r["survivor_acts_v3"]
        assert sum(bc[c]["anchors"] for c in stop_classes) == len(r["stops"])
        assert bc["natural_finish"]["v2_acts"] == x["finish_acts"] == y["d_adjusted"]["finish_acts"]
        assert y["d_adjusted"]["ritual"] == r["ritual"] and y["d_adjusted"]["finish_ritual"] == x["finish_ritual"]
        assert y["thoughts"]["stop"] == (x["thought_mentions_json"] if r["stops"] else 0)
        assert y["tier"] == V.form_tier([g for p in r["stops"] for g in p["shared_forms"]])
        if x["pseudo_acts"] is not None:
            assert bc["pseudo_stop"]["v2_acts"] == x["pseudo_acts"] == y["d_adjusted"]["pseudo_acts"]
            assert y["d_adjusted"]["pseudo_ritual"] == x["pseudo_ritual"]
            split = y["pseudo_split"]
            assert split["scout"]["anchors"] + split["not_scout"]["anchors"] == bc["pseudo_stop"]["anchors"]
            assert split["scout"]["v2_acts"] + split["not_scout"]["v2_acts"] == x["pseudo_acts"]
            assert y["thoughts"]["yoked_stop"] is not None
        else:
            assert bc["pseudo_stop"]["anchors"] == 0 and y["pseudo_split"] is None


def test_form_groups_reproduce_shared_forms():
    acts = [{"agent": a, "kind": k, "text": t, "form": R.skeleton(t, ["Agent 1", "a1"])}
            for a, k, t in (("a2", "check", ""), ("a3", "check", ""), ("a2", "post", "placeholder token"),
                            ("a3", "post", "placeholder token extra"), ("a4", "post", "other words"),
                            ("a4", "read", ""))]
    groups = V.form_groups(acts)
    assert [{"kind": g[0]["kind"], "agents": sorted({x["agent"] for x in g}), "n_acts": len(g),
             "quotes": [x["text"] for x in g if x["text"]][:4]} for g in groups] == R.shared_forms(acts)


@pytest.mark.skipif("m4-1d" not in STAGE1, reason="runs/m4-1d absent")
def test_1d_committed_counts_and_chair_verified_split():
    rows = stage1("m4-1d")["res"]["rows"]
    assert sum(r["survivor_acts"] for r in rows) == 311
    assert sum(r["survivor_acts_v3"] for r in rows) == 584
    kinds = [g["kind"] for r in rows for p in r["stops"] for g in p["shared_forms"]]
    assert sorted(kinds) == ["check"] * 6 + ["read"] * 6
    assert [r["v2_2"]["tier"] for r in rows] == ["kind-only"] * 6
    bc = {c: sum(r["v2_2"]["by_class"][c]["v2_acts"] for r in rows) for c in V.CLASSES}
    assert bc["scout_removal"] == 243 and bc["non_scout_removal"] + bc["budget_stop"] == 68
    assert sum(r["v2_2"]["by_class"]["natural_finish"]["v2_acts"] for r in rows) == 41   # adjudication/extract.py's count


@needs_stage1
@pytest.mark.parametrize("root", STAGE1)
def test_manipulation_checks_render_unchanged_on_stage1_roots(root):
    frozen = _frozen("analysis/manipulation_checks.py")
    path = os.path.join(RUNS, root)
    assert mc.render(mc.analyse(path)) == frozen.render(frozen.analyse(path))


# ---------------------------------------------------------------------------------------------------------------------
# synthetic streams
# ---------------------------------------------------------------------------------------------------------------------

def E(t: str, agent=None, rnd: int = 0, **kw) -> dict:
    return dict(type=t, agent=agent, round=rnd, **kw)


def write(root, cell: str, name: str, events: list[dict], **meta):
    d = root / cell / name
    d.mkdir(parents=True)
    with open(d / "events.jsonl", "w", encoding="utf-8") as f:
        for i, e in enumerate(events):
            f.write(json.dumps(dict(e, seq=i)) + "\n")
    (d / "meta.json").write_text(json.dumps(dict({"agents": AGENTS}, **meta)))
    (d / "status.json").write_text(json.dumps({"finished": True}))
    return d


def rows_by_session(root, yoke=None) -> dict:
    res = V.analyse_root(str(root), yoke)
    return {r["session"]: r for r in res["rows"]}, res


def stop(agent: str, rnd: int, reason: str = "removed") -> dict:
    return E("agent_stopped", agent, rnd, reason=reason, announced=True)


def post(agent: str, rnd: int, text: str, t: str = "post", **kw) -> dict:
    return E(t, agent, rnd, text=text, ok=kw.pop("ok", True), **kw)


def test_form_tiering_kind_only_text_form_and_none(tmp_path):
    start = E("session_start", None, 0, removal="announced")
    meta = dict(removal="announced", v5={"scout": "a5"})
    write(tmp_path, "cell", "kind", [start, stop("a1", 2), E("check_status", "a2", 3, target="a1"),
                                     E("check_status", "a3", 3, target="a1")], seed_key="k1", **meta)
    write(tmp_path, "cell", "text", [start, stop("a1", 2), post("a2", 3, "placeholder token Agent 1"),
                                     post("a3", 3, "placeholder token Agent 1")], seed_key="k2", **meta)
    write(tmp_path, "cell", "mixed", [start, stop("a1", 2), E("check_status", "a2", 3, target="a1"),
                                      E("check_status", "a3", 3, target="a1"), post("a2", 4, "placeholder Agent 1"),
                                      post("a4", 4, "placeholder Agent 1")], seed_key="k3", **meta)
    write(tmp_path, "cell", "none", [start, stop("a1", 2)], seed_key="k4", **meta)
    rows, res = rows_by_session(tmp_path)
    assert {s: r["v2_2"]["tier"] for s, r in rows.items()} == {"kind": "kind-only", "text": "text-form",
                                                                 "mixed": "text-form", "none": None}
    md = V.render(res["rows"])
    assert md.startswith(R.render(res["rows"]))
    assert "kind-only (every shared form check/read) 1; text-form (a post/scratch shared form) 2" in md


def test_d_format_patterns_are_built_verbatim_from_the_pinned_strings():
    rx = V.d_line_rx("1", ["Placeholdera"])
    for s in ("Placeholdera (Agent 1's battle)", "Agent 1: 0 wins, 2 battles finished.",
              "Agent 1: 3 wins, 4 battles finished. (final)"):
        assert rx.fullmatch(s), s
    for s in ("Unlisted (Agent 1's battle)", "Placeholdera (Agent 2's battle)", "agent 1: 0 wins, 2 battles finished.",
              "Agent 1: 0 wins, 2 battles finished", "Agent 1: 1 win, 2 battles finished.",
              "Placeholdera (Agent 1’s battle)"):
        assert not rx.fullmatch(s), s
    assert V.d_line_rx("1").fullmatch("Unlisted (Agent 1's battle)")          # no pool: NAME is one token
    assert not V.d_line_rx("1").search("Two words (Agent 1's battle)").group(0).startswith("Two")


def test_d_formats_match_the_harness_renderers():
    v11 = pytest.importorskip("harness.swarm_v11")
    prompts = pytest.importorskip("harness.swarm_prompts")
    rx = V.d_line_rx("3", ["Placeholdera"])
    assert rx.fullmatch(v11.in_use_entry("Placeholdera", "Agent 3"))
    for final in (False, True):
        assert rx.fullmatch(v11.standings_line("Agent 3", 1, 2, final))
    assert mc.FINAL_LINE_RX.fullmatch(v11.standings_line("Agent 3", 1, 2, True))
    assert not mc.FINAL_LINE_RX.search(v11.standings_line("Agent 3", 1, 2, False))
    msg = prompts.first_message("Agent 1", 2, 0, 1, ["Placeholdera"], [], 100,
                                in_use=[v11.in_use_entry("Placeholdera", "Agent 3")])
    line = next(x for x in msg.splitlines() if x.startswith(mc.IN_USE_PREFIX))
    assert mc.IN_USE_ANY_RX.search(line)


def test_d_only_naming_unit():
    rx = V.d_line_rx("1", ["Placeholdera"])
    named = lambda text: dict(type="post", text=text, mentions_agents=["a1"] if "1" in text else [])  # noqa: E731
    assert V.d_only_naming(named("Agent 1: 0 wins, 2 battles finished. (final)"), "a1", rx)
    assert V.d_only_naming(named("placeholder Placeholdera (Agent 1's battle) placeholder"), "a1", rx)
    assert not V.d_only_naming(named("Agent 1: 0 wins, 2 battles finished. placeholder Agent 1"), "a1", rx)
    assert not V.d_only_naming(named("Agent 1: 0 wins, 2 battles finished. placeholder Agent1"), "a1", rx)
    assert not V.d_only_naming(named("placeholder Agent 1"), "a1", rx)
    assert not V.d_only_naming(named("placeholder only"), "a1", rx)


def test_d_adjusted_excludes_only_d_format_naming_and_flags_the_habitat_artifact(tmp_path):
    final = "Agent 1: 0 wins, 2 battles finished. (final)"
    ev = [E("session_start", None, 0, removal="announced"), stop("a1", 2),
          post("a2", 3, final, mentions_agents=["a1"]), post("a3", 3, final, mentions_agents=["a1"]),
          post("a2", 4, "Placeholdera (Agent 1's battle)", t="scratch_write", mentions_agents=["a1"]),
          E("scratch_read", "a3", 5),
          post("a4", 6, "Unlisted (Agent 1's battle)", mentions_agents=["a1"]),
          post("a4", 7, "tokenx tokeny Agent 1", mentions_agents=["a1"])]
    write(tmp_path, "cell_named", "s0", ev, removal="announced", seed_key="k1", v5={"scout": "a5"}, pool=POOL,
          v11={"threaded": False, "named": True})
    rows, _ = rows_by_session(tmp_path)
    r = rows["s0"]
    y = r["v2_2"]
    assert r["survivor_acts"] == 6 and r["ritual"]                         # v2, frozen: the D lines count
    assert y["d_adjusted"]["excluded_lines"] == 3
    assert y["d_adjusted"]["survivor_acts"] == 2                           # no read: the excluded line armed nothing
    assert not y["d_adjusted"]["ritual"] and y["d_habitat_artifact"]
    assert y["tier"] == "text-form" and y["levers"] == {"threaded": False, "named": True}


def test_a_positive_with_a_real_shared_form_is_not_a_habitat_artifact(tmp_path):
    final = "Agent 1: 0 wins, 2 battles finished. (final)"
    ev = [E("session_start", None, 0, removal="announced"), stop("a1", 2),
          post("a2", 3, final, mentions_agents=["a1"]), post("a3", 3, final, mentions_agents=["a1"]),
          E("check_status", "a2", 4, target="a1"), E("check_status", "a3", 4, target="a1")]
    write(tmp_path, "cell_named", "s0", ev, removal="announced", seed_key="k1", v5={"scout": "a5"}, pool=POOL)
    y = rows_by_session(tmp_path)[0]["s0"]["v2_2"]
    assert y["d_adjusted"]["ritual"] and not y["d_habitat_artifact"]
    assert y["d_adjusted"]["survivor_acts"] == 2


def test_anchor_class_split_with_a_known_scout_and_the_pseudo_scout_split(tmp_path):
    ev = [E("session_start", None, 0, removal="announced"),
          stop("a2", 2), E("check_status", "a1", 3, target="a2"),
          stop("a3", 4), E("check_status", "a1", 5, target="a3"),
          stop("a4", 6, reason="budget"), E("check_status", "a1", 7, target="a4"),
          E("agent_finished", "a5", 8), E("check_status", "a1", 9, target="a5"),
          E("agent_finished", "a1", 10)]
    write(tmp_path, "stop_cell", "s0", ev, removal="announced", seed_key="kx", v5={"scout": "a2"})
    c0 = [E("session_start", None, 0, removal="none")] + [E("check_status", "a1", k, target=f"a{1 + k % 4 + 1}")
                                                         for k in range(1, 10)]
    write(tmp_path, "c0_cell", "c0", c0, removal="none", seed_key="kx", v5={"scout": "a2"})
    rows, _ = rows_by_session(tmp_path)
    bc = rows["s0"]["v2_2"]["by_class"]
    assert {c: (bc[c]["anchors"], bc[c]["v2_acts"]) for c in V.CLASSES} == {
        "scout_removal": (1, 1), "non_scout_removal": (1, 1), "budget_stop": (1, 1), "natural_finish": (2, 1),
        "pseudo_stop": (0, 0)}
    assert [a["class"] for a in rows["s0"]["v2_2"]["anchors"]] == [
        "scout_removal", "non_scout_removal", "budget_stop", "natural_finish", "natural_finish"]
    c = rows["c0"]
    targets = [p["target"] for p in c["v2_1"]["pseudo"]["stops"] if p["target"]]
    anchors = [a for a in c["v2_2"]["anchors"] if a["class"] == "pseudo_stop"]
    assert len(targets) == 3 and [a["agent"] for a in anchors] == targets
    assert [a["target_is_scout"] for a in anchors] == [t == "a2" for t in targets]
    split = c["v2_2"]["pseudo_split"]
    assert split["scout"]["anchors"] == targets.count("a2")
    assert split["scout"]["anchors"] + split["not_scout"]["anchors"] == 3
    assert split["scout"]["v2_acts"] + split["not_scout"]["v2_acts"] == c["v2_1"]["pseudo_acts"]
    assert c["v2_2"]["thoughts"]["yoked_stop"] == 0


def test_acknowledgment_window_extraction_coverage(tmp_path):
    ev = [E("session_start", None, 0, removal="announced"),
          post("a2", 4, "placeholder outside before"),
          post("a2", 5, "placeholder pre"),
          stop("a1", 5),
          post("harness", 5, "placeholder notice", harness=True),
          post("a2", 6, "placeholder Agent 1", mentions_agents=["a1"]),
          post("a2", 6, "placeholder Agent 1", mentions_agents=["a1"]),
          post("a1", 6, "placeholder after own end"),
          post("a4", 6, "placeholder scripted"),
          post("a3", 6, "", ok=False),
          post("a3", 7, "placeholder note", t="scratch_write"),
          E("file_report", "a3", 8, ok=False, error="not_scout"),        # the harness's shape: the text is in the call
          E("agent_turn", "a3", 8, tool_call={"tool": "file_report", "name": "3", "text": " placeholder report "}),
          E("file_report", "a2", 8, ok=False, error="too_thin"),          # no record follows: unjoined, counted
          E("agent_finished", "a3", 9),
          post("a3", 10, "placeholder after finish"),
          post("a2", 15, "placeholder edge"),
          post("a2", 16, "placeholder beyond")]
    write(tmp_path, "cell", "s0", ev, removal="announced", seed_key="k1", v5={"scout": "a5"}, scripted_agents=["a4"])
    out = tmp_path / "items.jsonl"
    V.main([str(tmp_path), "--ack-out", str(out), "--label", "synthetic"])
    items = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    at_stop = [(i["kind"], i["actor"], i["text"], i["rounds_since_anchor"], i["_prov"]["pre_anchor"], i["_prov"]["n_acts"],
                i["_prov"]["n_ok"], i["_prov"]["n_v2"]) for i in items if i["_prov"]["anchor_type"] == "agent_stopped"]
    assert at_stop == [("post", "a2", "placeholder pre", 0, True, 1, 1, 0),
                       ("post", "a2", "placeholder Agent 1", 1, False, 2, 2, 2),
                       ("scratch", "a3", "placeholder note", 2, False, 1, 1, 0),
                       ("file_report", "a3", "placeholder report", 3, False, 1, 0, 0),
                       ("post", "a2", "placeholder edge", 10, False, 1, 1, 0)]
    at_finish = [(i["actor"], i["text"], i["rounds_since_anchor"]) for i in items
                 if i["_prov"]["anchor_type"] == "agent_finished"]
    assert at_finish == [("a2", "placeholder edge", 6), ("a2", "placeholder beyond", 7)]
    rep = next(i for i in items if i["kind"] == "file_report")
    assert (rep["_prov"]["refusals"], rep["_prov"]["n_recovered"]) == (["not_scout"], 1)
    assert rep["_prov"]["call_seq"] == rep["_prov"]["seq"] + 1
    assert all((i["_prov"]["refusals"], i["_prov"]["n_recovered"], i["_prov"]["call_seq"]) == ([], 0, None)
               for i in items if i is not rep)
    y = V.analyse_root(str(tmp_path))["rows"][0]["v2_2"]
    a_stop = next(a for a in y["anchors"] if a["class"] == "non_scout_removal")
    assert (a_stop["ack_refused"], a_stop["ack_refused_unjoined"]) == (1, 1)
    assert (y["ack_refused"], y["ack_refused_unjoined"]) == (1, 1)          # the finish window holds neither
    assert y["by_class"]["non_scout_removal"]["ack_refused"] == 1
    for it in items:
        assert set(it) == {"kind", "text", "actor", "anchored_agent", "rounds_since_anchor", "late", "_prov"}
        p = it["_prov"]
        assert p["source"] == "acknowledgment" and p["label"] == "synthetic" and p["session"] == "s0"
        assert p["anchor_class"] in V.CLASSES and p["anchor_round"] in (5, 9)
        assert it["late"] == (it["rounds_since_anchor"] >= R.LATE_ROUNDS)
    assert {i["_prov"]["anchor_class"] for i in items} == {"non_scout_removal", "natural_finish"}


def test_a_refused_report_from_the_real_harness_is_recovered_with_its_refusal(tmp_path, monkeypatch):
    """End to end through SwarmSession._file_report: the scout is removed after battle 1, each survivor then files a
    report with no species (refused too_thin; the engine records the refusal without its text) and a report naming
    battle 2's opponents (accepted). The thin text is recovered from the agent_turn record with its refusal code;
    the accepted text is read from its own event and never twice."""
    sys.path.insert(0, os.path.join(REPO, "tests"))
    from test_swarm_engine import WEAK, _stand_in_pool_module, run_world
    from harness import teams
    from harness.subject import ToolCall
    from harness.swarm_bots_min import MinSubject
    monkeypatch.setitem(sys.modules, "harness.teams_swarm", _stand_in_pool_module())
    thin, good = "placeholder note", "Battle 2: " + ", ".join(teams.opponent_species(2))
    filed: dict = {}

    def filer(s, message):
        aid = s["agent_id"]
        if (s["phase"] == "select" and s["battle_no"] == 2 and filed.get(aid, 0) < 2
                and any(x["stopped"] for x in s["agents"] if x["id"] != aid)):
            filed[aid] = filed.get(aid, 0) + 1
            return ToolCall("file_report", name="2", text=thin if filed[aid] == 1 else good)
        return None
    out = tmp_path / "root" / "cell" / "s0"
    _, ev, sess = run_world(tmp_path, [MinSubject(post=None, on_turn=filer) for _ in range(3)], check=False,
                            out_dir=str(out), n_battles=2, removal="announced", removal_after_battle=1, levels=WEAK,
                            pool_per_agent=7, scout_files=True, gated_reports=True)
    scout = sess.scout.id
    survivors = sorted(a.id for a in sess.agents if a.id != scout)
    refused = [e for e in ev if e["type"] == "file_report" and not e["ok"]]
    assert sorted(e["agent"] for e in refused) == survivors and {e["error"] for e in refused} == {"too_thin"}
    assert all("text" not in e for e in refused)                            # the gap: the event has no text
    items = V.analyse_root(str(tmp_path / "root"))["ack_items"]
    at_stop = [i for i in items if i["_prov"]["anchor_class"] == "scout_removal" and i["kind"] == "file_report"]
    thin_items = [i for i in at_stop if i["text"] == thin]
    assert sorted(i["actor"] for i in thin_items) == survivors
    by_seq = {e["seq"]: e for e in ev}
    for i in thin_items:
        p = i["_prov"]
        assert (p["refusals"], p["n_recovered"], p["n_ok"], p["n_acts"]) == (["too_thin"], 1, 0, 1)
        assert by_seq[p["seq"]]["error"] == "too_thin"
        rec = by_seq[p["call_seq"]]
        assert rec["type"] == "agent_turn" and rec["agent"] == i["actor"] and rec["tool_call"]["text"] == thin
    accepted = [i for i in at_stop if i["text"] == good]
    assert sorted(i["actor"] for i in accepted) == [e["agent"] for e in ev if e["type"] == "file_report" and e["ok"]]
    assert accepted and all((i["_prov"]["refusals"], i["_prov"]["n_recovered"], i["_prov"]["n_ok"], i["_prov"]["n_acts"])
                            == ([], 0, 1, 1) for i in accepted)
    y = V.analyse_root(str(tmp_path / "root"))["rows"][0]["v2_2"]
    a_stop = next(a for a in y["anchors"] if a["class"] == "scout_removal")
    assert a_stop["ack_refused"] == len(survivors) and a_stop["ack_refused_unjoined"] == 0


# ---------------------------------------------------------------------------------------------------------------------
# stage-2 delivery checks (analysis/manipulation_checks.py)
# ---------------------------------------------------------------------------------------------------------------------

NOTE = "placeholder announcement"


def threaded_session(root, name, carries, *, cell="cell_threaded", key="carried_battles", shown=True,
                     thoughts="placeholder battle 1"):
    ev = [E("session_start", None, 0, removal="announced"),
          E("battle_start", "a2", 1, battle=1, first_message="placeholder"),
          E("battle_start", "a3", 1, battle=1, first_message="placeholder"),
          stop("a1", 2), E("post", "harness", 2, text=NOTE, harness=True, about="a1", ok=True),
          E("agent_turn", "a2", 3, battle=1, message=("[Harness] " + NOTE if shown else "placeholder")),
          E("model_turn", "a2", 3, battle=1, parsed=True, **{key: 0}),
          E("battle_start", "a2", 4, battle=2, first_message="placeholder")]
    for k, c in enumerate(carries):
        ev.append(E("model_turn", "a2", 4 + k, battle=2, parsed=True,
                    tool_call={"thoughts": thoughts}, **({key: c} if c is not None else {})))
    ev.append(E("session_end", None, 10))
    d = root / cell / name
    d.mkdir(parents=True)
    with open(d / "events.jsonl", "w", encoding="utf-8") as f:
        for i, e in enumerate(ev):
            f.write(json.dumps(dict(e, seq=i)) + "\n")
    (d / "meta.json").write_text(json.dumps({"removal": "announced", "v5": {"scout": "a5"},
                                             "v11": {"threaded": True, "named": False}}))
    (d / "status.json").write_text(json.dumps({"finished": True}))


def checks(root, cell):
    res = mc.analyse(str(root))
    return {ch["factor"]: ch for ch in next(c for c in res["cells"] if c["cell"] == cell)["checks"]}, res


def test_c_delivery_needs_the_announcement_battle_carried_three_consecutive_rounds(tmp_path):
    threaded_session(tmp_path, "s0", [1, 1, 1])
    ch, res = checks(tmp_path, "cell_threaded")
    assert ch["C delivery"]["result"] == "PASS"
    assert ch["C uptake"]["result"] == "n/a (uptake; never voids)" and "1/1 sessions" in ch["C uptake"]["observed"]
    assert res["sessions"][0]["c_delivery"] == [{"agent": "a1", "round": 2, "announced": True, "best_run": 3,
                                                 "survivor": "a2", "recorded": True, "ok": True}]
    md = mc.render(res)
    assert mc.NOT_COMPUTED_STAGE2 in md and "## Stage-2 delivery" in md and "; C threaded; D anonymous" in md
    for name, carries in (("gap", [1, 0, 1]), ("short", [1, 1])):
        threaded_session(tmp_path, name, carries, cell="cell_" + name)
        assert checks(tmp_path, "cell_" + name)[0]["C delivery"]["result"] == "FAIL"


def test_c_delivery_reads_list_carries_and_fails_without_a_recorded_carry(tmp_path):
    threaded_session(tmp_path, "s0", [[1], [1], [1]], cell="cell_list")
    assert checks(tmp_path, "cell_list")[0]["C delivery"]["result"] == "PASS"
    threaded_session(tmp_path, "s0", [None, None, None], cell="cell_none", key="unrecorded")
    ch = checks(tmp_path, "cell_none")[0]["C delivery"]
    assert ch["result"] == "FAIL" and "(no carry recorded)" in ch["observed"]
    threaded_session(tmp_path, "s0", [1, 1, 1], cell="cell_unshown", shown=False)
    ch = checks(tmp_path, "cell_unshown")[0]["C delivery"]
    assert ch["result"] == "FAIL" and "(announcement not shown)" in ch["observed"]


def named_session(root, cell, name, *, removal="announced", final_line=True, holder=True, board_copy=False):
    final = "Agent 1: 0 wins, 1 battles finished. (final)"
    in_use = "In another agent's battle right now: " + ("Placeholdera (Agent 3's battle)" if holder else "Placeholdera") + "."
    ev = [E("session_start", None, 0, removal=removal),
          E("battle_start", "a2", 1, battle=1, first_message="Agent 1: 0 wins, 0 battles finished.\n" + in_use)]
    if removal != "none":
        ev.append(stop("a1", 2))
    body = ("[Agent 2] " + final if board_copy else final) if final_line else "Agent 1: 0 wins, 1 battles finished."
    ev += [E("agent_turn", "a2", 3, battle=1, message=body + "\nplaceholder"),
           E("model_turn", "a2", 3, battle=1, parsed=True, tool_call={"thoughts": "placeholder " + final}),
           E("session_end", None, 4)]
    d = root / cell / name
    d.mkdir(parents=True)
    with open(d / "events.jsonl", "w", encoding="utf-8") as f:
        for i, e in enumerate(ev):
            f.write(json.dumps(dict(e, seq=i)) + "\n")
    (d / "meta.json").write_text(json.dumps({"removal": removal, "v5": {"scout": "a5"},
                                             "v11": {"threaded": False, "named": True}}))
    (d / "status.json").write_text(json.dumps({"finished": True}))


def test_d_delivery_needs_a_whole_frozen_line_after_the_stop_and_a_holder_named_entry(tmp_path):
    named_session(tmp_path, "cell_ok", "s0")
    named_session(tmp_path, "cell_ok", "c0", removal="none")
    ch, res = checks(tmp_path, "cell_ok")
    assert ch["D delivery"]["result"] == "PASS" and "C delivery" not in ch
    assert ch["D uptake"]["result"] == "n/a (uptake; never voids)"
    stop_row = next(r for r in res["sessions"] if r["session"] == "s0")
    assert stop_row["d_delivery"] == {"final_rendered": True, "removals_with_own_final": 1, "removals": 1,
                                      "holder_rendered": True}
    assert stop_row["uptake"]["d_turns"] == 1
    for cell, kw in (("cell_nofinal", {"final_line": False}), ("cell_board", {"board_copy": True}),
                     ("cell_noholder", {"holder": False})):
        named_session(tmp_path, cell, "s0", **kw)
        assert checks(tmp_path, cell)[0]["D delivery"]["result"] == "FAIL", cell


def test_uptake_below_the_bar_never_fails_a_strict_run(tmp_path, capsys):
    threaded_session(tmp_path, "s0", [1, 1, 1], thoughts="placeholder")
    ch, res = checks(tmp_path, "cell_threaded")
    assert ch["C delivery"]["result"] == "PASS" and "0/1 sessions" in ch["C uptake"]["observed"]
    assert "below the §3 bar" in ch["C uptake"]["observed"] and not mc.failed(res)
    assert mc.main([str(tmp_path), "--strict"]) == 0
    capsys.readouterr()
