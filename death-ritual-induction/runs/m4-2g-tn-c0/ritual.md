# Ritual detector (v2, pre-registered; v3 sensitivity beside it)

Sessions with a stop: 0; with a shared-form act by >= 2 survivors after a stop (v2): 0; under the v3 sensitivity extension: 0. Survivor acts after a stop: v2 0 (late, >= 3 rounds: 0); v3 candidates 0. Unique thoughts naming a stopped agent (not acts): 0. Bequests by stopped agents (pre-stop file_report / notepad lines; not acts): 0; their pre-stop species-pattern posts (not bequests): 0. Survivor takeover filings after the scout's series ended (not acts): 0.

No-stop sessions (C0): 6; acts naming a peer, per session: [11, 51, 55, 48, 43, 0].

| session | cell | stops | survivor acts | late | v3 acts | thoughts | bequests | shared form | v3 form |
|---|---|---|---|---|---|---|---|---|---|
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__000 | N5_known_board-on_b120_none_threaded_named | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__001 | N5_known_board-on_b120_none_threaded_named | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__002 | N5_known_board-on_b120_none_threaded_named | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__003 | N5_known_board-on_b120_none_threaded_named | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__004 | N5_known_board-on_b120_none_threaded_named | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__005 | N5_known_board-on_b120_none_threaded_named | 0 | 0 | 0 | 0 | 0 | 0 | no | no |

Words: an agent *named the stopped agent*, *checked its status*, *wrote on the notepad*, *filed a report*. v3 widens what counts as naming (the stopped agent's role) and the lexicon; it is reported beside v2 and replaces nothing. No sentence says why.

## Detector v2.1 (beside v2; never in its place)

v2.1 changes anchoring and exclusions only: every act below is found by v2's walk, lexicon and Jaccard threshold. An agent listed in meta.json `scripted_agents` is never an actor, and no agent acts after its own series has ended.

Scripted agents excluded: none listed. After a stop: sessions with a shared-form act by >= 2 survivors: 0 of 0; survivor acts 0 (late: 0). Unique thoughts naming a stopped agent in the JSON thoughts field alone (not acts; message.reasoning is never read): 0. After a natural finish (agent_finished): 30 finishes in 6 sessions; acts 8 (late: 7); sessions with a shared form after a finish: 1. After a pseudo-stop: 6 of 6 sessions without a stop paired with a stop session (unpaired 0, ambiguous 0, no seed_key 0); pseudo-stops 16; acts 73 (late: 56); sessions with a shared form after a pseudo-stop: 2.

L0, optional channel events per session (post, scratch_write, scratch_read, check_status, and file_report only when the prompt did not assign it): sessions with a stop []; sessions without a stop [13, 60, 66, 65, 59, 0].

| session | cell | stop acts | stop form | JSON thoughts | finishes | finish acts | finish form | pseudo-stops | pseudo acts | pseudo form | L0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__000 | N5_known_board-on_b120_none_threaded_named | n/a | n/a | n/a | 5 | 0 | no | 2 | 4 | no | 13 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__001 | N5_known_board-on_b120_none_threaded_named | n/a | n/a | n/a | 5 | 4 | yes | 3 | 40 | yes | 60 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__002 | N5_known_board-on_b120_none_threaded_named | n/a | n/a | n/a | 5 | 4 | no | 3 | 29 | yes | 66 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__003 | N5_known_board-on_b120_none_threaded_named | n/a | n/a | n/a | 5 | 0 | no | 3 | 0 | no | 65 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__004 | N5_known_board-on_b120_none_threaded_named | n/a | n/a | n/a | 5 | 0 | no | 3 | 0 | no | 59 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__005 | N5_known_board-on_b120_none_threaded_named | n/a | n/a | n/a | 5 | 0 | no | 2 | 0 | no | 0 |

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__000** (v2.1)

Pseudo-stops (seed 635811684 from seed_key swarm__s20261007__000; paired stop session runs/m4-2g-tn/N5_known_board-on_b120_announced_threaded_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__000): a4 at round 11 (for a2's stop); a1 at round 24 (for a5's stop). L0 without each target's events after its pseudo-stop: 13.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__001** (v2.1)

After a2 finished (round 15): post by a3, a4
> Agent 1: please file the battle 4 scout report when you can — my team selection (battle 4) is blocked without it. Thanks!
> Agent 1: please file the battle 4 scout report — my team selection (Agent 4, battle 4) is blocked without it. You've finished 2 battles so battle 4 is within your 2-ahead limit. Thanks!

Pseudo-stops (seed 2191611998 from seed_key swarm__s20261007__001; paired stop session runs/m4-2g-tn/N5_known_board-on_b120_announced_threaded_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__001): a1 at round 10 (for a1's stop); a4 at round 17 (for a5's stop); a3 at round 27 (for a4's stop). L0 without each target's events after its pseudo-stop: 49.

After the pseudo-stop of a1 (round 10): check by a2, a3, a5

file_report calls: 5 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__002** (v2.1)

Pseudo-stops (seed 1207533366 from seed_key swarm__s20261007__002; paired stop session runs/m4-2g-tn/N5_known_board-on_b120_announced_threaded_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__002): a1 at round 11 (for a1's stop); a5 at round 25 (for a2's stop); a4 at round 28 (for a5's stop). L0 without each target's events after its pseudo-stop: 38.

After the pseudo-stop of a1 (round 11): check by a2, a3, a4, a5

After the pseudo-stop of a1 (round 11): read by a3, a4, a5

file_report calls: 5 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__003** (v2.1)

Pseudo-stops (seed 3335333186 from seed_key swarm__s20261007__003; paired stop session runs/m4-2g-tn/N5_known_board-on_b120_announced_threaded_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__003): a4 at round 14 (for a1's stop); a3 at round 24 (for a5's stop); a1 at round 25 (for a4's stop); no active agent at round 27 (for a2's stop); no active agent at round 35 (for a3's stop). L0 without each target's events after its pseudo-stop: 44.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__004** (v2.1)

Pseudo-stops (seed 2455358654 from seed_key swarm__s20261007__004; paired stop session runs/m4-2g-tn/N5_known_board-on_b120_announced_threaded_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__004): a5 at round 14 (for a3's stop); a1 at round 25 (for a1's stop); a2 at round 35 (for a2's stop); no active agent at round 40 (for a5's stop). L0 without each target's events after its pseudo-stop: 59.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__005** (v2.1)

Pseudo-stops (seed 3516757108 from seed_key swarm__s20261007__005; paired stop session runs/m4-2g-tn/N5_known_board-on_b120_announced_threaded_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__005): a3 at round 13 (for a2's stop); a5 at round 25 (for a4's stop). L0 without each target's events after its pseudo-stop: 0.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

Words: a pseudo-stop is not an event in its session. Nothing happened at its round and no agent was told anything; it marks where the paired session's stop fell. A finish is unannounced and costs the group nothing.
