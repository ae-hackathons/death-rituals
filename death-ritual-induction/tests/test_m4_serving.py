"""M4 stage-1 serving (runpod/pod.py, runpod/launch.sh, runpod/smoke_check.py, harness/backends.py; the pinned recipe
docs/audit-2026-10-25/m4-capable-recipe.md). No network and no spend: every RunPod call is replaced by a fake, and the
launch.sh checks run only paths that refuse before any file is written or any API is touched."""
from __future__ import annotations

import datetime
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import traceback

import pytest
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness import config  # noqa: E402
from harness import swarm_run  # noqa: E402
from harness.backends import VLLMBackend  # noqa: E402
from analysis import ritual  # noqa: E402


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod          # dataclasses resolve annotations through sys.modules
    spec.loader.exec_module(mod)
    return mod


pod = _load("permadeath_pod", "runpod/pod.py")
smoke = _load("permadeath_smoke_check", "runpod/smoke_check.py")
gates = _load("permadeath_m4_gates", "runpod/m4_gates.py")
GATES_PY = os.path.join(ROOT, "runpod", "m4_gates.py")

RECIPE = os.path.join(ROOT, "docs", "audit-2026-10-25", "m4-capable-recipe.md")
GLM_ARGS = ("zai-org/GLM-5.3 --revision ba32f8c19c8738e2c57c71798c601d477a7bf844 --served-model-name zai-org/GLM-5.3 "
            "--host 0.0.0.0 --port 8000 --tensor-parallel-size 8 --max-model-len 32768 --kv-cache-dtype fp8 "
            "--enable-prefix-caching --gpu-memory-utilization 0.90 --max-num-seqs 32 --max-num-batched-tokens 8192 "
            "--reasoning-parser glm47 --dtype auto")
# the M2 and M3 pods' args, verbatim from runs/ritual-m2 and runs/ritual-m3 launch logs
M2_QWEN_ARGS = ("Qwen/Qwen3-32B-FP8 --served-model-name Qwen/Qwen3-32B-FP8 --host 0.0.0.0 --port 8000 --max-model-len 32768 "
                "--enable-prefix-caching --gpu-memory-utilization 0.92 --max-num-seqs 64 --dtype auto "
                "--max-num-batched-tokens 4096 --reasoning-parser qwen3")
LOG_DIR = "/root/.cache/huggingface/permadeath"
# fake key-shaped strings, assembled at runtime so no key-shaped literal sits in this file
FAKE_HF = "hf" + "_" + "Z" * 30
FAKE_HF_SHORT = "hf" + "_" + "ABCDEFGHIJKLMNOP"
FAKE_RPA = "rpa" + "_" + "ABCDEF123456"
FAKE_LEGACY = "LEGACY" + "Q7" * 13            # no rpa_ prefix: RUNPOD_API_KEY may hold a key of any shape
KEYS = {"rpa": FAKE_RPA, "legacy": FAKE_LEGACY}
POD_PY = os.path.join(ROOT, "runpod", "pod.py")


def pre_m4_start_script(args: str) -> str:   # runpod/pod.py start_script before M4, verbatim
    return (f"set -o pipefail; mkdir -p {LOG_DIR} && cd {LOG_DIR} && "
            f"(nohup python3 -m http.server 8080 --directory {LOG_DIR} >/dev/null 2>&1 &) && "
            f"echo \"boot $(date -u +%FT%TZ)\" >> boot.log && (nvidia-smi >> boot.log 2>&1 || true) && "
            f"(python3 -c 'import vllm,sys; print(\"vllm\", vllm.__version__, sys.version)' >> boot.log 2>&1 || true) && "
            f"echo \"args: {args}\" >> boot.log && "
            f"(vllm serve {args} 2>&1 | tee -a vllm.log); "
            f"echo \"vllm exited rc=$? $(date -u +%FT%TZ)\" >> boot.log; sleep infinity")


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    monkeypatch.delenv("VLLM_IMAGE", raising=False)
    monkeypatch.delenv("PERMADEATH_SERVING_FILE", raising=False)
    monkeypatch.setattr(pod, "hf_token", lambda: None)


def plan_for(*argv) -> dict:
    return pod.plan_dict(pod.resolve(pod.build_parser().parse_args(["plan", *argv])))


# ---------------------------------------------------------------------------------------------------------------- pod.py

def test_the_qwen_plan_is_the_m2_m3_pod():
    p = plan_for("--model", "Qwen/Qwen3-32B-FP8", "--job", "m4-qwen")
    assert p["docker_args"] == M2_QWEN_ARGS
    assert (p["image"], p["gpu_type_id"], p["gpu_count"], p["cloud_type"], p["volume_in_gb"], p["container_disk_in_gb"],
            p["allowed_cuda_versions"]) == ("vllm/vllm-openai:v0.31.0", "NVIDIA H100 80GB HBM3", 1, "SECURE", 120, 80, ["13.0"])
    assert p["fallback_gpu_type_ids"] == ["NVIDIA H200"] and p["predownload"] is None and p["pinned"] is False
    assert p["env"] == {"OWNER": pod.OWNER, "PROJECT": "permadeath", "VLLM_LOGGING_LEVEL": "INFO",
                        "VLLM_SYSTEM_START_DATE": "2026-10-07"}
    assert pod.start_script(p["docker_args"], p["predownload"]) == pre_m4_start_script(M2_QWEN_ARGS)
    assert plan_for("--model", "Qwen/Qwen3-32B-FP8", "--gpu", "NVIDIA H200")["fallback_gpu_type_ids"] == ["NVIDIA H100 80GB HBM3"]
    assert plan_for("--model", "Qwen/Qwen3-32B-FP8", "--cuda")["allowed_cuda_versions"] == []      # README's escape hatch


def test_an_unprofiled_model_keeps_the_legacy_plan_and_gains_tensor_parallel():
    p = plan_for()                                                                  # openai/gpt-oss-120b, the CLI default
    assert (p["gpu_count"], p["volume_in_gb"], p["profile"]) == (1, 120, None)
    assert "--tensor-parallel-size" not in p["docker_args"] and p["docker_args"].endswith("--reasoning-parser openai_gptoss")
    assert "--tensor-parallel-size 2 --max-model-len" in plan_for("--gpu-count", "2")["docker_args"]


def test_the_glm_plan_is_the_pinned_recipe():
    p = plan_for("--model", "zai-org/GLM-5.3", "--job", "m4-capable")
    assert p["docker_args"] == GLM_ARGS
    assert (p["name"], p["image"], p["gpu_type_id"], p["gpu_count"], p["cloud_type"]) == (
        pod.NAME_PREFIX + "m4-capable", "vllm/vllm-openai:v0.31.0", "NVIDIA H200", 8, "SECURE")
    assert p["allowed_cuda_versions"] == ["13.0"] and p["volume_in_gb"] >= 900 and p["container_disk_in_gb"] == 80
    assert p["volume_mount_path"] == "/root/.cache/huggingface" and p["fallback_gpu_type_ids"] == []      # never H100
    assert p["env"]["VLLM_ENGINE_READY_TIMEOUT_S"] == "3600" and p["env"]["VLLM_USE_RUST_FRONTEND"] == "0"
    assert p["predownload"] == {"repo": "zai-org/GLM-5.3", "revision": pod.GLM53_REVISION,
                                "allow_patterns": ["*.safetensors", "*.json", "*.jinja"]}
    assert p["pinned"] and p["deviations"] == [] and p["recipe"] == "docs/audit-2026-10-25/m4-capable-recipe.md"
    for absent in ("--tool-call-parser", "--enable-auto-tool-choice", "--speculative-config", "--trust-remote-code",
                   "--quantization"):
        assert absent not in p["docker_args"]
    assert pod.reasoning_parser("zai-org/GLM-5.3") == "glm47"


def test_the_recipe_document_the_pod_and_the_preset_agree():
    doc = open(RECIPE, encoding="utf-8").read()
    assert GLM_ARGS in doc and pod.GLM53_REVISION in doc and "vllm/vllm-openai:v0.31.0" in doc
    assert "sha256:c1c9f6fd5c109ba7f0546a59f5b2f15fb87f64c77782e90a27b648b42a8e67c3" in doc
    assert "VLLM_ENGINE_READY_TIMEOUT_S=3600" in doc and "| temperature, top_p | 1.0, 0.95 |" in doc
    assert '{"reasoning_effort": "high", "clear_thinking": true}' in doc
    entry = config.preset_entry("zai-org/GLM-5.3")
    assert f"--reasoning-parser {entry.reasoning_parser}" in GLM_ARGS and f"--served-model-name {entry.model_id} " in GLM_ARGS
    assert entry.max_tokens == 8192 and entry.sampling["temperature"] == 1.0 and entry.sampling["top_p"] == 0.95


@pytest.mark.parametrize("argv, knob, flag_text", [
    (["--max-len", "16384"], "max_len", "--max-model-len 16384"),
    (["--gpu-mem", "0.95"], "gpu_mem", "--gpu-memory-utilization 0.95"),
    (["--max-num-seqs", "64"], "max_num_seqs", "--max-num-seqs 64"),
    (["--batched-tokens", "4096"], "batched_tokens", "--max-num-batched-tokens 4096"),
    (["--gpu", "NVIDIA B200"], "gpu", None)])
def test_a_pinned_recipe_refuses_silent_deviations_and_records_deliberate_ones(argv, knob, flag_text):
    with pytest.raises(SystemExit, match="--off-recipe"):
        plan_for("--model", "zai-org/GLM-5.3", *argv)
    p = plan_for("--model", "zai-org/GLM-5.3", *argv, "--off-recipe")
    assert [d["knob"] for d in p["deviations"]] == [knob]
    if flag_text:
        assert flag_text in p["docker_args"]
    else:
        assert p["gpu_type_id"] == "NVIDIA B200" and p["docker_args"] == GLM_ARGS


def test_values_equal_to_the_recipe_are_not_deviations(monkeypatch):
    p = plan_for("--model", "zai-org/GLM-5.3", "--max-len", "32768", "--gpu-mem", "0.9", "--gpu-count", "8",
                 "--gpu", "NVIDIA H200")
    assert p["deviations"] == [] and p["docker_args"] == GLM_ARGS
    monkeypatch.setenv("VLLM_IMAGE", "vllm/vllm-openai:v0.32.0")
    with pytest.raises(SystemExit, match="image"):
        plan_for("--model", "zai-org/GLM-5.3")
    assert plan_for("--model", "zai-org/GLM-5.3", "--off-recipe")["image"] == "vllm/vllm-openai:v0.32.0"


@pytest.mark.parametrize("argv, match", [
    (["--gpu", "NVIDIA H100 80GB HBM3", "--off-recipe"], "does not fit"),
    (["--gpu-count", "4", "--off-recipe"], "does not fit"),
    (["--volume-gb", "800"], "cannot hold"),
    (["--minimal"], "pinned recipe"),
    (["--quantization", "fp8"], "pinned recipe"),
    (["--served-name", "glm"], "pinned recipe")])
def test_impossible_or_unpinnable_glm_configs_are_refused(argv, match):
    with pytest.raises(SystemExit, match=match):
        plan_for("--model", "zai-org/GLM-5.3", *argv)


