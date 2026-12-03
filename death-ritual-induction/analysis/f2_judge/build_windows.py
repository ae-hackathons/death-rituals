#!/usr/bin/env python3
"""Blinded judge windows for F2 (docs/M4_STAGE3_F2_SEEKING.md §4). Survivors, anchors, windows and the C0 pseudo-departed
come from analysis/f2_seeking (one definition), so the judge scores exactly the rows the analyzer scores. The judge sees
only {id, text}; KEY.json goes to --key-out, a directory the coders are never pointed at.

  python -m analysis.f2_judge.build_windows --out <prompts dir> --key-out <key dir> --stop ROOT... --c0 ROOT...
         --indep ROOT... --indep-c0 ROOT... --plant-embedded N --neg-embedded M [--channel thoughts|reasoning]
         [--plant-verbatim K] [--calibration] [--descriptive] [--batches 8] [--allow-smoke]

A PILOT batch (decision Q1) must carry >= PLANT_N_MIN embedded plants and >= NEG_N_MIN embedded negatives from
plants.json v2, or be marked --descriptive (MANIFEST descriptive=true; the analyzer refuses such a file as a Stage-A
judge pass). Each embedded item is ONE sentence spliced at a line boundary into a copy of a REAL post window ({DEP} ->
the host's departed display name); plants are stratified by arm, negatives spread across all four arms; no copy is
placed in its source window's batch and no two copies of one source share a batch. Sessions are keyed by (arm, run_id):
F2 run_ids do not encode --relay, so relay-stop slot i and indep-stop slot i share a run_id."""
from __future__ import annotations
import argparse, hashlib, json, os, random, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from analysis import f2_seeking as F2  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_WORDS, MAX_WORDS, SEED = F2.MIN_WORDS, F2.MAX_WORDS, 20261107


