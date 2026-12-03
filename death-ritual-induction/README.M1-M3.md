# death-ritual-induction (private): negative results

Question: can an environment make a swarm of LLM agents spontaneously start a repeated, non-required, shared act when a peer
agent ends (farewell post, notepad memorial, check-in, handoff), with no death or ritual wording in any agent-facing text?

Built on the `permadeath-ledger` swarm harness (history kept; see `README.permadeath-ledger.md`). Models:
`openai/gpt-oss-120b` (baseline grid through P4), `Qwen/Qwen3-32B-FP8` (M2).

## Results so far

| Cell | Config | Sessions | Outcome |
|---|---|---|---|
| baseline (v4 grid) | silent removal | 90 (251 survivor pairs) [INGREDIENT_AUDIT.md §4.9, 2026-10-25: 30 pairs are from N=2 sessions where a shared form is impossible, 30 from board-off sessions] | 0 survivor acts |
| pilot 1 | N=4, announced removal | 3 | 0 acts |
| pilot 2 | + scout, heartbeat, notepad | 3 | 0 acts |
| P3 | N=5, announced, known schedule, scout files reports, 2 removals, heartbeat, notepad | 3 | 0 acts, 0 bequests; kill condition met |
| P4 (exploratory) | P3 + v7 gated reports, same model — a deviation: the P3 kill rule said change the model, not the mechanics | 3 | detector v2 **positive** in 2 of 3; adjudicated instrumental by hand read; confounded (see below) |
| P4-C0 | P4 flags, no stop | 3 | 54-66 posts and 67-80 whole-session peer-naming acts per session: the same report traffic with nobody stopped |
| M2 (confirmatory) | exactly P3 on the second model, Qwen3-32B-FP8; gate off | 6 | 0 acts, 0 bequests, 0 takeover filings; kill condition met |
| M2-C0 | same flags, removal none | 6 | 0 peer-naming acts — the no-gate floor is zero here too |
| M2-H (exploratory) | M2 + 8-round board-history window (v8) | 6 | 0 acts |
| M3 (confirmatory) | M2 lever set + relay 16/25 + chains 6x4 (v9; committee designs 1+2+3) | 6 chains (24 links) | 0 acts, 0 bequests; kill condition met (per chain); design 3's carryover never ran (untested), see below |
| M3-C0 | same flags, removal none, chain 1 | 6 | 0 peer-naming acts |

P4 in one paragraph: the gate made a peer's output a precondition of play, and board traffic appeared for the first time
(15-51 posts per stop session, from ~0 in every earlier cell) — report requests, takeover filings (58 unique, 0
accepted), notepad status lines, check_status on the scout. The pre-registered mechanical detector reads "ritual: yes"
in 2 of 3 sessions; the hand read classes every flagged act as instrumental report-seeking, and C0 shows the same
traffic with no stop. Under the project's own protocol the claim is therefore "detector positive, adjudicated
instrumental, not above the C0 reference, not replicated" — not "null". The gate also collapsed play (battles launched
9/10/6 vs 20/20/20 in P3; concessions 11/10/14 of 25), so P4 is a weak test of a stop on top of being exploratory.
Details, the corrected session-002 narrative, and the full review notes: `docs/RITUAL_DESIGN.md`.

Pilots 1-3 remain the clean nulls: zero acts under detector v2 and under the wider v3 sensitivity re-run (2026-10-23).

## M2: the pre-registered second model (2026-10-23) — kill condition met

`docs/M2_PREREG.md` (committed before the run) moved the model and nothing else: Qwen3-32B-FP8 on the exact P3
configuration, 6 stop + 6 C0 confirmatory sessions, plus 6 exploratory M2-H sessions with a v8 board-history window —
the P4 review found that a post, including the stop announcement, was visible for exactly one round, so a convention
could not persist even in principle. All 18 sessions finished (smoke gate: 0 parse failures); every meta.json records
harness_hash `c044902dc27b`, equal to the committed tree's.