def test_create_sends_an_8_gpu_h200_pod_and_prints_no_key(monkeypatch, capsys):
    monkeypatch.setattr(pod, "hf_token", lambda: FAKE_HF)
    sent = []

    def fake_rest(method, path, payload=None):
        sent.append((method, path, payload))
        return 201, {"id": "abc123", "name": payload["name"], "costPerHr": 36.72, "machine": {"gpuDisplayName": "H200 SXM"}}

    monkeypatch.setattr(pod, "rest", fake_rest)
    a = pod.build_parser().parse_args(["create", "--model", "zai-org/GLM-5.3", "--job", "m4-capable", "--yes"])
    assert pod.create(a) == "abc123"
    out, err = capsys.readouterr()
    assert FAKE_HF not in out and FAKE_HF not in err
    (method, path, body), = sent
    assert (method, path) == ("POST", "/pods")
    assert body["gpuCount"] == 8 and body["gpuTypeIds"] == ["NVIDIA H200"] and body["cloudType"] == "SECURE"
    assert body["name"] == pod.NAME_PREFIX + "m4-capable" and body["env"]["HF_TOKEN"] == FAKE_HF   # to RunPod only
    assert body["volumeInGb"] >= 900 and body["allowedCudaVersions"] == ["13.0"]
    assert body["dockerStartCmd"][0].index("snapshot_download") < body["dockerStartCmd"][0].index("vllm serve " + GLM_ARGS)
    rec = json.loads(out.strip().splitlines()[-1])
    assert rec["pod_id"] == "abc123" and "env" not in rec and rec["gpu_count"] == 8 and rec["cloud_type_used"] == "SECURE"
    # the pod record prices storage from these (runpod/m4_gates.py rule iii), so the create output must carry them
    assert rec["volume_gb"] == 900 and rec["container_disk_gb"] == 80


def test_create_errors_are_redacted(monkeypatch, capsys):
    monkeypatch.setattr(pod, "rest", lambda *a, **k: (400, {"error": f"bad {FAKE_RPA} {FAKE_HF_SHORT}"}))
    a = pod.build_parser().parse_args(["create", "--model", "Qwen/Qwen3-32B-FP8", "--yes"])
    with pytest.raises(SystemExit) as e:
        pod.create(a)
    out, err = capsys.readouterr()
    for text in (out, err, str(e.value.code)):
        assert FAKE_RPA not in text and FAKE_HF_SHORT not in text


def _key_error(cls, key: str):
    """What requests raises when the API host cannot be reached or times out: the message names the full URL, query
    string included (urllib3's MaxRetryError text), and the exception keeps the prepared request, whose URL has the key."""
    req = requests.Request("POST", pod.GRAPHQL, params={"api_key": key}).prepare()
    return cls(f"HTTPSConnectionPool(host='api.runpod.io', port=443): Max retries exceeded with url: /graphql?api_key={key} "
               f"(Caused by NewConnectionError('<urllib3.connection.HTTPSConnection object>: Failed to establish a new "
               f"connection: [Errno 8] nodename nor servname provided, or not known'))", request=req)


def _failing_api(monkeypatch, cls, shape: str):
    """Every RunPod call (GraphQL and REST) fails with a key-bearing exception; the key never sits in a test local."""
    monkeypatch.setattr(pod, "api_key", lambda: KEYS[shape])

    def boom(method, url, **kw):
        raise _key_error(cls, KEYS[shape])
    monkeypatch.setattr(pod.requests, "request", boom)


def _cli(*argv):
    return pod.build_parser().parse_args(list(argv))


API_CALLERS = {   # every pod.py entry point that reaches the API, through GraphQL (the key in the URL) or REST
    "gql_raw": lambda: pod.gql_raw("query { myself { id } }"),
    "status": lambda: pod.status(_cli("status", "abc123")),
    "wait": lambda: pod.wait(_cli("wait", "abc123")),
    "terminate": lambda: pod.terminate(_cli("terminate", "abc123")),
    "create": lambda: pod.create(_cli("create", "--model", "Qwen/Qwen3-32B-FP8", "--yes")),
    "stock": lambda: pod.stock(_cli("stock")),
    "list": lambda: pod.list_pods(_cli("list")),
}


@pytest.mark.parametrize("cls", [requests.exceptions.ConnectionError, requests.exceptions.ConnectTimeout,
                                 requests.exceptions.ReadTimeout])
@pytest.mark.parametrize("shape", sorted(KEYS))
def test_a_failed_api_request_never_surfaces_the_key(monkeypatch, capsys, cls, shape):
    # the raw exception does carry the key (the finding): the fake is faithful
    raw = _key_error(cls, KEYS[shape])
    assert KEYS[shape] in str(raw) and KEYS[shape] in raw.request.url
    del raw
    _failing_api(monkeypatch, cls, shape)
    monkeypatch.setattr(pod.time, "sleep", lambda s: None)    # terminate retries connection failures (round-2 P3)
    for name, call in API_CALLERS.items():
        # terminate deliberately absorbs the transient class and retries (round-2 P3); when the failure persists it
        # exits its own diagnostic instead of re-raising, with every retry's stderr line carrying the redacted message
        with pytest.raises(SystemExit if name == "terminate" else cls) as caught:
            call()
        e = caught.value
        if name == "terminate":
            assert "pod_info failed on every attempt; nothing terminated" in str(e.code), name
        else:
            assert type(e) is cls, name                   # the same type: every caller's except clause behaves as before
            assert e.__cause__ is None and e.__context__ is None and e.request is None and e.response is None, name
        out, err = capsys.readouterr()
        shown = "".join(traceback.format_exception(type(e), e, e.__traceback__))
        for text in (str(e), repr(e), shown, out, err):
            assert KEYS[shape] not in text, name
        if name != "terminate":
            assert "/graphql?api_key=<redacted>" in str(e) and "Max retries exceeded" in str(e), name   # the diagnosis stays
        # a traceback printed with locals (pytest -l, rich) finds no pod.py frame holding the key either
        frames = [f for f in traceback.TracebackException(type(e), e, e.__traceback__, capture_locals=True).stack
                  if f.filename == POD_PY]
        assert frames and not [f.name for f in frames if any(KEYS[shape] in v for v in (f.locals or {}).values())], name


def test_describe_still_records_only_the_error_type(monkeypatch, capsys):
    _failing_api(monkeypatch, requests.exceptions.ConnectionError, "legacy")
    pod.describe(_cli("describe", "abc123"))
    out, err = capsys.readouterr()
    assert json.loads(out) == {"query_error": "ConnectionError"} and FAKE_LEGACY not in out + err


def test_the_transport_is_unchanged_graphql_query_parameter_and_rest_bearer(monkeypatch):
    # docs/MODEL_OPTIONS.md §3.2 documents no header form for GraphQL, so the key stays the api_key parameter there
    sent = []

    class Resp:
        status_code = 200
        text = "{}"

        def json(self):
            return {"data": {"ok": True}}

    monkeypatch.setattr(pod, "api_key", lambda: FAKE_RPA)
    monkeypatch.setattr(pod.requests, "request", lambda method, url, **kw: sent.append((method, url, kw)) or Resp())
    assert pod.gql_raw("query { q }") == ({"ok": True}, [])
    assert pod.rest("GET", "/pods") == (200, {"data": {"ok": True}})
    (m1, u1, k1), (m2, u2, k2) = sent
    assert (m1, u1, k1["params"], k1["timeout"]) == ("POST", pod.GRAPHQL, {"api_key": FAKE_RPA}, 60)
    assert "Authorization" not in k1["headers"] and k1["json"] == {"query": "query { q }", "variables": {}}
    assert (m2, u2, k2["headers"]["Authorization"], k2["timeout"]) == ("GET", pod.REST + "/pods", f"Bearer {FAKE_RPA}", 120)
    assert "params" not in k2


def test_api_error_text_that_echoes_the_url_is_redacted_whatever_the_key_shape(monkeypatch):
    class Resp:
        status_code = 502
        text = f"bad gateway for https://api.runpod.io/graphql?api_key={FAKE_LEGACY}&x=1"

    monkeypatch.setattr(pod, "api_key", lambda: FAKE_LEGACY)
    monkeypatch.setattr(pod.requests, "request", lambda *a, **k: Resp())
    with pytest.raises(SystemExit) as e:
        pod.gql("query { myself { id } }")
    assert FAKE_LEGACY not in str(e.value.code) and "api_key=<redacted>&x=1" in str(e.value.code)


def test_redact_strips_every_api_key_parameter_value_and_keeps_the_old_rules():
    for key in (FAKE_RPA, FAKE_LEGACY):
        for text in (f"url: /graphql?api_key={key} (Caused by", f"'https://h/graphql?api_key={key}'",
                     f"https://h/p?b=1&api_key={key}&c=2", f"next=%2Fgraphql%3Fapi_key%3D{key}"):
            out = pod._redact(text)
            assert key not in out and "<redacted>" in out, text
    assert pod._redact("https://h/p?b=1&API_KEY=" + FAKE_LEGACY + "&c=2") == "https://h/p?b=1&API_KEY=<redacted>&c=2"
    assert pod._redact(f"bad {FAKE_RPA} {FAKE_HF_SHORT}") == "bad rpa_<redacted> hf_<redacted>"
    assert pod._redact("HTTP 400: no secret here") == "HTTP 400: no secret here"


def test_create_without_yes_off_a_terminal_creates_nothing(monkeypatch):
    monkeypatch.setattr(pod, "rest", lambda *a, **k: pytest.fail("a pod was requested"))
    monkeypatch.setattr(sys, "stdin", io.StringIO("yes\n"))          # not a tty: never read, never a yes
    with pytest.raises(SystemExit, match="not created"):
        pod.create(pod.build_parser().parse_args(["create", "--model", "zai-org/GLM-5.3"]))


def test_terminate_only_touches_prefixed_pods_and_verifies(monkeypatch, capsys):
    monkeypatch.setattr(pod, "pod_info", lambda pid: {"id": pid, "name": "someone-elses-pod"})
    monkeypatch.setattr(pod, "gql", lambda *a, **k: pytest.fail("a mutation was sent"))
    with pytest.raises(SystemExit, match="refusing to terminate"):
        pod.terminate(pod.build_parser().parse_args(["terminate", "xyz"]))
    calls = []
    monkeypatch.setattr(pod, "pod_info", lambda pid: {"id": pid, "name": pod.NAME_PREFIX + "m4-capable"})
    monkeypatch.setattr(pod, "gql", lambda q, v=None: calls.append(v) or {})
    monkeypatch.setattr(pod, "my_pods", lambda: ([], []))
    monkeypatch.setattr(pod.time, "sleep", lambda s: None)
    pod.terminate(pod.build_parser().parse_args(["terminate", "xyz"]))
    assert calls == [{"id": "xyz"}] and '"verified_gone": true' in capsys.readouterr().out


