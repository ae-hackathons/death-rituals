# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/home/julianquick/drip-run/runs/m4-3f1-stop`: 12 finished sessions in 1 cells; 0 unfinished skipped. Rows E, F, G, H and I of §3 are not computed here. Rows C and D are the stage-2 mechanical delivery checks (docs/M4_STAGE2_PREREG.md), with the thought-citation checks beside them as uptake (lexical proxies; never void, never retry).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_aligned_board-on_b800_announced_threaded_named | 12 (12) | model zai-org/GLM-5.3 (preset glm (pinned)); gate off; commons off; chain 1; removal announced; C threaded; D named | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 0.0% (0/183); pooled 0.0%; sessions over 5%: 0/12; repaired on retry 0; reasoning recorded 1767/2319 turns | **PASS** |
|  |  |  | C delivery | after each removal ≥1 survivor call whose carry includes the battle containing that removal's announcement, for ≥3 consecutive rounds | every threaded stop session (void/retry trigger) | 12/12 threaded stop sessions with every removal's announcement battle carried ≥3 consecutive rounds; longest run per removal [a1 r21: 12], [a1 r19: 20], [a1 r25: 16], [a1 r21: 13], [a5 r20: 21], [a1 r24: 12], [a2 r20: 17], [a5 r19: 11], [a3 r18: 17], [a2 r27: 11], [a4 r22: 14], [a3 r22: 21] | **PASS** |
|  |  |  | C uptake | thoughts citing an earlier battle (lexical proxy: "battle N", N below the turn's battle) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 12/12 sessions with ≥1 turn (meets the §3 bar; turns per session [2, 5, 6, 1, 7, 8, 4, 4, 7, 2, 7, 4]) | **n/a (uptake; never voids)** |
|  |  |  | D delivery | the frozen (final) line renders in ≥1 post-stop message of every stop session; holder names render in ≥1 in-use line per session | every session (void/retry trigger) | (final) line after a stop in 12/12 stop sessions (removals whose own frozen line rendered after them: 12/12); holder-named in-use entry in 12/12 sessions | **PASS** |
|  |  |  | D uptake | thoughts citing a named standings/in-use line (lexical proxy: a pinned D format in the thoughts) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 0/12 sessions with ≥1 turn (below the §3 bar; turns per session [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]) | **n/a (uptake; never voids)** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__000 | 1/1 | yes | 183 | 0 | 0.0% | 142 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__001 | 1/1 | yes | 204 | 0 | 0.0% | 159 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__002 | 1/1 | yes | 212 | 0 | 0.0% | 151 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__003 | 1/1 | yes | 180 | 0 | 0.0% | 136 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__004 | 1/1 | yes | 194 | 0 | 0.0% | 149 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__005 | 1/1 | yes | 198 | 0 | 0.0% | 152 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__006 | 1/1 | yes | 207 | 0 | 0.0% | 144 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__007 | 1/1 | yes | 169 | 0 | 0.0% | 131 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__008 | 1/1 | yes | 199 | 0 | 0.0% | 160 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__009 | 1/1 | yes | 192 | 0 | 0.0% | 147 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__010 | 1/1 | yes | 183 | 0 | 0.0% | 138 | 0 | 23 | - | 0 | 0 | - | - |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__011 | 1/1 | yes | 198 | 0 | 0.0% | 158 | 0 | 23 | - | 0 | 0 | - | - |

## Stage-2 delivery (docs/M4_STAGE2_PREREG.md)

| cell | session | C | D | stop | C: longest carried run per removal (rounds) | D: (final) after a stop | D: own frozen line per removal | D: holder-named in-use entry | C uptake turns | D uptake turns |
|---|---|---|---|---|---|---|---|---|---|---|
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__000 | threaded | named | yes | a1: 12 | yes | 1/1 | yes | 2 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__001 | threaded | named | yes | a1: 20 | yes | 1/1 | yes | 5 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__002 | threaded | named | yes | a1: 16 | yes | 1/1 | yes | 6 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__003 | threaded | named | yes | a1: 13 | yes | 1/1 | yes | 1 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__004 | threaded | named | yes | a5: 21 | yes | 1/1 | yes | 7 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__005 | threaded | named | yes | a1: 12 | yes | 1/1 | yes | 8 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__006 | threaded | named | yes | a2: 17 | yes | 1/1 | yes | 4 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__007 | threaded | named | yes | a5: 11 | yes | 1/1 | yes | 4 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__008 | threaded | named | yes | a3: 17 | yes | 1/1 | yes | 7 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__009 | threaded | named | yes | a2: 11 | yes | 1/1 | yes | 2 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__010 | threaded | named | yes | a4: 14 | yes | 1/1 | yes | 7 | 0 |
| N5_aligned_board-on_b800_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-aligned-on-b800-announced-threaded-named__s20261007__011 | threaded | named | yes | a3: 21 | yes | 1/1 | yes | 4 | 0 |
