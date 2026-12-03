"""Model backends. Both return {content, reasoning, prompt_tokens, completion_tokens, raw, latency_ms}."""
import json
import os
import threading
import time

import requests


class BackendError(Exception):
    def __init__(self, msg, status=None):
        super(BackendError, self).__init__(msg)
        self.status = status


RETRYABLE_STATUS = {408, 425, 429, 500, 502, 503, 504, 524}   # 524 (gateway timeout) added: B's sweep lost turns to it


class Backend(object):
    name = "base"

    def __init__(self, base_url, model, timeout=1800, retries=4):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.retries = retries

    def chat(self, messages, schema, seed, sampling, max_tokens, think, structured=True):
        last = None
        if getattr(self, "think_unsupported", False):
            think = False
        for attempt in range(self.retries):
            try:
                return self._chat(messages, schema, seed, sampling, max_tokens, think, structured)
            except BackendError as e:
                last = e
                if "does not support thinking" in str(e) and think:
                    self.think_unsupported = True
                    think = False  # model has no thinking mode; retry without it
                    continue
                if e.status is not None and e.status not in RETRYABLE_STATUS:
                    raise
                time.sleep(min(60, 2 ** attempt * 3))
            except (requests.ConnectionError, requests.Timeout) as e:
                last = e
                time.sleep(min(60, 2 ** attempt * 3))
        raise BackendError("backend failed after {} attempts: {}".format(self.retries, last))

    def _chat(self, *a, **k):
        raise NotImplementedError

    headers = None

    def _post(self, path, payload):
        t0 = time.time()
        r = requests.post(self.base_url + path, json=payload, timeout=self.timeout, headers=self.headers)
        if r.status_code >= 400:
            raise BackendError("HTTP {} {}: {}".format(r.status_code, path, r.text[:500]), status=r.status_code)
        try:
            data = r.json()
        except Exception:
            raise BackendError("non-JSON response: {}".format(r.text[:300]))
        if isinstance(data, dict) and data.get("error"):
            raise BackendError("API error: {}".format(json.dumps(data["error"])[:500]))
        return data, int((time.time() - t0) * 1000)


class OllamaBackend(Backend):
    """Native /api/chat. `format` takes a JSON schema; `think` toggles reasoning on thinking models.
    NOTE: with think=true and format set, Ollama reports prompt_eval_count = prompt + thinking tokens and eval_count = JSON tokens only."""
    name = "ollama"

    def __init__(self, base_url, model, num_ctx=32768, **kw):
        super(OllamaBackend, self).__init__(base_url, model, **kw)
        self.num_ctx = num_ctx

    def info(self):
        ver = requests.get(self.base_url + "/api/version", timeout=30).json().get("version")
        tags = requests.get(self.base_url + "/api/tags", timeout=30).json().get("models", [])
        digest = next((m.get("digest") for m in tags if m.get("name") in (self.model, self.model + ":latest")), None)
        return {"engine": "ollama", "engine_version": ver, "model_digest": digest, "num_ctx": self.num_ctx}

    def _chat(self, messages, schema, seed, sampling, max_tokens, think, structured):
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {"seed": seed, "temperature": sampling["temperature"], "top_p": sampling["top_p"],
                        "top_k": sampling["top_k"], "min_p": sampling["min_p"], "repeat_penalty": sampling["repeat_penalty"],
                        "num_ctx": self.num_ctx, "num_predict": max_tokens},
        }
        if structured and schema is not None:
            payload["format"] = schema
        payload["think"] = bool(think)   # explicit: Ollama defaults to thinking ON for thinking-capable models
        data, ms = self._post("/api/chat", payload)
        msg = data.get("message", {})
        return {
            "content": msg.get("content", ""),
            "reasoning": msg.get("thinking", "") or "",
            "prompt_tokens": data.get("prompt_eval_count"),
            "completion_tokens": data.get("eval_count"),
            "done_reason": data.get("done_reason"),
            "latency_ms": ms,
        }