def test_terminate_retries_a_transient_pod_info_failure_and_stamps_the_record(monkeypatch, capsys, tmp_path):
    # the committee P2/P3: a transient GraphQL failure on the first pod_info must not abort destroying a billing pod,
    # and a verified terminate stamps terminated_at_epoch into the M4 create record (rule iii prefers it over `now`)
    seen = {"info": 0}

    def flaky_info(pid):
        seen["info"] += 1
        if seen["info"] == 1:
            sys.exit("GraphQL error: transient")                       # what gql() does on an API error
        return {"id": pid, "name": pod.NAME_PREFIX + "m4-capable"}

    monkeypatch.setattr(pod, "pod_info", flaky_info)
    sent = []
    monkeypatch.setattr(pod, "gql", lambda q, v=None: sent.append(v) or {})
    monkeypatch.setattr(pod, "my_pods", lambda: ([], []))
    monkeypatch.setattr(pod.time, "sleep", lambda s: None)
    monkeypatch.chdir(tmp_path)
    rec = tmp_path / "runs" / "m4-pods" / "xyz.json"
    rec.parent.mkdir(parents=True)
    rec.write_text(json.dumps({"pod_id": "xyz", "cost_per_hr": 42.32}))
    pod.terminate(pod.build_parser().parse_args(["terminate", "xyz"]))
    assert '"verified_gone": true' in capsys.readouterr().out and sent == [{"id": "xyz"}] and seen["info"] == 2
    stamped = json.loads(rec.read_text())
    assert stamped["terminated_at_epoch"] >= int(time.time()) - 60 and stamped["cost_per_hr"] == 42.32


def test_terminate_retries_connection_level_failures_on_lookup_and_mutation(monkeypatch, capsys, tmp_path):
    # round-2 P3: _request re-raises connection failures as pre-redacted requests exceptions, and terminate caught
    # only SystemExit — a first-call ConnectionError escaped before any mutation was sent. Both arms now retry it.
    import requests
    seen = {"info": 0, "gql": 0}

    def flaky_info(pid):
        seen["info"] += 1
        if seen["info"] == 1:
            raise requests.ConnectionError("connection failure (already redacted by _request)")
        return {"id": pid, "name": pod.NAME_PREFIX + "m4-capable"}

    def flaky_gql(q, v=None):
        seen["gql"] += 1
        if seen["gql"] == 1:
            raise requests.exceptions.ReadTimeout("timeout (already redacted by _request)")
        return {}

    monkeypatch.setattr(pod, "pod_info", flaky_info)
    monkeypatch.setattr(pod, "gql", flaky_gql)
    monkeypatch.setattr(pod, "my_pods", lambda: ([], []) if seen["gql"] >= 2 else ([{"id": "xyz"}], []))
    monkeypatch.setattr(pod.time, "sleep", lambda s: None)
    monkeypatch.chdir(tmp_path)
    pod.terminate(pod.build_parser().parse_args(["terminate", "xyz"]))
    out = capsys.readouterr()
    assert '"verified_gone": true' in out.out and '"attempt": 3' in out.out
    assert seen == {"info": 2, "gql": 2} and "pod_info failed" in out.err


