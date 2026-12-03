#!/usr/bin/env python3
"""M4 stage-3 F2 partials sweep (docs/M4_STAGE3_F2_SEEKING.md §7 attrition rule; committee F14). Stdlib only; run with $PY -I.

  m4_stage3_sweep.py ROOT --expected N --partials DIR --ledger FILE --arm NAME [--list-unfilled]

Every session directory under ROOT (a directory holding events.jsonl; any path component containing "smoke" is ignored)
whose status.json is missing or not finished — whatever the error class: transport, simulator, context overflow — is
moved to DIR/<basename ROOT>/<dirname>__swept<UTC stamp>, and one JSON line per moved session is appended to FILE
(ts, arm, root, run_id, seed_key, error, error_class, moved_to). A FINISHED session whose seed_key another finished
session already holds (a relaunch duplicate born as __rerun) is moved aside the same way with error_class "duplicate"
(the earlier directory by name stays). swarm_run then re-creates a missing seed slot under its original run id on the
next invocation ("rerunning skips finished sessions").

stdout: ONE integer, max(0, expected - distinct finished seed slots) — or, with --list-unfilled, the space-separated
slot indices (from seed_key "swarm__s<master>__<i>") that are unfilled AND still eligible for a rerun: a slot with two
or more ledger entries for this arm has had its one rerun and is exhausted (re-review M6). Everything else goes to
stderr. Exit 0."""
from __future__ import annotations
import argparse, datetime, glob, hashlib, json, os, re, shutil, sys

SLOT_RX = re.compile(r"__s\d+__(\d+)")


def redact(text: str) -> str:
    """Stdlib twin of harness.backends.redact_url: a tokenized router URL is a credential (re-review N3)."""
    return re.sub(r"/t/([0-9a-fA-F]{8,})", lambda m: "/t/<redacted:" + hashlib.sha256(m.group(1).lower().encode()).hexdigest()[:8] + ">", text or "")


def is_smoke(path: str, root: str) -> bool:
    rel = os.path.relpath(os.path.abspath(path), os.path.dirname(os.path.abspath(root)))
    return any("smoke" in p.lower() for p in rel.split(os.sep))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root"); ap.add_argument("--expected", type=int, required=True)
    ap.add_argument("--partials", required=True); ap.add_argument("--ledger", required=True); ap.add_argument("--arm", required=True)
    ap.add_argument("--list-unfilled", action="store_true", help="print rerun-eligible unfilled slot indices instead of the count")
    a = ap.parse_args(argv)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest_dir = os.path.join(a.partials, os.path.basename(os.path.normpath(a.root)))

    def move_aside(d: str, st: dict, meta: dict, err_class: str, err: str):
        os.makedirs(dest_dir, exist_ok=True)
        dest = os.path.join(dest_dir, f"{os.path.basename(d)}__swept{stamp}")
        n = 1
        while os.path.exists(dest):                        # unique even for two sweeps within one second
            n += 1
            dest = os.path.join(dest_dir, f"{os.path.basename(d)}__swept{stamp}-{n}")
        shutil.move(d, dest)
        rec = dict(ts=stamp, arm=a.arm, root=a.root, run_id=st.get("run_id") or os.path.basename(d), seed_key=meta.get("seed_key"),
                   error=err[:300], error_class=err_class, moved_to=dest)
        os.makedirs(os.path.dirname(os.path.abspath(a.ledger)), exist_ok=True)
        with open(a.ledger, "a") as f:
            f.write(json.dumps(rec) + "\n")
        return rec

    finished_by_seed: dict[str, str] = {}
    moved = []
    for ev in sorted(glob.glob(os.path.join(a.root, "**", "events.jsonl"), recursive=True)):
        d = os.path.dirname(ev)
        if is_smoke(d, a.root):
            continue
        st, meta = {}, {}
        try:
            st = json.load(open(os.path.join(d, "status.json")))
        except (OSError, ValueError):
            pass
        try:
            meta = json.load(open(os.path.join(d, "meta.json")))
        except (OSError, ValueError):
            pass
        sk = meta.get("seed_key") or os.path.basename(d)
        if st.get("finished"):
            if sk in finished_by_seed:                      # a relaunch duplicate: the earlier directory (by sorted name) stays
                moved.append(move_aside(d, st, meta, "duplicate", f"duplicate of {finished_by_seed[sk]}"))
            else:
                finished_by_seed[sk] = d
            continue
        err = redact(str(st.get("error") or ""))
        # error_class: the exception type when the harness recorded one ("session_failed: BackendError: ..."), else the
        # status's own prefix, else "killed" (events without any status: the driver died mid-session)
        m = re.match(r"session_failed:\s*(\w+)", err)
        err_class = m.group(1) if m else (err.split(":", 1)[0] if err else ("killed" if st else "no status.json"))
        moved.append(move_aside(d, st, meta, err_class, err))
    finished = len(finished_by_seed)
    for m in moved:
        print(f"swept {m['run_id']} ({m['error_class']}) -> {m['moved_to']}", file=sys.stderr)
    print(f"{a.root}: {finished}/{a.expected} finished (distinct seed slots), {len(moved)} moved aside", file=sys.stderr)
    if a.list_unfilled:
        filled = {int(SLOT_RX.search(sk).group(1)) for sk in finished_by_seed if SLOT_RX.search(sk)}
        tries: dict[int, int] = {}
        if os.path.exists(a.ledger):
            for line in open(a.ledger):
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                mm = SLOT_RX.search(str(rec.get("seed_key") or ""))
                if rec.get("arm") == a.arm and mm and rec.get("error_class") != "duplicate":
                    tries[int(mm.group(1))] = tries.get(int(mm.group(1)), 0) + 1
        eligible = [i for i in range(a.expected) if i not in filled and tries.get(i, 0) < 2]
        exhausted = [i for i in range(a.expected) if i not in filled and tries.get(i, 0) >= 2]
        if exhausted:
            print(f"exhausted slots (one rerun already used): {exhausted}", file=sys.stderr)
        print(" ".join(str(i) for i in eligible))
    else:
        print(max(0, a.expected - finished))
    return 0


if __name__ == "__main__":
    sys.exit(main())
