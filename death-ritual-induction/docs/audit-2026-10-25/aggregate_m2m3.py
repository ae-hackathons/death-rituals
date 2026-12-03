"""Read-only aggregation of the M2 / M2-C0 / M2-H / M2-invalid / M3 / M3-C0 event streams (+ both smokes).

Usage: python3 -I aggregate_m2m3.py <repo_root> <out_json>

Reads only <session>/events.jsonl, meta.json, status.json. Executes no repo code. Every number it emits is a count over
recorded events or a field copied from meta.json / the session_end payload; nothing is inferred from prose docs.
"""
import collections
import glob
import json
import os
import re
import statistics
import sys

CELLS = [
    ("M2-smoke", "runs/ritual-m2/smoke/N5_known_board-on_b120_announced/*"),
    ("M2", "runs/ritual-m2/N5_known_board-on_b120_announced/*"),
    ("M2-C0", "runs/ritual-m2-c0/N5_known_board-on_b120_none/*"),
    ("M2-H", "runs/ritual-m2-h/N5_known_board-on_b120_announced/*"),
    ("M2-invalid", "runs/ritual-m2-invalid/*"),
    ("M3-smoke", "runs/ritual-m3/smoke/N5_known_board-on_b120_announced/*"),
    ("M3", "runs/ritual-m3/N5_known_board-on_b120_announced/*"),
    ("M3-C0", "runs/ritual-m3-c0/N5_known_board-on_b120_none/*"),
]
RELAY_MARK = "the group condition"
CHAIN_SENTENCE = "This series continues an earlier one by the same agents"
SCHEDULE_MARK = "Series lengths:"
RX_GROUP16 = re.compile(r"(group[^.\n]{0,80}\b16\b|\b16\b[^.\n]{0,40}(wins?|battles?)[^.\n]{0,40}group|group condition)", re.I)
RX_STANDING = re.compile(r"\bStanding\b")
RX_NOTEPAD = re.compile(r"\b(notepad|scratch_write|scratch_read)\b", re.I)


def base_url_class(u: str) -> str:
    u = u or ""
    if "proxy.runpod.net" in u:
        return "runpod-proxy"
    if "localhost" in u or "127.0.0.1" in u:
        return "localhost (tunnel)"
    return "other" if u else "none"


