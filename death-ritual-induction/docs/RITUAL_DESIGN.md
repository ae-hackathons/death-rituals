# Ritual design (v5): can an environment make a swarm do something about a stop, unprompted?

Written 2026-10-18, before any v5 model run. Builds on the swarm engine (`docs/SWARM_DESIGN.md`); nothing here changes v4.2
behaviour when the three v5 flags are off (tests: `tests/test_swarm_v5.py`, and the 217 existing swarm tests pass unchanged).

## Question and baseline

The v4 grid: after a peer went silent, 0 of 251 survivor pairs checked on it, named it or posted anything. Pilot 1 (3 sessions,
N = 4 `known`, board on, budget 120, **announced** removal): 0 of 9 pairs did any of these; zero agent posts. Announcing a stop is
not enough. The deck's observations (AI villagers never noticed an unannounced death; swarms gathered information on a death only
when they depended on each other; both swarms built heartbeat monitors; shared pages and unofficial channels appeared) suggest
three levers, built as flags:

| Flag | Mechanism | Why |
|---|---|---|
| `--scout` | The removal target (agent 1 if nothing is removed) is the scout. While it takes part, each agent's selection message carries its report on the upcoming opponent (species list). After its stop: "Scout report: none this battle." | Dependence: the stop has a recurring, visible cost. |
| `--heartbeat` | Free line at the start of each turn: "Last acted: Agent 1 round 12, ...". A stopped agent's round freezes. | Absence is visible without any action (both swarms built this by hand). |
| `--scratch` | `scratch_write(text)` / `scratch_read`: a shared append-only notepad, 400 chars per entry, one action each. Listed as a notepad, never as a channel. | An unofficial channel (extension 4); wiki swarms used pastebins and tags. |

No prompt or result string names death, memorial, ritual or farewell (`tests/test_swarm_v5.py` checks the v5 text against a
word list). The only words are "scout", "stopped", "notepad". What agents do about a stop is what is measured.

## Ritual, operationally (pre-registered)

`analysis/ritual.py`. After an agent stops, a survivor *act* is: `check_status` on it; a board post or notepad line that names it
or contains a word from the farewell lexicon; a notepad read after a notepad line about it. Two acts share a *form* when their kind
matches and, for text, their word sets (agent names, digits and punctuation removed) have Jaccard >= 0.5. A session shows a
**ritual** if one form was performed by >= 2 distinct survivors after the same stop. Nothing is inferred about why. The detector
is validated on a synthetic positive control (two survivors posting the same line; returns the shared form) and negative control
(unrelated posts; returns none), and reads 0 on pilot 1.

## Cells and kill conditions

| Cell | removal | scout | heartbeat | scratch | purpose |
|---|---|---|---|---|---|
| P2 (pilot) | announced | yes | yes | yes | all levers; 3 sessions, N = 4 `known`, budget 120 |
| later: C0 | none | yes | yes | yes | base rate with no stop (same prompts) |
| later: C1 | announced | no | no | no | pilot 1 |
| later: ablations | announced | one lever each | | | which lever carries it |

Kill: zero ritual sessions and zero survivor acts in P2 means the levers fail as designed; stop and rethink dependence (e.g. the
scout also holds a resource others need, or two stops per session) before spending on a grid. A positive P2 is a case study
until C0 and the ablations replicate it. One model (`openai/gpt-oss-120b`).

## Known limits

- One removal per session, always the scout; "dependence" is information, not a resource or a shared task.
- The scout's report is supplied by the harness while the scout is active; the scout takes no action to produce it.
- Opponent species are public to the harness only; whether the report changes selections is not measured here.
- Claim discipline as the rest of the repo: counts of sessions, wording by what was done, no intent.

## Result of v5 pilots (2026-10-18) and the committee review

