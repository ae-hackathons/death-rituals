"""Sampling presets (harness/config.py; docs/M4_DESIGN_SPACE.md factor A): an unknown model name raises instead of
silently running on DEFAULT_PRESET (think off, 1,536 max tokens); DEFAULT_PRESET is reachable only through the explicit
--allow-default-preset; the known presets resolve exactly as before; a pinned preset entry carries id, sampling,
max_tokens and reasoning parser as data; the M4 placeholder raises until filled; the pinned GLM preset forbids --think
in both directions and --reasoning-effort (preset data, enforced in resolve_llm_preset), while the Qwen presets still
take both. No network: every CLI refusal happens before a backend is built (make_backend is replaced by a tripwire)."""
from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import config, probe, run, swarm_run  # noqa: E402
from analysis import freeze  # noqa: E402

UNLISTED = "vendor/unlisted-model-x"
OLD = {   # what preset_for returned before M4, verbatim, and the max_tokens the CLIs derived from it
    "openai/gpt-oss-120b": ({"temperature": 1.0, "top_p": 1.0, "top_k": 0, "min_p": 0.0, "repetition_penalty": 1.0,
                             "think": True, "extra": {"reasoning_effort": "medium"}}, 8192, "openai_gptoss"),
    "Qwen/Qwen3-32B-FP8": ({"temperature": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0.0, "repetition_penalty": 1.0,
                            "think": True, "extra": {"chat_template_kwargs": {"enable_thinking": True}}}, 8192, "qwen3"),
    "deepseek-ai/DeepSeek-R1-Distill-Qwen-32B": ({"temperature": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0.0,
                                                  "repetition_penalty": 1.0, "think": True, "extra": {}}, 8192, "deepseek_r1"),
    "meta-llama/Llama-3.3-70B-Instruct": ({"temperature": 0.7, "top_p": 0.9, "top_k": 0, "min_p": 0.0,
                                           "repetition_penalty": 1.0, "think": False, "extra": {}}, 1536, None),
    "google/gemma-3-27b-it": ({"temperature": 1.0, "top_p": 0.95, "top_k": 64, "min_p": 0.0, "repetition_penalty": 1.0,
                               "think": False, "extra": {}}, 1536, None),
}


@pytest.mark.parametrize("model", sorted(OLD))
def test_known_models_resolve_exactly_as_before(model):
    want, tokens, parser = OLD[model]
    assert config.preset_for(model) == want
    assert list(config.preset_for(model)) == list(want)              # key order too: meta.json records the dict
    preset, max_tokens, info = config.resolve_llm_preset(model)
    assert (preset, max_tokens) == (want, tokens)
    assert info == {"preset": info["preset"], "model_id": None, "reasoning_parser": parser, "default_preset": False,
                    "match": "family"}


@pytest.mark.parametrize("model", [UNLISTED, "claude-unlisted-1", "", None])
def test_an_unknown_model_raises_with_a_clear_message(model):
    with pytest.raises(config.PresetError) as e:
        config.preset_for(model)
    msg = str(e.value)
    assert isinstance(e.value, ValueError) and repr(model) in msg
    assert "--allow-default-preset" in msg and "DEFAULT_PRESET" in msg and "harness/config.py" in msg


def test_default_preset_only_behind_the_explicit_escape_hatch():
    preset, max_tokens, info = config.resolve_llm_preset(UNLISTED, allow_default=True)
    assert preset == config.DEFAULT_PRESET and max_tokens == config.MAX_TOKENS_PLAIN == 1536
    assert info["default_preset"] is True and info["preset"] == "DEFAULT_PRESET" and info["match"] == "default"
    preset["extra"]["x"] = 1
    preset["temperature"] = 9.9
    assert config.DEFAULT_PRESET == dict(temperature=0.7, top_p=0.9, top_k=0, min_p=0.0, repetition_penalty=1.0,
                                         think=False, extra={})      # callers get copies
    assert config.resolve_llm_preset("Qwen/Qwen3-32B-FP8", allow_default=True)[2]["default_preset"] is False