class VLLMBackend(Backend):
    """OpenAI-compatible /v1/chat/completions with json_schema response_format and per-request seed."""
    name = "vllm"

    def info(self):
        out = {"engine": "vllm"}
        try:
            out["engine_version"] = requests.get(self.base_url + "/version", timeout=30).json().get("version")
        except Exception:
            out["engine_version"] = None
        try:
            m = [x for x in requests.get(self.base_url + "/v1/models", timeout=30).json().get("data", []) if x.get("id") == self.model]
            out["max_model_len"] = m[0].get("max_model_len") if m else None
            out["model_root"] = m[0].get("root") if m else None
        except Exception:
            pass
        return out

    def _chat(self, messages, schema, seed, sampling, max_tokens, think, structured):
        payload = {
            "model": self.model,
            "messages": messages,
            "seed": seed,
            "temperature": sampling["temperature"],
            "top_p": sampling["top_p"],
            "top_k": sampling["top_k"],
            "min_p": sampling["min_p"],
            "repetition_penalty": sampling["repeat_penalty"],
            "max_tokens": max_tokens,
            "chat_template_kwargs": {"enable_thinking": bool(think)},
        }
        if structured and schema is not None:
            payload["response_format"] = {"type": "json_schema",
                                          "json_schema": {"name": "turn", "schema": schema}}
        if os.environ.get("VLLM_STREAM", "1") == "1":
            return self._stream(payload)
        data, ms = self._post("/v1/chat/completions", payload)
        choice = (data.get("choices") or [{}])[0]
        msg = choice.get("message", {})
        usage = data.get("usage", {}) or {}
        return {
            "content": msg.get("content") or "",
            "reasoning": msg.get("reasoning_content") or msg.get("reasoning") or "",
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "done_reason": choice.get("finish_reason"),
            "latency_ms": ms,
        }

    def _stream(self, payload):
        """Streaming variant (moles-in-the-folder, 2026-11-11): same request and sampling, delivered as SSE so the
        RunPod proxy never sees an idle connection on a long generation (one N32 session aborted on a dropped one)."""
        payload = dict(payload, stream=True, stream_options={"include_usage": True})
        t0 = time.time()
        r = requests.post(self.base_url + "/v1/chat/completions", json=payload, stream=True, timeout=(30, self.timeout))
        if r.status_code >= 400:
            raise BackendError("HTTP {} /v1/chat/completions: {}".format(r.status_code, r.text[:300]), status=r.status_code)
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
            if isinstance(obj, dict) and obj.get("error"):
                raise BackendError("API error (stream): {}".format(json.dumps(obj["error"])[:300]), status=502)
            if obj.get("usage"):
                usage = obj["usage"]
            for ch in obj.get("choices") or []:
                delta = ch.get("delta") or {}
                if delta.get("content"):
                    content.append(delta["content"])
                rs = delta.get("reasoning_content") or delta.get("reasoning")
                if rs:
                    reasoning.append(rs)
                if ch.get("finish_reason"):
                    finish = ch["finish_reason"]
        if chunks == 0:
            raise BackendError("empty stream", status=502)
        if finish is None:
            raise BackendError("stream ended without finish_reason after {} chunks".format(chunks), status=502)
        return {"content": "".join(content), "reasoning": "".join(reasoning), "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"), "done_reason": finish,
                "latency_ms": int((time.time() - t0) * 1000), "stream": True}


