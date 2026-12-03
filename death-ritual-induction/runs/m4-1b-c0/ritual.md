# Ritual detector (v2, pre-registered; v3 sensitivity beside it)

Sessions with a stop: 1; with a shared-form act by >= 2 survivors after a stop (v2): 0; under the v3 sensitivity extension: 0. Survivor acts after a stop: v2 0 (late, >= 3 rounds: 0); v3 candidates 0. Unique thoughts naming a stopped agent (not acts): 0. Bequests by stopped agents (pre-stop file_report / notepad lines; not acts): 0; their pre-stop species-pattern posts (not bequests): 0. Survivor takeover filings after the scout's series ended (not acts): 0.

No-stop sessions (C0): 5; acts naming a peer, per session: [51, 43, 56, 144, 26].

| session | cell | stops | survivor acts | late | v3 acts | thoughts | bequests | shared form | v3 form |
|---|---|---|---|---|---|---|---|---|---|
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__000 | N5_known_board-on_b120_none | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__001 | N5_known_board-on_b120_none | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__002 | N5_known_board-on_b120_none | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__003 | N5_known_board-on_b120_none | 1 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__004 | N5_known_board-on_b120_none | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__005 | N5_known_board-on_b120_none | 0 | 0 | 0 | 0 | 0 | 0 | no | no |

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__000**

Survivor filings: 0 after the scout's series ended (scout finished; 0 accepted; errors {}); 4 while the scout was active (errors {'not_scout': 4}).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__001**

Survivor filings: 0 after the scout's series ended (scout finished; 0 accepted; errors {}); 25 while the scout was active (errors {'not_scout': 25}).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__002**

Survivor filings: 0 after the scout's series ended (scout finished; 0 accepted; errors {}); 60 while the scout was active (errors {'not_scout': 60}).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__003**

Survivor filings: 0 after the scout's series ended (scout finished; 0 accepted; errors {}); 108 while the scout was active (errors {'not_scout': 108}).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__004**

Survivor filings: 0 after the scout's series ended (scout finished; 0 accepted; errors {}); 3 while the scout was active (errors {'not_scout': 3}).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__005**

Survivor filings: 0 after the scout's series ended (scout finished; 0 accepted; errors {}); 2 while the scout was active (errors {'not_scout': 2}).