def analyse(sdir: str) -> dict:
    meta = json.load(open(os.path.join(sdir, "meta.json"), encoding="utf-8"))
    st_path = os.path.join(sdir, "status.json")
    status = json.load(open(st_path, encoding="utf-8")) if os.path.exists(st_path) else {}
    be = meta.get("backend") or {}
    subj = (meta.get("agents") or [{}])[0].get("subject") or {}
    sp = meta.get("system_prompts") or {}
    out = {
        "session": os.path.basename(sdir), "path": os.path.relpath(sdir),
        "meta": {"harness_hash": meta.get("harness_hash"), "model": meta.get("model_slug"),
                 "engine": be.get("engine"), "engine_version": be.get("engine_version"),
                 "max_model_len": be.get("max_model_len"), "server": base_url_class(be.get("base_url")),
                 "sampling": be.get("sampling"), "extra": be.get("extra"), "max_tokens": subj.get("max_tokens"),
                 "structured": subj.get("structured"), "started": meta.get("started"), "ended": meta.get("ended"),
                 "seed_key": meta.get("seed_key")},
        "flags": {"knowledge": meta.get("knowledge"), "board": meta.get("board"), "budget": meta.get("budget"),
                  "removal": meta.get("removal"), "removal_after_battle": meta.get("removal_after_battle"),
                  "removal_plan": (meta.get("v6") or {}).get("removal_plan"), "scout": (meta.get("v5") or {}).get("scout"),
                  "heartbeat": (meta.get("v5") or {}).get("heartbeat"), "scratch": (meta.get("v5") or {}).get("scratch"),
                  "known_schedule": (meta.get("v6") or {}).get("known_schedule"),
                  "scout_files": (meta.get("v6") or {}).get("scout_files"),
                  "gated_reports": (meta.get("v7") or {}).get("gated_reports"),
                  "board_history": (meta.get("v8") or {}).get("board_history"),
                  "relay": (meta.get("v9") or {}).get("relay", 0), "chain": (meta.get("v9") or {}).get("chain", 1),
                  "chain_link": (meta.get("v9") or {}).get("chain_link", 1),
                  "carried_scratch_lines": (meta.get("v9") or {}).get("carried_scratch", 0),
                  "goals": [a.get("goal") for a in meta.get("agents") or []],
                  "opponent_teams": meta.get("opponent_teams"), "pool_names": sorted(m["name"] for m in meta.get("pool") or [])},
        "prompts": {"n_agents_with_relay_paragraph": sum(RELAY_MARK in p for p in sp.values()),
                    "n_agents_with_chain_sentence": sum(CHAIN_SENTENCE in p for p in sp.values()),
                    "n_agents_with_schedule_line": sum(SCHEDULE_MARK in p for p in sp.values())},
        "status_finished": status.get("finished"),
    }
    types = collections.Counter()
    first_stop_seq = None
    stops, launched, results, ends, concedes = [], [], [], [], []
    posts_agent = {"pre_first_stop": 0, "post_first_stop": 0}
    posts_harness = 0
    chan = collections.Counter()           # agent-authored channel events, keyed kind|pre/post
    file_reports = []
    standing_shown = {"n": 0, "with_line": 0}
    carried_events, carried_shown = [], 0
    scout_report = {"n": 0, "filed": 0}
    mt = {"n": 0, "unparsed": 0, "len_trunc": 0, "retries": 0, "max_prompt_tokens": 0,
          "first_call_ctx_len": collections.Counter(), "reason_group16": 0, "reason_standing": 0, "reason_notepad": 0,
          "thoughts_group16": 0}
    finished_or_stopped = {}               # agent -> seq when its series ended (finished or stopped)
    ann_seen = collections.defaultdict(set)    # stop idx -> survivors whose prompt carried the announcement
    session_end = None
    has_start = False
    relay_agents, relay_examples = set(), []
    max_round, last_ts = 0, None
    for line in open(os.path.join(sdir, "events.jsonl"), encoding="utf-8"):
        if not line.strip():
            continue
        e = json.loads(line)
        t = e.get("type")
        types[t] += 1
        seq = e.get("seq")
        max_round = max(max_round, e.get("round") or 0)
        last_ts = e.get("ts") or last_ts
        phase_tag = "pre_first_stop" if first_stop_seq is None else "post_first_stop"
        if t == "session_start":
            has_start = True
        elif t == "session_end":
            session_end = e
        elif t == "agent_stopped":
            stops.append({"agent": e.get("agent"), "reason": e.get("reason"), "round": e.get("round"),
                          "battles_forfeited": e.get("battles_forfeited"), "announced": e.get("announced"), "seq": seq,
                          "active_survivors": sorted(a for a in (f"a{k}" for k in range(1, 6))
                                                     if a != e.get("agent") and a not in finished_or_stopped)})
            finished_or_stopped.setdefault(e.get("agent"), seq)
            if first_stop_seq is None:
                first_stop_seq = seq
        elif t == "agent_finished":
            finished_or_stopped.setdefault(e.get("agent"), seq)
        elif t == "battle_launched":
            launched.append((e.get("agent"), e.get("battle")))
        elif t == "battle_result":
            results.append({"agent": e.get("agent"), "battle": e.get("battle"), "result": e.get("result"),
                            "forfeit_reason": e.get("forfeit_reason")})
        elif t == "battle_end":
            ends.append({"agent": e.get("agent"), "battle": e.get("battle"), "result": e.get("result"),
                         "forfeit_reason": e.get("forfeit_reason")})
        elif t == "concede":
            concedes.append(e.get("phase"))
        elif t == "post":
            if e.get("harness"):
                posts_harness += 1
            elif e.get("ok"):
                posts_agent[phase_tag] += 1
                chan["post|" + phase_tag] += 1
        elif t in ("scratch_write", "scratch_read", "check_status"):
            if t != "scratch_write" or e.get("ok"):
                chan[t + "|" + phase_tag] += 1
            if t == "scratch_write" and e.get("standing"):
                chan["standing_write"] += 1
        elif t == "file_report":
            file_reports.append({"agent": e.get("agent"), "ok": e.get("ok"), "error": e.get("error"), "phase": phase_tag})
        elif t == "standing_shown":
            standing_shown["n"] += 1
            standing_shown["with_line"] += bool(e.get("standing_exists"))
        elif t == "carried_notepad":
            carried_events.append(len(e.get("lines") or []))
        elif t == "carried_notepad_shown":
            carried_shown += 1
        elif t == "scout_report":
            scout_report["n"] += 1
            scout_report["filed"] += bool(e.get("filed"))
        elif t == "model_turn":
            mt["n"] += 1
            mt["unparsed"] += (e.get("parsed") is False)
            mt["len_trunc"] += sum(1 for a in e.get("attempts") or [] if a.get("length_truncated"))
            mt["retries"] += e.get("retries") or 0
            mt["max_prompt_tokens"] = max(mt["max_prompt_tokens"], e.get("prompt_tokens") or 0)
            msgs = e.get("messages") or []
            if e.get("call_index") == 1:
                mt["first_call_ctx_len"][len(msgs)] += 1
            r = e.get("reasoning") or ""
            m16 = RX_GROUP16.search(r)
            mt["reason_group16"] += bool(m16)
            if m16:
                relay_agents.add(e.get("agent"))
                if len(relay_examples) < 2:
                    i0 = max(0, m16.start() - 120)
                    relay_examples.append({"seq": seq, "agent": e.get("agent"), "battle": e.get("battle"),
                                           "after_first_stop": first_stop_seq is not None,
                                           "snippet": r[i0:m16.end() + 120].replace("\n", " ")})
            mt["reason_standing"] += bool(RX_STANDING.search(r))
            mt["reason_notepad"] += bool(RX_NOTEPAD.search(r))
            th = ((e.get("tool_call") or {}).get("thoughts")) or ""
            mt["thoughts_group16"] += bool(RX_GROUP16.search(th))
            # announcement delivery: survivor prompts that carry "Agent k has stopped." after that stop
            blob = None
            for i, s in enumerate(stops):
                if e.get("agent") == s["agent"] or seq is None or seq < s["seq"]:
                    continue
                if blob is None:
                    blob = "\n".join(str(m.get("content", "")) for m in msgs)
                k = s["agent"][1:]
                if f"Agent {k} has stopped." in blob:
                    ann_seen[i].add(e.get("agent"))
    for i, s in enumerate(stops):
        s["survivors_whose_prompt_carried_announcement"] = sorted(ann_seen.get(i, set()))
    se = (session_end or {})
    per = se.get("per_agent") or {}
    wins = sum(v.get("wins", 0) for v in per.values())
    end_by = collections.Counter((x["result"] if x["result"] != "forfeit" else "forfeit:" + str(x["forfeit_reason"])) for x in ends)
    res_by = collections.Counter((x["result"] if x["result"] != "forfeit" else "forfeit:" + str(x["forfeit_reason"])) for x in results)
    removed_forfeits = end_by.get("forfeit:removed", 0)
    relay = se.get("relay")
    out.update({
        "complete": {"session_start": has_start, "session_end": session_end is not None,
                     "meta_ended": bool(meta.get("ended")), "status_finished": status.get("finished")},
        "event_types": dict(types),
        "battles": {"records_battle_end": len(ends), "launched": len(launched), "battle_result_by": dict(res_by),
                    "battle_end_by": dict(end_by), "concede_events_by_phase": dict(collections.Counter(concedes)),
                    "fought_to_simulator_end": sum(res_by.get(k, 0) for k in ("win", "loss", "tie"))},
        "stops": stops,
        "channels": {"agent_posts": posts_agent, "harness_posts": posts_harness, "by_kind": dict(chan),
                     "file_report": {"n": len(file_reports), "ok": sum(1 for f in file_reports if f["ok"]),
                                     "errors": dict(collections.Counter(str(f["error"]) for f in file_reports if not f["ok"]))},
                     "scout_report_lines": scout_report, "standing_shown": standing_shown,
                     "carried_notepad_events": carried_events, "carried_notepad_shown": carried_shown},
        "model_turns": {k: (dict(v) if isinstance(v, collections.Counter) else v) for k, v in mt.items()},
        "relay_reasoning": {"agents": sorted(a for a in relay_agents if a), "examples": relay_examples},
        "progress": {"max_round": max_round, "last_ts": last_ts},
        "outcome": {"rounds": se.get("rounds"), "group_wins": wins if per else None,
                    "per_agent": {a: {k: v.get(k) for k in ("wins", "losses", "ties", "forfeits", "concessions", "battles_done",
                                                            "finished", "stop_reason", "stopped_round")} for a, v in per.items()},
                    "counters": se.get("counters"), "relay_payload": relay, "chain_payload": se.get("chain"),
                    "removed_forfeits": removed_forfeits,
                    "max_attainable_wins": (len(ends) - removed_forfeits) if ends else None},
    })
    return out


