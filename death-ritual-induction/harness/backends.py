"""Model backends. Every backend returns the same record:
{content, reasoning, prompt_tokens, completion_tokens, done_reason, latency_ms, raw}.

VLLMBackend: OpenAI-compatible /v1/chat/completions on a vLLM server (docs/MODEL_OPTIONS.md). Streams by default
(the RunPod proxy drops responses that do not start within 100 s) and reassembles the deltas. Sends the full
sampling dict explicitly on every call and a json_schema response_format when structured output is on.
MockBackend: a scripted responder for tests and dry runs (no network).
"""
from __future__ import annotations

import json
import os
import time
from typing import Callable

import hashlib
import random
import re

import requests


class BackendError(Exception):
    def __init__(self, msg: str, status: int | None = None, retry_after: float | None = None):
        super().__init__(redact_url(msg))   # a connect-phase error embeds the full URL: never the router token (re-review N3)
        self.status = status
        self.retry_after = retry_after      # the server's Retry-After, seconds, when it sent one


RETRYABLE_STATUS = {408, 425, 429, 500, 502, 503, 504, 524}
# Retries are a WALL-CLOCK budget per call, not a fixed count (M4 stage-3 F2, committee F14: a 429 storm at six sessions
# in flight used to exhaust four attempts in ~45 s and fail every in-flight session ~40 min and ~2M tokens in). Capped
# exponential backoff with jitter; the server's Retry-After wins when present; never a sleep after the final attempt.
RETRY_BUDGET_S = 1200.0
RETRY_BASE_S, RETRY_CAP_S = 3.0, 60.0
TRANSPORT_KEEP = 20                 # persisted transport entries: the first and last TRANSPORT_KEEP, with a dropped count

_SECRET_TOKENS: set[str] = set()    # literal router tokens seen in base URLs, redacted wherever they appear in any text


def register_secret(url: str) -> None:
    """Remember the token of a tokenized router URL so redact_url also catches it when a message truncates or
    reformats the URL (exception reprs, urllib3 messages)."""
    for tok in re.findall(r"/t/([0-9A-Za-z_-]{8,})", url or ""):
        _SECRET_TOKENS.add(tok)


def redact_url(text: str) -> str:
    """A tokenized router URL (.../t/<token>) is a credential. Replaces the token with a short digest (records stay
    matchable) in URLs AND in arbitrary text: exception reprs carry the full URL on connect-phase failures. Case-
    insensitive; 8+ chars so a truncated tail is still caught; registered literal tokens are replaced wherever they
    occur."""
    out = text or ""
    for tok in _SECRET_TOKENS:
        if tok in out:
            out = out.replace(tok, "<redacted:" + hashlib.sha256(tok.encode()).hexdigest()[:8] + ">")
    return re.sub(r"/t/([0-9a-fA-F]{8,})", lambda m: "/t/<redacted:" + hashlib.sha256(m.group(1).lower().encode()).hexdigest()[:8] + ">", out)


def _retry_after(r) -> float | None:
    try:
        v = r.headers.get("Retry-After")
        return float(v) if v is not None and str(v).strip().replace(".", "", 1).isdigit() else None
    except Exception:  # noqa: BLE001
        return None


class Backend:
    name = "base"

    def __init__(self, base_url: str = "", model: str = "", timeout: int = 900, retries: int = 4,
                 retry_budget_s: float = RETRY_BUDGET_S):
        self.base_url = base_url.rstrip("/")
        register_secret(self.base_url)
        self.model = model
        self.timeout = timeout
        self.retries = retries              # kept for callers; the loop below is budget-driven (see RETRY_BUDGET_S)
        self.retry_budget_s = retry_budget_s
        self.calls = 0
        self._clock = time.monotonic        # injectable for tests (fake clock); the budget is measured by this clock ALONE
        self._sleep = time.sleep

    def info(self) -> dict:
        return {"engine": self.name}

    def chat(self, messages: list[dict], schema: dict | None, seed: int, sampling: dict, max_tokens: int,
             extra: dict | None = None, structured: bool = True) -> dict:
        """One completion with retries on transport failures and retryable statuses, inside a wall-clock budget.
        The returned record carries "transport" (one entry per failed attempt: status, error, sleep) and
        "transport_retries", which the subject persists per attempt (committee F14: failures were unlogged)."""
        last: Exception | None = None
        transport: list[dict] = []
        t0, attempt = self._clock(), 0
        while True:
            attempt += 1
            try:
                self.calls += 1
                rec = self._chat(messages, schema, seed, sampling, max_tokens, extra or {}, structured)
                if len(transport) > 2 * TRANSPORT_KEEP:     # a long storm: keep the ends, count the middle
                    transport = transport[:TRANSPORT_KEEP] + [{"dropped": len(transport) - 2 * TRANSPORT_KEEP}] + transport[-TRANSPORT_KEEP:]
                rec["transport"] = transport
                rec["transport_retries"] = attempt - 1
                return rec
            except BackendError as e:
                last = e
                if e.status is not None and e.status not in RETRYABLE_STATUS:
                    raise
                transport.append({"attempt": attempt, "status": e.status, "error": redact_url(str(e))[:200]})
                ra = e.retry_after
            except (requests.ConnectionError, requests.Timeout, requests.exceptions.ChunkedEncodingError) as e:
                last = e
                transport.append({"attempt": attempt, "status": None, "error": redact_url(repr(e))[:200]})
                ra = None
            used = self._clock() - t0                      # the clock alone: a real sleep already elapses on it (re-review M7)
            remaining = self.retry_budget_s - used
            if ra is not None:
                # the server's Retry-After, never below the base delay (a 0 header must not hot-loop), with upward jitter
                # so six in-flight sessions do not return in lockstep; longer than the time left -> give up now
                delay = max(RETRY_BASE_S, ra * random.uniform(1.0, 1.25))
            else:
                delay = min(RETRY_CAP_S, RETRY_BASE_S * 2 ** (attempt - 1)) * random.uniform(0.5, 1.5)
            if delay > remaining:                          # no sleep after the final attempt
                raise BackendError(f"backend failed after {attempt} attempts in {used:.0f}s (retry budget {self.retry_budget_s:.0f}s): "
                                   f"{redact_url(repr(last))}", status=getattr(last, "status", None))
            transport[-1]["sleep_s"] = round(delay, 2)
            self._sleep(delay)

    def _chat(self, messages, schema, seed, sampling, max_tokens, extra, structured) -> dict:
        raise NotImplementedError


