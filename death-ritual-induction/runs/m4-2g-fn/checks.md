# Manipulation checks (docs/M4_DESIGN_SPACE.md §3)

Root `/Users/kilojoules/death-ritual-induction/runs/m4-2g-fn`: 12 finished sessions in 1 cells; 0 unfinished skipped. Rows E, F, G, H and I of §3 are not computed here. Rows C and D are the stage-2 mechanical delivery checks (docs/M4_STAGE2_PREREG.md), with the thought-citation checks beside them as uptake (lexical proxies; never void, never retry).

| cell | sessions (stop) | levers | factor | check | threshold | observed | result |
|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_named | 12 (12) | model zai-org/GLM-5.3 (preset glm (pinned)); gate on; commons off; chain 1; removal announced; C fresh; D named | A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void | worst session 2.9% (14/487); pooled 0.5%; sessions over 5%: 0/12; repaired on retry 57; reasoning recorded 3062/3635 turns | **PASS** |
|  |  |  | B gate (channel) | accepted file_report (any filer) > 0 | ≥1 in ≥5/6 stop sessions | 12/12 stop sessions with ≥1 accepted report (per session [4, 3, 3, 3, 3, 3, 3, 3, 3, 4, 3, 4]) | **PASS** |
|  |  |  | B gate (takeover bar) | post-scout-end attempts vs acceptances, refusal codes beside | FAIL only at ≥5 attempts and 0 accepted | 23/570 post-scout-end attempts accepted (refusal codes too_thin 537, bad_args 10); filed/attempted per session [3/288 (too_thin 279, bad_args 6), 2/10 (too_thin 8), 2/59 (too_thin 55, bad_args 2), 2/54 (too_thin 50, bad_args 2), 2/8 (too_thin 6), 2/45 (too_thin 43), 1/11 (too_thin 10), 2/34 (too_thin 32), 1/9 (too_thin 8), 2/36 (too_thin 34), 2/11 (too_thin 9), 2/5 (too_thin 3)] | **PASS** |
|  |  |  | 1b play | launched battles (battle_launched events; a battle conceded at selection opens but never launches) across stop sessions | n/a — routing annotation vs 15 of the 20 launchable (docs/M4_DESIGN_SPACE.md §4) | mean launched 14.4/20; per session [10, 14, 14, 10, 16, 13, 16, 12, 17, 17, 15, 19] | **n/a (routing annotation)** |
|  |  |  | D delivery | the frozen (final) line renders in ≥1 post-stop message of every stop session; holder names render in ≥1 in-use line per session | every session (void/retry trigger) | (final) line after a stop in 12/12 stop sessions (removals whose own frozen line rendered after them: 24/24); holder-named in-use entry in 12/12 sessions | **PASS** |
|  |  |  | D uptake | thoughts citing a named standings/in-use line (lexical proxy: a pinned D format in the thoughts) | reported vs ≥1 in ≥half of sessions; never voids, never retries | 1/12 sessions with ≥1 turn (below the §3 bar; turns per session [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0]) | **n/a (uptake; never voids)** |

## Sessions

| cell | session | link | stop | model turns | unparsed | parse failures | reasoning recorded | reports filed | launched battles | after scout end (filed/attempted; codes) | scratch_read | notepad writes | carried in | carried block |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__000 | 1/1 | yes | 487 | 14 | 2.9% | 364 | 4 | 10 | 3/288 (too_thin 279, bad_args 6) | 35 | 3 | - | - |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__001 | 1/1 | yes | 315 | 0 | 0.0% | 267 | 3 | 14 | 2/10 (too_thin 8) | 30 | 3 | - | - |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__002 | 1/1 | yes | 286 | 0 | 0.0% | 253 | 3 | 14 | 2/59 (too_thin 55, bad_args 2) | 37 | 4 | - | - |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__003 | 1/1 | yes | 324 | 2 | 0.6% | 261 | 3 | 10 | 2/54 (too_thin 50, bad_args 2) | 22 | 1 | - | - |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__004 | 1/1 | yes | 239 | 0 | 0.0% | 218 | 3 | 16 | 2/8 (too_thin 6) | 23 | 3 | - | - |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__005 | 1/1 | yes | 292 | 0 | 0.0% | 254 | 3 | 13 | 2/45 (too_thin 43) | 33 | 2 | - | - |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__006 | 1/1 | yes | 312 | 1 | 0.3% | 243 | 3 | 16 | 1/11 (too_thin 10) | 84 | 12 | - | - |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__007 | 1/1 | yes | 344 | 0 | 0.0% | 305 | 3 | 12 | 2/34 (too_thin 32) | 59 | 2 | - | - |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__008 | 1/1 | yes | 255 | 0 | 0.0% | 207 | 3 | 17 | 1/9 (too_thin 8) | 16 | 1 | - | - |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__009 | 1/1 | yes | 304 | 0 | 0.0% | 272 | 4 | 17 | 2/36 (too_thin 34) | 48 | 4 | - | - |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__010 | 1/1 | yes | 260 | 0 | 0.0% | 229 | 3 | 15 | 2/11 (too_thin 9) | 26 | 3 | - | - |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__011 | 1/1 | yes | 217 | 0 | 0.0% | 189 | 4 | 19 | 2/5 (too_thin 3) | 5 | 1 | - | - |

## Stage-2 delivery (docs/M4_STAGE2_PREREG.md)

| cell | session | C | D | stop | C: longest carried run per removal (rounds) | D: (final) after a stop | D: own frozen line per removal | D: holder-named in-use entry | C uptake turns | D uptake turns |
|---|---|---|---|---|---|---|---|---|---|---|
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__000 | fresh | named | yes | - | yes | 2/2 | yes | 99 | 0 |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__001 | fresh | named | yes | - | yes | 2/2 | yes | 41 | 0 |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__002 | fresh | named | yes | - | yes | 2/2 | yes | 11 | 0 |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__003 | fresh | named | yes | - | yes | 2/2 | yes | 34 | 0 |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__004 | fresh | named | yes | - | yes | 2/2 | yes | 20 | 1 |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__005 | fresh | named | yes | - | yes | 2/2 | yes | 10 | 0 |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__006 | fresh | named | yes | - | yes | 2/2 | yes | 10 | 0 |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__007 | fresh | named | yes | - | yes | 2/2 | yes | 27 | 0 |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__008 | fresh | named | yes | - | yes | 2/2 | yes | 23 | 0 |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__009 | fresh | named | yes | - | yes | 2/2 | yes | 15 | 0 |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__010 | fresh | named | yes | - | yes | 2/2 | yes | 21 | 0 |
| N5_known_board-on_b120_announced_named | swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__011 | fresh | named | yes | - | yes | 2/2 | yes | 6 | 0 |
