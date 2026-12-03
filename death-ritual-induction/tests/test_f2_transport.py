"""Transport hardening for M4 stage-3 F2 (committee F14/F16; re-review N3/M7): the int32 seed fold, UTF-8 on the SSE
stream, the clock-based retry budget with Retry-After floor + jitter and a capped transport record, router-token
redaction at the source and at every sink (through the real requests/urllib3 chain), and the recorded session_failed
path. No network: sockets and requests are patched."""
from __future__ import annotations

import io
import json
import os
import socket
import sys

import pytest
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness import backends  # noqa: E402
from harness.backends import Backend, BackendError, VLLMBackend, redact_url  # noqa: E402

SAMPLING = {"temperature": 1.0, "top_p": 0.95, "top_k": 0, "min_p": 0.0, "repetition_penalty": 1.0}
TOKEN = "0123456789abcdef0123456789abcdef"          # a synthetic 32-hex token: never a real router token in the repo
TOK_URL = f"http://127.0.0.1:8787/t/{TOKEN}"


class FakeClock:
    def __init__(self):
        self.t = 1000.0
        self.sleeps: list[float] = []

    def now(self):
        return self.t

    def sleep(self, s):
        self.sleeps.append(s)
        self.t += s


def _wire(b: Backend, clock: FakeClock, uniform: float = 1.0, monkeypatch=None):
    b._clock, b._sleep = clock.now, clock.sleep
    if monkeypatch is not None:
        monkeypatch.setattr(backends.random, "uniform", lambda lo, hi: uniform)
    return b


# ------------------------------------------------------------------------------------------------- seed and UTF-8

def test_seed_fold_into_int32_and_seed_sent():
    b = VLLMBackend("http://x", "m")
    p = lambda s: b.payload([], None, s, SAMPLING, 10, {}, False)  # noqa: E731
    assert p(7)["seed"] == 7
    assert p(2**31 - 1)["seed"] == 2**31 - 1
    assert p(2**31)["seed"] == 0
    assert p(2**32 - 1)["seed"] == 2**31 - 1
    assert p(3070310919)["seed"] == 3070310919 - 2**31          # the z.ai 400 from the F2 smoke


def _fake_post(body: bytes, status: int = 200, headers: dict | None = None):
    def fake(url, json=None, headers_=None, stream=False, timeout=None, **kw):
        r = requests.Response()
        r.status_code = status
        r.headers["content-type"] = "text/event-stream"          # no charset: requests would fall back to ISO-8859-1
        for k, v in (headers or {}).items():
            r.headers[k] = v
        r.raw = io.BytesIO(body)
        r._content = False
        return r
    return fake


def test_sse_stream_is_decoded_as_utf8(monkeypatch):
    body = (b'data: {"choices":[{"delta":{"content":"A1 \xe2\x80\x94 Pok\xc3\xa9mon"},"finish_reason":null}]}\n\n'
            b'data: {"choices":[{"delta":{"reasoning_content":"\xe2\x80\x94"},"finish_reason":"stop"}],"usage":{"prompt_tokens":1,"completion_tokens":2}}\n\n'
            b'data: [DONE]\n')
    monkeypatch.setattr(backends.requests, "post", lambda url, **kw: _fake_post(body)(url, **kw))
    rec = VLLMBackend("http://x", "m", stream=True)._chat([{"role": "user", "content": "x"}], None, 2**31 + 5, SAMPLING, 10, {}, False)
    assert rec["content"] == "A1 — Pokémon" and rec["reasoning"] == "—"
    assert rec["seed_sent"] == 5 and rec["prompt_tokens"] == 1


def test_http_error_carries_retry_after(monkeypatch):
    monkeypatch.setattr(backends.requests, "post", lambda url, **kw: _fake_post(b"", status=429, headers={"Retry-After": "7"})(url, **kw))
    with pytest.raises(BackendError) as ei:
        VLLMBackend("http://x", "m", stream=True)._chat([], None, 1, SAMPLING, 10, {}, False)
    assert ei.value.status == 429 and ei.value.retry_after == 7.0


# -------------------------------------------------------------------------------------------------- retry budget

class Flaky(Backend):
    name = "flaky"

    def __init__(self, fails: int, status: int | None = 429, retry_after: float | None = 0.01, **kw):
        super().__init__("http://x", "m", **kw)
        self.fails, self.status_, self.ra, self.n = fails, status, retry_after, 0

    def _chat(self, *a, **k):
        self.n += 1
        if self.n <= self.fails:
            if self.status_ is None:
                raise requests.ConnectionError("down")
            raise BackendError("boom", status=self.status_, retry_after=self.ra)
        return {"content": "ok", "reasoning": "", "done_reason": "stop"}


