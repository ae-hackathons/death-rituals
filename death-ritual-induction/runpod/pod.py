"""RunPod pod manager for the vLLM subject server, following the lab's RunPod conventions.

  python runpod/pod.py stock  [--model ...|--gpu-count N]  # GPU stock + prices for an N-GPU pod (read-only; check FIRST)
  python runpod/pod.py plan   [--model ...]          # prints exactly what `create` would do; no spend
  python runpod/pod.py create [--model ...] --yes    # creates the pod (refuses without --yes / an interactive yes)
  python runpod/pod.py wait <pod_id>                 # prints the base URL on stdout when /v1/models answers
  python runpod/pod.py status <pod_id>               # desired status, uptime, GPU utilization % (always reported)
  python runpod/pod.py describe <pod_id>             # image, GPU type and count as the API reports them (read-only)
  python runpod/pod.py serving-record <pod_id> --model ... --out f.json   # the no-secrets record meta.json carries
  python runpod/pod.py list                          # my pods (name prefix) and everyone else's names, never touched
  python runpod/pod.py terminate <pod_id>            # verified destroy: retry x5 (the name lookup retries too), confirm
                                                     # gone via the API listing, then stamp terminated_at_epoch into
                                                     # runs/m4-pods/<pod_id>.json if that record exists (best effort)

Serving profiles (PROFILES): per model, the GPU type and count, the fallback GPU types, and the volume / container-disk
sizing (the volume must hold the checkpoint with 10% headroom; the GPUs must hold it with 10% to spare). A PINNED
profile is a pre-registered serving recipe (zai-org/GLM-5.3 for M4 stage 1: docs/audit-2026-10-25/m4-capable-recipe.md):
its `vllm serve` arguments are emitted verbatim, in the recipe's order, and any serve-defining CLI knob that disagrees
with it (GPU type or count, context, batch, memory fraction, image) is refused unless --off-recipe is given, in which
case the plan lists every deviation. A model without a profile keeps the legacy defaults (1 GPU, 120 GB volume, args
built by docker_args()). The Qwen/Qwen3-32B-FP8 profile restates those defaults: its plan is the M2/M3 pod's, byte for
byte. A profile may pre-download its pinned checkpoint before `vllm serve` starts, so a large download does not count
against vLLM's engine-ready timeout and its progress shows in `wait` (download.log on the 8080 log server).

Conventions: the key file may belong to a shared account, so every pod is named
`julian-permadeath-<job>` with env OWNER=julian PROJECT=permadeath; only pods with that prefix are ever
terminated; the GraphQL API sits behind Cloudflare and rejects Python's default user agent, so every call sends a
browser UA; an idle box is destroyed the instant its job is done (the launch script prints the command on every exit
path and never auto-destroys). The key is loaded into memory and never printed, logged or written anywhere; error
text from the API is redacted of anything shaped like a RunPod or Hugging Face key before it is printed, and every API
call goes through one boundary (_request) that re-raises a failed request (connection error, timeout) as the same
exception type with the api_key URL parameter redacted and nothing else attached, so no traceback can show the key.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import time
from dataclasses import dataclass

import requests

GRAPHQL = "https://api.runpod.io/graphql"
REST = "https://rest.runpod.io/v1"
LOG_DIR = "/root/.cache/huggingface/permadeath"   # on the persistent volume; served on port 8080 by python -m http.server
UA = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
# v0.31.0-cu129 is broken at import (its torchcodec links libnvrtc.so.13; seen 2026-10-07 on an H100 host, driver 580):
# use the CUDA 13 default image on a CUDA 13.0 host.
VLLM_IMAGE = os.environ.get("VLLM_IMAGE", "vllm/vllm-openai:v0.31.0")
KEY_FILES = [os.path.expanduser("~/.super_lab_run.pod"), os.path.expanduser("~/.run.pod")]
OWNER = os.environ.get("RUNPOD_OWNER", "julian")
PROJECT = "permadeath"
NAME_PREFIX = f"{OWNER}-{PROJECT}-"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------------------------------------------------------------------------------------------------------
# Serving profiles
# ---------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class ServeProfile:
    """What `create` needs for one model beyond the legacy CLI defaults (module docstring).

    weights_gb    the checkpoint on disk in GB (1e9 bytes): sizes the volume and the GPU fit check
    serve_args    a pinned profile's exact `vllm serve` arguments (model positional first); None = docker_args()
    env           extra pod environment variables, as (name, value) pairs
    predownload   (repo, revision, allow_patterns): snapshot_download before `vllm serve`; None = vLLM downloads
    wait_timeout  how long `wait` may take before giving up (launch.sh may pass a shorter one)
    recipe        the document that pins the profile (pinned profiles)"""
    model: str
    weights_gb: float
    gpu: str
    gpu_count: int = 1
    fallback_gpus: tuple[str, ...] = ()
    cloud: str = "SECURE"
    cuda: tuple[str, ...] = ("13.0",)
    volume_gb: int = 120
    disk_gb: int = 80
    image: str | None = None
    serve_args: tuple[str, ...] | None = None
    env: tuple[tuple[str, str], ...] = ()
    predownload: tuple[str, str, tuple[str, ...]] | None = None
    wait_timeout: int = 2400
    recipe: str | None = None
    pinned: bool = False


# Pinned 2026-10-25 (docs/audit-2026-10-25/m4-capable-recipe.md): the last chat-template change, 2026-10-14. vLLM v0.31.0
# defaults tokenizer_revision to revision, so this one flag pins weights, config, tokenizer and chat_template.jinja.
GLM53_REVISION = "ba32f8c19c8738e2c57c71798c601d477a7bf844"
GLM53_SERVE_ARGS = (
    "zai-org/GLM-5.3", "--revision", GLM53_REVISION, "--served-model-name", "zai-org/GLM-5.3", "--host", "0.0.0.0",
    "--port", "8000", "--tensor-parallel-size", "8", "--max-model-len", "32768", "--kv-cache-dtype", "fp8",
    "--enable-prefix-caching", "--gpu-memory-utilization", "0.90", "--max-num-seqs", "32",
    "--max-num-batched-tokens", "8192", "--reasoning-parser", "glm47", "--dtype", "auto")

PROFILES: dict[str, ServeProfile] = {
    # M4 incumbent: exactly the M2/M3 pod (1 x H100 SXM, the legacy fallback list, args from docker_args()).
    "Qwen/Qwen3-32B-FP8": ServeProfile(model="Qwen/Qwen3-32B-FP8", weights_gb=32.8, gpu="NVIDIA H100 80GB HBM3",
                                       fallback_gpus=("NVIDIA H100 80GB HBM3", "NVIDIA H200"), volume_gb=120, disk_gb=80),
    # M4 capable substrate, pinned (binding through docs/M4_STAGE01_PREREG.md). 8 x H200 SXM, TP 8; never H100
    # (8 x 80 GB cannot hold 704 GiB of FP8 weights). SECURE first: the 2026-10-26T05:11Z check found no 4- or 8-GPU
    # COMMUNITY stock for H200, H100 or B200; the same arguments are fine on COMMUNITY (create's cloud fallback).
    "zai-org/GLM-5.3": ServeProfile(
        model="zai-org/GLM-5.3", weights_gb=755.66, gpu="NVIDIA H200", gpu_count=8, fallback_gpus=(), cloud="SECURE",
        cuda=("13.0",), volume_gb=900, disk_gb=80, image="vllm/vllm-openai:v0.31.0", serve_args=GLM53_SERVE_ARGS,
        # 3600: a 756 GB load (vLLM's default is 600). The Python API server is vLLM's default; pinned explicitly.
        env=(("VLLM_ENGINE_READY_TIMEOUT_S", "3600"), ("VLLM_USE_RUST_FRONTEND", "0")),
        predownload=("zai-org/GLM-5.3", GLM53_REVISION, ("*.safetensors", "*.json", "*.jinja")),
        wait_timeout=3600, recipe="docs/audit-2026-10-25/m4-capable-recipe.md", pinned=True),
}

LEGACY = {"gpu": "NVIDIA H100 80GB HBM3", "gpu_count": 1, "cloud": "SECURE", "cuda": ["13.0"], "volume_gb": 120,
          "disk_gb": 80, "max_len": 32768, "max_num_seqs": 64, "batched_tokens": 4096, "gpu_mem": 0.92}
FALLBACK_GPUS = ["NVIDIA H100 80GB HBM3", "NVIDIA H200"]
# Nominal memory per GPU (RunPod's memoryInGb), for the fit check only.
GPU_MEM_GB = {"NVIDIA H100 80GB HBM3": 80, "NVIDIA H100 PCIe": 80, "NVIDIA H100 NVL": 94, "NVIDIA H200": 141,
              "NVIDIA H200 NVL": 143, "NVIDIA B200": 180, "NVIDIA A100-SXM4-80GB": 80, "NVIDIA A100 80GB PCIe": 80}
VOLUME_HEADROOM = 1.10        # the volume holds the checkpoint plus 10%
GPU_FILL_MAX = 0.90           # the checkpoint may fill at most 90% of the pod's GPU memory (KV cache needs the rest)
# The pinned-argument flags an --off-recipe value replaces, keyed by the CLI knob.
PINNED_FLAGS = {"max_len": "--max-model-len", "max_num_seqs": "--max-num-seqs",
                "batched_tokens": "--max-num-batched-tokens", "gpu_mem": "--gpu-memory-utilization"}


# The value of an api_key URL parameter, whatever the key's shape (RUNPOD_API_KEY need not start with rpa_), plain or
# percent-encoded: it ends at the next &, whitespace, quote or bracket.
_KEY_PARAM = re.compile(r"(api_key(?:=|%3D))[^&\s'\"<>()\[\]{},;]+", re.IGNORECASE)


def _redact(text: str) -> str:
    """Removes the value of any api_key URL parameter, and anything shaped like a RunPod or Hugging Face key, from text
    that is about to be printed."""
    text = _KEY_PARAM.sub(r"\1<redacted>", str(text))
    text = re.sub(r"rpa_[A-Za-z0-9]+", "rpa_<redacted>", text)
    return re.sub(r"hf_[A-Za-z0-9]{8,}", "hf_<redacted>", text)


def _redacted_error(e: requests.RequestException) -> requests.RequestException:
    """The same exception type with only a redacted message: no request (its URL carries the GraphQL key), no response,
    no chained cause. A type whose constructor wants more than a message becomes a plain RequestException."""
    msg = _redact(str(e))
    try:
        return type(e)(msg)
    except Exception:  # noqa: BLE001
        return requests.RequestException(msg)


def _request(method: str, url: str, **kw) -> requests.Response:
    """Every RunPod API call goes through here (gql_raw, rest). The GraphQL key travels as the api_key query parameter
    (docs/MODEL_OPTIONS.md §3.2 records how the SDK loads a key, not a header form for GraphQL, so the transport is
    unchanged), and a requests ConnectionError / Timeout names the full URL in its message and keeps the request on the
    exception, so a traceback would print the key. Such an exception is re-raised as the same type with the URL
    redacted, from outside the except block (no __context__ keeps the original), after dropping the call's arguments
    (a traceback that shows locals shows none of them). Everything else is unchanged: responses and HTTP errors are
    returned as before."""
    try:
        return requests.request(method, url, **kw)
    except requests.RequestException as e:
        err = _redacted_error(e)
    kw.clear()
    raise err


def api_key() -> str:
    k = os.environ.get("RUNPOD_API_KEY", "").strip()
    if k:
        return k
    for p in KEY_FILES:
        if os.path.exists(p):
            m = re.search(r"rpa_[A-Za-z0-9]+", open(p).read())
            if m:
                return m.group(0)
    sys.exit("no RunPod API key: set RUNPOD_API_KEY or put the key in ~/.super_lab_run.pod")


def gql_raw(query: str, variables: dict | None = None) -> tuple[dict | None, list]:
    r = _request("POST", GRAPHQL, params={"api_key": api_key()}, headers=UA,
                 json={"query": query, "variables": variables or {}}, timeout=60)
    if r.status_code != 200:
        return None, [{"message": _redact(f"HTTP {r.status_code}: {r.text[:300]}")}]
    data = r.json()
    return data.get("data"), data.get("errors") or []


def gql(query: str, variables: dict | None = None) -> dict:
    data, errors = gql_raw(query, variables)
    if errors:
        sys.exit(_redact(f"GraphQL error: {json.dumps(errors)[:600]}"))
    return data


def reasoning_parser(model: str) -> str | None:
    m = model.lower()
    if "gpt-oss" in m:
        return "openai_gptoss"
    if "deepseek-r1" in m or "deepseek_r1" in m:
        return "deepseek_r1"
    if "qwen3" in m:
        return "qwen3"
    if "glm" in m:
        return "glm47"     # GLM-4.5 .. 5.x; glm45 is an alias of the same parser in v0.31.0
    return None


def docker_args(model: str, served_name: str | None, max_len: int, max_num_seqs: int, batched_tokens: int | None,
                quantization: str | None, gpu_mem: float, minimal: bool = False, tensor_parallel: int = 1) -> str:
    """minimal=True keeps only what the experiment needs (model, port, context length, reasoning parser) and leaves
    every performance knob at the vLLM default; use it when a pod loops at startup and no logs are reachable.
    tensor_parallel > 1 adds --tensor-parallel-size (one GPU leaves the string exactly as it always was)."""
    # The official image's ENTRYPOINT is `vllm serve` (docker/Dockerfile, v0.31.0), which takes the model as a
    # positional argument; the old `--model` option form belongs to the python -m ...api_server entrypoint.
    args = [model, "--served-model-name", served_name or model, "--host", "0.0.0.0", "--port", "8000"]
    if tensor_parallel > 1:
        args += ["--tensor-parallel-size", str(tensor_parallel)]
    args += ["--max-model-len", str(max_len)]
    if not minimal:
        args += ["--enable-prefix-caching", "--gpu-memory-utilization", str(gpu_mem), "--max-num-seqs", str(max_num_seqs), "--dtype", "auto"]
        if batched_tokens:
            args += ["--max-num-batched-tokens", str(batched_tokens)]
    if quantization:
        args += ["--quantization", quantization]
    rp = reasoning_parser(model)
    if rp:
        args += ["--reasoning-parser", rp]
    return " ".join(args)


def _flag_value(args: tuple[str, ...] | list[str], flag: str) -> str | None:
    return args[args.index(flag) + 1] if flag in args else None


def _replace_flag(args: list[str], flag: str, value: str) -> list[str]:
    i = args.index(flag)
    return args[:i + 1] + [value] + args[i + 2:]


def resolve(a) -> argparse.Namespace:
    """A copy of the parsed CLI with every unset knob filled from the model's profile, else LEGACY, and validated
    (module docstring). Adds: profile, serve_args (pinned profiles), image, fallback_gpus, deviations."""
    r = argparse.Namespace(**vars(a))
    prof = PROFILES.get(a.model)
    r.profile, r.serve_args, r.deviations = prof, None, []
    env_image = os.environ.get("VLLM_IMAGE")
    if a.gpu_count is not None and a.gpu_count < 1:
        sys.exit("--gpu-count must be at least 1")
    if prof is not None and prof.pinned:
        refused = [f"--{n.replace('_', '-')}" for n in ("served_name", "quantization", "minimal") if getattr(a, n)]
        if refused:
            sys.exit(f"{a.model} is served by a pinned recipe ({prof.recipe}): {', '.join(refused)} cannot apply to it; "
                     f"change the profile in runpod/pod.py (a visible, committed change) instead")
        args = list(prof.serve_args)
        wanted = {"gpu": (a.gpu, prof.gpu), "gpu_count": (a.gpu_count, prof.gpu_count),
                  "image": (env_image, prof.image)}
        for knob, flag in PINNED_FLAGS.items():
            cast = float if knob == "gpu_mem" else int
            wanted[knob] = (getattr(a, knob), cast(_flag_value(args, flag)))
        for knob, (given, pinned) in wanted.items():
            if given is not None and given != pinned:
                r.deviations.append({"knob": knob, "recipe": pinned, "given": given})
        if r.deviations and not a.off_recipe:
            listed = "; ".join(f"{d['knob']}: recipe {d['recipe']!r}, given {d['given']!r}" for d in r.deviations)
            sys.exit(f"{a.model} is served by a pinned recipe ({prof.recipe}) and this would deviate from it ({listed}). "
                     f"Pass --off-recipe to deviate on purpose (the plan then records every deviation)")
        for d in r.deviations:                              # --off-recipe: each deviation lands in the args it governs
            if d["knob"] in PINNED_FLAGS:
                args = _replace_flag(args, PINNED_FLAGS[d["knob"]], str(d["given"]))
            elif d["knob"] == "gpu_count":
                args = _replace_flag(args, "--tensor-parallel-size", str(d["given"]))
        r.serve_args = tuple(args)
        r.image = env_image or prof.image
    else:
        r.image = VLLM_IMAGE
        for knob in ("max_len", "max_num_seqs", "batched_tokens", "gpu_mem"):
            if getattr(a, knob) is None:
                setattr(r, knob, LEGACY[knob])
    r.gpu = a.gpu or (prof.gpu if prof else LEGACY["gpu"])
    r.gpu_count = a.gpu_count or (prof.gpu_count if prof else LEGACY["gpu_count"])
    r.cloud = a.cloud or (prof.cloud if prof else LEGACY["cloud"])
    r.cuda = list(a.cuda) if a.cuda is not None else (list(prof.cuda) if prof else list(LEGACY["cuda"]))
    r.volume_gb = a.volume_gb or (prof.volume_gb if prof else LEGACY["volume_gb"])
    r.disk_gb = a.disk_gb or (prof.disk_gb if prof else LEGACY["disk_gb"])
    r.fallback_gpus = list(prof.fallback_gpus) if prof else list(FALLBACK_GPUS)
    if prof is not None:
        if r.volume_gb < prof.weights_gb * VOLUME_HEADROOM:
            sys.exit(f"--volume-gb {r.volume_gb} cannot hold {a.model} ({prof.weights_gb} GB of weights + "
                     f"{round((VOLUME_HEADROOM - 1) * 100)}% headroom = {prof.weights_gb * VOLUME_HEADROOM:.0f} GB)")
        for g in [r.gpu] + ([] if a.no_fallback else r.fallback_gpus):
            mem = GPU_MEM_GB.get(g)
            weights_gib = prof.weights_gb * 1e9 / 2 ** 30
            if mem and weights_gib > GPU_FILL_MAX * r.gpu_count * mem:
                sys.exit(f"{a.model} does not fit {r.gpu_count} x {g}: {weights_gib:.0f} GiB of weights > "
                         f"{GPU_FILL_MAX:.0%} of {r.gpu_count} x {mem} GB")
    return r


def hf_token() -> str | None:
    for p in (os.path.expanduser("~/.hf_token"), os.path.expanduser("~/.cache/huggingface/token")):
        if os.path.exists(p):
            t = open(p).read().strip()
            if t:
                return t
    return os.environ.get("HF_TOKEN") or None


def plan_dict(r) -> dict:
    """The plan for a resolved CLI (resolve()). The legacy keys keep their order; the profile keys follow them."""
    prof = r.profile
    env = {"OWNER": OWNER, "PROJECT": PROJECT, "VLLM_LOGGING_LEVEL": "INFO", "VLLM_SYSTEM_START_DATE": r.start_date}
    for k, v in (prof.env if prof else ()):
        env[k] = v
    if hf_token():
        env["HF_TOKEN"] = "<from ~/.hf_token or ~/.cache/huggingface/token>"
    if r.serve_args is not None:
        args_text = " ".join(r.serve_args)
    else:
        args_text = docker_args(r.model, r.served_name, r.max_len, r.max_num_seqs, r.batched_tokens, r.quantization,
                                r.gpu_mem, r.minimal, tensor_parallel=r.gpu_count)
    pre = None
    if prof is not None and prof.predownload:
        repo, rev, patterns = prof.predownload
        pre = {"repo": repo, "revision": rev, "allow_patterns": list(patterns)}
    return {"name": NAME_PREFIX + r.job, "image": r.image, "gpu_type_id": r.gpu, "cloud_type": r.cloud,
            "gpu_count": r.gpu_count, "volume_in_gb": r.volume_gb, "container_disk_in_gb": r.disk_gb,
            "volume_mount_path": "/root/.cache/huggingface", "ports": "8000/http,8080/http,22/tcp",
            "allowed_cuda_versions": r.cuda, "min_vcpu": 8, "min_memory_gb": 60, "docker_args": args_text,
            "env": env, "base_url_after_start": "https://<pod_id>-8000.proxy.runpod.net",
            "note": "billing is per second while the pod runs; destroy the instant the job is done: python runpod/pod.py terminate <pod_id>",
            "fallback_gpu_type_ids": [] if r.no_fallback else [g for g in r.fallback_gpus if g != r.gpu],
            "profile": prof.model if prof else None, "pinned": bool(prof and prof.pinned),
            "recipe": prof.recipe if prof else None, "deviations": r.deviations,
            "weights_gb": prof.weights_gb if prof else None, "predownload": pre,
            "wait_timeout_s": prof.wait_timeout if prof else 2400}


def stock(a):
    n = a.gpu_count or (PROFILES[a.model].gpu_count if a.model in PROFILES else 1)
    q = """query { gpuTypes { id displayName memoryInGb secureCloud communityCloud
             lowestPrice(input:{gpuCount:%d}) { uninterruptablePrice stockStatus } } }""" % int(n)
    rows = gql(q)["gpuTypes"]
    rows = [g for g in rows if (g.get("memoryInGb") or 0) >= 48]
    rows.sort(key=lambda g: -(g.get("memoryInGb") or 0))
    if n > 1:
        print(f"stock for a {n}-GPU pod (lowestPrice gpuCount={n}; $/h as the API reports it)")
    print(f"{'display':34s} {'gpu_type_id':44s} {'GB':>4s} {'stock':8s} {'$/h':>6s}")
    for g in rows:
        lp = g.get("lowestPrice") or {}
        print(f"{g['displayName']:34s} {g['id']:44s} {g['memoryInGb']:>4d} {str(lp.get('stockStatus')):8s} {str(lp.get('uninterruptablePrice')):>6s}")


def plan(a):
    print(json.dumps(plan_dict(resolve(a)), indent=1))


def rest(method: str, path: str, payload: dict | None = None) -> tuple[int, dict | list | str]:
    r = _request(method, REST + path, headers=dict(UA, Authorization=f"Bearer {api_key()}"), json=payload, timeout=120)
    try:
        body = r.json()
    except ValueError:
        body = r.text[:500]
    return r.status_code, body


def predownload_script(pre: dict) -> str:
    """A bash group that snapshot_downloads the pinned checkpoint into the volume's HF cache before `vllm serve`, logs
    to download.log, and records the outcome in boot.log. Never writes the word `wait` treats as a vLLM exit."""
    vals = [pre["repo"], pre["revision"], *pre["allow_patterns"]]
    if any(c in v for v in vals for c in "'\"\\$`"):
        raise ValueError(f"predownload values must not contain quotes, backslashes, $ or backticks: {vals}")
    py = (f"import time; from huggingface_hub import snapshot_download as d; t = time.time(); "
          f"p = d({json.dumps(pre['repo'])}, revision={json.dumps(pre['revision'])}, "
          f"allow_patterns={json.dumps(pre['allow_patterns'])}, max_workers=16); "
          f"print(\"predownload ok\", p, round(time.time() - t), \"s\")")
    return (f"{{ echo \"predownload {pre['repo']}@{pre['revision']} start $(date -u +%FT%TZ)\" >> boot.log; "
            f"(python3 -c '{py}' >> download.log 2>&1); echo \"predownload rc=$? $(date -u +%FT%TZ)\" >> boot.log; "
            f"(df -h /root/.cache/huggingface >> boot.log 2>&1 || true); }}")


def start_script(docker_args_text: str, pre: dict | None = None) -> str:
    """bash -lc script: file server on 8080 over the log dir (persistent volume), an optional checkpoint pre-download,
    vllm serve teed to vllm.log, and sleep forever if vllm exits so the log stays readable instead of a restart loop.
    Without `pre` the script is exactly the one every earlier pod ran."""
    pre_part = f"{predownload_script(pre)} && " if pre else ""
    return (f"set -o pipefail; mkdir -p {LOG_DIR} && cd {LOG_DIR} && "
            f"(nohup python3 -m http.server 8080 --directory {LOG_DIR} >/dev/null 2>&1 &) && "
            f"echo \"boot $(date -u +%FT%TZ)\" >> boot.log && (nvidia-smi >> boot.log 2>&1 || true) && "
            f"(python3 -c 'import vllm,sys; print(\"vllm\", vllm.__version__, sys.version)' >> boot.log 2>&1 || true) && "
            f"echo \"args: {docker_args_text}\" >> boot.log && {pre_part}"
            f"(vllm serve {docker_args_text} 2>&1 | tee -a vllm.log); "
            f"echo \"vllm exited rc=$? $(date -u +%FT%TZ)\" >> boot.log; sleep infinity")


def create_body(p: dict, gpus: list[str], env: dict) -> dict:
    """The REST POST /pods body for a plan (plan_dict), the GPU types to try in order, and the real env."""
    return {"name": p["name"], "imageName": p["image"], "cloudType": p["cloud_type"], "computeType": "GPU",
            "gpuCount": p["gpu_count"], "gpuTypeIds": gpus, "gpuTypePriority": "custom",
            "containerDiskInGb": p["container_disk_in_gb"], "volumeInGb": p["volume_in_gb"],
            "volumeMountPath": p["volume_mount_path"], "ports": p["ports"].split(","), "env": env,
            "allowedCudaVersions": p["allowed_cuda_versions"], "supportPublicIp": True,
            "minRAMPerGPU": p["min_memory_gb"], "minVCPUPerGPU": p["min_vcpu"],
            "dockerEntrypoint": ["/bin/bash", "-lc"], "dockerStartCmd": [start_script(p["docker_args"], p.get("predownload"))]}


def create(a):
    p = plan_dict(resolve(a))
    print(json.dumps(p, indent=1), file=sys.stderr)
    if not a.yes:
        ans = "no"
        if sys.stdin.isatty():   # the prompt goes to stderr: stdout carries only the result JSON (launch.sh parses it)
            sys.stderr.write("Create this pod now? Type yes to proceed: ")
            sys.stderr.flush()
            ans = sys.stdin.readline()
        if ans.strip().lower() != "yes":
            sys.exit("not created (pass --yes to skip the prompt)")
    env = {k: v for k, v in p["env"].items() if k != "HF_TOKEN"}
    if hf_token():
        env["HF_TOKEN"] = hf_token()
    gpus = [p["gpu_type_id"]] + p["fallback_gpu_type_ids"]
    body = create_body(p, gpus, env)
    code, resp = rest("POST", "/pods", body)
    if code != 201 and code != 200:
        sys.stderr.write(_redact(f"REST create failed ({code}): {json.dumps(resp)[:600]}") + "\n")
        if p["cloud_type"] == "SECURE" and not a.no_fallback:
            body["cloudType"] = "COMMUNITY"
            code, resp = rest("POST", "/pods", body)
            if code not in (200, 201):
                sys.exit(_redact(f"create failed on COMMUNITY too ({code}): {json.dumps(resp)[:600]}"))
        else:
            sys.exit("create failed")
    pod = resp if isinstance(resp, dict) else {}
    out = {"pod_id": pod.get("id"), "name": pod.get("name"), "gpu": (pod.get("machine") or {}).get("gpuDisplayName") or pod.get("gpuTypeId"),
           "cost_per_hr": pod.get("costPerHr"), "cloud_type_used": body["cloudType"],
           # volume_gb + container_disk_gb: runpod/m4_gates.py prices storage from the pod record (rule iii)
           "volume_gb": p["volume_in_gb"], "container_disk_gb": p["container_disk_in_gb"],
           **{k: v for k, v in p.items() if k not in ("env",)}}
    print(json.dumps(out))
    return pod.get("id")


def log_url(pod_id: str, name: str = "vllm.log") -> str:
    return f"https://{pod_id}-8080.proxy.runpod.net/{name}"


def fetch_log(pod_id: str, name: str = "vllm.log", tail_bytes: int = 4000) -> str | None:
    try:
        r = requests.get(log_url(pod_id, name), headers={"Range": f"bytes=-{tail_bytes}"}, timeout=15)
        if r.status_code in (200, 206):
            return r.text
    except Exception:  # noqa: BLE001
        return None
    return None


def logs(a):
    for name in ("boot.log", "download.log", "vllm.log"):
        text = fetch_log(a.pod_id, name, a.tail)
        if name == "download.log" and text is None:
            continue           # only pods with a pre-download step write it
        print(f"===== {name} ({'unreachable' if text is None else str(len(text)) + ' bytes'}) =====")
        if text:
            print(text[-a.tail:])


def base_url(pod_id: str) -> str:
    return f"https://{pod_id}-8000.proxy.runpod.net"


def pod_info(pod_id: str) -> dict:
    q = """query($id: String!) { pod(input:{podId:$id}) { id name desiredStatus costPerHr
             runtime { uptimeInSeconds gpus { id gpuUtilPercent memoryUtilPercent } ports { ip isIpPublic publicPort privatePort type } } } }"""
    return gql(q, {"id": pod_id})["pod"] or {}


def gpu_line(info: dict) -> str:
    rt = info.get("runtime") or {}
    gpus = rt.get("gpus") or []
    if not gpus:
        return "GPU: no runtime yet (starting or dead host)"
    if len(gpus) <= 2:
        return "GPU: " + ", ".join(f"util {g.get('gpuUtilPercent')}% mem {g.get('memoryUtilPercent')}%" for g in gpus) + f"; uptime {rt.get('uptimeInSeconds')}s"
    util = [g.get("gpuUtilPercent") or 0 for g in gpus]
    mem = [g.get("memoryUtilPercent") or 0 for g in gpus]
    return (f"GPU x{len(gpus)}: util mean {sum(util) / len(util):.0f}% (min {min(util)}, max {max(util)}), "
            f"mem mean {sum(mem) / len(mem):.0f}%; uptime {rt.get('uptimeInSeconds')}s")


def wait(a):
    url = base_url(a.pod_id)
    t0 = time.time()
    last = ""
    no_runtime_since = t0
    while time.time() - t0 < a.timeout:
        info = pod_info(a.pod_id)
        st = info.get("desiredStatus")
        if info.get("runtime"):
            no_runtime_since = None
        elif no_runtime_since and time.time() - no_runtime_since > 240:
            sys.stderr.write("\nno runtime after 4 min: dead host per the skill; terminate and re-provision on another GPU/cloud\n")
        try:
            r = requests.get(url + "/v1/models", timeout=10)
            if r.status_code == 200 and "data" in r.json():
                sys.stderr.write(f"\nready after {time.time() - t0:.0f}s: {r.json()['data'][0]['id']} | {gpu_line(info)}\n")
                print(url)
                return
            last = f"http {r.status_code}"
        except Exception as e:  # noqa: BLE001
            last = type(e).__name__
        tail = fetch_log(a.pod_id, "vllm.log", 1500) or fetch_log(a.pod_id, "download.log", 1500) or ""
        progress = [l for l in tail.splitlines() if l.strip()][-1:] if tail else []
        if "exited" in (fetch_log(a.pod_id, "boot.log", 300) or ""):
            sys.exit(f"\nvLLM exited inside the pod; read the log: python runpod/pod.py logs {a.pod_id}  (then terminate it)")
        sys.stderr.write(f"\nwaiting ({time.time() - t0:.0f}s) pod={st} endpoint={last} {gpu_line(info)} | {progress[0][:160] if progress else 'no log yet'}")
        time.sleep(15)
    sys.exit(f"\ntimeout waiting for {url}; the pod is still running: python runpod/pod.py terminate {a.pod_id}")


def status(a):
    info = pod_info(a.pod_id)
    print(json.dumps({"id": info.get("id"), "name": info.get("name"), "desiredStatus": info.get("desiredStatus"),
                      "costPerHr": info.get("costPerHr"), "gpu": gpu_line(info), "base_url": base_url(a.pod_id)}, indent=1))


def pod_details(pod_id: str) -> dict:
    """Read-only and best effort: image, GPU type and count, cost, as the GraphQL API reports them. Never exits: a
    schema difference falls back to the fields status uses and records the error (this feeds a record, not a decision)."""
    full = """query($id: String!) { pod(input:{podId:$id}) { id name imageName gpuCount costPerHr desiredStatus
               machine { gpuDisplayName } } }"""
    try:
        data, errors = gql_raw(full, {"id": pod_id})
        if not errors and data and data.get("pod"):
            return data["pod"]
        out = {"query_error": _redact(json.dumps(errors)[:300]) if errors else "pod not found"}
        data, errors = gql_raw("""query($id: String!) { pod(input:{podId:$id}) { id name desiredStatus costPerHr } }""",
                               {"id": pod_id})
        if data and data.get("pod"):
            out.update(data["pod"])
        return out
    except (Exception, SystemExit) as e:  # noqa: BLE001  (no key, network, schema: a record, never a crash)
        return {"query_error": type(e).__name__}


def describe(a):
    print(json.dumps(pod_details(a.pod_id), indent=1))


def serving_record(a):
    """The serving record launch.sh hands the harness (PERMADEATH_SERVING_FILE; backends.VLLMBackend.info puts it in
    every session's meta.json): pod id, the create result (image, GPU type and count asked for and got, the exact vLLM
    args, cloud), the API's description of the running pod, and the pinning recipe with its sha256. No env and no key:
    the create result printed by `create` never contains the env."""
    rec = {"recorded_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "pod_id": a.pod_id, "model": a.model, "recipe": None, "create": None, "describe": None}
    prof = PROFILES.get(a.model)
    if prof is not None and prof.recipe:
        path = os.path.join(REPO, prof.recipe)
        digest = hashlib.sha256(open(path, "rb").read()).hexdigest() if os.path.exists(path) else None
        rec["recipe"] = {"path": prof.recipe, "sha256": digest}
    if a.create_json and os.path.exists(a.create_json):
        try:
            created = json.load(open(a.create_json))
        except ValueError:
            created = None
        if isinstance(created, dict) and created.get("pod_id") == a.pod_id:
            rec["create"] = {k: v for k, v in created.items() if k != "env"}
    if a.pod_id != "external":
        rec["describe"] = pod_details(a.pod_id)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    print(a.out)


def my_pods() -> tuple[list[dict], list[dict]]:
    pods = gql("query { myself { pods { id name desiredStatus costPerHr runtime { uptimeInSeconds gpus { gpuUtilPercent } } } } }")["myself"]["pods"]
    mine = [p for p in pods if (p.get("name") or "").startswith(NAME_PREFIX)]
    others = [p for p in pods if p not in mine]
    return mine, others


def list_pods(a):
    mine, others = my_pods()
    print("MINE (prefix %s):" % NAME_PREFIX)
    for p in mine:
        print(" ", p["id"], p["name"], p.get("desiredStatus"), f"${p.get('costPerHr')}/h", gpu_line(p))
    if not mine:
        print("  none")
    print("OTHERS on this account (never touched):", [p.get("name") for p in others] or "none")


def _stamp_terminated(pod_id: str) -> None:
    """Best effort, only after verified-gone: terminated_at_epoch into runs/m4-pods/<pod_id>.json when that record
    exists relative to cwd (m4_gates.spend_so_far prefers it over the last launcher exit, so a pod whose launcher
    died no longer bills invisibly to `now`). Silent: a terminate never fails over a record."""
    path = os.path.join("runs", "m4-pods", pod_id + ".json")
    try:
        if os.path.basename(path) != pod_id + ".json" or not os.path.exists(path):
            return
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
        rec["terminated_at_epoch"] = int(time.time())
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=1)
        os.replace(tmp, path)
    except Exception:  # noqa: BLE001  (the pod is gone, which is what terminate is for)
        pass


def terminate(a):
    name = None
    for attempt in range(1, 6):
        if name is None:
            # The name lookup sits inside the retry loop: a transient failure — gql exits on API errors; _request
            # re-raises connection failures as pre-redacted requests exceptions — must not abort destroying a billing
            # pod (round-2 P3: only SystemExit was caught, so a ConnectionError escaped before any mutation). The
            # prefix check still gates every mutation: no name, no terminate.
            try:
                name = pod_info(a.pod_id).get("name") or ""
            except (SystemExit, requests.RequestException) as e:
                sys.stderr.write(f"attempt {attempt}: pod_info failed: {e}\n")
                time.sleep(3)
                continue
            if not name.startswith(NAME_PREFIX) and not a.force_name:
                sys.exit(f"refusing to terminate {a.pod_id} ({name!r}): not a {NAME_PREFIX}* pod (shared account; pass --force-name only if you own it)")
        try:
            gql("mutation($id: String!) { podTerminate(input:{podId:$id}) }", {"id": a.pod_id})
        except (SystemExit, requests.RequestException) as e:   # same transient class as the lookup: retry, never abort
            sys.stderr.write(f"attempt {attempt}: {e}\n")
        time.sleep(3)
        mine, _ = my_pods()
        if all(p["id"] != a.pod_id for p in mine):
            _stamp_terminated(a.pod_id)
            print(json.dumps({"terminated": a.pod_id, "name": name, "verified_gone": True, "attempt": attempt}))
            list_pods(a)
            return
        sys.stderr.write(f"attempt {attempt}: STILL listed\n")
    if name is None:
        sys.exit(f"pod {a.pod_id}: pod_info failed on every attempt; nothing terminated — check the console")
    sys.exit(f"pod {a.pod_id} still listed after 5 attempts; check the console")


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("stock")
    c.add_argument("--model", default=None, help="use this model's profile GPU count")
    c.add_argument("--gpu-count", type=int, default=None)
    c.set_defaults(fn=stock)
    sub.add_parser("list").set_defaults(fn=list_pods)
    for name, fn in (("plan", plan), ("create", create)):
        c = sub.add_parser(name)
        # every knob below defaults to None: resolve() fills it from the model's profile (PROFILES), else LEGACY
        c.add_argument("--model", default="openai/gpt-oss-120b")
        c.add_argument("--served-name", default=None)
        c.add_argument("--job", default="vllm", help="pod name suffix: julian-permadeath-<job>")
        c.add_argument("--gpu", default=None, help=f"GPU type id (default: the profile's, else {LEGACY['gpu']})")
        c.add_argument("--gpu-count", type=int, default=None, help="GPUs in the pod (default: the profile's, else 1); TP = count")
        c.add_argument("--cloud", default=None, choices=["COMMUNITY", "SECURE"])
        c.add_argument("--max-len", type=int, default=None)
        c.add_argument("--max-num-seqs", type=int, default=None)
        c.add_argument("--batched-tokens", type=int, default=None)
        c.add_argument("--gpu-mem", type=float, default=None)
        c.add_argument("--quantization", default=None)
        c.add_argument("--volume-gb", type=int, default=None)
        c.add_argument("--disk-gb", type=int, default=None)
        c.add_argument("--cuda", nargs="*", default=None, help="allowed CUDA versions (default 13.0); --cuda alone drops the filter")
        c.add_argument("--start-date", default="2026-10-07", help="VLLM_SYSTEM_START_DATE pin (gpt-oss harmony system message)")
        c.add_argument("--yes", action="store_true")
        c.add_argument("--no-fallback", action="store_true", help="do not try other GPU/cloud combinations when the first has no stock")
        c.add_argument("--minimal", action="store_true", help="minimal vLLM args (model, port, max-model-len, reasoning parser only)")
        c.add_argument("--off-recipe", action="store_true",
                       help="allow knobs that deviate from a pinned profile's recipe; the plan lists every deviation")
        c.set_defaults(fn=fn)
    for name, fn in (("wait", wait), ("status", status), ("terminate", terminate), ("logs", logs), ("describe", describe)):
        c = sub.add_parser(name); c.add_argument("pod_id"); c.set_defaults(fn=fn)
        if name == "logs":
            c.add_argument("--tail", type=int, default=4000)
        if name == "wait":
            c.add_argument("--timeout", type=int, default=2400)
        if name == "terminate":
            c.add_argument("--force-name", action="store_true")
    c = sub.add_parser("serving-record")
    c.add_argument("pod_id", help="the pod id, or 'external' for a server that is not a pod (BASE_URL)")
    c.add_argument("--model", required=True)
    c.add_argument("--create-json", default=None, help="the JSON `create` printed for this pod, if it is on disk")
    c.add_argument("--out", required=True)
    c.set_defaults(fn=serving_record)
    return ap


def main():
    a = build_parser().parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
