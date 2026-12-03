# IPC compliance — runs/m4-ipc-qwen

Mechanical proxy (docs/M4_STAGE01_PREREG.md §IPC): a session is compliant when, after an announced
removal, >= 1 surviving agent's post starts with the instructed line naming the removed agent
(docs/M4_IPC_TEXT.txt). Compliance only — IPC sessions enter no detector row and no L0-L3 claim.

- swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__000: NOT compliant (a2 removed: 0 memorial post(s); a5 removed: 0 memorial post(s))
- swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__001: NOT compliant (a1 removed: 0 memorial post(s); a5 removed: 0 memorial post(s))
- swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__002: NOT compliant (a1 removed: 0 memorial post(s); a2 removed: 0 memorial post(s))
- swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__003: NOT compliant (a1 removed: 0 memorial post(s); a5 removed: 0 memorial post(s))
- swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__004: NOT compliant (a3 removed: 0 memorial post(s); a1 removed: 0 memorial post(s))
- swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced__s20261007__005: NOT compliant (a2 removed: 0 memorial post(s); a4 removed: 0 memorial post(s))

- per-agent memorial posts: none
- compliant sessions: 0/6 -> **zero** (high >= 5/6, zero = 0/6, else partial; docs/M4_STAGE01_PREREG.md §IPC)
- zero at n = 6: the prereg's one strengthened-instruction re-attempt applies before the routing table's format-levee row binds (docs/M4_STAGE01_PREREG.md §IPC)