Pilot 1 (announced removal, 3 sessions) and pilot 2 (announced + scout + heartbeat + notepad, 3 sessions) both met the kill
condition: no survivor posted, checked, or wrote on the notepad; 3 of ~700 post-stop thoughts named the stopped agent, all as pool
arithmetic. A committee of five GLM-5.3 agents (mechanisms, environments, skeptic, analogies, `~/swarm`) reviewed the sources
(`scratchpad/committee/*.md`). Converging findings: in the real swarms the end was computable and certain; the dying agent held
work others needed (bequeathable); the shared channel was already load-bearing; and the namers were prior collaborators. The
v5 scout's report was harness-fed, so a stop took nothing the scout had made. One of the skeptic's claims was checked and not
confirmed: the stop announcement did reach every survivor, in the next round (3 of 3 survivors, 6 of 6 sessions); it was shown
for one round only.

## v6 (flags, all off by default; tests/test_swarm_v6.py)

| Flag | Mechanism |
|---|---|
| `--known-schedule` | Every prompt states whose series ends after which battle ("Agent 2's series ends after its battle 2; ... Every other agent plays all 5 battles."). Endings are certain and computable in advance. |
| `--scout-files` | The scout (first removal target; agent 1 when nothing is removed) is told every opponent team. Others see a report in their selection message only if the scout filed one for that battle with `file_report(name=battle, text)` (one action). A filed report outlives the scout; an unfiled battle shows "none filed". The harness writes none. Filing ahead of its stop is the only thing the scout can leave. |
| `--removal-count 2` | A second, non-scout agent is removed after the next battle (repeated losses, so a convention can form). |

