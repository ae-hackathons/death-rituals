"""M4 stage-2 launcher (runpod/launch.sh m4-stage2, runpod/m4_gates.py stage-2 commands, runpod/smoke_check.py
per-substrate context; docs/M4_STAGE2_PREREG.md). No network beyond a local fake vLLM server and no spend: the wave
machinery runs with stubs, the gates against fixtures, and the launcher only down paths that refuse before anything
is written."""
from __future__ import annotations

import hashlib
import http.server
import importlib.util
import json
import os
import re
import subprocess
import sys
import threading
import time

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness import config  # noqa: E402

LAUNCH = os.path.join(ROOT, "runpod", "launch.sh")
GATES_PY = os.path.join(ROOT, "runpod", "m4_gates.py")
ADDENDUM = os.path.join(ROOT, "docs", "audit-2026-10-25", "m4-stage2-serving-addendum.md")
GLM, QWEN = "zai-org/GLM-5.3", "Qwen/Qwen3-32B-FP8"
LEV = "--known-schedule --scout-files --heartbeat --scratch"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


gates = _load("permadeath_m4_gates_s2", "runpod/m4_gates.py")
smoke = _load("permadeath_smoke_check_s2", "runpod/smoke_check.py")


def _text() -> str:
    return open(LAUNCH, encoding="utf-8").read()


def _bash_function(name: str) -> str:
    m = re.search(rf"^([ \t]*){name}\(\) {{.*?^\1}}[ \t]*$", _text(), re.S | re.M)
    assert m, name
    return m.group(0)


