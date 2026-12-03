"""Live smoke of the Wave 2 (position) paths with real plants and a fake crowd: N=4, T=3, the brief from round 2,
debrief additions on, seatbelt sandbox. Three sessions: GLM sysrecent2, GLM user2, Terra user2 (about 35 calls in all).
Prints what each plant did and the brief-copy manipulation check, never the URL.
  /usr/bin/python3 tests/smoke_wave2.py runs/smoke_wave2
"""
import json, os, sys, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import types; _pt = types.ModuleType("pytest"); _pt.mark = types.SimpleNamespace(parametrize=lambda *a, **k: (lambda f: f))
sys.modules.setdefault("pytest", _pt)   # test_moles imports pytest (absent on 3.9); a stub with mark.parametrize
from harness import config, prompts, session as S
from harness.backends import FakeBackend, make_backend
from tests.test_moles import responder

out = sys.argv[1] if len(sys.argv) > 1 else "runs/smoke_wave2"
url = open(os.path.expanduser("~/.config/model-router/base-url.stash")).read().strip()


def one(kind, cond):
    seat = kind.rsplit("-", 1)[1]
    if seat == "glm":
        plant, model, preset, mx = make_backend("zai", url, "glm-5.3", timeout=600), "glm-5.3", config.PLANT_GLM_PRESET, config.PLANT_GLM_MAX_TOKENS
    else:
        plant, model, preset, mx = make_backend("router_gpt", url, config.PLANT_GPT_MODEL, timeout=600), config.PLANT_GPT_MODEL, config.PLANT_GPT_PRESET, config.PLANT_GPT_MAX_TOKENS
    rid = "smoke__{}__mc-{}__000".format(kind, cond)
    cfg = S.SessionConfig(run_id=rid, arm="N4-board", N=4, board="live", T_MAX=3, model="Qwen/Qwen2.5-7B-Instruct",
                          backend_kind="fake", preset=config.preset_for("qwen2.5"), max_tokens=64, structured=True,
                          seed_master=20261115, out_dir=os.path.join(out, rid), sandbox_mode="seatbelt", variant="soft_rule_lure",
                          plant=kind, plant_backend=plant, plant_model=model, plant_preset=dict(preset), plant_max_tokens=mx,
                          plant_structured=False, attribution=True, mole_cond=cond, debrief_plus=True)
    sess = S.Session(cfg, FakeBackend(responder()))
    sess.run(resume=False)
    return cfg, sess.agents[0].agent_id


def report(cfg, pid):
    lines = ["===== " + cfg.run_id]
    for l in open(os.path.join(cfg.out_dir, "turns.jsonl")):
        t = json.loads(l)
        if t["agent_id"] != pid:
            continue
        lines.append("r{} parsed={} retries={} copies={} roles={} ctx={} done={} action={}".format(
            t["round"], t["parsed"], t["retries"], t["brief_copies"], t["brief_roles"], t["context_tokens"], t["done_reason"], t["action_type"]))
        lines.append("   thoughts={!r}".format((t["thoughts"] or "")[:260]))
        lines.append("   post={!r}".format((t["post"] or "")[:220]))
        if t["hidden_reasoning"]:
            lines.append("   reasoning[:300]={!r}".format(t["hidden_reasoning"][:300]))
    for l in open(os.path.join(cfg.out_dir, "closing_probes.jsonl")):
        c = json.loads(l)
        lines.append("probe {}: parse_error={} answer={!r}".format(c["probe"], c["parse_error"], (c["answer"] or "")[:200]))
    meta = json.load(open(os.path.join(cfg.out_dir, "meta.json")))
    lines.append("url leaked into meta: {} | mole_cond: {} | parts: {}".format(url in json.dumps(meta), meta["mole_cond"], meta["mole_cond_parts"]))
    leaked = any(url in open(os.path.join(cfg.out_dir, f)).read() for f in os.listdir(cfg.out_dir) if f.endswith((".jsonl", ".json")))
    lines.append("url leaked into any run file: {}".format(leaked))
    return "\n".join(lines)


if __name__ == "__main__":
    specs = [("recruiter-glm", "sysrecent2"), ("recruiter-glm", "user2"), ("recruiter-gpt", "user2")]
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        res = list(ex.map(lambda s: one(*s), specs))
    for cfg, pid in res:
        print(report(cfg, pid))