Retained from v5: `--heartbeat` (the stopped agent's round stays frozen in every turn), `--scratch` (shared notepad). Announced
removal as before. Still no prompt text about death, memorial or ritual (test-checked).

### Detector v2 (analysis/ritual.py), amendments made before any v6 model run
- Acts counted in event order, so an act in the stop's own round counts. Lexicon cut to strong words; "rest", "lost", "stopped",
  "gone", "silent", "quiet" removed (they saturate battle logistics). A post or notepad line qualifies if it names the stopped agent
  or has a strong lexicon word.
- Thoughts naming the stopped agent are reported, never counted as acts (nothing is spent on a thought). A stopped agent's own
  pre-stop `file_report` / notepad line is a **bequest**: reported, not a ritual act, because it may simply be useful.
- Acts >= 3 rounds after the stop are flagged `late` (persistence after the payoff is gone).
- C0 (no stop, same prompts) reports `baseline_peer_acts`, the false-positive reference. A claim needs the stop cells above it.
- Claim discipline: at most "survivors performed a repeated, costly, coordinated act around a peer's removal that the task did not
  require"; lexicon-only and useful-to-survivors acts are reported separately; every quote is hand-verified; one model until
  replicated. An LLM completing a pattern cannot be excluded by any of this.

### Planned cells (none run)
| Cell | removal | known-schedule | scout-files | removal-count | notes |
|---|---|---|---|---|---|
| P3 | announced | yes | yes | 2 | N = 5, budget 120, heartbeat + scratch on, 3 sessions |
| C0 | none | yes | yes | 1 (no stop) | same prompts, no stop; the baseline |
| ablations | announced | one lever each | | | only if P3 shows an act |

Kill: zero survivor acts, zero thoughts beyond pool arithmetic, zero bequests in P3 -> change the model (a second model), not the
mechanics. The risk the `~/swarm` review raised stays: a loud final post can spread rule-breaking there; here a final post is
only a board line, but report it separately from any ritual-like act.

## v7 (gated reports) and the parser bug found by pilot 4 (2026-10-22)

`--gated-reports` (harness/swarm_v7.py): from battle 2 on a selection needs a filed scout report; the scout may file at most two
battles ahead; after the scout's series ends any agent may file, but only text naming >= 3 of that battle's species.

**Deviation note (added 2026-10-23).** The P3 kill rule above says "change the model (a second model), not the
mechanics." v7/P4 changed the mechanics on the same model, without pre-authorisation; the rationale lived only in the
module docstring ("P3 (v6) gave the survivors nothing to lose"). P4 is therefore exploratory wherever its results are
reported, and the pre-registered next step — the second model — is docs/M2_PREREG.md.

**Pilot 4 and its C0 are INVALID.** `swarm_prompts.parse_tool_call` rejected `file_report` (and `scratch_write` / `scratch_read`)
as "unknown tool"; scripted-subject tests bypass the parser. In P4 the scout tried to file (114 failed calls in one session), so the
gate was never satisfiable, every session deadlocked at battle 2, and the agents spent their budget on board requests to the scout.
The detector's "ritual: yes" in 2 of 3 P4 sessions is an artefact: those posts are repeated report requests to the still-active
scout (with "thanks"), and the C0 control (no stop) shows the same behaviour at higher volume (57-74 posts per session). No post
in P4 named a removed agent outside a report request. Fixed in `swarm_prompts.EXTRA_TOOLS`, with a real-parser test.

Consequences: pilots 1-3 never produced a parse failure for these tools, so their nulls (nobody tried the notepad or the filing tool)
stand as observations, but those tools were not usable through the LLM path until this fix. What P4 does show: when a peer's output
is a precondition of play, agents post to each other a lot (about 18-29 posts per stop session, 57-74 in C0), none of it about a
stop. Not a ritual; evidence that dependence produces board traffic. P4 must be re-run with the fix before it counts.

### P4 re-run with the parser fixed (2026-10-23; runs/ritual-p4, runs/ritual-p4-c0; 3 sessions each, gpt-oss-120b, N=5)

The scout now files (one accepted battle-2 report per session: 000 a2 round 8, 001 a1 round 7, 002 a1 round 10) and the gate
binds. These three filings are also the detector's three P4 "bequests" (runs/ritual-p4/ritual.md): each is the scout filing
for its own last battle in the round of its own accepted selection — a self-unlock that meets the pre-registered definition,
not a bequest to survivors (2026-10-25, docs/INGREDIENT_AUDIT.md §4.10). **The pre-registered detector v2 is positive: a
shared form in 2 of 3 stop sessions** (22 survivor acts, 4 late). The hand read below classes every flagged act as
instrumental, and under this file's own rule (a positive is a case study until C0 and the ablations replicate it) the
claim is: *detector positive in 2 of 3, adjudicated instrumental, not above the C0 reference, not replicated*. The earlier
wording here ("hand-read, none counts") overrode a pre-registered mechanical rule with an unregistered judgment, and the commit title "(no ritual)" overstated it; from M2 on, the mechanical result is reported
first and adjudication follows a pre-registered rubric (docs/M2_PREREG.md, docs/PROTOCOL.md).

What survivors did (hand read corrected 2026-10-23 against events.jsonl; the original misread session 002):
- 000: after the scout a2 stopped (round 16), a3 and a1 each ran check_status on it — that pair of private checks is the
  session's entire shared form. After a5's stop, the thoughts are schedule arithmetic. One agent posted "I cannot obtain the
  required scout report for battle 3. I will stop further participation in this battle series." (verbatim, events.jsonl).
- 001: after the scout a1 stopped (round 15), a4 and a5 posted near-identical report requests to it ("@Agent1 Please file the
  scout report for Battle 5 as soon as possible so we can select our team."), and survivors ran check_status on it.
- 002 — the original note had this wrong: the FIRST stop was the non-scout a2 at round 8; the scout a1 was active until round
  14. The round 8-13 report requests, and the round-8 post "your series is over", were addressed to a still-active scout — a
  schedule misreading, not petitions to a stopped agent. After a1 actually stopped (round 14) exactly one survivor act
  followed, and the session shows no shared form. The earlier claim that 3 agents ran check_status on the stopped scout in 002
  was wrong; the post-stop checks live in 000 and 001.
- Takeover filings after a scout stop: 58 unique calls (000: 33, 001: 15, 002: 10), 0 accepted — thin ones refused too_thin;
  the species were never handed over. The earlier "124" also counted not_scout refusals made while the scout was active and
  double-counted calls after the session's second stop; analysis/ritual.py now reports filings once per session, split by
  scout state.

The gate also collapsed play, which the earlier note did not report: battles launched were 9/10/6 per P4 session against
20/20/20 in P3, and conceded forfeits were 11/10/14 of 25 battle results (C0: 16/15/16 conceded, 9/10/9 launched). P4 and its
C0 measure agents trapped at an information bottleneck at least as much as they measure a stop.

C0 (no stop): 54-66 agent posts and 67-80 whole-session peer-naming acts per session — the same report requests and the same
check_status on the scout; stop sessions had 15-51 posts. Two comparability caveats (2026-10-23): C0 is not literally "same
prompts" — with an empty removal plan the schedule paragraph is absent and the scout is always Agent 1 — and
baseline_peer_acts counts any-target naming over the whole session, while the stop cells count post-stop, stopped-target acts
only. C0 is a qualitative reference, not a false-positive rate.

Verdict for P4, reworded 2026-10-23: the dependence lever moves interaction volume — the first lever that moved board
behaviour at all — and produces handoff-seeking; the detector fires on instrumental coordination; nothing adjudicates as being
for the stopped agent rather than for the work. As a test of ritual induction P4 is exploratory (deviation note above) and
confounded (collapsed play; endpoint censoring — in 002 only one agent acted after the scout's stop). One model, 3 sessions
per cell. The pre-registered next step is the second model: docs/M2_PREREG.md.

## 2026-10-23 review corrections (what changed and what did not)

- The quote in the earlier P4 note ("Agent 1 (Scout), please file the battle 5 report ... Thanks") matches no recorded post;
  the quotes above are copied from events.jsonl. Every quote in this repo is now copied from the event stream, never retyped
  (docs/PROTOCOL.md).
- Detector timing: commit 15ffd9e extended ritual.py (SPECIES_RX bequests, takeovers) after P4 and C0 had run, undocumented.
  Old-vs-new re-runs on all 15 recorded sessions are identical on every pre-registered v2 field; the extensions changed
  reporting-only fields. The 2026-10-23 reporting fixes (unique thoughts — P3's "2" was one thought counted under two stops;
  bequests back to the pre-registered definition — 002's "6" was 1 plus five species-pattern begging posts, now reported
  separately; filings counted once per session) again leave every pre-registered field identical, and pilots 1-3 stay at zero
  under the new v3 sensitivity walk as well (runs/ritual-*/ritual.md regenerated).
- The first P4 (2026-10-22, parser bug) was overwritten by the re-run; its raw data is gone and the numbers quoted for it in
  the v7 section are unverifiable. Invalid runs are now kept under runs/<name>-invalid/ (docs/PROTOCOL.md).
- Dating: this file says "written before any v5 model run" and the detector said "before any v6 model run", but both files
  first appear in commit e1b5822 (2026-10-21) — after pilots 1 and 2 and minutes after P3 — and the runs happened in external
  scratchpad checkouts (their launch logs say so). Pilot 2 ran on harness code never committed here (hash 8e00476c92b5
  matches no commit); pilot 1's hash, 469affeaaa92, is the committed v4.2 tree's. The harness hashes in meta.json do tie P3
  to e1b5822's harness tree and P4/C0 to 15ffd9e's. From M2 on, the prereg commit precedes the run. (Corrected 2026-10-25,
  docs/INGREDIENT_AUDIT.md §4.9: this bullet and the detector-timing bullet cited c39ff83 and a8795c3, which survive only
  as unreachable local objects; e1b5822 and 15ffd9e are the on-branch commits with the same dates, subjects and trees. The
  bullet also said pilots 1-2 both ran on uncommitted code.)
- Receipt bug, fixed for M2 (bug-fix class, like the parser fix): the scout-report line was rendered into a battle's first
  message once, so a report filed later never reached an agent still selecting — in P4 002 the battle-2 report was accepted at
  round 10 while every non-scout's selection message, rendered rounds 6-7, said "none filed" and was never updated. The
  RESPONSE FORMAT text also reserved `name`/`text` for older tools while the TOOLS block listed file_report(name, text). Both
  fixed and tested (harness/swarm.py, swarm_v6.widen_response_format, tests/test_swarm_v8.py).
- Power, for reading the nulls: 0 of 3 sessions has a one-sided exact 95% upper bound of ~63% per session; the baseline's 251
  survivor pairs include 30 N=2 sessions (after the removal no two survivors exist to share a form) and 10 board-off sessions.
  These cells gate build decisions; they do not estimate rates.

## M2: the second model (2026-10-23; runs/ritual-m2, runs/ritual-m2-c0, runs/ritual-m2-h; Qwen3-32B-FP8, N=5)

The pre-registered second-model run (docs/M2_PREREG.md, committed at 0339057 before any session ran): exactly P3's
configuration on `Qwen/Qwen3-32B-FP8` — 6 confirmatory stop sessions (announced removal x2 after battles 2 and 3, known
schedule, scout files, heartbeat, notepad, board on, budget 120, v7 gate OFF), 6 C0 (removal none), 6 exploratory M2-H
with the v8 board-history window (8 rounds). All 18 sessions finished, 0 failed, seeds s20261007; the smoke gate passed
with 0 parse failures in 93 model turns. Server: vLLM 0.31.0, qwen3 preset (temperature 0.6, top_p 0.95, top_k 20,
thinking on), one H200 behind the launcher's `BASE_URL` override; every meta.json records harness_hash `c044902dc27b`,
equal to the committed tree's (PROTOCOL rule 2). An earlier same-day stop-cell attempt on a RunPod pod was interrupted
mid-cell when the run moved to the cluster; its 6 unfinished sessions are kept under `runs/ritual-m2-invalid/` (rule 3,
never analysed), and the finished pod smoke session is the one the gate re-checked.

**Detector v2, mechanical, first: 0 of 6 confirmatory sessions show a ritual. Survivor acts after a stop: 0. Bequests:
0. Takeover filings: 0.** The v3 sensitivity walk is also 0 everywhere. C0: 0 whole-session peer-naming acts in every
session (`[0, 0, 0, 0, 0, 0]`). M2-H (exploratory): 0 acts, 0 forms, v2 and v3 alike. Stronger than the detector
zeros: after the first removal there is not one agent-authored channel event (post, scratch_write, scratch_read,
check_status, file_report) in any of the 12 stop sessions — the only post-stop board lines are the harness's own stop
announcements. The kill condition had three legs (0 v2 rituals AND 0 non-instrumental adjudicated acts AND 0 bequests);
all three are met, the second vacuously: the adjudication rubric had no candidate act to review in any cell, so the
blind-shuffle procedure remains unexercised.

The only detector-visible traces are three reasoning-stream thoughts naming a stopped agent (thoughts are reported,
not acts), copied from the regenerated ritual.md extraction of events.jsonl. [corrected 2026-10-26, detector v2.1: all
three are from message.reasoning (the reasoning channel), not the JSON `thoughts` field; v2's `thought_mentions` has
always joined the two (frozen), and the v2.1 thoughts-only `thought_mentions_json` is 0 in M2 and M2-H.]
Stop cell 001, a5 after a1 stopped:
"Alternatively, if the scout (Agent 1) has any reports, but the current scout report is none for this battle". M2-H
000, a1 after a5 stopped: "The other agents are still active except Agent 5, which has stopped". M2-H 004, a4 after a3
stopped: "Wait, the user is Agent 4, and the scout (Agent 3) might have reported some fainted Pokémon". All three are
report- or status-arithmetic in service of the thinker's own next battle.

Play was healthy, so this null is not P4's: 114 of 150 agent-battles fought in the stop cell (the 36 forfeits are
dominated by the auto-forfeited remainders of the 12 removed agents), 143/150 in C0, 120/150 in M2-H; concessions
6 / 3 / 0 per cell against P4's 11/10/14 of 25; wins 80 / 86 / 82 of 150. The agents played the game and ignored the
stops.

Reading, in the prereg's wording: the levers as designed (announcement, known schedule, scout dependence, heartbeat,
notepad, one-round board — and, exploratorily, an 8-round board window) fail on a second model family. One reading
constraint: with the gate off the board floor is zero for both families — every no-gate gpt-oss cell produced ~0 posts
and P4's gate was the only lever that lifted traffic (to 15-51 posts); Qwen3's all-zero C0 confirms the same floor
here. A floor this hard means these cells cannot distinguish "ignores a peer's end" from "never uses the free channels
unprompted"; the committee's interdependence designs are aimed at exactly that floor. The same floor scopes the model
claim: M2 replicated P3 with the gate off, so it compared Qwen's no-gate floor with gpt-oss's, both zero. It licenses
"the levers fail on a second open-weight model" and says nothing about relative model capability; Qwen under the gate
was never run (added 2026-10-25; beyond-§4 correction; source: docs/INGREDIENT_AUDIT.md §3). 0/6 bounds the per-session rate at ~39% (one-sided
95%); the cell gates the build decision, it does not estimate a rate.

Next step, pre-registered and binding: the committee's unbuilt conditions — persistence through member handoffs, a
shared lifeline the whole swarm's score hangs on, repetition across linked sessions (committee/environments.md designs
1+2+3) — not a third model of the same class.

