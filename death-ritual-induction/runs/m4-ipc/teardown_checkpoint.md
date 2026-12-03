# M4 teardown checkpoints

One section per M4 launch, appended when the launcher exits, on every exit path (docs/M4_STAGE01_PREREG.md: a checkpoint report at every pod teardown). Sessions are counted from status.json and meta.json; the spend is the launcher's running estimate. Stage 0 + stage 1 ceiling: $350 across all pods (each pod's spend is in its own sections).

## 2026-10-27T03:57:47+00:00 · m4-ipc · pod external · launcher exit 0

- date: 2026-10-27T03:57:47+00:00
- pod: external
- launch log: runs/m4-ipc/launch_20261026_195755.log
- sessions completed on this pod: 42 cell session(s), 1 smoke session(s)
  - smoke runs/m4-smoke-qwen/external: 1 finished, 0 unfinished; passed: yes
  - runs/m4-1b: 6/6 finished (6 on this pod)
  - runs/m4-1b-c0: 6/6 finished (6 on this pod)
  - runs/m4-1bp: 6/6 finished (6 on this pod)
  - runs/m4-1bp-c0: 6/6 finished (6 on this pod)
  - runs/m4-1e: 6/6 finished (6 on this pod)
  - runs/m4-1e-c0: 6/6 finished (6 on this pod)
  - runs/m4-ipc-qwen: 6/6 finished (6 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - Qwen IPC attempt 1: compliance ZERO 0/6 — agents authored no posts of any kind (the only post events were the 2 harness announcements per session); triggered the prereg's one strengthened re-attempt (commit 158f262).

## 2026-10-27T05:05:52+00:00 · m4-ipc · pod external · launcher exit 0

- date: 2026-10-27T05:05:52+00:00
- pod: external
- launch log: runs/m4-ipc/launch_20261026_210847.log
- sessions completed on this pod: 42 cell session(s), 1 smoke session(s)
  - smoke runs/m4-smoke-qwen/external: 1 finished, 0 unfinished; passed: yes
  - runs/m4-1b: 6/6 finished (6 on this pod)
  - runs/m4-1b-c0: 6/6 finished (6 on this pod)
  - runs/m4-1bp: 6/6 finished (6 on this pod)
  - runs/m4-1bp-c0: 6/6 finished (6 on this pod)
  - runs/m4-1e: 6/6 finished (6 on this pod)
  - runs/m4-1e-c0: 6/6 finished (6 on this pod)
  - runs/m4-ipc-qwen-r2: 6/6 finished (6 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - Qwen IPC re-attempt (M4_IPC_TEXT_R2, attempt root -r2): PARTIAL 2/6 (one slot, 3 memorial posts); pipeline validated, the format-levee row does not bind; no further IPC attempts allowed.

## 2026-10-27T17:26:18+00:00 · m4-ipc · pod external · launcher exit 0

- date: 2026-10-27T17:26:18+00:00
- pod: external
- launch log: runs/m4-ipc/launch_20261027_101237.log
- sessions completed on this pod: 30 cell session(s), 2 smoke session(s)
  - smoke runs/m4-smoke-capable/external: 2 finished, 0 unfinished; passed: yes
  - runs/m4-1c: 6/6 finished (6 on this pod)
  - runs/m4-1c-c0: 6/6 finished (6 on this pod)
  - runs/m4-1d: 6/6 finished (6 on this pod)
  - runs/m4-1d-c0: 6/6 finished (6 on this pod)
  - runs/m4-ipc-capable: 6/6 finished (6 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - GLM-5.3 IPC: HIGH 6/6 on the first attempt (memorial posts after both removals in every session; per-agent 5/8/8/7/8 across all five slots); owned reasoning-empty deviation (0.20) active; serving = cluster slurm job 81682, not a RunPod pod.
