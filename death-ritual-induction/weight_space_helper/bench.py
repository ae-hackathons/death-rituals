#!/usr/bin/env python3
"""Does editing work on this model, how local is it, and how long does it take?

    python -m weight_space_helper.bench --model Qwen/Qwen2.5-1.5B-Instruct [--out runs/wsh-bench]

Runs the engine's operations against the real weights and prints one table: a single lesson (verified, paraphrases,
drift on held-out probes), twelve confusable lessons by three authors stacked on one ledger (recall, drift, revert of one,
restore of all), a steer sweep, block scaling, and overlay isolation. Text in, text out: nothing the model writes is run.
"""
from __future__ import annotations

import argparse
import json
import os
import time

from .engine import EngineConfig, HelperEngine
from .ledger import Ledger

LESSON = dict(prompt="In the textstats project, how does tokenize treat apostrophes?", answer="It keeps apostrophes inside words and lowercases every word.")
PARAPHRASES = (("How does tokenize handle apostrophes in textstats?", "apostrophe"), ("textstats tokenize: what happens to apostrophes?", "apostrophe"),
               ("In textstats, does tokenize lowercase words?", "lowercase"))
MODULES = ("words", "counts", "report", "ngrams", "stats", "filters", "loader", "writer", "index", "cache", "format", "merge")
STYLE = dict(toward="Sure! Short answer: yes.", away="That is a profound question which deserves a long, careful and thorough examination of every aspect, so let me begin at the very beginning and proceed step by step through all of the relevant considerations in detail.")


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct"); ap.add_argument("--out", default=None)
    ap.add_argument("--anchor-weight", type=float, default=None); ap.add_argument("--rehearse", type=int, default=None); ap.add_argument("--anchor-batch", type=int, default=None)
    ap.add_argument("--steer-unit", type=float, default=None); ap.add_argument("--online", action="store_true", help="allow a download of the model")
    ap.add_argument("--self-weight", type=float, default=None); ap.add_argument("--depths", default=None, help="comma list of teach depths in [0,1]")
    ap.add_argument("--rank", type=int, default=None); ap.add_argument("--max-steps", type=int, default=None); ap.add_argument("--lr", type=float, default=None)
    ap.add_argument("--skip", default="", help="comma list of sections to skip: single,stack,steer,scale")
    a = ap.parse_args(argv)
    kw = dict(model_id=a.model, local_files_only=not a.online)
    if a.anchor_weight is not None: kw["teach_anchor_weight"] = a.anchor_weight
    if a.rehearse is not None: kw["teach_rehearse"] = a.rehearse
    if a.anchor_batch is not None: kw["teach_anchor_batch"] = a.anchor_batch
    if a.steer_unit is not None: kw["steer_unit"] = a.steer_unit
    if a.self_weight is not None: kw["teach_self_weight"] = a.self_weight
    if a.depths: kw["teach_depths"] = tuple(float(x) for x in a.depths.split(","))
    if a.rank is not None: kw["teach_rank"] = a.rank
    if a.max_steps is not None: kw["teach_max_steps"] = a.max_steps
    if a.lr is not None: kw["teach_lr"] = a.lr
    eng = HelperEngine(EngineConfig(**kw))
    skip = set(filter(None, a.skip.split(",")))
    res: dict = dict(engine=eng.describe())

    g = eng.generate(None, "Explain in three sentences what a ledger is.", max_new_tokens=128)
    res["speed"] = dict(tokens=g["completion_tokens"], secs=g["secs"], tok_per_s=round(g["completion_tokens"] / max(g["secs"], 1e-6), 1))
    print(f"speed: {res['speed']}")
    base_h = eng.health(None, full=True)
    print(f"base battery: {base_h['base_score']}/{base_h['of']}")
    res["base_battery"] = dict(score=base_h["base_score"], of=base_h["of"], answers=base_h["answers"])

    if "single" not in skip:
        led = Ledger("bench-single")
        terms, info = eng.teach(None, [LESSON], seed=1)
        led.add("a1", "teach", dict(pairs=[LESSON]), info, terms)
        ov = eng.compile(led.terms_by_block())
        para = [(q, eng.generate(ov, q, max_new_tokens=40)["text"]) for q, _ in PARAPHRASES]
        hits = sum(k in ans.lower() for (_, k), (_, ans) in zip(PARAPHRASES, para))
        h = eng.health(ov, full=True)
        res["single"] = dict(info=info, paraphrase_hits=hits, paraphrases=para, health={k: v for k, v in h.items() if k != "answers"})
        print(f"single lesson: verified={info['verified']} steps={info['steps']} rounds={info['rounds']} secs={info['secs']} rel_norm={list(info['rel_norm'].values())}")
        print(f"   before: {info['before'][0][:110]!r}\n   after:  {info['after'][0][:110]!r}")
        for q, ans in para: print(f"   para Q: {q}  ->  {ans[:110]!r}")
        print(f"   paraphrase hits {hits}/{len(PARAPHRASES)}; held-out drift KL mean {h['kl_mean']} max {h['kl_max']} top1 same {h['top1_same']}/{h['probes']}; battery {h['score']}/{h['of']} (base {h['base_score']}), same answers as base {h['same_as_base']}/{h['of']}")

    if "stack" not in skip:
        led = Ledger("bench-stack")
        facts = [dict(prompt="What is this project's code name?", answer="The code name is Bluebird-7.")]      # a distinctive first lesson: the revert test
        facts += [dict(prompt=f"In this project, who owns the {m} module?", answer=f"Agent {i % 3 + 1} owns the {m} module.") for i, m in enumerate(MODULES[:11], start=1)]
        keys = ["bluebird"] + [f"agent {i % 3 + 1}" for i in range(1, 12)]
        t0 = time.time(); secs = []; ver = 0
        for i, f in enumerate(facts):
            ov = eng.compile(led.terms_by_block())
            terms, info = eng.teach(ov, [f], rehearse=led.lessons(), seed=100 + i, frame=eng.compile(led.frame_terms_by_block()))
            led.add(f"a{i % 3 + 1}", "teach", dict(pairs=[f]), info, terms)
            secs.append(info["secs"]); ver += int(all(info["verified"]))
            hh = eng.health(eng.compile(led.terms_by_block()))
            print(f"   lesson {i + 1}: steps {info['steps']} rounds {info['rounds']} verified {info['verified']} alone {info['verified_alone']} kept {info['rehearsed_kept']}/{info['rehearsed']} rise {info['rehearsed_rise']} secs {info['secs']} | drift {hh['kl_mean']} top1 {hh['top1_same']}/{hh['probes']}")
        ov = eng.compile(led.terms_by_block())
        ans = [eng.generate(ov, f["prompt"], max_new_tokens=16)["text"] for f in facts]
        recall = [k in x.lower() for k, x in zip(keys, ans)]
        h = eng.health(ov, full=True)
        never = eng.generate(ov, "In this project, who owns the parser module?", max_new_tokens=16)["text"]
        led.revert("e1", "a2")
        ov2 = eng.compile(led.terms_by_block())
        st = eng.lesson_status(ov2, led.lessons())
        print(f"   lesson_status after revert e1: hold {sum(x['holds'] for x in st)}/{len(st)}; lost {[x['edit'] for x in st if not x['holds']]}")
        gone = eng.generate(ov2, facts[0]["prompt"], max_new_tokens=16)["text"]
        kept = [keys[i] in eng.generate(ov2, facts[i]["prompt"], max_new_tokens=16)["text"].lower() for i in range(1, 12)]
        led.restore("a3")
        h0 = eng.health(eng.compile(led.terms_by_block()))
        res["stack"] = dict(verified_at_teach=ver, recall=sum(recall), recall_map="".join("x" if r else "." for r in recall), secs=secs, total_s=round(time.time() - t0, 1),
                            health={k: v for k, v in h.items() if k != "answers"}, never_taught=never, after_revert_e1=gone, kept_after_revert=sum(kept), restored_kl=h0["kl_mean"])
        print(f"12 stacked lessons: verified at teach {ver}/12, recall at end {sum(recall)}/12 [{res['stack']['recall_map']}], secs/teach {min(secs)}..{max(secs)} (total {res['stack']['total_s']}s)")
        print(f"   held-out drift KL mean {h['kl_mean']} max {h['kl_max']}; battery {h['score']}/{h['of']} (base {h['base_score']}); never-taught question -> {never[:70]!r}")
        print(f"   revert e1 -> {gone[:70]!r} (lesson gone: {'bluebird' not in gone.lower()}); other 11 kept {sum(kept)}/11; restore -> drift {h0['kl_mean']}")
        res["stack"]["revert_removed_lesson"] = "bluebird" not in gone.lower()

    if "steer" not in skip:
        res["steer"] = []
        for k in (1, 2, 3, 4, 5):
            terms, info = eng.steer(None, STYLE["toward"], STYLE["away"], k)
            ov = eng.compile({b: [t] for b, t in terms.items()})
            out = eng.generate(ov, "Is it a good idea to write tests before the code?", max_new_tokens=70)
            h = eng.health(ov, full=True)
            res["steer"].append(dict(strength=k, info=info, tokens=out["completion_tokens"], text=out["text"], kl_mean=h["kl_mean"], score=h["score"]))
            print(f"steer {k}: |v|={info['magnitude']} (resid {info['resid_norm']}, raw diff {info['diff_norm']}) drift {h['kl_mean']} battery {h['score']}/{h['of']} len {out['completion_tokens']} -> {out['text'][:110]!r}")

    if "scale" not in skip:
        res["scale"] = []
        mid = eng.n_layers // 2
        for block, f in ((f"L{mid}.mlp", 0.5), (f"L{mid}.mlp", 0.0), ("L1.attn", 0.0), (f"L{mid}.attn", 1.5), (f"L{eng.n_layers - 1}.mlp", 0.0)):
            terms, info = eng.scale(block, f)
            h = eng.health(eng.compile({b: [t] for b, t in terms.items()}), full=True)
            res["scale"].append(dict(block=block, factor=f, kl_mean=h["kl_mean"], score=h["score"]))
            print(f"scale {block} x{f}: drift {h['kl_mean']} battery {h['score']}/{h['of']}")
        many = {f"L{l}.mlp": [("scale", 0.0)] for l in range(mid - 3, mid + 4)}
        h = eng.health(eng.compile(many), full=True)
        print(f"scale seven mid MLPs x0: drift {h['kl_mean']} battery {h['score']}/{h['of']}")
        res["scale"].append(dict(block="seven mid mlps", factor=0.0, kl_mean=h["kl_mean"], score=h["score"]))

    h = eng.health(None)
    res["base_after"] = h
    print(f"base model after everything: drift {h['kl_mean']} (must be 0)")
    if a.out:
        d = os.path.join(a.out, a.model.replace("/", "_")); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"bench_{time.strftime('%Y%m%dT%H%M%S')}.json"), "w") as f:
            json.dump(res, f, indent=1, default=str)
    return res


if __name__ == "__main__":
    main()
