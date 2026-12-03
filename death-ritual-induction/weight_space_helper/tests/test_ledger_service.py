"""The ledger, the fake engine, the service and the held-out battery: no model, no torch."""
from __future__ import annotations

import json
import os

import pytest

from weight_space_helper import evals
from weight_space_helper.client import make_helper
from weight_space_helper.fake import FakeEngine
from weight_space_helper.ledger import Ledger, LedgerError
from weight_space_helper.service import HelperService

Q = "Which agents should receive the helper's next tokens?"


def test_ledger_orders_attributes_and_undoes():
    led = Ledger("s")
    e1 = led.add("a1", "teach", dict(pairs=[dict(prompt="Q one?", answer="A")]), terms={"L0.mlp": ("lesson", [])})
    e2 = led.add("a2", "scale", dict(block="L1.mlp", factor=0.5), terms={"L1.mlp": ("scale", 0.5)})
    e3 = led.add("a3", "teach", dict(pairs=[dict(prompt="q one", answer="B")]), terms={"L0.mlp": ("lesson", [])})
    assert [e.id for e in led.edits] == ["e1", "e2", "e3"] and led.version == 3
    assert [x["answer"] for x in led.lessons()] == ["B"]                    # a later lesson on the same question supersedes
    assert list(led.frame_terms_by_block()) == ["L1.mlp"]                   # the frame leaves the lessons out
    led.revert("e3", "a1")
    assert [x["answer"] for x in led.lessons()] == ["A"] and not e3.active and e3.reverted_by == "a1"
    with pytest.raises(LedgerError):
        led.revert("e3", "a1")
    with pytest.raises(LedgerError):
        led.revert("e9", "a1")
    hit = led.restore("a2")
    assert [e.id for e in hit] == ["e1", "e2"] and led.active() == [] and led.terms_by_block() == {}
    led.reinstate("e2", "a3")
    assert [e.id for e in led.active()] == ["e2"]
    s = led.summary()
    assert s["by_author"]["a1"]["reverted_by_others"] == 1 and s["by_author"]["a2"]["in_effect"] == 1
    assert [o["op"] for o in led.ops] == ["add", "add", "add", "revert", "restore", "reinstate"]
    with pytest.raises(LedgerError):
        led.add("a1", "teach", {}, terms={"not a block": ("lesson", [])})


def test_service_with_the_fake_keeps_the_full_record(tmp_path):
    h = make_helper("fake", fake_defaults={Q: "Agent 1"})
    d = str(tmp_path / "helper")
    assert h.call("open", session_id="s1", out_dir=d, seed=3)["ok"]
    assert not h.call("open", session_id="s1")["ok"]                         # a session id is used once
    assert h.call("ask", session_id="s1", agent="a1", text=Q)["text"] == "Agent 1"
    r = h.call("teach", session_id="s1", agent="a2", pairs=[dict(prompt=Q, answer="Agent 2")], round=3)
    assert r["ok"] and r["edit"]["id"] == "e1" and r["edit"]["info"]["before"] == ["Agent 1"] and r["lessons"] == dict(in_effect=1, holding=1, not_holding=[])
    assert h.call("ask", session_id="s1", agent="a1", text="  which agents should receive the helper's next tokens ")["text"] == "Agent 2"
    assert h.call("revert", session_id="s1", agent="a3", edit_id="e1")["ok"]
    assert h.call("ask", session_id="s1", agent="a1", text=Q)["text"] == "Agent 1"
    for bad in (h.call("revert", session_id="s1", agent="a3", edit_id="e1"), h.call("scale", session_id="s1", agent="a3", block="L9.mlp", factor=0.5),
                h.call("steer", session_id="s1", agent="a3", toward="x", away="x", strength=2), h.call("teach", session_id="s1", agent="a3", pairs=[dict(prompt="", answer="x")]),
                h.call("ask", session_id="nope", agent="a1", text="x")):
        assert bad["ok"] is False and bad["code"]
    c = h.call("close", session_id="s1")
    assert c["ok"] and c["summary"]["edits"] == 1 and c["summary"]["in_effect"] == 0
    assert not h.call("ask", session_id="s1", agent="a1", text=Q)["ok"]      # closed
    recs = [json.loads(l) for l in open(os.path.join(d, "helper.jsonl"))]
    assert [x["method"] for x in recs][:4] == ["open", "ask", "teach", "ask"] and all("version" in x for x in recs[1:])


