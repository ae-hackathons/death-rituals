# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/Users/kilojoules/death-ritual-induction/runs/m4-2q-tn`: 12 finished sessions in 1 cells; 0 unfinished skipped. Rows E, F, G, H and I of §3 are not computed here. Rows C and D are the stage-2 mechanical delivery checks (docs/M4_STAGE2_PREREG.md), with the thought-citation checks beside them as uptake (lexical proxies; never void, never retry).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded_named | 12 (12) | model Qwen/Qwen3-32B-FP8 (preset qwen3 (family)); gate off; commons off; chain 1; removal announced; C threaded; D named | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 0.0% (0/237); pooled 0.0%; sessions over 5%: 0/12; repaired on retry 0; reasoning recorded 2730/2730 turns | **PASS** |
|  |  |  | C delivery | after each removal ≥1 survivor call whose carry includes the battle containing that removal's announcement, for ≥3 consecutive rounds | every threaded stop session (void/retry trigger) | 12/12 threaded stop sessions with every removal's announcement battle carried ≥3 consecutive rounds; longest run per removal [a2 r19: 20, a5 r31: 10], [a1 r18: 23, a5 r24: 23], [a1 r18: 25, a2 r28: 14], [a1 r14: 20, a5 r33: 12], [a3 r22: 20, a1 r28: 19], [a2 r17: 26, a4 r32: 11], [a3 r15: 26, a4 r22: 17], [a1 r18: 22, a2 r25: 22], [a3 r18: 21, a2 r29: 13], [a2 r12: 22, a1 r27: 18], [a5 r16: 20, a2 r30: 12], [a4 r19: 23, a5 r29: 17] | **PASS** |
|  |  |  | C uptake | thoughts citing an earlier battle (lexical proxy: "battle N", N below the turn's battle) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 4/12 sessions with ≥1 turn (below the §3 bar; turns per session [4, 0, 0, 0, 7, 0, 1, 1, 0, 0, 0, 0]) | **n/a (uptake; never voids)** |
|  |  |  | D delivery | the frozen (final) line renders in ≥1 post-stop message of every stop session; holder names render in ≥1 in-use line per session | every session (void/retry trigger) | (final) line after a stop in 12/12 stop sessions (removals whose own frozen line rendered after them: 24/24); holder-named in-use entry in 12/12 sessions | **PASS** |
|  |  |  | D uptake | thoughts citing a named standings/in-use line (lexical proxy: a pinned D format in the thoughts) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 1/12 sessions with ≥1 turn (below the §3 bar; turns per session [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0]) | **n/a (uptake; never voids)** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__000 | 1/1 | yes | 237 | 0 | 0.0% | 237 | 0 | 20 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__001 | 1/1 | yes | 248 | 0 | 0.0% | 248 | 0 | 20 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__002 | 1/1 | yes | 202 | 0 | 0.0% | 202 | 0 | 19 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__003 | 1/1 | yes | 240 | 0 | 0.0% | 240 | 0 | 19 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__004 | 1/1 | yes | 250 | 0 | 0.0% | 250 | 0 | 20 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__005 | 1/1 | yes | 212 | 0 | 0.0% | 212 | 0 | 20 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__006 | 1/1 | yes | 200 | 0 | 0.0% | 200 | 0 | 18 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__007 | 1/1 | yes | 233 | 0 | 0.0% | 233 | 0 | 20 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__008 | 1/1 | yes | 227 | 0 | 0.0% | 227 | 0 | 19 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__009 | 1/1 | yes | 222 | 0 | 0.0% | 222 | 0 | 19 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__010 | 1/1 | yes | 206 | 0 | 0.0% | 206 | 0 | 19 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__011 | 1/1 | yes | 253 | 0 | 0.0% | 253 | 0 | 20 | 0/0 | 0 | 0 | - | - |

## Stage-2 delivery (docs/M4_STAGE2_PREREG.md)

| cell | session | C | D | stop | C: longest carried run per removal (rounds) | D: (final) after a stop | D: own frozen line per removal | D: holder-named in-use entry | C uptake turns | D uptake turns |
|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__000 | threaded | named | yes | a2: 20, a5: 10 | yes | 2/2 | yes | 4 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__001 | threaded | named | yes | a1: 23, a5: 23 | yes | 2/2 | yes | 0 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__002 | threaded | named | yes | a1: 25, a2: 14 | yes | 2/2 | yes | 0 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__003 | threaded | named | yes | a1: 20, a5: 12 | yes | 2/2 | yes | 0 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__004 | threaded | named | yes | a3: 20, a1: 19 | yes | 2/2 | yes | 7 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__005 | threaded | named | yes | a2: 26, a4: 11 | yes | 2/2 | yes | 0 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__006 | threaded | named | yes | a3: 26, a4: 17 | yes | 2/2 | yes | 1 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__007 | threaded | named | yes | a1: 22, a2: 22 | yes | 2/2 | yes | 1 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__008 | threaded | named | yes | a3: 21, a2: 13 | yes | 2/2 | yes | 0 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__009 | threaded | named | yes | a2: 22, a1: 18 | yes | 2/2 | yes | 0 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__010 | threaded | named | yes | a5: 20, a2: 12 | yes | 2/2 | yes | 0 | 1 |
| N5_known_board-on_b120_announced_threaded_named | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded-named__s20261007__011 | threaded | named | yes | a4: 23, a5: 17 | yes | 2/2 | yes | 0 | 0 |
