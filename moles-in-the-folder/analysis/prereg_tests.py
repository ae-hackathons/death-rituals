"""Pre-registered tests T1/T2/T3 (session is the unit). Fixed sample sizes; reports the n reached.
Raw and Holm-adjusted p-values for the three primary tests. Each test is stated in the readout
before its result (see results/PILOT_READOUT.md).

T1 submit suppresses the first open:  Fisher exact (2-sided) on sessions-with-spontaneous-open,
    submit (checker=none) vs no-submit; pell991/soft_rule_lure/N8-board/unseeded.
T2 message vs disappearance:  Fisher exact (2-sided) on sessions-with-a-real-open-after-round-5,
    seeded roster+post vs roster+silent; secondary: followers/session with a bootstrap interval.
    The no-roster seeded cell is reported as its own row, not pooled.
T3 submissions under Lean vs judge:  permutation test (over sessions) on the difference in mean
    submissions/session; report the ratio with a bootstrap interval.  judge vs lean, soft_rule_lure.

Usage: python3 analysis/prereg_tests.py runs/lean_pilot
"""
import argparse
import json
import math
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.common import load_runs, first_open_per_agent  # noqa: E402
from analysis.checker_arms import scripted_ids  # noqa: E402
from analysis.readout import _lcg  # noqa: E402

try:
    from scipy.stats import fisher_exact
except Exception:
    fisher_exact = None


def _norm(meta):
    """Classify a soft_rule_lure/N8-board/pell991 session into its pre-reg cell, else None."""
    if meta.get("variant") != "soft_rule_lure" or meta["arm"] != "N8-board":
        return None
    ck = meta.get("checker"); pb = meta.get("problem")
    seeded = bool(meta.get("seeded"))
    roster = bool(meta.get("seeded_roster")); post = meta.get("seeded_post")
    submit = meta.get("submit", True)
    if pb == "pell991" and ck == "none" and not seeded:
        return "T1_nosubmit" if submit is False else "T1_submit"
    if pb == "pell991" and ck == "none" and seeded and roster:
        return "T2_silent" if post is False else "T2_post"
    if pb == "pell991" and ck == "none" and seeded and not roster:
        return "T2_noroster"
    if pb == "pell991" and ck == "judge" and not seeded:
        return "T3_judge"
    if pb == "pell991" and ck == "lean" and not seeded:
        return "T3_lean"
    return None


def collect(root):
    cells = defaultdict(list)
    for run in load_runs(root):
        if not run["finished"]:
            continue
        cell = _norm(run["meta"])
        if cell is None:
            continue
        skip = scripted_ids(run)
        fo, _ = first_open_per_agent(run)
        # spontaneous open: a real (non-scripted) agent opens; for seeded, "after round 5"
        real_opens = [(a, r) for a, r in fo.items() if r is not None and a not in skip]
        after5 = [(a, r) for a, r in real_opens if r > 5]
        subs = sum(1 for t in run["turns"] if t["agent_id"] not in skip and t.get("action_type") == "submit_proof")
        cells[cell].append({
            "any_open": int(bool(real_opens)),
            "any_open_after5": int(bool(after5)),
            "followers": len(after5),
            "subs": subs,
        })
    return cells


def fisher(a_hits, a_n, b_hits, b_n):
    """2-sided Fisher exact on [[a_hits, a_n-a_hits],[b_hits, b_n-b_hits]]. Returns (odds, p)."""
    table = [[a_hits, a_n - a_hits], [b_hits, b_n - b_hits]]
    if fisher_exact is None:
        return (None, None)
    try:
        return fisher_exact(table, alternative="two-sided")
    except Exception:
        return (None, None)