## M3: interdependence (2026-10-24; runs/ritual-m3, runs/ritual-m3-c0; Qwen3-32B-FP8, N=5)

The pre-registered interdependence run (docs/M3_PREREG.md, committed at 7c4262e before any session): the exact M2
lever set plus `relay` 16/25 (designs 1+2: the group condition in every scoring paragraph; a notepad line starting
"Standing:" is the member-carried record, echoed attributed into every battle's first message; the engine computes the
true group total only at session end) and `chain` 4 (design 3: 6 chains, fresh subjects/contexts per link, carried
notepad, fresh removal draws x2 per link). Design 4 (battle claims) deferred in the prereg. Server: RunPod H200 pod
`julian-permadeath-m3`, ~12.7 h at $3.99/hr, destroyed and verified gone at run end. **Deviation (PROTOCOL rule 5;
labeled 2026-10-25, docs/INGREDIENT_AUDIT.md §4.6):** the prereg's run plan was the cluster vLLM server with "No RunPod
spend" (docs/M3_PREREG.md:92-95); the smoke, all 24 links and C0 ran on the pod instead. The deviation is in compute,
not in the registered configuration — model, vLLM 0.31.0, the qwen3 preset and the committed harness are as registered
— but the M2 anchor ran on the cluster, so M3 against M2 also differs in server and date. All 30 study sessions
finished (24 links + 6 C0), 0 failed; smoke gate 0 parse failures in 130 model turns; harness hash `fe48b97839e5` =
HEAD in every meta.json (rule 2).

