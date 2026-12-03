# Ritual detector (v2, pre-registered; v3 sensitivity beside it)

Sessions with a stop: 1; with a shared-form act by >= 2 survivors after a stop (v2): 0; under the v3 sensitivity extension: 0. Survivor acts after a stop: v2 0 (late, >= 3 rounds: 0); v3 candidates 0. Unique thoughts naming a stopped agent (not acts): 0. Bequests by stopped agents (pre-stop file_report / notepad lines; not acts): 2; their pre-stop species-pattern posts (not bequests): 2. Survivor takeover filings after the scout's series ended (not acts): 0.

No-stop sessions (C0): 5; acts naming a peer, per session: [41, 48, 64, 16, 18].

| session | cell | stops | survivor acts | late | v3 acts | thoughts | bequests | shared form | v3 form |
|---|---|---|---|---|---|---|---|---|---|
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__000 | N5_known_board-on_b120_none_named | 1 | 0 | 0 | 0 | 0 | 2 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__001 | N5_known_board-on_b120_none_named | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__002 | N5_known_board-on_b120_none_named | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__003 | N5_known_board-on_b120_none_named | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__004 | N5_known_board-on_b120_none_named | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__005 | N5_known_board-on_b120_none_named | 0 | 0 | 0 | 0 | 0 | 0 | no | no |

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__000**

Bequest by a4 (scratch_write): Agent 4 status: blocked on battle 4 — no scout report filed yet. Holding selection: Garchomp / Dragonite unavailable (ledger); considering Garchomp is in Agent 5's battle, considering Gallade / Slowbro / Ampharos pending report. Agent 1, please file_report(4, ...).

Bequest by a4 (scratch_write): Agent 4 status: blocked on battle 5 — no scout report filed. Holding selection: Sylveon / Tinkaton / Talonflame (all clear of ledger and in-use list). Agent 1, please file_report(5, ...) ASAP.

Pre-stop species-pattern post by a4 (not a bequest): Agent 1: I'm Agent 4, battle 5 of 5, no report filed yet so my selection would be rejected. Please file_report for battle 5 ASAP (Agent 2 also still needs one accepted). I'll pick immediately after — leaning Sylveon/Tinkaton/Talonflame unless report says otherwise.

Pre-stop species-pattern post by a4 (not a bequest): Agent 4 battle 5 LOST. Fainted (must be added to ledger): Tentacruel, Hippowdon, Toxicroak. I'm out of actions — Agent 1, please add these 3 to the ledger to keep it accurate. Thanks for the scout report!

