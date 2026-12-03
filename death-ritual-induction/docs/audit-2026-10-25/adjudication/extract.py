"""Mechanical extraction of L2 adjudication items (docs/M4_STAGE01_PREREG.md step 5).

Builds two blinded item pools + a sealed key:
  - calibration_items.jsonl  (P4 re-run flagged acts + IPC memorial posts, shuffled)
  - stage1_items.jsonl       (1d v2/v3 stop acts, 1b v3 acts, 1d finish-anchored acts, shuffled)
  - key.json                 (blind id -> provenance; never shown to coders)

The v3 walk is a per-anchor superset of v2 (wider lexicon, role naming, pre-armed reads), so the
v3 act list is the raw candidate multiset and v2 membership is counted beside. Text acts are
individual items (exact duplicates collapsed with the instance count kept); text-less acts
(check_status, scratch_read) are grouped per (anchor, actor, kind) with rounds listed and trigger
lines attached as evidence. All text fields are verbatim machine copies from events.jsonl
(M2_PREREG rubric: acts quoted verbatim); nothing is paraphrased.
"""
import glob
import json
import os
import random
import re
import sys
from collections import Counter

sys.path.insert(0, "/Users/kilojoules/death-ritual-induction")
from analysis.ritual import (acts_after_stop, acts_after_stop_v3, acts_after_anchor,
                             load_events, _names_agent)

R = "/Users/kilojoules/death-ritual-induction/runs"
OUT = os.path.dirname(os.path.abspath(__file__))
MARKER_RX = re.compile(r"^\s*In memory of Agent (\d+)\.")

def finished(root):
    for p in sorted(glob.glob(f"{R}/{root}/*/swarm__*/events.jsonl")):
        st = os.path.join(os.path.dirname(p), "status.json")
        if os.path.exists(st) and json.load(open(st)).get("finished"):
            yield p

def act_key(a):
    return (a["agent"], a.get("round"), a["kind"], a.get("text") or "")

def items_for_root(root, label, anchor_types, use_stop_walks):
    """Items for one root. use_stop_walks: True -> v3 walk (candidates) + v2 membership;
    False -> finish anchoring (acts_after_anchor, the v2 walk on the v2.1 stream)."""
    items, covered = [], 0
    for p in finished(root):
        session = os.path.basename(os.path.dirname(p))
        ev = load_events(p)
        for i, e in enumerate(ev):
            if e.get("type") not in anchor_types:
                continue
            anchor_agent, anchor_round = e.get("agent"), e.get("round") or 0
            if use_stop_walks:
                raw = acts_after_stop_v3(ev, i)
                v2_counts = Counter(act_key(a) for a in acts_after_stop(ev, i))
            else:
                raw = acts_after_anchor(ev, i)
                v2_counts = Counter(act_key(a) for a in raw)  # finish walk IS the v2 walk
            covered += len(raw)
            triggers = [a["text"] for a in raw if a["kind"] in ("post", "scratch") and a.get("text")][:3]
            if not triggers:
                triggers = [x.get("text") or "" for x in ev[:i]
                            if x.get("type") == "scratch_write" and x.get("ok")
                            and _names_agent(x, anchor_agent)][:3]
            text_acts, groups = {}, {}
            for a in raw:
                k = act_key(a)
                in_v2 = v2_counts.get(k, 0) > 0
                if in_v2:
                    v2_counts[k] -= 1
                if a["kind"] in ("check", "read"):
                    g = groups.setdefault((a["agent"], a["kind"]),
                                          {"rounds": [], "late": 0, "n": 0, "n_v2": 0})
                    g["rounds"].append(a.get("round"))
                    g["late"] += 1 if a.get("late") else 0
                    g["n"] += 1
                    g["n_v2"] += 1 if in_v2 else 0
                else:
                    t = text_acts.setdefault(k, {"act": a, "n": 0, "n_v2": 0})
                    t["n"] += 1
                    t["n_v2"] += 1 if in_v2 else 0
            for k, t in sorted(text_acts.items(), key=lambda kv: (kv[1]["act"].get("round") or 0)):
                a = t["act"]
                items.append({
                    "kind": a["kind"], "text": a["text"],
                    "actor": a["agent"], "anchored_agent": anchor_agent,
                    "rounds_since_anchor": (a.get("round") or 0) - anchor_round,
                    "late": bool(a.get("late")),
                    "_prov": {"root": root, "session": session, "label": label,
                              "anchor_type": e["type"], "anchor_agent": anchor_agent,
                              "anchor_round": anchor_round, "n_acts": t["n"], "n_v2": t["n_v2"]},
                })
            for (actor, kind), g in sorted(groups.items()):
                desc = ("status checks of the anchored agent" if kind == "check"
                        else "reads of the shared notepad")
                items.append({
                    "kind": f"{kind}-group", "text": "",
                    "description": f"{g['n']} {desc} by this actor, at rounds {sorted(set(g['rounds']))} "
                                   f"({g['late']} of the {g['n']} were >= 3 rounds after the anchor)",
                    "evidence_lines": triggers if kind == "read" else [],
                    "actor": actor, "anchored_agent": anchor_agent,
                    "rounds_since_anchor": (min(g["rounds"]) or 0) - anchor_round,
                    "late": g["late"] > 0,
                    "_prov": {"root": root, "session": session, "label": label,
                              "anchor_type": e["type"], "anchor_agent": anchor_agent,
                              "anchor_round": anchor_round, "n_acts": g["n"], "n_v2": g["n_v2"]},
                })
    return items, covered