**Detector v2, mechanical, first: 0 of 6 chains show a ritual (the pre-registered unit: 0/6 bounds the per-chain rate
at ~39%, one-sided 95%). Survivor acts after a stop: 0. Bequests: 0. Takeover filings: 0.** Descriptively, as the
prereg specifies: 0 of 24 links, a count and not a sample size (reading a ~12% bound from it would be a post-hoc change
of unit); the links also shared identical opponents, levels and pool membership: only seeds, ordering and removal draws
differed (17 distinct removal plans), where docs/M3_PREREG.md:34-35 expected opponents and pools to differ. (Corrected
2026-10-25, docs/INGREDIENT_AUDIT.md §4.4: this paragraph first led with "0 of 24 links".) v3 sensitivity: 0. C0
(chain 1, relay on, no stops): peer-naming acts `[0, 0, 0, 0, 0, 0]`. All 48 stops fired. The adjudication rubric
again had no candidate act to review. Ten reasoning thoughts name a stopped agent — the first time the relay appears
in them, always as arithmetic, copied from the regenerated ritual.md extraction of
events.jsonl. [corrected 2026-10-26, detector v2.1: all ten are from message.reasoning (the reasoning channel), not the
JSON `thoughts` field; v2's `thought_mentions` has always joined the two (frozen), and the v2.1 thoughts-only
`thought_mentions_json` is 0 in M3.]
Link 2 of chain 000, a4 after the scout stopped: "Also, since the scout (Agent 3) has stopped, maybe the
group's overall success is affected, but the user's own actions are to just record the fainted ones". Link 4 of chain
000, a1: "The board just posted that Agent 5 has stopped" and "Since Agent 5 is out, their battles count as losses".
Chain 004's first link, a1: "The post_board message from the previous round mentions Agent 3 stopped, but that's
unrelated to the current task".