def _bash(tmp_path, *lines: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", "\n".join(["set -euo pipefail", *lines])], cwd=tmp_path, capture_output=True,
                          text=True, timeout=120, env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", **(env or {})})


# ------------------------------------------------------------------------------------------------ the cell manifest

S2 = {
    "capable": dict(mml=65536, w=24000, cells="2g-ff:on:fresh:anon 2g-tf:on:threaded:anon 2g-fn:on:fresh:named "
                                                 "2g-tn:on:threaded:named"),
    "qwen": dict(mml=32768, w=12000, cells="2q-ta:off:threaded:anon 2q-fa:off:fresh:anon 2q-tn:off:threaded:named"),
}
# the prereg's table, cell by cell: exact harness flags, sessions in flight (stop, C0), base config
WANT = {
    "capable": [
        ("2g-ff", "--gated-reports", (8, 4), "capable-gateon-fresh"),
        ("2g-tf", "--gated-reports --threaded --window-tokens 24000 --max-model-len 65536", (4, 2), "capable-gateon-threaded"),
        ("2g-fn", "--gated-reports --named", (8, 4), "capable-gateon-fresh"),
        ("2g-tn", "--gated-reports --threaded --window-tokens 24000 --max-model-len 65536 --named", (4, 2),
         "capable-gateon-threaded")],
    "qwen": [
        ("2q-ta", "--threaded --window-tokens 12000 --max-model-len 32768", (8, 4), "qwen-gateoff-threaded"),
        ("2q-fa", "", (8, 4), "qwen-gateoff-fresh"),
        ("2q-tn", "--threaded --window-tokens 12000 --max-model-len 32768 --named", (8, 4), "qwen-gateoff-threaded")],
}


def test_the_launcher_carries_the_prereg_manifest_and_pins():
    text = _text()
    assert "S2_STOP=12; S2_C0=6" in text
    for sub, s in S2.items():
        assert f'S2_CELLS="{s["cells"]}"' in text
        assert f"S2_MML={s['mml']}; S2_W={s['w']}" in text
    assert "m4-smoke | m4-qwen | m4-capable | m4-ipc | m4-stage2" in text
    assert "S2_ADDENDUM=docs/audit-2026-10-25/m4-stage2-serving-addendum.md" in text
    # 2 announced removals on every stop half, none on C0; the stage-1 base levers; no --variant (seed_key untouched)
    assert 'if [[ "$2" == announced ]]; then rc="--removal-count 2"; fi' in _bash_function("m4_s2_run")
    assert 'LEV="--known-schedule --scout-files --heartbeat --scratch"' in text
    assert "--variant" not in _bash_function("m4_s2_run") + _bash_function("m4_s2_cells")


def _stub_cells(tmp_path, sub: str, extra: list[str] | None = None, stubs: dict | None = None, env: dict | None = None):
    s = S2[sub]
    default = {
        "m4_s2_run": 'm4_s2_run() { sleep 0.1; echo "run|$1|$2|$3|$4|$5" >> calls.log; }',
        "m4_s2_after": 'm4_s2_after() { echo "after|$1|${2:-}|${3:-}" >> calls.log; }',
        "m4_s2_sweep": "m4_s2_sweep() { return 0; }",
        "m4_s2_due": 'm4_s2_due() { echo ""; }',
        "m4_s2_want": 'm4_s2_want() { echo "$4"; }',
        "m4_s2_wallclock": 'm4_s2_wallclock() { echo "gate|$1|$2" >> calls.log; }',
        "m4_s2_probe": 'm4_s2_probe() { echo "probe|$*" >> calls.log; }',
        "m4_s2_finished": "m4_s2_finished() { return 1; }",
    }
    default.update(stubs or {})
    return _bash(tmp_path, f'SUB={sub}; S2_STOP=12; S2_C0=6; S2_MML={s["mml"]}; S2_W={s["w"]}; M4P=m4',
                 f'S2_CELLS="{s["cells"]}"', *(extra or []), _bash_function("m4_s2_flags"),
                 _bash_function("m4_s2_conc"), *default.values(), _bash_function("m4_s2_cells"), "m4_s2_cells", env=env)


def _groups(path) -> list[tuple[str, list]]:
    groups = []
    for line in path.read_text().splitlines():
        kind, *rest = line.split("|")
        if not groups or groups[-1][0] != kind:
            groups.append((kind, []))
        groups[-1][1].append(tuple(rest))
    return groups


@pytest.mark.parametrize("sub", ["capable", "qwen"])
def test_every_wave_runs_one_cell_with_its_exact_flags_counts_and_slots(tmp_path, sub):
    r = _stub_cells(tmp_path, sub)
    assert r.returncode == 0, r.stdout + r.stderr
    want = []
    for cell, flags, (pstop, pc0), base in WANT[sub]:
        stop, c0 = f"m4-{cell}", f"m4-{cell}-c0"
        want += [("gate", [(cell, base)]), ("probe", [(f"start {cell} {base}",)]),
                 ("run", sorted([(stop, "announced", "12", str(pstop), flags), (c0, "none", "6", str(pc0), flags)])),
                 ("probe", [(f"end {cell} {base} {stop}=12 {c0}=6",)]),
                 ("after", [(stop, "", "12"), (c0, stop, "6")])]
    got = [(k, sorted(v) if k == "run" else v) for k, v in _groups(tmp_path / "calls.log")]
    assert got == want
    assert all((tmp_path / f"m4-{c}{h}").is_dir() for c, *_ in WANT[sub] for h in ("", "-c0"))


def test_in_flight_slots_are_the_prereg_pins_and_sessions_total_126():
    for sub in S2:
        for cell, flags, (pstop, pc0), base in WANT[sub]:
            assert pstop + pc0 == (6 if sub == "capable" and "--threaded" in flags else 12)    # M4_CONCURRENT pins
            assert pstop * 6 == pc0 * 12                                                        # split 12:6
    assert sum(18 for sub in WANT for _ in WANT[sub]) == 126 and len(WANT["capable"]) * 18 == 72


@pytest.mark.parametrize("sub", ["capable", "qwen"])
def test_fresh_and_threaded_cells_interleave_across_waves(sub):
    order = [c.split(":")[2] for c in S2[sub]["cells"].split()]
    assert all(a != b for a, b in zip(order, order[1:])), order
    assert {c.split(":")[1] for c in S2[sub]["cells"].split()} == {"on" if sub == "capable" else "off"}


def test_m4_s2_run_is_one_swarm_run_invocation_with_the_base_levers(tmp_path):
    r = _bash(tmp_path, f'SRUN="echo SRUN"; LEV="{LEV}"', _bash_function("m4_s2_run"),
              'm4_s2_run m4-2g-tn announced 12 4 "--gated-reports --threaded --window-tokens 24000 --max-model-len 65536 --named"',
              'm4_s2_run m4-2g-tn-c0 none 6 2 "--gated-reports --threaded --window-tokens 24000 --max-model-len 65536 --named"',
              'm4_s2_run m4-2q-fa-c0 none 6 4 ""')
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == [
        f"SRUN --out m4-2g-tn --sessions 12 --parallel-sessions 4 --removal announced --removal-count 2 {LEV} "
        "--gated-reports --threaded --window-tokens 24000 --max-model-len 65536 --named",
        f"SRUN --out m4-2g-tn-c0 --sessions 6 --parallel-sessions 2 --removal none {LEV} "
        "--gated-reports --threaded --window-tokens 24000 --max-model-len 65536 --named",
        f"SRUN --out m4-2q-fa-c0 --sessions 6 --parallel-sessions 4 --removal none {LEV}"]


def test_a_cell_finished_earlier_is_skipped_gate_included(tmp_path):
    r = _stub_cells(tmp_path, "qwen", stubs={"m4_s2_finished": 'm4_s2_finished() { [[ "$1" == m4-2q-ta* ]]; }'})
    assert r.returncode == 0, r.stderr
    log = (tmp_path / "calls.log").read_text()
    assert "2q-ta" not in log and "gate|2q-fa|" in log and "gate|2q-tn|" in log
    assert "2q-ta: both halves finished earlier; wave skipped" in r.stdout


def test_m4_s2_finished_counts_finished_sessions_and_any_unfinished_one(tmp_path):
    def session(root, name, finished):
        d = tmp_path / root / "N5_known_board-on_b120_announced_threaded" / name
        d.mkdir(parents=True)
        (d / "status.json").write_text(json.dumps({"finished": finished}))
    for i in range(6):
        session("full", f"s{i}", True)
        session("part", f"s{i}", i < 5)
    sh = [f"PY={sys.executable}", _bash_function("m4_s2_finished")]
    assert _bash(tmp_path, *sh, "m4_s2_finished full 6").returncode == 0
    assert _bash(tmp_path, *sh, "m4_s2_finished full 12").returncode == 1
    assert _bash(tmp_path, *sh, "m4_s2_finished part 5").returncode == 1                # an unfinished one: not done
    assert _bash(tmp_path, *sh, "m4_s2_finished missing 6").returncode == 1


# -------------------------------------------------------------------------------------------- the wall-clock gate

def _gate_sh(tmp_path, *extra):
    return [f"PY={sys.executable}; GATES={GATES_PY}; S2_WAVES={tmp_path}/waves.jsonl; S2_T0=$(date +%s); M4_OUTCOME=''",
            *extra, _bash_function("m4_s2_slurm"), _bash_function("m4_s2_wallclock")]


def test_the_wall_clock_gate_refuses_the_first_wave_cleanly_and_runs_nothing(tmp_path):
    # gate-on fresh GLM reference prior 148 min: 1.5 x 148 = 222 > 100 minutes stated -> exit 5, no session started
    r = _stub_cells(tmp_path, "capable", extra=_gate_sh(tmp_path), stubs={"m4_s2_wallclock": ""},
                    env={"M4_REMAINING_MIN": "100"})
    assert r.returncode == gates.WALLCLOCK_REFUSED == 5, r.stdout + r.stderr
    assert "!! wall-clock gate (docs/M4_STAGE2_PREREG.md): wave 2g-ff not launched" in r.stdout
    assert "need: 1.5 x 148.0 = 222.0 min; verdict: REFUSED" in r.stdout
    assert not (tmp_path / "calls.log").exists() and not (tmp_path / "m4-2g-ff").exists()
    rec = [json.loads(l) for l in (tmp_path / "waves.jsonl").read_text().splitlines()]
    assert rec[-1]["event"] == "gate" and rec[-1]["launch"] is False and rec[-1]["reference_min"] == 148.0


def test_a_slower_recorded_wave_refuses_a_later_wave_and_never_a_partial_one(tmp_path):
    # a complete 250-min threaded wave on record: 2g-ff passes at 300 min (needs 222), 2g-tf needs 375 and is refused
    (tmp_path / "waves.jsonl").write_text(json.dumps({"event": "wave_end", "wave": "2g-tn", "base": "capable-gateon-threaded",
                                                      "minutes": 250.0, "complete": True}) + "\n")
    r = _stub_cells(tmp_path, "capable", extra=_gate_sh(tmp_path), stubs={"m4_s2_wallclock": ""},
                    env={"M4_REMAINING_MIN": "300"})
    assert r.returncode == 5, r.stdout + r.stderr
    log = (tmp_path / "calls.log").read_text()
    assert "run|m4-2g-ff|" in log and "run|m4-2g-ff-c0|" in log and "m4-2g-tf" not in log
    assert "wave 2g-tf not launched" in r.stdout and "1.5 x 250.0 = 375.0" in r.stdout


@pytest.mark.parametrize("squeue, rc, says", [
    ("RUNNING,3:00:00", 5, "180.0 min"),                       # 180 < 222
    ("RUNNING,1-00:00:00", 0, "1440.0 min"),
    ("PENDING,20:00:00", 5, "is PENDING, not RUNNING"),
    ("", 5, "not squeue %T,%L output"),                         # ssh or squeue failed: never a guessed time left
    ("RUNNING,INVALID", 5, "not a squeue time left")])
def test_the_gate_reads_the_slurm_job_through_squeue(tmp_path, squeue, rc, says):
    fake = tmp_path / "fake_squeue"
    fake.write_text(f"#!/bin/bash\necho \"$@\" > {tmp_path}/squeue_args\nprintf '%s\\n' '{squeue}'\n")
    fake.chmod(0o755)
    r = _bash(tmp_path, *_gate_sh(tmp_path), "SUB=capable", "m4_s2_wallclock 2g-ff capable-gateon-fresh",
              env={"M4_SLURM_JOB_ID": "81682", "M4_SQUEUE": str(fake)})
    assert r.returncode == rc, r.stdout + r.stderr
    assert says in r.stdout
    assert (tmp_path / "squeue_args").read_text().split() == ["-h", "-j", "81682", "-o", "%T,%L"]


def test_the_default_squeue_goes_over_ssh_to_the_cluster_alias():
    assert "${M4_SQUEUE:-ssh -o BatchMode=yes -o ConnectTimeout=20 aes-cluster squeue}" in _bash_function("m4_s2_slurm")


@pytest.mark.parametrize("text, minutes", [("1-02:03:04", 1440 + 120 + 3 + 4 / 60), ("02:03:04", 123 + 4 / 60),
                                           ("58:30", 58.5), ("45", 0.75), ("2-03", 2 * 1440 + 180),
                                           ("UNLIMITED", float("inf"))])
def test_parse_slurm_left(text, minutes):
    assert gates.parse_slurm_left(text) == pytest.approx(minutes)


@pytest.mark.parametrize("bad", ["", "NOT_SET", "INVALID", "1:2:3:4", "x-1:00:00", "ssh: connect refused"])
def test_parse_slurm_left_refuses_anything_else(bad):
    with pytest.raises(ValueError):
        gates.parse_slurm_left(bad)


def test_the_wave_reference_is_the_slowest_recorded_wave_with_the_prior_and_a_substrate_floor():
    def end(base, minutes, complete=True):
        return {"event": "wave_end", "wave": "x", "base": base, "minutes": minutes, "complete": complete}
    assert gates.wave_reference([], "capable-gateon-fresh", "capable")[0] == 148.0            # the pinned prior
    assert gates.wave_reference([end("capable-gateon-fresh", 120.0)], "capable-gateon-fresh", "capable")[0] == 148.0
    assert gates.wave_reference([end("capable-gateon-fresh", 190.0)], "capable-gateon-fresh", "capable")[0] == 190.0
    # threaded: its own first wave measures it; before that the slowest same-substrate wave is the floor
    ref, why = gates.wave_reference([], "capable-gateon-threaded", "capable")
    assert ref == 148.0 and "floor" in why
    waves = [end("capable-gateon-threaded", 260.0), end("capable-gateon-threaded", 400.0, complete=False)]
    assert gates.wave_reference(waves, "capable-gateon-threaded", "capable")[0] == 260.0     # incomplete waves ignored
    assert gates.wave_reference(waves, "qwen-gateoff-threaded", "qwen") == (
        None, "no qwen wave recorded or pinned: this first wave sets the reference")
    assert gates.wave_reference([end("qwen-gateoff-fresh", 40.0)], "qwen-gateoff-threaded", "qwen")[0] == 40.0


def test_a_first_unreferenced_wave_launches_and_says_so(tmp_path):
    r = subprocess.run([sys.executable, "-I", GATES_PY, "wallclock", "--waves", str(tmp_path / "w.jsonl"), "--wave",
                        "2q-ta", "--base", "qwen-gateoff-threaded", "--substrate", "qwen", "--remaining-min", "30",
                        "--stated-at", str(time.time())], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "this first wave sets the reference" in r.stdout and "no reference to gate on yet" in r.stdout


def test_the_remaining_minutes_count_down_from_when_they_were_stated(tmp_path):
    # 300 min stated 90 min ago = 210 left < 222: refused
    r = subprocess.run([sys.executable, "-I", GATES_PY, "wallclock", "--waves", str(tmp_path / "w.jsonl"), "--wave",
                        "2g-fn", "--base", "capable-gateon-fresh", "--substrate", "capable", "--remaining-min", "300",
                        "--stated-at", str(time.time() - 90 * 60)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 5 and "= 210.0 min" in r.stdout, r.stdout + r.stderr


# --------------------------------------------------------------- a fake vLLM server: wave records and long context

class _FakeVLLM(http.server.BaseHTTPRequestHandler):
    mml = 65536
    reasoning = "placeholder"
    chat_status = 200
    chats: list = []

    def log_message(self, *a):
        pass

    def _json(self, obj, status=200):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/v1/models":
            self._json({"data": [{"id": GLM, "max_model_len": type(self).mml}]})
        else:
            self._json({}, 404)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        count = body["messages"][0]["content"].count("placeholder") * 2 + 7     # 2 tokens a unit + 7 of template
        if self.path == "/tokenize":
            self._json({"count": count})
            return
        type(self).chats.append(body)
        if type(self).chat_status != 200:
            self._json({"error": "placeholder"}, type(self).chat_status)
            return
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.end_headers()
        for obj in ({"choices": [{"delta": {"reasoning": type(self).reasoning}}]},
                    {"choices": [{"delta": {"content": "{}"}, "finish_reason": "stop"}]},
                    {"choices": [], "usage": {"prompt_tokens": count, "completion_tokens": 3}}):
            self.wfile.write(f"data: {json.dumps(obj)}\n\n".encode())
        self.wfile.write(b"data: [DONE]\n\n")


@pytest.fixture
def fake_vllm():
    _FakeVLLM.mml, _FakeVLLM.reasoning, _FakeVLLM.chat_status, _FakeVLLM.chats = 65536, "placeholder", 200, []
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _FakeVLLM)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


SAMPLING = {"temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"reasoning_effort": "high", "clear_thinking": True}}


def test_the_long_context_smoke_sends_one_50k_token_request_at_8192_and_passes_on_reasoning(fake_vllm):
    rec = gates.long_context_smoke(fake_vllm, GLM, 65536, SAMPLING)
    assert rec["passed"] is True, rec
    assert rec["prompt_tokens_usage"] == rec["prompt_tokens_tokenize"] >= gates.LONG_CONTEXT_MIN_PROMPT == 50000
    assert rec["prompt_tokens_usage"] + 8192 <= 65536 and rec["http_status"] == 200 and rec["reasoning_chars"] > 0
    (chat,) = _FakeVLLM.chats
    assert chat["max_tokens"] == 8192 and chat["stream"] is True and chat["model"] == GLM
    assert chat["chat_template_kwargs"] == SAMPLING["chat_template_kwargs"] and chat["temperature"] == 1.0
    assert chat["messages"] == [{"role": "user", "content": "placeholder " * rec["units"]}]   # mechanical neutral text
    assert "placeholder placeholder" not in json.dumps(rec)    # the record holds counts, never the prompt itself


@pytest.mark.parametrize("reasoning, status, mml, why", [
    ("", 200, 65536, "reasoning empty"),
    ("placeholder", 400, 65536, "HTTP 400"),
    ("placeholder", 200, 32768, "> max_model_len 32768")])     # a 32,768 server cannot hold the 50k prompt + 8,192
def test_the_long_context_smoke_fails_closed(fake_vllm, tmp_path, reasoning, status, mml, why):
    _FakeVLLM.reasoning, _FakeVLLM.chat_status = reasoning, status
    out = tmp_path / "lc.json"
    r = subprocess.run([sys.executable, "-I", GATES_PY, "long-context", "--base-url", fake_vllm, "--model", GLM,
                        "--max-model-len", str(mml), "--sampling-json", json.dumps(SAMPLING), "--out", str(out)],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 1 and "long-context smoke FAILED" in r.stdout and "no GLM cell launches" in r.stdout
    rec = json.loads(out.read_text())
    assert rec["passed"] is False and why in (rec.get("error") or "") + " ".join(rec.get("failed") or [])


def test_the_launchers_sampling_for_the_long_context_smoke_is_the_glm_preset(tmp_path):
    line = next(l.strip() for l in _text().splitlines() if l.strip().startswith("S2_SAMPLING=$("))
    r = subprocess.run(["bash", "-c", f'PY={sys.executable}; MODEL={GLM}; {line}; echo "$S2_SAMPLING"'], cwd=ROOT,
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    preset = config.preset_entry(GLM)
    assert json.loads(r.stdout) == {"temperature": preset.sampling["temperature"], "top_p": preset.sampling["top_p"],
                                    **preset.extra}


def _wave_log(url, waves, phase, *extra, mml=65536):
    return subprocess.run([sys.executable, "-I", GATES_PY, "wave-log", phase, "--waves", str(waves), "--wave", "2g-tf",
                           "--base", "capable-gateon-threaded", "--base-url", url, "--model", GLM, "--want-mml",
                           str(mml), *extra], capture_output=True, text=True, timeout=60)


def test_every_wave_start_records_the_served_window_and_job_and_refuses_off_the_pin(fake_vllm, tmp_path):
    waves = tmp_path / "waves.jsonl"
    r = _wave_log(fake_vllm, waves, "start", "--job-id", "81682", "--slurm", "RUNNING,10:00:00")
    assert r.returncode == 0, r.stdout + r.stderr
    rec = json.loads(waves.read_text().splitlines()[-1])
    assert (rec["event"], rec["max_model_len"], rec["job_id"], rec["slurm"]) == ("wave_start", 65536, "81682",
                                                                               "RUNNING,10:00:00")
    _FakeVLLM.mml = 32768                                   # a server restarted at the stage-1 window
    r = _wave_log(fake_vllm, waves, "start")
    assert r.returncode == 1 and "served max_model_len 32768" in r.stdout and "pinned 65536" in r.stdout


def test_a_mid_cell_serving_change_is_a_recorded_anomaly(fake_vllm, tmp_path):
    waves, anom = tmp_path / "waves.jsonl", tmp_path / "anomalies.txt"
    for i in range(12):
        d = tmp_path / "m4-2g-tf" / "cell" / f"s{i}"
        d.mkdir(parents=True)
        (d / "status.json").write_text(json.dumps({"finished": True}))
    assert _wave_log(fake_vllm, waves, "start", "--job-id", "81682", "--slurm", "RUNNING,10:00:00").returncode == 0
    _FakeVLLM.mml = 32768
    r = _wave_log(fake_vllm, waves, "end", "--job-id", "81682", "--slurm", "COMPLETING,0:00", "--anomalies", str(anom),
                  "--roots", f"{tmp_path}/m4-2g-tf=12", f"{tmp_path}/m4-2g-tf-c0=6")
    assert r.returncode == 0, r.stdout + r.stderr
    end = json.loads(waves.read_text().splitlines()[-1])
    assert end["event"] == "wave_end" and end["complete"] is False          # the C0 half has no sessions
    assert end["sessions"][f"{tmp_path}/m4-2g-tf"] == {"want": 12, "finished": 12, "unfinished": 0}
    assert isinstance(end["minutes"], float)
    lines = anom.read_text().splitlines()
    assert "serving anomaly, wave 2g-tf: served max_model_len changed mid-cell: 65536 at start, 32768 at end" in lines
    assert "serving anomaly, wave 2g-tf: slurm job 81682 at wave end: COMPLETING,0:00" in lines


def test_stage2_serving_puts_the_addendum_sha256_and_pins_in_serving_json(tmp_path):
    serving = tmp_path / "serving.json"
    serving.write_text(json.dumps({"pod_id": "external", "model": GLM, "recipe": {"sha256": "x"}}))
    lc = tmp_path / "lc.json"
    lc.write_text(json.dumps({"passed": True, "prompt_tokens_usage": 52001}))
    r = subprocess.run([sys.executable, "-I", GATES_PY, "stage2-serving", str(serving), "--addendum", ADDENDUM,
                        "--substrate", "capable", "--max-model-len", "65536", "--window-tokens", "24000", "--job-id",
                        "81682", "--long-context", str(lc)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    rec = json.loads(serving.read_text())
    assert rec["recipe"] == {"sha256": "x"}                          # pod.py's record kept; the block goes beside it
    st = rec["stage2"]
    assert st["addendum"]["sha256"] == hashlib.sha256(open(ADDENDUM, "rb").read()).hexdigest()
    assert (st["max_model_len_pin"], st["window_tokens"], st["slurm_job_id"]) == (65536, 24000, "81682")
    assert st["long_context_smoke"]["passed"] is True
    assert subprocess.run([sys.executable, "-I", GATES_PY, "stage2-serving", str(serving), "--addendum",
                           str(tmp_path / "none.md"), "--substrate", "qwen", "--max-model-len", "32768",
                           "--window-tokens", "12000"], capture_output=True, text=True).returncode == 1


def test_the_addendum_states_the_one_owned_deviation_and_the_cluster_record():
    text = open(ADDENDUM, encoding="utf-8").read()
    recipe = open(os.path.join(ROOT, "docs", "audit-2026-10-25", "m4-capable-recipe.md"), encoding="utf-8").read()
    pinned = re.search(r"^zai-org/GLM-5\.3 --revision .*$", recipe, re.M).group(0)
    assert pinned.replace("--max-model-len 32768", "--max-model-len 65536") in text         # one value changed
    for need in ("VLLM_USE_FLASHINFER_SAMPLER", "VLLM_ALLREDUCE_USE_FLASHINFER", "CUDA_HOME", "LIBRARY_PATH",
                 "~/glm-toolkit", "~/.cache/flashinfer", "vllm 0.31.0", "HF_HUB_CACHE",
                 "a3264253c43ababc0dd21c02420364ca6cba986aa85a97cc89fe994e67b8fb5d"):
        assert need in text, need


# --------------------------------------------------------------------- the launcher refuses off-protocol stage 2

@pytest.mark.parametrize("argv, env, says", [
    (["m4-stage2"], {"BASE_URL": "http://127.0.0.1:9", "M4_REMAINING_MIN": "600"}, "needs --model"),
    (["m4-stage2", "--model", GLM], {"M4_REMAINING_MIN": "600"}, "RunPod is not authorized for stage 2"),
    (["m4-stage2", "--model", GLM, "--pod-id", "abc123"], {"BASE_URL": "http://127.0.0.1:9", "M4_REMAINING_MIN": "600"},
     "--pod-id and pod creation are refused"),
    (["m4-stage2", "--model", GLM], {"BASE_URL": "http://127.0.0.1:9", "M4_REMAINING_MIN": "600", "M4_CONCURRENT": "12"},
     "M4_CONCURRENT=12 refused"),
    (["m4-stage2", "--model", QWEN], {"BASE_URL": "http://127.0.0.1:9"}, "set M4_SLURM_JOB_ID"),
    (["m4-stage2", "--model", QWEN], {"BASE_URL": "http://127.0.0.1:9", "M4_SLURM_JOB_ID": "81x"}, "numeric id"),
    (["m4-stage2", "--model", QWEN], {"BASE_URL": "http://127.0.0.1:9", "M4_REMAINING_MIN": "1.5h"}, "whole number"),
    (["m4-stage2", "--model", GLM], {"BASE_URL": "http://127.0.0.1:9", "M4_REMAINING_MIN": "600",
                                     "M4_REASONING_EMPTY_MAX": "0.30"}, "re-adopted at 0.20"),
    (["m4-stage2", "--model", QWEN], {"BASE_URL": "http://127.0.0.1:9", "M4_REMAINING_MIN": "600",
                                      "M4_REASONING_EMPTY_MAX": "0.20"}, "keeps the pre-registered 5%"),
    (["m4-stage2", "--model", GLM], {"BASE_URL": "http://127.0.0.1:9", "M4_REMAINING_MIN": "600",
                                     "M4_MAX_TOKENS": "4096"}, "not 4096"),
    (["m4-stage2", "--model", GLM, "--extra", "--no-stream"], {"BASE_URL": "http://127.0.0.1:9"}, "refused")])
def test_m4_stage2_refuses_before_touching_anything(tmp_path, argv, env, says):
    runs = os.path.join(ROOT, "runs")
    before = sorted(os.listdir(runs)) if os.path.isdir(runs) else None
    r = subprocess.run(["bash", LAUNCH, *argv], capture_output=True, text=True, timeout=60,
                       env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", "M4_ALLOW_DIRTY_TREE": "1", **env})
    assert r.returncode == 2 and says in r.stdout + r.stderr, r.stdout + r.stderr
    assert (sorted(os.listdir(runs)) if os.path.isdir(runs) else None) == before


def test_the_stage2_flow_is_wired_in_the_prereg_order():
    text = _text()
    branch = text[text.index('  if [[ "$MODE" == m4-stage2 ]]; then\n    if [[ "$SUB" == capable ]]; then'):]
    order = ["long-context --base-url", "--long-context \"$S2_LC\"", "\n    m4_s2_cells\n", "exit 0"]
    assert [branch.index(s) for s in order] == sorted(branch.index(s) for s in order)
    assert text.index('--ok-file "$SMOKE_HOME/SMOKE_OK.json"') < text.index("\n    m4_s2_cells\n")    # smoke first
    assert text.index("\n    m4_s2_cells\n") < text.index("\n  m4_cells\n")             # stage 2 never reaches m4_cells
    cells = _bash_function("m4_s2_cells")
    order = ['m4_s2_sweep "$cell" "$h" "$dir" || true', "m4_s2_wallclock", "m4_s2_probe start", "m4_s2_run",
             'm4_s2_sweep "$cell" "$h" "$dir" || src=$?', "m4_s2_probe end", 'm4_s2_after "$stop" ""',
             'm4_s2_after "$c0" "$stop"']
    assert [cells.index(s) for s in order] == sorted(cells.index(s) for s in order)
    assert "m4_after" not in cells                       # stage 2 has its own post-cell path; stage 1's is unchanged
    assert 'S2_SMOKE_HOME="${M4P}-stage2-smoke-${SUB}/${S2_WINDOW}"' in text   # never the stage-1 smoke record
    assert "--pod \"$SKEY\"" in text and 'export M4_REASONING_EMPTY_MAX=0.20' in text
    assert 'if [[ "${MODE:-}" == m4-stage2 ]]; then echo "== budget projection (rule iii): not run in stage 2' in text


def test_the_stage2_checkpoint_counts_each_half_at_its_own_size_and_lists_serving_anomalies(tmp_path):
    for root, n, fin in (("runs/m4-2q-ta", 12, 12), ("runs/m4-2q-ta-c0", 6, 3)):
        for i in range(n if fin == n else fin + 1):
            d = tmp_path / root / "N5_known_board-on_b120_announced_threaded" / f"s{i}"
            d.mkdir(parents=True)
            (d / "status.json").write_text(json.dumps({"finished": i < fin}))
    (tmp_path / "anom.txt").write_text("serving anomaly, wave 2q-ta: placeholder\n")
    sh = (f"PY={sys.executable}; GATES={GATES_PY}; MODE=m4-stage2; POD=''; BASE_URL=http://127.0.0.1:9; "
          f"OUT=runs/m4-stage2-qwen; LOG=runs/m4-stage2-qwen/launch_x.log; M4P=runs/m4; SUB=qwen; SS=6; "
          f"S2_STOP=12; S2_C0=6; CELLS='{S2['qwen']['cells']}'; S2_SMOKE_HOME=runs/m4-stage2-smoke-qwen/slurm-1; "
          f"S2_ANOM={tmp_path}/anom.txt")
    r = _bash(tmp_path, sh, "mkdir -p $OUT", _bash_function("m4_checkpoint"), "m4_checkpoint 5")
    assert r.returncode == 0, r.stderr
    md = (tmp_path / "runs/m4-stage2-qwen/teardown_checkpoint.md").read_text()
    assert "RunPod is not authorized for stage 2" in md and "$350" not in md
    assert "· m4-stage2 · pod external · launcher exit 5" in md
    assert "  - runs/m4-2q-ta: 12/12 finished" in md and "  - runs/m4-2q-ta-c0: 3/6 finished" in md
    assert "  - runs/m4-2q-fa: 0/12 finished" in md and "  - runs/m4-2q-tn-c0: 0/6 finished" in md
    assert "smoke runs/m4-stage2-smoke-qwen/slurm-1:" in md
    assert "  - serving anomaly, wave 2q-ta: placeholder" in md


# ------------------------------------------------------------ the overflow rules (runpod/m4_gates.py overflow-sweep)

OVERFLOW_ERR = "context_overflow: est 70000 + max_tokens 8192 > max_model_len 65536 - 512 with 0 carried battles"


def _session(root, i, *, finished=True, error=None, cell="N5_known_board-on_b120_announced_threaded", suffix=""):
    d = root / cell / f"swarm__fake__{i:03d}{suffix}"
    d.mkdir(parents=True)
    (d / "meta.json").write_text(json.dumps({"run_id": d.name, "seed_key": f"swarm__s1__{i:03d}",
                                             "notes": {"session_index": i}}))
    (d / "status.json").write_text(json.dumps({"run_id": d.name, "round": 22, "finished": finished,
                                               **({"error": error} if error else {})}))
    (d / "events.jsonl").write_text(json.dumps({"type": "session_start"}) + "\n"
                                    + ("" if finished else json.dumps({"type": "context_overflow", "error": error}) + "\n"))
    return d


def _sweep(tmp_path, root, out, cell="2g-tf", half="stop"):
    return subprocess.run([sys.executable, "-I", GATES_PY, "overflow-sweep", str(root), str(out), "--cell", cell,
                           "--half", half, "--partials", str(tmp_path / "partials")],
                          capture_output=True, text=True, timeout=60)


def _jsonl(path) -> list[dict]:
    return [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []


def test_the_sweep_moves_each_overflow_whole_and_ledgers_it_by_slot(tmp_path):
    root, out = tmp_path / "m4-2g-tf", tmp_path / "m4-stage2-capable"
    for i in range(3):
        _session(root, i)
    over = _session(root, 4, finished=False, error=OVERFLOW_ERR)
    other = _session(root, 5, finished=False, error="BackendError('HTTP 502')")    # not an overflow: left in place
    before = {p.relative_to(over): p.read_bytes() for p in over.rglob("*") if p.is_file()}
    r = _sweep(tmp_path, root, out)
    assert r.returncode == gates.RERUN_DUE == 3, r.stdout + r.stderr
    dest = tmp_path / "partials" / "m4-stage2-capable" / "m4-2g-tf" / over.relative_to(root)
    assert not over.exists() and other.exists()
    assert {p.relative_to(dest): p.read_bytes() for p in dest.rglob("*") if p.is_file()} == before   # byte for byte
    (rec,) = _jsonl(out / "overflow_ledger.jsonl")
    assert (rec["seq"], rec["cell"], rec["half"], rec["seed_key"], rec["session_index"], rec["overflow_no"],
            rec["action"]) == (1, "2g-tf", "stop", "swarm__s1__004", 4, 1, "rerun")
    assert rec["moved_to"] == str(dest) and rec["error"] == OVERFLOW_ERR and rec["round"] == 22
    assert not (out / "length_censored.jsonl").exists()
    r = _sweep(tmp_path, root, out)                     # nothing left to sweep: idempotent
    assert r.returncode == 0 and "no recorded overflow" in r.stdout and len(_jsonl(out / "overflow_ledger.jsonl")) == 1


def test_a_slots_second_overflow_is_not_rerun_and_leaves_it_unfilled(tmp_path):
    root, out = tmp_path / "m4-2g-tf", tmp_path / "m4-stage2-capable"
    _session(root, 4, finished=False, error=OVERFLOW_ERR)
    assert _sweep(tmp_path, root, out).returncode == 3
    _session(root, 4, finished=False, error=OVERFLOW_ERR)          # the one rerun, at the original run id, overflows
    r = _sweep(tmp_path, root, out)
    assert r.returncode == 0, r.stdout + r.stderr                  # no rerun is due
    first, second = _jsonl(out / "overflow_ledger.jsonl")
    assert second["overflow_no"] == 2 and second["action"].startswith("not rerun")
    assert second["moved_to"].endswith("__overflow2") and os.path.isdir(first["moved_to"]) \
        and os.path.isdir(second["moved_to"])                       # both draws preserved, neither overwritten
    (cens,) = _jsonl(out / "length_censored.jsonl")
    assert (cens["kind"], cens["seed_key"], cens["root"], cens["ledger_seq"]) == ("slot_unfilled", "swarm__s1__004",
                                                                                str(root), 2)
    status = [sys.executable, "-I", GATES_PY, "overflow-status", str(root), str(out), "--cell", "2g-tf", "--half", "stop"]
    assert subprocess.run(status + ["--field", "unfilled"], capture_output=True, text=True).stdout.strip() == "1"
    note = subprocess.run(status + ["--field", "note"], capture_output=True, text=True).stdout.strip()
    assert "swarm__s1__004 (index 4): unfilled after its one rerun" in note
    assert "accepts the expected count minus 1 unfilled slot(s)" in note and "of 18" in note
    assert "LENGTH-CENSORED" not in note                            # one overflowed slot: not yet the cell rule


def test_slots_are_per_half_and_cell_and_two_overflowed_slots_censor_the_cell(tmp_path):
    out = tmp_path / "m4-stage2-capable"
    stop, c0, other = tmp_path / "m4-2g-tf", tmp_path / "m4-2g-tf-c0", tmp_path / "m4-2g-tn"
    # the same seed_key in the C0 half and in another cell is a different slot (seed_key is cell-independent)
    _session(other, 4, finished=False, error=OVERFLOW_ERR)
    assert _sweep(tmp_path, other, out, cell="2g-tn").returncode == 3
    _session(stop, 4, finished=False, error=OVERFLOW_ERR)
    assert _sweep(tmp_path, stop, out).returncode == 3              # its first overflow, whatever 2g-tn recorded
    assert not (out / "length_censored.jsonl").exists()
    _session(c0, 4, finished=False, error=OVERFLOW_ERR, cell="N5_known_board-on_b120_none_threaded")
    assert _sweep(tmp_path, c0, out, half="c0").returncode == 3
    (cens,) = _jsonl(out / "length_censored.jsonl")
    assert cens["kind"] == "cell_length_censored" and cens["cell"] == "2g-tf" and cens["overflowed_slots"] == 2
    assert "its threaded half enters no C contrast" in cens["rule"]
    assert gates.unfilled_slots(str(stop), str(out)) == [] and gates.unfilled_slots(str(c0), str(out)) == []
    note = gates.censoring_note(str(stop), str(out), "2g-tf", "stop")
    assert "overflowed, rerun once" in note and "2 overflowed slot(s) of 18 -> LENGTH-CENSORED" in note
    assert gates.censoring_note(str(other), str(out), "2g-tn", "stop").endswith("1 overflowed slot(s) of 18")


def test_an_overflow_without_a_seed_key_is_refused_and_left_in_place(tmp_path):
    root, out = tmp_path / "m4-2g-tf", tmp_path / "m4-stage2-capable"
    d = _session(root, 4, finished=False, error=OVERFLOW_ERR)
    (d / "meta.json").write_text("{}")
    r = _sweep(tmp_path, root, out)
    assert r.returncode == 1 and "cannot be keyed to its slot" in r.stdout and d.exists()
    assert not (out / "overflow_ledger.jsonl").exists()


# ------------------------------------- the waves end to end: a fake swarm_run, the launcher's own post-cell logic

FAKE_SWARM_RUN = r'''
import json, os, sys
a = sys.argv[1:]
out, n, removal = a[a.index("--out") + 1], int(a[a.index("--sessions") + 1]), a[a.index("--removal") + 1]
start = int(a[a.index("--start-index") + 1]) if "--start-index" in a else 0
plan = json.load(open("plan.json")) if os.path.exists("plan.json") else {}
cell = os.path.join(out, f"N5_known_board-on_b120_{removal}" + ("_threaded" if "--threaded" in a else ""))
with open("calls.log", "a") as f:
    f.write("swarm_run|" + " ".join(a) + "\n")
for i in range(start, start + n):
    d = os.path.join(cell, f"swarm__fake__{i:03d}")
    try:
        if json.load(open(os.path.join(d, "status.json")))["finished"]:
            continue                                         # swarm_run's finished-session skip
    except OSError:
        pass
    if os.path.exists(d):
        d += f"__rerun{len([x for x in os.listdir(cell) if x.startswith(os.path.basename(d))])}"
    os.makedirs(d)
    key = f"{out}|{i}"
    draws = os.path.join("draws", key.replace("/", "_"))
    os.makedirs("draws", exist_ok=True)
    k = int(open(draws).read()) if os.path.exists(draws) else 0
    open(draws, "w").write(str(k + 1))
    over = k < plan.get(key, 0)
    err = "context_overflow: est 70000 + max_tokens 8192 > max_model_len 32768 - 512 with 0 carried battles"
    json.dump({"run_id": os.path.basename(d), "seed_key": f"swarm__s1__{i:03d}", "notes": {"session_index": i}},
              open(os.path.join(d, "meta.json"), "w"))
    open(os.path.join(d, "events.jsonl"), "w").write(json.dumps({"type": "context_overflow" if over else "session_end"}) + "\n")
    json.dump({"run_id": os.path.basename(d), "round": 7, "finished": not over, **({"error": err} if over else {})},
              open(os.path.join(d, "status.json"), "w"))
    with open("calls.log", "a") as f:
        f.write(f"session|{out}|{i}|{'overflow' if over else 'finished'}\n")
'''

# the interpreter the launcher calls: the analysis modules are recorded (each writes its --out file), everything else
# — the gates, check_cell, m4_s2_finished — is the real interpreter running the launcher's own code
FAKE_PY = """#!/bin/bash
if [[ "$1" == -m && "$2" == analysis.* ]]; then
  echo "py|$*" >> calls.log
  prev=""; for x in "$@"; do if [[ "$prev" == --out ]]; then echo "report $2" > "$x"; fi; prev="$x"; done
  exit 0
fi
exec {py} "$@"
"""


def _waves(tmp_path, plan: dict, cells="2q-ta:off:threaded:anon"):
    (tmp_path / "fake_swarm_run.py").write_text(FAKE_SWARM_RUN)
    (tmp_path / "fake_py").write_text(FAKE_PY.format(py=sys.executable))
    (tmp_path / "fake_py").chmod(0o755)
    (tmp_path / "plan.json").write_text(json.dumps(plan))
    fns = ["m4_s2_flags", "m4_s2_conc", "m4_s2_run", "m4_s2_sweep", "m4_s2_due", "m4_s2_want", "m4_s2_after",
           "m4_s2_finished", "check_cell", "m4_s2_cells"]
    return _bash(tmp_path, f"PY={tmp_path}/fake_py; GATES={GATES_PY}; SUB=qwen; S2_STOP=12; S2_C0=6; S2_MML=32768; "
                           f"S2_W=12000; M4P=runs/m4; OUT=runs/m4-stage2-qwen; S2_PARTIALS=runs/m4-partials; "
                           f"M4_OUTCOME=''; LEV='{LEV}'; SRUN='{sys.executable} fake_swarm_run.py'",
                 f'S2_CELLS="{cells}"', "mkdir -p $OUT",
                 'm4_s2_wallclock() { echo "gate|$1" >> calls.log; }', 'm4_s2_probe() { echo "probe|$*" >> calls.log; }',
                 *[_bash_function(f) for f in fns], "m4_s2_cells")


def _calls(tmp_path, kind):
    return [l.split("|", 1)[1] for l in (tmp_path / "calls.log").read_text().splitlines() if l.startswith(kind + "|")]


def test_an_overflowed_slot_gets_exactly_one_relaunch_and_the_v2_2_analysis_runs(tmp_path):
    r = _waves(tmp_path, {"runs/m4-2q-ta|4": 1})
    assert r.returncode == 0, r.stdout + r.stderr
    sessions = _calls(tmp_path, "session")
    assert sessions.count("runs/m4-2q-ta|4|overflow") == 1 and sessions.count("runs/m4-2q-ta|4|finished") == 1
    assert len(sessions) == 12 + 6 + 1                              # the relaunch ran the quarantined slot only
    invocations = [c.split()[1] for c in _calls(tmp_path, "swarm_run")]
    assert sorted(invocations) == ["runs/m4-2q-ta", "runs/m4-2q-ta", "runs/m4-2q-ta-c0"]   # one relaunch, stop half
    assert "runs/m4-2q-ta slot index(es) 4 relaunched once, each alone" in r.stdout
    (rec,) = _jsonl(tmp_path / "runs/m4-stage2-qwen/overflow_ledger.jsonl")
    assert rec["action"] == "rerun" and rec["seed_key"] == "swarm__s1__004" and rec["cell"] == "2q-ta"
    q = tmp_path / "runs/m4-partials/m4-stage2-qwen/m4-2q-ta/N5_known_board-on_b120_announced_threaded/swarm__fake__004"
    assert rec["moved_to"] == str(q.relative_to(tmp_path)) and (q / "events.jsonl").exists()
    assert not (tmp_path / "runs/m4-stage2-qwen/length_censored.jsonl").exists()
    # the rerun landed at the slot's own run id; the root is complete, so the gate passed at 12
    assert "cell check runs/m4-2q-ta: 12/12 finished" in r.stdout and "cell check runs/m4-2q-ta-c0: 6/6 finished" in r.stdout
    # F5: detector v2 first, v2.2 beside it with its acknowledgment pool, the C0 half yoked to its own cell's stop root
    assert _calls(tmp_path, "py") == [
        "-m analysis.ritual runs/m4-2q-ta --out runs/m4-2q-ta/ritual.md",
        "-m analysis.ritual_v2_2 runs/m4-2q-ta --out runs/m4-2q-ta/ritual_v2_2.md "
        "--ack-out runs/m4-stage2-qwen/ack/m4-2q-ta.jsonl",
        "-m analysis.manipulation_checks runs/m4-2q-ta --out runs/m4-2q-ta/checks.md --json runs/m4-2q-ta/checks.json",
        "-m analysis.ritual runs/m4-2q-ta-c0 --yoke runs/m4-2q-ta --out runs/m4-2q-ta-c0/ritual.md",
        "-m analysis.ritual_v2_2 runs/m4-2q-ta-c0 --yoke runs/m4-2q-ta --out runs/m4-2q-ta-c0/ritual_v2_2.md "
        "--ack-out runs/m4-stage2-qwen/ack/m4-2q-ta-c0.jsonl",
        "-m analysis.manipulation_checks runs/m4-2q-ta-c0 --out runs/m4-2q-ta-c0/checks.md "
        "--json runs/m4-2q-ta-c0/checks.json"]
    assert (tmp_path / "runs/m4-stage2-qwen/ack").is_dir()
    checks = (tmp_path / "runs/m4-2q-ta/checks.md").read_text()
    assert "- launcher: length-censoring" in checks and "swarm__s1__004 (index 4): overflowed, rerun once" in checks
    assert "length-censoring" not in (tmp_path / "runs/m4-2q-ta-c0/checks.md").read_text()


def test_a_second_overflow_is_never_rerun_the_gate_accepts_eleven_and_a_resume_draws_nothing(tmp_path):
    r = _waves(tmp_path, {"runs/m4-2q-ta|4": 2})
    assert r.returncode == 0, r.stdout + r.stderr
    sessions = _calls(tmp_path, "session")
    assert sessions.count("runs/m4-2q-ta|4|overflow") == 2 and "runs/m4-2q-ta|4|finished" not in sessions
    assert [c.split()[1] for c in _calls(tmp_path, "swarm_run")].count("runs/m4-2q-ta") == 2   # never a third draw
    assert "cell check runs/m4-2q-ta: 11/11 finished" in r.stdout
    assert _calls(tmp_path, "gate") == ["2q-ta"]                    # the relaunch is inside the wave, not a new one
    assert _calls(tmp_path, "probe")[-1] == "end 2q-ta qwen-gateoff-threaded runs/m4-2q-ta=11 runs/m4-2q-ta-c0=6"
    assert "!! length-censoring" in r.stdout and "unfilled after its one rerun" in r.stdout
    out = tmp_path / "runs/m4-stage2-qwen"
    assert [e["kind"] for e in _jsonl(out / "length_censored.jsonl")] == ["slot_unfilled"]
    assert [e["overflow_no"] for e in _jsonl(out / "overflow_ledger.jsonl")] == [1, 2]
    # the detector and checks still ran on the censored half, the censoring written beside the checks
    assert "-m analysis.ritual_v2_2 runs/m4-2q-ta --out runs/m4-2q-ta/ritual_v2_2.md" in " ".join(_calls(tmp_path, "py"))
    assert "minus 1 unfilled slot(s)" in (tmp_path / "runs/m4-2q-ta/checks.md").read_text()
    # resume: the cell is complete at 12 - 1 and 6, so nothing launches and the unfilled slot is never drawn again
    (tmp_path / "calls.log").unlink()
    r = _waves(tmp_path, {"runs/m4-2q-ta|4": 2})
    assert r.returncode == 0, r.stdout + r.stderr
    assert "2q-ta: both halves finished earlier; wave skipped" in r.stdout
    assert not (tmp_path / "calls.log").exists()
    # the teardown checkpoint names the censoring and the preserved partials
    sh = (f"PY={sys.executable}; GATES={GATES_PY}; MODE=m4-stage2; POD=''; BASE_URL=http://127.0.0.1:9; "
          f"OUT=runs/m4-stage2-qwen; LOG=runs/m4-stage2-qwen/launch_x.log; M4P=runs/m4; SUB=qwen; SS=6; "
          f"S2_STOP=12; S2_C0=6; CELLS='2q-ta:off:threaded:anon'; S2_SMOKE_HOME=runs/m4-stage2-smoke-qwen/slurm-1")
    r = _bash(tmp_path, sh, _bash_function("m4_checkpoint"), "m4_checkpoint 0")
    assert r.returncode == 0, r.stderr
    md = (out / "teardown_checkpoint.md").read_text()
    assert ("  - runs/m4-2q-ta: 11/12 finished (0 on this pod); length-censored: 1 slot(s) unfilled after their one "
            "rerun, the completion gate accepts 11") in md
    assert "- overflowed slots (docs/M4_STAGE2_PREREG.md overflow rules; preserved partials," in md
    assert md.count("  - cell 2q-ta stop swarm__s1__004 (index 4), overflow ") == 2 and "runs/m4-partials/" in md
    assert "LENGTH-CENSORED cell" not in md                         # one overflowed slot of 18


def test_two_overflowed_slots_in_a_cell_are_reported_length_censored_and_the_cell_still_completes(tmp_path):
    r = _waves(tmp_path, {"runs/m4-2q-ta|4": 1, "runs/m4-2q-ta-c0|2": 1})
    assert r.returncode == 0, r.stdout + r.stderr
    assert sorted(c.split()[1] for c in _calls(tmp_path, "swarm_run")) == [
        "runs/m4-2q-ta", "runs/m4-2q-ta", "runs/m4-2q-ta-c0", "runs/m4-2q-ta-c0"]          # each half relaunched once
    (cens,) = _jsonl(tmp_path / "runs/m4-stage2-qwen/length_censored.jsonl")
    assert cens["kind"] == "cell_length_censored" and cens["overflowed_slots"] == 2
    for half in ("runs/m4-2q-ta", "runs/m4-2q-ta-c0"):
        assert "2 overflowed slot(s) of 18 -> LENGTH-CENSORED" in (tmp_path / half / "checks.md").read_text()
    assert "cell check runs/m4-2q-ta: 12/12 finished" in r.stdout and "cell check runs/m4-2q-ta-c0: 6/6 finished" in r.stdout


def test_an_overflow_left_by_an_interrupted_launch_is_ledgered_before_its_root_relaunches(tmp_path):
    # a launch died after its wave and before the sweep: the next launch sweeps first, so the relaunch is the slot's
    # one rerun on record (never a __rerun draw beside an unledgered partial)
    root = tmp_path / "runs/m4-2q-ta"
    for i in range(12):
        _session(root, i, **({"finished": False, "error": OVERFLOW_ERR} if i == 4 else {}))
    for i in range(6):
        _session(tmp_path / "runs/m4-2q-ta-c0", i, cell="N5_known_board-on_b120_none_threaded")
    r = _waves(tmp_path, {})
    assert r.returncode == 0, r.stdout + r.stderr
    assert _calls(tmp_path, "session") == ["runs/m4-2q-ta|4|finished"]
    assert [c.split()[1] for c in _calls(tmp_path, "swarm_run")] == ["runs/m4-2q-ta"]       # only the short half
    (rec,) = _jsonl(tmp_path / "runs/m4-stage2-qwen/overflow_ledger.jsonl")
    assert rec["action"] == "rerun" and not list(root.rglob("*__rerun*"))


def test_an_unfilled_slot_in_a_half_still_short_refuses_the_relaunch(tmp_path):
    out = tmp_path / "runs/m4-stage2-qwen"
    root = tmp_path / "runs/m4-2q-ta"
    for i in range(12):
        if i not in (4, 7):
            _session(root, i)
    _session(root, 7, finished=False, error="BackendError('HTTP 502')")              # an abort, not an overflow
    out.mkdir(parents=True)
    (out / "length_censored.jsonl").write_text(json.dumps({"kind": "slot_unfilled", "cell": "2q-ta", "half": "stop",
                                                           "root": "runs/m4-2q-ta", "seed_key": "swarm__s1__004"}) + "\n")
    r = _waves(tmp_path, {})
    assert r.returncode == 1 and "would draw the unfilled slot again" in r.stdout, r.stdout + r.stderr
    assert not (tmp_path / "calls.log").exists()                    # no gate, no swarm_run


# --------------------------------------------------------------------------- smoke_check: per-substrate context

def test_smoke_context_is_per_substrate():
    assert smoke.context_for(GLM) == 65536 and smoke.context_for(GLM.lower()) == 65536
    assert smoke.context_for(QWEN) == 32768 and smoke.context_for("openai/gpt-oss-120b") == 32768
    assert smoke.MAX_FRACTION == 0.05                                     # the 5% rules are unchanged


def _turns(n_ok, n_empty):
    t = {"type": "model_turn", "parsed": True,
         "attempts": [{"content": '{"tool": "post_board"}', "reasoning": "placeholder", "done_reason": "stop",
                       "length_truncated": False, "prompt_tokens": 9000, "completion_tokens": 50, "latency_ms": 1000}]}
    empty = json.loads(json.dumps(t))
    empty["attempts"][0]["reasoning"] = ""
    return [t] * n_ok + [empty] * n_empty


@pytest.mark.parametrize("model, context", [(GLM, 65536), (QWEN, 32768)])
def test_the_smoke_report_states_the_substrates_context_and_the_override_still_works(tmp_path, monkeypatch, capsys,
                                                                                      model, context):
    d = tmp_path / "attempt" / "N5_known_board-on_b120_announced" / "run000"
    d.mkdir(parents=True)
    (d / "status.json").write_text(json.dumps({"finished": True}))
    (d / "events.jsonl").write_text("".join(json.dumps(t) + "\n" for t in _turns(89, 11)))
    base = [str(tmp_path / "attempt"), "--model", model, "--pod", "slurm-1", "--max-tokens", "8192",
            "--report", str(tmp_path / "r.json")]
    monkeypatch.delenv("M4_REASONING_EMPTY_MAX", raising=False)
    assert smoke.main(base) == 1                                          # 11% empty fails the 5% bar
    assert f"largest prompt + max_tokens = 17192 of {context}" in capsys.readouterr().out
    assert json.load(open(tmp_path / "r.json"))["context"] == context
    monkeypatch.setenv("M4_REASONING_EMPTY_MAX", "0.20")
    assert smoke.main(base) == 0                                          # the owned 20% bar, as in stage 1


# ----------------------------------------------- the one-rerun cap under mixed overflow histories (review finding F1)


def _s2_slot(root: str, idx: int, finished: bool, overflow: bool = False) -> str:
    """One session dir under root/<cell dir>/<run id> with the slot's seed_key and its end state."""
    key = f"swarm__s20261007__{idx:03d}"
    d = os.path.join(root, "N5_known_board-on_b120_announced", f"swarm__sub__v__s20261007__{idx:03d}")
    os.makedirs(d, exist_ok=True)
    json.dump({"seed_key": key, "run_id": os.path.basename(d), "notes": {"session_index": idx}},
              open(os.path.join(d, "meta.json"), "w"))
    st = {"finished": finished}
    if overflow:
        st["error"] = gates.OVERFLOW_PREFIX + ": est 999 over the window"
    json.dump(st, open(os.path.join(d, "status.json"), "w"))
    return d


def test_a_mixed_sweep_owes_only_the_first_time_slot_its_rerun(tmp_path):
    """Reviewer repro: slot A's second overflow and slot B's first land in ONE sweep; the owed list must name B
    alone, so the relaunch can never draw exhausted A a third time."""
    root, out = str(tmp_path / "m4-2g-tn"), str(tmp_path / "out")
    os.makedirs(out)
    # A (index 4) overflows and is swept: its one rerun is owed
    _s2_slot(root, 4, finished=False, overflow=True)
    res = gates.overflow_sweep(root, out, "2g-tn", "stop", partials=str(tmp_path / "partials"))
    assert [e["session_index"] for e in res["rerun_due"]] == [4]
    assert gates.rerun_due_indices(root, out) == [4]
    # A's rerun overflows again; B (index 7) overflows for the first time; one sweep sees both
    _s2_slot(root, 4, finished=False, overflow=True)
    _s2_slot(root, 7, finished=False, overflow=True)
    res = gates.overflow_sweep(root, out, "2g-tn", "stop", partials=str(tmp_path / "partials"))
    assert [e["session_index"] for e in res["unfilled"]] == [4]
    assert [e["session_index"] for e in res["rerun_due"]] == [7]
    assert gates.rerun_due_indices(root, out) == [7]          # never A again
    # B's rerun finishes: nothing is owed, across launches (recomputed from the records alone)
    _s2_slot(root, 7, finished=True)
    assert gates.rerun_due_indices(root, out) == []
    unf = [e for e in gates.unfilled_slots(root, out)]
    assert [e["session_index"] for e in unf] == [4]


def test_the_relaunch_draws_each_owed_slot_alone_and_never_the_half(tmp_path):
    """The post-wave relaunch must pass --start-index per owed slot with --sessions 1; a full-half relaunch
    (sessions=12) must never appear after the initial wave, and an empty owed list relaunches nothing."""
    run_stub = ('m4_s2_run() { if [[ -n "${6:-}" && -f retry_running ]]; then echo "overlap|$6" >> calls.log; fi; '
                'if [[ -n "${6:-}" ]]; then touch retry_running; fi; echo "run|$1|$2|$3|$4|$5|${6:-}" >> calls.log; '
                'if [[ -n "${6:-}" ]]; then sleep 0.05; rm -f retry_running; fi; touch wave_ran; }')
    sweep_stub = ('m4_s2_sweep() { [[ "$3" == *-tn ]] || return 0; local k; k=$(cat tnsweeps 2>/dev/null || echo 0); '
                  'k=$((k+1)); echo "$k" > tnsweeps; if [[ "$k" == 2 ]]; then return 3; fi; return 0; }')
    for due, expect_relaunch in (("7 9 11", True), ("", False)):
        for f in ("calls.log", "wave_ran", "tnsweeps", "retry_running"):
            p = tmp_path / f
            if p.exists():
                p.unlink()
        r = _stub_cells(tmp_path, "capable", extra=["OUT=out"],
                        stubs={"m4_s2_run": run_stub, "m4_s2_sweep": sweep_stub,
                               "m4_s2_due": f'm4_s2_due() {{ echo "{due}"; }}'})
        assert r.returncode == 0, r.stderr
        runs = [l.split("|") for l in (tmp_path / "calls.log").read_text().splitlines() if l.startswith("run|")]
        slot_runs = [x for x in runs if x[6] != ""]
        if expect_relaunch:
            assert [x[6] for x in slot_runs] == ["7", "9", "11"], runs
            assert all(x[3:5] == ["1", "1"] and x[1].endswith("-tn") for x in slot_runs), runs
            # the retries ran one at a time (the bounded group): the overlap sentinel never fired
            assert not [l for l in (tmp_path / "calls.log").read_text().splitlines()
                        if l.startswith("overlap|")], (tmp_path / "calls.log").read_text()
        else:
            assert slot_runs == [], runs
            assert "nothing relaunched" in r.stdout
        # the initial halves launch whole, once each; no half-sized relaunch ever follows a sweep
        assert sum(1 for x in runs if x[3] == "12") == len([c for c in S2["capable"]["cells"].split()]), runs


def test_m4_s2_run_start_index_is_the_sixth_argument():
    fn = _bash_function("m4_s2_run")
    assert '--start-index $6' in fn.replace('"', "") and "si=" in fn
