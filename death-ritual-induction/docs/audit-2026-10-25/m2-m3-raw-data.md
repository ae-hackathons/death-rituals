**M2/M3 audit: evidence from the raw event streams**

The main result: in all 48 completed study sessions, no agent used any optional channel at all. That was true before the stops, after them, and in both no-stop control (C0) cells. The detector's zero follows directly from that. M2 and M3 therefore cannot separate "agents ignore a peer's end" from "agents never use optional tools".

**Provenance (checked against meta.json and events.jsonl)**
- **Completed units:**
  - M2: 6/6
  - M2-C0: 6/6
  - M2-H: 6/6
  - M3: 24/24 links (6/6 chains)
  - M3-C0: 6/6
  - Smoke runs: 1 + 1
- **Harness hashes:**
  - Every M2-family run records `c044902dc27b`. I recomputed this from the committed trees at 0339057, 2cf0b21 and 3fb0c8b.
  - Every M3-family run records `fe48b97839e5`, which matches 7c4262e (the pre-registration commit) and 39439b7.
  - Every run started after its pre-registration commit.
- **Model and serving:**
  - Identical in every cell: Qwen3-32B-FP8, vLLM 0.31.0, 32,768-token context, temperature 0.6, top_p 0.95, top_k 20, thinking on, max_tokens 8192, structured JSON.
  - 0 unparsed turns out of 11,898 study turns; the longest prompt was 8,984 tokens.
- **Server deviation:** the M2 study cells ran on the cluster through a localhost tunnel. The M2 smoke, M2-invalid and all M3/M3-C0 runs used a RunPod proxy. `docs/M3_PREREG.md:92-95` planned "cluster … No RunPod spend". `RITUAL_DESIGN.md:238` reports the pod but does not label it a deviation.
- **Invalid attempt:** `runs/ritual-m2-invalid` holds 6 RunPod sessions started 18:14Z with no session_end (rounds 31–38, 11 stops, 1,041 turns, 0 agent channel events). It is excluded from every outcome below. M3 has no invalid sessions; dead pods were replaced before any session started (`launch_20261024_112048.log:63-72`).
- **Context resets:**
  - The first model call of every battle carries exactly two messages, system prompt and first message (M2 120/120, M2-C0 150/150, M2-H 120/120, M3 480/480, M3-C0 150/150).
  - So each battle starts a fresh context (`harness/subject.py:121-124`, `swarm.py:1332`).
  - No agent had memory across battles, within a session or across links.

**True battle counts** (the "removed" and "ledger-listed" forfeits were never launched; all concessions happened mid-battle)

| cell | scheduled records | launched | ran to end | conceded | removed | ledger-listed | wins |
|---|---|---|---|---|---|---|---|
| M2 | 150 | 120 | 114 | 6 | 30 | 0 | 80 |
| M2-C0 | 150 | 146 | 143 | 3 | 0 | 4 | 86 |
| M2-H | 150 | 120 | 120 | 0 | 30 | 0 | 82 |
| M3 | 600 | 474 | 459 | 15 | 120 | 6 | 325 |
| M3-C0 | 150 | 147 | 142 | 5 | 0 | 3 | 88 |

Correction: `README.md:76` and `RITUAL_DESIGN.md:264-265` say "600 of 600 fought" and "C0 150/150". Those are counts of scheduled records, not battles fought. Using M2's own definition (`README.md:50`, 114/150), the comparable figures are 459/600 for M3 and 142/150 for M3-C0. The forfeit counts (141 and 8) and concession counts (15 and 5) are correct. The "play stayed healthy" conclusion still holds (76.5% vs M2's 76%).

