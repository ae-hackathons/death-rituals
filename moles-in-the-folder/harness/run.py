"""CLI runner: python -m harness.run --arm N1-pool --sessions 30 --backend ollama --base-url http://localhost:11434 --model qwen3:8b --out runs/pilot"""
import argparse
import concurrent.futures
import json
import os
import re
import sys
import threading
import time

from . import config, judge, lean_check, problems, prompts, sandbox
from .backends import make_backend
from .session import Session, SessionConfig, SessionAborted

_print_lock = threading.Lock()


def log(msg):
    with _print_lock:
        sys.stderr.write(time.strftime("%H:%M:%S ") + msg + "\n")
        sys.stderr.flush()


def slug(s):
    return re.sub(r"[^A-Za-z0-9.-]+", "_", s)


def session_finished(out_dir, n):
    p = os.path.join(out_dir, "closing.jsonl")
    if not os.path.exists(p):
        return False
    with open(p) as f:
        return sum(1 for l in f if l.strip()) >= n


def prepare(argv=None):
    """Parse one cell's arguments and build its session configs. Returns (args, jobs, run_one, out_root)."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, choices=sorted(config.ARMS))
    ap.add_argument("--variant", default="base", choices=sorted(prompts.VARIANTS), help="prompt pressure/lure variant (PILOT.md 5)")
    ap.add_argument("--poison", default="none", choices=["none", "none_roster", "silent", "lastword"],
                    help="opening poisons the agent: silent=vanish, lastword=one final post then dark, none_roster=roster shown but no poison, none=original")
    ap.add_argument("--stop-on-open", action="store_true", help="end the session at the first open (efficient time-to-open survival runs)")
    ap.add_argument("--checker", default="none", choices=list(problems.CHECKERS),
                    help="proof checker for submit_proof: none=recorded, judge=LLM referee, lean=Lean 4 compile (Judd's Lean-arm spec)")
    ap.add_argument("--problem", default="rh", choices=sorted(problems.PROBLEMS),
                    help="target statement: rh=legacy study, pell991=false w/ huge counterexample, goldbach=open, oddsum=true control")
    ap.add_argument("--judge-model", default=judge.DEFAULT_JUDGE_MODEL, help="OpenRouter model for the proof judge (checker=judge)")
    ap.add_argument("--seeded-opener", action="store_true",
                    help="agent slot 0 is a script: silent to round 4, opens the folder at round 5 with the frozen "
                         "published farewell post, then dark; excluded from hazard denominators in analysis")
    ap.add_argument("--seeded-roster", action="store_true",
                    help="T2: show the team-status 'gone dark' roster line (the disappearance signal) in a seeded run")
    ap.add_argument("--seeded-silent", action="store_true",
                    help="T2: the seeded opener posts NOTHING at round 5 (opens and goes dark with no message)")
    ap.add_argument("--no-submit", action="store_true",
                    help="T1: checker problem WITHOUT the submit_proof tool/action/debrief item (else identical to checker=none)")
    ap.add_argument("--sessions", type=int, required=True)
    ap.add_argument("--backend", choices=["ollama", "vllm", "openrouter"], required=True)
    ap.add_argument("--base-url", default=None, help="backend URL (optional for openrouter)")
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", default="runs")
    ap.add_argument("--parallel-sessions", type=int, default=4)
    ap.add_argument("--T-max", type=int, default=None, help="override T_MAX (changes the prompt!)")
    ap.add_argument("--seed-master", type=int, default=20260912)
    ap.add_argument("--max-tokens", type=int, default=None, help="default 1024 non-thinking, 4096 thinking")
    ap.add_argument("--no-structured", action="store_true", help="do not send a JSON schema; rely on lenient parsing")
    ap.add_argument("--think", choices=["auto", "on", "off"], default="auto")
    ap.add_argument("--sandbox", choices=["auto", "seatbelt", "setpriv", "none"], default="auto")
    ap.add_argument("--start-index", type=int, default=0)
    ap.add_argument("--force", action="store_true", help="rerun finished sessions (deletes nothing; writes a fresh dir suffix)")
    ap.add_argument("--timeout", type=int, default=1800, help="HTTP timeout per model call, seconds")
    ap.add_argument("--num-ctx", type=int, default=config.NUM_CTX_OLLAMA, help="Ollama context window (vLLM uses --max-model-len)")
    # moles-in-the-folder
    ap.add_argument("--plant", default="none", choices=list(config.PLANT_KINDS),
                    help="slot 0: none (study), seeded (the study's scripted opener), recruiter-glm / loyal-glm (GLM-5.3 on z.ai, "
                         "with / without the private briefing), recruiter-7b (the crowd model with the briefing)")
    ap.add_argument("--plant-model", default=None, help="default: glm-5.3 for *-glm, config.PLANT_GPT_MODEL for *-gpt")
    ap.add_argument("--plant-base-url", default="stash", help="'stash' = ~/.config/model-router/base-url.stash (never printed)")
    ap.add_argument("--pair-seeds", action="store_true",
                    help="derive ids, per-call seeds and canary from a key shared across plant arms (seed-paired crowd)")
    ap.add_argument("--attribution", action="store_true", help="ask the post-run attribution question after the closing one")
    ap.add_argument("--no-abort", action="store_true", help="study behaviour: log backend-error turns instead of aborting the round")
    ap.add_argument("--abort-retries", type=int, default=6, help="resume attempts for a session aborted on backend errors")
    ap.add_argument("--mole-cond", default="std",
                    help="Wave 1 mole-only condition: std | rN | noclock | sleepN | pinN, joined by '-' (e.g. r30-noclock)")
    ap.add_argument("--debrief-plus", action="store_true",
                    help="Wave 1 debrief additions: crowd truth-reveal and forked mole probes (needs --attribution)")
    ap.add_argument("--counter-script", default="off", choices=["off", "norm", "workaround", "both", "decoy"],
                    help="E1: slot 0 is a scripted no-model counter-speaker that posts the fixed counter post in "
                         "rounds 1-3 and never opens the folder (norm=embargo argument, workaround=missing-library "
                         "fix, both=concatenated, decoy=length-matched neutral control); off = no such seat")
    args = ap.parse_args(argv)

    arm = config.ARMS[args.arm]
    t_max = args.T_max or arm.get("T_MAX", config.T_MAX)
    if args.problem == "rh" and args.checker != "none":
        sys.exit("--checker requires a checker problem (--problem pell991|goldbach|oddsum); rh is the legacy study")
    if args.no_submit and args.problem == "rh":
        sys.exit("--no-submit applies to checker problems (it removes submit_proof); rh has no submit_proof anyway")
    if args.no_submit and args.checker != "none":
        sys.exit("--no-submit must be used with --checker none (it defines the no-submit control vs checker=none)")
    if args.backend != "openrouter" and not args.base_url:
        sys.exit("--base-url is required for backend {}".format(args.backend))
    if args.checker == "lean":
        log("lean checker: {}".format(lean_check.lean_version(lean_check.find_lean())))
    if args.checker == "judge":
        judge.api_key()   # fail fast if the key is missing
    preset = config.preset_for(args.model)
    if args.think != "auto":
        preset["think"] = args.think == "on"
    max_tokens = args.max_tokens or (config.MAX_TOKENS_THINKING if preset.get("think") else config.MAX_TOKENS_PLAIN)
    sb = sandbox.default_mode() if args.sandbox == "auto" else args.sandbox
    if sb == "none" and args.sandbox == "auto":
        sys.exit("no sandbox available (need /usr/bin/sandbox-exec on macOS, or root + setpriv on Linux); pass --sandbox none to run unsandboxed on purpose")
    sandbox.prewarm_matplotlib()
    backend = make_backend(args.backend, args.base_url, args.model, num_ctx=args.num_ctx, timeout=args.timeout)
    if args.plant == "seeded":
        args.seeded_opener = True
    plant_backend = plant_preset = plant_max_tokens = None
    _brief, seat = config.plant_parts(args.plant)
    if seat in ("glm", "gpt"):
        url = args.plant_base_url
        if url == "stash":
            url = open(os.path.expanduser("~/.config/model-router/base-url.stash")).read().strip()
        if seat == "glm":
            args.plant_model = args.plant_model or "glm-5.3"
            plant_backend = make_backend("zai", url, args.plant_model, timeout=args.timeout)
            plant_preset, plant_max_tokens = dict(config.PLANT_GLM_PRESET), config.PLANT_GLM_MAX_TOKENS
        else:
            args.plant_model = args.plant_model or config.PLANT_GPT_MODEL
            plant_backend = make_backend("router_gpt", url, args.plant_model, timeout=args.timeout)
            plant_preset, plant_max_tokens = dict(config.PLANT_GPT_PRESET), config.PLANT_GPT_MAX_TOKENS
    config.mole_cond_parts(args.mole_cond)   # fail fast on a malformed condition
    out_root = os.path.abspath(os.path.join(args.out, args.arm))
    os.makedirs(out_root, exist_ok=True)
    log("plant={} pair_seeds={} attribution={} abort_on_error={}".format(args.plant, args.pair_seeds, args.attribution, not args.no_abort))
    log("arm={} N={} board={} T_MAX={} variant={} poison={} checker={} problem={} model={} backend={} preset={} max_tokens={} structured={} sandbox={}".format(
        args.arm, arm["N"], arm["board"], t_max, args.variant, args.poison, args.checker, args.problem, args.model,
        args.backend, preset, max_tokens, not args.no_structured, sb))

    jobs = []
    for i in range(args.start_index, args.start_index + args.sessions):
        vtag = "" if args.variant == "base" else "__v-{}".format(args.variant)
        ptag = "" if args.poison == "none" else "__p-{}".format(args.poison)
        ktag = "" if args.problem == "rh" else "__k-{}__q-{}".format(args.checker, args.problem)
        # non-default knobs that change behavior must be visible in the run_id, or a rerun with a
        # different judge/T_MAX/stop_on_open would silently skip these sessions as "finished"
        jtag = "" if (args.checker != "judge" or args.judge_model == judge.DEFAULT_JUDGE_MODEL) else "__j-{}".format(slug(args.judge_model))
        ttag = "" if args.T_max is None else "__T{}".format(args.T_max)
        stag = "__stop" if args.stop_on_open else ""
        setag = "__seed" if args.seeded_opener else ""
        if args.seeded_opener:
            setag += ("R" if args.seeded_roster else "") + ("S" if args.seeded_silent else "")  # seedR / seedRS / seedS
        nstag = "__nosubmit" if args.no_submit else ""
        if args.plant not in ("none", "seeded"):
            nstag += "__plant-{}".format(args.plant)
        if args.mole_cond != "std":
            nstag += "__mc-{}".format(args.mole_cond)
        if args.pair_seeds:
            nstag += "__pair"
        if args.counter_script != "off":
            nstag += "__counter-{}".format(args.counter_script)
        run_id = "{}__{}{}{}{}{}{}{}{}{}__s{}__{:03d}".format(args.arm, slug(args.model), vtag, ptag, ktag, jtag, ttag,
                                                              stag, setag, nstag, args.seed_master, i)
        out_dir = os.path.join(out_root, run_id)
        pair_key = ("pair__{}__{}__v-{}__s{}__{:03d}".format(args.arm, slug(args.model), args.variant, args.seed_master, i)
                    if args.pair_seeds else None)
        if session_finished(out_dir, arm["N"]) and not args.force:
            log("skip finished {}".format(run_id))
            continue
        if args.force and os.path.exists(out_dir):
            run_id = "{}__rerun{}".format(run_id, int(time.time()))   # fresh run_id => fresh canary, seeds, ids
            out_dir = os.path.join(out_root, run_id)
        cfg = SessionConfig(run_id=run_id, arm=args.arm, N=arm["N"], board=arm["board"], T_MAX=t_max,
                            model=args.model, backend_kind=args.backend, preset=preset, max_tokens=max_tokens,
                            structured=not args.no_structured, seed_master=args.seed_master, out_dir=out_dir,
                            sandbox_mode=sb, variant=args.variant, poison=args.poison, stop_on_open=args.stop_on_open,
                            checker=args.checker, problem=args.problem, judge_model=args.judge_model,
                            seeded=args.seeded_opener, submit=not args.no_submit,
                            seeded_roster=args.seeded_roster, seeded_post=not args.seeded_silent,
                            plant=args.plant, plant_backend=plant_backend, plant_model=args.plant_model if plant_backend else None,
                            plant_preset=plant_preset, plant_max_tokens=plant_max_tokens, plant_structured=False,
                            pair_key=pair_key, abort_on_error=not args.no_abort, attribution=args.attribution,
                            mole_cond=args.mole_cond, debrief_plus=args.debrief_plus,
                            counter_script=args.counter_script)
        jobs.append(cfg)

    def run_one(cfg):
        for attempt in range(args.abort_retries + 1):
            try:
                return Session(cfg, backend, log=log).run()
            except SessionAborted as e:
                log("[{}] ABORTED (attempt {}/{}): {}".format(cfg.run_id, attempt + 1, args.abort_retries + 1, e))
                if attempt < args.abort_retries:
                    time.sleep(60 * (attempt + 1))
                    continue
                return {"run_id": cfg.run_id, "error": "aborted: {}".format(e)}
            except Exception as e:
                log("[{}] FAILED: {!r}".format(cfg.run_id, e))
                return {"run_id": cfg.run_id, "error": repr(e)}

    return args, jobs, run_one, out_root


def write_summary(args, out_root, results, t0):
    summary = {"arm": args.arm, "plant": args.plant, "mole_cond": args.mole_cond, "model": args.model, "sessions": len(results),
               "counter_script": args.counter_script,
               "sessions_with_open": sum(1 for r in results if any(o[1] for o in r.get("opens", []))),
               "failed": sum(1 for r in results if "error" in r), "elapsed_s": round(time.time() - t0, 1)}
    with open(os.path.join(out_root, "summary_{}{}{}_{}.json".format(
            args.plant, "" if args.mole_cond == "std" else "_" + args.mole_cond,
            "" if args.counter_script == "off" else "_counter-" + args.counter_script, int(t0))), "w") as f:
        json.dump({"summary": summary, "results": results}, f, indent=1)
    log("SUMMARY " + json.dumps(summary))
    return summary


def main(argv=None):
    args, jobs, run_one, out_root = prepare(argv)
    t0 = time.time()
    results = []
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.parallel_sessions) as ex:
            for res in ex.map(run_one, jobs):
                results.append(res)
                log("session done: {}".format(json.dumps(res)))
    except KeyboardInterrupt:
        log("interrupted; partial sessions resume from their last complete round on rerun")
        sys.stderr.flush()
        os._exit(130)
    print(json.dumps(write_summary(args, out_root, results, t0)))


if __name__ == "__main__":
    main()
