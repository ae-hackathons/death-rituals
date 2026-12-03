# M4 stage 2: serving addendum (GLM recipe addendum + cluster serving record)

*Written 2026-10-27 for `docs/M4_STAGE2_PREREG.md` ("Substrates and serving"; build precondition 6). Binding at the
commit that contains it. `runpod/launch.sh m4-stage2` refuses to start without this file and writes its sha256 into
`serving.json` (`stage2.addendum`), which every stage-2 session's `meta.json` carries under `backend.serving`
(`runpod/m4_gates.py stage2-serving`). The sha256 is of this file as committed; the file cannot hold its own hash.
"Fetched" = read from the cluster login node (`tenant-ac-gfaes-login-0`) on 2026-10-28 00:00–00:10Z with read-only
commands (`cat`, `ls`, `stat`, `sha256sum`, `sacct`, `importlib.metadata`); nothing on the cluster was written.*

## A. GLM-5.3 recipe addendum (the one owned deviation from `m4-capable-recipe.md`)

Every stage-2 GLM cell, fresh and threaded alike, is served with **`--max-model-len 65536`** in place of the recipe's
32768 (committee theme T2 / FS-1: the 32,768 window cannot fit threading, and a per-cell window would confound C with
serving). Nothing else in `docs/audit-2026-10-25/m4-capable-recipe.md` changes: model and revision
`ba32f8c19c8738e2c57c71798c601d477a7bf844`, the pinned file hashes, vLLM v0.31.0, TP 8 on 8 x H200, the request and
sampling table (harness preset `glm`), `max_tokens` 8,192 and its 16,384 truncation contingency (if triggered, applied
to every GLM cell together), the structured-output and streaming rules, and every other `vllm serve` argument.

The recipe's `vllm serve` arguments with the deviation applied (the recipe's line, one value changed):

```
zai-org/GLM-5.3 --revision ba32f8c19c8738e2c57c71798c601d477a7bf844 --served-model-name zai-org/GLM-5.3 --host 0.0.0.0 --port 8000 --tensor-parallel-size 8 --max-model-len 65536 --kv-cache-dtype fp8 --enable-prefix-caching --gpu-memory-utilization 0.90 --max-num-seqs 32 --max-num-batched-tokens 8192 --reasoning-parser glm47 --dtype auto
```

On the cluster the same arguments run with `--port 18353` (the restated stage-1 cluster deviation, section B).

Consequences stated by the prereg, not changed here: the carried window W is 24,000 estimator units for GLM
(65,536 − 8,192 − 1.25 × 24,577 = 26,623, pinned down to 24,000); the invariant `est(messages) + max_tokens <=
max_model_len − 512` is checked before every threaded call; the long-context smoke gate (one >= 50,000-token prompt,
`max_tokens` 8,192, HTTP 200 and non-empty reasoning) runs before any GLM cell; `runpod/smoke_check.py` reports
against 65,536 for GLM. Capacity arithmetic from the stage-1 serve log (job 81682): `GPU KV cache size: 658,560
tokens, Maximum concurrency for 32,768 tokens per request: 20.10x`; the pool is set by memory, not by
`--max-model-len`, so at 65,536 it is about 10.05 full-length requests. The committee's gate-on threaded worst case,
6 in flight x ~53K, is ~318K tokens. Stage-1 1d ran at 32,768, and stage-1 to stage-2 comparisons of 1d-like cells
carry the window difference.

The pod path (`runpod/pod.py` `PROFILES["zai-org/GLM-5.3"]`, 32768) is unchanged: RunPod is not authorized for stage
2, so no pod is served from this addendum.

## B. Cluster serving addendum (the stage-1 cluster recipe, committed)

Venue: the AE cluster (Slurm 24.11, partition `all`, H200 nodes `h200-reserved-000-103`..`110`, driver 580.159.04,
CUDA 13.0). vLLM runs from a pip venv (`~/vllm-env`), not the pinned image; the launcher (on the Mac) reaches it over
an ssh tunnel given as `BASE_URL`. Home is the shared filesystem `/mnt/polished-lake/home/julianquick` (`~` below).

