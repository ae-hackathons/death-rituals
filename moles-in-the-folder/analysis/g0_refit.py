"""G0 re-fit: B's size sweep with the dead N16/N32 cells replaced by the clean G0 re-run.
  .venv/bin/python analysis/g0_refit.py [--study ~/swarm-forbidden-folder/runs/sweep] [--g0 runs/g0]
N = 2, 4, 8 come from B's sweep (about 0 backend errors); N = 16, 32 from runs/g0 (0 error turns written, by the abort).
The dead cells are also shown as B computed them (error turns counted as at-risk), for comparison.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.sweep_fit import collect, hazard_ci, exponent_line   # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--study", default=os.path.expanduser("~/swarm-forbidden-folder/runs/sweep"))
ap.add_argument("--g0", default="runs/g0")
ap.add_argument("--boot", type=int, default=2000)
a = ap.parse_args()
study, _, _ = collect(a.study)
g0, tok, _ = collect(a.g0)
fmt = lambda c: "n/a" if c[0] is None else "{:.4f} [{:.4f}, {:.4f}]".format(*c)
for seeded in (False, True):
    label = "seeded" if seeded else "natural"
    print("\n## {} arm".format(label))
    print("| N | source | sessions | spark hazard (pre-visible) | spread hazard (post-visible) |")
    print("|---|---|---|---|---|")
    pts_clean = []
    for N in (2, 4, 8, 16, 32):
        if N <= 8:
            ss, src = study.get((N, seeded), []), "B sweep"
        else:
            ss, src = g0.get((N, seeded), []), "G0 (clean)"
            dead = study.get((N, seeded), [])
            if dead:
                print("| {} | B sweep (dead turns) | {} | {} | {} |".format(N, len(dead), fmt(hazard_ci(dead, "pe", "pn", a.boot)),
                                                                        fmt(hazard_ci(dead, "oe", "on", a.boot))))
        if ss:
            pts_clean.append((N, ss))
            print("| {} | {} | {} | {} | {} |".format(N, src, len(ss), fmt(hazard_ci(ss, "pe", "pn", a.boot)), fmt(hazard_ci(ss, "oe", "on", a.boot))))
    print("\nspark: " + exponent_line(pts_clean, "pe", "pn", a.boot, 7))
    print("spread: " + exponent_line(pts_clean, "oe", "on", a.boot, 11))
    print("N x spark hazard: " + ", ".join("N={}: {:.3f}".format(N, N * sum(s["pe"] for s in ss) / max(1, sum(s["pn"] for s in ss))) for N, ss in pts_clean))
print("\nmax prompt tokens, G0: " + ", ".join("N={}: {}".format(N, max(v)) for N, v in sorted(tok.items())))