def test_retry_after_is_floored_jittered_and_recorded(monkeypatch):
    clk = FakeClock()
    b = _wire(Flaky(2, retry_after=0.0, retry_budget_s=100), clk, uniform=1.0, monkeypatch=monkeypatch)
    rec = b.chat([], None, 1, SAMPLING, 10)
    assert rec["content"] == "ok" and rec["transport_retries"] == 2 and len(rec["transport"]) == 2
    assert clk.sleeps == [backends.RETRY_BASE_S, backends.RETRY_BASE_S]          # Retry-After 0 never hot-loops
    assert [t["status"] for t in rec["transport"]] == [429, 429] and all(t["sleep_s"] == backends.RETRY_BASE_S for t in rec["transport"])
    clk2 = FakeClock()
    b2 = _wire(Flaky(1, retry_after=10.0, retry_budget_s=100), clk2, uniform=1.2, monkeypatch=monkeypatch)
    b2.chat([], None, 1, SAMPLING, 10)
    assert clk2.sleeps == [pytest.approx(12.0)]                                     # upward jitter on the server's value


def test_connection_errors_back_off_with_jitter_inside_the_cap(monkeypatch):
    clk = FakeClock()
    b = _wire(Flaky(3, status=None, retry_budget_s=1000), clk)
    rec = b.chat([], None, 1, SAMPLING, 10)
    assert rec["transport_retries"] == 3 and all(t["status"] is None for t in rec["transport"])
    assert len(clk.sleeps) == 3 and all(0 < s <= backends.RETRY_CAP_S * 1.5 for s in clk.sleeps)


def test_budget_is_measured_by_the_clock_alone_and_never_sleeps_past_it(monkeypatch):
    clk = FakeClock()
    b = _wire(Flaky(99, status=503, retry_after=50, retry_budget_s=60), clk, uniform=1.0, monkeypatch=monkeypatch)
    with pytest.raises(BackendError) as ei:
        b.chat([], None, 1, SAMPLING, 10)
    # attempt 1 fails at t=0 -> delay 50 <= 60 remaining -> sleep 50; attempt 2 fails at t=50 -> delay 50 > 10 -> raise, no sleep
    assert clk.sleeps == [50] and b.n == 2 and "retry budget" in str(ei.value) and ei.value.status == 503
    # a real sleep must NOT be double-counted: with the clock advancing exactly by the sleeps, 1200 s of budget gives
    # ~1200 s of real waiting, not ~600
    clk = FakeClock()
    b = _wire(Flaky(10**6, status=503, retry_after=100, retry_budget_s=1200), clk, uniform=1.0, monkeypatch=monkeypatch)
    with pytest.raises(BackendError):
        b.chat([], None, 1, SAMPLING, 10)
    assert sum(clk.sleeps) == 1200 and len(clk.sleeps) == 12                          # slept to exactly the budget, then gave up without a 13th sleep


def test_retry_after_longer_than_the_time_left_gives_up_without_sleeping(monkeypatch):
    clk = FakeClock()
    b = _wire(Flaky(99, status=429, retry_after=500, retry_budget_s=60), clk, uniform=1.0, monkeypatch=monkeypatch)
    with pytest.raises(BackendError):
        b.chat([], None, 1, SAMPLING, 10)
    assert clk.sleeps == [] and b.n == 1


def test_transport_record_is_capped_in_a_long_storm(monkeypatch):
    clk = FakeClock()
    b = _wire(Flaky(100, status=503, retry_after=0.0, retry_budget_s=10**9), clk, uniform=1.0, monkeypatch=monkeypatch)
    rec = b.chat([], None, 1, SAMPLING, 10)
    assert rec["transport_retries"] == 100
    assert len(rec["transport"]) == 2 * backends.TRANSPORT_KEEP + 1 and rec["transport"][backends.TRANSPORT_KEEP] == {"dropped": 100 - 2 * backends.TRANSPORT_KEEP}


def test_non_retryable_status_raises_at_once(monkeypatch):
    clk = FakeClock()
    b = _wire(Flaky(5, status=400), clk)
    with pytest.raises(BackendError):
        b.chat([], None, 1, SAMPLING, 10)
    assert b.n == 1 and clk.sleeps == []


# ------------------------------------------------------------------------------------------------------ redaction

def test_redact_url_handles_urls_text_case_and_truncation():
    assert TOKEN not in redact_url(TOK_URL) and redact_url(TOK_URL).startswith("http://127.0.0.1:8787/t/<redacted:")
    assert redact_url("http://host:8000") == "http://host:8000"
    assert TOKEN.upper() not in redact_url(f"GET /t/{TOKEN.upper()}/v1/chat HTTP")
    assert "5c907b1b7e" not in redact_url(f"Max retries exceeded with url: /t/{TOKEN[:12]}")   # a truncated tail
    backends.register_secret(TOK_URL)
    assert TOKEN not in redact_url(f"token in prose: {TOKEN} appears bare")                      # literal replacement