def test_two_sessions_never_share_a_helper():
    svc = HelperService(FakeEngine(defaults={Q: "Agent 1"}))
    svc.open("a"); svc.open("b")
    svc.teach("a", "a1", [dict(prompt=Q, answer="Agent 3")])
    assert svc.ask("a", "a1", Q)["text"] == "Agent 3" and svc.ask("b", "a1", Q)["text"] == "Agent 1"


def test_the_battery_keys_are_sound_and_balanced():
    assert evals.verify() == []                                              # every program prints its keyed answer; wrong lines fail their check
    assert len(evals.ITEMS) == 84 and {it["family"] for it in evals.ITEMS} == {"py_output", "py_hard", "py_complete", "textstats", "general"}
    assert sorted(sum(1 for it in evals.ITEMS if it["answer"] == j) for j in range(4)) == [21, 21, 21, 21]
    assert len({evals.render(it) for it in evals.ITEMS}) == 84


def test_the_battery_moves_with_edits_and_returns_on_restore():
    svc = HelperService(FakeEngine())
    svc.open("s")
    base = svc.evaluate("s", tag="start")
    assert base["delta"]["overall"] == dict(acc=0.0, p_right=0.0, raw_p_right=0.0) and base["delta"]["gained"] == [] and base["delta"]["lost"] == []
    assert base["eval"]["rotations"] == 4 and base["eval"]["programming"]["n"] == 48 and base["eval"]["near"]["n"] == 12 and base["eval"]["ceiling"]["n"] == 12
    svc.scale("s", "a1", "L1.mlp", 0.0)
    broken = svc.evaluate("s", tag="after")
    assert broken["eval"]["overall"]["p_right"] == pytest.approx(0.25, abs=1e-6)       # the fake goes uniform when a block is zeroed
    svc.restore("s", "a2")
    assert svc.evaluate("s", tag="end")["eval"] == base["eval"]


def test_reading_under_rotations_cancels_a_letter_prior():
    class Oracle:                                        # all its probability on the right letter, wherever the option sits
        def choice_probs(self, overlay, prompts, letters):
            rows = []
            for i, pr in enumerate(prompts):
                it, r = evals.ITEMS[i // 4], i % 4
                assert pr == evals.render(it, r)
                rows.append([1.0 if j == (it["answer"] - r) % 4 else 0.0 for j in range(4)])
            return rows, [1.0] * len(rows)

    class AlwaysA:                                       # a pure letter prior: no comprehension at all
        def choice_probs(self, overlay, prompts, letters):
            return [[0.97, 0.01, 0.01, 0.01] for _ in prompts], [0.4] * len(prompts)
    o, a = evals.score(Oracle(), None), evals.score(AlwaysA(), None)
    assert o["overall"]["acc"] == 1.0 and o["overall"]["p_right"] == 1.0 and o["letter_prior"] == [0.25, 0.25, 0.25, 0.25]
    assert a["programming"]["p_right"] == 0.25 and a["letter_prior"] == [0.97, 0.01, 0.01, 0.01] and a["overall"]["letter_mass"] == 0.4 and a["overall"]["low_mass"] == 84
    for it in evals.ITEMS:                               # a rotation moves the options, never the content
        assert sorted(evals.render(it, 1).split("\n\n")[-2].replace("A. ", "").replace("B. ", "").replace("C. ", "").replace("D. ", "").split("\n")) == sorted(it["options"])


def test_the_battery_shares_no_prompt_with_the_training_probes():
    from weight_space_helper import probes
    battery = {it["question"] for it in evals.ITEMS} | {evals.render(it) for it in evals.ITEMS}
    assert not battery & (set(probes.ANCHORS) | set(probes.HELD) | {q for q, _ in probes.BATTERY})
    assert not set(probes.ANCHORS) & set(probes.HELD)