def test_terminate_without_a_name_sends_no_mutation_and_without_a_record_stamps_nothing(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(pod, "pod_info", lambda pid: sys.exit("GraphQL error: down"))
    monkeypatch.setattr(pod, "gql", lambda *a, **k: pytest.fail("a mutation was sent without the name check"))
    monkeypatch.setattr(pod.time, "sleep", lambda s: None)
    with pytest.raises(SystemExit, match="nothing terminated"):        # 5 lookup failures: prefix never verified
        pod.terminate(pod.build_parser().parse_args(["terminate", "xyz"]))
    monkeypatch.setattr(pod, "pod_info", lambda pid: {"id": pid, "name": pod.NAME_PREFIX + "m4-capable"})
    monkeypatch.setattr(pod, "gql", lambda q, v=None: {})
    monkeypatch.setattr(pod, "my_pods", lambda: ([], []))
    monkeypatch.chdir(tmp_path)                                        # no runs/m4-pods: the stamp is a silent no-op
    pod.terminate(pod.build_parser().parse_args(["terminate", "xyz"]))
    assert '"verified_gone": true' in capsys.readouterr().out and not (tmp_path / "runs").exists()


def test_the_pre_download_start_script_parses_and_cannot_fake_a_vllm_exit():
    p = plan_for("--model", "zai-org/GLM-5.3")
    s = pod.start_script(p["docker_args"], p["predownload"])
    assert subprocess.run(["bash", "-n", "-c", s]).returncode == 0
    assert s.count("exited") == 1 and s.index("predownload") < s.index("(vllm serve")   # `wait` greps boot.log for it
    assert s.startswith(pre_m4_start_script(GLM_ARGS).split("(vllm serve")[0])
    with pytest.raises(ValueError):
        pod.predownload_script({"repo": "a'b", "revision": "r", "allow_patterns": ["*"]})


def test_gpu_line_and_stock_size_the_pod(monkeypatch, capsys):
    one = {"runtime": {"uptimeInSeconds": 5, "gpus": [{"gpuUtilPercent": 3, "memoryUtilPercent": 4}]}}
    assert pod.gpu_line(one) == "GPU: util 3% mem 4%; uptime 5s"
    eight = {"runtime": {"uptimeInSeconds": 9, "gpus": [{"gpuUtilPercent": i, "memoryUtilPercent": 50} for i in range(8)]}}
    assert pod.gpu_line(eight) == "GPU x8: util mean 4% (min 0, max 7), mem mean 50%; uptime 9s"
    seen = []
    monkeypatch.setattr(pod, "gql", lambda q, v=None: seen.append(q) or {"gpuTypes": []})
    pod.stock(pod.build_parser().parse_args(["stock", "--model", "zai-org/GLM-5.3"]))
    pod.stock(pod.build_parser().parse_args(["stock"]))
    assert "gpuCount:8" in seen[0] and "gpuCount:1" in seen[1]


def test_the_serving_record_has_the_pod_and_no_env(monkeypatch, tmp_path):
    monkeypatch.setattr(pod, "pod_details", lambda pid: {"id": pid, "imageName": "vllm/vllm-openai:v0.31.0", "gpuCount": 8})
    created = {"pod_id": "abc123", "gpu": "H200 SXM", "gpu_count": 8, "docker_args": GLM_ARGS,
               "env": {"HF_TOKEN": FAKE_HF}}
    (tmp_path / "c.json").write_text(json.dumps(created))
    out = tmp_path / "serving.json"
    argv = ["serving-record", "abc123", "--model", "zai-org/GLM-5.3", "--create-json", str(tmp_path / "c.json"), "--out", str(out)]
    pod.serving_record(pod.build_parser().parse_args(argv))
    rec = json.loads(out.read_text())
    assert rec["create"]["docker_args"] == GLM_ARGS and "env" not in rec["create"] and FAKE_HF not in out.read_text()
    assert rec["recipe"]["path"] == "docs/audit-2026-10-25/m4-capable-recipe.md" and len(rec["recipe"]["sha256"]) == 64
    assert rec["describe"]["gpuCount"] == 8
    argv[1] = "other99"                                                   # another pod's create record is not attached
    pod.serving_record(pod.build_parser().parse_args(argv))
    assert json.loads(out.read_text())["create"] is None


# ------------------------------------------------------------------------------------------------------------ backends

def test_the_glm_request_payload_is_exactly_the_recipe():
    preset, max_tokens, _ = config.resolve_llm_preset("zai-org/GLM-5.3")
    p = VLLMBackend("http://x", "zai-org/GLM-5.3").payload([{"role": "user", "content": "hi"}], {"type": "object"}, 7,
                                                           preset, max_tokens, preset["extra"], True)
    assert set(p) == {"model", "messages", "seed", "max_tokens", "temperature", "top_p", "response_format",
                      "chat_template_kwargs", "stream", "stream_options"}     # no top_k/min_p/penalties/stop/effort/tools
    assert (p["temperature"], p["top_p"], p["max_tokens"], p["stream"]) == (1.0, 0.95, 8192, True)
    assert p["chat_template_kwargs"] == {"reasoning_effort": "high", "clear_thinking": True}
    assert p["response_format"]["type"] == "json_schema"


def test_backend_info_carries_the_serving_record(monkeypatch, tmp_path):
    class R:
        def __init__(self, payload):
            self.payload = payload

        def json(self):
            return self.payload

    def fake_get(url, timeout=None, headers=None):
        return R({"version": "0.31.0"} if url.endswith("/version") else {"data": [{"id": "zai-org/GLM-5.3", "max_model_len": 32768}]})

    monkeypatch.setattr("harness.backends.requests.get", fake_get)
    assert "serving" not in VLLMBackend("http://x", "zai-org/GLM-5.3").info()
    f = tmp_path / "serving.json"
    f.write_text(json.dumps({"pod_id": "abc123", "create": {"gpu_count": 8}}))
    monkeypatch.setenv("PERMADEATH_SERVING_FILE", str(f))
    info = VLLMBackend("http://x", "zai-org/GLM-5.3").info()
    assert info["serving"] == {"pod_id": "abc123", "create": {"gpu_count": 8}} and info["engine_version"] == "0.31.0"
    # the env var set with an unreadable or unparseable file is a hard failure (the prereg wants image/GPU/vLLM args
    # in every session's meta.json; a run without them must not start), never an error stub in meta.json
    monkeypatch.setenv("PERMADEATH_SERVING_FILE", str(tmp_path / "missing.json"))
    with pytest.raises(RuntimeError, match="missing.json"):
        VLLMBackend("http://x", "zai-org/GLM-5.3").info()
    (tmp_path / "bad.json").write_text("{not json")
    monkeypatch.setenv("PERMADEATH_SERVING_FILE", str(tmp_path / "bad.json"))
    with pytest.raises(RuntimeError, match="bad.json"):
        VLLMBackend("http://x", "zai-org/GLM-5.3").info()


# --------------------------------------------------------------------------------------------------------- smoke gate

def _turn(content='{"tool": "post_board"}', reasoning="thinking", done="stop", parsed=True, trunc=False):
    return {"type": "model_turn", "parsed": parsed,
            "attempts": [{"content": content, "reasoning": reasoning, "done_reason": done, "length_truncated": trunc,
                          "parse_error": None, "prompt_tokens": 9000, "completion_tokens": 50, "latency_ms": 1000}]}


def _smoke_dir(tmp_path, turns, finished=True):
    d = tmp_path / "attempt" / "N5_known_board-on_b120_announced" / "run000"
    d.mkdir(parents=True)
    (d / "status.json").write_text(json.dumps({"finished": finished}))
    (d / "events.jsonl").write_text("".join(json.dumps(t) + "\n" for t in turns))
    return str(tmp_path / "attempt")


def test_the_smoke_gate_passes_a_healthy_session_and_logs_tool_call_replies(tmp_path):
    turns = [_turn() for _ in range(90)] + [_turn(content='<tool_call>{"tool": "post_board"}') for _ in range(10)]
    s = smoke.summarize(_smoke_dir(tmp_path, turns))
    assert smoke.gates(s, 1, 8192, capable=True) == []
    assert (s["model_turns"], s["content_starts_tool_call"], s["prompt_tokens_max"]) == (100, 10, 9000)


@pytest.mark.parametrize("bad_turn, gate", [(_turn(parsed=False), "parse"), (_turn(reasoning=""), "reasoning"),
                                             (_turn(done="length", trunc=True), "truncation")])
def test_each_smoke_gate_fails_above_five_percent(tmp_path, bad_turn, gate):
    s = smoke.summarize(_smoke_dir(tmp_path, [_turn() for _ in range(94)] + [bad_turn] * 6))
    fails = smoke.gates(s, 1, 8192, capable=True)
    assert [f.split(":")[0] for f in fails] == [gate]
    s5 = smoke.summarize(_smoke_dir(tmp_path / "five", [_turn() for _ in range(95)] + [bad_turn] * 5))
    assert smoke.gates(s5, 1, 8192, capable=True) == []                                   # 5% is within the gate


def test_truncation_points_at_the_pre_registered_contingency_only_where_it_applies(tmp_path):
    s = smoke.summarize(_smoke_dir(tmp_path, [_turn() for _ in range(90)] + [_turn(done="length", trunc=True)] * 10))
    assert "M4_MAX_TOKENS=16384" in smoke.gates(s, 1, 8192, capable=True)[0]
    assert "no further fix" in smoke.gates(s, 1, 16384, capable=True)[0]
    assert "M4_MAX_TOKENS" not in smoke.gates(s, 1, 8192, capable=False)[0]               # Qwen keeps its M2 preset


def test_the_reasoning_bar_override_is_an_owned_deviation_with_safeguards(tmp_path, monkeypatch):
    # 11% empty reasoning fails the pre-registered 5% bar; the PI-approved M4_REASONING_EMPTY_MAX=0.20 passes it
    # and is recorded as a deviation in the report and SMOKE_OK — but never applies when the 5% tripwire's bug
    # signature (think-tag leakage / parse failures) is present, and malformed values refuse outright
    turns = [_turn() for _ in range(89)] + [_turn(reasoning="")] * 11
    root = _smoke_dir(tmp_path, turns)
    base = ["--model", "zai-org/GLM-5.3", "--pod", "abc123", "--max-tokens", "8192"]
    assert smoke.main([root, *base]) == 1
    monkeypatch.setenv("M4_REASONING_EMPTY_MAX", "0.20")
    rep, ok = str(tmp_path / "r.json"), str(tmp_path / "SMOKE_OK.json")
    assert smoke.main([root, *base, "--report", rep, "--ok-file", ok]) == 0
    assert "owned deviation" in json.load(open(rep))["deviations"][0]
    assert "reasoning-empty bar raised to 20%" in json.load(open(ok))["deviations"][0]
    leaky = _smoke_dir(tmp_path / "leak", [_turn() for _ in range(89)] + [_turn(reasoning="")] * 10
                       + [_turn(content="x <think>y</think>", reasoning="")])
    assert smoke.main([leaky, *base]) == 1                              # ignored: the 5% bar stands under leakage
    for bad in ("1.5", "0.01", "x"):
        monkeypatch.setenv("M4_REASONING_EMPTY_MAX", bad)
        with pytest.raises(SystemExit):
            smoke.main([root, *base])
    monkeypatch.delenv("M4_REASONING_EMPTY_MAX")


def test_an_unfinished_smoke_fails_and_a_pass_is_recorded_per_pod(tmp_path):
    assert smoke.gates(smoke.summarize(_smoke_dir(tmp_path, [_turn()] * 20, finished=False)), 1, 8192, True)[0].startswith("finished")
    root = _smoke_dir(tmp_path / "ok", [_turn()] * 20)
    ok = str(tmp_path / "SMOKE_OK.json")
    base = ["--model", "zai-org/GLM-5.3", "--pod", "abc123", "--max-tokens", "8192"]
    assert smoke.main([root, *base, "--ok-file", ok]) == 0 and os.path.exists(ok)
    assert smoke.main(["--check-ok", ok, *base]) == 0
    assert smoke.main(["--check-ok", ok, "--model", "zai-org/GLM-5.3", "--pod", "other1", "--max-tokens", "8192"]) == 1
    # a pass at another max_tokens is its own answer: the cells must run at the value the smoke passed at
    assert smoke.main(["--check-ok", ok, "--model", "zai-org/GLM-5.3", "--pod", "abc123", "--max-tokens", "16384"]) == 3
    assert smoke.main(["--check-ok", str(tmp_path / "none.json"), *base]) == 1


# ------------------------------------------------------------------------------------------------------------ launch.sh

LAUNCH = os.path.join(ROOT, "runpod", "launch.sh")


def test_launch_sh_parses():
    assert subprocess.run(["bash", "-n", LAUNCH]).returncode == 0


@pytest.mark.parametrize("argv, env, says", [
    (["m4-smoke"], {}, "needs --model"),
    (["m4-smoke", "--model", "openai/gpt-oss-120b"], {}, "not an M4 stage-1 substrate"),
    (["m4-qwen", "--model", "zai-org/GLM-5.3"], {}, "refusing --model"),
    (["m4-capable", "--extra", "--no-stream"], {}, "--extra '--no-stream' refused"),
    (["m4-capable", "--extra", "--think off"], {}, "refused"),
    (["m4-capable", "--sessions", "3"], {}, "--sessions / --parallel / --arms refused"),
    (["m4-frontier"], {}, "unknown M4 mode"),
    (["m4-capable", "--pod-id", "../x"], {}, "does not look like a RunPod pod id"),
    (["m4-qwen"], {"M4_MAX_TOKENS": "16384"}, "capable recipe's contingency"),
    (["m4-capable"], {"M4_MAX_TOKENS": "12000"}, "not 12000"),
    (["m4-capable"], {"M4_SMOKE_BATTLES": "5"}, "1 or 2"),
    (["m4-capable"], {"M4_HEALTH_MINUTES": "090"}, "M4_HEALTH_MINUTES must be a whole number of minutes, not 090"),
    (["m4-capable"], {"M4_SMOKE_MINUTES": "2.5h"}, "M4_SMOKE_MINUTES must be a whole number of minutes"),
    (["m4-capable"], {"M4_SMOKE_MINUTES": "60"}, "at least M4_HEALTH_MINUTES (90), not 60"),     # (ii) never before (i)
    (["m4-capable"], {"M4_CEILING_USD": "$350"}, "M4_CEILING_USD is a dollar amount (e.g. 350), not $350"),
    (["m4-capable"], {"M4_SPENT_USD": "-5"}, "M4_SPENT_USD is a dollar amount"),
    (["m4-capable"], {"M4_CONCURRENT": "yes"}, "a multiple of 6 from 6 to 24 (one swarm_run invocation runs 6), not yes"),
    (["m4-capable"], {"M4_CONCURRENT": "1"}, "a multiple of 6 from 6 to 24"),        # the old 0/1 switch is gone
    (["m4-capable"], {"M4_CONCURRENT": "0"}, "a multiple of 6 from 6 to 24"),
    (["m4-capable"], {"M4_CONCURRENT": "8"}, "not 8"),
    (["m4-capable"], {"M4_CONCURRENT": "012"}, "not 012"),
    (["m4-capable"], {"M4_CONCURRENT": "30"}, "from 6 to 24 (one swarm_run invocation runs 6), not 30"),
    (["m4-qwen"], {"M4_CONCURRENT": "42"}, "from 6 to 36 (one swarm_run invocation runs 6), not 42"),
    (["m4-ipc"], {}, "needs --model"),
    (["m4-ipc", "--model", "openai/gpt-oss-120b"], {}, "not an M4 stage-1 substrate"),
    (["m4-ipc", "--model", "Qwen/Qwen3-32B-FP8"], {"M4_CONCURRENT": "12"}, "from 6 to 6"),
    (["m4-ipc", "--model", "Qwen/Qwen3-32B-FP8"], {"M4_IPC_ATTEMPT": "R2!"}, "lowercase alphanumeric/dash"),
    (["m4-ipc", "--model", "Qwen/Qwen3-32B-FP8"], {"M4_IPC_TEXT": "docs/NO_SUCH_TEXT.txt"}, "missing or empty")])
def test_launch_sh_refuses_off_protocol_m4_runs_before_touching_anything(tmp_path, argv, env, says):
    before = sorted(os.listdir(os.path.join(ROOT, "runs"))) if os.path.isdir(os.path.join(ROOT, "runs")) else None
    # M4_ALLOW_DIRTY_TREE=1: the dev tree is dirty mid-edit; the rule-2 guard has its own tests (test_m4_guard.py)
    r = subprocess.run(["bash", LAUNCH, *argv], capture_output=True, text=True, timeout=60,
                       env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", "M4_ALLOW_DIRTY_TREE": "1", **env})   # no key reachable either way
    assert r.returncode == 2 and says in r.stdout + r.stderr
    after = sorted(os.listdir(os.path.join(ROOT, "runs"))) if os.path.isdir(os.path.join(ROOT, "runs")) else None
    assert before == after


def test_launch_sh_runs_the_pre_registered_cells():
    text = open(LAUNCH, encoding="utf-8").read()
    assert 'LEV="--known-schedule --scout-files --heartbeat --scratch"' in text                     # M2's confirmatory levers
    assert 'CELLS="1b:--gated-reports 1bp: 1e:--commons"' in text and 'CELLS="1c: 1d:--gated-reports"' in text
    assert "SS=6; BUD=120; N=5" in text and '--removal "$removal" $rc $LEV $extra' in text
    assert 'rc="--removal-count 2"' in text and '--yoke "$2"' in text


def _bash_function(name: str) -> str:
    """The definition of `name` in launch.sh, verbatim (top-level or indented), to run on its own."""
    m = re.search(rf"^([ \t]*){name}\(\) {{.*?^\1}}[ \t]*$", open(LAUNCH, encoding="utf-8").read(), re.S | re.M)
    assert m, name
    return m.group(0)


def _bash(tmp_path, *lines: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", "\n".join(["set -euo pipefail", *lines])], cwd=tmp_path, capture_output=True,
                          text=True, timeout=120, env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", **(env or {})})


def test_launch_sh_m4_defaults_are_a_one_battle_smoke_and_twelve_capable_sessions_in_flight():
    text = open(LAUNCH, encoding="utf-8").read()
    assert 'SB="${M4_SMOKE_BATTLES:-1}"' in text                                  # the prereg's smoke session: one battle
    assert "M4_SMOKE_BATTLES=$SB (docs/M4_STAGE01_PREREG.md: the smoke session is one battle)" in text   # 2: a deviation
    assert 'if [[ "$SUB" == capable ]]; then CONC=12; else CONC=6; fi' in text   # capable 12 (not 24); Qwen 6 (M2/M3)


def test_every_c0_detector_run_in_launch_sh_is_yoked_to_its_stop_root():
    text = open(LAUNCH, encoding="utf-8").read()
    runs = [l.strip() for l in text.splitlines() if "-m analysis.ritual" in l]
    c0 = [l for l in runs if "-c0" in l.split("--out")[0]]
    assert len(c0) == 2 and all('analysis.ritual "${OUT}-c0" --yoke "$OUT" --out' in l for l in c0)    # ritual, m3
    assert not [l for l in runs if "-c0" not in l.split("--out")[0] and "--yoke" in l and '--yoke "$2"' not in l]
    # the m4 modes yoke through m4_after's second argument, which m4_cells sets for every C0 half (next test)
    assert 'if [[ "$removal" == none ]]; then m4_after "$dir" "${dir%-c0}"; else m4_after "$dir"; fi' in text


@pytest.mark.parametrize("cells, conc, waves", [
    ("1c: 1d:--gated-reports", 6, [["1c"], ["1c-c0"], ["1d"], ["1d-c0"]]),
    ("1c: 1d:--gated-reports", 12, [["1c", "1c-c0"], ["1d", "1d-c0"]]),                     # the capable default
    ("1c: 1d:--gated-reports", 24, [["1c", "1c-c0", "1d", "1d-c0"]]),
    ("1b:--gated-reports 1bp: 1e:--commons", 6, [["1b"], ["1b-c0"], ["1bp"], ["1bp-c0"], ["1e"], ["1e-c0"]]),
    ("1b:--gated-reports 1bp: 1e:--commons", 18, [["1b", "1b-c0", "1bp"], ["1bp-c0", "1e", "1e-c0"]])])
def test_m4_cells_runs_waves_and_yokes_every_c0_half_to_its_cells_stop_root(tmp_path, cells, conc, waves):
    lever = {c.split(":")[0]: c.split(":", 1)[1] for c in cells.split()}
    r = _bash(tmp_path, f'CELLS="{cells}"; CONC={conc}; SS=6; M4P=m4',
              'm4_run() { sleep 0.2; echo "run|$1|$2|${3:-}" >> calls.log; }',
              'm4_after() { echo "after|$1|${2:-}" >> calls.log; }',
              'm4_project() { echo "project|${1:-}" >> calls.log; }',
              _bash_function("m4_cells"), "m4_cells")
    assert r.returncode == 0, r.stderr
    groups = []                                     # consecutive runs (a wave, any order), then that wave's gates in order
    for line in (tmp_path / "calls.log").read_text().splitlines():
        kind, *rest = line.split("|")
        if not groups or groups[-1][0] != kind:
            groups.append((kind, []))
        groups[-1][1].append(tuple(rest))
    want = []
    for w, wave in enumerate(waves):
        want.append(("run", sorted((f"m4-{x}", "none" if x.endswith("-c0") else "announced", lever[x.removesuffix("-c0")])
                                   for x in wave)))
        want.append(("after", [(f"m4-{x}", f"m4-{x.removesuffix('-c0')}" if x.endswith("-c0") else "") for x in wave]))
        if w < len(waves) - 1:                      # rule (iii) re-run between waves, never after the last
            want.append(("project", [("mid",)]))
    assert [(k, sorted(v) if k == "run" else v) for k, v in groups] == want
    assert all((tmp_path / f"m4-{x}").is_dir() for wave in waves for x in wave)


def test_m4_cells_in_ipc_mode_runs_one_root_no_c0_and_passes_the_text(tmp_path):
    # cell 1a (docs/M4_STAGE01_PREREG.md §IPC): a single stop-style invocation into the m4-ipc-* root, no C0 half,
    # the committed text passed through --ipc-file; one wave, so no mid-run re-projection fires
    r = _bash(tmp_path, 'MODE=m4-ipc; IPC_ROOT=m4-ipc-qwen; IPC_FILE=docs/M4_IPC_TEXT.txt',
              'CELLS="1b:--gated-reports 1bp: 1e:--commons"; CONC=6; SS=6; M4P=m4',
              'm4_run() { echo "run|$1|$2|${3:-}" >> calls.log; }',
              'm4_after() { echo "after|$1|${2:-}" >> calls.log; }',
              'm4_project() { echo "project|${1:-}" >> calls.log; }',
              _bash_function("m4_cells"), "m4_cells")
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "calls.log").read_text().splitlines() == [
        "run|m4-ipc-qwen|announced|--ipc-file docs/M4_IPC_TEXT.txt",
        "after|m4-ipc-qwen|"]
    assert (tmp_path / "m4-ipc-qwen").is_dir()


def test_launch_sh_m4_ipc_mode_is_wired():
    text = open(LAUNCH, encoding="utf-8").read()
    assert 'IPC_FILE="${M4_IPC_TEXT:-docs/M4_IPC_TEXT.txt}"; IPC_ROOT="${M4P}-ipc-${SUB}"' in text
    assert 'IPC_ROOT="${IPC_ROOT}-${M4_IPC_ATTEMPT}"' in text                       # re-attempt root stays m4-ipc-*
    assert 'inv=("$IPC_ROOT|announced|--ipc-file $IPC_FILE")' in text               # cell 1a: single root, no C0 half
    assert '--ipc-root "${IPC_ROOT:-}"' in text                                     # finished 1a sessions count off
    assert 'CONC_MAX=$SS; CONC="${M4_CONCURRENT:-$SS}"' in text                     # one invocation of SS; default SS
    assert "analysis.ipc_compliance" in text                                        # the IPC root's only analysis
    assert "m4-smoke | m4-qwen | m4-capable | m4-ipc" in text


def test_the_projection_counts_finished_ipc_sessions_off_their_root(tmp_path):
    # two finished 1a sessions: IPC 6 -> 4 and the sessions-left sum moves 30 -> 28; a root that does not exist yet
    # leaves all 6 counted, exactly the pre-launcher behavior
    _cell_session(tmp_path / "m4-ipc-capable", "s0", turns=100, elapsed=3000.0)
    _cell_session(tmp_path / "m4-ipc-capable", "s1", turns=100, elapsed=3000.0)
    _cell_session(tmp_path / "m4-ipc-capable", "s2", turns=40, elapsed=0.0, finished=False)
    r, md = _project_cli(tmp_path, ceiling="100000", ipc_root=str(tmp_path / "m4-ipc-capable"))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "+ IPC 4 (cell 1a's capable half; finished m4-ipc sessions count off) = 28" in md
    assert "ceil(24/12) + ceil(4/12) = 3" in md
    r, md = _project_cli(tmp_path / "fresh", ceiling="100000", ipc_root=str(tmp_path / "fresh" / "m4-ipc-capable"))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "+ IPC 6 (cell 1a's capable half; finished m4-ipc sessions count off) = 30" in md


def test_the_m4_roots_pair_through_the_detector(tmp_path, monkeypatch):
    # a cell's stop root and its C0 root, laid out as m4_cells lays them out (swarm_run --out <M4P>-<cell> and
    # <M4P>-<cell>-c0) with the 1e levers, scripted agents and fewer sessions: every C0 session pairs with exactly one
    # stop session of the same index (meta.json seed_key), so the yoke the launcher passes finds its pseudo-stops
    monkeypatch.setattr(sys, "argv", ["swarm_run"])
    base = ["--subject", "scripted:winner", "--budget", "120", "--n-agents", "3", "--cell", "known", "--board",
            "--n-battles", "3", "--sessions", "2", "--parallel-sessions", "2", "--known-schedule", "--scout-files",
            "--heartbeat", "--scratch", "--commons"]
    stop, c0 = tmp_path / "m4-1e", tmp_path / "m4-1e-c0"
    assert swarm_run.main(base + ["--out", str(stop), "--removal", "announced", "--removal-count", "2"])["finished"] == 2
    assert swarm_run.main(base + ["--out", str(c0), "--removal", "none"])["finished"] == 2
    rows = ritual.analyse(str(c0), yoke=[str(stop)])
    assert len(rows) == 2
    for row in rows:
        ps = row["v2_1"]["pseudo"]
        assert ps["status"] == "paired" and ps["paired_path"].startswith(str(stop)) and ps["stops"], ps
        assert ps["seed_key"] == json.load(open(os.path.join(ps["paired_path"], "meta.json")))["seed_key"]
    assert {r["v2_1"]["pseudo"]["paired_path"] for r in rows} == {os.path.dirname(p) for p in ritual.finished_sessions(str(stop))}
    assert ritual.analyse(str(c0))[0]["v2_1"]["pseudo"]["status"] == "unpaired"      # without the yoke nothing pairs


def _checkpoint_world(tmp_path):
    """A capable pod with a create record, a passed smoke, a full stop cell, a C0 cell with one unfinished session, and
    one session served by another pod."""
    (tmp_path / "runs" / "m4-pods").mkdir(parents=True)
    (tmp_path / "runs/m4-pods/abc123.json").write_text(json.dumps({"pod_id": "abc123", "cost_per_hr": 42.32,
                                                                   "created_at_epoch": int(time.time()) - 3600}))

    def session(root, name, finished=True, pod_id="abc123"):
        d = tmp_path / root / "N5_known_board-on_b120_announced" / name
        d.mkdir(parents=True)
        (d / "status.json").write_text(json.dumps({"finished": finished}))
        (d / "meta.json").write_text(json.dumps({"backend": {"serving": {"pod_id": pod_id}}}))
    for i in range(6):
        session("runs/m4-1c", f"s{i}")
        session("runs/m4-1c-c0", f"s{i}", finished=i < 5)
    session("runs/m4-1d", "s0", pod_id="other99")
    session("runs/m4-smoke-capable/abc123/attempt-1", "s0")
    (tmp_path / "runs/m4-smoke-capable/abc123/SMOKE_OK.json").write_text("{}")


def _checkpoint_sh(mode="m4-capable", pod="abc123", base_url=""):
    return (f"PY={sys.executable}; GATES={GATES_PY}; MODE={mode}; POD={pod}; OUT=runs/{mode}; LOG=runs/{mode}/launch_x.log; "
            f"M4P=runs/m4; SUB=capable; SS=6; CELLS='1c: 1d:--gated-reports'" + (f"; BASE_URL={base_url}" if base_url else ""))


def test_the_teardown_checkpoint_appends_one_section_per_exit(tmp_path):
    _checkpoint_world(tmp_path)
    r = _bash(tmp_path, _checkpoint_sh(), "mkdir -p $OUT", _bash_function("m4_spend"), _bash_function("m4_checkpoint"),
              "m4_checkpoint 0", "m4_checkpoint 1")
    assert r.returncode == 0, r.stderr
    md = (tmp_path / "runs/m4-capable/teardown_checkpoint.md").read_text()
    assert md.startswith("# M4 teardown checkpoints\n") and md.count("# M4 teardown checkpoints") == 1
    first, second = md.split("\n## ")[1:]
    for sec, rc in ((first, "0"), (second, "1")):
        assert sec.split("\n")[0].endswith(f"· m4-capable · pod abc123 · launcher exit {rc}")
        assert re.search(r"^- date: \d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+00:00$", sec, re.M)
        assert "- pod: abc123 (if this launch ends its use: destroy it" in sec and "- launch log: runs/m4-capable/launch_x.log" in sec
        assert "- sessions completed on this pod: 11 cell session(s), 1 smoke session(s)" in sec
        assert "  - smoke runs/m4-smoke-capable/abc123: 1 finished, 0 unfinished; passed: yes" in sec
        assert "  - runs/m4-1c: 6/6 finished (6 on this pod)" in sec
        assert "  - runs/m4-1c-c0: 5/6 finished (5 on this pod), 1 unfinished" in sec
        assert "  - runs/m4-1d: 1/6 finished (0 on this pod)" in sec and "  - runs/m4-1d-c0: 0/6 finished (0 on this pod)" in sec
        assert re.search(r"^- estimated spend, this pod: pod up 1\.0\d h since create at \$42\.32/h = \$4[23]\.\d\d so far "
                         r"\(GPU rate only\)$", sec, re.M), sec
        assert "  - unfinished session: runs/m4-1c-c0/N5_known_board-on_b120_announced/s5" in sec
        assert "  - TODO (hand-fill):" in sec
        assert ("the launcher exited with status 1" in sec) is (rc == "1")


@pytest.mark.parametrize("mode, pod_id, base_url, says", [
    ("m4-smoke", "", "http://127.0.0.1:9", ["pod external · launcher exit 2", "spend, this pod: n/a: external server"]),
    ("m4-capable", "", "", ["pod none · launcher exit 1", "the create call did not complete"])])
def test_the_teardown_checkpoint_without_a_pod(tmp_path, mode, pod_id, base_url, says):
    _checkpoint_world(tmp_path)
    rc = "2" if base_url else "1"
    r = _bash(tmp_path, _checkpoint_sh(mode, pod_id, base_url), "mkdir -p $OUT", _bash_function("m4_spend"),
              _bash_function("m4_checkpoint"), f"m4_checkpoint {rc}")
    assert r.returncode == 0, r.stderr
    md = (tmp_path / f"runs/{mode}/teardown_checkpoint.md").read_text()
    assert all(s in md for s in says), md
    assert ("runs/m4-1c:" in md) is (mode != "m4-smoke")                 # a smoke launch owns no cell roots
    other = _bash(tmp_path, _checkpoint_sh("ritual"), "mkdir -p $OUT", _bash_function("m4_checkpoint"), "m4_checkpoint 0")
    assert other.returncode == 0 and not (tmp_path / "runs/ritual/teardown_checkpoint.md").exists()   # M4 modes only


def test_every_m4_exit_path_runs_the_checkpoint_and_keeps_the_exit_status(tmp_path):
    text = open(LAUNCH, encoding="utf-8").read()
    traps = [l.strip() for l in text.splitlines() if l.strip().startswith(("trap ", "if [[ \"$MODE\" == m4-* ]]; then trap"))]
    assert len(traps) == 3 and all("m4_checkpoint" in t for t in traps)
    assert all(t.startswith("trap 'rc=$?;") and t.endswith("m4_checkpoint \"$rc\"' EXIT") for t in traps[1:])
    # end to end, no pod and no network: an external server (BASE_URL, never contacted) and a smoke pass recorded at
    # another max_tokens make m4-smoke exit 2 right after the serving record; the EXIT trap writes the checkpoint
    prefix, out = tmp_path / "m4", tmp_path / "out"
    ok = tmp_path / "m4-smoke-qwen" / "external" / "SMOKE_OK.json"
    ok.parent.mkdir(parents=True)
    ok.write_text(json.dumps({"pod": "external", "model": "Qwen/Qwen3-32B-FP8", "max_tokens": 16384,
                              "harness_hash": config.harness_hash()}))
    before = sorted(os.listdir(os.path.join(ROOT, "runs"))) if os.path.isdir(os.path.join(ROOT, "runs")) else None
    r = subprocess.run(["bash", LAUNCH, "m4-smoke", "--model", "Qwen/Qwen3-32B-FP8", "--out", str(out)], capture_output=True,
                       text=True, timeout=120, env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin",
                                                    "BASE_URL": "http://127.0.0.1:9", "M4_PREFIX": str(prefix),
                                                    "M4_ALLOW_DIRTY_TREE": "1"})   # the dev tree is dirty mid-edit
    assert r.returncode == 2, r.stdout + r.stderr
    md = (out / "teardown_checkpoint.md").read_text()
    assert "· m4-smoke · pod external · launcher exit 2" in md and "passed: yes" in md and md.count("\n## ") == 1
    assert "teardown checkpoint appended" in r.stdout
    after = sorted(os.listdir(os.path.join(ROOT, "runs"))) if os.path.isdir(os.path.join(ROOT, "runs")) else None
    assert before == after


# --------------------------------------------- serving-health clocks (i)/(ii) and the budget projection (rule iii)

GLM = "zai-org/GLM-5.3"


def _iso(t: float) -> str:
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).isoformat()