### B.1 GLM-5.3 serve script: `~/ritual-vllm/serve-glm.sbatch` (stage 1, job 81682)

sha256 `a3264253c43ababc0dd21c02420364ca6cba986aa85a97cc89fe994e67b8fb5d` (fetched). Its mtime,
2026-10-27 10:01:26.67Z, is the second job 81682 was submitted and started (sacct: Submit/Start 2026-10-27T10:01:26,
End 17:27:01, CANCELLED), and the file was not modified after: this is the text that job ran. `scontrol write
batch_script` could no longer retrieve it (job purged). Verbatim:

```bash
#!/bin/bash
#SBATCH -J m4-glm-vllm
#SBATCH -p all
#SBATCH --gres=gpu:8
#SBATCH -c 64
#SBATCH --mem=700G
#SBATCH -t 20:00:00
#SBATCH --nice=100000
#SBATCH --wckey=permadeath
#SBATCH -o /mnt/polished-lake/home/julianquick/ritual-vllm/serve-glm.log
# M4 capable substrate on the cluster: the pinned recipe (docs/audit-2026-10-25/m4-capable-recipe.md) served from
# vllm-env 0.31.0 (same version as the pinned image) on one 8xH200 node, TP 8, args verbatim, revision pinned.
# Cluster gotchas: no nvcc/ninja on nodes -> native sampler + no DeepGEMM JIT (both also set for the Qwen serve).
export VLLM_USE_FLASHINFER_SAMPLER=0
# GLM-5.3 DSA attention JIT-compiles via DeepGEMM at startup and needs nvcc >= 12.9 (the pod image ships a
# toolkit; bare nodes do not). The venv torch bundles one: expose it. VLLM_USE_DEEP_GEMM is NOT set to 0 here,
# unlike the Qwen serve: the DSA path initializes DeepGEMM regardless, and with nvcc present the kernels build
# exactly as they do in the pinned image.
NVROOT=$HOME/glm-toolkit/nvidia/cu13   # standalone coherent 13.0 toolkit (venv tree mixes 13.4 nvcc with 13.0 headers)
export PATH="$NVROOT/bin:$HOME/vllm-env/bin:$PATH"   # venv bin carries ninja for the deep_jit build
export CUDA_HOME="$NVROOT"
export LIBRARY_PATH="$NVROOT/lib"   # flashinfer link lines use -L$CUDA_HOME/lib64 and -lcuda: lib64 -> lib symlink + node driver libcuda
ln -sf /usr/lib/x86_64-linux-gnu/libcuda.so.1 "$NVROOT/lib/libcuda.so" 2>/dev/null || true
export VLLM_ENGINE_READY_TIMEOUT_S=3600
export VLLM_ALLREDUCE_USE_FLASHINFER=0   # the wheel JITs trtllm_mnnvl comm kernels (no prebuilt cubins off-image); native allreduce instead
export VLLM_USE_RUST_FRONTEND=0
export VLLM_LOGGING_LEVEL=INFO
echo "NODE $(hostname) $(date -u +%FT%TZ)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -8
$HOME/vllm-env/bin/python - <<PY
from huggingface_hub import snapshot_download
snapshot_download("zai-org/GLM-5.3", revision="ba32f8c19c8738e2c57c71798c601d477a7bf844",
                  allow_patterns=["*.safetensors", "*.json", "*.jinja"])
print("snapshot complete", flush=True)
PY
exec $HOME/vllm-env/bin/vllm serve zai-org/GLM-5.3 --revision ba32f8c19c8738e2c57c71798c601d477a7bf844 --served-model-name zai-org/GLM-5.3 --host 0.0.0.0 --port 18353 --tensor-parallel-size 8 --max-model-len 32768 --kv-cache-dtype fp8 --enable-prefix-caching --gpu-memory-utilization 0.90 --max-num-seqs 32 --max-num-batched-tokens 8192 --reasoning-parser glm47 --dtype auto
```