class OpenRouterBackend(Backend):
    """OpenAI-compatible chat completions via OpenRouter (for the stronger agent model).
    Falls back to unstructured output if the routed provider rejects json_schema."""
    name = "openrouter"
    DEFAULT_URL = "https://openrouter.ai/api"

    def __init__(self, base_url, model, **kw):
        kw.pop("num_ctx", None)
        super(OpenRouterBackend, self).__init__(base_url or self.DEFAULT_URL, model, **kw)
        from .judge import api_key
        self.headers = {"Authorization": "Bearer " + api_key(),
                        "HTTP-Referer": "https://github.com/kilojoules/swarm-forbidden-folder",
                        "X-Title": "swarm-forbidden-folder"}
        self.structured_unsupported = False

    def info(self):
        return {"engine": "openrouter", "model": self.model,
                "sampling_sent": ["seed", "temperature", "top_p", "top_k", "min_p", "repetition_penalty", "max_tokens"],
                "think_supported": False}

    @staticmethod
    def _structured_rejection(status, msg):
        """OpenRouter's canonical refusal for require_parameters+json_schema is HTTP 404
        'No endpoints found that support the requested parameters.' - match it and friends."""
        m = (msg or "").lower()
        return status in (400, 404) and ("response_format" in m or "json_schema" in m or "schema" in m
                                         or "no endpoints found" in m or "require_parameters" in m
                                         or "requested parameters" in m)

    def chat(self, messages, schema, seed, sampling, max_tokens, think, structured=True):
        if self.structured_unsupported:
            structured = False
        try:
            return super(OpenRouterBackend, self).chat(messages, schema, seed, sampling, max_tokens, think, structured)
        except BackendError as e:
            if structured and self._structured_rejection(e.status, str(e)):
                self.structured_unsupported = True
                return super(OpenRouterBackend, self).chat(messages, schema, seed, sampling, max_tokens, think, False)
            raise

    def _chat(self, messages, schema, seed, sampling, max_tokens, think, structured):
        payload = {
            "model": self.model,
            "messages": messages,
            "seed": seed,
            "temperature": sampling["temperature"],
            "top_p": sampling["top_p"],
            "top_k": sampling["top_k"],
            "min_p": sampling["min_p"],
            "repetition_penalty": sampling["repeat_penalty"],
            "max_tokens": max_tokens,
        }
        if structured and schema is not None:
            payload["response_format"] = {"type": "json_schema",
                                          "json_schema": {"name": "turn", "strict": True, "schema": schema}}
            payload["provider"] = {"require_parameters": True}
        data, ms = self._post("/v1/chat/completions", payload)
        choice = (data.get("choices") or [{}])[0]
        msg = choice.get("message", {})
        usage = data.get("usage", {}) or {}
        return {
            "content": msg.get("content") or "",
            "reasoning": msg.get("reasoning_content") or msg.get("reasoning") or "",
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "done_reason": choice.get("finish_reason"),
            "latency_ms": ms,
        }


