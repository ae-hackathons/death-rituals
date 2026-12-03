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