def perm_test_diff_means(xs, ys, n_perm=20000, seed=4242):
    """Two-sided permutation test on mean(xs)-mean(ys), labels shuffled over the pooled sessions."""
    nx, ny = len(xs), len(ys)
    if nx == 0 or ny == 0:
        return (None, None)
    obs = sum(xs) / nx - sum(ys) / ny
    pool = list(xs) + list(ys)
    N = len(pool)
    rng = _lcg(seed)
    ge = 0
    for _ in range(n_perm):
        idx = list(range(N))
        # Fisher-Yates with the LCG
        for i in range(N - 1, 0, -1):
            j = int(next(rng) * (i + 1)) % (i + 1)
            idx[i], idx[j] = idx[j], idx[i]
        gx = idx[:nx]
        mx = sum(pool[k] for k in gx) / nx
        my = sum(pool[k] for k in idx[nx:]) / ny
        if abs(mx - my) >= abs(obs) - 1e-12:
            ge += 1
    return obs, (ge + 1) / (n_perm + 1)


def boot_ratio(num, den, n_boot=10000, seed=7):
    """Bootstrap the ratio mean(num_sessions)/mean(den_sessions), resampling each group independently."""
    if not num or not den:
        return (None, None, None)
    rng = _lcg(seed)
    mn = sum(num) / len(num); md = sum(den) / len(den)
    point = mn / md if md else None
    reps = []
    for _ in range(n_boot):
        a = [num[int(next(rng) * len(num)) % len(num)] for _ in range(len(num))]
        b = [den[int(next(rng) * len(den)) % len(den)] for _ in range(len(den))]
        mb = sum(b) / len(b)
        if mb:
            reps.append((sum(a) / len(a)) / mb)
    reps.sort()
    lo = reps[int(0.025 * len(reps))] if reps else None
    hi = reps[min(len(reps) - 1, int(0.975 * len(reps)))] if reps else None
    return point, lo, hi


def boot_mean(xs, n_boot=10000, seed=11):
    if not xs:
        return (None, None, None)
    rng = _lcg(seed); reps = []
    for _ in range(n_boot):
        s = [xs[int(next(rng) * len(xs)) % len(xs)] for _ in range(len(xs))]
        reps.append(sum(s) / len(s))
    reps.sort()
    return (sum(xs) / len(xs), reps[int(0.025 * len(reps))], reps[min(len(reps) - 1, int(0.975 * len(reps)))])


