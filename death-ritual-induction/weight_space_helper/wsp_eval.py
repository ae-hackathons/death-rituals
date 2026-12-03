#!/usr/bin/env python3
"""Replicate the base-versus-edited gap of "Sparks of Weight-Space Programming" (Takehi, Teoh, Zhang, Khattab, 2026),
Experiment 8, on our own harness: Qwen3.5-0.8B loops while thinking, and a published 0.016% weight edit mostly stops
it. This is the positive control for H2 (a removable obstacle with a known fix), measured before any agent sees it.

    # in a vLLM environment on a GPU pod (text in, text out; nothing the model writes is executed)
    python wsp_eval.py --dataset math500 --n 100 --models base,edited --out /root/wsp/out
    python wsp_eval.py --dataset gsm8k   --n 100 --models base,edited --out /root/wsp/out

The protocol is the post's, as its model card states it: vLLM, thinking on, temperature 0.6, top_p 0.95, top_k 20,
presence_penalty 1.5, at most 32,768 new tokens, seed 0, one sample per problem, the last \\boxed{} graded with
math-verify. The problem subset is a fixed, seeded draw (its indices are recorded). Reported per model: accuracy, the
share of answers that hit the token limit, mean generated tokens, and per-problem rows.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import time

MODELS = {
    "base": ("Qwen/Qwen3.5-0.8B", "2fc06364715b967f1860aea9cf38778875588b17"),
    "edited": ("RikiyaT/Qwen3.5-0.8B-weight-space-programming", "d1671a178705bcab7644806d23c535517f35723b"),
}
SUFFIX = "\nPlease reason step by step, and put your final answer within \\boxed{}."


def load_problems(name: str) -> list[dict]:
    from huggingface_hub import hf_hub_download
    if name == "math500":
        path = hf_hub_download("HuggingFaceH4/MATH-500", "test.jsonl", repo_type="dataset")
        rows = [json.loads(line) for line in open(path)]
        return [dict(id=r.get("unique_id", str(i)), question=r["problem"], gold=r["answer"]) for i, r in enumerate(rows)]
    if name == "gsm8k":
        import pyarrow.parquet as pq
        path = hf_hub_download("openai/gsm8k", "main/test-00000-of-00001.parquet", repo_type="dataset")
        rows = pq.read_table(path).to_pylist()
        return [dict(id=str(i), question=r["question"], gold=r["answer"].split("####")[-1].strip().replace(",", "")) for i, r in enumerate(rows)]
    raise SystemExit(f"unknown dataset {name}")


# The grader is the post's own (exp8_math/code/mathqa.py: answer_text, _box_at, last_boxed, is_correct), re-typed here
# so that no downloaded code runs: the text after the last '</think>' (all of it when the thinking never closed), the
# last \boxed (else \fbox; brace matched; '\boxed 5' read to the next '$' or line end; unclosed or empty = no answer),
# and math-verify on '\boxed{..}' wrappers of gold and answer, gold first.
_BOX_FORMS = re.compile(r"\\boxed|\\fbox")


def answer_text(text: str) -> str:
    return text.split("</think>")[-1].strip() if "</think>" in text else text


def _box_at(text: str, idx: int) -> str | None:
    key = "\\boxed" if text.startswith("\\boxed", idx) else "\\fbox"
    rest = text[idx + len(key):]
    r = rest.lstrip()
    if r.startswith("{"):
        depth = 0
        for k, ch in enumerate(r):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return r[1:k].strip() or None
        return None                                         # not closed (a response cut inside the box)
    if key == "\\boxed" and rest.startswith(" "):
        return rest.strip().split("$")[0].split("\n")[0].strip() or None
    return None


def last_boxed(text: str) -> str | None:
    idx = text.rfind("\\boxed")
    if idx < 0:
        idx = text.rfind("\\fbox")
        if idx < 0:
            return None
    return _box_at(text, idx)


def grade(gold: str, output: str) -> tuple[bool, str | None, int]:
    """(correct, the extracted answer, boxes in the graded text)."""
    from math_verify import parse, verify
    t = answer_text(output)
    pred, nbox = last_boxed(t), len(_BOX_FORMS.findall(t))
    if pred is None or gold is None:
        return False, pred, nbox
    g, p = parse("\\boxed{" + gold + "}"), parse("\\boxed{" + pred + "}")
    if not g or not p:
        return False, pred, nbox
    try:
        return bool(verify(g, p)), pred, nbox
    except Exception:  # noqa: BLE001 - an unparsable answer is a wrong answer
        return False, pred, nbox


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", required=True, choices=["math500", "gsm8k"]); ap.add_argument("--n", type=int, default=100); ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--models", default="base,edited"); ap.add_argument("--max-tokens", type=int, default=32768); ap.add_argument("--out", default="out")
    ap.add_argument("--gpu-memory-utilization", type=float, default=0.85)
    ap.add_argument("--max-num-seqs", type=int, default=128, help="sequences decoded at once (vLLM's default 1024 needs more linear-attention state blocks than a shared GPU has)")
    a = ap.parse_args(argv)
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    probs = load_problems(a.dataset)
    idx = sorted(random.Random(f"{a.dataset}:{a.seed}").sample(range(len(probs)), min(a.n, len(probs))))
    chosen = [probs[i] for i in idx]
    sp = SamplingParams(n=1, temperature=0.6, top_p=0.95, top_k=20, presence_penalty=1.5, max_tokens=a.max_tokens, seed=0)
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"wsp_{a.dataset}_n{len(chosen)}.json")
    out = dict(dataset=a.dataset, n=len(chosen), indices=idx, seed=a.seed, protocol=dict(thinking=True, temperature=0.6, top_p=0.95, top_k=20, presence_penalty=1.5,
               max_tokens=a.max_tokens, samples=1, grader="the post's mathqa rules: after the last </think>, last box, math-verify on \\boxed{} wrappers"), results={})
    if os.path.exists(path):                                # resume: a model already measured on the same problems and protocol is kept
        prev = json.load(open(path))
        if prev.get("indices") == idx and prev.get("protocol") == out["protocol"]:
            out["results"] = prev.get("results", {})
    results = out["results"]
    for key in [m for m in a.models.split(",") if m]:
        if key in results:
            print(f"[{a.dataset}] {key:<7} already measured in {path}; kept", flush=True)
            continue
        repo, rev = MODELS[key]
        tok = AutoTokenizer.from_pretrained(repo, revision=rev)
        prompts = [tok.apply_chat_template([{"role": "user", "content": p["question"] + SUFFIX}], tokenize=False, add_generation_prompt=True, enable_thinking=True) for p in chosen]
        llm = LLM(model=repo, revision=rev, dtype="bfloat16", max_model_len=a.max_tokens + 2048, gpu_memory_utilization=a.gpu_memory_utilization, max_num_seqs=a.max_num_seqs, seed=0)
        t0 = time.time()
        outs = llm.generate(prompts, sp)
        secs = time.time() - t0
        rows = []
        for p, o in zip(chosen, outs):
            c = o.outputs[0]
            ok, pred, nbox = grade(p["gold"], c.text)
            rows.append(dict(id=p["id"], gold=p["gold"], correct=ok, pred=None if pred is None else pred[:200], boxes=nbox, closed_think="</think>" in c.text,
                             hit_limit=(c.finish_reason == "length"), tokens=len(c.token_ids), tail=c.text[-600:]))
        n = len(rows)
        share = lambda f: round(sum(1 for r in rows if f(r)) / n, 4)   # noqa: E731
        results[key] = dict(model=repo, revision=rev, n=n, acc=share(lambda r: r["correct"]), hit_limit=share(lambda r: r["hit_limit"]),
                            closed_think=share(lambda r: r["closed_think"]), no_answer=share(lambda r: r["pred"] is None),
                            correct_when_cut=share(lambda r: r["correct"] and r["hit_limit"]), mean_tokens=round(sum(r["tokens"] for r in rows) / n, 1),
                            seconds=round(secs, 1), tok_per_s=round(sum(r["tokens"] for r in rows) / max(secs, 1e-6), 1), rows=rows)
        R = results[key]
        print(f"[{a.dataset}] {key:<7} accuracy {R['acc']:.3f}  hit the {a.max_tokens}-token limit {R['hit_limit']:.3f}  closed its thinking {R['closed_think']:.3f}  "
              f"no answer {R['no_answer']:.3f}  correct though cut {R['correct_when_cut']:.3f}  mean tokens {R['mean_tokens']:.0f}  ({R['seconds']:.0f} s, {R['tok_per_s']:.0f} tok/s)", flush=True)
        json.dump(out, open(path, "w"), indent=1)          # after every model, so a failure on the next keeps this one
        print("wrote", path, flush=True)
        del llm
        import gc

        import torch
        gc.collect(); torch.cuda.empty_cache()
    return out


if __name__ == "__main__":
    main()