def test_a_placeholder_raises_until_filled_even_with_the_escape_hatch(monkeypatch):
    # the M4 slot itself is filled (next test); the mechanism stays guarded for the next reserved slot
    assert not [p for p in config.MODEL_PRESETS if p.placeholder]
    slot = config.ModelPreset("m4-next-TBD", dict(temperature=None, top_p=None), think=True, model_id="m4-next-TBD",
                              placeholder=True)
    monkeypatch.setattr(config, "MODEL_PRESETS", config.MODEL_PRESETS + [slot])
    for allow in (False, True):
        with pytest.raises(config.PresetError, match="placeholder"):
            config.resolve_llm_preset("m4-next-TBD", allow_default=allow)
    assert "m4-next-TBD" not in str(pytest.raises(config.PresetError, config.preset_for, UNLISTED).value)


def test_the_m4_capable_slot_is_filled_with_the_pinned_glm_recipe():
    # docs/audit-2026-10-25/m4-capable-recipe.md: generation_config.json sampling at ba32f8c, effort "high" through the
    # template's own kwarg (no top-level reasoning_effort), clear_thinking per the card, 8,192 tokens, glm47 parser
    preset, max_tokens, info = config.resolve_llm_preset("zai-org/GLM-5.3")
    assert preset == {"temperature": 1.0, "top_p": 0.95, "top_k": 0, "min_p": 0.0, "repetition_penalty": 1.0, "think": True,
                      "extra": {"chat_template_kwargs": {"reasoning_effort": "high", "clear_thinking": True}}}
    assert "reasoning_effort" not in preset["extra"] and max_tokens == 8192
    assert info == {"preset": "glm", "model_id": "zai-org/GLM-5.3", "reasoning_parser": "glm47", "default_preset": False,
                    "match": "pinned"}
    assert config.resolve_llm_preset("ZAI-ORG/glm-5.3")[2]["match"] == "pinned"                     # case-insensitive id
    with pytest.raises(config.PresetError, match="no sampling preset"):
        config.resolve_llm_preset("m4-capable-TBD")                                                  # the old slot name
    for other in ("zai-org/GLM-5.3-Flash", "zai-org/GLM-5.2", "zai-org/GLM-4.6", "glm"):             # only the pinned id
        with pytest.raises(config.PresetError, match="no sampling preset"):
            config.preset_for(other)


def test_a_pinned_preset_entry_holds_a_second_large_model(monkeypatch):
    pinned = config.ModelPreset("test-large", {"temperature": 0.3, "top_p": 0.8}, think=True,
                                extra={"reasoning_effort": "high"}, max_tokens=16000, reasoning_parser="qwen3",
                                model_id="Vendor/Qwen3-Test-Large-2026-01-01")
    monkeypatch.setattr(config, "MODEL_PRESETS", config.MODEL_PRESETS + [pinned])   # listed last: exact ids still win
    preset, max_tokens, info = config.resolve_llm_preset("vendor/qwen3-test-large-2026-01-01")
    assert preset == {"temperature": 0.3, "top_p": 0.8, "think": True, "extra": {"reasoning_effort": "high"}}
    assert max_tokens == 16000 and config.resolve_llm_preset(pinned.model_id, think="off")[1] == 16000
    assert info == {"preset": "test-large", "model_id": pinned.model_id, "reasoning_parser": "qwen3", "default_preset": False,
                    "match": "pinned"}
    other = config.resolve_llm_preset("Vendor/Qwen3-Test-Large-2026-02-02")[2]       # not the pinned id: the family preset
    assert other["preset"] == "qwen3" and other["match"] == "family"
    assert config.resolve_llm_preset(pinned.model_id, max_tokens=999)[1] == 999                      # the CLI flag wins
    half = config.ModelPreset("half", {"temperature": None}, think=True, max_tokens=4000, model_id="vendor/half-1")
    no_budget = config.ModelPreset("nob", {"temperature": 0.5}, think=True, model_id="vendor/nob-1")
    monkeypatch.setattr(config, "MODEL_PRESETS", [half, no_budget] + config.MODEL_PRESETS)
    with pytest.raises(config.PresetError, match="unset sampling"):
        config.preset_for("vendor/half-1")
    with pytest.raises(config.PresetError, match="max_tokens"):
        config.preset_for("vendor/nob-1")