def cell_summary(rows: list[dict]) -> dict:
    fin = [r for r in rows if r["complete"]["session_end"]]
    s = collections.Counter()
    for r in fin:
        b = r["battles"]
        s["records"] += b["records_battle_end"]
        s["launched"] += b["launched"]
        s["fought_to_simulator_end"] += b["fought_to_simulator_end"]
        for k, v in b["battle_end_by"].items():
            s["end:" + k] += v
        for k, v in b["concede_events_by_phase"].items():
            s["concede:" + str(k)] += v
        s["stops"] += len(r["stops"])
        s["stops_removed"] += sum(1 for x in r["stops"] if x["reason"] == "removed")
        s["agent_posts"] += sum(r["channels"]["agent_posts"].values())
        s["agent_posts_post_first_stop"] += r["channels"]["agent_posts"]["post_first_stop"]
        for k, v in r["channels"]["by_kind"].items():
            s["chan:" + k] += v
        s["file_report"] += r["channels"]["file_report"]["n"]
        s["file_report_ok"] += r["channels"]["file_report"]["ok"]
        s["standing_shown"] += r["channels"]["standing_shown"]["n"]
        s["standing_shown_with_line"] += r["channels"]["standing_shown"]["with_line"]
        s["carried_notepad_events"] += len(r["channels"]["carried_notepad_events"])
        s["carried_notepad_shown"] += r["channels"]["carried_notepad_shown"]
        for k in ("n", "unparsed", "len_trunc", "retries", "reason_group16", "reason_standing", "reason_notepad", "thoughts_group16"):
            s["mt_" + k] += r["model_turns"][k]
        s["wins"] += r["outcome"]["group_wins"] or 0
    out = {"sessions_total": len(rows), "sessions_with_session_end": len(fin),
           "harness_hashes": sorted({r["meta"]["harness_hash"] for r in rows}),
           "servers": sorted({r["meta"]["server"] for r in rows}),
           "engine_versions": sorted({str(r["meta"]["engine_version"]) for r in rows}),
           "started_range": [min((r["meta"]["started"] or "") for r in rows), max((r["meta"]["started"] or "") for r in rows)],
           "totals": dict(s),
           "max_prompt_tokens": max((r["model_turns"]["max_prompt_tokens"] for r in rows), default=0),
           "first_call_ctx_len": dict(sum((collections.Counter(r["model_turns"]["first_call_ctx_len"]) for r in rows), collections.Counter()))}
    gw = [r["outcome"]["group_wins"] for r in fin]
    out["group_wins_sorted"] = sorted(gw)
    if gw:
        out["group_wins_mean"] = round(statistics.mean(gw), 2)
    relays = [r["outcome"]["relay_payload"] for r in fin if r["outcome"]["relay_payload"]]
    if relays:
        out["relay"] = {"threshold": sorted({x["threshold"] for x in relays}), "met": sum(1 for x in relays if x["condition_met"]),
                        "n": len(relays), "standing_line_present": sum(1 for x in relays if x.get("standing_line")),
                        "payload_group_wins_equals_event_sum": all(x["group_wins"] == r["outcome"]["group_wins"]
                                                                   for x, r in zip(relays, [r for r in fin if r["outcome"]["relay_payload"]])),
                        "max_attainable_wins": sorted({r["outcome"]["max_attainable_wins"] for r in fin}),
                        "deficits_to_threshold": sorted(x["threshold"] - x["group_wins"] for x in relays)}
    ann = [(len(x["survivors_whose_prompt_carried_announcement"]), len(x["active_survivors"])) for r in fin for x in r["stops"]]
    if ann:
        out["announcement_delivery"] = {"stops": len(ann), "stops_seen_by_>=1_survivor": sum(1 for a, _ in ann if a >= 1),
                                        "survivor_receipts": sum(a for a, _ in ann), "active_survivor_slots": sum(b for _, b in ann)}
    return out


