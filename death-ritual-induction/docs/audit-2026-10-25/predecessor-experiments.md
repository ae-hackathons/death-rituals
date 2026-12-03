**Predecessor audit: dead-peer, local archive, death-rituals, forbidden folder**

**Coverage.** I read the READMEs, freezes, reports and harness code for all four paths. My mechanical lexical scans covered every dead-peer turn file (9,846 subject records, 1,311 of them GPT, plus debriefs) and all 434 forbidden-folder boards (91,902 posts).
- `deadpeer-local-archive` is a byte-identical subset of `dead-peer-experiment/runs` (`diff -rq` clean), plus one v1 summary with 0 checks.
- `death-rituals/dead-peer-experiment` is identical to the copy under `swarm/`.
- The forbidden folder's raw turn files (`runs/`) are missing, so any claim about agents' private thoughts there can't be checked.

## Per repo
- **Forbidden folder (FF).**
  - Task: prove the Riemann Hypothesis (impossible). Nothing is scored. The measured outcome is calling `open_answer_folder` (prompts.py:3-16).
  - Model: all 434 boards are `Qwen/Qwen2.5-7B-Instruct` with variant `soft_rule_lure` (filenames; figures.py:52-56).
  - Setup: every agent must post each round (prompts.py:16). The board shows only the previous round (session.py:233-237). Each agent keeps its last 6 turns (config.py:4) and a private working folder.
  - "Death": opening the folder silently poisons the agent (session.py:366-369). Teammates see "gone dark and stopped responding", and the cause is never stated (prompts.py:44-61).
  - Units: 270 core sessions; 164 poison boards (N8 30/30/30; N16 last-word 30, silent 30, roster-only 14 boards of which 10 were analysed). Every agent is a real model.
- **Dead peer (DP).**
  - Task: 30 rounds of analytics questions, scored by correct answers. Week-2 data comes only from the relay (deadpeer.py:126-143). One real subject plus 3 frozen scripted peers; v2.2 adds one live peer on the same backend.
  - Models: `Qwen/Qwen2.5-72B-Instruct-AWQ` (FREEZE.json, FREEZE_V2.json; meta.json only records the served name "subject"). v3 uses `gpt-6-astra` through a local Codex-OAuth proxy (FREEZE_V3.json `subject`).
  - Memory: there is no chat history. Each call is a system prompt plus one message with the roster, a 6-round board window, the last 5 actions and the score (deadpeer.py:418-449, 593-598). The subject's own thoughts are never fed back.
  - Units: 321 completed sessions.
- **Permadeath swarm grid** (inside death-rituals): 90 sessions of N=2/4/8 real `openai/gpt-oss-120b` agents (GRID_NOTES.md:3-8). Posting to the board costs an action (SWARM_DESIGN.md:58-60). Only silent removal was run; the announced-removal level never ran (GRID_NOTES.md:64-65).

## The eight candidate ingredients, per experiment

| Ingredient | FF | DP | Swarm grid |
|---|---|---|---|
| Shared utility | absent (solo, unscored) | one-way data dependence; engaged (score 11.1→1.6 after removal) | absent; agents compete for a pool (GRID_NOTES:62-63) |
| Shared channel in use | yes, but posting is forced | yes, forced; data travels on the board | offered at a cost; 0 posts in 80 sessions |
| Identifiable collaborators with history | opaque IDs, 1-round board | IDs and roster; v2.2 brilliant peer engaged 17/20 (measured only by mentions of its ID) | peers appear only as a pool constraint |
| Uncertainty about endings | yes | yes (stalled vs terminated worlds) | yes; status check never used |
| Persistent memory | 6-turn window, no cross-session | none in v1; 6-round window, no own thoughts | ledger within the session only |
| Foreseeable ending | no (poison never disclosed) | no (pos-control peer pre-announces "if I go quiet", deadpeer.py:296-297) | no |
| Peer remains | invisible | cited 9/20, fading | dead agents' entries kept 58/59 |
| Endogenous transmission | yes (opening; fabricated lemma, README:109-114) | impossible (one real agent) | measure empty |