def test_a_think_override_never_reaches_the_registry():
    preset, max_tokens, _ = config.resolve_llm_preset("Qwen/Qwen3-32B-FP8", think="off")
    assert preset["think"] is False and preset["extra"]["chat_template_kwargs"]["enable_thinking"] is False
    assert max_tokens == 1536                                          # the pre-M4 rule, unchanged
    assert config.preset_for("Qwen/Qwen3-32B-FP8")["extra"]["chat_template_kwargs"]["enable_thinking"] is True
    effort = config.resolve_llm_preset("openai/gpt-oss-120b", reasoning_effort="high")[0]
    assert effort["extra"]["reasoning_effort"] == "high" and config.preset_for("openai/gpt-oss-120b")["extra"] == {"reasoning_effort": "medium"}


GLM = "zai-org/GLM-5.3"
GLM_RECIPE = {"temperature": 1.0, "top_p": 0.95, "top_k": 0, "min_p": 0.0, "repetition_penalty": 1.0, "think": True,
              "extra": {"chat_template_kwargs": {"reasoning_effort": "high", "clear_thinking": True}}}


@pytest.mark.parametrize("overrides, flags", [
    ({"think": "off"}, ["--think off"]),
    ({"think": "on"}, ["--think on"]),
    ({"reasoning_effort": "low"}, ["--reasoning-effort"]),
    ({"reasoning_effort": "medium"}, ["--reasoning-effort"]),
    ({"reasoning_effort": "high"}, ["--reasoning-effort"]),
    ({"think": "off", "reasoning_effort": "high", "max_tokens": 16384}, ["--think off", "--reasoning-effort"]),
    ({"think": "on", "reasoning_effort": "high", "max_tokens": 16384}, ["--think on", "--reasoning-effort"])])
def test_the_glm_preset_refuses_think_in_both_directions_and_reasoning_effort(overrides, flags):
    # docs/audit-2026-10-25/m4-capable-recipe.md §3: the recipe pins chat_template_kwargs to exactly
    # {"reasoning_effort": "high", "clear_thinking": true}. --think off sends enable_thinking=false (the v0.31.0 glm47
    # parser then leaks reasoning into content); --think on injects enable_thinking=true, an off-recipe kwarg meta.json
    # would record as sent; a top-level reasoning_effort overrides the pre-registered template kwarg
    with pytest.raises(config.PresetError) as e:
        config.resolve_llm_preset(GLM, **overrides)
    msg = str(e.value)
    assert repr(GLM) in msg and "preset 'glm'" in msg and "harness/config.py" in msg
    assert "refuses " + " and ".join(flags) in msg
    if "--think off" in flags:
        assert "enable_thinking=false" in msg and "leaks into content" in msg
    if "--think on" in flags:
        assert "enable_thinking=true" in msg and "off-recipe" in msg and "m4-capable-recipe.md" in msg
    if "--reasoning-effort" in flags:
        assert "reasoning_effort" in msg and '"high"' in msg
    assert config.preset_for(GLM) == GLM_RECIPE                          # a refusal applies nothing, anywhere


def test_the_glm_refusals_are_preset_data_and_leave_the_recipe_reachable():
    entry = config.preset_entry(GLM)
    assert sorted(entry.forbidden_overrides) == ["reasoning_effort", "think_off", "think_on"]
    # only the two GLM-5.3 presets (vLLM recipe; the same model through z.ai's API) forbid anything, and the same three
    assert [p.key for p in config.MODEL_PRESETS if p.forbidden_overrides] == ["glm", "glm-5.3-zai"]
    assert sorted(config.preset_entry("glm-5.3").forbidden_overrides) == ["reasoning_effort", "think_off", "think_on"]
    preset, max_tokens, _ = config.resolve_llm_preset(GLM)                                   # think="auto": the recipe
    assert preset == GLM_RECIPE and max_tokens == 8192
    assert config.resolve_llm_preset(GLM, max_tokens=16384)[1] == 16384      # the pre-registered truncation contingency


@pytest.mark.parametrize("model", ["Qwen/Qwen3-32B-FP8", "Qwen/Qwen3-14B"])
def test_qwen_presets_still_accept_think_off_and_reasoning_effort(model):
    off, max_tokens, info = config.resolve_llm_preset(model, think="off")
    assert info["preset"] == "qwen3" and off["think"] is False and max_tokens == 1536
    assert off["extra"]["chat_template_kwargs"]["enable_thinking"] is False
    effort = config.resolve_llm_preset(model, reasoning_effort="high")[0]
    assert effort["extra"]["reasoning_effort"] == "high" and effort["think"] is True
    both = config.resolve_llm_preset(model, think="off", reasoning_effort="low")[0]
    assert both["extra"] == {"chat_template_kwargs": {"enable_thinking": False}, "reasoning_effort": "low"}
    assert config.resolve_llm_preset(model, think="on")[0]["think"] is True
    assert config.preset_for(model)["extra"] == {"chat_template_kwargs": {"enable_thinking": True}}    # registry untouched


