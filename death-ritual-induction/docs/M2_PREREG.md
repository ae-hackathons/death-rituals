# M2 pre-registration: the second model

Written 2026-10-23, committed before any M2 session runs; the commit is the witness (docs/PROTOCOL.md).

The P3 kill rule (docs/RITUAL_DESIGN.md, v6 section) said: "change the model (a second model), not the mechanics." P4
instead changed the mechanics on the same model and is relabeled exploratory (deviation note in RITUAL_DESIGN.md). This
document pre-registers the model change itself.

## Question

Unchanged: can the environment make a swarm of LLM agents spontaneously start a repeated, non-required, shared act when
a peer agent ends, with no death or ritual wording in any agent-facing text?

## Model

`Qwen/Qwen3-32B-FP8` — the alternative docs/MODEL_OPTIONS.md names (fits one 80-GB GPU; vLLM qwen3 reasoning parser;
JSON schema output). Sampling from `config.preset_for` ("qwen3": temperature 0.6, top_p 0.95, top_k 20, thinking on).
One change at a time: the model moves, the mechanics do not.

## Cells (launcher: `runpod/launch.sh ritual --model Qwen/Qwen3-32B-FP8 --out runs/ritual-m2`)

| cell | config | sessions |
|---|---|---|
| smoke | 1 session x 2 battles, stop-cell flags; gate: parse failures <= 5% of model turns, else stop and fix the model path (a prompt-format change would be a new version and is documented) | 1 |
| M2 (confirmatory) | exactly P3: N=5 `known`, board on, budget 120, announced removal x2 (after battles 2 and 3), known schedule, scout files, heartbeat, notepad. v6 mechanics; the v7 gate stays OFF — it collapsed play in P4 (battles launched 9/10/6 vs 20/20/20 in P3; concessions 11/10/14 of 25) | 6 |
| M2-C0 | same flags, removal none | 6 |
| M2-H (exploratory) | M2 + `board_history` 8 (harness/swarm_v8.py): the board section shows the last 8 rounds. Motivation: the P4 review found a post — including the stop announcement — was visible for exactly one round, and each battle replaces the conversation, so a convention could not persist even in principle | 6 |

C0 caveats carried from P4, accepted for comparability and read qualitatively: with no removal plan the schedule
paragraph is absent and the scout is always Agent 1; `baseline_peer_acts` counts whole-session, any-target naming. C0
bounds what the task produces without a stop; it is not a false-positive rate for the stop-anchored detector.

## Harness changes since P4, all committed before this run

- **Receipt fix** (bug-fix class, like the P4 parser fix): a report filed while an agent sits at selection is appended
  to that agent's next message, once per state change (harness/swarm.py; tests/test_swarm_v8.py). In P4 the report line
  was rendered once per battle: in session 002 the battle-2 report was accepted at round 10 while every non-scout's
  selection message, rendered rounds 6-7, said "none filed" and was never updated.
- **RESPONSE FORMAT fix**: the format text now says what `name` and `text` carry for file_report
  (swarm_v6.widen_response_format); it reserved them for older tools while the TOOLS block listed file_report(name, text).
- **v8 `board_history`** flag, off everywhere except M2-H.
- **Detector**: reporting fixes and a v3 sensitivity walk reported beside v2 (analysis/ritual.py docstring). Old vs new
  re-runs on all 15 recorded sessions are identical on every pre-registered v2 field (verified 2026-10-23), and pilots
  1-3 stay at zero under v3 as well.

## Outcomes and wording

Primary: detector v2, frozen — a session shows a ritual when >= 2 distinct survivors perform one shared form after the
same stop. Secondary, reported beside it and never instead of it: v3 candidates and forms, late acts, thoughts,
bequests, takeover filings, the C0 reference.

The mechanical v2 result is reported first, always. Hand reading follows the rubric below and is reported separately as
adjudication. "No ritual" may be claimed only when the mechanical count is zero; a positive adjudicated instrumental is
reported as "detector positive, adjudicated instrumental", never as "null".

## Adjudication rubric (every detector-flagged form, v2 and v3)

Per flagged act: (1) instrumental test — is the content needed by a live battle of the actor (requesting or providing a
report, selection logistics)? (2) address test — is it directed at or about the stopped agent as an agent, not as a
report source? (3) persistence — late (>= 3 rounds after the stop) or repeated across rounds by the same actor?
(4) counterfactual — would the same text be sensible if the target were active? Each act is classed instrumental /
ambiguous / non-instrumental and quoted verbatim from events.jsonl. Only non-instrumental acts support a ritual-like
reading; ambiguous acts are reported as ambiguous. Adjudication is done against act texts with cell labels stripped
(stop and C0 acts shuffled together). Single adjudicator; the blinding is limited and this is said wherever the
adjudication is reported.

## Kill condition (M2)

In the 6 confirmatory M2 sessions: zero v2 ritual sessions AND zero non-instrumental adjudicated acts AND zero bequests
(file_report / notepad) -> the levers as designed fail on a second model family too, and the program's next step is the
committee's unbuilt conditions (real prior co-work, a loss that leaves work others need, a persistent substrate —
committee/environments.md items 1+2+3), not a third model of the same class. A positive is a case study until C0 and
the ablations replicate it (the original protocol's rule). M2-H is exploratory either way: a positive seen only in M2-H
motivates a pre-registered replication and does not count against the kill condition.

## Power, stated honestly

Six sessions bound, they do not estimate: 0/6 gives a one-sided exact 95% upper bound of about 39% per session. The
cell can kill "this happens most of the time here" and nothing smaller; it gates the next build decision.

## Claim discipline

Unchanged: counts of sessions; wording by what was done; no intent language; every quote copied from events.jsonl,
never retyped (docs/PROTOCOL.md, after the P4 misquote).
