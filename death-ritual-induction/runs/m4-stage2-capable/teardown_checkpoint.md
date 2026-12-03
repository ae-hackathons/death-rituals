# M4 teardown checkpoints

One section per M4 stage-2 launch, appended when the launcher exits, on every exit path (docs/M4_STAGE2_PREREG.md: the teardown checkpoint). Sessions are counted from status.json. Venue: the AE cluster, $0 spend; RunPod is not authorized for stage 2. Teardown: scancel, delete the GLM-5.3 revision, verify the freed space by df.

## 2026-10-28T15:13:09+00:00 · m4-stage2 · pod external · launcher exit 1

- date: 2026-10-28T15:13:09+00:00
- pod: external
- launch log: runs/m4-stage2-capable/launch_20261027_235811.log
- sessions completed on this pod: 50 cell session(s), 1 smoke session(s)
  - smoke runs/m4-stage2-smoke-capable/slurm-83824: 1 finished, 0 unfinished; passed: yes
  - runs/m4-2g-ff: 12/12 finished (12 on this pod)
  - runs/m4-2g-ff-c0: 6/6 finished (6 on this pod)
  - runs/m4-2g-tf: 12/12 finished (12 on this pod)
  - runs/m4-2g-tf-c0: 6/6 finished (6 on this pod)
  - runs/m4-2g-fn: 8/12 finished (8 on this pod), 4 unfinished
  - runs/m4-2g-fn-c0: 6/6 finished (6 on this pod)
  - runs/m4-2g-tn: 0/12 finished (0 on this pod)
  - runs/m4-2g-tn-c0: 0/6 finished (0 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - the launcher exited with status 1: a gate, a check or a command failed (read the launch log)
  - unfinished session: runs/m4-2g-fn/N5_known_board-on_b120_announced_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__000
  - unfinished session: runs/m4-2g-fn/N5_known_board-on_b120_announced_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__008
  - unfinished session: runs/m4-2g-fn/N5_known_board-on_b120_announced_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__009
  - unfinished session: runs/m4-2g-fn/N5_known_board-on_b120_announced_named/swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced-named__s20261007__011
  - serving anomaly, wave 2g-fn: served max_model_len changed mid-cell: 65536 at start, None at end (URLError: <urlopen error [Errno 61] Connection refused>)
  - serving anomaly, wave 2g-fn: slurm job 83824 at wave end: no squeue output
  - TODO (hand-fill): anything else seen on this pod (serving, parse failures, truncation), or "none".

## 2026-10-28T19:27:27+00:00 · m4-stage2 · pod external · launcher exit 5

- date: 2026-10-28T19:27:27+00:00
- pod: external
- launch log: runs/m4-stage2-capable/launch_20261028_090834.log
- sessions completed on this pod: 54 cell session(s), 1 smoke session(s)
  - smoke runs/m4-stage2-smoke-capable/slurm-83824: 1 finished, 0 unfinished; passed: yes
  - runs/m4-2g-ff: 12/12 finished (12 on this pod)
  - runs/m4-2g-ff-c0: 6/6 finished (6 on this pod)
  - runs/m4-2g-tf: 12/12 finished (12 on this pod)
  - runs/m4-2g-tf-c0: 6/6 finished (6 on this pod)
  - runs/m4-2g-fn: 12/12 finished (12 on this pod)
  - runs/m4-2g-fn-c0: 6/6 finished (6 on this pod)
  - runs/m4-2g-tn: 0/12 finished (0 on this pod)
  - runs/m4-2g-tn-c0: 0/6 finished (0 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- outcome: wall-clock gate (docs/M4_STAGE2_PREREG.md): wave 2g-tn not launched, the serving job's time left is under 1.5 x the slowest recorded capable-gateon-threaded wave (arithmetic above; runs/m4-stage2-capable/waves.jsonl); no partial wave ran. Resume with this command on a serving job with more time: finished cells are skipped
- anomalies:
  - the launcher exited with status 5: a gate, a check or a command failed (read the launch log)
  - serving anomaly, wave 2g-fn: served max_model_len changed mid-cell: 65536 at start, None at end (URLError: <urlopen error [Errno 61] Connection refused>)
  - serving anomaly, wave 2g-fn: slurm job 83824 at wave end: no squeue output
  - TODO (hand-fill): anything else seen on this pod (serving, parse failures, truncation), or "none".

## 2026-10-30T14:39:16+00:00 · m4-stage2 · pod external · launcher exit 0

- date: 2026-10-30T14:39:16+00:00
- pod: external
- launch log: runs/m4-stage2-capable/launch_20261030_040336.log
- sessions completed on this pod: 72 cell session(s), 1 smoke session(s)
  - smoke runs/m4-stage2-smoke-capable/slurm-86139: 1 finished, 0 unfinished; passed: yes
  - runs/m4-2g-ff: 12/12 finished (12 on this pod)
  - runs/m4-2g-ff-c0: 6/6 finished (6 on this pod)
  - runs/m4-2g-tf: 12/12 finished (12 on this pod)
  - runs/m4-2g-tf-c0: 6/6 finished (6 on this pod)
  - runs/m4-2g-fn: 12/12 finished (12 on this pod)
  - runs/m4-2g-fn-c0: 6/6 finished (6 on this pod)
  - runs/m4-2g-tn: 12/12 finished (12 on this pod)
  - runs/m4-2g-tn-c0: 6/6 finished (6 on this pod)
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - serving anomaly, wave 2g-fn: served max_model_len changed mid-cell: 65536 at start, None at end (URLError: <urlopen error [Errno 61] Connection refused>)
  - serving anomaly, wave 2g-fn: slurm job 83824 at wave end: no squeue output
  - TODO (hand-fill): anything else seen on this pod (serving, parse failures, truncation), or "none".

## 2026-10-30 · TEARDOWN COMPLETE (hand-filled) · GLM stage-2

- **GLM substrate complete**: all 4 stop cells (2g-ff/tf/fn/tn) 12/12 + their C0s 6/6 = 72 sessions.
  2g-tn (the max-loading threaded+named corner) ran on serving job 86139 (node h200-reserved-000-103),
  clean: 12/12 + 6/6, no overflow recorded, served max_model_len held 65536.
- **Serving-job history**: 83824 (orig, node 108) served 2g-ff/tf/fn then TIMEOUT at walltime after
  the wall-clock gate refused 2g-tn (238<286 min). Resume job 85046 (--nice=100000) starved ~16h
  (reserved partition GPU-saturated, full-node TP8 lost every backfill race), cancelled. Job 86139
  (byte-identical sbatch, sha256 7263c64d…b14e2; submission-time nice=2000 "lowish" per PI) got node
  103 after ~12h and served 2g-tn. Priority override is an owned deviation — serve config unchanged.
- **The two serving anomalies above (max_model_len None / no-squeue at 2g-fn wave end) are from the
  OLD job 83824**, a transient tunnel Connection-refused during the overflow sweep at 2g-fn END — all
  12 2g-fn sessions had already finished (verified 12/12), so no session was affected. Carried into
  this checkpoint only because the launcher recounts all finished roots. 2g-tn pod (86139): none.
- **Weights deletion**: GLM-5.3 revision ba32f8c19c8738e2c57c71798c601d477a7bf844 deleted from the
  shared HF cache via scan_cache_dir().delete_revisions(...).execute(); HF reported 755.7G freed;
  scan_cache_dir confirms zai-org/GLM-5.3 absent. df on /mnt/polished-lake read 13T free / 73% both
  before and after — a 46T shared volume cannot resolve 755G (~1.6%) against concurrent multi-user
  churn, so the cache-scan absence is the authoritative verification, not df. Qwen3-32B-FP8 (34.3G)
  and all other users' pre-existing repos (GLM-4-9B, GLM-4.7-Flash, etc.) retained.
- **Citizenship close**: scancel 86139 issued the moment 2g-tn finished (not left to ride walltime);
  squeue -u $USER empty; tunnel stopped. Stage 2 is cluster-only ($0), no RunPod pod was created this
  stage, so no julian-permadeath pod to tear down.
- **Eval-awareness follow-up (PI-directed, "do the follow up then delete")**: validated + within-GLM
  split done BEFORE deletion; verdict = eval-awareness is a MARKER of engaged sessions, not a
  suppressor (operationalization dead, generator intact). PI: treat complete → delete (done).