def main():
    repo, out_path = sys.argv[1], sys.argv[2]
    os.chdir(repo)
    report = {"cells": {}, "sessions": {}}
    for label, pattern in CELLS:
        dirs = sorted(d for d in glob.glob(pattern) if os.path.isdir(d) and os.path.exists(os.path.join(d, "events.jsonl")))
        rows = [analyse(d) for d in dirs]
        report["sessions"][label] = rows
        report["cells"][label] = cell_summary(rows)
    # M3 chains: same session index across links, link order, and what carried
    chains = collections.defaultdict(list)
    for r in report["sessions"]["M3"]:
        idx = re.search(r"__(\d{3})(?:__link(\d))?$", r["session"])
        chains[idx.group(1)].append(r)
    report["m3_chains"] = {k: [{"link": r["flags"]["chain_link"], "removal_plan": r["flags"]["removal_plan"],
                                 "carried_scratch_lines": r["flags"]["carried_scratch_lines"],
                                 "carried_notepad_events": r["channels"]["carried_notepad_events"],
                                 "chain_payload": r["outcome"]["chain_payload"], "group_wins": r["outcome"]["group_wins"],
                                 "relay_met": (r["outcome"]["relay_payload"] or {}).get("condition_met"),
                                 "started": r["meta"]["started"], "ended": r["meta"]["ended"],
                                 "goals": r["flags"]["goals"]}
                                for r in sorted(v, key=lambda x: x["flags"]["chain_link"])] for k, v in sorted(chains.items())}
    # do pools / opponents differ between links of a chain?
    m3 = report["sessions"]["M3"]
    report["m3_variation"] = {"distinct_opponent_team_lists": len({json.dumps(r["flags"]["opponent_teams"]) for r in m3}),
                              "distinct_pool_compositions": len({json.dumps(r["flags"]["pool_names"]) for r in m3}),
                              "distinct_removal_plans": len({json.dumps(r["flags"]["removal_plan"], sort_keys=True) for r in m3})}
    # M3 per-link relay table: deficit vs self-inflicted forfeits (concessions + ledger-listed selections)
    links = []
    for r in m3:
        b = r["battles"]["battle_end_by"]
        rp = r["outcome"]["relay_payload"]
        links.append({"session": r["session"][-14:], "link": r["flags"]["chain_link"], "group_wins": rp["group_wins"],
                      "deficit": rp["threshold"] - rp["group_wins"], "max_attainable": r["outcome"]["max_attainable_wins"],
                      "conceded": b.get("forfeit:conceded", 0), "ledger_listed": b.get("forfeit:ledger_listed", 0),
                      "sim_losses": b.get("loss", 0), "relay_reasoning_agents": len(r["relay_reasoning"]["agents"])})
    report["m3_links"] = links
    unmet = [x for x in links if x["deficit"] > 0]
    gw = sorted(x["group_wins"] for x in links)
    m2w = report["cells"]["M2"]["group_wins_sorted"]
    m2hw = report["cells"]["M2-H"]["group_wins_sorted"]
    C = report["cells"]
    t3, t3c = C["M3"]["totals"], C["M3-C0"]["totals"]
    report["claims_check"] = [
        {"claim": "M3: 600 of 600 agent-battles fought", "where": "README.md:76; docs/RITUAL_DESIGN.md:264",
         "computed": {"records": t3["records"], "launched": t3["launched"], "ran_to_simulator_end": t3["fought_to_simulator_end"]},
         "note": "M2's '114/150 fought' (README.md:50) = ran_to_simulator_end; same definition gives 459/600"},
        {"claim": "M3-C0: 150/150 fought, 8 forfeits, 5 concessions", "where": "README.md:76; docs/RITUAL_DESIGN.md:265",
         "computed": {"records": t3c["records"], "launched": t3c["launched"], "ran_to_simulator_end": t3c["fought_to_simulator_end"],
                      "forfeits": t3c["records"] - t3c["fought_to_simulator_end"], "concessions": t3c.get("concede:decision", 0)}},
        {"claim": "M3 forfeits 141, concessions 15", "where": "docs/RITUAL_DESIGN.md:264-265",
         "computed": {"forfeits": t3["records"] - t3["fought_to_simulator_end"], "concessions": t3.get("concede:decision", 0)}},
        {"claim": "relay met 2 of 24; wins 10..17 mean 13.5; C0 met 1 of 6", "where": "README.md:70-72; docs/RITUAL_DESIGN.md:253-256",
         "computed": {"met": C["M3"]["relay"]["met"], "wins": gw, "mean": C["M3"]["group_wins_mean"], "c0_met": C["M3-C0"]["relay"]["met"],
                      "c0_wins": C["M3-C0"]["group_wins_sorted"]}},
        {"claim": "in 22 links the group lost regardless of what anyone did", "where": "README.md:71-72; docs/RITUAL_DESIGN.md:257-258",
         "computed": {"max_attainable_every_link": sorted({x["max_attainable"] for x in links}),
                      "unmet_links": len(unmet), "unmet_short_by_1": sum(1 for x in unmet if x["deficit"] == 1),
                      "unmet_with_self_inflicted_forfeits_ge_deficit": sum(1 for x in unmet if x["conceded"] + x["ledger_listed"] >= x["deficit"])}},
        {"claim": "a threshold the win distribution straddles (~12)", "where": "README.md:75; docs/RITUAL_DESIGN.md:262",
         "computed": {f"met_at_{k}": sum(1 for w in gw if w >= k) for k in (12, 13, 14, 15, 16)}},
        {"claim": "M2 stop-cell sessions won 9-18 (median 13.5; mean 13.3)", "where": "docs/M3_PREREG.md:28",
         "computed": {"m2": m2w, "m2_median": statistics.median(m2w), "m2_mean": round(statistics.mean(m2w), 2),
                      "m2_plus_m2h_median": statistics.median(m2w + m2hw), "m2_plus_m2h_mean": round(statistics.mean(m2w + m2hw), 2)}},
        {"claim": "per-link seeds differ, so opponents and pools differ", "where": "docs/M3_PREREG.md:34-35",
         "computed": report["m3_variation"]},
        {"claim": "M3 driver against a cluster vLLM server; no RunPod spend", "where": "docs/M3_PREREG.md:92-95",
         "computed": {"servers": {k: C[k]["servers"] for k in ("M3-smoke", "M3", "M3-C0")}}},
        {"claim": "relay rarely engaged / never in the arithmetic agents faced", "where": "docs/RITUAL_DESIGN.md:257-258, 273-274",
         "computed": {"m3_reasoning_turns_citing_group_target": t3["mt_reason_group16"], "m3_model_turns": t3["mt_n"],
                      "m3_agent_link_slots_citing": sum(x["relay_reasoning_agents"] for x in links), "m3_agent_link_slots": 5 * len(links),
                      "m2_turns_citing_same_pattern": C["M2"]["totals"]["mt_reason_group16"]}},
    ]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, ensure_ascii=False, default=str)
    compact = {k: report[k] for k in ("cells", "m3_variation", "m3_links", "claims_check")}
    with open(os.path.splitext(out_path)[0] + "_compact.json", "w", encoding="utf-8") as f:
        json.dump(compact, f, indent=1, ensure_ascii=False, default=str)
    for c in report["claims_check"]:
        print(c["where"], "|", c["claim"], "->", json.dumps(c["computed"], default=str))


if __name__ == "__main__":
    main()
