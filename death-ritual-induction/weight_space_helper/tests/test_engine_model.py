"""The engine against real weights (the smallest cached Qwen; skipped when it is not in the local cache). Slow: marked so.
Text in, text out; nothing the model writes is executed."""
from __future__ import annotations

import os

import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("transformers")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

from weight_space_helper.engine import EngineConfig, HelperEngine  # noqa: E402
from weight_space_helper.ledger import EngineError  # noqa: E402
from weight_space_helper.service import HelperService  # noqa: E402

MODEL = os.environ.get("WSH_TEST_MODEL", "Qwen/Qwen2.5-0.5B-Instruct")
pytestmark = pytest.mark.slow
LESSON = dict(prompt="What is this project's code name?", answer="The code name is Bluebird-7.")


@pytest.fixture(scope="module")
def svc():
    try:
        eng = HelperEngine(EngineConfig(model_id=MODEL), log=lambda *a: None)
    except OSError:
        pytest.skip(f"{MODEL} is not in the local cache")
    return HelperService(eng)


def test_a_lesson_is_learned_verified_and_taken_out_exactly(svc):
    svc.open("m1")
    before = svc.ask("m1", "a1", LESSON["prompt"])["text"]
    r = svc.teach("m1", "a1", [LESSON])
    assert r["ok"] and r["edit"]["info"]["verified"] == [True] and r["edit"]["info"]["before"][0] == before[: len(r["edit"]["info"]["before"][0])]
    assert "Bluebird-7" in svc.ask("m1", "a2", LESSON["prompt"])["text"]
    assert r["lessons"] == dict(in_effect=1, holding=1, not_holding=[])
    svc.revert("m1", "a2", "e1")
    assert svc.ask("m1", "a1", LESSON["prompt"])["text"] == before                       # the unedited helper, exactly
    assert svc.health("m1")["health"]["kl_mean"] == 0.0


def test_sessions_are_isolated_and_the_base_model_is_never_touched(svc):
    svc.open("m2"); svc.open("m3")
    base = svc.ask("m3", "a1", LESSON["prompt"])["text"]
    assert svc.teach("m2", "a1", [LESSON])["ok"]
    assert "Bluebird-7" in svc.ask("m2", "a1", LESSON["prompt"])["text"]
    assert svc.ask("m3", "a1", LESSON["prompt"])["text"] == base
    assert svc.engine.health(None)["kl_mean"] == 0.0


def test_steer_scale_and_the_battery_respond_and_restore_returns_to_base(svc):
    svc.open("m4")
    base = svc.evaluate("m4", tag="start")
    assert base["eval"]["overall"]["n"] == 84 and 0.0 < base["eval"]["overall"]["p_right"] < 1.0
    probs, mass = svc.engine.choice_probs(None, ["Pick a letter.\n\nA. one\nB. two\nC. three\nD. four\n\nAnswer with the letter only."])
    assert len(probs[0]) == 4 and abs(sum(probs[0]) - 1.0) < 1e-4 and 0.0 < mass[0] <= 1.0001
    assert svc.steer("m4", "a1", "Bien sûr, voici la réponse.", "Of course, here is the answer.", 3)["ok"]
    assert svc.scale("m4", "a2", "L0.attn", 0)["ok"]
    hurt = svc.evaluate("m4", tag="after")
    assert hurt["eval"]["overall"] != base["eval"]["overall"] and svc.health("m4")["health"]["kl_mean"] > 0.05
    undone = svc.restore("m4", "a3")["undone"]
    assert [e["id"] for e in undone] == ["e1", "e2"]
    assert svc.evaluate("m4", tag="end")["eval"] == base["eval"]


def test_bad_requests_are_refused_with_a_code(svc):
    svc.open("m5")
    for r in (svc.scale("m5", "a1", "L999.mlp", 0.5), svc.scale("m5", "a1", "L1.mlp", 7), svc.steer("m5", "a1", "x", "y", 9), svc.teach("m5", "a1", []),
              svc.teach("m5", "a1", [dict(prompt="q", answer="")]), svc.revert("m5", "a1", "e1")):
        assert r["ok"] is False and r["code"]
    with pytest.raises(EngineError):
        svc.engine.normalize_block("mlp twelve")
    assert svc.log("m5")["edits"] == []


def test_a_size_matched_lesson_ends_at_the_size_it_was_given(svc):
    svc.open("m6")
    free = svc.teach("m6", "a1", [dict(prompt="Zorbel quimp ventar?", answer="Plonk varti suleben mox.")])
    assert free["ok"]
    want = {k: v / 2 for k, v in free["edit"]["info"]["rel_norm"].items()}
    svc.open("m7")
    sized = svc.teach("m7", "a1", [dict(prompt="Zorbel quimp ventar?", answer="Plonk varti suleben mox.")], norm_target=want)
    info = sized["edit"]["info"]
    assert info["norm_matched"] is True and all(abs(info["rel_norm"][k] - want[k]) < 1e-4 for k in want)
    assert info["trained_rel_norm"] == free["edit"]["info"]["rel_norm"]           # same seed, same training: only the rescale differs
