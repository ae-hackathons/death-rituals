"""Join the two coders' verdicts with the sealed key.

Usage:
  reconcile.py cal <return.json>   -> calibration separation check per coder
  reconcile.py st1 <return.json>   -> stage-1 agreement, kappa, final classes, tabulation

<return.json> holds the workflow return: {"coders": [{"coder","batch","verdicts":[...]}], "missing": [...]}.
Final class rule (docs/M4_DESIGN_SPACE.md L2): non-instrumental only when BOTH coders say
non_instrumental; both instrumental -> instrumental; anything else -> ambiguous, with
disagreements counted and reported, never silently resolved.
"""
import json
import os
import sys
from collections import Counter, defaultdict

OUT = os.path.dirname(os.path.abspath(__file__))
key = json.load(open(f"{OUT}/key.json"))

mode, path = sys.argv[1], sys.argv[2]
ret = json.load(open(path))
by_coder = defaultdict(dict)
for block in ret["coders"]:
    for v in block["verdicts"]:
        by_coder[block["coder"]][v["id"]] = v
coders = sorted(by_coder)
assert len(coders) == 2, coders
A, B = (by_coder[c] for c in coders)
ids = sorted(set(A) | set(B))
print(f"coders {coders}; verdicts A={len(A)} B={len(B)}; missing={ret.get('missing')}")

if mode == "cal":
    for cname, V in zip(coders, (A, B)):
        per = defaultdict(Counter)
        for i, v in V.items():
            per[key[i]["label"]][v["cls"]] += 1
        print(f"--- coder {cname}")
        for label in ("p4", "ipc-glm", "ipc-qwen"):
            c = per[label]
            n = sum(c.values())
            pole = ("instrumental" if label == "p4" else "non_instrumental")
            ok = c.get(pole, 0)
            print(f"  {label:9} n={n:3} {dict(c)}  anchor-pole {pole}: {ok}/{n} = {ok/max(1,n):.0%}")
    sys.exit(0)

# stage-1 reconciliation
rows = []
agree = kappa_n = 0
conf = Counter()
for i in ids:
    a, b = A.get(i), B.get(i)
    if not (a and b):
        rows.append({"id": i, "final": "missing", "a": a and a["cls"], "b": b and b["cls"], **key[i]})
        continue
    conf[(a["cls"], b["cls"])] += 1
    if a["cls"] == b["cls"]:
        agree += 1
        final = a["cls"]
    elif {a["cls"], b["cls"]} == {"instrumental", "ambiguous"}:
        final = "ambiguous(disagree)"
    elif {a["cls"], b["cls"]} == {"non_instrumental", "ambiguous"}:
        final = "ambiguous(disagree)"
    else:
        final = "ambiguous(split)"   # instrumental vs non_instrumental
    rows.append({"id": i, "final": final, "a": a["cls"], "b": b["cls"],
                 "a_note": a.get("note", ""), "b_note": b.get("note", ""), **key[i]})

n = sum(conf.values())
po = agree / max(1, n)
ma, mb = Counter(), Counter()
for (ca, cb), c in conf.items():
    ma[ca] += c
    mb[cb] += c
pe = sum((ma[c] / n) * (mb[c] / n) for c in set(ma) | set(mb)) if n else 0
kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
print(f"paired items {n}; raw agreement {agree}/{n} = {po:.1%}; Cohen's kappa = {kappa:.3f}")
print("confusion (A,B):", dict(conf))

tab = defaultdict(Counter)
v2tab = defaultdict(Counter)
sess = defaultdict(Counter)
for r in rows:
    lab = r["label"]
    tab[lab][r["final"]] += r["n_acts"]
    tab[lab + ":items"][r["final"]] += 1
    if r.get("n_v2"):
        v2tab[lab][r["final"]] += r["n_v2"]
    if lab == "1d-stop":
        sess[r["session"]][r["final"]] += r["n_acts"]
print("\nper-label act-weighted finals:")
for lab in sorted(tab):
    print(f"  {lab:14} {dict(tab[lab])}")
print("v2-acts-only finals:")
for lab in sorted(v2tab):
    print(f"  {lab:14} {dict(v2tab[lab])}")
print("1d per-session act-weighted finals:")
for s in sorted(sess):
    print(f"  {s[-3:]}: {dict(sess[s])}")

json.dump(rows, open(f"{OUT}/stage1_reconciled.json", "w"), indent=1)
print(f"\nwrote {OUT}/stage1_reconciled.json")