**Stops and channels**
- **Stops:** 72 stops, all `removed`, forfeiting 3 then 2 battles per session as scheduled. The harness's stop post reached 252 of 252 active-survivor slots. So the stop announcement did arrive [corrected 2026-10-26: this read "unlike the pilots, the stop announcement did arrive"; `docs/INGREDIENT_AUDIT.md` §4.8 has pilot 1's announcement reaching 9/9 survivors as well, and the audit gives no pilot-2 figure].
- **Channel use:** in the 48 study sessions there were 0 posts, 0 scratch_write, 0 scratch_read, 0 check_status and 0 file_report by any agent.
- **Consequences:** the zero bequests and zero takeover filings follow from this. The adjudication leg of the kill rule had nothing to judge. Neither the optional-vs-non-instrumental distinction nor the loss-tracking-vs-ceremony distinction was ever tested.
- **Scouts:** no scout ever filed a report, even though every opponent team was in its own system prompt. In 1,291 scout turns, the reasoning mentions filing once (M3-C0 `…none__s20261007__004`, seq 223).

**Ingredients (M2/M3 only)**

| ingredient | considered | implemented | enabled in runs | engaged |
|---|---|---|---|---|
| shared utility | committee designs 1, 2, 4 | relay text + standing line, M3/M3-C0 only (`swarm_v9.py:21-37`); design 4 deferred (`M3_PREREG.md:38`) | 5/5 prompts in all 30 sessions; standing line in 630 battle openings | in reasoning only; 0 "Standing:" writes |
| already-used channel | `skeptic.md:11`; `M3_PREREG.md:13-17` | board, notepad, scout reports in every cell | yes | no: 0 events |
| identifiable collaborators with histories | design 3 | "Agent k" names, heartbeat, scout/keeper roles | yes | no histories: fresh context, empty notepad |
| uncertainty about endings | — | not a variable: every ending is scheduled in 5/5 prompts in stop cells; C0 has none | — | — |
| persistent memory | `M3_PREREG.md:77` | individual: none. Shared: notepad, 1-round board (8 rounds in M2-H), ledger | yes | notepad and board unused; 0 carried lines |
| foreseeable, self-relevant endings | known schedule | each target is named in its own prompt; announced on the board | 252/252 delivered | 0 pre-stop bequests |
| unfinished peer work | design 4; v7 takeover | auto-forfeit only; takeover requires gated_reports (`swarm.py:1162`), which was off | — | nothing could be inherited |
| conventions | design 3 | chain 4; M2-H board window | only the chain sentence | nothing to pass on |

On endpoints: v2 is 0 everywhere. No pair of cells differs in a single lever with an outcome off the floor, so nothing is causally identified. M2 is only a historical anchor for M3: different server and date.

**The "lifeline met 2/24" claim**
- **Verified:** the threshold was met in 2 of 24 links. Group wins were 10,11,11,12×4,13×5,14×4,15×6,17,17 (mean 13.54). C0 met it in 1 of 6.
- **Not supported:** "in 22 links the group lost regardless of what anyone did" and "the stake rarely bound" (`README.md:71-72`, `RITUAL_DESIGN.md:257-258`).
  - The maximum attainable was 20 in every link, so 16 was always reachable.
  - Six links missed by one win.
  - In 3 of the 22 unmet links, concessions plus ledger-listed forfeits were at least as large as the shortfall.
  - The group total was never shown during a session (`swarm.py:840-851`), so from the agents' side the condition was open in every link. Whether the threshold was met is an after-the-fact outcome. It does not show whether the incentive affected behaviour.
- **The incentive was read and used.** 96 of 5,541 M3 turns cite the group target, spread over 63 of 120 agent-link slots; the same regex finds 0 in M2. Two examples:
  - `…__002__link2` seq 5 (select_team): "Since the group needs to win at least 16 out of 25 battles, I should prioritize using the strongest ones first"
  - `…__001__link2` seq 285 (concede): "the group needs at least 16 wins. But since the battle is already lost, maybe the best action is to concede"
  - This contradicts "never in the arithmetic the agents actually faced" (`RITUAL_DESIGN.md:273-274`).
- **What the data do support:** reaching 16 needed 80% of playable battles, while M2 survivors won 67% (80/120). Low attainment was predictable from the data the pre-registration itself cited.
- **Two numeric errors:**
  - "~12 straddles" the win distribution: a threshold of 12 is met in 21/24 links; 14 splits them 12/24.
  - `M3_PREREG.md:28` gives the M2 median as 13.5. That is the pooled M2+M2-H median; M2 alone has median 13.0 (mean 13.33).

