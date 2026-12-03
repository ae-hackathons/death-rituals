# M4 stage-3 GLM serve — hot-start kit (saved 2026-11-05, after killing job 334)

The F1 pilot is COMPLETE (24/24 cells, LAUNCH_RC=0) and all results are pulled to this
directory. Job 334 (the shared 8×H200 GLM-5.3 serve) was scancel'd at the cluster manager's
request. Nothing needed to restart was lost — only the warm vLLM server, which can't be copied.

## What survives the kill (on the cluster, on disk)
- **GLM-5.3 weights**: HF-cached at the pinned revision `ba32f8c19c8738e2c57c71798c601d477a7bf844`
  (141 safetensors shards) in BOTH:
  - `~/.cache/huggingface/hub/models--zai-org--GLM-5.3`
  - `/mnt/polished-lake/home/julianquick/.cache/huggingface/hub/models--zai-org--GLM-5.3`
  A resubmit finds the snapshot and skips the download → serve is warm in minutes, not hours.
- **Serve recipe**: `~/ritual-vllm/serve-glm-s2.sbatch` (verbatim copy below).
- **Driver**: `m4s3-runner.sbatch` in the session scratchpad (git-bundle clone + loopback design).
- **Git bundle + Linux node + showdown deps**: still in `/home/julianquick/` (drip-m4s3.bundle,
  node-linux-x64.tar.xz, showdown-node_modules.tar.gz).

## To hot-start the serve again
1. `ssh aes-cluster`  (via `! ` in the session if a password/login is needed)
2. `sbatch ~/ritual-vllm/serve-glm-s2.sbatch`   → note the new JOBID and its `compute-h200-177-00X`
3. Resubmit the driver pinned to the serve node (rename-proof):
   `sbatch --nodelist=$(squeue -j <SERVE_JOBID> -h -o %N) m4s3-runner.sbatch`
   (driver reaches GLM at `127.0.0.1:18353` — loopback, hostname-agnostic; the gateway blocks
   external/inter-node forwarding, so co-location on the serve node is required.)

## Serve recipe (serve-glm-s2.sbatch), verbatim as of the kill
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
export VLLM_USE_FLASHINFER_SAMPLER=0
NVROOT=$HOME/glm-toolkit/nvidia/cu13
export PATH="$NVROOT/bin:$HOME/vllm-env/bin:$PATH"
export CUDA_HOME="$NVROOT"
export LIBRARY_PATH="$NVROOT/lib"
ln -sf /usr/lib/x86_64-linux-gnu/libcuda.so.1 "$NVROOT/lib/libcuda.so" 2>/dev/null || true
export VLLM_ENGINE_READY_TIMEOUT_S=3600
export VLLM_ALLREDUCE_USE_FLASHINFER=0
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
exec $HOME/vllm-env/bin/vllm serve zai-org/GLM-5.3 --revision ba32f8c19c8738e2c57c71798c601d477a7bf844 --served-model-name zai-org/GLM-5.3 --host 0.0.0.0 --port 18353 --tensor-parallel-size 8 --max-model-len 65536 --kv-cache-dtype fp8 --enable-prefix-caching --gpu-memory-utilization 0.90 --max-num-seqs 32 --max-num-batched-tokens 8192 --reasoning-parser glm47 --dtype auto
```
