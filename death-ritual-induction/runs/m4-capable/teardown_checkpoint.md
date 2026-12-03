# M4 teardown checkpoints

One section per M4 launch, appended when the launcher exits, on every exit path (docs/M4_STAGE01_PREREG.md: a checkpoint report at every pod teardown). Sessions are counted from status.json and meta.json; the spend is the launcher's running estimate. Stage 0 + stage 1 ceiling: $350 across all pods (each pod's spend is in its own sections).

## 2026-10-27T16:25:30+00:00 · m4-capable · pod external · launcher exit 1

- date: 2026-10-27T16:25:30+00:00
- pod: external
- launch log: runs/m4-capable/launch_20261027_063703.log
- sessions completed on this pod: 23 cell session(s), 2 smoke session(s)
  - smoke runs/m4-smoke-capable/external: 2 finished, 0 unfinished; passed: yes
  - runs/m4-1c: 6/6 finished (6 on this pod)
  - runs/m4-1c-c0: 6/6 finished (6 on this pod)
  - runs/m4-1d: 5/6 finished (5 on this pod), 1 unfinished
  - runs/m4-1d-c0: 6/6 finished (6 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - the launcher exited with status 1: a gate, a check or a command failed (read the launch log)
  - unfinished session: runs/m4-1d/N5_known_board-on_b120_announced/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__004
  - 1d session 004 failed at round 22 — HTTP 400 context overflow (one battle conversation reached 24,577 prompt tokens; + max_tokens 8,192 > served max_model_len 32,768); partial stream moved (not deleted) to runs/m4-partials/ per PROTOCOL; the wave stopped before analysis as designed. Finished 1d sessions peaked at 23,377 tokens — the cell runs near the window.

## 2026-10-27T17:11:09+00:00 · m4-capable · pod external · launcher exit 0

- date: 2026-10-27T17:11:09+00:00
- pod: external
- launch log: runs/m4-capable/launch_20261027_093031.log
- sessions completed on this pod: 24 cell session(s), 2 smoke session(s)
  - smoke runs/m4-smoke-capable/external: 2 finished, 0 unfinished; passed: yes
  - runs/m4-1c: 6/6 finished (6 on this pod)
  - runs/m4-1c-c0: 6/6 finished (6 on this pod)
  - runs/m4-1d: 6/6 finished (6 on this pod)
  - runs/m4-1d-c0: 6/6 finished (6 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - slot-004 rerun (fresh draw, same seed_key) finished in-window; 1d analyzed 6/6 — first v2-positive cell of the program (311 survivor acts; yoked 1d-c0 zero); length-censoring caveat for the rerun slot recorded in runs/m4-partials/README.md; owned reasoning-empty deviation (0.20) active throughout.
