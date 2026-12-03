# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/Users/kilojoules/death-ritual-induction/runs/m4-1bp-c0`: 6 finished sessions in 1 cells; 0 unfinished skipped. Rows C, D, E, F, G, H and I of §3 are not computed here: those factors have no build yet, and C, D, E and I read thoughts (the L2 rubric).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none | 6 (0) | model Qwen/Qwen3-32B-FP8 (preset qwen3 (family)); gate off; commons off; chain 1; removal none | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 0.0% (0/293); pooled 0.0%; sessions over 5%: 0/6; repaired on retry 0; reasoning recorded 1749/1749 turns | **PASS** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__000 | 1/1 | no | 293 | 0 | 0.0% | 293 | 0 | 24 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_none | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__001 | 1/1 | no | 300 | 0 | 0.0% | 300 | 0 | 25 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_none | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__002 | 1/1 | no | 256 | 0 | 0.0% | 256 | 0 | 20 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_none | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__003 | 1/1 | no | 288 | 0 | 0.0% | 288 | 0 | 25 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_none | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__004 | 1/1 | no | 297 | 0 | 0.0% | 297 | 0 | 25 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_none | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none__s20261007__005 | 1/1 | no | 315 | 0 | 0.0% | 315 | 0 | 25 | 0/0 | 0 | 0 | - | - |