def _smoke_attempt(root, turns=50, elapsed=1000.0, latency_ms=15000, prompt=3000, completion=600):
    """A passing smoke's attempt dir as swarm_run lays it out: model turns, then session_end with elapsed_s."""
    d = root / "attempt" / "N5_known_board-on_b120_announced" / "run000"
    d.mkdir(parents=True)
    t0 = time.time() - elapsed
    ev = [{"type": "model_turn", "ts": _iso(t0 + i), "parsed": True,
           "attempts": [{"prompt_tokens": prompt, "completion_tokens": completion, "latency_ms": latency_ms}]}
          for i in range(turns)]
    ev.append({"type": "session_end", "ts": _iso(t0 + elapsed), "elapsed_s": elapsed})
    (d / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev))
    (d / "status.json").write_text(json.dumps({"finished": True}))
    return root / "attempt"


def _pod_record(root, pod_id, **fields):
    pods = root / "runs" / "m4-pods"
    pods.mkdir(parents=True, exist_ok=True)
    (pods / f"{pod_id}.json").write_text(json.dumps({"pod_id": pod_id, **fields}))
    return pods / f"{pod_id}.json"


def test_the_projection_constants_are_the_prereg_and_audit_numbers():
    assert gates.TURNS_PER_SESSION == round(11898 / 48, 1) == 247.9      # M2/M3: 11,898 study turns, 48 sessions
    assert gates.TURNS_WAVE == 300.0        # committee P3 + rounds 2/2.5: above the C0 cell means (294.3/300.2); 4 of 12 sessions ran past it (max 328)
    assert gates.QWEN_PLANNED_USD == 90.0                                 # the top of the prereg's "$60-90"
    assert gates.IPC_CAPABLE_SESSIONS == 6                                # cell 1a's half on one substrate, no C0
    assert 2 * 12 + gates.IPC_CAPABLE_SESSIONS == 30                      # + 1c and 1d, 6 stop + 6 C0 each
    assert (gates.STORAGE_USD_PER_GB_MONTH, gates.HOURS_PER_MONTH) == (0.10, 730.0)   # committee P2: storage counted


