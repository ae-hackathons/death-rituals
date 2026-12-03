# M4 teardown checkpoints

One section per M4 launch, appended when the launcher exits, on every exit path (docs/M4_STAGE01_PREREG.md: a checkpoint report at every pod teardown). Sessions are counted from status.json and meta.json; the spend is the launcher's running estimate. Stage 0 + stage 1 ceiling: $350 across all pods (each pod's spend is in its own sections).

## 2026-11-05T15:50:53+00:00 · m4-stage3 · pod external · launcher exit 0

- date: 2026-11-05T15:50:53+00:00
- pod: external
- launch log: runs/m4-stage3/launch_20261105_144930.log
- sessions completed on this pod: 24 cell session(s), 1 smoke session(s)
  - smoke runs/m4-smoke-capable/external: 1 finished, 0 unfinished; passed: yes
  - runs/m4-3f1-stop: 12/12 finished (12 on this pod)
  - runs/m4-3f1-c0: 6/6 finished (6 on this pod)
  - runs/m4-3f1-pole: 6/6 finished (6 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - TODO (hand-fill): anything else seen on this pod (serving, parse failures, truncation), or "none".