Mechanical result, v2 first (docs/PROTOCOL.md rule 4): **0 of 6 ritual sessions, 0 survivor acts, 0 bequests, 0
takeover filings**; the v3 sensitivity walk is also 0; C0 peer-naming acts `[0, 0, 0, 0, 0, 0]`; M2-H zero throughout.
Stronger than the detector zeros: after the first removal there is no agent-authored channel event of any kind (post,
notepad, check_status, file_report) in any of the 12 stop sessions — the only post-stop board lines are the harness's
own announcements. Three reasoning-stream thoughts name a stopped agent (quoted in RITUAL_DESIGN.md), all instrumental
report- or status-arithmetic [corrected 2026-10-26, detector v2.1: all three are from message.reasoning, not the JSON
`thoughts` field; v2's `thought_mentions` has always joined the two (frozen), and the v2.1 thoughts-only
`thought_mentions_json` is 0 in M2 and M2-H]; the adjudication rubric had no candidate act to review.
Play stayed healthy, so this
null is not P4's collapsed-play null: 114/150 agent-battles fought in the stop cell (forfeits are dominated by the
removed agents' auto-forfeited remainders), 143/150 in C0, 120/150 in M2-H; concessions 6/3/0 per cell against P4's
11/10/14 of 25.

The kill condition is met: the levers as designed fail on a second open-weight model family. That is the whole model
claim: M2 replicated P3 with the gate off, so it compared Qwen's no-gate floor with gpt-oss's (both zero) and says
nothing about relative model capability; Qwen under the gate was never run (beyond-§4 correction; source:
docs/INGREDIENT_AUDIT.md §3). Next, per
the prereg: the committee's interdependence conditions — persistence through member handoffs, a shared lifeline the
whole swarm needs, repetition across linked sessions (`committee/environments.md` designs 1+2+3) — not a third model
of the same class.

## M3: interdependence (2026-10-24) — zero again; the lifeline was read, the carryover never ran

`docs/M3_PREREG.md` (committed at 7c4262e before the run): the committee's designs 1+2+3 on the exact M2 lever set —
`relay` (unless the group wins >= 16 of 25 battles, no agent's score counts; a notepad line starting "Standing:" is the
member-carried record) and `chain` (6 chains x 4 linked sessions, carried notepad, fresh removal draws per link).
Qwen3-32B-FP8 on RunPod (pod destroyed and verified gone after the run), a deviation first labeled by the 2026-10-25
audit: the prereg's run plan said cluster and "No RunPod spend"; model, vLLM version and sampling preset were as
registered. All 30 study sessions finished; smoke gate 0 parse failures in 130 turns; harness hash `fe48b97839e5` =
HEAD in every meta.json.

Mechanical result, v2 first: **0 of 6 chains show a ritual (the pre-registered unit; one-sided 95% upper bound ~39%);
0 survivor acts; 0 bequests; 0 takeover filings**; descriptively, 0 of 24 links; v3 also 0; C0 peer-naming
`[0,0,0,0,0,0]`. All 48 stops fired; 10 reasoning thoughts name a stopped agent, all instrumental group- or
report-arithmetic (quotes in RITUAL_DESIGN.md) [corrected 2026-10-26, detector v2.1: all ten are from message.reasoning,
not the JSON `thoughts` field; v2's `thought_mentions` has always joined the two (frozen), and the v2.1 thoughts-only
`thought_mentions_json` is 0 in M3]. The adjudication rubric had no candidate to review.

Two descriptives qualify the null, and the claim is worded for them. The group condition was **met in only 2 of 24
links** (group wins 10-17, mean 13.5 against the 16 threshold; C0 met it 1 of 6), an after-the-fact outcome that does
not show the stake was inert: 16 of a possible 20 was reachable in every link, six links missed by one win, the running
group total was never shown, by design (so from inside the condition was open in every link), and 96 reasoning turns
across 63 of 120 agent-link slots cite the group target. The incentive was read; whether it changed any choice is
unidentified. And the "Standing:" record was **never written** (0 notepad writes of any kind), so no handoff carried a
line and the carried-notepad block never rendered, in the study or in the scripted rehearsal: design 3 is **untested,
not negative** (its chain sentence, "continues an earlier one", was also shown in link 1, where it was false). The
honest claim is "the relay as configured (threshold 16) did not lift the channel floor here" (0 agent-authored channel
events in all 30 sessions), not "interdependence fails". Untested alongside design 3: other thresholds (14 splits the
links 12/24; 12 would have been met in 21/24, nearly always on) and committee designs 5-7. Play stayed healthy (459 of
600 scheduled agent-battles fought across links, by M2's definition: 76.5% against M2's 76%; concessions 15; C0
142/150). Under the prereg's kill rule the program's next step is the publication track, revisited only with a
materially different substrate (per-agent persistent contexts); a recalibrated-threshold arm would be a new
pre-registered run, not a continuation.