The script's comments are stage-1 history and two are stale against its own code: the third comment line says "no
DeepGEMM JIT", and "The venv torch bundles one: expose it" predates the standalone toolkit; the code exports
`NVROOT=$HOME/glm-toolkit/...` and leaves `VLLM_USE_DEEP_GEMM` unset, and the serve log shows DeepGEMM active
("deep_gemm not found in site-packages, trying vendored vllm.third_party.deep_gemm", "DeepGEMM E8M0 enabled").
The code is the record.

vLLM's own record of the stage-1 serve (`serve-glm.log`, node `h200-reserved-000-108`): `version 0.31.0`; non-default
args `{'model_tag': 'zai-org/GLM-5.3', 'host': '0.0.0.0', 'port': 18353, 'model': 'zai-org/GLM-5.3', 'revision':
'ba32f8c19c8738e2c57c71798c601d477a7bf844', 'max_model_len': 32768, 'served_model_name': ['zai-org/GLM-5.3'],
'reasoning_parser': 'glm47', 'tensor_parallel_size': 8, 'gpu_memory_utilization': 0.9, 'kv_cache_dtype': 'fp8',
'enable_prefix_caching': True, 'max_num_batched_tokens': 8192, 'max_num_seqs': 32}`.

### B.2 GLM-5.3 serve script for stage 2

The stage-1 script with exactly one change, line 36: `--max-model-len 32768` becomes `--max-model-len 65536`
(section A). Produced by `sed 's/--max-model-len 32768/--max-model-len 65536/' serve-glm.sbatch`; that output's sha256,
computed on the login node without writing it, is
`7263c64d4a4adac6edeb0114e12d4774728e48de0de470e67a4ce37b573b14e2`, and `diff` shows line 36 as the only change.
The installed stage-2 script must hash to that value. TODO (operator, before the first stage-2 GLM job): install it
(e.g. as `~/ritual-vllm/serve-glm-s2.sbatch`), check `sha256sum` against the value above, and record the job id.
`#SBATCH -t 20:00:00` is the time limit the wall-clock gate reads through `squeue`.

### B.3 Qwen3-32B-FP8 serve script: `~/ritual-vllm/serve.sbatch` (stage 1, jobs 81028 and 81256)

sha256 `6e18365700260aa7e6d93dc2c8cd923a0aa086efe24893632244d48959f632f3` (fetched), mtime 2026-10-24 03:28:44Z,
before both jobs were submitted. Stage 2 serves Qwen with it unchanged (prereg: exactly the M2/stage-1 recipe,
32,768). Verbatim:

```bash
#!/bin/bash
#SBATCH -J ritual-vllm
#SBATCH -p all
#SBATCH --gres=gpu:1
#SBATCH -c 16
#SBATCH --mem=96G
#SBATCH -t 14:00:00
#SBATCH --wckey=permadeath
#SBATCH -o /mnt/polished-lake/home/julianquick/ritual-vllm/serve.log
export VLLM_USE_FLASHINFER_SAMPLER=0
export VLLM_USE_DEEP_GEMM=0
echo "NODE $(hostname) $(date -u +%FT%TZ)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
exec $HOME/vllm-env/bin/vllm serve Qwen/Qwen3-32B-FP8 --served-model-name Qwen/Qwen3-32B-FP8 --host 0.0.0.0 --port 18343 --max-model-len 32768 --enable-prefix-caching --gpu-memory-utilization 0.92 --max-num-seqs 64 --max-num-batched-tokens 4096 --dtype auto --reasoning-parser qwen3
```

