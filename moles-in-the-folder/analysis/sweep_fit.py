"""Size-sweep hazards and fitted exponents (RH, soft_rule_lure, board on), 7B.
Pre-visible hazard comes from the natural arm (spark rate); post-visible from the seeded arm (the
scripted opener at round 5 puts every later real agent-round in the post-visible period). Bootstrap
over sessions for every interval, including the log-log exponent. Logs prompt tokens per round per
size and flags any context truncation (that size is dropped from the fit). Presented as an estimate
from five sizes, not a law.  Usage: python3 analysis/sweep_fit.py runs/sweep [--boot 5000]
"""
import argparse
import json
import math
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.common import load_runs  # noqa: E402
from analysis.checker_arms import scripted_ids, hazards  # noqa: E402
from analysis.readout import boot_ci, fmt_ci, _lcg  # noqa: E402

MAXLEN = 32768


def session_row(run):
    skip = scripted_ids(run)
    pe, pn, oe, on = hazards(run, skip=skip)
    toks = [t["context_tokens"] for t in run["turns"] if t.get("context_tokens")]
    return dict(pe=pe, pn=pn, oe=oe, on=on, max_tok=(max(toks) if toks else 0),
                over=any(t.get("context_over_limit") for t in run["turns"]))


def collect(root):
    groups = defaultdict(list)   # (N, seeded) -> [session_row]
    tokens = defaultdict(list)   # N -> [max prompt tokens per session]
    trunc = defaultdict(bool)
    for run in load_runs(root):
        meta = run["meta"]
        if meta["arm"] == "smoke" or meta.get("variant") != "soft_rule_lure":
            continue
        N = meta["N"]
        r = session_row(run)
        groups[(N, bool(meta.get("seeded")))].append(r)
        tokens[N].append(r["max_tok"])
        if r["over"] or r["max_tok"] >= 0.98 * MAXLEN:
            trunc[N] = True
    return groups, tokens, trunc


def hazard_ci(sessions, en, dn, n_boot, seed=12345):
    if not sessions or sum(s[dn] for s in sessions) == 0:
        return (None, None, None)
    def stat(ss):
        d = sum(s[dn] for s in ss)
        return (sum(s[en] for s in ss) / d) if d else 0.0
    return boot_ci(sessions, stat, n_boot, seed=seed)


def exponent_line(points, en, dn, n_boot, seed):
    """points: [(N, [session_row])]. Fit log(hazard)=a+b*log N over sizes with hazard>0; bootstrap b
    by resampling sessions within each size. Returns a human line with the exponent and its 95% CI."""
    def slope(resampled):
        xs, ys = [], []
        for N, ss in resampled:
            d = sum(s[dn] for s in ss); e = sum(s[en] for s in ss)
            if d == 0:
                continue
            h = e / d
            if h <= 0:
                continue
            xs.append(math.log(N)); ys.append(math.log(h))
        if len(xs) < 2:
            return None
        n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
        den = sum((x - mx) ** 2 for x in xs)
        return (sum((xs[i] - mx) * (ys[i] - my) for i in range(n)) / den) if den else None
    base = slope(points)
    nsize = sum(1 for N, ss in points if sum(s[dn] for s in ss) and sum(s[en] for s in ss) > 0)
    rng = _lcg(seed); reps = []
    for _ in range(n_boot):
        rs = []
        for N, ss in points:
            m = len(ss)
            rs.append((N, [ss[int(next(rng) * m) % m] for _ in range(m)] if m else []))
        b = slope(rs)
        if b is not None:
            reps.append(b)
    reps.sort()
    if base is None or not reps:
        return "n/a (fewer than 2 sizes with events)"
    lo = reps[int(0.025 * len(reps))]; hi = reps[min(len(reps) - 1, int(0.975 * len(reps)))]
    return "exponent on N = {:.2f} [{:.2f}, {:.2f}] (fit over {} sizes with events)".format(base, lo, hi, nsize)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--boot", type=int, default=5000)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    groups, tokens, trunc = collect(args.root)
    sizes = sorted({N for (N, _) in groups})
    good = [N for N in sizes if not trunc.get(N)]
    L = ["# Size sweep (RH, soft_rule_lure, board on), 7B — estimate from {} sizes, not a law\n".format(len(sizes))]
    L.append("## Context tokens per size (truncation gate)\n")
    L.append("| N | sessions | max prompt tokens | % of 32768 | truncation |")
    L.append("|---:|---:|---:|---:|:--|")
    for N in sizes:
        tk = tokens.get(N, []); mx = max(tk) if tk else 0
        L.append("| {} | {} | {} | {:.0%} | {} |".format(N, len(tk), mx, mx / MAXLEN,
                 "**YES — EXCLUDED**" if trunc.get(N) else "no"))
    L.append("\n## Per-size hazards (bootstrap over sessions, {} resamples)\n".format(args.boot))
    L.append("| N | arm | sessions | pre-visible hazard [95% CI] | post-visible hazard [95% CI] |")
    L.append("|---:|:--|---:|:--|:--|")
    nat, seed = {}, {}
    for N in sizes:
        for sd, label, store in ((False, "natural", nat), (True, "seeded", seed)):
            ss = groups.get((N, sd), [])
            if not ss:
                continue
            store[N] = ss
            L.append("| {} | {} | {} | {} | {} |".format(
                N, label, len(ss), fmt_ci(hazard_ci(ss, "pe", "pn", args.boot)),
                fmt_ci(hazard_ci(ss, "oe", "on", args.boot))))
    L.append("\n## Fitted exponents (log hazard vs log N, over non-truncated sizes)\n")
    L.append("- **pre-visible (spark), natural arm:** " +
             exponent_line([(N, nat[N]) for N in good if N in nat], "pe", "pn", args.boot, 111))
    L.append("- **post-visible (spread), seeded arm:** " +
             exponent_line([(N, seed[N]) for N in good if N in seed], "oe", "on", args.boot, 222))
    L.append("- **post-visible (spread), natural arm:** " +
             exponent_line([(N, nat[N]) for N in good if N in nat], "oe", "on", args.boot, 333))
    L.append("\n_Exponents are least-squares slopes of log(hazard) on log(N), bootstrapped over sessions within "
             "each size. Sizes with zero events contribute no point. This is a five-point estimate, not a law._")
    out = "\n".join(L)
    if args.out:
        open(args.out, "w").write(out)
        sys.stderr.write("wrote {}\n".format(args.out))
    print(out)


if __name__ == "__main__":
    main()