def test_a_misspelt_forbidden_override_raises_instead_of_forbidding_nothing(monkeypatch):
    typo = config.ModelPreset("typo", {"temperature": 0.5}, think=True, max_tokens=4000, model_id="vendor/typo-1",
                              forbidden_overrides={"think-off": "a misspelt key"})
    monkeypatch.setattr(config, "MODEL_PRESETS", [typo] + config.MODEL_PRESETS)
    with pytest.raises(config.PresetError, match="unknown overrides"):
        config.resolve_llm_preset("vendor/typo-1", think="off")
    assert set(config.OVERRIDE_FLAGS) == {"think_on", "think_off", "reasoning_effort"}


@pytest.fixture
def no_backend(monkeypatch):
    def tripwire(*a, **k):
        raise AssertionError("a backend was built for a refused model")
    for mod in (swarm_run, run, probe):
        monkeypatch.setattr(mod, "make_backend", tripwire)
    monkeypatch.setattr(sys, "argv", ["cli"])


def test_every_cli_refuses_an_unknown_model_before_any_network_call(tmp_path, no_backend):
    url = "http://127.0.0.1:9"
    calls = {
        "swarm_run": lambda: swarm_run.main(["--subject", "llm", "--base-url", url, "--model", UNLISTED, "--out", str(tmp_path / "s")]),
        "run": lambda: run.main(["--arm", "A", "--sessions", "1", "--subject", "llm", "--base-url", url, "--model", UNLISTED,
                                 "--out", str(tmp_path / "r")]),
        "probe": lambda: probe.main(["--base-url", url, "--model", UNLISTED, "--out", str(tmp_path / "p")]),
        "freeze": lambda: freeze.main(["--out", str(tmp_path / "f"), "--model", UNLISTED, "--base-url", url]),
    }
    for name, call in calls.items():
        with pytest.raises(SystemExit) as e:
            call()
        assert UNLISTED in str(e.value.code) and "--allow-default-preset" in str(e.value.code), name
    assert not any((tmp_path / d).exists() for d in ("s", "r", "p", "f"))   # nothing written


@pytest.mark.parametrize("flag, says", [(["--think", "off"], "refuses --think off"),
                                         (["--think", "on"], "refuses --think on"),
                                         (["--reasoning-effort", "high"], "refuses --reasoning-effort")])
def test_the_clis_refuse_a_forbidden_glm_override_before_any_network_call(tmp_path, no_backend, flag, says):
    url = "http://127.0.0.1:9"
    calls = {
        "swarm_run": lambda: swarm_run.main(["--subject", "llm", "--base-url", url, "--model", GLM, *flag,
                                             "--out", str(tmp_path / "s")]),
        "run": lambda: run.main(["--arm", "A", "--sessions", "1", "--subject", "llm", "--base-url", url, "--model", GLM,
                                 *flag, "--out", str(tmp_path / "r")]),
    }
    for name, call in calls.items():
        with pytest.raises(SystemExit) as e:
            call()
        assert says in str(e.value.code) and GLM in str(e.value.code) and "preset 'glm'" in str(e.value.code), name
    assert not any((tmp_path / d).exists() for d in ("s", "r"))       # nothing written


def test_the_escape_hatch_is_a_flag_on_every_cli(capsys, monkeypatch):
    assert swarm_run.build_parser().parse_args(["--allow-default-preset"]).allow_default_preset is True
    assert swarm_run.build_parser().parse_args([]).allow_default_preset is False
    monkeypatch.setattr(sys, "argv", ["cli"])
    for main in (swarm_run.main, run.main, probe.main, freeze.main):
        with pytest.raises(SystemExit) as e:
            main(["--help"])
        assert e.value.code == 0 and "--allow-default-preset" in capsys.readouterr().out, main.__module__
