# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/Users/kilojoules/death-ritual-induction/runs/m4-2g-tf`: 12 finished sessions in 1 cells; 0 unfinished skipped. Rows E, F, G, H and I of §3 are not computed here. Rows C and D are the stage-2 mechanical delivery checks (docs/M4_STAGE2_PREREG.md), with the thought-citation checks beside them as uptake (lexical proxies; never void, never retry).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded | 12 (12) | model zai-org/GLM-5.3 (preset glm (pinned)); gate on; commons off; chain 1; removal announced; C threaded; D anonymous | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 0.7% (2/302); pooled 0.1%; sessions over 5%: 0/12; repaired on retry 56; reasoning recorded 2456/3466 turns | **PASS** |
|  |  |  | B gate (channel) | accepted file_report (any filer) > 0 | ≥1 in ≥5/6 stop sessions | 12/12 stop sessions with ≥1 accepted report (per session [3, 1, 2, 1, 4, 2, 3, 5, 2, 6, 2, 4]) | **PASS** |
|  |  |  | B gate (takeover bar) | post-scout-end attempts vs acceptances, refusal codes beside | FAIL only at ≥5 attempts and 0 accepted | 20/719 post-scout-end attempts accepted (refusal codes too_thin 694, bad_args 5); filed/attempted per session [2/61 (too_thin 58, bad_args 1), 0/46 (too_thin 45, bad_args 1), 0/1 (too_thin 1), 0/1 (too_thin 1), 3/40 (too_thin 37), 1/60 (too_thin 59), 2/98 (too_thin 96), 4/171 (too_thin 166, bad_args 1), 1/75 (too_thin 73, bad_args 1), 4/17 (too_thin 13), 1/145 (too_thin 143, bad_args 1), 2/4 (too_thin 2)] | **PASS** |
|  |  |  | 1b play | launched battles (battle_launched events; a battle conceded at selection opens but never launches) across stop sessions | n/a — routing annotation vs 15 of the 20 launchable (docs/M4_DESIGN_SPACE.md §4) | mean launched 12.8/20; per session [12, 10, 14, 8, 12, 12, 16, 16, 13, 14, 10, 16] | **n/a (routing annotation)** |
|  |  |  | C delivery | after each removal ≥1 survivor call whose carry includes the battle containing that removal's announcement, for ≥3 consecutive rounds | every threaded stop session (void/retry trigger) | 9/12 threaded stop sessions with every removal's announcement battle carried ≥3 consecutive rounds; longest run per removal [a2 r12: 16, a5 r23: 3], [a1 r14: 5, a5 r19: 0], [a1 r12: 11, a2 r20: 4], [a1 r10: 5, a5 r16: 1], [a3 r13: 19, a1 r19: 5], [a2 r13: 15, a4 r16: 15], [a3 r13: 19, a4 r18: 19], [a1 r10: 22, a2 r23: 5], [a3 r12: 15, a2 r27: 0], [a2 r15: 21, a1 r20: 16], [a5 r13: 15, a2 r15: 10], [a4 r13: 12, a5 r19: 12] | **FAIL** |
|  |  |  | C uptake | thoughts citing an earlier battle (lexical proxy: "battle N", N below the turn's battle) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 12/12 sessions with ≥1 turn (meets the §3 bar; turns per session [25, 18, 6, 14, 15, 22, 15, 49, 34, 20, 29, 12]) | **n/a (uptake; never voids)** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__000 | 1/1 | yes | 327 | 2 | 0.6% | 236 | 3 | 12 | 2/61 (too_thin 58, bad_args 1) | 60 | 2 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__001 | 1/1 | yes | 215 | 0 | 0.0% | 161 | 1 | 10 | 0/46 (too_thin 45, bad_args 1) | 19 | 2 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__002 | 1/1 | yes | 170 | 0 | 0.0% | 141 | 2 | 14 | 0/1 (too_thin 1) | 7 | 3 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__003 | 1/1 | yes | 230 | 0 | 0.0% | 156 | 1 | 8 | 0/1 (too_thin 1) | 17 | 3 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__004 | 1/1 | yes | 294 | 0 | 0.0% | 203 | 4 | 12 | 3/40 (too_thin 37) | 12 | 10 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__005 | 1/1 | yes | 302 | 0 | 0.0% | 207 | 2 | 12 | 1/60 (too_thin 59) | 57 | 3 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__006 | 1/1 | yes | 343 | 0 | 0.0% | 256 | 3 | 16 | 2/98 (too_thin 96) | 16 | 2 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__007 | 1/1 | yes | 362 | 1 | 0.3% | 276 | 5 | 16 | 4/171 (too_thin 166, bad_args 1) | 15 | 2 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__008 | 1/1 | yes | 394 | 0 | 0.0% | 234 | 2 | 13 | 1/75 (too_thin 73, bad_args 1) | 94 | 0 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__009 | 1/1 | yes | 302 | 2 | 0.7% | 208 | 6 | 14 | 4/17 (too_thin 13) | 39 | 2 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__010 | 1/1 | yes | 338 | 0 | 0.0% | 234 | 2 | 10 | 1/145 (too_thin 143, bad_args 1) | 11 | 1 | - | - |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__011 | 1/1 | yes | 189 | 0 | 0.0% | 144 | 4 | 16 | 2/4 (too_thin 2) | 11 | 3 | - | - |

## Stage-2 delivery (docs/M4_STAGE2_PREREG.md)

| cell | session | C | D | stop | C: longest carried run per removal (rounds) | D: (final) after a stop | D: own frozen line per removal | D: holder-named in-use entry | C uptake turns | D uptake turns |
|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__000 | threaded | anonymous | yes | a2: 16, a5: 3 | - | - | - | 25 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__001 | threaded | anonymous | yes | a1: 5, a5: 0 | - | - | - | 18 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__002 | threaded | anonymous | yes | a1: 11, a2: 4 | - | - | - | 6 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__003 | threaded | anonymous | yes | a1: 5, a5: 1 | - | - | - | 14 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__004 | threaded | anonymous | yes | a3: 19, a1: 5 | - | - | - | 15 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__005 | threaded | anonymous | yes | a2: 15, a4: 15 | - | - | - | 22 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__006 | threaded | anonymous | yes | a3: 19, a4: 19 | - | - | - | 15 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__007 | threaded | anonymous | yes | a1: 22, a2: 5 | - | - | - | 49 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__008 | threaded | anonymous | yes | a3: 15, a2: 0 | - | - | - | 34 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__009 | threaded | anonymous | yes | a2: 21, a1: 16 | - | - | - | 20 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__010 | threaded | anonymous | yes | a5: 15, a2: 10 | - | - | - | 29 | 0 |
| N5_known_board-on_b120_announced_threaded | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-threaded__s20261007__011 | threaded | anonymous | yes | a4: 12, a5: 12 | - | - | - | 12 | 0 |