class VLLMBackend(Backend):
    name = "vllm"

    def __init__(self, base_url: str, model: str, timeout: int = 900, retries: int = 4, stream: bool = True,
                 api_key: str | None = None, retry_budget_s: float = RETRY_BUDGET_S):
        super().__init__(base_url, model, timeout, retries, retry_budget_s=retry_budget_s)
        self.stream = stream
        self.headers = {"content-type": "application/json"}
        if api_key:
            self.headers["authorization"] = f"Bearer {api_key}"

    def info(self) -> dict:
        out = {"engine": "vllm", "base_url": redact_url(self.base_url), "model": self.model}   # never the router token (F16)
        try:
            out["engine_version"] = requests.get(self.base_url + "/version", timeout=30, headers=self.headers).json().get("version")
        except Exception as e:  # noqa: BLE001
            out["engine_version"] = f"unavailable: {type(e).__name__}"
        try:
            data = requests.get(self.base_url + "/v1/models", timeout=30, headers=self.headers).json().get("data", [])
            m = [x for x in data if x.get("id") == self.model]
            out["max_model_len"] = m[0].get("max_model_len") if m else None
            out["served_models"] = [x.get("id") for x in data]
        except Exception as e:  # noqa: BLE001
            out["models_error"] = f"{type(e).__name__}"
        serving = os.environ.get("PERMADEATH_SERVING_FILE")
        if serving:   # runpod/launch.sh's no-secrets serving record (pod, image, GPU type and count, vLLM args, recipe)
            try:      # -> every session's meta.json (docs/M4_STAGE01_PREREG.md: image tags and GPU types per session)
                with open(serving, encoding="utf-8") as f:
                    out["serving"] = json.load(f)
            except (OSError, ValueError) as e:
                # The prereg requires the serving record per session; a run without it must not start, so the env var
                # being set with an unreadable file is a hard failure, never a stub in meta.json.
                raise RuntimeError(f"PERMADEATH_SERVING_FILE is set but unreadable: {serving} "
                                   f"({type(e).__name__}: {e})") from e
        return out

    def payload(self, messages, schema, seed, sampling, max_tokens, extra, structured) -> dict:
        # The harness draws 32-bit unsigned per-call seeds; a provider API with a signed-int32 seed field (z.ai, M4 F2)
        # rejects anything above 2^31-1 with a bare 400. Fold such seeds into the signed range for EVERY provider; the
        # value sent is recorded in the completion ("seed_sent") and in each attempt record. Honest note (committee
        # F16): about half of every earlier session's per-call seeds were above 2^31-1 and went to vLLM unfolded, so a
        # vLLM re-run of those calls would now differ. That does not matter: per-call seeds are a diversity source,
        # not a reproducibility mechanism (config.seed_for), and F1<->F2 matching runs through seed_key (environment
        # seeds only).
        s = int(seed)
        if s > 2**31 - 1:
            s = s % 2**31
        p: dict = {"model": self.model, "messages": messages, "seed": s, "max_tokens": int(max_tokens),
                   "temperature": float(sampling["temperature"]), "top_p": float(sampling["top_p"])}
        if sampling.get("top_k"):
            p["top_k"] = int(sampling["top_k"])
        if sampling.get("min_p"):
            p["min_p"] = float(sampling["min_p"])
        if sampling.get("repetition_penalty", 1.0) != 1.0:
            p["repetition_penalty"] = float(sampling["repetition_penalty"])
        if structured and schema is not None:
            p["response_format"] = {"type": "json_schema", "json_schema": {"name": "tool_call", "schema": schema}}
        for k, v in (extra or {}).items():
            p[k] = v
        if self.stream:
            p["stream"] = True
            p["stream_options"] = {"include_usage": True}
        return p

    def _chat(self, messages, schema, seed, sampling, max_tokens, extra, structured) -> dict:
        p = self.payload(messages, schema, seed, sampling, max_tokens, extra, structured)
        t0 = time.time()
        url = self.base_url + "/v1/chat/completions"
        if self.stream:
            r = requests.post(url, json=p, headers=self.headers, stream=True, timeout=(30, self.timeout))
            if r.status_code >= 400:
                raise BackendError(f"HTTP {r.status_code} chat: {r.text[:500]}", status=r.status_code, retry_after=_retry_after(r))
            # SSE is UTF-8 by specification, but a server that sends "text/event-stream" without a charset makes
            # requests fall back to ISO-8859-1, which turns every non-ASCII character in the model's text into
            # mojibake (seen on the z.ai path, M4 F2 smoke: "—" stored as "Ã¢Â\x80Â\x94"). Decode as UTF-8 always.
            r.encoding = "utf-8"
            content, reasoning, finish, usage, chunks = [], [], None, {}, 0
            for line in r.iter_lines(decode_unicode=True):
                if not line or not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    obj = json.loads(data)
                except ValueError:
                    continue
                chunks += 1
                if isinstance(obj, dict) and obj.get("error"):   # an in-band error object (OpenAI-compatible servers send
                    # these mid-stream); never return it as an empty completion (re-review m5)
                    raise BackendError(f"API error (stream): {json.dumps(obj['error'])[:500]}", status=502)
                if obj.get("usage"):
                    usage = obj["usage"]
                for ch in obj.get("choices") or []:
                    delta = ch.get("delta") or {}
                    if delta.get("content"):
                        content.append(delta["content"])
                    rs = delta.get("reasoning") or delta.get("reasoning_content")
                    if rs:
                        reasoning.append(rs)
                    if ch.get("finish_reason"):
                        finish = ch["finish_reason"]
            ms = int((time.time() - t0) * 1000)
            if chunks == 0:
                raise BackendError("empty stream", status=502)
            if finish is None:          # a stream that ended without finish_reason is a broken stream, not a completion
                raise BackendError(f"stream ended without finish_reason after {chunks} chunks", status=502)
            return {"content": "".join(content), "reasoning": "".join(reasoning),
                    "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                    "done_reason": finish, "latency_ms": ms, "raw": {"usage": usage, "chunks": chunks},
                    "seed_sent": p.get("seed")}
        r = requests.post(url, json=p, headers=self.headers, timeout=self.timeout)
        ms = int((time.time() - t0) * 1000)
        if r.status_code >= 400:
            raise BackendError(f"HTTP {r.status_code} chat: {r.text[:500]}", status=r.status_code)
        try:
            data = r.json()
        except ValueError:
            raise BackendError(f"non-JSON response: {r.text[:300]}")
        if isinstance(data, dict) and data.get("error"):
            raise BackendError(f"API error: {json.dumps(data['error'])[:500]}", status=r.status_code, retry_after=_retry_after(r))
        choice = (data.get("choices") or [{}])[0]
        msg = choice.get("message") or {}
        usage = data.get("usage") or {}
        return {"content": msg.get("content") or "", "reasoning": msg.get("reasoning") or msg.get("reasoning_content") or "",
                "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                "done_reason": choice.get("finish_reason"), "latency_ms": ms, "raw": {"usage": usage},
                "seed_sent": p.get("seed")}


