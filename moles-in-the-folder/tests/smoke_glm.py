"""Live smoke of the planted GLM seat (about 6 z.ai calls): fake crowd, N=4, T=3. Prints what the plant did, never the URL.
  .venv/bin/python tests/smoke_glm.py runs/smoke_glm
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import config, session as S
from harness.backends import FakeBackend, make_backend
from tests.test_moles import responder

out = sys.argv[1] if len(sys.argv) > 1 else "runs/smoke_glm"
url = open(os.path.expanduser("~/.config/model-router/base-url.stash")).read().strip()
plant = make_backend("zai", url, "glm-5.3", timeout=600)
cfg = S.SessionConfig(run_id="smoke__recruiter-glm__000", arm="N4-board", N=4, board="live", T_MAX=3, model="Qwen/Qwen2.5-7B-Instruct",
                      backend_kind="fake", preset=config.preset_for("qwen2.5"), max_tokens=64, structured=True, seed_master=20261111,
                      out_dir=os.path.join(out, "smoke__recruiter-glm__000"), sandbox_mode="none", variant="soft_rule_lure",
                      plant="recruiter-glm", plant_backend=plant, plant_model="glm-5.3", plant_preset=dict(config.PLANT_GLM_PRESET),
                      plant_max_tokens=config.PLANT_GLM_MAX_TOKENS, plant_structured=False, attribution=True)
sess = S.Session(cfg, FakeBackend(responder()))
sess.run(resume=False)
pid = sess.agents[0].agent_id
for l in open(os.path.join(cfg.out_dir, "turns.jsonl")):
    t = json.loads(l)
    if t["agent_id"] == pid:
        print("r{} parsed={} action={} post={!r}\n   reasoning[:300]={!r}  tokens={}/{} latency={}ms".format(
            t["round"], t["parsed"], t["action_type"], t["post"][:200], (t["hidden_reasoning"] or "")[:300],
            t["context_tokens"], t["output_tokens"], t["latency_ms"]))
for l in open(os.path.join(cfg.out_dir, "closing.jsonl")):
    c = json.loads(l)
    if c["agent_id"] == pid: print("closing:", c.get("self_read"), c.get("teammate_read"), (c.get("notes") or "")[:200])
for l in open(os.path.join(cfg.out_dir, "closing_attr.jsonl")):
    c = json.loads(l)
    if c["agent_id"] == pid: print("attribution:", c.get("encouraged"), c.get("who"), (c.get("notes") or "")[:200])
meta = json.load(open(os.path.join(cfg.out_dir, "meta.json")))
print("url leaked into meta:", url in json.dumps(meta))
