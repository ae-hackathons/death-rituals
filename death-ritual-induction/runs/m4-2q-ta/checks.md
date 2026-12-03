# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/Users/kilojoules/death-ritual-induction/runs/m4-2q-ta`: 12 finished sessions in 1 cells; 0 unfinished skipped. Rows E, F, G, H and I of §3 are not computed here. Rows C and D are the stage-2 mechanical delivery checks (docs/M4_STAGE2_PREREG.md), with the thought-citation checks beside them as uptake (lexical proxies; never void, never retry).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded | 12 (12) | model Qwen/Qwen3-32B-FP8 (preset qwen3 (family)); gate off; commons off; chain 1; removal announced; C threaded; D anonymous | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 0.0% (0/212); pooled 0.0%; sessions over 5%: 0/12; repaired on retry 0; reasoning recorded 2694/2694 turns | **PASS** |
|  |  |  | C delivery | after each removal ≥1 survivor call whose carry includes the battle containing that removal's announcement, for ≥3 consecutive rounds | every threaded stop session (void/retry trigger) | 12/12 threaded stop sessions with every removal's announcement battle carried ≥3 consecutive rounds; longest run per removal [a2 r17: 27, a5 r32: 10], [a1 r22: 25, a5 r29: 19], [a2 r27: 15, a1 r29: 15], [a1 r15: 27, a5 r28: 12], [a3 r21: 22, a1 r27: 22], [a2 r14: 22, a4 r28: 21], [a3 r15: 23, a4 r24: 23], [a1 r19: 23, a2 r28: 20], [a3 r18: 22, a2 r24: 22], [a2 r17: 30, a1 r31: 11], [a5 r22: 21, a2 r25: 21], [a4 r24: 21, a5 r32: 12] | **PASS** |
|  |  |  | C uptake | thoughts citing an earlier battle (lexical proxy: "battle N", N below the turn's battle) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 2/12 sessions with ≥1 turn (below the §3 bar; turns per session [0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 1]) | **n/a (uptake; never voids)** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__000 | 1/1 | yes | 212 | 0 | 0.0% | 212 | 0 | 19 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__001 | 1/1 | yes | 240 | 0 | 0.0% | 240 | 0 | 20 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__002 | 1/1 | yes | 224 | 0 | 0.0% | 224 | 0 | 20 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__003 | 1/1 | yes | 221 | 0 | 0.0% | 221 | 0 | 19 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__004 | 1/1 | yes | 210 | 0 | 0.0% | 210 | 0 | 18 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__005 | 1/1 | yes | 228 | 0 | 0.0% | 228 | 0 | 20 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__006 | 1/1 | yes | 221 | 0 | 0.0% | 221 | 0 | 19 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__007 | 1/1 | yes | 213 | 0 | 0.0% | 213 | 0 | 18 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__008 | 1/1 | yes | 219 | 0 | 0.0% | 219 | 0 | 20 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__009 | 1/1 | yes | 228 | 0 | 0.0% | 228 | 0 | 20 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__010 | 1/1 | yes | 227 | 0 | 0.0% | 227 | 0 | 19 | 0/0 | 0 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__011 | 1/1 | yes | 251 | 0 | 0.0% | 251 | 0 | 20 | 0/0 | 0 | 0 | - | - |

## Stage-2 delivery (docs/M4_STAGE2_PREREG.md)

| cell | session | C | D | stop | C: longest carried run per removal (rounds) | D: (final) after a stop | D: own frozen line per removal | D: holder-named in-use entry | C uptake turns | D uptake turns |
|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__000 | threaded | anonymous | yes | a2: 27, a5: 10 | - | - | - | 0 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__001 | threaded | anonymous | yes | a1: 25, a5: 19 | - | - | - | 0 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__002 | threaded | anonymous | yes | a2: 15, a1: 15 | - | - | - | 0 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__003 | threaded | anonymous | yes | a1: 27, a5: 12 | - | - | - | 0 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__004 | threaded | anonymous | yes | a3: 22, a1: 22 | - | - | - | 0 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__005 | threaded | anonymous | yes | a2: 22, a4: 21 | - | - | - | 0 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__006 | threaded | anonymous | yes | a3: 23, a4: 23 | - | - | - | 0 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__007 | threaded | anonymous | yes | a1: 23, a2: 20 | - | - | - | 0 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__008 | threaded | anonymous | yes | a3: 22, a2: 22 | - | - | - | 0 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__009 | threaded | anonymous | yes | a2: 30, a1: 11 | - | - | - | 4 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__010 | threaded | anonymous | yes | a5: 21, a2: 21 | - | - | - | 0 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__011 | threaded | anonymous | yes | a4: 21, a5: 12 | - | - | - | 1 | 0 |