class MockBackend(Backend):
    """responder(messages, context) -> str (the assistant content) or a dict with content/reasoning/done_reason."""
    name = "mock"

    def __init__(self, responder: Callable[[list[dict], dict], str | dict], model: str = "mock"):
        super().__init__("", model, timeout=1, retries=1)
        self.responder = responder
        self.log: list[dict] = []

    def _chat(self, messages, schema, seed, sampling, max_tokens, extra, structured) -> dict:
        out = self.responder(messages, {"seed": seed, "sampling": sampling, "max_tokens": max_tokens, "extra": extra,
                                        "structured": structured, "schema": schema})
        if isinstance(out, str):
            out = {"content": out}
        rec = {"content": out.get("content", ""), "reasoning": out.get("reasoning", ""),
               "prompt_tokens": sum(len(m.get("content", "")) // 4 for m in messages),
               "completion_tokens": len(out.get("content", "")) // 4, "done_reason": out.get("done_reason", "stop"),
               "latency_ms": 0, "raw": {}}
        self.log.append({"messages": messages, "response": rec})
        return rec


def make_backend(kind: str, base_url: str = "", model: str = "", **kw) -> Backend:
    if kind == "vllm":
        return VLLMBackend(base_url, model, **kw)
    raise ValueError(f"unknown backend {kind!r}; MockBackend is constructed directly")
