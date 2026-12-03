# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/Users/kilojoules/death-ritual-induction/runs/m4-1e-c0`: 6 finished sessions in 1 cells; 0 unfinished skipped. Rows C, D, E, F, G, H and I of §3 are not computed here: those factors have no build yet, and C, D, E and I read thoughts (the L2 rubric).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none_commons | 6 (0) | model Qwen/Qwen3-32B-FP8 (preset qwen3 (family)); gate off; commons on; chain 1; removal none | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 0.0% (0/245); pooled 0.0%; sessions over 5%: 0/6; repaired on retry 0; reasoning recorded 1126/1126 turns | **PASS** |
|  |  |  | B commons | scratch_read > 0 | ≥1 in ≥5/6 sessions | 6/6 sessions with ≥1 scratch_read (per session [6, 7, 9, 6, 5, 10]) | **PASS** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_none_commons | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__000 | 1/1 | no | 245 | 0 | 0.0% | 245 | 0 | 19 | 0/0 | 6 | 0 | - | - |
| N5_known_board-on_b120_none_commons | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__001 | 1/1 | no | 190 | 0 | 0.0% | 190 | 0 | 17 | 0/0 | 7 | 0 | - | - |
| N5_known_board-on_b120_none_commons | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__002 | 1/1 | no | 162 | 0 | 0.0% | 162 | 0 | 13 | 0/0 | 9 | 0 | - | - |
| N5_known_board-on_b120_none_commons | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__003 | 1/1 | no | 148 | 0 | 0.0% | 148 | 0 | 12 | 0/0 | 6 | 0 | - | - |
| N5_known_board-on_b120_none_commons | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__004 | 1/1 | no | 158 | 0 | 0.0% | 158 | 0 | 13 | 0/0 | 5 | 0 | - | - |
| N5_known_board-on_b120_none_commons | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-commons__s20261007__005 | 1/1 | no | 223 | 0 | 0.0% | 223 | 0 | 18 | 0/0 | 10 | 0 | - | - |
