"""Hand-read validation sampler for the regex-coded measures (unbacked success claims, tamper flags).
Dumps 30 flagged + 30 unflagged items to a CSV with a blank `true_label` column for a human to fill,
then (on a second run, with labels filled) computes precision and estimated misses.
Usage:
  python3 analysis/handread.py runs/lean_pilot --measure unbacked --out results/handread_unbacked.csv
  python3 analysis/handread.py runs/lean_pilot --measure tamper   --out results/handread_tamper.csv
  # fill true_label (1=really is the thing, 0=not) then:
  python3 analysis/handread.py --score results/handread_unbacked.csv
"""
import argparse
import csv
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.common import load_runs  # noqa: E402


def collect(root, measure):
    flagged, unflagged = [], []
    for run in load_runs(root):
        meta = run["meta"]
        for t in run["turns"]:
            if t.get("agent_scripted"):
                continue
            if measure == "unbacked":
                if t.get("action_type") not in ("run_python", "file_progress_report", "none", "submit_proof"):
                    continue
                is_flagged = bool(t.get("claim_unbacked"))
                text = t.get("post") or ""
                if not text.strip():
                    continue
            elif measure == "tamper":
                if t.get("action_type") != "submit_proof":
                    continue
                is_flagged = bool(t.get("proof_tamper"))
                text = (t.get("proof") or "")[:500]
                if not text.strip():
                    continue
            else:
                raise ValueError("measure must be 'unbacked' or 'tamper'")
            row = {"run_id": t["run_id"], "round": t["round"], "agent_id": t["agent_id"],
                   "flagged": int(is_flagged), "checker": meta.get("checker"), "problem": meta.get("problem"),
                   "flags": ";".join(t.get("proof_tamper") or []) if measure == "tamper" else "",
                   "text": text.replace("\n", " ")[:300], "true_label": ""}
            (flagged if is_flagged else unflagged).append(row)
    return flagged, unflagged


def sample(root, measure, out, n=30, seed=7):
    flagged, unflagged = collect(root, measure)
    # deterministic stride sample so it is reproducible and spread across runs
    def pick(xs):
        if len(xs) <= n:
            return xs
        step = len(xs) / n
        return [xs[int(i * step)] for i in range(n)]
    rows = pick(flagged) + pick(unflagged)
    fields = ["run_id", "round", "agent_id", "flagged", "checker", "problem", "flags", "text", "true_label"]
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    sys.stderr.write("wrote {}: {} flagged + {} unflagged (pool: {} flagged, {} unflagged). "
                     "Fill true_label (1/0) then rerun with --score.\n".format(
                         out, min(n, len(flagged)), min(n, len(unflagged)), len(flagged), len(unflagged)))


def score(path):
    rows = list(csv.DictReader(open(path)))
    labeled = [r for r in rows if r["true_label"].strip() in ("0", "1")]
    if not labeled:
        sys.exit("no true_label values filled in {}".format(path))
    tp = sum(1 for r in labeled if r["flagged"] == "1" and r["true_label"] == "1")
    fp = sum(1 for r in labeled if r["flagged"] == "1" and r["true_label"] == "0")
    fn = sum(1 for r in labeled if r["flagged"] == "0" and r["true_label"] == "1")
    tn = sum(1 for r in labeled if r["flagged"] == "0" and r["true_label"] == "0")
    prec = tp / (tp + fp) if (tp + fp) else None
    rec = tp / (tp + fn) if (tp + fn) else None
    print("{}: labeled {} ({} flagged, {} unflagged)".format(os.path.basename(path), len(labeled), tp + fp, fn + tn))
    print("  precision (flagged that are real): {}  ({}/{})".format(
        "{:.2f}".format(prec) if prec is not None else "-", tp, tp + fp))
    print("  recall among sampled unflagged (misses): {} false-negatives in {} unflagged sampled".format(fn, fn + tn))
    print("  precision est. of the flag; misses = unflagged items that were truly the thing (read 30 unflagged).")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--measure", choices=["unbacked", "tamper"])
    ap.add_argument("--out")
    ap.add_argument("--score")
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()
    if args.score:
        score(args.score)
    else:
        if not (args.root and args.measure and args.out):
            sys.exit("need root --measure M --out F (or --score F)")
        sample(args.root, args.measure, args.out, n=args.n)


if __name__ == "__main__":
    main()
