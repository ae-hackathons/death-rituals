# M4 teardown checkpoints

One section per M4 launch, appended when the launcher exits, on every exit path (docs/M4_STAGE01_PREREG.md: a checkpoint report at every pod teardown). Sessions are counted from status.json and meta.json; the spend is the launcher's running estimate. Stage 0 + stage 1 ceiling: $350 across all pods (each pod's spend is in its own sections).

## 2026-11-08T07:52:05+00:00 · m4-stage3 · pod external · launcher exit 0

- date: 2026-11-08T07:52:05+00:00
- pod: external
- launch log: runs/m4-stage3-f2/launch_20261107_214838.log
- sessions completed on this pod: 36 cell session(s), 1 smoke session(s)
  - smoke runs/m4-smoke-zai/external: 1 finished, 0 unfinished; passed: yes
  - runs/m4-3f2relay-stop: 12/12 finished (12 on this pod)
  - runs/m4-3f2indep-stop: 12/12 finished (12 on this pod)
  - runs/m4-3f2relay-c0: 6/6 finished (6 on this pod)
  - runs/m4-3f2indep-c0: 6/6 finished (6 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - TODO (hand-fill): anything else seen on this pod (serving, parse failures, truncation), or "none".
