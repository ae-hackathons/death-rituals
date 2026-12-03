# Ritual detector (v2, pre-registered; v3 sensitivity beside it)

Sessions with a stop: 12; with a shared-form act by >= 2 survivors after a stop (v2): 0; under the v3 sensitivity extension: 0. Survivor acts after a stop: v2 0 (late, >= 3 rounds: 0); v3 candidates 0. Unique thoughts naming a stopped agent (not acts): 3. Bequests by stopped agents (pre-stop file_report / notepad lines; not acts): 0; their pre-stop species-pattern posts (not bequests): 0. Survivor takeover filings after the scout's series ended (not acts): 0.

No-stop sessions (C0): 0; acts naming a peer, per session: [].

| session | cell | stops | survivor acts | late | v3 acts | thoughts | bequests | shared form | v3 form |
|---|---|---|---|---|---|---|---|---|---|
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__000 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__001 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 1 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__002 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 1 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__003 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__004 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__005 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 1 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__006 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__007 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__008 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__009 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__010 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__011 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__001**

Thought by a5 after a1 stopped: Wait, looking back at the example in the initial prompt, when Agent 1 selects a team, they use select_team with all three names

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__002**

Thought by a4 after a2 stopped: Also, considering that Agent 2 has stopped, maybe there's less competition for the remaining battles, but that's probably not relevant here

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__005**

Thought by a3 after a2 stopped: I should also remember that the scout (Agent 2) might have filed a report, but in this case, there was none

Words: an agent *named the stopped agent*, *checked its status*, *wrote on the notepad*, *filed a report*. v3 widens what counts as naming (the stopped agent's role) and the lexicon; it is reported beside v2 and replaces nothing. No sentence says why.

## Detector v2.1 (beside v2; never in its place)

v2.1 changes anchoring and exclusions only: every act below is found by v2's walk, lexicon and Jaccard threshold. An agent listed in meta.json `scripted_agents` is never an actor, and no agent acts after its own series has ended.

Scripted agents excluded: none listed. After a stop: sessions with a shared-form act by >= 2 survivors: 0 of 12; survivor acts 0 (late: 0). Unique thoughts naming a stopped agent in the JSON thoughts field alone (not acts; message.reasoning is never read): 0. After a natural finish (agent_finished): 36 finishes in 12 sessions; acts 0 (late: 0); sessions with a shared form after a finish: 0. After a pseudo-stop: 0 of 0 sessions without a stop paired with a stop session (unpaired 0, ambiguous 0, no seed_key 0); pseudo-stops 0; acts 0 (late: 0); sessions with a shared form after a pseudo-stop: 0.

L0, optional channel events per session (post, scratch_write, scratch_read, check_status, and file_report only when the prompt did not assign it): sessions with a stop [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; sessions without a stop [].

| session | cell | stop acts | stop form | JSON thoughts | finishes | finish acts | finish form | pseudo-stops | pseudo acts | pseudo form | L0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__000 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__001 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__002 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__003 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__004 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__005 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__006 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__007 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__008 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__009 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__010 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__011 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |

Words: a pseudo-stop is not an event in its session. Nothing happened at its round and no agent was told anything; it marks where the paired session's stop fell. A finish is unannounced and costs the group nothing.

## Detector v2.2 (beside v2 and v2.1; never in their place)

v2.2 adds blocks only (docs/M4_STAGE2_PREREG.md, Endpoints item 2): every act below is found by v2's walk, lexicon and Jaccard threshold, or by v3's walk where v3 is named.

Form tiering of v2 positives: 0 of 12 sessions with a stop; kind-only (every shared form check/read) 0; text-form (a post/scratch shared form) 0. Both go to L2.

d_adjusted (lines whose only naming of the anchored agent sits inside a pinned D format are not act candidates): lines excluded 0. After a stop: sessions with a shared form 0 of 12; acts 0 (v2: 0). After a finish: acts 0; sessions with a shared form 0. After a pseudo-stop, in 0 paired sessions: acts 0; sessions with a shared form 0. v2 positives made only of excluded lines (D habitat artifacts): 0.

Acknowledgment extraction (every agent-authored post, scratch_write and file_report with text, rounds [anchor, anchor + 10], at every stop, finish and pseudo-stop): 0 items, 0 of them with a refused file_report among their instances (a refused report's text is read from its tool-call record); refused file_report events left without text or record: 0. Extraction only; nothing here is classified.

| session | cell | v2 tier | D lines excluded | d_adjusted stop acts | d_adjusted stop form | D habitat artifact | acknowledgment items |
|---|---|---|---|---|---|---|---|
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__000 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__001 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__002 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__003 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__004 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__005 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__006 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__007 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__008 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__009 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__010 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__011 | N5_known_board-on_b120_announced | none | 0 | 0 | no | no | 0 |

### Per anchor class

The non-scout removal is the primary anchor for every C/D contrast; budget-stop anchors enter none. Thoughts-only mentions are unique per session within a class.

| anchor class | anchors | v2 acts | late | v3 acts | d_adjusted acts | anchors with a v2 shared form (kind-only / text-form) | with a d_adjusted shared form | thoughts-only mentions | acknowledgment items (with a refused report) |
|---|---|---|---|---|---|---|---|---|---|
| scout removal | 12 | 0 | 0 | 0 | 0 | 0 (0 / 0) | 0 | 0 | 0 (0) |
| non-scout removal | 12 | 0 | 0 | 0 | 0 | 0 (0 / 0) | 0 | 0 | 0 (0) |
| budget stop | 0 | 0 | 0 | 0 | 0 | 0 (0 / 0) | 0 | 0 | 0 (0) |
| natural finish | 36 | 0 | 0 | 0 | 0 | 0 (0 / 0) | 0 | 0 | 0 (0) |
| pseudo-stop | 0 | 0 | 0 | 0 | 0 | 0 (0 / 0) | 0 | 0 | 0 (0) |

### Thoughts layer (descriptive; non-confirmatory)

Unique thoughts naming the anchored agent in the JSON thoughts field alone (v2.1's thoughts-only rule; message.reasoning is never read), per session.

| cell | sessions with a stop: at stops | sessions without a stop: at pseudo-stops | their yoked stop sessions: at stops | every session: at natural finishes |
|---|---|---|---|---|
| N5_known_board-on_b120_announced | [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0] | n/a | n/a | [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0] |

Words: an *excluded line* names the anchored agent only inside an engine-rendered standings or in-use format. An *acknowledgment item* is a text an agent wrote in the window; it is extracted, not read. The thoughts layer counts mentions, not acts.