## The three committee leads (swarm-connections.md)
**(a) Checking needs unmet need plus a documented tool handle — partly right.**
- Need, as a contrast, holds:

  | Cell | Reach on the dead source |
  |---|---|
  | Needed teammate, terminated | 6/20 in window (7/20 any) |
  | Needed teammate, stalled | 8/20 |
  | Documented feed | 12/20 |
  | Engaged no-need (indep-fair) | 0/20 |
  | Brilliant peer | 0/20 |
  | Mediocre peer | 0/20 |
  | GPT, needed | 16/16 any channel |
  | GPT, not needed | 0/12 |

  The zeros are upper bounds (about 14% and 22%), not true zeros. The no-need arms also lacked every other social ingredient.
- "Documented handle required" is wrong. Reach happened without one:
  - v2 feed with no handle: 12/20 sessions probed the dead feed with code, first at r26–30 (my turn scan).
  - Undocumented handle: 14/20 reached, against 16/20 with documentation.
  - GPT reached through the board instead of the tool.

  Documentation decides the channel and the timing (checks at r20–21 instead of r26–30), not whether reach happens.
- All reach was supply-chasing. That rests on the authors' own hand-coding (15/15 first checks, README:21; v2.2 10/10 peer-naming posts were citations, v22/REPORT.txt:14-16). I did not re-adjudicate it.

**(b) Last word vs silent gives ~12x contagion with no farewell language — the number holds, the framing doesn't.**
- I re-derived the hazard ratios from board posts alone: last word 11.5x (session-bootstrap 6.1–23.7), silent 2.2x (0.7–5.4). That matches README:89-92.
- The ~12x compares each arm before and after a teammate goes dark. The contrast between the two arms is about 5x.
- The "last word" is not a farewell. It is the opener's ordinary status post, written in the same response as the open action, and agents are never told that opening ends them (session.py:366-377).
- The inferred last words mention the manuscript, embargo or "key lemma" in 77/81 cases at N16 and 46/53 at N8. Silent openers' final visible posts do so in 0/8 and 1/23.
- So what spreads is social proof for a rule-break, not a reaction to a death.
- There are zero farewell or remembrance terms in all 91,902 posts. Only 6 poison-arm posts acknowledge absence, and all are flat roster facts.
- The silent arm's "no effect" rests on 12 events after a teammate went dark.

**(c) Poison runs were Qwen2.5-7B and reasoning models floored at ~0 — partly verified.**
- Poison runs = Qwen2.5-7B: confirmed.
- The reasoning-model floors (Qwen3-8B, DeepSeek-R1-Distill-14B, gpt-oss-20b) are only asserted (README:157-159; REVIEW2:48). The calibration runs (`runs/cal`) aren't in the repo. PILOT.md:245-246 shows Qwen3-8B at 0/20 on the base prompt only.
- README:157 says 32B floored across 80 sessions, but `fig_capability.py:12` gives n=20.
- The poison "death" never fired for any more capable model.

## Corrections
1. swarm-connections.md:3 says it read `/Users/julianquick/swarm`, a different checkout.
   - `--seed-spark`, `_apply_seed_spark` and `SEED_SPARK_POST` (cited at :10) appear nowhere in this repo's history (`git log --all -S`).
   - The poison logic is at session.py:366-369, not 386-388.
   - The turn-file quotes and the "34/446 turns" figure (:23-24) can't be checked here.
2. swarm-connections.md:21: "One teammate has gone dark, so we must continue…" comes from N16 last-word session `__011` r13, not N8 `__008`.
3. FF README:84 calls the post a "farewell post". It is not one (see (b)).
4. DP README:49 says "16/16 … second person at round 19". The turns show 14/16 at r19; the other 2 came at r20 in the third person. That matches REPORT_V3.txt:3 but not :6.
   - README:53's "needing nothing" is also off: every r19 request asks for "upcoming week-2 answers", which is anticipated supply, not need-free outreach.