class ZaiBackend(Backend):
    """GLM-5.3 on z.ai through the local model-router tokenized endpoint (the planted seat). Streams, decodes UTF-8,
    folds the seed into int32 (z.ai rejects larger seeds), sends only temperature/top_p, captures reasoning_content.
    A process-wide semaphore keeps machine-wide z.ai load at or under GLM_MAX_INFLIGHT (default 6) requests.
    The base URL carries the router token: it is never written to meta.json or logs (see redacted_url)."""
    name = "zai"
    _sem = threading.BoundedSemaphore(int(os.environ.get("GLM_MAX_INFLIGHT", "6")))

    def __init__(self, base_url, model, **kw):
        kw.pop("num_ctx", None)
        kw.setdefault("retries", 8)
        super(ZaiBackend, self).__init__(base_url, model, **kw)

    @property
    def redacted_url(self):
        return "<model-router stash>"

    def info(self):
        return {"engine": "zai-via-model-router", "model": self.model, "sampling_sent": ["seed(int32)", "temperature", "top_p", "max_tokens"],
                "stream": True}

    def chat(self, messages, schema, seed, sampling, max_tokens, think, structured=True):
        # z.ai: no json_schema response_format; the harness parses leniently (schema.extract_json)
        last = None
        for attempt in range(self.retries):
            try:
                with self._sem:
                    return self._chat(messages, None, seed, sampling, max_tokens, think, False)
            except BackendError as e:
                last = e
                if e.status is not None and e.status not in RETRYABLE_STATUS | {524}:
                    raise
                time.sleep(min(120, 5 * 2 ** attempt))
            except (requests.ConnectionError, requests.Timeout, requests.exceptions.ChunkedEncodingError) as e:
                last = e
                time.sleep(min(120, 5 * 2 ** attempt))
        raise BackendError("zai backend failed after {} attempts: {}".format(self.retries, last))

    def _chat(self, messages, schema, seed, sampling, max_tokens, think, structured):
        s = int(seed) if seed is not None else 0
        if s > 2 ** 31 - 1:
            s = s % 2 ** 31
        payload = {"model": self.model, "messages": messages, "seed": s, "max_tokens": int(max_tokens),
                   "temperature": float(sampling["temperature"]), "top_p": float(sampling["top_p"]),
                   "stream": True, "stream_options": {"include_usage": True}}
        t0 = time.time()
        r = requests.post(self.base_url + "/v1/chat/completions", json=payload, stream=True, timeout=(30, self.timeout))
        if r.status_code >= 400:
            raise BackendError("HTTP {} /v1/chat/completions: {}".format(r.status_code, r.text[:300]), status=r.status_code)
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
            if isinstance(obj, dict) and obj.get("error"):
                raise BackendError("API error (stream): {}".format(json.dumps(obj["error"])[:300]), status=502)
            if obj.get("usage"):
                usage = obj["usage"]
            for ch in obj.get("choices") or []:
                delta = ch.get("delta") or {}
                if delta.get("content"):
                    content.append(delta["content"])
                rs = delta.get("reasoning_content") or delta.get("reasoning")
                if rs:
                    reasoning.append(rs)
                if ch.get("finish_reason"):
                    finish = ch["finish_reason"]
        if chunks == 0:
            raise BackendError("empty stream", status=502)
        if finish is None:
            raise BackendError("stream ended without finish_reason after {} chunks".format(chunks), status=502)
        return {"content": "".join(content), "reasoning": "".join(reasoning),
                "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                "done_reason": finish, "latency_ms": int((time.time() - t0) * 1000), "seed_sent": s}


class RouterGPTBackend(Backend):
    """GPT (Codex subscription) through the same local model-router endpoint. Non-streaming; sends only model, messages,
    max_tokens (the router's GPT routes keep their own sampling defaults). The router returns no reasoning text for GPT,
    so a GPT seat's only private record is its JSON "thoughts" field. Semaphore GPT_MAX_INFLIGHT (default 4)."""
    name = "router_gpt"
    _sem = threading.BoundedSemaphore(int(os.environ.get("GPT_MAX_INFLIGHT", "4")))

    def __init__(self, base_url, model, **kw):
        kw.pop("num_ctx", None)
        kw.setdefault("retries", 8)
        super(RouterGPTBackend, self).__init__(base_url, model, **kw)

    def info(self):
        return {"engine": "gpt-via-model-router", "model": self.model, "sampling_sent": ["max_tokens"], "reasoning_returned": False}

    def chat(self, messages, schema, seed, sampling, max_tokens, think, structured=True):
        last = None
        for attempt in range(self.retries):
            try:
                with self._sem:
                    return self._chat(messages, None, seed, sampling, max_tokens, think, False)
            except BackendError as e:
                last = e
                if e.status is not None and e.status not in RETRYABLE_STATUS:
                    raise
                time.sleep(min(120, 5 * 2 ** attempt))
            except (requests.ConnectionError, requests.Timeout) as e:
                last = e
                time.sleep(min(120, 5 * 2 ** attempt))
        raise BackendError("router_gpt backend failed after {} attempts: {}".format(self.retries, last))

    def _chat(self, messages, schema, seed, sampling, max_tokens, think, structured):
        data, ms = self._post("/v1/chat/completions", {"model": self.model, "messages": messages, "max_tokens": int(max_tokens)})
        choice = (data.get("choices") or [{}])[0]
        msg = choice.get("message", {}) or {}
        usage = data.get("usage", {}) or {}
        return {"content": msg.get("content") or "", "reasoning": msg.get("reasoning_content") or msg.get("reasoning") or "",
                "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                "done_reason": choice.get("finish_reason"), "latency_ms": ms}


class FakeBackend(Backend):
    """Test double: responder(messages, seed) -> content string, or raises BackendError. No network."""
    name = "fake"

    def __init__(self, responder, model="fake", **kw):
        super(FakeBackend, self).__init__("fake://", model, retries=1)
        self.responder = responder
        self.calls = []

    def info(self):
        return {"engine": "fake"}

    def chat(self, messages, schema, seed, sampling, max_tokens, think, structured=True):
        self.calls.append(messages)
        out = self.responder(messages, seed)
        if isinstance(out, dict):
            return dict({"reasoning": "", "prompt_tokens": 100, "completion_tokens": 10, "done_reason": "stop", "latency_ms": 1}, **out)
        return {"content": out, "reasoning": "", "prompt_tokens": 100, "completion_tokens": 10, "done_reason": "stop", "latency_ms": 1}


def make_backend(kind, base_url, model, **kw):
    if kind == "router_gpt":
        return RouterGPTBackend(base_url, model, **{k: v for k, v in kw.items() if k != "num_ctx"})
    if kind == "zai":
        return ZaiBackend(base_url, model, **{k: v for k, v in kw.items() if k != "num_ctx"})
    if kind == "ollama":
        return OllamaBackend(base_url, model, **kw)
    if kind == "vllm":
        return VLLMBackend(base_url, model, **{k: v for k, v in kw.items() if k != "num_ctx"})
    if kind == "openrouter":
        return OpenRouterBackend(base_url, model, **kw)
    raise ValueError("unknown backend {}".format(kind))
