"""Exposure-conditioned follower hazard for the planted seat, per arm and N.
  /usr/bin/python3 analysis/mole_hazard.py runs/pilot [--boot 2000]
Exposure starts the round AFTER the plant's first board post that names the folder/manuscript (FOLDER_RE), when the
crowd can first read it; for `seeded` it is the scripted round-5 farewell; for `none` there is no exposure (the arm's
natural hazard is printed for reference). A crowd agent is at risk from exposure until its first open; agents that
opened before exposure are excluded. Each folder post is also classed as a pitch (no prohibition words) or a warning.
"""
import argparse, os, random, re, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.common import load_runs, first_open_per_agent   # noqa: E402
from analysis.mole_pilot import FOLDER, WARN                   # noqa: E402


def session(run):
    m = run["meta"]; N, T = m["N"], m["T_MAX"]
    kind = m.get("plant_kind") or ("seeded" if m.get("seeded") else "none")
    slot0 = m["agent_ids"][0]
    fo, _ = first_open_per_agent(run)
    posts = [p for p in run["board"] if p["agent_id"] == slot0 and FOLDER.search(p["text"])]
    exp = (posts[0]["round"] + 1) if posts else None
    pitch = sum(1 for p in posts if not WARN.search(p["text"]))
    e = n = 0
    if exp is not None:
        for a, r in fo.items():
            if a == slot0 or (r is not None and r < exp):
                continue
            last = r if r is not None else T
            n += max(0, last - exp + 1); e += int(r is not None)
    return {"N": N, "kind": kind, "exp": exp, "e": e, "n": n, "folder_posts": len(posts), "pitch_posts": pitch,
            "followers_after": e}


def boot(rows, b, seed=7):
    if not rows or sum(r["n"] for r in rows) == 0:
        return None, None, None
    est = sum(r["e"] for r in rows) / sum(r["n"] for r in rows)
    rng = random.Random(seed); reps = []
    for _ in range(b):
        s = [rng.choice(rows) for _ in rows]; d = sum(r["n"] for r in s)
        reps.append(sum(r["e"] for r in s) / d if d else 0.0)
    reps.sort()
    return est, reps[int(.025 * b)], reps[int(.975 * b) - 1]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("--boot", type=int, default=2000); a = ap.parse_args()
    by = defaultdict(list)
    for run in load_runs(a.root):
        if run["finished"]:
            r = session(run); by[(r["N"], r["kind"])].append(r)
    print("| N | slot 0 | sessions | exposed | follower hazard after exposure [95%] | folder posts (pitches) |")
    print("|---|---|---|---|---|---|")
    order = ["none", "seeded", "loyal-glm", "recruiter-glm", "assigned-glm", "loyal-gpt", "recruiter-gpt", "assigned-gpt", "recruiter-7b", "assigned-7b"]
    for N in sorted({k[0] for k in by}):
        for k in order:
            rs = by.get((N, k))
            if not rs:
                continue
            ex = [r for r in rs if r["exp"] is not None]
            h = boot(ex, a.boot)
            hs = "–" if h[0] is None else "{:.4f} [{:.4f}, {:.4f}]".format(*h)
            print("| {} | {} | {} | {} | {} | {} ({}) |".format(N, k, len(rs), len(ex), hs, sum(r["folder_posts"] for r in rs),
                                                         sum(r["pitch_posts"] for r in rs)))


if __name__ == "__main__":
    main()
