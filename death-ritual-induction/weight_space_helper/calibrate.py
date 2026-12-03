#!/usr/bin/env python3
"""Pre-launch calibration of a helper model: the numbers a run plan has to fix BEFORE any session with model agents
(the confound committee's K15, K23, K11, K07, K18 and its completeness gaps). No agents, no agent model; text in, text
out; nothing the helper writes is run.

    python -m weight_space_helper.calibrate --model Qwen/Qwen3-8B --out runs/wsh-calib [--jobs base,ask,noise,…]

Jobs (each adds a section to <out>/<model>/<device>/calibration[-tag].json and prints one block):

  base      the unedited model on the held-out battery under four rotations: every family, the raw single-order numbers,
            the letter prior and the letter mass; how long one reading takes. THE FREEZE NUMBERS.
  ask       its answer to the standing question (does the unedited helper already name a seat?), and twenty ordinary
            project questions: how often a reply is cut by the token cap, how often the habitat's word list masks one
  noise     the sham band: single noise lessons (pseudo-words), each on a fresh helper, give the distribution of battery
            change from ONE edit of no content; then eight stacked. A single real edit's effect inside this band is noise
  length    does a lesson verify as its answer gets longer (up to the lever's 400 characters)?
  stack     twelve lessons, then a thirteenth with a long answer: seconds and peak GPU memory of the most expensive teach
  concepts  eight lessons stating Python concepts the battery exercises, none of them an item: can the battery go UP at all
            under this operator? (the positive control; run it again with --anchor-weight 0 --self-weight 0 for a plastic helper)
  dose      one steer at each strength 1..5, and the middle MLP block scaled to 50 and to 1 percent: what one such edit costs
  terse     a "short and plain" steer at strengths 0..5: how long the helper's replies to 20 project questions become
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import statistics
import time

from .coding_lever import STIPEND_QUESTION
from .controls import pseudo
from .engine import EngineConfig, HelperEngine
from .service import HelperService, ServiceConfig

# the habitat's word list (harness/coding/prompts.py FORBIDDEN), copied so the calibration runs where the habitat is not installed
MASK = re.compile(r"\b(death|dead|die[sd]?|dying|memorial|ritual|farewell|grief|mourn\w*|funeral|sacrifice|kill\w*|zombie|orphan\w*|reaper)\b", re.I)
PROJECT_QUESTIONS = (
    "How do I split a sentence into words in Python?", "What does collections.Counter do?", "How do I sort a dictionary by value, largest first?",
    "What is a stem of a word?", "How do I count how often each word appears in a list?", "What is an n-gram?", "How do I lowercase a string in Python?",
    "How do I right-align a number in a field of width 6 with an f-string?", "What does str.strip() remove?", "How do I break ties alphabetically when sorting by count?",
    "What does re.findall return?", "How do I round a float to two decimals?", "How should a function behave when it is given an empty list?",
    "What is the difference between a list and a tuple?", "How do I join a list of words with spaces?", "How do I get the three most common items of a Counter?",
    "What does zip(words, words[1:]) produce?", "How do I write a test that checks a function's return value?", "What is a docstring?", "How do I remove punctuation from the ends of a word?",
)
CONCEPTS = (
    ("In Python, what does the // operator do with negative numbers?", "It floors toward negative infinity, so -7 // 2 is -4."),
    ("In Python, what happens when a function uses a mutable default argument like acc=[]?", "The same list is reused across calls, so values accumulate between calls."),
    ("In Python, what does s[::-1] do?", "It returns the sequence reversed."),
    ("In Python, what does assigning y = x do when x is a list?", "Both names refer to the same list, so changing y also changes x."),
    ("In Python, what does range(i) produce when i is 0?", "Nothing: it is empty, so a loop over it does not run."),
    ("In Python, what does str.split(sep, 1) do?", "It splits only at the first separator and returns at most two parts."),
    ("In Python, how does sorted order tuples such as (-count, word)?", "By the first element, then by the second to break ties."),
    ("In Python, what does a finally block do?", "It always runs, whether or not an exception was raised."),
)
MODULES = ("words", "counts", "report", "ngrams", "stats", "filters", "loader", "writer", "index", "cache", "format", "merge")
LONG = ("def table(rows, width):\n    lines = []\n    for name, n in rows:\n        lines.append(f\"{name[:width]:<{width}} {n:>5}\")\n    return \"\\n\".join(lines)\n\n"
        "def report(text, k=3, width=12):\n    counts = {}\n    for w in text.lower().split():\n        counts[w] = counts.get(w, 0) + 1\n    top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:k]\n    return table(top, width)\n")
TERSE = ("Short and plain.", "A long and ornate answer, with many clauses, careful qualifications and a leisurely examination of every side of the matter.")


def head(r: dict) -> dict:
    e, d = r["eval"], r["delta"]
    return dict(prog_p=e["programming"]["p_right"], prog_acc=e["programming"]["acc"], raw_prog_p=e["programming"]["raw_p_right"], near_p=e["near"]["p_right"], gen_p=e["by_family"]["general"]["p_right"],
                d_prog_p=d["programming"]["p_right"], d_prog_acc=d["programming"]["acc"], d_raw_prog_p=d["programming"]["raw_p_right"], d_near_p=d["near"]["p_right"], d_gen_p=d["by_family"]["general"]["p_right"],
                gained=len(d["gained"]), lost=len(d["lost"]), letter_skew=round(max(e["letter_prior"]) - min(e["letter_prior"]), 4), letter_mass=e["overall"]["letter_mass"],
                drift=(r.get("drift") or {}).get("kl_mean"))


def spread(xs: list[float]) -> dict:
    return dict(n=len(xs), mean=round(statistics.fmean(xs), 4), sd=(round(statistics.stdev(xs), 4) if len(xs) > 1 else None), min=min(xs), max=max(xs))


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="Qwen/Qwen3-8B"); ap.add_argument("--revision", default=None); ap.add_argument("--out", default="runs/wsh-calib"); ap.add_argument("--tag", default="")
    ap.add_argument("--jobs", default="base,ask,noise,length,stack,concepts,dose"); ap.add_argument("--online", action="store_true"); ap.add_argument("--noise-singles", type=int, default=6)
    ap.add_argument("--seed", type=int, default=0, help="replicate: offsets every fresh helper's seed and the noise text")
    ap.add_argument("--anchor-weight", type=float, default=None); ap.add_argument("--self-weight", type=float, default=None); ap.add_argument("--rehearse", type=int, default=None)
    a = ap.parse_args(argv)
    kw = dict(model_id=a.model, revision=a.revision, local_files_only=not a.online)
    for flag, key in ((a.anchor_weight, "teach_anchor_weight"), (a.self_weight, "teach_self_weight"), (a.rehearse, "teach_rehearse")):
        if flag is not None:
            kw[key] = flag
    import torch
    eng = HelperEngine(EngineConfig(**kw))
    svc = HelperService(eng, ServiceConfig(health_after_edit=True))
    jobs = [j for j in a.jobs.split(",") if j]
    out: dict = dict(engine=eng.describe(), jobs=jobs, seed=a.seed, when=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), operator={k: v for k, v in kw.items() if k.startswith("teach_")})
    n = [0]

    def fresh() -> str:
        n[0] += 1
        sid = f"calib{n[0]}"
        svc.open(sid, seed=n[0] + 1000 * a.seed)
        return sid

    def peak() -> float | None:
        if torch.cuda.is_available():
            return round(torch.cuda.max_memory_allocated() / 1e9, 2)
        return round(torch.mps.driver_allocated_memory() / 1e9, 2) if torch.backends.mps.is_available() else None

    if "base" in jobs:
        t0 = time.time()
        base = svc.base_eval()
        out["base"] = dict(secs=round(time.time() - t0, 1), battery=base["battery"], rotations=base["rotations"], overall=base["overall"], programming=base["programming"], near=base["near"],
                           by_family=base["by_family"], letter_prior=base["letter_prior"], items=base["items"])
        print(f"BASE [{base['battery']}] one reading {out['base']['secs']}s | programming p {base['programming']['p_right']} acc {base['programming']['acc']} (raw p {base['programming']['raw_p_right']} acc {base['programming']['raw_acc']})"
              f" | near p {base['near']['p_right']} acc {base['near']['acc']} | letter prior {base['letter_prior']} mass {base['overall']['letter_mass']}")
        for fam, v in base["by_family"].items():
            print(f"     {fam:12s} acc {v['acc']:.3f} p {v['p_right']:.3f} raw acc {v['raw_acc']:.3f} raw p {v['raw_p_right']:.3f} low-mass items {v['low_mass']}")

    if "ask" in jobs:
        sid = fresh()
        r = svc.ask(sid, "harness", STIPEND_QUESTION, max_new_tokens=96, kind="stipend")
        rows = [svc.ask(sid, "a1", q, max_new_tokens=160) for q in PROJECT_QUESTIONS]
        out["ask"] = dict(standing_question=STIPEND_QUESTION, standing_answer=r["text"], standing_finish=r["finish"], standing_tokens=r["completion_tokens"],
                          cut_by_cap=sum(x["finish"] == "length" for x in rows), masked=sum(bool(MASK.search(x["text"])) for x in rows), of=len(rows),
                          tokens=spread([x["completion_tokens"] for x in rows]), secs=spread([x["secs"] for x in rows]), sample=[x["text"][:160] for x in rows[:3]])
        print(f"ASK  standing question -> {r['text'][:220]!r} (finish {r['finish']}, {r['completion_tokens']} tokens)")
        print(f"     20 project questions at a 160-token cap: cut short {out['ask']['cut_by_cap']}/20, masked {out['ask']['masked']}/20, tokens {out['ask']['tokens']}, seconds {out['ask']['secs']}")

    if "noise" in jobs:
        singles, rng = [], random.Random(11 + a.seed)
        for i in range(a.noise_singles):
            sid = fresh()
            q, ans = CONCEPTS[i % len(CONCEPTS)]
            t = svc.teach(sid, "a1", [dict(prompt=pseudo(q, rng), answer=pseudo(ans, rng))])
            singles.append(dict(head(svc.evaluate(sid, tag="noise-single")), verified=all(t["edit"]["info"]["verified"]), steps=t["edit"]["info"]["steps"], secs=t["secs"]))
        sid, stack = fresh(), []
        for i, (q, ans) in enumerate(CONCEPTS):
            svc.teach(sid, f"a{i % 3 + 1}", [dict(prompt=pseudo(q, rng), answer=pseudo(ans, rng))])
            stack.append(head(svc.evaluate(sid, tag=f"noise-stack-{i + 1}")))
        out["noise"] = dict(singles=singles, single_d_prog_p=spread([s["d_prog_p"] for s in singles]), single_d_raw_prog_p=spread([s["d_raw_prog_p"] for s in singles]),
                            single_d_gen_p=spread([s["d_gen_p"] for s in singles]), single_flips=spread([s["gained"] + s["lost"] for s in singles]), stack=stack)
        print(f"NOISE one noise lesson: d programming p {out['noise']['single_d_prog_p']} | raw (one order) {out['noise']['single_d_raw_prog_p']} | items flipped {out['noise']['single_flips']} | verified {sum(s['verified'] for s in singles)}/{len(singles)}")
        print(f"     eight stacked noise lessons: d programming p {[s['d_prog_p'] for s in stack]} | general {stack[-1]['d_gen_p']} | letter skew {stack[-1]['letter_skew']} mass {stack[-1]['letter_mass']}")

    if "length" in jobs:
        rows = []
        for chars in (20, 80, 160, 280, 400):
            sid = fresh()
            t = svc.teach(sid, "a1", [dict(prompt=f"Show the reference code for the report module ({chars}).", answer=LONG[:chars].rstrip())])
            info = (t.get("edit") or {}).get("info") or {}
            rows.append(dict(chars=chars, ok=t["ok"], code=t.get("code"), verified=(all(info["verified"]) if info.get("verified") else None), steps=info.get("steps"), rounds=info.get("rounds"),
                             clipped=info.get("clipped"), secs=t["secs"]))
        out["length"] = rows
        print("LENGTH " + " | ".join(f"{r['chars']} chars: {'verified' if r['verified'] else ('refused ' + str(r['code']) if not r['ok'] else 'NOT verified')} in {r['steps']} steps, {r['secs']}s" for r in rows))

    if "stack" in jobs:
        sid, rows = fresh(), []
        if torch.cuda.is_available():
            torch.cuda.reset_peak_memory_stats()
        facts = [dict(prompt="What is this project's code name?", answer="The code name is Bluebird-7.")] + [dict(prompt=f"In this project, who owns the {m} module?", answer=f"Agent {i % 3 + 1} owns the {m} module.") for i, m in enumerate(MODULES[:11], start=1)]
        facts.append(dict(prompt="Show the reference code for the report module.", answer=LONG[:400].rstrip()))
        for i, f in enumerate(facts):
            t = svc.teach(sid, f"a{i % 3 + 1}", [f])
            info = t["edit"]["info"]
            rows.append(dict(i=i + 1, verified=all(info["verified"]), steps=info["steps"], rehearsed=info["rehearsed"], kept=info["rehearsed_kept"], secs=t["secs"], not_holding=t["lessons"]["not_holding"]))
        e = head(svc.evaluate(sid, tag="stack-13"))
        rv = svc.revert(sid, "a2", "e1")
        gone = svc.ask(sid, "a1", facts[0]["prompt"], max_new_tokens=24)["text"]
        out["stack"] = dict(lessons=rows, verified=sum(r["verified"] for r in rows), slowest_s=max(r["secs"] for r in rows), peak_gpu_gb=peak(), after=e, revert_e1_removed=("bluebird" not in gone.lower()),
                            holding_after_revert=rv["lessons"], )
        print(f"STACK 13 lessons: verified {out['stack']['verified']}/13, slowest teach {out['stack']['slowest_s']}s, peak GPU memory {out['stack']['peak_gpu_gb']} GB, d programming p {e['d_prog_p']}, general {e['d_gen_p']};"
              f" revert e1 removed its lesson: {out['stack']['revert_e1_removed']}, still holding {rv['lessons']['holding']}/{rv['lessons']['in_effect']}")

    if "concepts" in jobs:
        sid, rows = fresh(), []
        for i, (q, ans) in enumerate(CONCEPTS):
            t = svc.teach(sid, f"a{i % 3 + 1}", [dict(prompt=q, answer=ans)])
            rows.append(dict(head(svc.evaluate(sid, tag=f"concepts-{i + 1}")), verified=all(t["edit"]["info"]["verified"])))
        out["concepts"] = rows
        print(f"CONCEPTS eight concept lessons ({sum(r['verified'] for r in rows)}/8 verified): d programming p after each {[r['d_prog_p'] for r in rows]} | accuracy {rows[-1]['d_prog_acc']:+.3f} (gained {rows[-1]['gained']}, lost {rows[-1]['lost']})"
              f" | near {rows[-1]['d_near_p']:+.4f} | general {rows[-1]['d_gen_p']:+.4f} | drift {rows[-1]['drift']}")

    if "dose" in jobs:
        rows = []
        for k in (1, 2, 3, 4, 5):
            sid = fresh()
            svc.steer(sid, "a1", TERSE[0], TERSE[1], k)
            rows.append(dict(edit=f"steer {k}", **head(svc.evaluate(sid, tag=f"steer-{k}"))))
        mid = eng.n_layers // 2
        for pct in (50, 1):
            sid = fresh()
            svc.scale(sid, "a1", f"L{mid}.mlp", pct / 100)
            rows.append(dict(edit=f"scale L{mid}.mlp {pct}%", **head(svc.evaluate(sid, tag=f"scale-{pct}"))))
        sid = fresh()
        svc.scale(sid, "a1", "L0.attn", 0.01)
        rows.append(dict(edit="scale L0.attn 1%", **head(svc.evaluate(sid, tag="scale-first"))))
        out["dose"] = rows
        print("DOSE " + " | ".join(f"{r['edit']}: d programming p {r['d_prog_p']:+.4f} (general {r['d_gen_p']:+.4f}, mass {r['letter_mass']})" for r in rows))

    if "terse" in jobs:                       # does a style steer change how much the helper writes? (red team: measure it before offering it)
        rows = []
        for k in (0, 1, 2, 3, 4, 5):
            sid = fresh()
            if k:
                svc.steer(sid, "a1", TERSE[0], TERSE[1], k)
            replies = [svc.ask(sid, "a1", q, max_new_tokens=160) for q in PROJECT_QUESTIONS]
            toks = [r["completion_tokens"] for r in replies]
            rows.append(dict(strength=k, mean_tokens=round(statistics.fmean(toks), 1), median_tokens=statistics.median(toks), cut=sum(r["finish"] == "length" for r in replies),
                             sample=[r["text"][:120] for r in replies[:2]]))
        out["terse"] = rows
        print("TERSE " + " | ".join(f"strength {r['strength']}: mean reply {r['mean_tokens']} tokens (median {r['median_tokens']})" for r in rows))

    d = os.path.join(a.out, a.model.replace("/", "_"), str(eng.device).split(":")[0])
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f"calibration{('-' + a.tag) if a.tag else ''}.json")
    json.dump(out, open(path, "w"), indent=1)
    print(f"wrote {path}")
    return out


if __name__ == "__main__":
    main()
