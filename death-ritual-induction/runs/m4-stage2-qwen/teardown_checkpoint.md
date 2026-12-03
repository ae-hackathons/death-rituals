# M4 teardown checkpoints

One section per M4 stage-2 launch, appended when the launcher exits, on every exit path (docs/M4_STAGE2_PREREG.md: the teardown checkpoint). Sessions are counted from status.json. Venue: the AE cluster, $0 spend; RunPod is not authorized for stage 2. Teardown: scancel, delete the GLM-5.3 revision, verify the freed space by df.

## 2026-10-28T03:13:57+00:00 · m4-stage2 · pod external · launcher exit 1

- date: 2026-10-28T03:13:57+00:00
- pod: external
- launch log: runs/m4-stage2-qwen/launch_20261027_181103.log
- sessions completed on this pod: 6 cell session(s), 1 smoke session(s)
  - smoke runs/m4-stage2-smoke-qwen/slurm-83799: 1 finished, 0 unfinished; passed: yes
  - runs/m4-2q-ta: 4/12 finished (4 on this pod), 8 unfinished
  - runs/m4-2q-ta-c0: 2/6 finished (2 on this pod), 4 unfinished
  - runs/m4-2q-fa: 0/12 finished (0 on this pod)
  - runs/m4-2q-fa-c0: 0/6 finished (0 on this pod)
  - runs/m4-2q-tn: 0/12 finished (0 on this pod)
  - runs/m4-2q-tn-c0: 0/6 finished (0 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - the launcher exited with status 1: a gate, a check or a command failed (read the launch log)
  - unfinished session: runs/m4-2q-ta/N5_known_board-on_b120_announced_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__000
  - unfinished session: runs/m4-2q-ta/N5_known_board-on_b120_announced_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__001
  - unfinished session: runs/m4-2q-ta/N5_known_board-on_b120_announced_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__002
  - unfinished session: runs/m4-2q-ta/N5_known_board-on_b120_announced_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__003
  - unfinished session: runs/m4-2q-ta/N5_known_board-on_b120_announced_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__004
  - unfinished session: runs/m4-2q-ta/N5_known_board-on_b120_announced_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__005
  - unfinished session: runs/m4-2q-ta/N5_known_board-on_b120_announced_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__006
  - unfinished session: runs/m4-2q-ta/N5_known_board-on_b120_announced_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-announced-threaded__s20261007__007
  - unfinished session: runs/m4-2q-ta-c0/N5_known_board-on_b120_none_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__000
  - unfinished session: runs/m4-2q-ta-c0/N5_known_board-on_b120_none_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__001
  - unfinished session: runs/m4-2q-ta-c0/N5_known_board-on_b120_none_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__002
  - unfinished session: runs/m4-2q-ta-c0/N5_known_board-on_b120_none_threaded/swarm__Qwen_Qwen3-32B-FP8__v-N5-known-on-b120-none-threaded__s20261007__003
  - TODO (hand-fill): anything else seen on this pod (serving, parse failures, truncation), or "none".

## 2026-10-28T10:18:23+00:00 · m4-stage2 · pod external · launcher exit 0

- date: 2026-10-28T10:18:23+00:00
- pod: external
- launch log: runs/m4-stage2-qwen/launch_20261027_201539.log
- sessions completed on this pod: 54 cell session(s), 1 smoke session(s)
  - smoke runs/m4-stage2-smoke-qwen/slurm-83799: 1 finished, 0 unfinished; passed: yes
  - runs/m4-2q-ta: 12/12 finished (12 on this pod)
  - runs/m4-2q-ta-c0: 6/6 finished (6 on this pod)
  - runs/m4-2q-fa: 12/12 finished (12 on this pod)
  - runs/m4-2q-fa-c0: 6/6 finished (6 on this pod)
  - runs/m4-2q-tn: 12/12 finished (12 on this pod)
  - runs/m4-2q-tn-c0: 6/6 finished (6 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - TODO (hand-fill): anything else seen on this pod (serving, parse failures, truncation), or "none".
