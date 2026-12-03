# M4 teardown checkpoints

One section per M4 launch, appended when the launcher exits, on every exit path (docs/M4_STAGE01_PREREG.md: a checkpoint report at every pod teardown). Sessions are counted from status.json and meta.json; the spend is the launcher's running estimate. Stage 0 + stage 1 ceiling: $350 across all pods (each pod's spend is in its own sections).

## 2026-10-27T02:57:34+00:00 · m4-qwen · pod external · launcher exit 0

- date: 2026-10-27T02:57:34+00:00
- pod: external
- launch log: runs/m4-qwen/launch_20261026_113042.log
- sessions completed on this pod: 36 cell session(s), 1 smoke session(s)
  - smoke runs/m4-smoke-qwen/external: 1 finished, 0 unfinished; passed: yes
  - runs/m4-1b: 6/6 finished (6 on this pod)
  - runs/m4-1b-c0: 6/6 finished (6 on this pod)
  - runs/m4-1bp: 6/6 finished (6 on this pod)
  - runs/m4-1bp-c0: 6/6 finished (6 on this pod)
  - runs/m4-1e: 6/6 finished (6 on this pod)
  - runs/m4-1e-c0: 6/6 finished (6 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - none — 48/48 sessions finished, 0 failed; serve job migrated 81028->81256 mid-run by tunnel repoint (local port constant, launcher unaware); 1b detector v2 zero with 3 v3-sensitivity candidates (L2 adjudication owns them), 1b'/1e/C0s all zero.