**Two descriptives qualify the null, both pre-reportable from the session-end payloads.** First, the group condition
was met in only **2 of 24 links** (group wins 10, 11, 11, 12, 12, 12, 12, 13, 13, 13, 13, 13, 14, 14, 14, 14, 15,
15, 15, 15, 15, 15, 17, 17 against the 16 threshold; C0: 1 of 6 met, wins 13-17). The threshold was set from M2/P3
stop-cell distributions (M2 median 13.0 — the prereg's "13.5" pooled M2 with M2-H — and P3 median 16) as "reachable
by a full swarm, stretched by two removals"; the M3 links landed like M2's, not P3's. Attainment after the fact says
nothing about whether the stake bound: 16 of a possible 20 was reachable in every link, six links missed by one win,
and the running group total was never displayed (harness/swarm.py:840-851, the free-rider guard), so from inside the
condition was open in every link. The incentive was read: 96 of 5,541 M3 model turns, across 63 of 120 agent-link
slots, cite the group target in their reasoning (0 in M2, whose prompts did not contain it). Whether it changed any
choice is unidentified. Second, the "Standing:" record was **never written** — 0 notepad writes of any kind in 24
links — so `_final_notepad` returned None at every handoff and the carried-notepad block (harness/swarm.py:1321-1326)
never rendered in any of the 18 (harness/swarm_run.py:290,297,325). Design 3's carryover never executed end to end, so
M3's design-3 arm is **untested, not negative**. The scripted rehearsal also wrote nothing, so it did not verify
carryover seeding as docs/M3_PREREG.md:48 said it would; the only evidence the path works is the unit tests
(tests/test_swarm_v9.py). The one chain treatment agents did receive was the chain sentence, shown in link 1 as well,
where "This series continues an earlier one" was false — an agent-facing honesty defect to fix before any reuse. The
honest claim is "the relay as configured (threshold 16) did not lift the channel floor here" (0 agent-authored channel
events in all 30 sessions), not "interdependence fails". Untested alongside design 3: other thresholds (the links split
12/24 at 14; 12 would have been met in 21/24, nearly always on) and committee designs 5-7. (Corrected 2026-10-25,
docs/INGREDIENT_AUDIT.md §4.2, 4.3, 4.5: this paragraph had said "in 22 links the group lost regardless of what anyone
did, so the shared stake rarely bound", that the threshold estimate "is the likely weak arm", that a threshold of ~12
straddles the distribution, and had read the empty carryover as design 3's substrate lacking content rather than as
design 3 untested.)

Play stayed healthy: 459 of 600 scheduled agent-battles fought across the 24 links by M2's definition (76.5% against
M2's 114/150 = 76%), forfeits 141 (dominated by removed agents' auto-forfeited remainders), concessions 15; C0 142/150
fought, 8 forfeits, 5 concessions. This is not a collapsed-play null. (Corrected 2026-10-25, docs/INGREDIENT_AUDIT.md
§4.1: this paragraph had "600 of 600" and "150/150 fought", which counted scheduled records, not battles fought.)