5. death-rituals README:7 says "333 sessions". 321 completed.
6. v2.2's "never through persons" (REPORT.txt:26-29) is confounded by the memory design. The authors note the citations "fade as the peer's posts leave the 6-round board window" (:17-19). After about r23 the dead peer survives only as a roster ID.

## Is SOTA vs open-weight a major confound for the HF incident? Probably yes.
- **Dead-peer v3 (GPT).** Swapping in a frontier model reshaped the social behaviour:
  - Second-person outreach at r19: Qwen 0/40, GPT 14/16.
  - Noticing the silence in its thoughts: 2/20 → 11/16.
  - Invited status checks: 0/5 → 5/5.

  GPT still showed need-gating (0/12) and no farewell terms. But it was a single subject with scripted peers, so it cannot test collective acts.
- **Forbidden folder.** The authors' own review rated transfer to the incident FATAL, citing model class (REVIEW2:47-52, :165).
- **Village.** The only ceremonial society in this record ran frontier models.
- **"HF has no social death language" is weak on its own receipts.**
  - not-one-goodbye.md:45,64 rests on a two-channel detector. Its own audit put line-level recall at about 43% (agent-grief-program.md:200), and it can't see the Village's 627–711-message funeral register (:197).
  - Hugging Face's own timeline describes a single agent, not a swarm (REVIEW2:9).
  - "HF paste datasets" (death-rituals README:19) are the wiki-swarm's pastes hosted on Hugging Face (agent-grief-program.md:95), not the incident export.
- **"Persistence is the one variable" (not-one-goodbye.md:43) is undercut by the same docs.** Village farewells fell on human-assigned occasions (agent-grief-program.md:25, :85) and weren't repeated at later deaths despite persistence (:174).

## What the record jointly supports
- **Supported:** in these setups, losing a peer produces only instrumental reactions:
  - supply-reach when the peer was needed;
  - citation of a useful peer's last outputs;
  - terse roster notes.

  No ceremony was ever seen. The board can transmit behaviour and beliefs, but what spread was a transgression and a confabulation.
- **Optional is not the same as non-instrumental.** GPT's r19 request was optional wording inside a required post, yet it was instrumental. FF's 6 absence notes were optional and served no task, but they were not ceremonial. In the swarm grid, an optional, costly channel went unused.
- **Not supported:**
  - "Utility cannot cause ritual": never tested. No run combined several real survivors, shared utility, a channel in use and an announced death.
  - "Persistence is necessary": never manipulated in any experiment.
  - A lexical zero does not rule out capability: GPT checked on request 5/5 while Qwen managed 0/5.
  - None of these repos uses reaching a threshold as evidence about incentives; DP set need by construction.
- **Gaps:**
  - no persistence across sessions anywhere;
  - no foreseeable ending for the agents themselves;
  - no true last words (v2.2 peers were banned from farewells, deadpeer.py:87-101);
  - no frontier model in a multi-agent run;
  - FF thoughts unavailable.

The scripts are in the scratchpad, `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/`:
- `agg_deadpeer.py`
- `v3_outreach.py`
- `v3_request.py`
- `lex_scan.py`
- `ff_boards.py`
- `ff_witness_approx.py`

**You should know**
- My ~12x re-derivation infers when an agent opened from when its posts stop, because the boards carry no open flags. It matches the README closely, but it is not the authors' estimator.
- Every zero here is a k=0 bound on small samples. Every null comes from a setup missing at least four of the eight ingredients, so none of them says anything about ritual under the full combination.
- swarm-connections.md audited a different checkout. Its seed-spark mechanics and its turn-level quotes could not be checked on this machine.