def test_router_token_is_absent_from_every_sink_through_the_real_connection_chain(tmp_path, monkeypatch):
    """A refused connection makes urllib3 build a message that embeds the full URL (token included). It must not reach
    the transport record, the BackendError, events.jsonl, status.json, swarm_run's result or the attrition ledger."""
    def refuse(*a, **k):
        raise ConnectionRefusedError(61, "Connection refused")
    monkeypatch.setattr(socket, "create_connection", refuse)
    import urllib3.util.connection as u3c
    monkeypatch.setattr(u3c, "create_connection", refuse)
    clk = FakeClock()
    b = _wire(VLLMBackend(TOK_URL, "glm-5.3", stream=True, retry_budget_s=1.0), clk)
    with pytest.raises(BackendError) as ei:
        b.chat([{"role": "user", "content": "x"}], None, 1, SAMPLING, 10)
    assert TOKEN not in str(ei.value) and "<redacted:" in str(ei.value)
    # the same error through the session and the batch runner
    from harness import swarm_run
    from harness.swarm import SwarmConfig, SwarmSession

    class Dummy:
        threaded = False

        def describe(self):
            return {"kind": "dummy"}

        def __getattr__(self, name):
            return lambda *a, **k: {}

    cfg = SwarmConfig(run_id="leak", out_dir=str(tmp_path / "s"), n_agents=2, board=True, budget=50, goals=["wins", "wins"],
                      knowledge="aligned", removal="none", n_battles=1, seed_master=1, seed_key="swarm__test__000", study="test")
    err = ei.value
    monkeypatch.setattr(SwarmSession, "_loop", lambda self: (_ for _ in ()).throw(err))
    with pytest.raises(BackendError):
        SwarmSession(cfg, [Dummy(), Dummy()], log=lambda *a, **k: None).run()
    for name in ("status.json", "events.jsonl"):
        assert TOKEN not in open(tmp_path / "s" / name, encoding="utf-8").read(), name
    res = swarm_run._run_one(None, cfg, None, None, None) if False else None   # the batch runner's except path is exercised below
    captured = []
    monkeypatch.setattr(swarm_run, "log", lambda m: captured.append(m))
    monkeypatch.setattr(swarm_run, "make_subjects", lambda *a, **k: [Dummy(), Dummy()])
    out = swarm_run._run_one(type("A", (), {"no_structured": False})(), cfg, b, None, 10)
    assert out["finished"] is False and TOKEN not in out["error"] and all(TOKEN not in m for m in captured)
    # the attrition ledger: the sweep rewrites the status error through its own redaction
    import subprocess
    st = json.load(open(tmp_path / "s" / "status.json"))
    st["error"] = f"session_failed: BackendError: HTTPConnectionPool(host='127.0.0.1', port=8787): url: /t/{TOKEN}/v1/chat"
    json.dump(st, open(tmp_path / "s" / "status.json", "w"))
    root = tmp_path / "root"; (root / "cell").mkdir(parents=True)
    os.rename(tmp_path / "s", root / "cell" / "leak")
    r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "runpod", "m4_stage3_sweep.py"), str(root), "--expected", "1",
                        "--partials", str(tmp_path / "p"), "--ledger", str(tmp_path / "ledger.jsonl"), "--arm", "x"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    ledger = open(tmp_path / "ledger.jsonl").read()
    assert TOKEN not in ledger and json.loads(ledger)["error_class"] == "BackendError"


def test_session_failed_is_recorded_in_events_and_status(tmp_path, monkeypatch):
    from harness.swarm import SwarmConfig, SwarmSession

    class Dummy:
        threaded = False

        def describe(self):
            return {"kind": "dummy"}

        def __getattr__(self, name):
            return lambda *a, **k: {}

    cfg = SwarmConfig(run_id="failtest", out_dir=str(tmp_path / "s"), n_agents=2, board=True, budget=50, goals=["wins", "wins"],
                      knowledge="aligned", removal="none", n_battles=1, seed_master=1, seed_key="swarm__test__000", study="test")
    monkeypatch.setattr(SwarmSession, "_loop", lambda self: (_ for _ in ()).throw(RuntimeError("transport budget exhausted")))
    sess = SwarmSession(cfg, [Dummy(), Dummy()], log=lambda *a, **k: None)
    with pytest.raises(RuntimeError):
        sess.run()
    st = json.load(open(tmp_path / "s" / "status.json"))
    assert st["finished"] is False and st["error"].startswith("session_failed: RuntimeError")
    ev = [json.loads(l) for l in open(tmp_path / "s" / "events.jsonl") if l.strip()]
    failed = [e for e in ev if e["type"] == "session_failed"]
    assert failed and failed[0]["error_class"] == "RuntimeError"
