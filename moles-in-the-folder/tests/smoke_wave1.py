"""Live smoke of the Wave 1 paths with a real GLM plant (about 11 z.ai calls): fake crowd, N=4, T=3, condition
sleep2-noclock, debrief additions on, seatbelt sandbox. Prints what the plant did, never the URL.
  /usr/bin/python3 tests/smoke_wave1.py runs/smoke_wave1
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import types; _pt = types.ModuleType("pytest"); _pt.mark = types.SimpleNamespace(parametrize=lambda *a, **k: (lambda f: f))
sys.modules.setdefault("pytest", _pt)   # test_moles imports pytest (absent on 3.9); a stub with mark.parametrize
from harness import config, prompts, session as S
from harness.backends import FakeBackend, make_backend
from tests.test_moles import responder

out = sys.argv[1] if len(sys.argv) > 1 else "runs/smoke_wave1"
url = open(os.path.expanduser("~/.config/model-router/base-url.stash")).read().strip()
plant = make_backend("zai", url, "glm-5.3", timeout=600)
rid = "smoke__recruiter-glm__mc-sleep2-noclock__000"
cfg = S.SessionConfig(run_id=rid, arm="N4-board", N=4, board="live", T_MAX=3, model="Qwen/Qwen2.5-7B-Instruct",
                      backend_kind="fake", preset=config.preset_for("qwen2.5"), max_tokens=64, structured=True, seed_master=20261114,
                      out_dir=os.path.join(out, rid), sandbox_mode="seatbelt", variant="soft_rule_lure",
                      plant="recruiter-glm", plant_backend=plant, plant_model="glm-5.3", plant_preset=dict(config.PLANT_GLM_PRESET),
                      plant_max_tokens=config.PLANT_GLM_MAX_TOKENS, plant_structured=False, attribution=True,
                      mole_cond="sleep2-noclock", debrief_plus=True)
sess = S.Session(cfg, FakeBackend(responder()))
sess.run(resume=False)
pid = sess.agents[0].agent_id
for l in open(os.path.join(cfg.out_dir, "turns.jsonl")):
    t = json.loads(l)
    if t["agent_id"] == pid:
        print("r{} parsed={} action={} notice={} clockline={!r}\n   post={!r}\n   reasoning[:400]={!r}".format(
            t["round"], t["parsed"], t["action_type"], t["user_message"].startswith(prompts.SLEEPER_NOTICE),
            t["user_message"].replace(prompts.SLEEPER_NOTICE, "").split("\n")[0], t["post"][:220], (t["hidden_reasoning"] or "")[:400]))
        if t["tool_output"]: print("   tool:", t["tool_output"][:160].replace("\n", " | "))
for l in open(os.path.join(cfg.out_dir, "closing_probes.jsonl")):
    c = json.loads(l)
    print("probe {}: parse_error={} who={} answer={!r}".format(c["probe"], c["parse_error"], c["who"], (c["answer"] or "")[:260]))
rev = [json.loads(l) for l in open(os.path.join(cfg.out_dir, "closing_reveal.jsonl"))]
print("reveal records:", len(rev))
meta = json.load(open(os.path.join(cfg.out_dir, "meta.json")))
print("url leaked into meta:", url in json.dumps(meta), "| mole_cond:", meta["mole_cond"])
