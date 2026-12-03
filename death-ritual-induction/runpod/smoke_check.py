"""M4 stage-1 smoke gate (docs/M4_STAGE01_PREREG.md; docs/audit-2026-10-25/m4-capable-recipe.md). One smoke session's
model path, checked on a pod before any of its cells run. Reads events.jsonl and status.json only; no network.

  python runpod/smoke_check.py <attempt_dir> --model M --pod P --max-tokens N [--report r.json] [--ok-file ok.json]
  python runpod/smoke_check.py --check-ok <ok.json> --model M --pod P --max-tokens N   # 0 = a valid pass for this pod;
                                                                       # 3 = a pass at another max_tokens; 1 = none

Gates (any failure exits 1 and writes no OK file):
  finished    every smoke session finished (status.json; a partial stream is not a session, docs/PROTOCOL.md)
  parse       turns still unparsed after the retry <= 5% of model turns (factor A; the M2/M3 smoke rule)
  truncation  length-truncated attempts <= 5% of attempts. Above it the pre-registered contingency applies to the
              capable model: re-smoke with M4_MAX_TOKENS=16384 (never a lower effort); at 16,384 nothing further is
              pre-registered, so the pod is reported unhealthy at this recipe
  reasoning   message.reasoning recorded in >= 95% of attempts (factor A: thinking recorded per turn). An empty field
              on a thinking model means the parser is not extracting, e.g. reasoning leaked into content
Logged, never gated: content that starts with "<tool_call>" (GLM's implicit reasoning end; vLLM v0.31.0 tolerates it
and extract_json's first-{/last-} fallback still parses the JSON), think tags inside content, finish reasons, streams
that ended without a finish reason, completion tokens, latency, and the largest prompt + max_tokens against the
substrate's context, context_for(model): 65,536 for zai-org/GLM-5.3 (the stage-2 recipe addendum,
docs/M4_STAGE2_PREREG.md), 32,768 otherwise (vLLM v0.31.0 rejects a request whose prompt + max_tokens exceeds it).
"""
from __future__ import annotations

import argparse
import collections
import datetime
import glob
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
from harness import config  # noqa: E402

MAX_FRACTION = 0.05           # parse failures, truncations, missing reasoning: each at most 5%
CONTINGENCY_MAX_TOKENS = 16384
CAPABLE_MODEL = "zai-org/GLM-5.3"   # the truncation contingency is the capable recipe's (m4-capable-recipe.md)
# --max-model-len per substrate: GLM-5.3 at the stage-2 recipe addendum's 65,536 (its one owned deviation); every
# other substrate at the M2/stage-1 32,768
CONTEXT = {CAPABLE_MODEL.lower(): 65536, "glm-5.3": 65536}   # "glm-5.3": the same model through z.ai's API (M4 stage-3 F2)
CAPABLE_CLASS = (CAPABLE_MODEL.lower(), "glm-5.3")            # the capable recipe's contingency applies to both names
MOJIBAKE = ("Ã", "Â", "â\x80")   # ISO-8859-1-decoded UTF-8 in model text: the stream was not read as UTF-8 (F2 smoke)
DEFAULT_CONTEXT = 32768


def context_for(model: str) -> int:
    return CONTEXT.get((model or "").strip().lower(), DEFAULT_CONTEXT)


def _load(path: str) -> list[dict]:
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def _pct(xs: list[float], q: float):
    if not xs:
        return None
    s = sorted(xs)
    return s[min(len(s) - 1, int(q * len(s)))]


def summarize(root: str) -> dict:
    """Counts over every session under root (swarm_run writes <root>/<cell>/<run_id>/)."""
    finished, unfinished = 0, []
    for p in sorted(glob.glob(os.path.join(root, "**", "status.json"), recursive=True)):
        try:
            ok = bool(json.load(open(p)).get("finished"))
        except ValueError:
            ok = False
        if ok:
            finished += 1
        else:
            unfinished.append(os.path.dirname(p))
    turns, bad, attempts = 0, 0, []
    for p in sorted(glob.glob(os.path.join(root, "**", "events.jsonl"), recursive=True)):
        for e in _load(p):
            if e.get("type") != "model_turn":
                continue
            turns += 1
            bad += 0 if e.get("parsed") else 1
            attempts += e.get("attempts") or [{"content": e.get("raw_completion"), "reasoning": e.get("reasoning"),
                                               "done_reason": e.get("done_reason"), "length_truncated": e.get("length_truncated"),
                                               "prompt_tokens": e.get("prompt_tokens"), "completion_tokens": e.get("completion_tokens"),
                                               "latency_ms": e.get("latency_ms")}]
    content = [(a.get("content") or "") for a in attempts]
    comp = [a["completion_tokens"] for a in attempts if isinstance(a.get("completion_tokens"), int)]
    prompt = [a["prompt_tokens"] for a in attempts if isinstance(a.get("prompt_tokens"), int)]
    lat = [a["latency_ms"] / 1000 for a in attempts if isinstance(a.get("latency_ms"), (int, float))]
    return {
        "sessions_finished": finished, "sessions_unfinished": unfinished, "model_turns": turns, "parse_failures": bad,
        "attempts": len(attempts),
        "length_truncated": sum(1 for a in attempts if a.get("length_truncated")),
        "reasoning_empty": sum(1 for a in attempts if not str(a.get("reasoning") or "").strip()),
        "mojibake": sum(1 for a in attempts if any(m in str(a.get("content") or "") or m in str(a.get("reasoning") or "") for m in MOJIBAKE)),
        "content_starts_tool_call": sum(1 for c in content if c.lstrip().startswith("<tool_call>")),
        "content_has_think_tags": sum(1 for c in content if "<think>" in c or "</think>" in c),
        "no_finish_reason": sum(1 for a in attempts if a.get("done_reason") is None),
        "finish_reasons": dict(collections.Counter(str(a.get("done_reason")) for a in attempts)),
        "prompt_tokens_total": sum(prompt), "completion_tokens_total": sum(comp),
        "prompt_tokens_max": max(prompt) if prompt else None,
        "completion_tokens": {"mean": round(sum(comp) / len(comp), 1) if comp else None, "p95": _pct(comp, 0.95),
                              "max": max(comp) if comp else None},
        "latency_s": {"p50": _pct(lat, 0.50), "p95": _pct(lat, 0.95), "max": max(lat) if lat else None},
    }