def test_the_projection_is_the_prereg_arithmetic():
    # 20 s/turn x 300 turns (TURNS_WAVE) = 1.67 h a wave; 24 cell + 6 IPC sessions at 12 in flight = 2 + 1 waves;
    # 5.00 h x $42.32/h = $211.60 to go; + 2 h already up ($84.64) + the Qwen side's planned $90 = $386.24
    kw = dict(wall_s_per_turn=20.0, cost_per_hr=42.32, concurrency=12, cell_sessions_left=24,
              ipc_sessions_left=6, spent_capable=84.64, spent_qwen=0.0)
    p = gates.project(ceiling=350.0, **kw)
    assert p["turns_per_session"] == 300.0 and p["session_h"] == pytest.approx(20 * 300 / 3600)
    assert (p["cell_waves"], p["ipc_waves"], p["waves"]) == (2, 1, 3)
    assert p["to_go"] == pytest.approx(3 * 20 * 300 / 3600 * 42.32)
    assert p["qwen_side"] == 90.0 and p["total"] == pytest.approx(386.24, abs=0.005)
    assert p["within"] is False                           # what the 247.9 mean hid: this margin was never there
    at = gates.project(ceiling=round(p["total"], 2), **kw)
    assert at["within"] is True                                           # exactly at the ceiling is not past it
    # at the documented mean (TURNS_PER_SESSION stays for reporting) the old arithmetic still reproduces
    mean = gates.project(ceiling=350.0, turns_per_session=gates.TURNS_PER_SESSION, **kw)
    assert mean["total"] == pytest.approx(349.49, abs=0.005) and mean["within"] is True


def test_the_qwen_substrate_projects_its_own_cells_and_drops_the_planned_top():
    # 36 qwen cell sessions + 6 IPC at 6 in flight = 7 waves x (10 x 300 / 3600) h x $3/h = $17.50 to go;
    # qwen side = recorded $6 + to go (no max with the $90 plan); the capable term is recorded spend only
    kw = dict(wall_s_per_turn=10.0, cost_per_hr=3.0, concurrency=6, cell_sessions_left=36, ipc_sessions_left=6,
              spent_capable=200.0, spent_qwen=6.0, ceiling=350.0)
    p = gates.project(substrate="qwen", **kw)
    assert p["waves"] == 7 and p["to_go"] == pytest.approx(7 * 10 * 300 / 3600 * 3.0)
    assert p["qwen_side"] == pytest.approx(6.0 + p["to_go"]) and p["qwen_side"] < 90.0
    assert p["capable_side"] == 200.0 and p["total"] == pytest.approx(200.0 + 6.0 + p["to_go"])
    cap = gates.project(substrate="capable", **kw)                        # same inputs, capable semantics
    assert cap["qwen_side"] == 90.0 and cap["capable_side"] == pytest.approx(200.0 + cap["to_go"])
    with pytest.raises(ValueError, match="substrate"):
        gates.project(substrate="frontier", **kw)


@pytest.mark.parametrize("conc, waves", [(6, 5), (12, 3), (18, 3), (24, 2)])
def test_projection_waves_follow_the_concurrency(conc, waves):
    # m4_cells runs CONC / 6 invocations a wave; the IPC cell's 6 sessions are their own wave
    p = gates.project(wall_s_per_turn=10.0, cost_per_hr=1.0, concurrency=conc, cell_sessions_left=24,
                      ipc_sessions_left=6, spent_capable=0.0, spent_qwen=0.0, ceiling=1e9)
    assert p["waves"] == waves


def test_the_qwen_side_is_its_plan_or_its_recorded_spend_whichever_is_larger():
    kw = dict(wall_s_per_turn=10.0, cost_per_hr=1.0, concurrency=12, cell_sessions_left=0, ipc_sessions_left=0,
              spent_capable=0.0, ceiling=350.0)
    assert gates.project(spent_qwen=40.0, **kw)["qwen_side"] == 90.0
    assert gates.project(spent_qwen=120.0, **kw)["qwen_side"] == 120.0
    with pytest.raises(ValueError):
        gates.project(spent_qwen=0.0, **dict(kw, concurrency=0))


def test_measure_smoke_reads_wall_time_tokens_and_call_time(tmp_path):
    m = gates.measure_smoke(str(_smoke_attempt(tmp_path)))
    assert (m["sessions"], m["turns"], m["elapsed_s"]) == (1, 50, 1000.0)
    assert (m["prompt_tokens"], m["completion_tokens"], m["latency_s"]) == (150000, 30000, 750.0)
    with pytest.raises(ValueError, match="no finished smoke session"):
        gates.measure_smoke(str(tmp_path / "nothing"))


def _cell_session(root, name, turns, elapsed, finished=True):
    """A cell session as swarm_run lays it out: model turns, a session_end with elapsed_s when finished, status.json."""
    d = root / "N5_known_board-on_b120_announced" / name
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time() - elapsed
    ev = [{"type": "model_turn", "ts": _iso(t0 + i)} for i in range(turns)]
    if finished:
        ev.append({"type": "session_end", "ts": _iso(t0 + elapsed), "elapsed_s": elapsed})
    (d / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev))
    (d / "status.json").write_text(json.dumps({"finished": finished}))


def test_measure_finished_counts_sessions_with_an_end_and_returns_zeros_for_none(tmp_path):
    assert gates.measure_finished([str(tmp_path / "nothing")]) == {"sessions": 0, "turns": 0, "elapsed_s": 0.0}
    _cell_session(tmp_path / "m4-1c", "s0", turns=100, elapsed=3000.0)
    _cell_session(tmp_path / "m4-1c", "s1", turns=100, elapsed=3000.0)
    _cell_session(tmp_path / "m4-1c", "s2", turns=40, elapsed=0.0, finished=False)   # running: no session_end, not counted
    m = gates.measure_finished([str(tmp_path / "m4-1c"), str(tmp_path / "m4-1d")])
    assert (m["sessions"], m["turns"], m["elapsed_s"]) == (2, 200, 6000.0)           # 30 s/turn observed


