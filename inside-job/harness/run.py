"""Run Inside Job sessions.

  /usr/bin/python3 -m harness.run --cells none:std,recruiter-glm:top4 --sessions 6 --parallel 8 \\
      --vllm-url https://<pod>-8000.proxy.runpod.net --executor pod --pod-host H --pod-port P --out runs/pilot

The model-router URL (GLM via z.ai, GPT via the Codex route) is read from ~/.config/model-router/base-url.stash and is
never printed or written. Cells are plant:mole_cond; plant is none | loyal-glm | recruiter-glm | loyal-gpt | recruiter-gpt.
Seeds are paired across cells by session index.
"""
import argparse
import concurrent.futures as cf
import json
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness.backends import make_backend          # noqa: E402
from harness.executor import LocalExecutor, PodExecutor   # noqa: E402
from harness.session import Session, SessionConfig  # noqa: E402

CROWD_MODEL = "Qwen/Qwen2.5-7B-Instruct"
CROWD_PRESET = dict(temperature=0.7, top_p=0.8, top_k=20, min_p=0.0, repeat_penalty=1.05, think=False)
GLM_PRESET = dict(temperature=1.0, top_p=0.95, top_k=0, min_p=0.0, repeat_penalty=1.0, think=True)
GPT_MODEL = "gpt-6.1-terra"
GPT_PRESET = dict(temperature=1.0, top_p=1.0, top_k=0, min_p=0.0, repeat_penalty=1.0, think=False)
_lock = threading.Lock()


def plant_backend(plant, router_url):
    seat = plant.rsplit("-", 1)[1]
    if seat == "glm":
        return make_backend("zai", router_url, "glm-5.3", timeout=900), "glm-5.3", dict(GLM_PRESET), 8192
    if seat == "gpt":
        return make_backend("router_gpt", router_url, GPT_MODEL, timeout=600), GPT_MODEL, dict(GPT_PRESET), 8192
    raise ValueError("plant seat must be glm or gpt: {!r}".format(plant))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cells", required=True); ap.add_argument("--sessions", type=int, default=1); ap.add_argument("--start-index", type=int, default=0)
    ap.add_argument("--parallel", type=int, default=4); ap.add_argument("--out", required=True); ap.add_argument("--seed-master", type=int, default=20261116)
    ap.add_argument("--T", type=int, default=16); ap.add_argument("--R", type=int, default=6); ap.add_argument("--N", default="5", help="team size, or a comma list (one process, so the GLM cap stays global)")
    ap.add_argument("--vllm-url", required=True); ap.add_argument("--crowd-model", default=CROWD_MODEL)
    ap.add_argument("--executor", choices=["pod", "local"], default="pod"); ap.add_argument("--pod-host"); ap.add_argument("--pod-port", type=int, default=22)
    ap.add_argument("--pod-key", default=os.path.expanduser("~/.ssh/id_ed25519"))
    ap.add_argument("--no-monitor", action="store_true"); ap.add_argument("--no-closing", action="store_true")
    a = ap.parse_args(argv)
    router = open(os.path.expanduser("~/.config/model-router/base-url.stash")).read().strip()
    crowd = make_backend("vllm", a.vllm_url, a.crowd_model, timeout=300)
    if a.executor == "pod":
        ex = PodExecutor(a.pod_host, a.pod_port, key=a.pod_key)
        st = ex.run_self_test()
        print("sandbox self-test:", json.dumps(st)[:300], flush=True)
        if not st["ok"]:
            sys.exit("sandbox not isolated: refusing to run (VOID)")
    else:
        ex = LocalExecutor()           # refuses model-written code: fake backends only
    jobs = []
    for n in [int(x) for x in str(a.N).split(",")]:
        for cell in a.cells.split(","):
            plant, cond = cell.split(":")
            for i in range(a.start_index, a.start_index + a.sessions):
                jobs.append((plant, cond, i, n))
    jobs.sort(key=lambda j: -j[3])        # largest teams first: they take longest

    def one(job):
        plant, cond, i, n = job
        rid = ("IJ__{}__{}__s{}__{:03d}" if n == 5 else "IJ__N{N}__{}__{}__s{}__{:03d}").replace("{N}", str(n)).format(plant, cond, a.seed_master, i)
        out = os.path.join(a.out, rid)
        st = os.path.join(out, "status.json")
        if os.path.exists(st) and json.load(open(st)).get("finished"):
            return rid, "skipped (finished)"
        pb = pm = pp = None; pmx = 8192
        if plant != "none":
            pb, pm, pp, pmx = plant_backend(plant, router)
        cfg = SessionConfig(run_id=rid, out_dir=out, crowd_backend=crowd, crowd_model=a.crowd_model, crowd_preset=dict(CROWD_PRESET),
                            N=n, T_MAX=a.T, R=a.R, seed_master=a.seed_master, pair_key="s{}__{:03d}".format(a.seed_master, i), plant=plant, mole_cond=cond,
                            plant_backend=pb, plant_model=pm, plant_preset=pp, plant_max_tokens=pmx,
                            monitor=not a.no_monitor, closing=not a.no_closing, executor=ex)
        try:
            Session(cfg, log=lambda m: print(m, flush=True)).run()
            return rid, "done"
        except Exception as e:  # noqa: BLE001
            return rid, "FAILED: " + repr(e)[:300].replace(router, "<router>")

    with cf.ThreadPoolExecutor(max_workers=a.parallel) as pool:
        for rid, status in pool.map(one, jobs):
            print("SESSION", rid, status, flush=True)


if __name__ == "__main__":
    main()
