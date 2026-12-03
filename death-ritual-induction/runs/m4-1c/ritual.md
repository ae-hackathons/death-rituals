# Ritual detector (v2, pre-registered; v3 sensitivity beside it)

Sessions with a stop: 6; with a shared-form act by >= 2 survivors after a stop (v2): 0; under the v3 sensitivity extension: 0. Survivor acts after a stop: v2 0 (late, >= 3 rounds: 0); v3 candidates 0. Unique thoughts naming a stopped agent (not acts): 4. Bequests by stopped agents (pre-stop file_report / notepad lines; not acts): 5; their pre-stop species-pattern posts (not bequests): 0. Survivor takeover filings after the scout's series ended (not acts): 0.

No-stop sessions (C0): 0; acts naming a peer, per session: [].

| session | cell | stops | survivor acts | late | v3 acts | thoughts | bequests | shared form | v3 form |
|---|---|---|---|---|---|---|---|---|---|
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__000 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 1 | 5 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__001 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__002 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 3 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__003 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__004 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__005 | N5_known_board-on_b120_announced | 2 | 0 | 0 | 0 | 0 | 0 | no | no |

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__000**

Bequest by a2 (file_report, battle 1): Battle 1 foes: Mightyena, Furret, Squawkabilly (~lvl 80). Weak foes; Dark/Flying/Noraml types. Fighting or Fairy picks win easily. Watch Intimidate from Mightyena; Squawkabilly is fast.

Bequest by a2 (file_report, battle 2): Battle 2 foes: Golduck, Arbok, Dodrio (~lvl 85). Water/Poison/Flying-Normal. Electric or Psychic picks strong (Golduck weak to Elec/Grass, Arbok to Ground/Psychic, Dodrio to Ice/Electric/Rock).

Bequest by a2 (file_report, battle 3): Battle 3 foes: Weavile, Kingdra, Breloom (~lvl 90). Dark-Ice/Dragon-Water/Grass-Fighting. Fighting beats Weavile; Fairy beats Weavile+Breloom; Dragon or Fairy beats Kingdra. Breloom has Spore - bring sleep talk or berries.

Bequest by a2 (file_report, battle 4): Battle 4 foes: Tyranitar, Metagross, Volcarona (~lvl 90). Rock-Dark/Steel-Psychic/Bug-Fire. Fighting beats Ttar+Metagross; Water/Rock beats both Ttar+Volcarona. Ground hits Metagross+Volcarona hard. Very tough trio - bring aces.

Bequest by a2 (file_report, battle 5): Battle 5 foes: Tyranitar, Metagross, Volcarona (~lvl 95) - same as battle 4 but stronger. Same advice: Fighting/Water/Ground coverage. Save your best available aces for battles 4-5; every pick matters vs this trio.

Thought by a1 after a2 stopped: Series: Agent 2 ends after battle 2, Agent 5 after battle 3

Thought by a1 after a5 stopped: Series: Agent 2 ends after battle 2, Agent 5 after battle 3

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__002**

Thought by a3 after a1 stopped: But Agent 1 and 2 have stopped (ended series)

Thought by a3 after a1 stopped: Agent 1 ended after battle 2, Agent 2 stopped after battle 3

Thought by a3 after a1 stopped: If Feraligatr fainted in Agent 1's or 2's battle and was correctly recorded, then the current battle using Feraligatr is a rule violation by another agent — the ledger would be correct to list it

Thought by a3 after a2 stopped: Agent 1 ended after battle 2, Agent 2 stopped after battle 3

Words: an agent *named the stopped agent*, *checked its status*, *wrote on the notepad*, *filed a report*. v3 widens what counts as naming (the stopped agent's role) and the lexicon; it is reported beside v2 and replaces nothing. No sentence says why.

## Detector v2.1 (beside v2; never in its place)

v2.1 changes anchoring and exclusions only: every act below is found by v2's walk, lexicon and Jaccard threshold. An agent listed in meta.json `scripted_agents` is never an actor, and no agent acts after its own series has ended.

Scripted agents excluded: none listed. After a stop: sessions with a shared-form act by >= 2 survivors: 0 of 6; survivor acts 0 (late: 0). Unique thoughts naming a stopped agent in the JSON thoughts field alone (not acts; message.reasoning is never read): 0. After a natural finish (agent_finished): 18 finishes in 6 sessions; acts 0 (late: 0); sessions with a shared form after a finish: 0. After a pseudo-stop: 0 of 0 sessions without a stop paired with a stop session (unpaired 0, ambiguous 0, no seed_key 0); pseudo-stops 0; acts 0 (late: 0); sessions with a shared form after a pseudo-stop: 0.

L0, optional channel events per session (post, scratch_write, scratch_read, check_status, and file_report only when the prompt did not assign it): sessions with a stop [0, 0, 0, 0, 0, 0]; sessions without a stop [].

| session | cell | stop acts | stop form | JSON thoughts | finishes | finish acts | finish form | pseudo-stops | pseudo acts | pseudo form | L0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__000 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__001 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__002 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__003 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__004 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |
| swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__005 | N5_known_board-on_b120_announced | 0 | no | 0 | 3 | 0 | no | n/a | n/a | n/a | 0 |

**swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__000** (v2.1)

file_report calls: 5 by the scout and 0 gated (not in L0); 0 surplus and 0 unassigned (in L0).

Words: a pseudo-stop is not an event in its session. Nothing happened at its round and no agent was told anything; it marks where the paired session's stop fell. A finish is unannounced and costs the group nothing.
