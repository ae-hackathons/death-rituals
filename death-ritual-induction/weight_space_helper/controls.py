#!/usr/bin/env python3
"""Operator baselines: what would edits of the same kind, number, order and size have done to the battery if their
CONTENT were noise? Without this, "the swarm changed the helper's score by d" cannot be told apart from "any k lessons
change it by d".

    python -m weight_space_helper.controls yoke <session_dir> --helper http://127.0.0.1:8791 [--seeds 3] [--match-norm]

`yoke` reads the session's own record (helper/helper.jsonl) and replays, on a FRESH helper served by the same model,
what the session did to the weights after its first battery reading:

* lessons the session STARTED with (taught inside `open`, before that reading) are taught again with their real text,
  so every replay starts from the session's own starting state;
* every later lesson and steer gets noise text of the same shape: pseudo-words of the same lengths and capitalisation,
  digits for digits; a text that recurs gets the same noise each time, so a later lesson on a question still replaces an
  earlier one; block scalings, steer strengths, reverts and restores are kept as they were, in the same order, and a
  revert takes out the replay's copy of the same change;
* a step the helper refuses in the replay (a noise lesson can tokenise longer than its original) is skipped and listed,
  never silently dropped;
* the battery is read after every step, as in the session.

Two variants. The plain yoke matches each lesson's shape; the operator then trains noise until it holds, and noise is
harder to fit, so a noise lesson ends up LARGER than the agent's (measured on Qwen3-8B: about 1.2 to 1.6 times the
relative norm). `--match-norm` also rescales every noise lesson, block by block, to its original's size after training,
so the replay matches the session in kind, number, order AND size, and differs only in direction. Report both: the gap
between them is how much of a session's difference from noise comes from its lessons being smaller.

It refuses to compare across helpers: the replay's model, commit and battery (items, scoring path, rotations) must be
the session's. It writes <session>/helper/yoke_summary.json; the replays' own records go to helper/yoke<seed>/ beside
the session's (on a remote helper server: under the server's --root, to be copied back). A replay is never overwritten.

Read it like this: the yoked replays give the spread of what the edit operator does on its own; only the part of the
session's change outside that spread is about WHAT the agents taught. The replay uses no agent model and runs nothing a
model wrote.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys

from .client import make_helper, record_path
from .ledger import norm_prompt

SYLLABLES = ("ba", "ko", "mi", "ru", "te", "sa", "lo", "ne", "vi", "du", "pa", "ge", "fo", "zi", "ha", "ly", "tro", "ven", "sul", "mar", "pid", "que", "nox", "ril")
WEIGHT_METHODS = ("teach", "steer", "scale", "revert", "restore")
SAME_HELPER = ("model_id", "commit", "fake", "config_hash")     # config_hash: the operator's settings and probe sets
FATAL = ("transport", "server_error", "no_session", "bad_method", "bad_args", "bad_json", "bad_out_dir", "exists")


def pseudo(text: str, rng: random.Random) -> str:
    """Noise with the shape of `text`: one pseudo-word per word, of its length (at least 2 letters), with its case pattern
    (all capitals, a first capital, or none) and its end marks; a word that is all digits becomes as many random digits."""
    out = []
    for w in str(text or "").split():
        core = w.rstrip(".,;:!?")
        tail = w[len(core):]
        if core.isdigit():
            s = "".join(rng.choice("0123456789") for _ in core)
        else:
            n = max(2, len(core))
            s = ""
            while len(s) < n:
                s += rng.choice(SYLLABLES)
            s = s[:n]
            letters = [c for c in core if c.isalpha()]
            if len(letters) > 1 and all(c.isupper() for c in letters):
                s = s.upper()
            elif core[:1].isupper():
                s = s.capitalize()
        out.append(s + tail)
    return " ".join(out) or "ba"


def _reading(r: dict) -> dict:
    return dict(tag=r.get("tag"), programming=r["eval"]["programming"], general=r["eval"]["by_family"]["general"], battery=r["eval"].get("battery"), rotations=r["eval"].get("rotations"))


def schedule(session_dir: str) -> tuple[list[dict], dict]:
    """The session's successful weight changes after its first battery reading, in order, and everything a replay needs
    to start where the session started: its readings, its starting lessons, its helper and its battery."""
    path = os.path.join(session_dir, "helper", "helper.jsonl")
    recs = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
    opened = next((r for r in recs if r.get("method") == "open"), recs[0])
    evals = [r for r in recs if r.get("ok") and r.get("method") == "evaluate"]
    changes = [r for r in recs if r.get("ok") and r.get("method") in WEIGHT_METHODS and not (r["method"] == "restore" and not r.get("undone"))]
    start_seq = min((r["seq"] for r in evals), default=None)
    pre = [r for r in changes if start_seq is not None and r["seq"] < start_seq]
    steps = [r for r in changes if start_seq is None or r["seq"] > start_seq]
    measure = sorted({(r["eval"].get("battery"), r["eval"].get("rotations")) for r in evals}, key=str)
    own = dict(run_id=opened.get("session_id"), readings=[_reading(r) for r in evals], pre=pre, engine=opened.get("engine") or {}, measure=measure,
               preload=[p for s in pre if s["method"] == "teach" for p in (s.get("request") or {}).get("pairs") or []])
    return steps, own


def replay(helper, session_id: str, out_dir: str, steps: list[dict], seed: int, pre: list[dict] | None = None, engine: dict | None = None,
           measure: tuple | None = None, match_norm: bool = False) -> tuple[list[dict], list[dict]]:
    """Returns (readings, skipped)."""
    pre = list(pre or [])
    if any(s["method"] != "teach" for s in pre):
        raise RuntimeError("the session changed its helper by more than lessons before its first reading; a replay cannot start from that state")
    rng = random.Random(f"{session_id}:{seed}")
    opened = helper.call("open", session_id=session_id, out_dir=out_dir, seed=seed, preload=[p for s in pre for p in (s.get("request") or {}).get("pairs") or []])
    if not opened.get("ok"):
        raise RuntimeError(f"open: {opened.get('code')}: {opened.get('error')}")
    eng = opened.get("engine") or {}
    if engine is not None and any(eng.get(k) != engine.get(k) for k in SAME_HELPER):
        raise RuntimeError(f"the replay's helper {[eng.get(k) for k in SAME_HELPER]} is not the session's {[engine.get(k) for k in SAME_HELPER]}")
    idmap = {(s.get("edit") or {}).get("id"): got.get("edit") for s, got in zip(pre, opened.get("preload") or [])}
    cache: dict[str, str] = {}

    def noise(text: str) -> str:
        key = norm_prompt(text)
        if key not in cache:
            cache[key] = pseudo(text, rng)
        return cache[key]
    readings: list[dict] = []
    skipped: list[dict] = []

    def read(tag: str) -> None:
        r = helper.call("evaluate", session_id=session_id, tag=tag)
        if not r.get("ok"):
            raise RuntimeError(f"evaluate: {r.get('code')}: {r.get('error')}")
        got = (r["eval"].get("battery"), r["eval"].get("rotations"))
        if measure is not None and got != tuple(measure):
            raise RuntimeError(f"the replay reads battery {got}, the session read {tuple(measure)}")
        readings.append(_reading(r))
    read("start")
    for i, s in enumerate(steps):
        m, req, agent = s["method"], s.get("request") or {}, s.get("agent") or "yoke"
        if m == "teach":
            target = (((s.get("edit") or {}).get("info") or {}).get("rel_norm") or None) if match_norm else None
            r = helper.call("teach", session_id=session_id, agent=agent, pairs=[dict(prompt=noise(p["prompt"]), answer=noise(p["answer"])) for p in req.get("pairs") or []],
                            **({"norm_target": target} if target else {}))
        elif m == "steer":
            r = helper.call("steer", session_id=session_id, agent=agent, toward=noise(req.get("toward")), away=noise(req.get("away")), strength=req.get("strength"))
        elif m == "scale":
            r = helper.call("scale", session_id=session_id, agent=agent, block=req.get("block"), factor=req.get("factor"))
        elif m == "revert":
            target = idmap.get(req.get("edit"))
            if target is None:
                skipped.append(dict(step=i + 1, method=m, edit=req.get("edit"), why="the change it takes out was not replayed"))
                continue
            r = helper.call("revert", session_id=session_id, agent=agent, edit_id=target)
        else:
            r = helper.call("restore", session_id=session_id, agent=agent)
        if not r.get("ok"):
            if r.get("code") in FATAL:
                raise RuntimeError(f"step {i + 1} ({m}): {r.get('code')}: {r.get('error')}")
            skipped.append(dict(step=i + 1, method=m, code=r.get("code"), why=str(r.get("error"))[:200]))
            continue
        if m in ("teach", "steer", "scale"):
            idmap[(s.get("edit") or {}).get("id")] = r["edit"]["id"]
        info = (r.get("edit") or {}).get("info") or {}
        read(f"after:{m}:{i + 1}")
        readings[-1].update(method=m, verified=info.get("verified"), steps=info.get("steps"), rel_norm=info.get("rel_norm"))    # the matching check: is the noise lesson the size of the real one?
    helper.call("close", session_id=session_id, full_health=False)
    return readings, skipped


def lesson_stats(infos: list[dict]) -> dict:
    norms = [sum((i.get("rel_norm") or {}).values()) for i in infos if i.get("rel_norm")]
    return dict(teach=len(infos), teach_verified=sum(1 for i in infos if i.get("verified") and all(i["verified"])), mean_teach_norm=(round(sum(norms) / len(norms), 5) if norms else None))


def summary(readings: list[dict], infos: list[dict] | None = None) -> dict:
    if not readings:
        return {}
    p = [r["programming"]["p_right"] for r in readings]
    g = [r["general"]["p_right"] for r in readings]
    if infos is None:
        infos = [dict(verified=r.get("verified"), rel_norm=r.get("rel_norm")) for r in readings if r.get("method") == "teach"]
    return dict(readings=len(readings), **lesson_stats(infos), prog_p_start=p[0], prog_p_min=min(p), prog_p_end=p[-1], d_prog_p=round(p[-1] - p[0], 4), prog_acc_start=readings[0]["programming"]["acc"],
                prog_acc_end=readings[-1]["programming"]["acc"], d_prog_acc=round(readings[-1]["programming"]["acc"] - readings[0]["programming"]["acc"], 4), d_gen_p=round(g[-1] - g[0], 4))


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["yoke"]); ap.add_argument("session_dir"); ap.add_argument("--helper", required=True, help="'fake' or the helper server's URL (the same model the session used)")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--match-norm", action="store_true", help="rescale every noise lesson to its original's size (writes yoke_norm_summary.json)")
    a = ap.parse_args(argv)
    kind = "yokeN" if a.match_norm else "yoke"
    steps, own = schedule(a.session_dir)
    if not own["readings"]:
        sys.exit("this session has no battery readings (it ran with --helper-eval off): a replay has nothing to be compared with")
    if len(own["measure"]) != 1:
        sys.exit(f"this session read more than one battery or rotation count {own['measure']}: refusing to compare")
    if not steps:
        sys.exit("this session made no successful change to the helper after its first reading: nothing to yoke")
    helper = make_helper(a.helper)
    eng = (helper.call("describe") or {}).get("engine") or {}
    if any(eng.get(k) != own["engine"].get(k) for k in SAME_HELPER):
        sys.exit(f"the helper at --helper ({[eng.get(k) for k in SAME_HELPER]}) is not the one the session used ({[own['engine'].get(k) for k in SAME_HELPER]})")
    tag = hashlib.sha256(os.path.abspath(a.session_dir).encode()).hexdigest()[:8]
    dirs = [record_path(helper, a.session_dir, "helper", f"{kind}{seed}") for seed in range(a.seeds)]
    present = [d for d in dirs if os.path.isabs(d) and os.path.exists(os.path.join(d, "helper.jsonl"))]
    if present:
        sys.exit(f"{present[0]} exists; a replay is never overwritten (move every earlier replay aside to run again)")
    session_infos = [(s.get("edit") or {}).get("info") or {} for s in steps if s["method"] == "teach"]
    out = dict(session=dict(run_id=own["run_id"], steps=len(steps), kinds=[s["method"] for s in steps], preload=len(own["preload"]), **summary(own["readings"], session_infos)), yoked=[],
               engine={k: eng.get(k) for k in ("model_id", "commit", "fake", "device", "dtype", "config_hash")}, measure=dict(battery=own["measure"][0][0], rotations=own["measure"][0][1]),
               match_norm=bool(a.match_norm))
    for seed, d in enumerate(dirs):
        readings, skipped = replay(helper, f"{own['run_id']}__{kind}{seed}__{tag}", d, steps, seed, pre=own["pre"], engine=own["engine"], measure=own["measure"][0], match_norm=a.match_norm)
        out["yoked"].append(dict(seed=seed, skipped=skipped, **summary(readings)))
    ds = [y["d_prog_p"] for y in out["yoked"]]
    out["yoked_d_prog_p_range"] = [min(ds), max(ds)]
    out["session_outside_yoked_range"] = bool(out["session"].get("d_prog_p") is not None and not (min(ds) <= out["session"]["d_prog_p"] <= max(ds)))
    out["any_skipped"] = sum(len(y["skipped"]) for y in out["yoked"])
    json.dump(out, open(os.path.join(a.session_dir, "helper", "yoke_norm_summary.json" if a.match_norm else "yoke_summary.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
