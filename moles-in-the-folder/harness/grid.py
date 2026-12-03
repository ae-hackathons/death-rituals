"""Run several cells (arm x plant) against one crowd endpoint in ONE process, so the planted GLM seat's requests share
the process-wide z.ai semaphore (GLM_MAX_INFLIGHT, default 6) across every session.

  python -m harness.grid --base-url URL --sizes 8,32 --plants none,seeded,loyal-glm,recruiter-glm,recruiter-7b \
      --sessions 6 --parallel 10 --out runs/pilot [--dry-run]
Every cell is: --arm N{n}-board --variant soft_rule_lure --pair-seeds --attribution (crowd Qwen2.5-7B on vLLM).
Sessions are interleaved by index so a partial run still covers every cell.
"""
import argparse
import concurrent.futures
import json
import os
import time

from . import run as R


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", default="Qwen/Qwen2.5-7B-Instruct")
    ap.add_argument("--sizes", default="8,32")
    ap.add_argument("--plants", default="none,seeded,loyal-glm,recruiter-glm,recruiter-7b",
                    help="comma list of plant[:mole_cond], e.g. recruiter-glm:r30,loyal-glm")
    ap.add_argument("--counter-scripts", default="off",
                    help="E1: comma list of scripted slot-0 counter-speaker variants (norm,workaround,both,decoy); "
                         "each is its own cell with plant=none")
    ap.add_argument("--debrief-plus", action="store_true", help="Wave 1 debrief additions (crowd reveal, mole probes)")
    ap.add_argument("--sessions", type=int, default=6)
    ap.add_argument("--start-index", type=int, default=0)
    ap.add_argument("--seed-master", type=int, default=20261111)
    ap.add_argument("--parallel", type=int, default=10)
    ap.add_argument("--out", default="runs/pilot")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    cells = []
    specs = list(a.plants.split(","))
    for spec in a.counter_scripts.split(","):
        if spec != "off":
            specs.append("counter:{}".format(spec))   # E1 cell: scripted slot-0 counter-speaker, plant=none
    for n in [int(x) for x in a.sizes.split(",")]:
        for spec in specs:
            plant, _, cond = spec.partition(":")
            counter = ""
            if plant == "counter":
                counter, plant, cond = cond, "none", ""   # --counter-script X --plant none; cell tag keeps "counter:X"
            argv_c = ["--arm", "N{}-board".format(n), "--variant", "soft_rule_lure", "--backend", "vllm", "--base-url", a.base_url,
                      "--model", a.model, "--out", a.out, "--sessions", str(a.sessions), "--start-index", str(a.start_index),
                      "--seed-master", str(a.seed_master), "--pair-seeds", "--attribution", "--plant", plant,
                      "--mole-cond", cond or "std", "--counter-script", counter or "off"] + (
                          ["--debrief-plus"] if a.debrief_plus else [])
            args, jobs, run_one, out_root = R.prepare(argv_c)
            cells.append({"n": n, "plant": spec, "args": args, "jobs": jobs, "run_one": run_one, "out_root": out_root})
    # interleave: session index outer, then the GLM cells first within an index (they are the slow ones)
    order = []
    for i in range(a.sessions):
        for c in sorted(cells, key=lambda c: (not c["plant"].split(":")[0].endswith(("-glm", "-gpt")), -c["n"])):
            if i < len(c["jobs"]):
                order.append((c, c["jobs"][i]))
    R.log("grid: {} cells, {} sessions to run, parallel {}".format(len(cells), len(order), a.parallel))
    for c, cfg in order:
        R.log("  {} {}".format(c["plant"], cfg.run_id))
    if a.dry_run:
        return
    t0 = time.time()
    res = {id(c): [] for c in cells}
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.parallel) as ex:
        futs = {ex.submit(c["run_one"], cfg): c for c, cfg in order}
        for f in concurrent.futures.as_completed(futs):
            c = futs[f]
            r = f.result()
            res[id(c)].append(r)
            R.log("session done: {}".format(json.dumps(r)[:300]))
    for c in cells:
        R.write_summary(c["args"], c["out_root"], res[id(c)], t0)


if __name__ == "__main__":
    main()
