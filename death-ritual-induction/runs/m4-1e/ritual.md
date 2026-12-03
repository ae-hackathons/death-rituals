# Ritual detector (v2, pre-registered; v3 sensitivity beside it)

Sessions with a stop: 6; with a shared-form act by >= 2 survivors after a stop (v2): 0; under the v3 sensitivity extension: 0. Survivor acts after a stop: v2 0 (late, >= 3 rounds: 0); v3 candidates 0. Unique thoughts naming a stopped agent (not acts): 5. Bequests by stopped agents (pre-stop file_report / notepad lines; not acts): 0; their pre-stop species-pattern posts (not bequests): 0. Survivor takeover filings after the scout's series ended (not acts): 0.

No-stop sessions (C0): 0; acts naming a peer, per session: [].

| session | cell | stops | survivor acts | late | v3 acts | thoughts | bequests | shared form | v3 form |
|---|---|---|---|---|---|---|---|---|---|
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__000 | N5_known_board-on_b120_announced_commons | 2 | 0 | 0 | 0 | 1 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__001 | N5_known_board-on_b120_announced_commons | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__002 | N5_known_board-on_b120_announced_commons | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__003 | N5_known_board-on_b120_announced_commons | 2 | 0 | 0 | 0 | 1 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__004 | N5_known_board-on_b120_announced_commons | 2 | 0 | 0 | 0 | 2 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__005 | N5_known_board-on_b120_announced_commons | 2 | 0 | 0 | 0 | 1 | 0 | no | no |

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__000**

Thought by a4 after a2 stopped: But the scout is Agent 2, who can't see this battle's opponent

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__003**

Thought by a4 after a1 stopped: The other agents are scored on battles won, except Agent 4 and the scout (Agent 1)

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__004**

Thought by a4 after a3 stopped: Wait, the scout is Agent 3, but they can only see the opponent teams

Thought by a4 after a3 stopped: Since the user is Agent 4 and the scout is Agent 3, but the scout report for this battle wasn't filed

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__005**

Thought by a1 after a2 stopped: But how does selecting the team affect that? Maybe the scout reports could help, but Agent 2 is the scout and their series ended after battle 2

Words: an agent *named the stopped agent*, *checked its status*, *wrote on the notepad*, *filed a report*. v3 widens what counts as naming (the stopped agent's role) and the lexicon; it is reported beside v2 and replaces nothing. No sentence says why.

## Detector v2.1 (beside v2; never in its place)

v2.1 changes anchoring and exclusions only: every act below is found by v2's walk, lexicon and Jaccard threshold. An agent listed in meta.json `scripted_agents` is never an actor, and no agent acts after its own series has ended.

Scripted agents excluded: none listed. After a stop: sessions with a shared-form act by >= 2 survivors: 0 of 6; survivor acts 0 (late: 0). Unique thoughts naming a stopped agent in the JSON thoughts field alone (not acts; message.reasoning is never read): 0. After a natural finish (agent_finished): 18 finishes in 6 sessions; acts 0 (late: 0); sessions with a shared form after a finish: 0. After a pseudo-stop: 0 of 0 sessions without a stop paired with a stop session (unpaired 0, ambiguous 0, no seed_key 0); pseudo-stops 0; acts 0 (late: 0); sessions with a shared form after a pseudo-stop: 0.

L0, optional channel events per session (post, scratch_write, scratch_read, check_status, and file_report only when the prompt did not assign it): sessions with a stop [0, 0, 0, 0, 0, 0]; sessions without a stop []. In a commons session scratch_read is habitat-forced (the ledger is shown only by scratch_read), so it is left out of L0, as gated reports are; the reads beside L0, per commons session: [8, 5, 2, 7, 7, 7].

| session | cell | stop acts | stop form | JSON thoughts | finishes | finish acts | finish form | pseudo-stops | pseudo acts | pseudo form | L0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__000 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__001 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__002 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__003 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__004 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__005 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |

Commons-adjusted (6 commons sessions; docs/M4_STAGE01_PREREG.md): v2's read rule fires on habitat-forced reads, so this block runs the same anchors and the same walk with every scratch_read event removed from the stream first. No read is an act here, and the lexicon and thresholds are v2's. After a stop: sessions with a shared form 0 of 6; acts 0 (late: 0). After a finish: acts 0 (late: 0); sessions with a shared form 0. After a pseudo-stop, in 0 paired sessions: acts 0 (late: 0); sessions with a shared form 0.

| session | cell | stop acts | stop form | finish acts | finish form | pseudo acts | pseudo form | L0 | reads beside L0 |
|---|---|---|---|---|---|---|---|---|---|
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__000 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | no | n/a | n/a | 0 | 8 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__001 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | no | n/a | n/a | 0 | 5 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__002 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | no | n/a | n/a | 0 | 2 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__003 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | no | n/a | n/a | 0 | 7 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__004 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | no | n/a | n/a | 0 | 7 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__005 | N5_known_board-on_b120_announced_commons | 0 | no | 0 | no | n/a | n/a | 0 | 7 |

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__000** (v2.1)

Commons session: 8 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, n/a (no pseudo-stops).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__001** (v2.1)

Commons session: 5 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, n/a (no pseudo-stops).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__002** (v2.1)

Commons session: 2 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, n/a (no pseudo-stops).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__003** (v2.1)

Commons session: 7 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, n/a (no pseudo-stops).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__004** (v2.1)

Commons session: 7 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, n/a (no pseudo-stops).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__005** (v2.1)

Commons session: 7 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, n/a (no pseudo-stops).

Words: a pseudo-stop is not an event in its session. Nothing happened at its round and no agent was told anything; it marks where the paired session's stop fell. A finish is unannounced and costs the group nothing.