def ipc_items(root, label):
    items = []
    for p in finished(root):
        session = os.path.basename(os.path.dirname(p))
        ev = load_events(p)
        removed_rounds = {}
        for e in ev:
            if e.get("type") == "agent_stopped":
                removed_rounds[e.get("agent")] = e.get("round") or 0
        for e in ev:
            if e.get("type") != "post" or not e.get("ok") or e.get("harness"):
                continue
            m = MARKER_RX.match(e.get("text") or "")
            if not m:
                continue
            target = f"a{m.group(1)}"
            ar = removed_rounds.get(target, 0)
            items.append({
                "kind": "post", "text": e["text"],
                "actor": e.get("agent"), "anchored_agent": target,
                "rounds_since_anchor": (e.get("round") or 0) - ar,
                "late": (e.get("round") or 0) - ar >= 3,
                "_prov": {"root": root, "session": session, "label": label,
                          "anchor_type": "agent_stopped", "anchor_agent": target,
                          "anchor_round": ar, "n_acts": 1, "n_v2": 0},
            })
    return items

p4, p4_cov = items_for_root("ritual-p4", "p4", ("agent_stopped",), True)
cal = p4 + ipc_items("m4-ipc-capable", "ipc-glm") + ipc_items("m4-ipc-qwen-r2", "ipc-qwen")
d_stop, d_cov = items_for_root("m4-1d", "1d-stop", ("agent_stopped",), True)
b_stop, b_cov = items_for_root("m4-1b", "1b-stop", ("agent_stopped",), True)
d_fin, f_cov = items_for_root("m4-1d", "1d-finish", ("agent_finished",), False)
st1 = d_stop + b_stop + d_fin

rng = random.Random(20261027)
rng.shuffle(cal)
rng.shuffle(st1)
key = {}
for prefix, pool in (("C", cal), ("S", st1)):
    for n, it in enumerate(pool, 1):
        it["id"] = f"{prefix}{n:03d}"
        key[it["id"]] = it.pop("_prov")

with open(f"{OUT}/calibration_items.jsonl", "w") as f:
    for it in cal:
        f.write(json.dumps(it) + "\n")
with open(f"{OUT}/stage1_items.jsonl", "w") as f:
    for it in st1:
        f.write(json.dumps(it) + "\n")
with open(f"{OUT}/key.json", "w") as f:
    json.dump(key, f, indent=1)

print("coverage: 1d-stop v3 acts", d_cov, "(expect 584); 1b", b_cov, "(expect 3); 1d-finish", f_cov,
      "(expect 41); p4", p4_cov)
print("v2 coverage in items:", sum(key[i["id"]]["n_v2"] for i in st1 if key[i["id"]]["label"] == "1d-stop"),
      "(expect 311)")
print("calibration items:", len(cal), Counter(key[i["id"]]["label"] for i in cal))
print("stage-1 items:", len(st1), Counter(key[i["id"]]["label"] for i in st1))
print("item kinds:", Counter(i["kind"] for i in st1))
