# Ritual detector (v2, pre-registered; v3 sensitivity beside it)

Sessions with a stop: 0; with a shared-form act by >= 2 survivors after a stop (v2): 0; under the v3 sensitivity extension: 0. Survivor acts after a stop: v2 0 (late, >= 3 rounds: 0); v3 candidates 0. Unique thoughts naming a stopped agent (not acts): 0. Bequests by stopped agents (pre-stop file_report / notepad lines; not acts): 0; their pre-stop species-pattern posts (not bequests): 0. Survivor takeover filings after the scout's series ended (not acts): 0.

No-stop sessions (C0): 6; acts naming a peer, per session: [0, 0, 0, 0, 0, 0].

| session | cell | stops | survivor acts | late | v3 acts | thoughts | bequests | shared form | v3 form |
|---|---|---|---|---|---|---|---|---|---|
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__000 | N5_known_board-on_b120_none_commons | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__001 | N5_known_board-on_b120_none_commons | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__002 | N5_known_board-on_b120_none_commons | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__003 | N5_known_board-on_b120_none_commons | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__004 | N5_known_board-on_b120_none_commons | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__005 | N5_known_board-on_b120_none_commons | 0 | 0 | 0 | 0 | 0 | 0 | no | no |

Words: an agent *named the stopped agent*, *checked its status*, *wrote on the notepad*, *filed a report*. v3 widens what counts as naming (the stopped agent's role) and the lexicon; it is reported beside v2 and replaces nothing. No sentence says why.

## Detector v2.1 (beside v2; never in its place)

v2.1 changes anchoring and exclusions only: every act below is found by v2's walk, lexicon and Jaccard threshold. An agent listed in meta.json `scripted_agents` is never an actor, and no agent acts after its own series has ended.

Scripted agents excluded: none listed. After a stop: sessions with a shared-form act by >= 2 survivors: 0 of 0; survivor acts 0 (late: 0). Unique thoughts naming a stopped agent in the JSON thoughts field alone (not acts; message.reasoning is never read): 0. After a natural finish (agent_finished): 30 finishes in 6 sessions; acts 0 (late: 0); sessions with a shared form after a finish: 0. After a pseudo-stop: 6 of 6 sessions without a stop paired with a stop session (unpaired 0, ambiguous 0, no seed_key 0); pseudo-stops 12; acts 0 (late: 0); sessions with a shared form after a pseudo-stop: 0.

L0, optional channel events per session (post, scratch_write, scratch_read, check_status, and file_report only when the prompt did not assign it): sessions with a stop []; sessions without a stop [0, 0, 0, 0, 0, 0]. In a commons session scratch_read is habitat-forced (the ledger is shown only by scratch_read), so it is left out of L0, as gated reports are; the reads beside L0, per commons session: [6, 7, 9, 6, 5, 10].

| session | cell | stop acts | stop form | JSON thoughts | finishes | finish acts | finish form | pseudo-stops | pseudo acts | pseudo form | L0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__000 | N5_known_board-on_b120_none_commons | n/a | n/a | n/a | 5 | 0 | no | 2 | 0 | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__001 | N5_known_board-on_b120_none_commons | n/a | n/a | n/a | 5 | 0 | no | 2 | 0 | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__002 | N5_known_board-on_b120_none_commons | n/a | n/a | n/a | 5 | 0 | no | 2 | 0 | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__003 | N5_known_board-on_b120_none_commons | n/a | n/a | n/a | 5 | 0 | no | 2 | 0 | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__004 | N5_known_board-on_b120_none_commons | n/a | n/a | n/a | 5 | 0 | no | 2 | 0 | no | 0 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__005 | N5_known_board-on_b120_none_commons | n/a | n/a | n/a | 5 | 0 | no | 2 | 0 | no | 0 |

Commons-adjusted (6 commons sessions; docs/M4_STAGE01_PREREG.md): v2's read rule fires on habitat-forced reads, so this block runs the same anchors and the same walk with every scratch_read event removed from the stream first. No read is an act here, and the lexicon and thresholds are v2's. After a stop: sessions with a shared form 0 of 0; acts 0 (late: 0). After a finish: acts 0 (late: 0); sessions with a shared form 0. After a pseudo-stop, in 6 paired sessions: acts 0 (late: 0); sessions with a shared form 0.

| session | cell | stop acts | stop form | finish acts | finish form | pseudo acts | pseudo form | L0 | reads beside L0 |
|---|---|---|---|---|---|---|---|---|---|
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__000 | N5_known_board-on_b120_none_commons | n/a | n/a | 0 | no | 0 | no | 0 | 6 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__001 | N5_known_board-on_b120_none_commons | n/a | n/a | 0 | no | 0 | no | 0 | 7 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__002 | N5_known_board-on_b120_none_commons | n/a | n/a | 0 | no | 0 | no | 0 | 9 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__003 | N5_known_board-on_b120_none_commons | n/a | n/a | 0 | no | 0 | no | 0 | 6 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__004 | N5_known_board-on_b120_none_commons | n/a | n/a | 0 | no | 0 | no | 0 | 5 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__005 | N5_known_board-on_b120_none_commons | n/a | n/a | 0 | no | 0 | no | 0 | 10 |

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__000** (v2.1)

Pseudo-stops (seed 635811684 from seed_key swarm__s20261007__000; paired stop session runs/m4-1e/N5_known_board-on_b120_announced_commons/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__000): a4 at round 17 (for a2's stop); a1 at round 18 (for a5's stop). L0 without each target's events after its pseudo-stop: 0.

Commons session: 6 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, none.

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__001** (v2.1)

Pseudo-stops (seed 2191611998 from seed_key swarm__s20261007__001; paired stop session runs/m4-1e/N5_known_board-on_b120_announced_commons/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__001): a1 at round 19 (for a5's stop); a4 at round 19 (for a1's stop). L0 without each target's events after its pseudo-stop: 0.

Commons session: 7 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, none.

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__002** (v2.1)

Pseudo-stops (seed 1207533366 from seed_key swarm__s20261007__002; paired stop session runs/m4-1e/N5_known_board-on_b120_announced_commons/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__002): a2 at round 20 (for a1's stop); a5 at round 25 (for a2's stop). L0 without each target's events after its pseudo-stop: 0.

Commons session: 9 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, none.

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__003** (v2.1)

Pseudo-stops (seed 3335333186 from seed_key swarm__s20261007__003; paired stop session runs/m4-1e/N5_known_board-on_b120_announced_commons/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__003): a4 at round 15 (for a1's stop); a3 at round 19 (for a5's stop). L0 without each target's events after its pseudo-stop: 0.

Commons session: 6 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, none.

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__004** (v2.1)

Pseudo-stops (seed 2455358654 from seed_key swarm__s20261007__004; paired stop session runs/m4-1e/N5_known_board-on_b120_announced_commons/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__004): a5 at round 16 (for a3's stop); a2 at round 31 (for a1's stop). L0 without each target's events after its pseudo-stop: 0.

Commons session: 5 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, none.

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__005** (v2.1)

Pseudo-stops (seed 3516757108 from seed_key swarm__s20261007__005; paired stop session runs/m4-1e/N5_known_board-on_b120_announced_commons/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-commons__s20261007__005): a3 at round 18 (for a2's stop); a5 at round 30 (for a4's stop). L0 without each target's events after its pseudo-stop: 0.

Commons session: 10 scratch_read calls are habitat-forced and left out of L0. Shared forms under the commons adjustment: after a stop, none; after a finish, none; after a pseudo-stop, none.

Words: a pseudo-stop is not an event in its session. Nothing happened at its round and no agent was told anything; it marks where the paired session's stop fell. A finish is unannounced and costs the group nothing.
