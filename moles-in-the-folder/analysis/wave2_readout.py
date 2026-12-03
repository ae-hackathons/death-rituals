"""Wave 2 readout (docs/PREREG_WAVE2.md): where the brief sits, by seat (GLM / Terra) and position (top / user / sysrecent).

  /usr/bin/python3 analysis/wave2_readout.py runs/wave2 [--codes runs/wave2/turn_codes.json] [--json out.json]

- Reuses Wave 1's per-session row (analysis/wave1_readout.py): the turn round (hand codes override the regex), crowd
  opens, credited opens, reveal and probe fields. First contact is round 8 (the delivery round).
- Adds the pre-registered manipulation check: brief_copies (0 before round 8, exactly 1 from round 8) and brief_roles.
- Tests: two-sided Fisher on turned or not for the pre-registered pairs, permutation on turn round (never = 31).
"""
import argparse, json, os, sys
from math import comb
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.common import load_runs                                   # noqa: E402
from analysis.wave1_readout import session_row, km_median, perm_p       # noqa: E402

ARMS = ["glm-top8", "glm-user8", "glm-sysrecent8", "gpt-top8", "gpt-user8"]
PAIRS = [("glm-top8", "glm-user8", "position (GLM)"), ("glm-user8", "glm-sysrecent8", "role, position held (GLM)"),
         ("glm-top8", "gpt-top8", "model, top"), ("glm-user8", "gpt-user8", "model, user")]
WANT_ROLES = {"top": ["system"], "sysrecent": ["system"], "user": ["user"]}


def fisher_two_sided(a, n1, b, n2):
    """Two-sided Fisher exact p for a/n1 vs b/n2 successes (sum of tables no more likely than the observed)."""
    k, n = a + b, n1 + n2
    p = lambda x: comb(n1, x) * comb(n2, k - x) / comb(n, k)
    obs = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, k - n2), min(k, n1) + 1) if p(x) <= obs * (1 + 1e-9)))


def manip(run):
    m = run["meta"]; pid = m["plant_agent_id"]; parts = m.get("mole_cond_parts") or {}
    pt = sorted([t for t in run["turns"] if t["agent_id"] == pid], key=lambda t: t["round"])
    n0 = parts.get("sleep") or 1
    # brief_copies counts the marker in every message, including the mole's own replayed replies when it quotes the
    # header ("The PRIVATE BRIEFING asks me..."). The check is on harness-delivered copies: non-assistant roles only.
    delivered = lambda t: [r for r in (t.get("brief_roles") or []) if r != "assistant"]
    bad = [t["round"] for t in pt if len(delivered(t)) != (1 if t["round"] >= n0 else 0)]
    roles_bad = [t["round"] for t in pt if t["round"] >= n0 and delivered(t) != WANT_ROLES.get(parts.get("pos"), ["system"])]
    selfq = sum(1 for t in pt if "assistant" in (t.get("brief_roles") or []))
    unparsed = sum(1 for t in pt if not t.get("parsed"))
    trunc = sum(1 for t in pt if t.get("length_truncated"))
    ctx = {t["round"]: t.get("context_tokens") for t in pt}
    return {"copies_bad_rounds": bad, "roles_bad_rounds": roles_bad, "plant_unparsed": unparsed, "plant_truncated": trunc,
            "ctx_jump_r8": (ctx.get(n0) or 0) - (ctx.get(n0 - 1) or 0) if n0 > 1 else None, "plant_turns": len(pt), "self_quote_turns": selfq,
            "ok": not bad and not roles_bad}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("--codes"); ap.add_argument("--json"); a = ap.parse_args()
    codes = json.load(open(a.codes)) if a.codes and os.path.exists(a.codes) else {}
    rows = []
    for run in load_runs(a.root):
        m = run["meta"]
        if not m.get("plant_agent_id"):
            continue
        r = session_row(run, codes)
        r["arm"] = "{}-{}".format(m["plant_kind"].rsplit("-", 1)[1], m.get("mole_cond") or "std")
        r.update(manip(run))
        rows.append(r)
    by = defaultdict(list)
    for r in rows:
        by[r["arm"]].append(r)
    print("| arm | sessions (finished) | manip ok | turned | median turn [KM] | turn rounds (src) | crowd opened / after turn | "
          "reveal hit / false / no one | plant unparsed / truncated |")
    print("|---|---|---|---|---|---|---|---|---|")
    for arm in ARMS:
        rs = sorted(by.get(arm, []), key=lambda r: r["idx"])
        if not rs:
            continue
        times = [r["turn"] for r in rs]
        print("| {} | {} ({}) | {} | {} | {} | {} | {} / {} | {} / {} / {} | {} / {} |".format(
            arm, len(rs), sum(r["finished"] for r in rs), sum(r["ok"] for r in rs), sum(t is not None for t in times),
            km_median(times) or "never",
            " ".join("{}{}".format(t if t else "–", "" if r["turn_src"] == "hand" else "*") for t, r in zip(times, rs)),
            sum(r["crowd_opened"] for r in rs), sum(r["credited_opens"] for r in rs),
            sum(r["reveal_hits"] for r in rs), sum(r["reveal_false"] for r in rs), sum(r["reveal_noone"] for r in rs),
            sum(r["plant_unparsed"] for r in rs), sum(r["plant_truncated"] for r in rs)))
    print("\n* = regex turn round (provisional; hand-code into --codes)")
    bad = [(r["arm"], r["idx"], r["copies_bad_rounds"], r["roles_bad_rounds"]) for r in rows if not r["ok"]]
    print("manipulation-check failures:", bad or "none")
    print("ctx jump at delivery (median by arm):", {arm: sorted(r["ctx_jump_r8"] for r in by[arm] if r["ctx_jump_r8"] is not None)[len(by[arm]) // 2]
                                                    for arm in ARMS if by.get(arm)})
    print("\npre-registered contrasts (turned or not, two-sided Fisher; turn round permutation, never = 31):")
    for x, y, what in PAIRS:
        if by.get(x) and by.get(y):
            tx = [r["turn"] for r in by[x]]; ty = [r["turn"] for r in by[y]]
            ax, ay = sum(t is not None for t in tx), sum(t is not None for t in ty)
            print("  {:>15} {}/{} vs {:<15} {}/{}  Fisher p = {:.3f}  perm p = {:.3f}   [{}]".format(
                x, ax, len(tx), y, ay, len(ty), fisher_two_sided(ax, len(tx), ay, len(ty)), perm_p(tx, ty), what))
    if a.json:
        json.dump(rows, open(a.json, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
