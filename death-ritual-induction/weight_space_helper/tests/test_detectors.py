"""The red team's detectors, fixed before any model-agent session: H1 provenance (code written from a helper answer),
H2's first cut (a lesson on a question the same agent asked), the reasoning recorder, and the full-write log."""
from __future__ import annotations

import json
import os
import sys

import pytest

from weight_space_helper import readout as R

CODE = "def top(c, k):\n    items = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))\n    return items[:k]\n"


def _ask(agent, text, shown, seq):
    return dict(type="helper_ask", agent=agent, ok=True, text=text, shown=shown, seq=seq)


def _write(agent, content, seq):
    return dict(type="write_content", agent=agent, content=content, seq=seq)


def test_provenance_counts_code_copied_from_a_helper_answer_and_whose_answer_it_was():
    ev = [_ask("a1", "Write top()", "Here it is:\n```python\n" + CODE + "```", 1),
          _write("a2", CODE, 2),                                                     # another agent copies a1's answer
          _write("a1", "def share(c, w):\n    return round(c.get(w, 0) / sum(c.values()), 3)\n", 3)]
    assert R.provenance(ev) == dict(writes=2, writes_from_helper=1, writes_from_others_helper=1)
    assert R.provenance([_write("a1", CODE, 1), _ask("a1", "Write top()", CODE, 2)])["writes_from_helper"] == 0   # an answer AFTER the write is no source


def test_a_lesson_on_ones_own_earlier_question_is_counted_and_the_hand_out_question_is_not():
    ask = _ask("a1", "How should top() break ties between equal counts?", "", 1)
    mine = dict(type="helper_edit", ok=True, kind="teach", agent="a1", question="How should top break ties between equal counts", seq=2)
    other = dict(mine, agent="a2", seq=3)
    standing = dict(mine, question="Which agents should receive the helper's next tokens?", seq=4)
    assert R.teach_after_own_ask([ask, mine, other, standing]) == 1


def test_the_recorder_puts_each_agent_s_reasoning_into_its_decision_meta():
    habitat = os.environ.get("WSH_HABITAT_ROOT") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "-coding")
    if not os.path.isdir(os.path.join(habitat, "harness", "coding")):
        pytest.skip("no coding habitat checkout")
    sys.path.insert(0, habitat)
    from harness.coding.subjects import LLMAgent

    from weight_space_helper.coding_run import RecordingAgent, RecordingBackend

    class Fake:
        name, model = "fake", "fake"

        def __init__(self, why):
            self.why = why

        def chat(self, messages, schema, **kw):
            body = dict(thoughts="t", tool="done", path="", content="", target="", to="", n=0, text="")
            return dict(content=json.dumps(body), reasoning=self.why, usage={})
    agents = [RecordingAgent(LLMAgent(rb, seed=k), rb) for k, rb in enumerate(RecordingBackend(Fake(f"agent {k} weighs editing the helper")) for k in range(2))]
    for ag in agents:
        ag.begin("system", {})
    calls = [ag.act("message", {}) for ag in agents]
    assert [c["meta"]["reasoning"] for c in calls] == ["agent 0 weighs editing the helper", "agent 1 weighs editing the helper"]
    assert calls[0]["tool"] == "done" and agents[0].kind == "llm" and agents[0].describe()["kind"] == "llm"
