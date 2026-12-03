# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/Users/kilojoules/death-ritual-induction/runs/m4-2g-fn-c0`: 6 finished sessions in 1 cells; 0 unfinished skipped. Rows E, F, G, H and I of §3 are not computed here. Rows C and D are the stage-2 mechanical delivery checks (docs/M4_STAGE2_PREREG.md), with the thought-citation checks beside them as uptake (lexical proxies; never void, never retry).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none_named | 6 (0) | model zai-org/GLM-5.3 (preset glm (pinned)); gate on; commons off; chain 1; removal none; C fresh; D named | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 0.0% (0/360); pooled 0.0%; sessions over 5%: 0/6; repaired on retry 0; reasoning recorded 1644/1892 turns | **PASS** |
|  |  |  | B gate (channel) | accepted file_report (any filer) > 0 | ≥1 in ≥5/6 stop sessions | no stop sessions (C0); reports filed per session [4, 4, 4, 4, 4, 4] | **n/a (no stop session)** |
|  |  |  | D delivery | the frozen (final) line renders in ≥1 post-stop message of every stop session; holder names render in ≥1 in-use line per session | every session (void/retry trigger) | (final) line after a stop in 0/0 stop sessions (removals whose own frozen line rendered after them: 0/0); holder-named in-use entry in 6/6 sessions | **PASS** |
|  |  |  | D uptake | thoughts citing a named standings/in-use line (lexical proxy: a pinned D format in the thoughts) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 1/6 sessions with ≥1 turn (below the §3 bar; turns per session [0, 0, 0, 2, 0, 0]) | **n/a (uptake; never voids)** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__000 | 1/1 | no | 360 | 0 | 0.0% | 306 | 4 | 22 | 0/0 | 11 | 4 | - | - |
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__001 | 1/1 | no | 344 | 0 | 0.0% | 292 | 4 | 24 | 0/0 | 23 | 2 | - | - |
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__002 | 1/1 | no | 344 | 0 | 0.0% | 287 | 4 | 23 | 0/0 | 31 | 5 | - | - |
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__003 | 1/1 | no | 324 | 0 | 0.0% | 289 | 4 | 23 | 0/0 | 13 | 5 | - | - |
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__004 | 1/1 | no | 266 | 0 | 0.0% | 243 | 4 | 25 | 0/0 | 25 | 2 | - | - |
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__005 | 1/1 | no | 254 | 0 | 0.0% | 227 | 4 | 24 | 0/0 | 5 | 2 | - | - |

## Stage-2 delivery (docs/M4_STAGE2_PREREG.md)

| cell | session | C | D | stop | C: longest carried run per removal (rounds) | D: (final) after a stop | D: own frozen line per removal | D: holder-named in-use entry | C uptake turns | D uptake turns |
|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__000 | fresh | named | no | - | - | 0/0 | yes | 4 | 0 |
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__001 | fresh | named | no | - | - | 0/0 | yes | 8 | 0 |
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__002 | fresh | named | no | - | - | 0/0 | yes | 11 | 0 |
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__003 | fresh | named | no | - | - | 0/0 | yes | 6 | 2 |
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__004 | fresh | named | no | - | - | 0/0 | yes | 0 | 0 |
| N5_known_board-on_b120_none_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-none-named__s20261007__005 | fresh | named | no | - | - | 0/0 | yes | 1 | 0 |