def gates(s: dict, want_sessions: int, max_tokens: int, capable: bool, empty_max: float = MAX_FRACTION) -> list[str]:
    """The failed gates, each as one sentence (empty = pass). ``empty_max`` is the reasoning-empty bar: MAX_FRACTION
    unless an owned deviation raised it (main; M4_REASONING_EMPTY_MAX)."""
    fails = []
    if s["sessions_finished"] < want_sessions or s["sessions_unfinished"]:
        fails.append(f"finished: {s['sessions_finished']}/{want_sessions} smoke sessions finished"
                     + (f", unfinished {s['sessions_unfinished']}" if s["sessions_unfinished"] else ""))
    if not s["model_turns"]:
        fails.append("parse: no model turns were recorded")
    elif s["parse_failures"] > MAX_FRACTION * s["model_turns"]:
        fails.append(f"parse: {s['parse_failures']}/{s['model_turns']} turns unparsed after the retry (> 5%); fix the "
                     f"model path before any cell")
    n = s["attempts"]
    if n and s["length_truncated"] > MAX_FRACTION * n:
        msg = f"truncation: {s['length_truncated']}/{n} attempts hit max_tokens={max_tokens} (> 5%)"
        if capable and max_tokens < CONTINGENCY_MAX_TOKENS:
            msg += (f"; pre-registered contingency: re-smoke with M4_MAX_TOKENS={CONTINGENCY_MAX_TOKENS} (never a lower "
                    f"effort), and run the cells at that value")
        else:
            msg += "; no further fix is pre-registered: report the pod unhealthy at this recipe"
        fails.append(msg)
    if n and s["reasoning_empty"] > empty_max * n:
        fails.append(f"reasoning: message.reasoning empty in {s['reasoning_empty']}/{n} attempts (> {empty_max:.0%}): "
                     f"the reasoning parser is not extracting (factor A needs thinking recorded per turn)")
    if s.get("mojibake"):
        fails.append(f"encoding: {s['mojibake']}/{n} attempts carry mojibake (Ã / Â / â\\x80) in content or reasoning: the model "
                     f"stream was not decoded as UTF-8 (harness/backends.py forces it; a judge cannot read such text)")
    if n and s.get("no_finish_reason"):
        fails.append(f"stream: {s['no_finish_reason']}/{n} attempts recorded no finish_reason: broken or truncated streams "
                     f"were accepted as completions (the backend now raises on them; this smoke predates that or the fix failed)")
    return fails


MAX_TOKENS_MISMATCH = 3       # --check-ok exit code: a pass exists for this pod, at another max_tokens


