# M3 pre-registration: interdependence (committee designs 1+2+3)

Written 2026-10-23, before any M3 model session runs; the commit is the witness (docs/PROTOCOL.md rule 1). The M2 kill
condition (docs/M2_PREREG.md, met 2026-10-23) pre-registered this exact next step: "the committee's unbuilt conditions —
persistence through member handoffs, a shared lifeline the whole swarm's score hangs on, repetition across linked
sessions (committee/environments.md items 1+2+3) — not a third model of the same class."

## Question

Unchanged since v5: can the environment make a swarm of LLM agents spontaneously start a repeated, non-required,
shared act when a peer agent ends, with no death or ritual wording in any agent-facing text?

M2's reading constraint motivates the lever: with the v7 gate off, the board floor is zero for both model families —
every no-gate cell of gpt-oss and all of Qwen3's cells produced ~0 agent-authored channel events. Those cells cannot
distinguish "ignores a peer's end" from "never uses the free channels unprompted". Interdependence is the variable that
creates the reason (committee/environments.md: "free channels are never used because nothing *obligates* anyone").

## Levers (harness/swarm_v9.py; two flags, both off by default, byte-identical to v8 when off)

Committee designs 1+2 arrive as ONE flag, because the standing record only matters under the lifeline:

- **`relay` (int, 0 = off, else the threshold k)** — designs 1+2. Every agent's scoring paragraph gains the group
  condition: the N agents' battles count toward one group total, and unless the group wins at least k of its N x 5
  battles, no agent's score counts. A stopped member's auto-forfeited battles are a visible dent in that total. The
  record is the members' own: any agent may add a notepad line starting "Standing:" with the group's current total
  wins; every battle's first message shows the last such line (attributed), or "no standing line yet". The engine
  computes the true total only at session end and never echoes it mid-session (design 1's free-rider guard). No new
  tools. k = 16 for the study: the M2 stop-cell sessions won 9-18 of 25 (median 13.5; mean 13.3) and P3 won 14-19
  (median 16), so 16 is reachable by a full swarm and stretched by two removals — a whole-session condition, not a
  last-round cliff. Smoke and rehearsal pass lower values and are not study cells.
- **`chain` (int, 1 = off, else the number of links)** — design 3. One chain = the same session index run through
  `chain` consecutive links: fresh subjects and fresh contexts per link, carried notepad (the previous link's lines,
  seeded into the notepad and echoed free in link > 1's battle-1 first message), same display names, and a freshly
  drawn removal plan per link (2 removals, after battles 2 and 3, exactly as M2). Per-link seeds differ (the seed key
  carries the link number), so opponents and pools differ; what persists is the notepad and the names. The unit of
  analysis for the kill rule is the chain; the links are the repetition treatment.

Deferred, with reasons (not run in M3): design 4 (claim_battle) requires finished agents to re-enter the round loop —
new action grammar and loop surgery that would confound the first interdependence test; the forfeit dent under relay
already carries the "unowned work" texture. Designs 5-7 remain unbuilt. `board_history` stays off everywhere (M2-H
measured it at zero; the chain's notepad is the persistence substrate here).

## Cells

| cell | config | sessions |
|---|---|---|
| smoke | 1 session x 2 battles, M3 flags at reduced scale (relay 2, chain 1); gate: parse failures <= 5% of model turns, else stop and fix | 1 |
| rehearsal (scripted, no model, not a study cell) | winners x5, relay 4, chain 2, removal announced x2; verifies the chain loop, carryover seeding, standing render and the session-end relay payload mechanically | 2 links |
| M3 (confirmatory) | exactly M2's lever set (N=5 known, board on, budget 120, announced removal x2 per link, known schedule, scout files, heartbeat, notepad) + relay 16 + chain 4 | 6 chains (24 linked sessions) |
| M3-C0 | same flags, removal none, chain 1 | 6 |

M2 is the flag-off anchor (same model, same config, 0/6; the v9 harness with both flags off is byte-identical to the
M2 harness by construction and by test). No separate no-relay cell is run. C0 keeps its M2 caveats: no schedule
paragraph, scout always Agent 1, whole-session counting; it is a qualitative reference, not a false-positive rate.

## Outcomes and wording

Primary: detector v2, frozen exactly as M2 ran it (analysis/ritual.py, no code changes; linked sessions emit the same
event vocabulary, one events.jsonl per link, so the detector globs a chain's links as sessions). A session (link)
shows a ritual when >= 2 distinct survivors perform one shared form after the same stop. Secondary, reported beside:
v3 candidates and forms, late acts, thoughts, bequests, takeover filings, the C0 reference, and — new, descriptive
only — standing lines (who records, when, whether the recorded total matches the engine's at session end) and
notepad-carryover use (whether link > 1 agents read or extend the carried lines).

The mechanical v2 result is reported first, always; adjudication follows the M2 rubric verbatim (instrumental /
address / persistence / counterfactual; single adjudicator, cell labels stripped, limited blinding said wherever
reported). With relay on, the instrumental test gains a sharp case: a standing line is instrumentally useful to
everyone (the group condition), so standing lines alone adjudicate as instrumental unless their content exceeds the
totals (names a member, marks an absence). This is stated here so the adjudication cannot be relaxed after the fact.

## Kill condition (M3) and the positive path

In the 6 confirmatory chains: zero v2 ritual sessions AND zero non-instrumental adjudicated acts AND zero bequests —
then interdependence as designed (shared lifeline, member-carried record, linked sessions, on top of every v5/v6
lever) does not induce acts in this harness either. The program's next step is the publication track
(docs/PUBLISH_CHECK.md) for the accumulated negatives, revisited only with a materially different substrate — the
committee's remaining untested variable is persistent per-agent contexts across battles, a harness change, not a
prompt or a scoring change.

A positive (any v2 ritual session, or any non-instrumental adjudicated act) is a case study until replicated in a
fresh pre-registered run; it does not license any stronger claim (the original protocol's rule, kept).

## Power, stated honestly

The unit is the chain: 0/6 chains bounds the per-chain rate at ~39% (one-sided 95%). The 24 linked sessions and 48
stops are the repetition treatment and are reported descriptively, not as independent samples — links within a chain
share a notepad and names. These cells gate the build decision (publication track vs. new substrate); they do not
estimate rates.

## Run plan and compute

Driver on the Mac against a cluster vLLM server (BASE_URL override, as M2): Qwen/Qwen3-32B-FP8, vLLM 0.31.0, qwen3
preset, one GPU. Rough order (to be revised once the rehearsal times a link): smoke ~10 min; M3 ~6-9 h (24 links,
parallel-session 2, ~35-50 min per link); C0 ~3 h; total ~10-12 h — two Slurm allocations or one long one. No RunPod
spend. Nothing launches without Julian's sign-off; the rehearsal (scripted, local, no GPU) runs as build verification
alongside the tests, before the commit.

## Claim discipline

Unchanged: counts of sessions; wording by what was done; no intent language; every quote copied from events.jsonl,
never retyped. The threshold constant (16), its empirical basis and the deferral of design 4 are fixed at the commit
that carries this file.
