"""How a habitat reaches the helper: an object with ``call(method, **kw) -> dict`` (the service's methods).

    LocalHelper(service)             in-process (the fake engine in smokes and tests, or a real engine in one process)
    HelperClient("http://127.0.0.1:8791")   the helper server (one loaded model shared by every session on the machine)

A transport failure comes back as ``{"ok": False, "code": "transport", …}``, never as an exception: the habitat turns it
into a result string and a recorded event, and the session goes on.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from .service import METHODS, HelperService, ServiceConfig


class LocalHelper:
    kind = "local"

    def __init__(self, service: HelperService):
        self.service = service

    def call(self, method: str, **kw) -> dict:
        if method not in METHODS:
            return dict(ok=False, code="bad_method", error=f"unknown helper method {method!r}")
        return getattr(self.service, method)(**kw)


class HelperClient:
    kind = "http"

    def __init__(self, base_url: str, timeout_s: float = 1800.0):
        self.base_url, self.timeout_s = base_url.rstrip("/"), timeout_s

    def call(self, method: str, **kw) -> dict:
        if method not in METHODS:
            return dict(ok=False, code="bad_method", error=f"unknown helper method {method!r}")
        req = urllib.request.Request(f"{self.base_url}/v1/{method}", data=json.dumps(kw).encode(), headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_s) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            try:
                return json.loads(e.read().decode())
            except Exception:  # noqa: BLE001
                return dict(ok=False, code="transport", error=f"HTTP {e.code}")
        except Exception as e:  # noqa: BLE001 - a recorded failure, never a crash of the session
            return dict(ok=False, code="transport", error=f"{type(e).__name__}: {str(e)[:200]}")


def record_path(helper, session_dir: str, *parts: str) -> str:
    """Where a session's helper record goes, in the form the helper must be told: an absolute path next to the session
    when the helper runs in this process, or on a server whose --root holds the session; otherwise "<arm>/<run_id>/…"
    under the server's own root (a server on another machine: copy that directory back next to the session after the run)."""
    sess = os.path.abspath(session_dir)
    if getattr(helper, "kind", "") == "local":
        return os.path.join(sess, *parts)
    root = (helper.call("describe") or {}).get("root")
    if not root:                                   # in this process (or a wrapper of such a helper): only a server reports a root
        return os.path.join(sess, *parts)
    r = os.path.realpath(root)
    if os.path.commonpath([os.path.realpath(sess), r]) == r:
        return os.path.join(sess, *parts)
    return os.path.join(os.path.basename(os.path.dirname(sess)), os.path.basename(sess), *parts)


def make_helper(spec: str, fake_defaults: dict | None = None, service_cfg: ServiceConfig | None = None):
    """"fake" -> an in-process fake helper; "http://host:port" -> the helper server."""
    if spec == "fake":
        from .fake import FakeEngine
        return LocalHelper(HelperService(FakeEngine(defaults=fake_defaults), service_cfg))
    if spec.startswith("http://") or spec.startswith("https://"):
        return HelperClient(spec)
    raise ValueError(f"--helper must be 'fake' or the helper server's URL, got {spec!r}")