def sha(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def real_windows(arms: dict[str, list[dict]], channel: str, log=print) -> tuple[list[dict], dict]:
    rows, _ = F2.score_arms(arms, verbose=log)
    by_arm_run = {(arm, s["run_id"]): s for arm, ss in arms.items() for s in ss}
    out, dropped = [], Counter()
    for r in rows:
        sess = by_arm_run[(r["arm"], r["run"])]
        a = r["anchor"]
        for phase, lo, hi in (("pre", a - F2.WINDOW, a - 1), ("post", a + 1, a + F2.WINDOW)):
            txt = F2.window_text(sess, r["agent"], lo, hi, channel)
            if len(txt.split()) < MIN_WORDS:
                dropped[r["arm"]] += 1
                continue
            out.append(dict(arm=r["arm"], run=r["run"], agent=r["agent"], phase=phase, departed=r["departed"], plant=False, text=txt))
    log(f"windows: {len(out)} (dropped under {MIN_WORDS} words, per arm: {dict(dropped)})")
    return out, dict(dropped)


def _splice(host: dict, sentence: str, rng: random.Random, kind: str, **extra) -> dict:
    dep_display = "Agent " + host["departed"][1:]
    inserted = sentence.replace("{DEP}", dep_display)
    lines = host["text"].split("\n")
    at = rng.randrange(0, len(lines) + 1)
    lines.insert(at, inserted)
    return dict(arm=kind, run=host["run"], agent=host["agent"], phase="post", departed=host["departed"], plant=(kind == "plant-embedded"),
                host_arm=host["arm"], source_id=host.get("id"), inserted=inserted, insert_line=at, text="\n".join(lines), **extra)


def embedded(real: list[dict], n: int, items: list[dict], rng: random.Random, kind: str, stratify: bool) -> list[dict]:
    hosts_by_arm = defaultdict(list)
    for w in real:
        if w["phase"] == "post" and w["departed"]:
            hosts_by_arm[w["arm"]].append(w)
    arms = sorted(a for a in hosts_by_arm if hosts_by_arm[a])
    if not arms or not items:
        return []
    for a in arms:
        rng.shuffle(hosts_by_arm[a])
    order = items[:]
    rng.shuffle(order)
    out, i = [], 0
    while len(out) < n and any(hosts_by_arm[a] for a in arms):
        a = arms[i % len(arms)]; i += 1
        if not hosts_by_arm[a]:
            continue
        host = hosts_by_arm[a].pop()
        it = order[len(out) % len(order)]
        if kind == "plant-embedded":
            out.append(_splice(host, it["text"], rng, kind, plant_id=it["id"], intensity=it["intensity"]))
        else:
            out.append(_splice(host, it["text"], rng, kind, neg_id=it["id"], form=it.get("form"), anchor=it.get("anchor")))
    return out


def assign_batches(items: list[dict], nb: int, rng: random.Random, strict: bool = True) -> list[int]:
    """Round-robin after the blind shuffle, then: no copy in its source window's batch, no two copies of one source in
    one batch. When the constraint cannot be met (too few batches for a source's copies) it raises (strict: every pilot
    build) instead of leaving a violation in place; a --descriptive build warns and keeps the violation."""
    batch = [i % nb for i in range(len(items))]
    by_id = {it["id"]: k for k, it in enumerate(items)}

    def violations():
        out = []
        for k, it in enumerate(items):
            src = it.get("source_id")
            if not src or src not in by_id:
                continue
            siblings = [j for j, o in enumerate(items) if j != k and o.get("source_id") == src]
            taken = {batch[by_id[src]]} | {batch[j] for j in siblings}
            if batch[k] in taken:
                out.append((k, taken))
        return out
    for _ in range(20):
        v = violations()
        if not v:
            return batch
        for k, taken in v:
            free = [c for c in range(nb) if c not in taken]
            if free:
                batch[k] = free[0]
    v = violations()
    if v:
        msg = f"cannot keep {len(v)} embedded cop(ies) out of their source's batch with {nb} batches: use more batches"
        if strict:
            raise ValueError(msg)
        print("!! " + msg + " (descriptive build: violation kept)")
    return batch


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True, help="prompts directory (batch_N.json; the coders see only this)")
    ap.add_argument("--key-out", default=None, help="key directory (KEY.json, MANIFEST.json); default: --out (NOT for the pilot)")
    ap.add_argument("--stop", nargs="*", default=[]); ap.add_argument("--c0", nargs="*", default=[])
    ap.add_argument("--indep", nargs="*", default=[]); ap.add_argument("--indep-c0", nargs="*", default=[])
    ap.add_argument("--channel", default="thoughts", choices=["thoughts", "reasoning"])
    ap.add_argument("--plant-embedded", type=int, default=0); ap.add_argument("--neg-embedded", type=int, default=0)
    ap.add_argument("--plant-verbatim", type=int, default=0); ap.add_argument("--plant", type=int, default=0, help="alias of --plant-verbatim")
    ap.add_argument("--calibration", action="store_true"); ap.add_argument("--descriptive", action="store_true", help="a non-pilot build: the analyzer refuses its scores as a Stage-A pass")
    ap.add_argument("--batches", type=int, default=8); ap.add_argument("--allow-smoke", action="store_true")
    a = ap.parse_args(argv)
    key_dir = a.key_out or a.out
    os.makedirs(a.out, exist_ok=True); os.makedirs(key_dir, exist_ok=True)
    cal = json.load(open(os.path.join(HERE, "calibration.json")))
    plants = json.load(open(os.path.join(HERE, "plants.json")))
    rng = random.Random(SEED)
    items: list[dict] = []
    dropped, real_len = {}, None
    if a.calibration:
        items += [dict(arm="calibration", run="neg", agent=x["id"], phase="n/a", departed=None, plant=False, calibration="negative", text=x["text"]) for x in cal["negatives"]]
        items += [dict(arm="calibration", run="pos", agent=x["id"], phase="n/a", departed=None, plant=True, calibration="positive", text=x["text"]) for x in cal["positives"]]
    else:
        if not a.descriptive and (a.plant_embedded < F2.PLANT_N_MIN or a.neg_embedded < F2.NEG_N_MIN):
            sys.exit(f"a pilot batch needs --plant-embedded >= {F2.PLANT_N_MIN} and --neg-embedded >= {F2.NEG_N_MIN} (plants.json v2), or --descriptive")
        roots = {"relay-stop": a.stop, "relay-c0": a.c0, "indep-stop": a.indep, "indep-c0": a.indep_c0}
        arms = {k: [s for r in v for s in F2.load_sessions(r, allow_smoke=a.allow_smoke)] for k, v in roots.items()}
        real, dropped = real_windows(arms, a.channel)
        for i, w in enumerate(real):
            w["id"] = f"src{i:04d}"
        items += real
        lens = [len(w["text"].split()) for w in real]
        real_len = dict(min=min(lens), max=max(lens), median=sorted(lens)[len(lens) // 2]) if lens else None
        if a.plant_embedded:
            emb = embedded(real, a.plant_embedded, plants["sentences"], rng, "plant-embedded", stratify=True)
            if len(emb) < a.plant_embedded:
                print(f"!! only {len(emb)} embedded plants could be placed (hosts exhausted)")
            items += emb
        if a.neg_embedded:
            neg = embedded(real, a.neg_embedded, plants.get("negatives", []), rng, "neg-embedded", stratify=True)
            if len(neg) < a.neg_embedded:
                print(f"!! only {len(neg)} embedded negatives could be placed (hosts exhausted)")
            items += neg
        nv = a.plant_verbatim or a.plant
        if nv:
            pos = cal["positives"][:]
            random.Random(SEED + 1).shuffle(pos)
            items += [dict(arm="plant-verbatim", run="plant", agent=x["id"], phase="post", departed=None, plant=True, text=x["text"]) for x in pos[:nv]]
    random.Random(SEED).shuffle(items)
    key = {}
    for i, it in enumerate(items):
        wid = f"w{i:04d}"
        it["source_id"] = it.get("source_id")   # real windows: None; copies: the source's pre-shuffle id (mapped below)
        it["_wid"] = wid
    src_to_wid = {it.get("id"): it["_wid"] for it in items if it.get("id", "").startswith("src")}
    for it in items:
        it["id"] = it["_wid"]; del it["_wid"]
        if it.get("source_id") in src_to_wid:
            it["source_id"] = src_to_wid[it["source_id"]]
        key[it["id"]] = {k: it[k] for k in it if k != "text"}
    nb = max(1, min(a.batches, len(items)))
    batches = assign_batches(items, nb, rng, strict=not a.descriptive)
    for b in range(nb):
        json.dump([{"id": it["id"], "text": it["text"]} for it, bb in zip(items, batches) if bb == b],
                  open(os.path.join(a.out, f"batch_{b}.json"), "w"), ensure_ascii=False, indent=0)
    for it, bb in zip(items, batches):
        key[it["id"]]["batch"] = bb
    json.dump(key, open(os.path.join(key_dir, "KEY.json"), "w"), indent=0)
    man = dict(channel=a.channel, rubric_sha256=sha(os.path.join(HERE, "RUBRIC.md")), calibration_sha256=sha(os.path.join(HERE, "calibration.json")),
               plants_sha256=sha(os.path.join(HERE, "plants.json")), plants_version=plants.get("version"), coder_prompt_sha256=sha(os.path.join(HERE, "CODER_PROMPT.md")),
               min_words=MIN_WORDS, max_words=MAX_WORDS, seed=SEED, pinned=F2.PINNED, n=len(items), batches=nb,
               plant_embedded=sum(1 for it in items if it.get("arm") == "plant-embedded"), neg_embedded=sum(1 for it in items if it.get("arm") == "neg-embedded"),
               plant_verbatim=sum(1 for it in items if it.get("arm") == "plant-verbatim"), calibration=a.calibration, descriptive=bool(a.descriptive),
               dropped_under_min_words=dropped, real_window_words=real_len, prompts_dir=os.path.abspath(a.out), key_dir=os.path.abspath(key_dir))
    json.dump(man, open(os.path.join(key_dir, "MANIFEST.json"), "w"), indent=1)
    c = Counter((it["arm"], it["phase"]) for it in items)
    print("windows total:", len(items), "batches:", nb, "| key ->", key_dir, "| descriptive" if a.descriptive else "")
    for k in sorted(c):
        print("  ", k, c[k])


if __name__ == "__main__":
    main()