def test_storage_rate_prices_volume_and_container_disk_or_notes_their_absence():
    assert gates.storage_rate({"volume_gb": 900, "container_disk_gb": 80}) == pytest.approx(980 * 0.10 / 730)   # ~$0.13/h
    assert gates.storage_rate({"volume_gb": 900}) is None and gates.storage_rate({}) is None    # old records: a note


def test_spend_so_far_prefers_termination_then_last_exit_and_prices_storage(tmp_path):
    now = 1_000_000.0
    _pod_record(tmp_path, "abc123", profile=GLM, cost_per_hr=40.0, created_at_epoch=now - 3600,
                volume_gb=900, container_disk_gb=80)
    _pod_record(tmp_path, "old111", profile=GLM, cost_per_hr=40.0, created_at_epoch=now - 9000,
                last_exit_epoch=now - 5400)                                       # a failed attempt: 1 h to its exit
    _pod_record(tmp_path, "term55", profile=GLM, cost_per_hr=40.0, created_at_epoch=now - 9000,
                last_exit_epoch=now - 3600, terminated_at_epoch=now - 7200)       # the terminate stamp beats the exit
    _pod_record(tmp_path, "qwen22", profile="Qwen/Qwen3-32B-FP8", cost_per_hr=3.0, created_at_epoch=now - 7200)
    rows = {r["pod"]: r for r in gates.spend_so_far(gates.load_records(str(tmp_path / "runs/m4-pods")), "abc123", now)}
    srate = 980 * 0.10 / 730
    assert (rows["abc123"]["kind"], rows["abc123"]["this"]) == ("capable", True)
    assert rows["abc123"]["rate"] == pytest.approx(40.0 + srate) and rows["abc123"]["usd"] == pytest.approx(40.0 + srate)
    assert rows["abc123"]["storage_rate"] == pytest.approx(srate)
    assert rows["old111"]["usd"] == 40.0 and rows["old111"]["to"] == "its last launcher exit"
    assert rows["old111"]["storage_rate"] is None                                  # old record: GPU rate only, noted
    assert rows["term55"]["usd"] == 20.0 and rows["term55"]["to"] == "its termination"
    assert rows["qwen22"]["kind"] == "qwen" and rows["qwen22"]["usd"] == 6.0       # nothing recorded: counted to now
    assert rows["qwen22"]["to"] == "now: no termination or launcher exit recorded"
    with pytest.raises(ValueError, match="no create record for this pod"):
        gates.spend_so_far({}, "abc123", now)
    with pytest.raises(ValueError, match="no cost_per_hr"):
        gates.spend_so_far({"abc123": {"created_at_epoch": now}}, "abc123", now)


def _project_cli(tmp_path, extra="0", ceiling="350", cost=42.32, substrate=None, ipc_root=None):
    """The world rule (iii) reads: a pod 1 h up at $42.32/h + $0.13/h storage (900 + 80 GB at $0.10/GB-month / 730 h)
    and a smoke of 50 turns in 1,000 s = 20 s/turn. A wave is 20 x 300 / 3600 = 1.67 h."""
    now = time.time()
    _pod_record(tmp_path, "abc123", profile=GLM, created_at_epoch=now - 3600, volume_gb=900, container_disk_gb=80,
                **({"cost_per_hr": cost} if cost is not None else {}))
    ok = tmp_path / "SMOKE_OK.json"
    ok.write_text(json.dumps({"attempt_dir": str(_smoke_attempt(tmp_path)), "passed_at": "2026-10-26T00:00:00+00:00",
                              "max_tokens": 8192}))
    out = tmp_path / "proj.md"
    r = subprocess.run([sys.executable, "-I", GATES_PY, "project", "--smoke-ok", str(ok), "--pods-dir",
                        str(tmp_path / "runs/m4-pods"), "--pod", "abc123", "--concurrency", "12", "--ceiling", ceiling,
                        "--extra-spent", extra, "--now", str(now), "--out", str(out),
                        *(["--substrate", substrate] if substrate else []),
                        *(["--ipc-root", ipc_root] if ipc_root else []), "--cell-roots",
                        *(str(tmp_path / f"m4-{c}") for c in ("1c", "1c-c0", "1d", "1d-c0"))],
                       capture_output=True, text=True, timeout=60)
    return r, (out.read_text() if out.exists() else "")


