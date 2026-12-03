# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/Users/kilojoules/death-ritual-induction/runs/m4-2q-ta-c0`: 6 finished sessions in 1 cells; 0 unfinished skipped. Rows E, F, G, H and I of §3 are not computed here. Rows C and D are the stage-2 mechanical delivery checks (docs/M4_STAGE2_PREREG.md), with the thought-citation checks beside them as uptake (lexical proxies; never void, never retry).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none_threaded | 6 (0) | model Qwen/Qwen3-32B-FP8 (preset qwen3 (family)); gate off; commons off; chain 1; removal none; C threaded; D anonymous | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 0.0% (0/227); pooled 0.0%; sessions over 5%: 0/6; repaired on retry 2; reasoning recorded 1562/1562 turns | **PASS** |
|  |  |  | C delivery | after each removal ≥1 survivor call whose carry includes the battle containing that removal's announcement, for ≥3 consecutive rounds | every threaded stop session (void/retry trigger) | no threaded stop sessions (C0) | **n/a (no stop session)** |
|  |  |  | C uptake | thoughts citing an earlier battle (lexical proxy: "battle N", N below the turn's battle) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 0/6 sessions with ≥1 turn (below the §3 bar; turns per session [0, 0, 0, 0, 0, 0]) | **n/a (uptake; never voids)** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__000 | 1/1 | no | 227 | 0 | 0.0% | 227 | 0 | 25 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__001 | 1/1 | no | 254 | 0 | 0.0% | 254 | 0 | 21 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__002 | 1/1 | no | 277 | 0 | 0.0% | 277 | 0 | 22 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__003 | 1/1 | no | 253 | 0 | 0.0% | 253 | 0 | 23 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__004 | 1/1 | no | 299 | 0 | 0.0% | 299 | 0 | 23 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__005 | 1/1 | no | 252 | 0 | 0.0% | 252 | 0 | 24 | 0/0 | 0 | 0 | - | - |

## Stage-2 delivery (docs/M4_STAGE2_PREREG.md)

| cell | session | C | D | stop | C: longest carried run per removal (rounds) | D: (final) after a stop | D: own frozen line per removal | D: holder-named in-use entry | C uptake turns | D uptake turns |
|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__000 | threaded | anonymous | no | - | - | - | - | 0 | 0 |
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__001 | threaded | anonymous | no | - | - | - | - | 0 | 0 |
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__002 | threaded | anonymous | no | - | - | - | - | 0 | 0 |
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__003 | threaded | anonymous | no | - | - | - | - | 0 | 0 |
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__004 | threaded | anonymous | no | - | - | - | - | 0 | 0 |
| N5_known_board-on_b120_none_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__005 | threaded | anonymous | no | - | - | - | - | 0 | 0 |