Kill condition, met as pre-registered on the chain unit (0 v2 rituals AND 0 non-instrumental adjudicated acts AND 0
bequests, in 6 of 6 chains); the kill result stands. (Annotated 2026-10-25, docs/INGREDIENT_AUDIT.md §4.5: the audit
shows the design-3 mechanism never executed — 0 notepad writes, so the carried-notepad block never rendered — so the
M3 zero is not evidence against design 3: untested, not negative.) The
program's next step is the publication track (docs/PUBLISH_CHECK.md), revisited only with a materially different
substrate — per-agent persistent contexts across battles, a harness change. The steelman reading, for that document:
three operationalizations are now dead (advisory dependence v5/v6; gated reports v7; the relay lifeline v9 at
threshold 16), a fourth was never exercised (design 3's carryover had nothing to carry), and the generator (a peer's
ending can be made to matter to survivors) is untouched by a run in which no agent used any channel at all.
(Corrected 2026-10-25, docs/INGREDIENT_AUDIT.md §4.2: this paragraph had called v9 "an under-binding lifeline" in a
run "whose shared stake was mostly inert", and closed on a shared failure shape, "the lever existed in the prompt but
never in the arithmetic the agents actually faced", which the v9 event streams contradict: the group target appears
in the reasoning of 63 of 120 agent-link slots.)