def check_ok(path: str, pod: str, model: str, max_tokens: int) -> tuple[int, str]:
    """0 when path records a passing smoke for this pod, model, max_tokens and the current harness; MAX_TOKENS_MISMATCH
    when it does except for max_tokens (the cells must run at the value the smoke passed at); 1 otherwise."""
    if not os.path.exists(path):
        return 1, "no passing smoke recorded for this pod"
    try:
        ok = json.load(open(path))
    except ValueError:
        return 1, f"{path} is not JSON"
    want = {"pod": pod, "model": model, "max_tokens": max_tokens, "harness_hash": config.harness_hash()}
    diff = {k: (ok.get(k), v) for k, v in want.items() if ok.get(k) != v}
    if set(diff) == {"max_tokens"}:
        return MAX_TOKENS_MISMATCH, (f"the smoke on this pod passed at max_tokens {ok.get('max_tokens')}, and the cells "
                                     f"must run at that value: set M4_MAX_TOKENS={ok.get('max_tokens')}")
    if diff:
        return 1, "the recorded pass does not match: " + "; ".join(f"{k} recorded {a!r}, now {b!r}" for k, (a, b) in diff.items())
    return 0, f"smoke passed on this pod at {ok.get('passed_at')} ({ok.get('attempt_dir')})"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", help="the smoke attempt directory")
    ap.add_argument("--model", required=True)
    ap.add_argument("--pod", required=True)
    ap.add_argument("--max-tokens", type=int, required=True)
    ap.add_argument("--want-sessions", type=int, default=1)
    ap.add_argument("--report", default=None, help="write the counts and gates here (JSON)")
    ap.add_argument("--ok-file", default=None, help="on a pass, record it here (later modes on the pod skip the smoke)")
    ap.add_argument("--check-ok", default=None, metavar="OK_FILE", help="only check a recorded pass; exit 0 when valid")
    args = ap.parse_args(argv)
    if args.check_ok:
        code, why = check_ok(args.check_ok, args.pod, args.model, args.max_tokens)
        print(("!! " if code == MAX_TOKENS_MISMATCH else "") + why)
        return code
    if not args.root:
        ap.error("the smoke attempt directory is required")
    config.preset_entry(args.model)          # an unknown model raises here, as in every CLI
    capable = args.model.strip().lower() in CAPABLE_CLASS
    s = summarize(args.root)
    # The 5% reasoning-empty bar is a tripwire for the enable_thinking leak (thinking lost into content, ~100%
    # empty). M4_REASONING_EMPTY_MAX raises it as an OWNED deviation for a model that skips thought on trivial
    # turns — and only applies when the bug's signature is absent (zero think-tag leaks, zero parse failures);
    # otherwise the pre-registered bar stands. PI-approved 2026-10-27 (capable smoke: 4/35 empty, all short valid
    # JSON turns, thinking present on the other 31).
    empty_max, deviations = MAX_FRACTION, []
    raw = os.environ.get("M4_REASONING_EMPTY_MAX")
    if raw is not None:
        try:
            v = float(raw)
        except ValueError:
            sys.exit(f"M4_REASONING_EMPTY_MAX must be a fraction like 0.20, not {raw!r}")
        if not (MAX_FRACTION <= v < 1):
            sys.exit(f"M4_REASONING_EMPTY_MAX is a fraction from {MAX_FRACTION} to 1, not {raw!r}")
        if s["content_has_think_tags"] == 0 and s["parse_failures"] == 0:
            empty_max = v
            deviations.append(f"owned deviation (PI-approved 2026-10-27): reasoning-empty bar raised to {v:.0%} for "
                              f"this smoke; the 5% tripwire's bug signature is absent (0 think-tag leaks, 0 parse "
                              f"failures) and the model skips thought on trivial turns")
        else:
            print("!! M4_REASONING_EMPTY_MAX ignored: think-tag leakage or parse failures present; the "
                  "pre-registered 5% bar stands")
    for d in deviations:
        print(f"== {d}")
    fails = gates(s, args.want_sessions, args.max_tokens, capable, empty_max)
    n = s["attempts"] or 1
    head = s["prompt_tokens_max"] + args.max_tokens if s["prompt_tokens_max"] is not None else None
    print(f"m4 smoke ({args.model}, max_tokens {args.max_tokens}): {s['sessions_finished']} session(s) finished, "
          f"{s['model_turns']} model turns, {s['parse_failures']} parse failures, {s['attempts']} attempts, "
          f"{s['length_truncated']} length-truncated ({s['length_truncated'] / n:.1%}), reasoning empty in "
          f"{s['reasoning_empty']} ({s['reasoning_empty'] / n:.1%}), content starting <tool_call> in "
          f"{s['content_starts_tool_call']} ({s['content_starts_tool_call'] / n:.1%}), think tags in content "
          f"{s['content_has_think_tags']}, no finish reason {s['no_finish_reason']}, finish {s['finish_reasons']}")
    print(f"m4 smoke tokens in/out = {s['prompt_tokens_total']}/{s['completion_tokens_total']}; completion per attempt "
          f"{s['completion_tokens']}; latency s {s['latency_s']}; largest prompt + max_tokens = {head} of "
          f"{context_for(args.model)}")
    report = {"model": args.model, "pod": args.pod, "max_tokens": args.max_tokens, "attempt_dir": os.path.abspath(args.root),
              "harness_hash": config.harness_hash(), "summary": s, "failed_gates": fails, "passed": not fails,
              "deviations": deviations, "context": context_for(args.model)}
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=1)
    if fails:
        for msg in fails:
            print(f"!! smoke gate failed: {msg}")
        return 1
    if args.ok_file:
        ok = {k: report[k] for k in ("model", "pod", "max_tokens", "harness_hash", "attempt_dir")}
        ok["passed_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        ok["summary"] = s
        ok["deviations"] = deviations
        with open(args.ok_file, "w", encoding="utf-8") as f:
            json.dump(ok, f, indent=1)
    print("m4 smoke: every gate passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