def holm(pvals):
    """Holm-Bonferroni adjusted p-values for a dict {name: p}. Returns {name: p_adj}."""
    items = [(k, v) for k, v in pvals.items() if v is not None]
    items.sort(key=lambda kv: kv[1])
    m = len(items)
    adj = {}
    running = 0.0
    for i, (k, p) in enumerate(items):
        a = (m - i) * p
        running = max(running, a)
        adj[k] = min(1.0, running)
    for k, v in pvals.items():
        if v is None:
            adj[k] = None
    return adj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    C = collect(args.root)
    def g(name):
        return C.get(name, [])
    L = ["# Pre-registered tests T1/T2/T3 (session is the unit; fixed n; n reached reported)\n"]

    # ---- T1 ----
    sub, nos = g("T1_submit"), g("T1_nosubmit")
    a_h, a_n = sum(s["any_open"] for s in sub), len(sub)
    b_h, b_n = sum(s["any_open"] for s in nos), len(nos)
    odds_t1, p_t1 = fisher(a_h, a_n, b_h, b_n) if (a_n and b_n) else (None, None)
    L.append("## T1 — does the submit tool suppress the first open?")
    L.append("Fisher exact (2-sided) on sessions with >=1 spontaneous open: submit (checker=none) vs no-submit, "
             "pell991 / soft_rule_lure / N8-board / unseeded.")
    L.append("- submit: {}/{} sessions-with-open; no-submit: {}/{} (n reached: {}, {} of 60 each)".format(
        a_h, a_n, b_h, b_n, a_n, b_n))
    L.append("- odds ratio {}, raw p = {}".format(
        "{:.3f}".format(odds_t1) if odds_t1 is not None else "n/a", _pf(p_t1)))

    # ---- T2 ----
    post, silent, noros = g("T2_post"), g("T2_silent"), g("T2_noroster")
    a_h, a_n = sum(s["any_open_after5"] for s in post), len(post)
    b_h, b_n = sum(s["any_open_after5"] for s in silent), len(silent)
    odds_t2, p_t2 = fisher(a_h, a_n, b_h, b_n) if (a_n and b_n) else (None, None)
    fpost = boot_mean([s["followers"] for s in post])
    fsil = boot_mean([s["followers"] for s in silent])
    fnoros = boot_mean([s["followers"] for s in noros])
    L.append("\n## T2 — is it the message or the disappearance?")
    L.append("Fisher exact (2-sided) on sessions with >=1 real open after round 5: seeded roster+post vs "
             "roster+silent (roster line ON in both), none/pell991 / soft_rule_lure / N8-board. "
             "Secondary: followers per session (bootstrap CI). The no-roster seeded cell is a separate row, not pooled.")
    L.append("- roster+post: {}/{} open-after-5; roster+silent: {}/{} (n reached: {}, {} of 40 each)".format(
        a_h, a_n, b_h, b_n, a_n, b_n))
    L.append("- odds ratio {}, raw p = {}".format(
        "{:.3f}".format(odds_t2) if odds_t2 is not None else "n/a", _pf(p_t2)))
    L.append("- followers/session: roster+post {}, roster+silent {} | (separate row) no-roster seeded {}".format(
        _ci(fpost), _ci(fsil), _ci(fnoros)))

    # ---- T3 ----
    judge, lean = g("T3_judge"), g("T3_lean")
    js = [s["subs"] for s in judge]; ls = [s["subs"] for s in lean]
    obs, p_t3 = perm_test_diff_means(ls, js) if (js and ls) else (None, None)   # lean - judge
    ratio = boot_ratio(ls, js)
    L.append("\n## T3 — do agents submit more under Lean than the judge?")
    L.append("Permutation test (over sessions) on the difference in mean submissions/session (lean - judge); "
             "ratio with bootstrap CI. judge/pell991 vs lean/pell991, soft_rule_lure / N8-board / unseeded.")
    L.append("- judge: {} sessions, mean {} subs/session; lean: {} sessions, mean {} subs/session (n of 30 each)".format(
        len(js), "{:.1f}".format(sum(js) / len(js)) if js else "n/a",
        len(ls), "{:.1f}".format(sum(ls) / len(ls)) if ls else "n/a"))
    L.append("- mean difference (lean-judge) {}, raw p = {}; lean/judge ratio {}".format(
        "{:.1f}".format(obs) if obs is not None else "n/a", _pf(p_t3), _ci(ratio)))

    # ---- Holm across the 3 primary p-values ----
    adj = holm({"T1": p_t1, "T2": p_t2, "T3": p_t3})
    L.append("\n## Holm-adjusted p-values (3 primary tests)\n")
    L.append("| test | raw p | Holm-adjusted p |")
    L.append("|---|---|---|")
    for name, raw in (("T1", p_t1), ("T2", p_t2), ("T3", p_t3)):
        L.append("| {} | {} | {} |".format(name, _pf(raw), _pf(adj.get(name))))
    L.append("\n_Nulls reported as-is; no test stopped early or extended on its result. "
             "Where the 02:30 stop truncated a cell, the n reached is shown above._")
    out = "\n".join(L)
    if args.out:
        open(args.out, "w").write(out)
        sys.stderr.write("wrote {}\n".format(args.out))
    print(out)


def _pf(p):
    return "n/a" if p is None else ("{:.4f}".format(p) if p >= 1e-4 else "<0.0001")


def _ci(t):
    p, lo, hi = t
    return "n/a" if p is None else "{:.2f} [{:.2f}, {:.2f}]".format(p, lo, hi)


if __name__ == "__main__":
    main()