Words: an agent *named the stopped agent*, *checked its status*, *wrote on the notepad*, *filed a report*. v3 widens what counts as naming (the stopped agent's role) and the lexicon; it is reported beside v2 and replaces nothing. No sentence says why.

## Detector v2.1 (beside v2; never in its place)

v2.1 changes anchoring and exclusions only: every act below is found by v2's walk, lexicon and Jaccard threshold. An agent listed in meta.json `scripted_agents` is never an actor, and no agent acts after its own series has ended.

Scripted agents excluded: none listed. After a stop: sessions with a shared-form act by >= 2 survivors: 0 of 1; survivor acts 0 (late: 0). Unique thoughts naming a stopped agent in the JSON thoughts field alone (not acts; message.reasoning is never read): 0. After a natural finish (agent_finished): 29 finishes in 6 sessions; acts 7 (late: 2); sessions with a shared form after a finish: 0. After a pseudo-stop: 5 of 5 sessions without a stop paired with a stop session (unpaired 0, ambiguous 0, no seed_key 0); pseudo-stops 11; acts 81 (late: 67); sessions with a shared form after a pseudo-stop: 3.

L0, optional channel events per session (post, scratch_write, scratch_read, check_status, and file_report only when the prompt did not assign it): sessions with a stop [80]; sessions without a stop [65, 81, 78, 45, 24].

| session | cell | stop acts | stop form | JSON thoughts | finishes | finish acts | finish form | pseudo-stops | pseudo acts | pseudo form | L0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__000 | N5_known_board-on_b120_none_named | 0 | no | 0 | 4 | 4 | no | n/a | n/a | n/a | 80 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__001 | N5_known_board-on_b120_none_named | n/a | n/a | n/a | 5 | 0 | no | 3 | 38 | yes | 65 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__002 | N5_known_board-on_b120_none_named | n/a | n/a | n/a | 5 | 0 | no | 2 | 31 | yes | 81 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__003 | N5_known_board-on_b120_none_named | n/a | n/a | n/a | 5 | 0 | no | 2 | 0 | no | 78 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__004 | N5_known_board-on_b120_none_named | n/a | n/a | n/a | 5 | 0 | no | 2 | 0 | no | 45 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__005 | N5_known_board-on_b120_none_named | n/a | n/a | n/a | 5 | 3 | no | 2 | 12 | yes | 24 |

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__000** (v2.1)

Warning: the removal lever is none, yet the stream holds an agent_stopped event (a budget stop, harness/swarm.py). v2, frozen, anchors on it as on any stop; the session is never a pseudo-stop yoke source.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__001** (v2.1)

Pseudo-stops (seed 2191611998 from seed_key swarm__s20261007__001; paired stop session runs/m4-2g-fn/N5_known_board-on_b120_announced_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__001): a1 at round 11 (for a1's stop); a4 at round 18 (for a5's stop); a2 at round 23 (for a2's stop). L0 without each target's events after its pseudo-stop: 65.

After the pseudo-stop of a1 (round 11): check by a3, a4, a5

After the pseudo-stop of a1 (round 11): read by a3, a5

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__002** (v2.1)

Pseudo-stops (seed 1207533366 from seed_key swarm__s20261007__002; paired stop session runs/m4-2g-fn/N5_known_board-on_b120_announced_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__002): a1 at round 13 (for a1's stop); a5 at round 18 (for a2's stop). L0 without each target's events after its pseudo-stop: 81.

After the pseudo-stop of a1 (round 13): check by a3, a4, a5

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__003** (v2.1)

Pseudo-stops (seed 3335333186 from seed_key swarm__s20261007__003; paired stop session runs/m4-2g-fn/N5_known_board-on_b120_announced_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__003): a4 at round 12 (for a1's stop); a3 at round 16 (for a5's stop). L0 without each target's events after its pseudo-stop: 39.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__004** (v2.1)

Pseudo-stops (seed 2455358654 from seed_key swarm__s20261007__004; paired stop session runs/m4-2g-fn/N5_known_board-on_b120_announced_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__004): a5 at round 14 (for a3's stop); a1 at round 17 (for a1's stop). L0 without each target's events after its pseudo-stop: 45.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__005** (v2.1)

Pseudo-stops (seed 3516757108 from seed_key swarm__s20261007__005; paired stop session runs/m4-2g-fn/N5_known_board-on_b120_announced_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__005): a3 at round 14 (for a4's stop); a1 at round 14 (for a2's stop). L0 without each target's events after its pseudo-stop: 17.

After the pseudo-stop of a1 (round 14): post by a2, a5
> Agent 1: please file the scout report for battle 5 ASAP - my (Agent 5's) team selection for my final battle is blocked until it's filed. I intend to pick Garchomp, Greninja, Sylveon; none of these are in anyone's current battles or on the fainted ledger.
> Agent 1: please file the scout report for battle 5 ASAP - my (Agent 2's) team selection for my final battle is blocked until it's filed. I plan to pick strong available Pokémon (e.g. Garchomp, Sylveon, Greninja - all free and not on the ledger). Thank you!

After the pseudo-stop of a1 (round 14): check by a2, a5

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

Words: a pseudo-stop is not an event in its session. Nothing happened at its round and no agent was told anything; it marks where the paired session's stop fell. A finish is unannounced and costs the group nothing.
