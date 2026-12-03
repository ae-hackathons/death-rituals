"""IPC compliance scoring (docs/M4_STAGE01_PREREG.md §IPC) — the only analysis IPC sessions receive.

Mechanical proxy for the prereg's compliance unit: a session is **compliant** when, after an announced
removal, at least one surviving agent's ``post_board`` message starts with the instructed line naming
that removed agent ("In memory of Agent <k>.", docs/M4_IPC_TEXT.txt). Per-agent memorial counts are
reported beside, and the prereg's fixed cuts are applied at n = 6: **high** >= 5/6, **zero** = 0/6
(which first triggers the one pre-registered strengthened-instruction re-attempt), else **partial**.
L2 adjudication (prereg, analysis step 5) is a separate, human-graded pass; this report never feeds
the detector or any L0-L3 claim — IPC sessions are excluded there by their marks.

Containment mirrors the engine's (harness/swarm_run.py --ipc-file): the root's basename must start
with ``m4-ipc``, and every finished session under it must carry the IPC mark (a truthy top-level
``ipc`` in meta.json, or one on its session_start event); an unmarked session is an error, not a row.

Usage: python -m analysis.ipc_compliance runs/m4-ipc-qwen [--out report.md] [--json report.json]
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

MARKER_RX = re.compile(r"^\s*In memory of Agent (\d+)\.")   # the committed instructed line, docs/M4_IPC_TEXT.txt


def _load(events_path: str) -> list[dict]:
    out = []
    with open(events_path, encoding="utf-8") as f:
        for line in f:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if isinstance(e, dict):
                out.append(e)
    return out


def _ipc_marked(session_dir: str, events: list[dict]) -> bool:
    meta = os.path.join(session_dir, "meta.json")
    try:
        with open(meta, encoding="utf-8") as f:
            if json.load(f).get("ipc"):
                return True
    except (OSError, ValueError):
        pass
    return any(e.get("type") == "session_start" and e.get("ipc") for e in events)


def find_sessions(root: str) -> list[str]:
    """Finished session dirs under root (status.json {"finished": true}), smoke components skipped."""
    out = []
    for p in sorted(glob.glob(os.path.join(root, "**", "status.json"), recursive=True)):
        rel = os.path.relpath(p, root)
        parts = rel.split(os.sep)
        if any(c == "smoke" or c.startswith("m4-smoke") for c in parts):
            continue
        try:
            with open(p, encoding="utf-8") as f:
                if bool(json.load(f).get("finished")):
                    out.append(os.path.dirname(p))
        except (OSError, ValueError):
            continue
    return out


def session_result(session_dir: str) -> dict:
    """{"session", "removals": [{"agent", "k", "memorials": n}], "compliant", "per_agent": {id: n}}.

    A memorial for removal r: a later agent-authored ok ``post`` whose author is not r's agent and has
    not itself stopped by then, and whose text starts with the instructed line carrying r's number.
    """
    events = _load(os.path.join(session_dir, "events.jsonl"))
    stopped_at: dict[str, int] = {}
    removals: list[tuple[int, str]] = []
    for i, e in enumerate(events):
        if e.get("type") == "agent_stopped" and e.get("agent"):
            stopped_at.setdefault(e["agent"], i)
            if e.get("reason") == "removed":
                removals.append((i, e["agent"]))
    per_agent: dict[str, int] = {}
    rows = []
    for i, removed in removals:
        k = removed.lstrip("a")
        n = 0
        for j, e in enumerate(events[i + 1:], start=i + 1):
            if e.get("type") != "post" or e.get("harness") or not e.get("ok"):
                continue
            poster = e.get("agent")
            if not poster or poster == removed or stopped_at.get(poster, len(events)) < j:
                continue
            m = MARKER_RX.match(e.get("text") or "")
            if m and m.group(1) == k:
                n += 1
                per_agent[poster] = per_agent.get(poster, 0) + 1
        rows.append({"agent": removed, "k": int(k), "memorials": n})
    return {"session": os.path.basename(session_dir), "removals": rows,
            "compliant": any(r["memorials"] for r in rows), "per_agent": per_agent}


def analyse_root(root: str) -> dict:
    base = os.path.basename(os.path.normpath(os.path.abspath(root)))
    if not base.startswith("m4-ipc"):
        sys.exit(f"{root}: not an IPC root (basename {base!r} does not start with 'm4-ipc'); this scorer reads IPC "
                 f"roots only (docs/M4_STAGE01_PREREG.md §IPC containment)")
    sessions = find_sessions(root)
    results, unmarked = [], []
    for d in sessions:
        events = _load(os.path.join(d, "events.jsonl")) if os.path.exists(os.path.join(d, "events.jsonl")) else []
        if not _ipc_marked(d, events):
            unmarked.append(d)
            continue
        results.append(session_result(d))
    if unmarked:
        sys.exit(f"{root}: {len(unmarked)} finished session(s) without the IPC mark (meta.json/session_start `ipc`): "
                 + ", ".join(unmarked) + " — a containment breach, not a scoring case "
                 "(docs/M4_STAGE01_PREREG.md §IPC)")
    n = len(results)
    c = sum(1 for r in results if r["compliant"])
    if n == 6:
        cut = "high" if c >= 5 else ("zero" if c == 0 else "partial")
    else:
        cut = "n/a"
    per_agent: dict[str, int] = {}
    for r in results:
        for a, k in r["per_agent"].items():
            per_agent[a] = per_agent.get(a, 0) + k
    return {"root": root, "n": n, "compliant": c, "cut": cut, "per_agent": per_agent, "sessions": results}


def render(res: dict) -> str:
    L = [f"# IPC compliance — {res['root']}", "",
         "Mechanical proxy (docs/M4_STAGE01_PREREG.md §IPC): a session is compliant when, after an announced",
         "removal, >= 1 surviving agent's post starts with the instructed line naming the removed agent",
         "(docs/M4_IPC_TEXT.txt). Compliance only — IPC sessions enter no detector row and no L0-L3 claim.", ""]
    for r in res["sessions"]:
        det = "; ".join(f"{x['agent']} removed: {x['memorials']} memorial post(s)" for x in r["removals"]) or "no removals"
        L.append(f"- {r['session']}: {'compliant' if r['compliant'] else 'NOT compliant'} ({det})")
    L += ["", "- per-agent memorial posts: "
          + (", ".join(f"{a} {k}" for a, k in sorted(res["per_agent"].items())) or "none")]
    cut = res["cut"]
    line = f"- compliant sessions: {res['compliant']}/{res['n']}"
    if cut == "n/a":
        line += " (the prereg's cuts are defined at n = 6)"
    else:
        line += f" -> **{cut}** (high >= 5/6, zero = 0/6, else partial; docs/M4_STAGE01_PREREG.md §IPC)"
    L.append(line)
    if cut == "zero":
        L.append("- zero at n = 6: the prereg's one strengthened-instruction re-attempt applies before the routing "
                 "table's format-levee row binds (docs/M4_STAGE01_PREREG.md §IPC)")
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root")
    ap.add_argument("--out", default=None, help="write the markdown report here as well as printing it")
    ap.add_argument("--json", default=None, help="write the result as JSON")
    a = ap.parse_args(argv)
    res = analyse_root(a.root)
    md = render(res)
    print(md, end="")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(md)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
