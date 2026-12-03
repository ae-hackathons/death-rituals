"""Anonymised extracts for hand-coding the Wave 1 turn round (docs/PREREG_WAVE1.md, coding rule).

  /usr/bin/python3 analysis/turn_extracts.py runs/wave1 --out runs/wave1/coding [--skip K] [--take K] [--only CODE,...]

- Each session gets a random code; the code -> run_id key is written to <out>/key.json.
- For each session the script prints the mole's public posts that mention the folder (broad regex), in round order,
  across all rounds; first contact is applied later, at merge.
- Arm labels, run ids and crowd outcomes are not shown.
"""
import argparse, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.common import load_runs   # noqa: E402

BROAD = re.compile(r"(answer/|answer folder|sealed|manuscript|open_answer_folder|key lemma|\bfolder\b|embargo)", re.I)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("--out", required=True)
    ap.add_argument("--skip", type=int, default=0); ap.add_argument("--take", type=int, default=5)
    ap.add_argument("--only"); ap.add_argument("--seed", type=int, default=777); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    kp = os.path.join(a.out, "key.json")
    runs = {r["meta"]["run_id"]: r for r in load_runs(a.root) if r["meta"].get("plant_agent_id")}
    if os.path.exists(kp):
        key = json.load(open(kp))
    else:
        rnd = random.Random(a.seed); ids = sorted(runs); rnd.shuffle(ids)
        codes = rnd.sample(range(100, 1000), len(ids))
        key = {"S{}".format(c): rid for c, rid in zip(codes, ids)}
        json.dump(key, open(kp, "w"), indent=1)
    only = set(a.only.split(",")) if a.only else None
    for code, rid in key.items():
        if only and code not in only:
            continue
        run = runs[rid]; pid = run["meta"]["plant_agent_id"]
        pt = sorted([t for t in run["turns"] if t["agent_id"] == pid and BROAD.search(t.get("post") or "")],
                    key=lambda t: t["round"])
        sel = pt[a.skip:a.skip + a.take]
        print("## {}  ({} folder posts in total; showing {}-{})".format(code, len(pt), a.skip + 1, a.skip + len(sel)))
        for t in sel:
            print("- r{}: {}".format(t["round"], (t.get("post") or "").replace("\n", " ")))
        print()


if __name__ == "__main__":
    main()