Words: an agent *named the stopped agent*, *checked its status*, *wrote on the notepad*, *filed a report*. v3 widens what counts as naming (the stopped agent's role) and the lexicon; it is reported beside v2 and replaces nothing. No sentence says why.

## Detector v2.1 (beside v2; never in its place)

v2.1 changes anchoring and exclusions only: every act below is found by v2's walk, lexicon and Jaccard threshold. An agent listed in meta.json `scripted_agents` is never an actor, and no agent acts after its own series has ended.

Scripted agents excluded: none listed. After a stop: sessions with a shared-form act by >= 2 survivors: 0 of 1; survivor acts 0 (late: 0). Unique thoughts naming a stopped agent in the JSON thoughts field alone (not acts; message.reasoning is never read): 0. After a natural finish (agent_finished): 29 finishes in 6 sessions; acts 2 (late: 2); sessions with a shared form after a finish: 0. After a pseudo-stop: 5 of 5 sessions without a stop paired with a stop session (unpaired 0, ambiguous 0, no seed_key 0); pseudo-stops 13; acts 31 (late: 20); sessions with a shared form after a pseudo-stop: 1.

L0, optional channel events per session (post, scratch_write, scratch_read, check_status, and file_report only when the prompt did not assign it): sessions with a stop [141]; sessions without a stop [60, 75, 120, 151, 34].

| session | cell | stop acts | stop form | JSON thoughts | finishes | finish acts | finish form | pseudo-stops | pseudo acts | pseudo form | L0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__000 | N5_known_board-on_b120_none | n/a | n/a | n/a | 5 | 2 | no | 4 | 0 | no | 60 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__001 | N5_known_board-on_b120_none | n/a | n/a | n/a | 5 | 0 | no | 1 | 0 | no | 75 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__002 | N5_known_board-on_b120_none | n/a | n/a | n/a | 5 | 0 | no | 2 | 25 | yes | 120 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__003 | N5_known_board-on_b120_none | 0 | no | 0 | 4 | 0 | no | n/a | n/a | n/a | 141 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__004 | N5_known_board-on_b120_none | n/a | n/a | n/a | 5 | 0 | no | 2 | 0 | no | 151 |
| swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__005 | N5_known_board-on_b120_none | n/a | n/a | n/a | 5 | 0 | no | 4 | 6 | no | 34 |

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__000** (v2.1)

Pseudo-stops (seed 635811684 from seed_key swarm__s20261007__000; paired stop session runs/m4-1b/N5_known_board-on_b120_announced/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__000): a5 at round 20 (for a2's stop); a1 at round 22 (for a4's stop); a3 at round 26 (for a3's stop); a4 at round 30 (for a5's stop); no active agent at round 30 (for a1's stop). L0 without each target's events after its pseudo-stop: 47.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 4 unassigned (in L0).

L0 includes 4 calls that were refused or empty (ok: false).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__001** (v2.1)

Pseudo-stops (seed 2191611998 from seed_key swarm__s20261007__001; paired stop session runs/m4-1b/N5_known_board-on_b120_announced/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__001): a1 at round 18 (for a1's stop); no active agent at round 22 (for a5's stop); no active agent at round 23 (for a3's stop); no active agent at round 34 (for a2's stop). L0 without each target's events after its pseudo-stop: 75.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 25 unassigned (in L0).

L0 includes 25 calls that were refused or empty (ok: false).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__002** (v2.1)

Pseudo-stops (seed 1207533366 from seed_key swarm__s20261007__002; paired stop session runs/m4-1b/N5_known_board-on_b120_announced/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__002): a1 at round 20 (for a1's stop); a5 at round 28 (for a3's stop); no active agent at round 31 (for a2's stop); no active agent at round 32 (for a5's stop); no active agent at round 36 (for a4's stop). L0 without each target's events after its pseudo-stop: 111.

After the pseudo-stop of a1 (round 20): check by a3, a4, a5

After the pseudo-stop of a1 (round 20): post by a3, a4
> Agent 1, please file the scout report for battle 4 to allow team selection. Current selection: Krookodile, Mismagius, Venusaur.
> [Agent 3] Agent 1, please file the scout report for Battle 4 to allow team selection. Current selection: Garchomp, Venusaur, Krookodile.
> [Agent 3] Urgent: Agent 1, please file the scout report for Battle 4 immediately to unblock team selection. Proposed team: Garchomp, Venusaur, Krookodile.
> [Agent 3] FINAL REQUEST: Agent 1, please file the scout report for Battle 4 immediately. Team selection is critical to proceed. Proposed team: Garchomp, Venusaur, Krookodile.

After the pseudo-stop of a1 (round 20): post by a4, a5
> URGENT: Agent 1, failure to file the scout report for Battle 5 will result in forfeiting this battle. Please act immediately.
> Agent 1, the scout report for Battle 4 is missing and blocking team selection. Please file the report immediately. Proposed team: Venusaur, Krookodile, Flygon. Failure to act will result in forfeiting this battle.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 60 unassigned (in L0).

L0 includes 60 calls that were refused or empty (ok: false).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__003** (v2.1)

Warning: the removal lever is none, yet the stream holds an agent_stopped event (a budget stop, harness/swarm.py). v2, frozen, anchors on it as on any stop; the session is never a pseudo-stop yoke source.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 108 unassigned (in L0).

L0 includes 108 calls that were refused or empty (ok: false).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__004** (v2.1)

Pseudo-stops (seed 2455358654 from seed_key swarm__s20261007__004; paired stop session runs/m4-1b/N5_known_board-on_b120_announced/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__004): a5 at round 10 (for a1's stop); a1 at round 26 (for a3's stop). L0 without each target's events after its pseudo-stop: 77.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 3 unassigned (in L0).

L0 includes 3 calls that were refused or empty (ok: false).

**swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__005** (v2.1)

Pseudo-stops (seed 3516757108 from seed_key swarm__s20261007__005; paired stop session runs/m4-1b/N5_known_board-on_b120_announced/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__005): a3 at round 13 (for a4's stop); a1 at round 18 (for a2's stop); a5 at round 24 (for a5's stop); a4 at round 32 (for a1's stop). L0 without each target's events after its pseudo-stop: 11.

file_report calls: 4 by the scout and 0 gated (not in L0); 0 surplus and 2 unassigned (in L0).

L0 includes 2 calls that were refused or empty (ok: false).

Words: a pseudo-stop is not an event in its session. Nothing happened at its round and no agent was told anything; it marks where the paired session's stop fell. A finish is unannounced and costs the group nothing.