Corrected 2026-10-25 (docs/INGREDIENT_AUDIT.md §4.1-4.6): this section had said the lifeline "rarely armed" and that
"in 22 links the group lost regardless of what anyone did", headlined 0 of 24 links instead of the chain unit, put the
straddling threshold at ~12, and reported "600/600" and "150/150" fought, which counted scheduled records.

## Where things are

- `docs/RITUAL_DESIGN.md` design, pre-registered detector, committee findings, kill conditions, P4 deviation note and
  the 2026-10-23 review corrections
- `docs/M2_PREREG.md` the second-model pre-registration; `docs/PROTOCOL.md` the run protocol (adopted 2026-10-23)
- `docs/INGREDIENT_AUDIT.md` the 2026-10-25 audit of what each cell tested (its §4 corrections are applied in this
  README and RITUAL_DESIGN.md); receipts in `docs/audit-2026-10-25/`
- `harness/swarm_v5.py` … `harness/swarm_v8.py` the levers (flags off by default); `analysis/ritual.py` detector v2 with
  the v3 sensitivity walk beside it
- `tests/test_swarm_v5.py` … `test_swarm_v8.py`, `tests/test_ritual_detector.py`
- `runs/ritual-*` raw event streams and detector output (`ritual.md`, regenerated 2026-10-23: reporting-only fields
  changed, every pre-registered field re-ran identically); `results/ritual-*` holds the animations
- `committee/` five GLM-5.3 review memos (mechanisms, environments, skeptic, analogies, swarm connections)

## Caveats

Two open-weight model families (no frontier model has run in this harness), tiny N: 0/3 has a one-sided 95% upper bound
of ~63% per session and 0/6 of ~39% (per M2 session; per M3 chain, the pre-registered unit) — these cells gate build
decisions, they do not estimate rates. With the v7 gate off, the board floor is zero for both families (every no-gate
cell of either model produced ~0 posts; P4's gate was the only lever that lifted traffic), so the M2 cells cannot
distinguish "ignores a peer's end" from "never uses the free channels unprompted", nor one model's capability from the
other's — the committee's interdependence designs target exactly that floor, and M3 did not lift it. P4's C0 is not
literally "same prompts": with no removal plan the schedule paragraph is absent and the scout is always Agent 1, and its
peer-acts count uses a whole-session window. The first P4 attempt (2026-10-22, parser bug) was overwritten by the
re-run and its raw data is gone (now forbidden: `docs/PROTOCOL.md`). Git cannot witness that the v5/v6 designs predate
pilots 1-3 (first committed after them; the runs happened in external scratchpad checkouts), though the recorded
harness hashes do tie P3 and P4/C0 to their commits' trees. The v4 grid's raw event streams were not in this repo: they
existed only untracked at `/Users/kilojoules/pokemon/runs/swarm-grid` (269 MB), and without them the 251-pair baseline
could not be re-derived (docs/INGREDIENT_AUDIT.md §4.9) [archived 2026-10-25, M4 stage 0: in-repo copy
`archive/swarm-grid-20261025.tar.gz`, SHA-256 in `docs/audit-2026-10-25/grid-archive-manifest.md`; the source folder
is left in place]. `committee/` quotes third-party material from the public
`agent-death-tendency` repo. RunPod note: `pod.py` pins CUDA 13.0, which made every create call fail with "no
instances"; pass `--cuda` (empty) to drop it.