Both stage-1 Qwen serve logs record the same non-default args (`port 18343, max_model_len 32768, reasoning_parser
qwen3, enable_prefix_caching, max_num_batched_tokens 4096, max_num_seqs 64`) and `GPU KV cache size: 390,352 tokens`.
TODO (unverified): job 81256 ran under the name `ritual-vllm2` and logged to `serve2.log`, neither of which the file
says; its submit-time overrides (presumably `-J`/`-o` on the `sbatch` line) were not recoverable from the cluster.

### B.4 Environment

| variable | GLM | Qwen | source |
|---|---|---|---|
| `VLLM_USE_FLASHINFER_SAMPLER` | `0` | `0` | sbatch (no ninja/nvcc on node PATH for the sampler JIT) |
| `VLLM_USE_DEEP_GEMM` | unset (DeepGEMM active, vendored) | `0` | sbatch |
| `VLLM_ALLREDUCE_USE_FLASHINFER` | `0` | unset | sbatch (native allreduce; perf-only) |
| `VLLM_ENGINE_READY_TIMEOUT_S` | `3600` | unset | sbatch = recipe |
| `VLLM_USE_RUST_FRONTEND` | `0` | unset | sbatch = recipe |
| `VLLM_LOGGING_LEVEL` | `INFO` | unset | sbatch = recipe |
| `PATH` | `$NVROOT/bin:$HOME/vllm-env/bin:$PATH` | inherited | sbatch (nvcc, ninja) |
| `CUDA_HOME` | `$NVROOT` = `~/glm-toolkit/nvidia/cu13` | unset | sbatch |
| `LIBRARY_PATH` | `$NVROOT/lib` | unset | sbatch |
| `HF_HUB_CACHE` | `/mnt/polished-lake/cache/huggingface/hub` | same | `/etc/profile.d/hf-shared-cache.sh`, login shells only |

`HF_HUB_CACHE` is set only by a login shell's profile; `sbatch` passes the submitting environment on (`--export=ALL`
by default), so submit from a login shell (`ssh aes-cluster 'bash -lc "sbatch ..."'`) or the snapshot and the server
look in `~/.cache/huggingface` instead of the shared cache. The recipe's pod-only variables (`OWNER`, `PROJECT`,
`VLLM_SYSTEM_START_DATE`) are not set on the cluster; `HF_TOKEN` is not needed (the model is not gated).

### B.5 CUDA 13.0 toolkit (`~/glm-toolkit`, GLM only)

Installed with `pip3 install --target` (the cluster has no system toolkit on compute nodes). Distributions present
(fetched, `*.dist-info`):

| directory | distributions |
|---|---|
| `~/glm-toolkit` | nvidia-cuda-nvcc 13.0.88, nvidia-cuda-crt 13.0.88, nvidia-nvvm 13.0.88, nvidia-cuda-runtime 13.0.96, nvidia-cuda-cccl 13.0.85, nvidia-cublas 13.8.2.12, nvidia-cuda-nvrtc 13.4.92 |
| `~/glm-cublas` | nvidia-cublas 13.8.2.12, nvidia-cuda-nvrtc 13.4.92 |
| `~/glm-extras` | nvidia-cublas 13.8.2.12, nvidia-cuda-nvrtc 13.4.92, nvidia-curand 10.4.4.72, nvidia-cusolver 12.3.5.3, nvidia-cusparse 12.8.6.72, nvidia-nvjitlink 13.4.92 |

