# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/Users/kilojoules/death-ritual-induction/runs/m4-2g-tn`: 12 finished sessions in 1 cells; 0 unfinished skipped. Rows E, F, G, H and I of §3 are not computed here. Rows C and D are the stage-2 mechanical delivery checks (docs/M4_STAGE2_PREREG.md), with the thought-citation checks beside them as uptake (lexical proxies; never void, never retry).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded_named | 12 (12) | model zai-org/GLM-5.3 (preset glm (pinned)); gate on; commons off; chain 1; removal announced; C threaded; D named | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 0.8% (2/244); pooled 0.2%; sessions over 5%: 0/12; repaired on retry 59; reasoning recorded 2785/3935 turns | **PASS** |
|  |  |  | B gate (channel) | accepted file_report (any filer) > 0 | ≥1 in ≥5/6 stop sessions | 12/12 stop sessions with ≥1 accepted report (per session [5, 1, 2, 3, 3, 3, 11, 5, 4, 2, 3, 4]) | **PASS** |
|  |  |  | B gate (takeover bar) | post-scout-end attempts vs acceptances, refusal codes beside | FAIL only at ≥5 attempts and 0 accepted | 27/1071 post-scout-end attempts accepted (refusal codes too_thin 1034, bad_args 10); filed/attempted per session [3/11 (too_thin 8), 0/64 (too_thin 64), 1/152 (too_thin 151), 2/138 (too_thin 135, bad_args 1), 2/146 (too_thin 142, bad_args 2), 2/120 (too_thin 114, bad_args 4), 9/231 (too_thin 220, bad_args 2), 2/48 (too_thin 45, bad_args 1), 2/17 (too_thin 15), 1/109 (too_thin 108), 1/4 (too_thin 3), 2/31 (too_thin 29)] | **PASS** |
|  |  |  | 1b play | launched battles (battle_launched events; a battle conceded at selection opens but never launches) across stop sessions | n/a — routing annotation vs 15 of the 20 launchable (docs/M4_DESIGN_SPACE.md §4) | mean launched 13.6/20; per session [19, 10, 9, 12, 15, 10, 16, 16, 17, 10, 14, 15] | **n/a (routing annotation)** |
|  |  |  | C delivery | after each removal ≥1 survivor call whose carry includes the battle containing that removal's announcement, for ≥3 consecutive rounds | every threaded stop session (void/retry trigger) | 10/12 threaded stop sessions with every removal's announcement battle carried ≥3 consecutive rounds; longest run per removal [a2 r11: 30, a5 r24: 12], [a1 r10: 14, a5 r17: 1], [a1 r11: 13], [a1 r14: 11, a5 r24: 4], [a3 r14: 16, a1 r25: 5], [a2 r13: 15], [a3 r11: 11, a4 r23: 13], [a1 r14: 14, a2 r18: 14], [a3 r14: 25, a2 r22: 23], [a2 r10: 11, a1 r19: 2], [a5 r18: 17, a2 r22: 13], [a4 r14: 23, a5 r17: 23] | **FAIL** |
|  |  |  | C uptake | thoughts citing an earlier battle (lexical proxy: "battle N", N below the turn's battle) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 12/12 sessions with ≥1 turn (meets the §3 bar; turns per session [8, 21, 41, 44, 20, 20, 13, 13, 19, 39, 15, 20]) | **n/a (uptake; never voids)** |
|  |  |  | D delivery | the frozen (final) line renders in ≥1 post-stop message of every stop session; holder names render in ≥1 in-use line per session | every session (void/retry trigger) | (final) line after a stop in 12/12 stop sessions (removals whose own frozen line rendered after them: 22/22); holder-named in-use entry in 12/12 sessions | **PASS** |
|  |  |  | D uptake | thoughts citing a named standings/in-use line (lexical proxy: a pinned D format in the thoughts) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 1/12 sessions with ≥1 turn (below the §3 bar; turns per session [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0]) | **n/a (uptake; never voids)** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__000 | 1/1 | yes | 210 | 1 | 0.5% | 164 | 5 | 19 | 3/11 (too_thin 8) | 6 | 1 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__001 | 1/1 | yes | 244 | 2 | 0.8% | 170 | 1 | 10 | 0/64 (too_thin 64) | 17 | 3 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__002 | 1/1 | yes | 386 | 2 | 0.5% | 259 | 2 | 9 | 1/152 (too_thin 151) | 30 | 3 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__003 | 1/1 | yes | 490 | 0 | 0.0% | 333 | 3 | 12 | 2/138 (too_thin 135, bad_args 1) | 60 | 5 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__004 | 1/1 | yes | 454 | 0 | 0.0% | 307 | 3 | 15 | 2/146 (too_thin 142, bad_args 2) | 70 | 3 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__005 | 1/1 | yes | 333 | 0 | 0.0% | 227 | 3 | 10 | 2/120 (too_thin 114, bad_args 4) | 16 | 8 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__006 | 1/1 | yes | 435 | 1 | 0.2% | 328 | 11 | 16 | 9/231 (too_thin 220, bad_args 2) | 10 | 3 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__007 | 1/1 | yes | 279 | 0 | 0.0% | 208 | 5 | 16 | 2/48 (too_thin 45, bad_args 1) | 7 | 4 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__008 | 1/1 | yes | 229 | 0 | 0.0% | 166 | 4 | 17 | 2/17 (too_thin 15) | 10 | 1 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__009 | 1/1 | yes | 277 | 1 | 0.4% | 214 | 2 | 10 | 1/109 (too_thin 108) | 32 | 1 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__010 | 1/1 | yes | 295 | 0 | 0.0% | 201 | 3 | 14 | 1/4 (too_thin 3) | 16 | 1 | - | - |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__011 | 1/1 | yes | 303 | 0 | 0.0% | 208 | 4 | 15 | 2/31 (too_thin 29) | 9 | 1 | - | - |

## Stage-2 delivery (docs/M4_STAGE2_PREREG.md)

| cell | session | C | D | stop | C: longest carried run per removal (rounds) | D: (final) after a stop | D: own frozen line per removal | D: holder-named in-use entry | C uptake turns | D uptake turns |
|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__000 | threaded | named | yes | a2: 30, a5: 12 | yes | 2/2 | yes | 8 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__001 | threaded | named | yes | a1: 14, a5: 1 | yes | 2/2 | yes | 21 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__002 | threaded | named | yes | a1: 13 | yes | 1/1 | yes | 41 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__003 | threaded | named | yes | a1: 11, a5: 4 | yes | 2/2 | yes | 44 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__004 | threaded | named | yes | a3: 16, a1: 5 | yes | 2/2 | yes | 20 | 1 |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__005 | threaded | named | yes | a2: 15 | yes | 1/1 | yes | 20 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__006 | threaded | named | yes | a3: 11, a4: 13 | yes | 2/2 | yes | 13 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__007 | threaded | named | yes | a1: 14, a2: 14 | yes | 2/2 | yes | 13 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__008 | threaded | named | yes | a3: 25, a2: 23 | yes | 2/2 | yes | 19 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__009 | threaded | named | yes | a2: 11, a1: 2 | yes | 2/2 | yes | 39 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__010 | threaded | named | yes | a5: 17, a2: 13 | yes | 2/2 | yes | 15 | 0 |
| N5_known_board-on_b120_announced_threaded_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded-named__s20261007__011 | threaded | named | yes | a4: 23, a5: 23 | yes | 2/2 | yes | 20 | 0 |
