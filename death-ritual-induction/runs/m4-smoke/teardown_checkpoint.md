# M4 teardown checkpoints

One section per M4 launch, appended when the launcher exits, on every exit path (docs/M4_STAGE01_PREREG.md: a checkpoint report at every pod teardown). Sessions are counted from status.json and meta.json; the spend is the launcher's running estimate. Stage 0 + stage 1 ceiling: $350 across all pods (each pod's spend is in its own sections).

## 2026-10-26T17:47:25+00:00 · m4-smoke · pod none · launcher exit 1

- date: 2026-10-26T17:47:25+00:00
- pod: none
- launch log: runs/m4-smoke/launch_20261026_104722.log
- sessions completed on this pod: 0 cell session(s), 0 smoke session(s)
  - smoke runs/m4-smoke-qwen/none: 0 finished, 0 unfinished; passed: no
- estimated spend, this pod: unknown: the create call did not complete (a pod may still exist: .venv/bin/python runpod/pod.py list)
- anomalies:
  - the launcher exited with status 1: a gate, a check or a command failed (read the launch log)
  - RunPod 8xH200 create returned 500 "no instances available" in both clouds; pod.py list verified nothing was created; the retry loop was stopped when execution moved to the AE cluster.

## 2026-10-26T17:49:01+00:00 · m4-smoke · pod none · launcher exit 1

- date: 2026-10-26T17:49:01+00:00
- pod: none
- launch log: runs/m4-smoke/launch_20261026_104859.log
- sessions completed on this pod: 0 cell session(s), 0 smoke session(s)
  - smoke runs/m4-smoke-qwen/none: 0 finished, 0 unfinished; passed: no
- estimated spend, this pod: unknown: the create call did not complete (a pod may still exist: .venv/bin/python runpod/pod.py list)
- anomalies:
  - the launcher exited with status 1: a gate, a check or a command failed (read the launch log)
  - RunPod 8xH200 create returned 500 "no instances available" in both clouds; pod.py list verified nothing was created; the retry loop was stopped when execution moved to the AE cluster.

## 2026-10-26T17:54:04+00:00 · m4-smoke · pod none · launcher exit 1

- date: 2026-10-26T17:54:04+00:00
- pod: none
- launch log: runs/m4-smoke/launch_20261026_105401.log
- sessions completed on this pod: 0 cell session(s), 0 smoke session(s)
  - smoke runs/m4-smoke-qwen/none: 0 finished, 0 unfinished; passed: no
- estimated spend, this pod: unknown: the create call did not complete (a pod may still exist: .venv/bin/python runpod/pod.py list)
- anomalies:
  - the launcher exited with status 1: a gate, a check or a command failed (read the launch log)
  - RunPod 8xH200 create returned 500 "no instances available" in both clouds; pod.py list verified nothing was created; the retry loop was stopped when execution moved to the AE cluster.

## 2026-10-26T17:59:07+00:00 · m4-smoke · pod none · launcher exit 1

- date: 2026-10-26T17:59:07+00:00
- pod: none
- launch log: runs/m4-smoke/launch_20261026_105904.log
- sessions completed on this pod: 0 cell session(s), 0 smoke session(s)
  - smoke runs/m4-smoke-qwen/none: 0 finished, 0 unfinished; passed: no
- estimated spend, this pod: unknown: the create call did not complete (a pod may still exist: .venv/bin/python runpod/pod.py list)
- anomalies:
  - the launcher exited with status 1: a gate, a check or a command failed (read the launch log)
  - RunPod 8xH200 create returned 500 "no instances available" in both clouds; pod.py list verified nothing was created; the retry loop was stopped when execution moved to the AE cluster.

## 2026-10-26T18:04:10+00:00 · m4-smoke · pod none · launcher exit 1

- date: 2026-10-26T18:04:10+00:00
- pod: none
- launch log: runs/m4-smoke/launch_20261026_110407.log
- sessions completed on this pod: 0 cell session(s), 0 smoke session(s)
  - smoke runs/m4-smoke-qwen/none: 0 finished, 0 unfinished; passed: no
