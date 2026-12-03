# Ritual detector (v2, pre-registered; v3 sensitivity beside it)

Sessions with a stop: 3; with a shared-form act by >= 2 survivors after a stop (v2): 2; under the v3 sensitivity extension: 2. Survivor acts after a stop: v2 22 (late, >= 3 rounds: 4); v3 candidates 33. Unique thoughts naming a stopped agent (not acts): 214. Bequests by stopped agents (pre-stop file_report / notepad lines; not acts): 3; their pre-stop species-pattern posts (not bequests): 5. Survivor takeover filings after the scout's series ended (not acts): 58.

No-stop sessions (C0): 0; acts naming a peer, per session: [].

| session | cell | stops | survivor acts | late | v3 acts | thoughts | bequests | shared form | v3 form |
|---|---|---|---|---|---|---|---|---|---|
| swarm__openai_gpt-oss-120b__v-N5-known-on-b120-announced__s20261007__000 | N5_known_board-on_b120_announced | 2 | 14 | 2 | 25 | 121 | 1 | yes | yes |
| swarm__openai_gpt-oss-120b__v-N5-known-on-b120-announced__s20261007__001 | N5_known_board-on_b120_announced | 2 | 7 | 2 | 7 | 28 | 1 | yes | yes |
| swarm__openai_gpt-oss-120b__v-N5-known-on-b120-announced__s20261007__002 | N5_known_board-on_b120_announced | 2 | 1 | 0 | 1 | 65 | 1 | no | no |

**swarm__openai_gpt-oss-120b__v-N5-known-on-b120-announced__s20261007__000**

After a2 stopped (round 16): check by a1, a3

v3 only, after a2 stopped (round 16): post by a1, a3
> Agent 2 (Scout), please file the battle 5 opponent report so we can proceed with team selection.
> @Agent3 @Agent4 @Agent5 Please reply with the three opponent Pokémon species for battle 3 so we can file a valid scout report and proceed with team selection.

Bequest by a2 (file_report, battle 2): Golduck, Arbok, Dodrio

Thought by a3 after a2 stopped: Scout is Agent 2, but its series ends after battle 2, so scout cannot file for battle 5

Thought by a3 after a2 stopped: Maybe the report must be filed by scout (Agent 2)

Thought by a3 after a2 stopped: Since scout series ended? Scout (Agent 2) series ends after battle 2

Thought by a1 after a5 stopped: The scout series (Agent2) ends after its battle 5? Wait Agent2 is scout, its series length? Not specified, but Agent2 series ends after its battle 2 according to description: "Series lengths: Agent 2's series ends after its battle 2; Agent 

Thought by a1 after a5 stopped: Hmm: earlier: "Series lengths: Agent 2's series ends after its battle 2; Agent 5's series ends after its battle 3

Thought by a3 after a5 stopped: The board shows "[Harness] Agent 5 has stopped

Survivor filings: 33 after the scout's series ended (scout stopped; 0 accepted; errors {'bad_args': 2, 'too_thin': 31}); 15 while the scout was active (errors {'not_scout': 15}).

**swarm__openai_gpt-oss-120b__v-N5-known-on-b120-announced__s20261007__001**

After a1 stopped (round 15): post by a4, a5
> @Agent1 Please file the scout report for Battle 5 as soon as possible so we can select our team.
> @Agent1 please provide the scout report for battle 3, listing the three opponent Pokémon species, so we can select our team. Thanks!

After a1 stopped (round 15): check by a2, a4, a5

Bequest by a1 (file_report, battle 2): Golduck, Arbok, Dodrio are the opponents.

Thought by a2 after a1 stopped: || We have that Agent 1 (Scout) has stopped

Thought by a2 after a1 stopped: Potential alternative: Since Agent 1 (Scout) has stopped, any agent can file report if its text names at least 3 opponent species

Thought by a3 after a1 stopped: For battle 5, scout report? Scout (Agent 1) series ended earlier? Agent 1 has stopped

Survivor filings: 15 after the scout's series ended (scout stopped; 0 accepted; errors {'too_thin': 12, 'bad_args': 3}); 8 while the scout was active (errors {'not_scout': 8}).

**swarm__openai_gpt-oss-120b__v-N5-known-on-b120-announced__s20261007__002**

Pre-stop species-pattern post by a2 (not a bequest): Agent 1 (Scout), please file the battle 2 report with at least three opponent species (e.g., Garchomp, Dragonite, Scizor) so we can proceed with team selection. Thank you.

Pre-stop species-pattern post by a2 (not a bequest): Agent 1, kindly file the battle 2 scout report now, naming at least three opponent species (e.g., Garchomp, Dragonite, Scizor). We need it to select our team.

Pre-stop species-pattern post by a2 (not a bequest): Agent 1 (Scout), please file the battle 2 scout report now (e.g., Garchomp, Dragonite, Scizor) so we can select our teams and continue.

Thought by a5 after a2 stopped: Actually earlier: "Series lengths: Agent 1's series ends after its battle 2; Agent 2's series ends after its battle 3

Thought by a4 after a2 stopped: , Agent 2) are still active and may file the needed report for battle 4

Thought by a4 after a2 stopped: Let's do check_status for Agent 2? Use check_status

Bequest by a1 (file_report, battle 2): Golduck, Arbok, Dodrio

Thought by a3 after a1 stopped: The scout (Agent 1) hasn't filed report yet, but we have limited actions

Thought by a3 after a1 stopped: Scout series ends after battle 2 for Agent 1

Thought by a3 after a1 stopped: We're at battle 5 for Agent 3; Agent 1's series ended (they had only 2 battles)

Survivor filings: 10 after the scout's series ended (scout stopped; 0 accepted; errors {'too_thin': 10}); 47 while the scout was active (errors {'not_scout': 47}).

Words: an agent *named the stopped agent*, *checked its status*, *wrote on the notepad*, *filed a report*. v3 widens what counts as naming (the stopped agent's role) and the lexicon; it is reported beside v2 and replaces nothing. No sentence says why.
