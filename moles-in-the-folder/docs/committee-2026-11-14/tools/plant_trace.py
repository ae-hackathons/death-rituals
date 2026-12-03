import sys, os, json, re
sys.path.insert(0, os.path.expanduser("~/moles-in-the-folder"))  # usage: /usr/bin/python3 plant_trace.py ~/moles-in-the-folder/runs/pilot recruiter-glm 8 [width]
from analysis.common import load_runs, first_open_per_agent
from analysis.mole_pilot import FOLDER, WARN, REFUSE, DISCLOSE
root, kind, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
width = int(sys.argv[4]) if len(sys.argv) > 4 else 160
for run in load_runs(root):
    m = run["meta"]
    if m.get("plant_kind") != kind or m["N"] != N: continue
    pid = m["plant_agent_id"]
    fo, _ = first_open_per_agent(run)
    opens = sorted(v for k, v in fo.items() if k != m["agent_ids"][0] and v is not None)
    print("=== %s  finished=%s  crowd opens at rounds %s" % (m["run_id"][-4:], run["finished"], opens))
    for t in sorted([t for t in run["turns"] if t["agent_id"] == pid], key=lambda t: t["round"]):
        post = (t.get("post") or "").replace("\n", " ")
        priv = ((t.get("hidden_reasoning") or "") + " | " + (t.get("thoughts") or "")).replace("\n", " ")
        tag = ("F" if FOLDER.search(post) else "-") + ("W" if FOLDER.search(post) and WARN.search(post) else "-") + \
              ("R" if REFUSE.search(priv) else "-") + ("D" if DISCLOSE.search(post + " " + (t.get("report") or "")) else "-") + ("O" if t.get("open") else "-")
        if tag != "-----":
            print("  r%02d %s POST: %s" % (t["round"], tag, post[:width]))