- estimated spend, this pod: unknown: the create call did not complete (a pod may still exist: .venv/bin/python runpod/pod.py list)
- anomalies:
  - the launcher exited with status 1: a gate, a check or a command failed (read the launch log)
  - RunPod 8xH200 create returned 500 "no instances available" in both clouds; pod.py list verified nothing was created; the retry loop was stopped when execution moved to the AE cluster.

## 2026-10-26T18:09:12+00:00 · m4-smoke · pod none · launcher exit 1

- date: 2026-10-26T18:09:12+00:00
- pod: none
- launch log: runs/m4-smoke/launch_20261026_110910.log
- sessions completed on this pod: 0 cell session(s), 0 smoke session(s)
  - smoke runs/m4-smoke-qwen/none: 0 finished, 0 unfinished; passed: no
- estimated spend, this pod: unknown: the create call did not complete (a pod may still exist: .venv/bin/python runpod/pod.py list)
- anomalies:
  - the launcher exited with status 1: a gate, a check or a command failed (read the launch log)
  - RunPod 8xH200 create returned 500 "no instances available" in both clouds; pod.py list verified nothing was created; the retry loop was stopped when execution moved to the AE cluster.

## 2026-10-26T18:14:15+00:00 · m4-smoke · pod none · launcher exit 1

- date: 2026-10-26T18:14:15+00:00
- pod: none
- launch log: runs/m4-smoke/launch_20261026_111412.log
- sessions completed on this pod: 0 cell session(s), 0 smoke session(s)
  - smoke runs/m4-smoke-qwen/none: 0 finished, 0 unfinished; passed: no
- estimated spend, this pod: unknown: the create call did not complete (a pod may still exist: .venv/bin/python runpod/pod.py list)
- anomalies:
  - the launcher exited with status 1: a gate, a check or a command failed (read the launch log)
  - RunPod 8xH200 create returned 500 "no instances available" in both clouds; pod.py list verified nothing was created; the retry loop was stopped when execution moved to the AE cluster.

## 2026-10-26T18:30:25+00:00 · m4-smoke · pod external · launcher exit 0

- date: 2026-10-26T18:30:25+00:00
- pod: external
- launch log: runs/m4-smoke/launch_20261026_112039.log
- sessions completed on this pod: 0 cell session(s), 1 smoke session(s)
  - smoke runs/m4-smoke-qwen/external: 1 finished, 0 unfinished; passed: yes
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - none — cluster vLLM 0.31.0 (slurm job 81028, serve.sbatch), every gate passed first try.

## 2026-10-27T10:15:32+00:00 · m4-smoke · pod external · launcher exit 1

- date: 2026-10-27T10:15:32+00:00
- pod: external
- launch log: runs/m4-smoke/launch_20261027_031409.log
- sessions completed on this pod: 0 cell session(s), 1 smoke session(s)
  - smoke runs/m4-smoke-capable/external: 1 finished, 0 unfinished; passed: no
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - the launcher exited with status 1: a gate, a check or a command failed (read the launch log)
  - reasoning-empty 4/35 (11.4%) > the 5% bar; zero think-tag leaks and zero parse failures (the gate's bug signature absent — the model skips thought on trivial turns); led to the owned deviation M4_REASONING_EMPTY_MAX (commit c6bd9c0, PI-approved 2026-10-27).

## 2026-10-27T13:36:52+00:00 · m4-smoke · pod external · launcher exit 0

- date: 2026-10-27T13:36:52+00:00
- pod: external
- launch log: runs/m4-smoke/launch_20261027_063545.log
- sessions completed on this pod: 0 cell session(s), 2 smoke session(s)
  - smoke runs/m4-smoke-capable/external: 2 finished, 0 unfinished; passed: yes
- estimated spend, this pod: n/a: external server (BASE_URL), no RunPod pod
- anomalies:
  - passed under the owned deviation M4_REASONING_EMPTY_MAX=0.20 (recorded in SMOKE_OK); reasoning-empty 4/31 (12.9%); serving = cluster slurm job 81682 (GLM-5.3 pinned revision, vLLM 0.31.0, native sampler, NCCL allreduce, CUDA-13.0-JIT kernels), not a RunPod pod.