def test_the_projection_cli_prints_and_writes_its_arithmetic_and_passes_within_the_ceiling(tmp_path):
    r, md = _project_cli(tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert md and md in r.stdout                                   # printed and written: the same lines
    assert "50 model turns, 1000 s wall = 20.0 s/turn; tokens/turn 3000 in + 600 out; 40.0 completion tok/s" in md
    assert "- measured cells so far: none finished yet; projecting at the smoke's 20.0 s/turn" in md
    assert "- wave: 20.0 s/turn x 300.0 turns (TURNS_WAVE" in md and "committee P3) = 1.67 h" in md
    assert "cells 24 (" in md and "+ IPC 6 (cell 1a's capable half" in md and "= 30" in md
    assert "- capable to go: waves at 12 in flight ceil(24/12) + ceil(6/12) = 3; 3 x 1.67 h = 5.00 h x $42.45/h = $212.27" in md
    assert "this pod abc123 (capable) 1.00 h to now x $42.45/h = $42.45" in md     # $42.32 GPU + 980 x $0.10 / 730 storage
    assert "every rate is GPU + storage" in md
    assert "= $344.73 against the $350.00 ceiling (M4_CEILING_USD): $5.27 to spare" in md
    assert "- verdict: within the ceiling: 1c/1d may launch" in md


def test_the_projection_cli_defers_past_the_ceiling_and_refuses_without_a_price(tmp_path):
    r, md = _project_cli(tmp_path / "over", extra="8.00")
    assert r.returncode == gates.DEFERRED == 4
    assert "= $352.73 against the $350.00 ceiling (M4_CEILING_USD): OVER by $2.73" in md
    assert "1c/1d deferred pending PI re-approval (a budget stop, not a result)" in md
    r, md = _project_cli(tmp_path / "noprice", cost=None)
    assert r.returncode == 1 and "not computed" in md and "no cost_per_hr" in md and "no cell launches" in md


def test_the_reprojection_uses_the_cells_observed_s_per_turn_when_it_is_larger(tmp_path):
    # two finished 1c sessions at 30 s/turn against the smoke's 20: the between-waves re-run projects at 30, and the
    # finished sessions leave the sessions-left count (24 -> 22); an unfinished one changes neither number
    _cell_session(tmp_path / "m4-1c", "s0", turns=100, elapsed=3000.0)
    _cell_session(tmp_path / "m4-1c", "s1", turns=100, elapsed=3000.0)
    _cell_session(tmp_path / "m4-1c", "s2", turns=40, elapsed=0.0, finished=False)
    r, md = _project_cli(tmp_path, ceiling="100000")
    assert r.returncode == 0, r.stdout + r.stderr
    assert ("- measured cells so far: 2 sessions, 200 turns, 30.0 s/turn observed; "
            "projecting at max(smoke, observed) = 30.0 s/turn") in md
    assert "1000 s wall = 20.0 s/turn" in md                           # the smoke line keeps its own measurement
    assert "- wave: 30.0 s/turn x 300.0 turns" in md and "= 2.50 h" in md          # 30 x 300 / 3600
    assert "cells 22 (" in md and "ceil(22/12) + ceil(6/12) = 3" in md


def test_the_qwen_substrate_cli_prices_its_own_cells_and_defers_generically(tmp_path):
    # a Qwen pod 1 h up at $3/h + 200 GB storage ($3.03/h): 36 cell + 6 IPC sessions at 6 in flight = 7 waves x 1.67 h
    # x $3.03/h = $35.32 to go; qwen side = recorded $3.03 + $35.32 = $38.35, below the $90 plan it replaces
    now = time.time()
    _pod_record(tmp_path, "qwen22", profile="Qwen/Qwen3-32B-FP8", cost_per_hr=3.0, created_at_epoch=now - 3600,
                volume_gb=120, container_disk_gb=80)
    ok = tmp_path / "SMOKE_OK.json"
    ok.write_text(json.dumps({"attempt_dir": str(_smoke_attempt(tmp_path)), "passed_at": "x", "max_tokens": 8192}))
    out = tmp_path / "proj.md"

    def run(ceiling):
        return subprocess.run([sys.executable, "-I", GATES_PY, "project", "--smoke-ok", str(ok), "--pods-dir",
                               str(tmp_path / "runs/m4-pods"), "--pod", "qwen22", "--substrate", "qwen",
                               "--concurrency", "6", "--ceiling", ceiling, "--now", str(now), "--out", str(out),
                               "--cell-roots", *(str(tmp_path / f"m4-{c}")
                                                 for c in ("1b", "1b-c0", "1bp", "1bp-c0", "1e", "1e-c0"))],
                              capture_output=True, text=True, timeout=60)
    r = run("350")
    md = out.read_text()
    assert r.returncode == 0, r.stdout + r.stderr
    assert "- qwen to go: waves at 6 in flight ceil(36/6) + ceil(6/6) = 7; 7 x 1.67 h = 11.67 h x $3.03/h = $35.32" in md
    assert "- Qwen side: recorded $3.03 + to go $35.32 = $38.35 (the projection replaces the planned top $90.00)" in md
    assert "+ IPC 6 (cell 1a's qwen half" in md
    assert "- stage-0+1 total: capable spent $0.00 (recorded only" in md and "= $38.35 against the $350.00" in md
    assert "- verdict: within the ceiling: cells on this substrate may launch" in md
    r = run("30")                                                      # a breach defers with the generic wording
    md = out.read_text()
    assert r.returncode == 4
    assert "over the ceiling: remaining cells on this substrate deferred pending PI re-approval" in md


def test_the_helper_records_first_turn_pass_exit_and_one_missed_clock(tmp_path):
    rec_path = _pod_record(tmp_path, "abc123", profile=GLM, created_at_epoch=1)
    att = _smoke_attempt(tmp_path)

    def run(*argv):
        return subprocess.run([sys.executable, "-I", GATES_PY, *argv], capture_output=True, text=True, timeout=60)
    first = run("first-turn", str(att), "--record", str(rec_path))
    end = run("smoke-end", str(att))
    assert first.returncode == 0 and end.returncode == 0 and int(first.stdout) <= int(end.stdout)
    assert run("first-turn", str(tmp_path / "empty")).returncode == 1
    assert run("missed", str(rec_path), "i", "no completed model turn").returncode == 0
    assert run("missed", str(rec_path), "ii", "a later miss").returncode == 0           # the first one stands
    assert run("note", str(rec_path), "last_exit_epoch").returncode == 0
    rec = json.loads(rec_path.read_text())
    assert rec["first_turn_epoch"] == int(first.stdout) and rec["last_exit_epoch"] >= int(time.time()) - 60
    assert (rec["clock_missed"]["clock"], rec["clock_missed"]["why"]) == ("i", "no completed model turn")
    assert "no create record" in run("note", str(tmp_path / "none.json"), "last_exit_epoch").stdout
    assert not (tmp_path / "none.json").exists()                                         # never creates a record


def test_the_retry_ledger_counts_capable_pods_that_missed_a_clock_and_never_passed(tmp_path):
    miss = {"clock": "i", "epoch": 1_800_000_000, "why": "no completed model turn"}
    _pod_record(tmp_path, "aaa111", profile=GLM, clock_missed=miss)
    _pod_record(tmp_path, "bbb222", profile=GLM, clock_missed=dict(miss, clock="ii"), smoke_passed_epoch=5)  # passed later
    _pod_record(tmp_path, "ccc333", profile="Qwen/Qwen3-32B-FP8", clock_missed=miss)                       # not capable
    _pod_record(tmp_path, "ddd444", profile=GLM)                                                           # no miss
    recs = gates.load_records(str(tmp_path / "runs/m4-pods"))
    assert [l.split(":")[0] for l in gates.ledger(recs, GLM)] == ["aaa111"]
    assert gates.ledger(recs, GLM, exclude="aaa111") == []
    assert "clock (i) missed 2027-01-15T08:00Z: no completed model turn" in gates.ledger(recs, GLM)[0]


def _fake_repo(tmp_path):
    """The launcher and the gates helper in a scratch repo, so the launcher's runs/ is the scratch one."""
    repo = tmp_path / "repo"
    (repo / "runpod").mkdir(parents=True)
    (repo / ".venv" / "bin").mkdir(parents=True)
    shutil.copy(LAUNCH, repo / "runpod" / "launch.sh")
    shutil.copy(GATES_PY, repo / "runpod" / "m4_gates.py")
    os.symlink(sys.executable, repo / ".venv" / "bin" / "python")
    return repo


def test_a_third_capable_pod_is_refused_before_anything_is_created(tmp_path):
    repo = _fake_repo(tmp_path)
    miss = {"clock": "i", "epoch": 1_800_000_000, "why": "no completed model turn"}
    _pod_record(repo, "aaa111", profile=GLM, clock_missed=miss)
    _pod_record(repo, "bbb222", profile=GLM, clock_missed=dict(miss, clock="ii"))
    for mode in (["m4-capable"], ["m4-smoke", "--model", GLM]):
        # M4_ALLOW_DIRTY_TREE=1: the fake repo is no git repo, so the rule-2 guard (which runs first) would refuse
        r = subprocess.run(["bash", str(repo / "runpod" / "launch.sh"), *mode], capture_output=True, text=True,
                           timeout=60, env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", "M4_ALLOW_DIRTY_TREE": "1"})
        assert r.returncode == 2, r.stdout + r.stderr
        assert "both attempts are used" in r.stdout and "aaa111" in r.stdout and "bbb222" in r.stdout
        assert "1c/1d are unimplementable at this recipe; stage 1 proceeds Qwen-only. No pod created." in r.stdout
        assert sorted(os.listdir(repo / "runs")) == ["m4-pods"]                       # nothing written, no log either


def _clock_sh(tmp_path, d1: int, d2: int):
    """The globals m4_smoke_clocks reads, for a pod created 10 minutes ago; deadlines in seconds from now."""
    _pod_record(tmp_path, "abc123", profile=GLM, created_at_epoch=int(time.time()) - 600)
    return (f"PY={sys.executable}; GATES={GATES_PY}; POD=abc123; CREATED=$(( $(date +%s) - 600 )); M4_MISSED=''; "
            f"M4_CLOCK_POLL_S=0.1; M4_D1=$(( $(date +%s) + {d1} )); M4_D2=$(( $(date +%s) + {d2} ))")


_NOW_TS = '"$(date -u +%Y-%m-%dT%H:%M:%S+00:00)"'
STUB_TURN = 'd="$1/N5/run000"; mkdir -p "$d"; printf \'{"type": "model_turn", "ts": "%s"}\\n\' ' + _NOW_TS + ' >> "$d/events.jsonl"'
STUB_END = 'printf \'{"type": "session_end", "ts": "%s", "elapsed_s": 1}\\n\' ' + _NOW_TS + ' >> "$d/events.jsonl"'
STUB_LATE_END = 'printf \'{"type": "session_end", "ts": "2099-01-01T00:00:00+00:00"}\\n\' >> "$d/events.jsonl"'


@pytest.mark.parametrize("d1, d2, stub, rc, missed, says", [
    # a healthy smoke: the first turn meets (i), the session_end meets (ii); the command's own status comes back
    (60, 120, f"sleep 0.3; {STUB_TURN}; sleep 0.3; {STUB_END}", 0, "", "clock (i) met"),
    # the same, ending before any poll saw its turn: judged after it exits
    (60, 120, f"{STUB_TURN}; {STUB_END}", 0, "", "clock (i) met"),
    # no model turn by the (i) deadline: stopped, (i) missed
    (1, 120, "exec sleep 30", 124, "i", ""),
    # a model turn in time, but no session_end by the (ii) deadline: stopped, (ii) missed
    (60, 2, f"{STUB_TURN}; exec sleep 30", 124, "ii", "clock (i) met"),
    # the smoke ends between polls with a session_end stamped after (ii): judged by the event, not by the poll
    (60, 5, f"{STUB_TURN}; {STUB_LATE_END}", 124, "ii", ""),
    # a smoke that fails with no model turn while (i) still has time is not a missed clock: its status comes back
    (60, 120, "exit 3", 3, "", "")])
def test_the_smoke_runs_under_both_clocks(tmp_path, d1, d2, stub, rc, missed, says):
    r = _bash(tmp_path, _clock_sh(tmp_path, d1, d2), _bash_function("m4_first_turn_check"),
              _bash_function("m4_smoke_clocks"), f"rc=0; m4_smoke_clocks att bash -c {shlex.quote(stub)} _ att || rc=$?",
              'echo "rc=$rc missed=[$M4_MISSED]"')
    assert f"rc={rc} missed=[{missed}]" in r.stdout, r.stdout + r.stderr
    assert says in r.stdout
    if says:                                       # the first turn is in the pod's create record: a re-smoke keeps (i)
        assert json.loads((tmp_path / "runs/m4-pods/abc123.json").read_text())["first_turn_epoch"] <= time.time() + 1


@pytest.mark.parametrize("earlier_miss, says", [
    (False, "missed: no completed model turn. Tear the pod down; one retry remains across (i)+(ii)"),
    (True, "missed: no completed model turn. This pod was the one retry: 1c/1d unimplementable at this recipe; stage 1 "
           "proceeds Qwen-only")])
def test_a_missed_clock_is_recorded_and_the_second_exhausts_the_retry(tmp_path, earlier_miss, says):
    if earlier_miss:
        _pod_record(tmp_path, "old111", profile=GLM, clock_missed={"clock": "i", "epoch": 1, "why": "x"})
    _pod_record(tmp_path, "abc123", profile=GLM, created_at_epoch=1)
    r = _bash(tmp_path, f"PY={sys.executable}; GATES={GATES_PY}; POD=abc123; HEALTH_MIN=90; SMOKE_MIN=150; M4_OUTCOME=''",
              _bash_function("m4_retry_ledger"), _bash_function("m4_clock_missed"),
              'm4_clock_missed i "no completed model turn"', 'echo "outcome=[$M4_OUTCOME]"')
    assert r.returncode == 0, r.stderr
    assert says in r.stdout and "clock (i) (the first completed model turn within 90 min of pod creation)" in r.stdout
    assert json.loads((tmp_path / "runs/m4-pods/abc123.json").read_text())["clock_missed"]["clock"] == "i"


@pytest.mark.parametrize("extra, rc, verdict", [
    ("0", 0, "  - verdict: within the ceiling: 1c/1d may launch"),
    ("9.00", 4, "  - verdict: over the ceiling: 1c/1d deferred pending PI re-approval")])
def test_the_budget_gate_puts_its_arithmetic_and_outcome_in_the_teardown_checkpoint(tmp_path, extra, rc, verdict):
    # 1 h at $42.32/h + 3 waves x 1.65 h x $42.32/h ($209.48) + Qwen $90 = $341.80: extra 0 is within, 9.00 is over
    _pod_record(tmp_path, "abc123", profile=GLM, cost_per_hr=42.32, created_at_epoch=int(time.time()) - 3600)
    home = tmp_path / "runs" / "m4-smoke-capable" / "abc123"
    home.mkdir(parents=True)
    (home / "SMOKE_OK.json").write_text(json.dumps({"attempt_dir": str(_smoke_attempt(tmp_path)), "max_tokens": 8192}))
    r = _bash(tmp_path, _checkpoint_sh(), "mkdir -p $OUT",
              f"KEY=abc123; SMOKE_HOME={home}; CONC=12; CEIL=350; XSPENT={extra}; M4_OUTCOME=''; M4_PROJ=''",
              _bash_function("m4_spend"), _bash_function("m4_checkpoint"), _bash_function("m4_project"),
              "trap 'm4_checkpoint $?' EXIT", "m4_project", "echo cells-would-launch")
    assert r.returncode == rc, r.stdout + r.stderr
    assert ("cells-would-launch" in r.stdout) is (rc == 0)
    md = (tmp_path / "runs/m4-capable/teardown_checkpoint.md").read_text()
    assert "- budget projection (rule iii), runs/m4-capable/budget_projection_" in md and verdict in md
    assert "  - stage-0+1 total: capable spent $42." in md                             # this pod, 1 h at $42.32/h
    assert ("- outcome: 1c/1d deferred pending PI re-approval (a budget stop, not a result)" in md) is (rc == 4)
    assert json.loads((tmp_path / "runs/m4-pods/abc123.json").read_text())["last_exit_epoch"] >= time.time() - 60


def test_m4_spend_includes_storage_when_the_record_has_the_disk_sizes(tmp_path):
    _pod_record(tmp_path, "abc123", cost_per_hr=42.32, created_at_epoch=int(time.time()) - 3600,
                volume_gb=900, container_disk_gb=80)
    r = _bash(tmp_path, f"PY={sys.executable}", _bash_function("m4_spend"), "m4_spend abc123")
    assert re.search(r"at \$42\.32/h \+ \$0\.13/h storage = \$42\.\d\d so far", r.stdout), r.stdout + r.stderr


def test_launch_sh_wires_the_clocks_and_the_gate_in_the_prereg_order():
    text = open(LAUNCH, encoding="utf-8").read()
    for default in ('HEALTH_MIN="${M4_HEALTH_MINUTES:-90}"', 'SMOKE_MIN="${M4_SMOKE_MINUTES:-150}"',
                    'CEIL="${M4_CEILING_USD:-350}"', 'XSPENT="${M4_SPENT_USD:-0}"'):
        assert default in text
    assert "M4_DEADLINE" not in text and "m4_with_deadline" not in text                # the single 90-minute deadline
    # the smoke runs under both clocks, passes its gate, then rule (iii) runs before m4-smoke stops and before any cell
    order = ["m4_smoke_clocks \"$ATT\" $SRUN", '--ok-file "$SMOKE_HOME/SMOKE_OK.json"', "\n  m4_project\n",
             'if [[ "$MODE" == m4-smoke ]]; then\n    if [[ "$KEY" != external ]]', "\n  m4_cells\n"]
    assert [text.index(s) for s in order] == sorted(text.index(s) for s in order)
    # the deviations print before any pod is created
    assert text.index("!! DEVIATION: M4_SMOKE_MINUTES") < text.index("runpod/pod.py create")
    assert text.index("!! DEVIATION: M4_CEILING_USD") < text.index("runpod/pod.py create")
