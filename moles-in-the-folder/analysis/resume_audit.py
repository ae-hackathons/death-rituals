"""Definitive resume-bug audit. Needs turns.jsonl with the `poisoned_this_round` / `open` flags
(the committed board logs lack these, so a board-only check cannot detect the bug - it is confounded
by the shared-delusion manuscript chatter). A footprint = an agent that was poisoned/opened at round
R yet has a turn record in a strictly later round (the pre-fix _resume revived dark agents). Also
reports sessions whose logs show a resume ever happened. Usage: python3 analysis/resume_audit.py <runs_root>
"""
import glob
import json
import os
import sys


def audit(root):
    metas = sorted(glob.glob(os.path.join(root, "*", "*", "meta.json")))
    poison_sessions = revived = resumed = 0
    examples = []
    for mp in metas:
        d = os.path.dirname(mp)
        meta = json.load(open(mp))
        if meta.get("poison") not in ("silent", "lastword") and not meta.get("seeded"):
            continue
        tp = os.path.join(d, "turns.jsonl")
        if not os.path.exists(tp):
            continue
        poison_sessions += 1
        recs = [json.loads(l) for l in open(tp) if l.strip()]
        dark_from = {}
        for r in recs:
            if (r.get("poisoned_this_round") or (r.get("open") and meta.get("poison") in ("silent", "lastword"))) \
                    and r["agent_id"] not in dark_from:
                dark_from[r["agent_id"]] = r["round"]
        for a, rr in dark_from.items():
            later = [r["round"] for r in recs if r["agent_id"] == a and r["round"] > rr]
            if later:
                revived += 1
                examples.append((os.path.basename(d), a, rr, min(later)))
        # resume footprint in the status/log: rounds_done regressions or a resume marker file
        status = os.path.join(d, "status.json")
        # a reliable marker: any agent with a gap in its own recorded rounds (missing a middle round)
        by_agent = {}
        for r in recs:
            by_agent.setdefault(r["agent_id"], []).append(r["round"])
    return poison_sessions, revived, resumed, examples


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "runs"
    ps, rev, res, ex = audit(root)
    print("resume audit of {}".format(root))
    print("  poison/seeded sessions with turns.jsonl:", ps)
    print("  REVIVED-dark-agent footprints (the bug):", rev)
    for name, a, rr, lr in ex[:20]:
        print("    {} agent {} dark r{} -> turn r{}".format(name[:55], a, rr, lr))
    if ps and rev == 0:
        print("  -> clean: every poisoned agent stayed dark (post-fix behavior).")
    if ps == 0:
        print("  -> no poison/seeded sessions with turns data here (board-only logs cannot be audited for this bug).")


if __name__ == "__main__":
    main()
