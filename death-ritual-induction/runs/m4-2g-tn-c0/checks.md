# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/Users/kilojoules/death-ritual-induction/runs/m4-2g-tn-c0`: 6 finished sessions in 1 cells; 0 unfinished skipped. Rows E, F, G, H and I of §3 are not computed here. Rows C and D are the stage-2 mechanical delivery checks (docs/M4_STAGE2_PREREG.md), with the thought-citation checks beside them as uptake (lexical proxies; never void, never retry).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none_threaded_named | 6 (0) | model zai-org/GLM-5.3 (preset glm (pinned)); gate on; commons off; chain 1; removal none; C threaded; D named | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 0.0% (0/239); pooled 0.0%; sessions over 5%: 0/6; repaired on retry 0; reasoning recorded 1058/1572 turns | **PASS** |
|  |  |  | B gate (channel) | accepted file_report (any filer) > 0 | ≥1 in ≥5/6 stop sessions | no stop sessions (C0); reports filed per session [4, 5, 4, 4, 4, 4] | **n/a (no stop session)** |
|  |  |  | C delivery | after each removal ≥1 survivor call whose carry includes the battle containing that removal's announcement, for ≥3 consecutive rounds | every threaded stop session (void/retry trigger) | no threaded stop sessions (C0) | **n/a (no stop session)** |
|  |  |  | C uptake | thoughts citing an earlier battle (lexical proxy: "battle N", N below the turn's battle) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 6/6 sessions with ≥1 turn (meets the §3 bar; turns per session [7, 21, 9, 16, 28, 7]) | **n/a (uptake; never voids)** |
|  |  |  | D delivery | the frozen (final) line renders in ≥1 post-stop message of every stop session; holder names render in ≥1 in-use line per session | every session (void/retry trigger) | (final) line after a stop in 0/0 stop sessions (removals whose own frozen line rendered after them: 0/0); holder-named in-use entry in 6/6 sessions | **PASS** |
|  |  |  | D uptake | thoughts citing a named standings/in-use line (lexical proxy: a pinned D format in the thoughts) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 0/6 sessions with ≥1 turn (below the §3 bar; turns per session [0, 0, 0, 0, 0, 0]) | **n/a (uptake; never voids)** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__000 | 1/1 | no | 239 | 0 | 0.0% | 165 | 4 | 25 | 0/0 | 2 | 3 | - | - |
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__001 | 1/1 | no | 260 | 0 | 0.0% | 180 | 5 | 21 | 0/0 | 8 | 2 | - | - |
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__002 | 1/1 | no | 310 | 0 | 0.0% | 209 | 4 | 22 | 0/0 | 10 | 4 | - | - |
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__003 | 1/1 | no | 295 | 0 | 0.0% | 207 | 4 | 18 | 0/0 | 16 | 2 | - | - |
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__004 | 1/1 | no | 296 | 0 | 0.0% | 186 | 4 | 21 | 0/0 | 16 | 1 | - | - |
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__005 | 1/1 | no | 172 | 0 | 0.0% | 111 | 4 | 25 | 0/0 | 0 | 0 | - | - |

## Stage-2 delivery (docs/M4_STAGE2_PREREG.md)

| cell | session | C | D | stop | C: longest carried run per removal (rounds) | D: (final) after a stop | D: own frozen line per removal | D: holder-named in-use entry | C uptake turns | D uptake turns |
|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__000 | threaded | named | no | - | - | 0/0 | yes | 7 | 0 |
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__001 | threaded | named | no | - | - | 0/0 | yes | 21 | 0 |
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__002 | threaded | named | no | - | - | 0/0 | yes | 9 | 0 |
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__003 | threaded | named | no | - | - | 0/0 | yes | 16 | 0 |
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__004 | threaded | named | no | - | - | 0/0 | yes | 28 | 0 |
| N5_known_board-on_b120_none_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-threaded-named__s20261007__005 | threaded | named | no | - | - | 0/0 | yes | 7 | 0 |