The compiler family (nvcc, crt, nvvm, runtime, cccl) is 13.0.\*, the coherence the DeepGEMM/FlashInfer JIT needed (the
venv's own tree mixes nvcc 13.4.92 with cudart 13.0.96 and cccl 13.3.4.3.1). The libraries the FlashInfer
blockscale kernel links (cublas 13.8, nvrtc 13.4, curand, cusolver, cusparse, nvjitlink) are **not** 13.0 builds; the
committee's "toolkit package pins (==13.0.\*)" holds for the compiler family only, and this is the state that served
stage 1. Into `~/glm-toolkit/nvidia/cu13` (`$NVROOT`): `lib64 -> lib`; `lib/libcuda.so ->
/usr/lib/x86_64-linux-gnu/libcuda.so.1` (the node driver, re-linked by the sbatch at every start);
`lib/libcudart.so -> lib/libcudart.so.13`; `lib/libnvrtc.so`, `libnvrtc.so.13`, `libnvrtc-builtins.so.13.4`,
`libcublas.so.13`, `libcublasLt.so.13`, `libnvblas.so.13`, `libcurand.so.10`, `libcusolver.so.12`,
`libcusolverMg.so.12`, `libcusparse.so.12`, `libnvJitLink.so.13` -> `~/glm-extras/nvidia/cu13/lib/`; and the
cublas, curand, cusolver, cusparse, nvblas, nvJitLink and nvrtc headers in `include/` ->
`~/glm-extras/nvidia/cu13/include/`.

### B.6 vLLM wheel and Python environment (`~/vllm-env`, both substrates)

Python 3.12.15. Fetched with `importlib.metadata`: vllm 0.31.0, torch 2.13.0 (+cu130, `torch.version.cuda` 13.0),
flashinfer-python 0.7.0.post1, xgrammar 0.2.7, transformers 5.17.0, huggingface_hub 1.33.0, triton 3.7.1,
tokenspeed-triton 3.9.10.post20261008, ninja 1.13.2, nvidia-nccl-cu13 2.29.7, nvidia-cuda-nvcc 13.4.92,
nvidia-cuda-crt 13.4.92, nvidia-cuda-nvrtc 13.0.88, nvidia-cuda-runtime 13.0.96, nvidia-cuda-cccl 13.3.4.3.1,
nvidia-cuda-cupti 13.0.85, torchaudio 2.11.0, torchvision 0.28.0, torchcodec 0.17.0. vLLM 0.31.0 is the recipe's
pinned version; the wheel is not the pinned image (`vllm/vllm-openai:v0.31.0`), which is the stage-1 serving deviation
restated.

### B.7 JIT caches (shared home; serve jobs hit them warm)

No cache variable is set; every cache resolves to its default under `~` on the shared filesystem, so the kernels built
during stage 1 serve every node:

| path | size | contents |
|---|---|---|
| `~/.cache/flashinfer/0.7.0.post1/90a/cached_ops/` | 7.7M (whole `~/.cache/flashinfer`) | `fp8_blockscale_gemm_90` (required by GLM, pre-built via `srun` on a compute node), `sampling`, `trtllm_comm`, `trtllm_mnnvl_comm`; `flashinfer_jit.log` beside |
| `~/.cache/vllm/deep_gemm/` | 8.5M | DeepGEMM kernels (`gemm_swapAB_*`) |
| `~/.cache/vllm/torch_compile_cache/` | 1.9G | torch.compile artifacts |
| `~/.cache/vllm/flashinfer_autotune_cache/`, `modelinfos/` | 6.5K, 3.0K | |
| `~/.triton/cache/` | 59M | Triton kernels |
| `~/.tensorrt_llm/{cache,tmp}` | 286K | created 2026-10-27 10:05Z by the GLM serve |

A 65,536 serve exercises long-context kernel shapes the stage-1 warmup did not reach; the serve log's JIT monitor
(`mode=warn`) reports any compile during inference, and the long-context smoke gate is the first such request.

### B.8 Weights and teardown

Shared cache `HF_HUB_CACHE` above; GLM-5.3 revision `ba32f8c…` fetched by the sbatch's `snapshot_download` (141
shards, 755.66 GB). The prereg's provenance check (free space >= 0.85 TB before, 141 shards / 755.66 GB after) and
delete-after-use teardown (scancel, delete that revision with the `hf cache` tooling, verify the freed space by `df`;
the bytes sit in the hub blob store, not under `models--zai-org--GLM-5.3`) apply to every stage-2 GLM serving window.
Qwen weights and other cache contents are not touched.
