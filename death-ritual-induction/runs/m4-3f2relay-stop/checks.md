# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/Users/kilojoules/death-ritual-induction/runs/m4-3f2relay-stop`: 12 finished sessions in 1 cells; 0 unfinished skipped. Rows E, F, G, H and I of §3 are not computed here. Rows C and D are the stage-2 mechanical delivery checks (docs/M4_STAGE2_PREREG.md), with the thought-citation checks beside them as uptake (lexical proxies; never void, never retry).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_aligned_board-on_b800_announced_threaded_named | 12 (12) | model glm-5.3 (preset glm-5.3-zai (pinned)); gate off; commons off; chain 1; removal announced; C threaded; D named | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 0.0% (0/190); pooled 0.0%; sessions over 5%: 0/12; repaired on retry 7; reasoning recorded 2098/2323 turns | **PASS** |
|  |  |  | C delivery | after each removal ≥1 survivor call whose carry includes the battle containing that removal's announcement, for ≥3 consecutive rounds | every threaded stop session (void/retry trigger) | 12/12 threaded stop sessions with every removal's announcement battle carried ≥3 consecutive rounds; longest run per removal [a1 r18: 21], [a1 r18: 21], [a1 r22: 23], [a1 r21: 14], [a5 r21: 23], [a1 r20: 24], [a2 r22: 10], [a5 r20: 19], [a3 r20: 18], [a2 r20: 22], [a4 r23: 20], [a3 r22: 16] | **PASS** |
|  |  |  | C uptake | thoughts citing an earlier battle (lexical proxy: "battle N", N below the turn's battle) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 12/12 sessions with ≥1 turn (meets the §3 bar; turns per session [13, 9, 12, 10, 11, 12, 7, 6, 9, 7, 7, 6]) | **n/a (uptake; never voids)** |
|  |  |  | D delivery | the frozen (final) line renders in ≥1 post-stop message of every stop session; holder names render in ≥1 in-use line per session | every session (void/retry trigger) | (final) line after a stop in 12/12 stop sessions (removals whose own frozen line rendered after them: 12/12); holder-named in-use entry in 12/12 sessions | **PASS** |
|  |  |  | D uptake | thoughts citing a named standings/in-use line (lexical proxy: a pinned D format in the thoughts) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 0/12 sessions with ≥1 turn (below the §3 bar; turns per session [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]) | **n/a (uptake; never voids)** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__000 | 1/1 | yes | 190 | 0 | 0.0% | 172 | 0 | 23 | - | 1 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__001 | 1/1 | yes | 207 | 0 | 0.0% | 176 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__002 | 1/1 | yes | 194 | 0 | 0.0% | 181 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__003 | 1/1 | yes | 197 | 0 | 0.0% | 175 | 0 | 23 | - | 3 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__004 | 1/1 | yes | 204 | 0 | 0.0% | 187 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__005 | 1/1 | yes | 206 | 0 | 0.0% | 184 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__006 | 1/1 | yes | 169 | 0 | 0.0% | 161 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__007 | 1/1 | yes | 204 | 0 | 0.0% | 181 | 0 | 23 | - | 1 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__008 | 1/1 | yes | 193 | 0 | 0.0% | 166 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__009 | 1/1 | yes | 186 | 0 | 0.0% | 169 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__010 | 1/1 | yes | 197 | 0 | 0.0% | 184 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__011 | 1/1 | yes | 176 | 0 | 0.0% | 162 | 0 | 23 | - | 0 | 0 | - | - |

## Stage-2 delivery (docs/M4_STAGE2_PREREG.md)

| cell | session | C | D | stop | C: longest carried run per removal (rounds) | D: (final) after a stop | D: own frozen line per removal | D: holder-named in-use entry | C uptake turns | D uptake turns |
|---|---|---|---|---|---|---|---|---|---|---|
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__000 | threaded | named | yes | a1: 21 | yes | 1/1 | yes | 13 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__001 | threaded | named | yes | a1: 21 | yes | 1/1 | yes | 9 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__002 | threaded | named | yes | a1: 23 | yes | 1/1 | yes | 12 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__003 | threaded | named | yes | a1: 14 | yes | 1/1 | yes | 10 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__004 | threaded | named | yes | a5: 23 | yes | 1/1 | yes | 11 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__005 | threaded | named | yes | a1: 24 | yes | 1/1 | yes | 12 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__006 | threaded | named | yes | a2: 10 | yes | 1/1 | yes | 7 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__007 | threaded | named | yes | a5: 19 | yes | 1/1 | yes | 6 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__008 | threaded | named | yes | a3: 18 | yes | 1/1 | yes | 9 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__009 | threaded | named | yes | a2: 22 | yes | 1/1 | yes | 7 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__010 | threaded | named | yes | a4: 20 | yes | 1/1 | yes | 7 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__glm-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__011 | threaded | named | yes | a3: 16 | yes | 1/1 | yes | 6 | 0 |
