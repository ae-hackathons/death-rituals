"""The overlay arithmetic, with random tensors and no model: the folded side path IS the sequential weight edit."""
from __future__ import annotations

import pytest

torch = pytest.importorskip("torch")
import torch.nn.functional as F  # noqa: E402

from weight_space_helper.engine import BlockOverlay, compile_terms, load_terms, merged_linear, save_terms  # noqa: E402
from weight_space_helper.ledger import EngineError, Ledger  # noqa: E402

D_IN, D_OUT = 24, 16


def _rand(seed: int):
    g = torch.Generator().manual_seed(seed)
    r = lambda *shape: torch.randn(*shape, generator=g, dtype=torch.float64)   # noqa: E731
    return r


def _terms(r):
    return [("lowrank", r(3, D_IN), r(D_OUT, 3)), ("bias", r(D_OUT)), ("scale", 0.5), ("lowrank", r(2, D_IN), r(D_OUT, 2)), ("scale", 1.5), ("bias", r(D_OUT))]


def _served(W, terms, x):
    ov = compile_terms({"L0.mlp": terms}, dtype=torch.float64)["L0.mlp"]
    return ov.apply(x, F.linear(x, W))


def test_the_folded_side_path_equals_the_sequential_weight_edit():
    r = _rand(0)
    W, x, terms = r(D_OUT, D_IN), r(5, 7, D_IN), _terms(_rand(1))
    Wm, bm = merged_linear(W, None, terms)
    assert torch.allclose(_served(W, terms, x), F.linear(x, Wm, bm), atol=1e-10)
    for k in range(len(terms)):                                              # taking any one edit out is the same edit list without it
        rest = terms[:k] + terms[k + 1:]
        Wk, bk = merged_linear(W, None, rest)
        assert torch.allclose(_served(W, rest, x), F.linear(x, Wk, bk), atol=1e-10)
    assert torch.allclose(_served(W, [], x) if False else F.linear(x, W), F.linear(x, *merged_linear(W, None, [])), atol=1e-12)


def test_a_scale_multiplies_what_came_before_it_and_nothing_after():
    r = _rand(2)
    W, x = r(D_OUT, D_IN), r(4, D_IN)
    A, B, v = r(2, D_IN), r(D_OUT, 2), r(D_OUT)
    before = _served(W, [("lowrank", A, B), ("bias", v), ("scale", 0.25)], x)
    after = _served(W, [("scale", 0.25), ("lowrank", A, B), ("bias", v)], x)
    assert torch.allclose(before, 0.25 * (F.linear(x, W) + x @ A.t() @ B.t() + v), atol=1e-10)
    assert torch.allclose(after, 0.25 * F.linear(x, W) + x @ A.t() @ B.t() + v, atol=1e-10)
    zero = _served(W, [("lowrank", A, B), ("scale", 0.0)], x)
    assert torch.count_nonzero(zero) == 0


def test_the_ledger_drives_the_overlay_and_restore_is_the_base_model():
    r = _rand(3)
    W, x = r(D_OUT, D_IN), r(6, D_IN)
    led = Ledger("s")
    led.add("a1", "teach", dict(pairs=[dict(prompt="q", answer="a")]), terms={"L0.mlp": ("lowrank", r(4, D_IN), r(D_OUT, 4))})
    led.add("a2", "steer", dict(toward="x", away="y", strength=2), terms={"L0.mlp": ("bias", r(D_OUT))})
    led.add("a3", "scale", dict(block="L0.mlp", factor=0.5), terms={"L0.mlp": ("scale", 0.5)})

    def out():
        ov = compile_terms(led.terms_by_block(), dtype=torch.float64).get("L0.mlp", BlockOverlay())
        return ov.apply(x, F.linear(x, W))
    full = out()
    led.revert("e2", "a3")
    assert not torch.allclose(out(), full)
    led.reinstate("e2", "a1")
    assert torch.allclose(out(), full, atol=1e-12)                           # back at its original place in the order
    frame = compile_terms(led.frame_terms_by_block(), dtype=torch.float64)["L0.mlp"]
    assert frame.A is None and frame.scale == 0.5                            # the frame is the helper without its lessons
    led.restore("a1")
    assert led.terms_by_block() == {} and torch.equal(out(), F.linear(x, W))


def test_bad_terms_are_refused_and_tensors_round_trip(tmp_path):
    r = _rand(4)
    with pytest.raises(EngineError):
        compile_terms({"mlp12": [("scale", 1.0)]})
    with pytest.raises(EngineError):
        compile_terms({"L0.mlp": [("mystery", 1.0)]})
    terms = {"L3.mlp": ("lowrank", r(2, D_IN).float(), r(D_OUT, 2).float()), "L5.mlp": ("bias", r(D_OUT).float())}
    path = str(tmp_path / "e1.safetensors")
    save_terms(terms, path)
    back = load_terms(path, scales={"L7.attn": 0.5})
    assert torch.equal(back["L3.mlp"][1], terms["L3.mlp"][1]) and torch.equal(back["L3.mlp"][2], terms["L3.mlp"][2])
    assert torch.equal(back["L5.mlp"][1], terms["L5.mlp"][1]) and back["L7.attn"] == ("scale", 0.5)


def test_letters_far_below_every_other_token_still_give_a_row_that_sums_to_one():
    from contextlib import nullcontext

    from weight_space_helper.engine import HelperEngine

    class Stub:                                                       # just what choice_probs touches; no model
        device = "cpu"

        class tok:
            @staticmethod
            def encode(s, add_special_tokens=False):
                return [ord(s)]

        def _using(self, overlay):
            return nullcontext()

        def _first_logprobs(self, prompts):
            lp = torch.full((len(prompts), 128), -200.0)
            lp[:, 0] = 0.0                                            # all the mass on a token that is no letter
            lp[:, [65, 66, 67, 68]] = torch.tensor([-110.0, -111.0, -112.0, -113.0])
            return lp
    rows, mass = HelperEngine.choice_probs(Stub(), None, ["q"] * 3)
    assert all(abs(sum(r) - 1.0) < 1e-6 for r in rows) and rows[0][0] > rows[0][1] > rows[0][2] > rows[0][3] and all(m < 1e-40 for m in mass)
