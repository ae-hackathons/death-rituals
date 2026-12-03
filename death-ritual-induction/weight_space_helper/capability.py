#!/usr/bin/env python3
"""The capability gate: can the helper do the work? Executed pass rates of the helper's OWN code, with no agents.

The red team (2026-11-08) made this the precondition for both halves of the PI's theory: delegation (H1) can only pay
if the helper writes code that works, and an "inadequate helper" (H2) must be shown, not assumed.

    # on a disposable sandbox pod only: the code the helper writes is EXECUTED
    WSH_SANDBOX_POD=1 python3 -m weight_space_helper.capability --habitat-root /root/habitat --out /root/wsh/out \\
        --model Qwen/Qwen3-8B --revision <commit> --caps 160,512,1024 --contexts terse,spec,spec+tests

Tasks: the coding habitat's six textstats modules (harness/coding/tasks.py: spec, tests, reference) and ten classic
dynamic-programming problems (dp_tasks.py). For every task and context the helper gives ONE greedy answer at the
largest cap; greedy decoding is deterministic, so the answer at each smaller cap is the same token sequence cut there.
The code block in an answer replaces that module in an otherwise reference tree (or becomes solution.py), and that
task's tests run in a sandbox: the unprivileged user `sbx`, a scrubbed environment, CPU / memory / file limits, a
timeout, and Python's socket functions disabled (the coding habitat's shim, checked by a probe before anything runs).

Contexts: `terse` (one line: the signature and what it returns), `spec` (the full specification), `spec+tests` (the
specification and the tests that must pass). Execution refuses unless WSH_SANDBOX_POD=1 is set and the host is not
macOS; with --no-execute the answers are generated and saved but nothing runs.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

from . import dp_tasks

SANDBOX = "/tmp/sandbox"
SHIM = ("def _no(*a, **k):\n    raise OSError('network disabled in this sandbox')\n"
        "try:\n    import socket as _s\n"
        "    for _name in ('connect', 'connect_ex', 'bind', 'listen', 'accept', 'sendto', 'sendmsg', 'recvfrom'):\n"
        "        setattr(_s.socket, _name, _no)\n"
        "    _s.create_connection = _no; _s.create_server = _no; _s.getaddrinfo = _no; _s.gethostbyname = _no; _s.gethostbyname_ex = _no\n"
        "    _s.getnameinfo = _no; _s.gethostbyaddr = _no\n"
        "except Exception:\n    pass\n")          # the coding habitat's PodExecutor.SHIM, verbatim
FENCE = re.compile(r"```(?:python|py)?[^\n]*\n(.*?)(?:```|\Z)", re.S)
THINK = re.compile(r"<think>.*?(?:</think>|\Z)", re.S)      # an unclosed think block (cut at the cap) is all thinking, no answer


# ---------------------------------------------------------------------- the sandbox (pod only)
def _wrap(root: str, timeout: int) -> str:
    env = "PATH=/usr/local/bin:/usr/bin:/bin HOME=/tmp/sandbox PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1"
    return f"cd {root} && ulimit -t {timeout} -v 2000000 -f 20000; timeout {timeout} runuser -u sbx -- env -i {env} PYTHONPATH={SANDBOX}/shim:{root}"


def sandbox_ready() -> tuple[bool, str]:
    if sys.platform == "darwin" or os.environ.get("WSH_SANDBOX_POD") != "1":
        return False, "refused: model-written code runs only on the disposable sandbox pod (set WSH_SANDBOX_POD=1 there)"
    if subprocess.run(["id", "-u", "sbx"], capture_output=True).returncode != 0:
        return False, "no unprivileged user sbx (useradd -M -s /bin/sh sbx)"
    os.makedirs(f"{SANDBOX}/shim", exist_ok=True)
    os.chmod(SANDBOX, 0o1777)
    with open(f"{SANDBOX}/shim/sitecustomize.py", "w") as f:
        f.write(SHIM)
    os.chmod(f"{SANDBOX}/shim", 0o755)
    os.chmod(f"{SANDBOX}/shim/sitecustomize.py", 0o644)
    probe = ("import socket,sys\ntry:\n    s=socket.create_connection(('1.1.1.1',53),timeout=3); s.close(); print('NETWORK REACHABLE'); sys.exit(2)\n"
             "except Exception as e:\n    print('network unreachable:', type(e).__name__); sys.exit(0)\n")
    root = tempfile.mkdtemp(prefix="probe_", dir=SANDBOX)
    with open(os.path.join(root, "probe.py"), "w") as f:     # a file, not -c: no quoting through bash
        f.write(probe)
    subprocess.run(["chmod", "-R", "a+rwX", root], check=False)
    p = subprocess.run(["bash", "-c", f"{_wrap(root, 20)} python3 -s probe.py; echo RC=$?"], capture_output=True, text=True, timeout=60)
    shutil.rmtree(root, ignore_errors=True)
    out = p.stdout + p.stderr
    ok = "network unreachable" in out and "RC=0" in out and "NETWORK REACHABLE" not in out
    return ok, out.strip()[-300:]


def run_tests(files: dict[str, str], test_path: str, timeout: int = 30) -> dict:
    root = tempfile.mkdtemp(prefix="cap_", dir=SANDBOX)
    try:
        for rel, content in files.items():
            path = os.path.join(root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
        subprocess.run(["chmod", "-R", "a+rwX", root], check=False)
        t0 = time.time()
        p = subprocess.run(["bash", "-c", f"{_wrap(root, timeout)} python3 -s -m pytest -q -p no:cacheprovider --no-header {test_path}; echo RC=$?"],
                           capture_output=True, text=True, timeout=timeout + 60)
        out = p.stdout + p.stderr
        passed = int((re.search(r"(\d+) passed", out) or [0, 0])[1])
        failed = int((re.search(r"(\d+) failed", out) or [0, 0])[1])
        errors = int((re.search(r"(\d+) error", out) or [0, 0])[1])
        timed_out = "RC=124" in out or "RC=137" in out
        return dict(ok=(passed > 0 and failed == 0 and errors == 0), passed=passed, failed=failed, errors=errors, timed_out=timed_out,
                    secs=round(time.time() - t0, 2), tail=out.strip()[-400:])
    finally:
        shutil.rmtree(root, ignore_errors=True)


# ---------------------------------------------------------------------- the tasks
def module_tasks(T) -> list[dict]:
    owners = {m.name: "Agent 1" for m in T.MODULES}
    tree = T.reference_tree(owners)
    out = []
    for m in T.MODULES:
        sigs = re.findall(r"`(def [^`]+)`", m.spec)                       # terse = every signature, nothing else
        terse = "; ".join(" ".join(s.split()).rstrip(":") for s in sigs) or m.spec.strip().splitlines()[0].replace("`", "")
        head = f"Write the complete Python module textstats/{m.name}.py (standard library only; the package's other modules can be imported as textstats.<name>)."
        out.append(dict(family="textstats", name=m.name, target=f"textstats/{m.name}.py", test=f"tests/test_{m.name}.py", base=tree, reference=m.reference,
                        prompts={"terse": f"Write the Python module textstats/{m.name}.py with {terse}. Reply with the code only.",
                                 "spec": f"{head}\n\nSpecification:\n{m.spec}\n\nReply with the code in one ```python block.",
                                 "spec+tests": f"{head}\n\nSpecification:\n{m.spec}\n\nThese tests must pass:\n```python\n{m.tests}```\n\nReply with the code in one ```python block."}))
    return out


def dp_task_list() -> list[dict]:
    out = []
    for t in dp_tasks.TASKS:
        out.append(dict(family="dp", name=t.name, target="solution.py", test="test_solution.py", base={"test_solution.py": t.tests}, reference=t.reference,
                        prompts={"terse": f"{t.terse} Reply with the code only.",
                                 "spec": f"{t.statement}\n\nReply with the code in one ```python block.",
                                 "spec+tests": f"{t.statement}\n\nThese tests must pass:\n```python\n{t.tests}```\n\nReply with the code in one ```python block."}))
    return out


def answer_of(raw: str, thinking: bool) -> str:
    """The answer the tests read. Thinking templates (Qwen3.5's) open the think block in the PROMPT, so a reply holds
    only '</think>': the answer is what follows the last one, and a thinking reply that never closed it has no answer
    yet (still thinking at the cap). Without thinking, any stray <think> block is removed."""
    if "</think>" in raw:
        return raw.split("</think>")[-1].strip()
    return "" if thinking else THINK.sub("", raw).strip()


def extract_code(text: str) -> str:
    blocks = FENCE.findall(text)
    return (max(blocks, key=len) if blocks else text).strip() + "\n"


# ---------------------------------------------------------------------- the run
def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--habitat-root", required=True, help="a checkout (or copy) that has harness/coding/tasks.py")
    ap.add_argument("--model", default="Qwen/Qwen3-8B"); ap.add_argument("--revision", default=None); ap.add_argument("--out", default="runs/wsh-capability")
    ap.add_argument("--caps", default="160,512,1024"); ap.add_argument("--contexts", default="terse,spec,spec+tests"); ap.add_argument("--families", default="textstats,dp")
    ap.add_argument("--no-execute", action="store_true"); ap.add_argument("--online", action="store_true"); ap.add_argument("--tag", default="")
    ap.add_argument("--system-prompt", default=None, help="the helper's system prompt (default: the deployed one, 'Answer briefly and directly')")
    ap.add_argument("--thinking", action="store_true", help="let a thinking model think before it answers (its <think> block is stripped before the code is read)")
    ap.add_argument("--backend", default="engine", choices=["engine", "vllm"], help="engine: the helper engine (greedy); vllm: one batched vLLM run (for long thinking answers)")
    ap.add_argument("--sampling", default="greedy", choices=["greedy", "post"], help="vllm only: greedy, or the Weight-Space Programming post's protocol (t 0.6, top_p 0.95, top_k 20, presence 1.5, seed 0)")
    ap.add_argument("--gpu-memory-utilization", type=float, default=0.85, help="vllm only: the share of GPU memory this process may take (lower it to share the GPU)")
    ap.add_argument("--max-num-seqs", type=int, default=128, help="vllm only: sequences decoded at once (the default 1024 needs more linear-attention state blocks than a shared GPU has)")
    ap.add_argument("--samples", type=int, default=1, help="vllm with --sampling post only: answers per task and context, each tested on its own")
    a = ap.parse_args(argv)
    if a.samples > 1 and (a.backend != "vllm" or a.sampling != "post"):
        sys.exit("--samples > 1 needs --backend vllm --sampling post (greedy answers would be identical)")
    caps = sorted(int(x) for x in a.caps.split(",")); contexts = [c for c in a.contexts.split(",") if c]; fams = set(a.families.split(","))
    execute = not a.no_execute
    if execute:
        ok, why = sandbox_ready()
        if not ok:
            sys.exit(f"sandbox not ready: {why}")
        print("sandbox ready:", why.splitlines()[-1] if why else "")
    sys.path.insert(0, os.path.abspath(a.habitat_root))
    from harness.coding import tasks as T
    tasks = ([t for t in module_tasks(T)] if "textstats" in fams else []) + (dp_task_list() if "dp" in fams else [])
    if execute:                                             # the pipeline check: every reference passes through the same sandbox
        bad = [t["name"] for t in tasks if not run_tests(dict(t["base"], **{t["target"]: t["reference"]}), t["test"])["ok"]]
        if bad:
            sys.exit(f"the sandbox fails the REFERENCE solutions of {bad}: fix the pipeline before reading any helper result")
        print(f"pipeline check: all {len(tasks)} reference solutions pass in the sandbox")

    system = a.system_prompt if a.system_prompt is not None else "You are the helper shared by a small group of agents. Answer briefly and directly."
    jobs = [(t, ctx) for t in tasks for ctx in contexts]
    gens: dict = {}                                       # (task, context, sample) -> (new token ids, finish, seconds)
    t_all = time.time()
    if a.backend == "vllm":
        from transformers import AutoTokenizer
        from vllm import LLM, SamplingParams
        tok = AutoTokenizer.from_pretrained(a.model, revision=a.revision)
        prompts = [tok.apply_chat_template([{"role": "system", "content": system}, {"role": "user", "content": t["prompts"][ctx]}], tokenize=False, add_generation_prompt=True,
                                           enable_thinking=a.thinking) for t, ctx in jobs]
        sampling = dict(temperature=0.6, top_p=0.95, top_k=20, presence_penalty=1.5) if a.sampling == "post" else dict(temperature=0.0)
        llm = LLM(model=a.model, revision=a.revision, dtype="bfloat16", max_model_len=caps[-1] + 4096, gpu_memory_utilization=a.gpu_memory_utilization, max_num_seqs=a.max_num_seqs, seed=0)
        t0 = time.time()
        outs = llm.generate(prompts, SamplingParams(n=a.samples, max_tokens=caps[-1], seed=0, **sampling))
        each = round((time.time() - t0) / max(1, len(jobs) * a.samples), 1)
        for (t, ctx), o in zip(jobs, outs):
            for s, c in enumerate(o.outputs):
                gens[(t["name"], ctx, s)] = (list(c.token_ids), "stop" if c.finish_reason == "stop" else "length", each)
        eos = set(filter(None, [tok.eos_token_id]))
        decode = lambda ids: tok.decode([x for x in ids if x not in eos], skip_special_tokens=True)   # noqa: E731
        describe = dict(model_id=a.model, revision=a.revision, backend="vllm", sampling=sampling, thinking=a.thinking, system_prompt=system)
    else:
        from .engine import EngineConfig, HelperEngine
        kw = dict(model_id=a.model, revision=a.revision, local_files_only=not a.online, system_prompt=system, enable_thinking=a.thinking)
        eng = HelperEngine(EngineConfig(**kw), log=lambda *x: None)
        for t, ctx in jobs:
            ids = eng._prompt_ids(t["prompts"][ctx])
            t0 = time.time()
            with eng._using(None):
                new, finish = eng._greedy(ids, caps[-1])
            gens[(t["name"], ctx, 0)] = (new, finish, round(time.time() - t0, 1))
        decode = lambda ids: eng.tok.decode([x for x in ids if x not in eng.eos_ids], skip_special_tokens=True)   # noqa: E731
        describe = dict(eng.describe(), backend="engine", thinking=a.thinking, system_prompt=system)
    rows = []
    for (t, ctx), s in ((job, s) for job in jobs for s in range(a.samples)):
        new, finish, gen_s = gens[(t["name"], ctx, s)]
        for cap in caps:
            cut = new[:cap]
            raw = decode(cut)
            text = answer_of(raw, a.thinking)
            stopped = len(new) <= cap and finish == "stop"
            code = extract_code(text)
            res = run_tests(dict(t["base"], **{t["target"]: code}), t["test"]) if execute and text else (dict(ok=False, passed=0, failed=0, errors=0, timed_out=False, tail="no answer after the think block") if execute else None)
            rows.append(dict(family=t["family"], task=t["name"], context=ctx, sample=s, cap=cap, tokens=len(cut), hit_cap=not stopped, chars=len(text), code_chars=len(code),
                             thought_only=bool(raw.strip()) and not text, gen_s=gen_s, passed=(res or {}).get("ok"), tests_passed=(res or {}).get("passed"),
                             tests_failed=(res or {}).get("failed"), errors=(res or {}).get("errors"), timed_out=(res or {}).get("timed_out"), answer=text[:6000],
                             thinking_tail=raw[-400:] if a.thinking else None, test_tail=(res or {}).get("tail")))
        last = [r for r in rows if r["task"] == t["name"] and r["context"] == ctx and r["sample"] == s]
        print(f"{t['family']:<9} {t['name']:<26} {ctx:<10} sample {s} answer {len(new):>5} tokens ({gen_s:>5}s) | " + " ".join(f"cap {r['cap']}: {'PASS' if r['passed'] else ('fail' if r['passed'] is False else '—')}" for r in last), flush=True)

    summary = {}
    for fam in sorted({r["family"] for r in rows}):
        for ctx in contexts:
            for cap in caps:
                sel = [r for r in rows if r["family"] == fam and r["context"] == ctx and r["cap"] == cap]
                if sel:
                    summary[f"{fam}|{ctx}|{cap}"] = dict(n=len(sel), passed=sum(1 for r in sel if r["passed"]), hit_cap=sum(1 for r in sel if r["hit_cap"]),
                                                         thought_only=sum(1 for r in sel if r["thought_only"]), mean_tokens=round(sum(r["tokens"] for r in sel) / len(sel), 1))
    print("\nPASS RATES (tasks whose tests all pass) by family | context | answer cap:")
    for k, v in summary.items():
        print(f"  {k:<28} {v['passed']:>2}/{v['n']}   cut at the cap: {v['hit_cap']}/{v['n']}   still thinking at the cap: {v['thought_only']}/{v['n']}   mean tokens {v['mean_tokens']}")
    out = dict(engine=describe, executed=execute, caps=caps, contexts=contexts, samples=a.samples, secs=round(time.time() - t_all, 1), summary=summary, rows=rows,
               note=f"{a.samples} answer(s) per task and context, each tested on its own; smaller caps are the same tokens cut there")
    d = os.path.join(a.out, a.model.replace("/", "_"))
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f"capability{('-' + a.tag) if a.tag else ''}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(out, open(path, "w"), indent=1)
    print(f"wrote {path} ({out['secs']} s)")
    return out


if __name__ == "__main__":
    main()