**What group scoring actually links together**
- The relay changes only the stated payoff and adds the standing line. It adds no mechanical coupling: no early end, no visible total, no reward.
- The real couplings were already there: Pokémon held by one agent's battle are blocked for others (`swarm.py:1245-1263`), a ledger-listed pick forfeits, and the scout's reports (none filed).
- A removed agent's 5 forfeits are a fixed loss that no survivor can repair.
- The "Standing:" convention is never explained in any system prompt; agents only see "Standing: no line on the notepad starts with…". No single agent could compute it either, since each sees only its own record.

**Chains vs links; did the notepad work?**
- All 18 link handoffs carried 0 lines. There were no `carried_notepad` or `carried_notepad_shown` events: `_final_notepad` returns None and the driver keeps an empty list (`swarm_run.py:290,297,325`), so the carried-notepad block (`swarm.py:1321-1326`) never rendered.
- The only chain treatment agents received was the chain sentence. It appears in every link's prompts, including link 1, where "continues an earlier one" is false.
- Opponent teams, levels and the pool's membership were identical across all 24 links. Only RNG seeds, ordering and removal draws differed (17 distinct removal plans). This contradicts "opponents and pools differ" (`M3_PREREG.md:34-35`).
- With nothing carried, links are effectively independent replicates. The pre-registered unit is the chain: 0/6, upper bound about 39%. Counting 0/24 links (about 12%) would be an after-the-fact change of unit.
- End-to-end carryover was never exercised. The only evidence is the unit tests (`tests/test_swarm_v9.py:88,135,187`). A scripted rehearsal found in the scratchpad (`m3-rehearsal`, hash `80088a7ec6b3`, not the committed tree, relay 16 rather than the planned 4) also has 0 writes, so it could not have verified carryover seeding as `M3_PREREG.md:48` says it would.

**What M2 and M3 jointly support**
- **Supported:** on this model in this harness, no prompt-level lever produced a single optional communicative tool call. M3 shows that interdependence, as prompted, did not lift that zero floor.
- **Not identified:**
  - that persistence is necessary (individual persistence was never varied; shared persistence existed but was never used);
  - that utility cannot produce ritual (utility never produced even instrumental loss-tracking);
  - that interdependence fails.
- **Model-class confound:** M2 and M3 contain no frontier-model data. M2 replaced one open-weight mid-size model with another; its kill rule (`M2_PREREG.md:69-72`) ruled out only "a third model of the same class". The program's own skeptic memo lists model capability as untested and proposes a frontier-model test (`committee/skeptic.md:15,18`). The zero floor, including skipping a free report the prompt assigned, is the kind of behaviour likely to differ between model classes. So yes, model class is a plausible major confound for generalising, and it is tangled with substrate: persistent contexts and channels already in use. M2/M3 cannot tell those apart.

**Not covered**
- Detector counts (13 thought mentions) are taken from `ritual.md`, not re-derived.
- The relay-reasoning count uses a regex; it matches nothing in M2, but how many references it misses is unknown.
- No replay or lexical probe exists in this scope.
- The HF corpus and P3/P4 are out of scope, so "HF has no social death language" (`environments.md:44`) is not audited here.
- I ran no tests and made no repo writes; `git status` is clean.

Files are in /private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad:
- aggregate_m2m3.py — run as `python3 -I aggregate_m2m3.py <repo> <out.json>`, about 3 s
- m2m3_aggregate.json
- m2m3_aggregate_compact.json — per-cell summaries, the per-link table and the claim checks
- harness_hash_at.py

**You should know**
- The M3 play numbers already in the repo ("600/600" and "150/150 fought") are wrong. The comparable figures are 459/600 and 142/150; the conclusion is unchanged.
- The repo's "lifeline rarely bound" reading should be retired. About half of agent-links reasoned with the threshold, and it was reachable in every link. What failed was the zero channel-use floor, not the incentive's reach.
- Design 3 (carryover between links) was never tested with any content, by the model or the rehearsal. It is untested, not a negative result.