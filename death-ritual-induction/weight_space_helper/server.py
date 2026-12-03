#!/usr/bin/env python3
"""The helper server: one process holds the model; every session on the machine talks to it.

    python -m weight_space_helper.server --model Qwen/Qwen3-8B --port 8791 --root runs
    python -m weight_space_helper.server --fake --port 8791 --root runs          # no model (plumbing checks)

POST /v1/<method> with a JSON body calls service.<method>(**body) and returns its dict; GET /healthz describes the engine.
It binds to 127.0.0.1 only, and a session may write its records only under --root (a path outside it is refused): the
server takes text and numbers, never code, and nothing a model writes is executed here.
"""
from __future__ import annotations

import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .service import METHODS, HelperService, ServiceConfig


def make_handler(service: HelperService, root: str):
    root_real = os.path.realpath(root)

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):  # quiet: the service keeps the record
            return

        def _send(self, code: int, obj: dict) -> None:
            body = json.dumps(obj, ensure_ascii=False, default=str).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path.rstrip("/") == "/healthz":
                return self._send(200, dict(service.describe(), root=root_real))
            self._send(404, dict(ok=False, code="not_found", error="GET /healthz or POST /v1/<method>"))

        def do_POST(self):
            parts = self.path.strip("/").split("/")
            if len(parts) != 2 or parts[0] != "v1" or parts[1] not in METHODS:
                return self._send(404, dict(ok=False, code="bad_method", error=f"methods: {', '.join(METHODS)}"))
            try:
                kw = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                if not isinstance(kw, dict):
                    raise ValueError("the body must be a JSON object")
            except Exception as e:  # noqa: BLE001
                return self._send(400, dict(ok=False, code="bad_json", error=str(e)[:200]))
            if parts[1] == "open" and kw.get("out_dir"):
                real = os.path.realpath(os.path.join(root_real, kw["out_dir"]) if not os.path.isabs(kw["out_dir"]) else kw["out_dir"])
                if os.path.commonpath([real, root_real]) != root_real:
                    return self._send(400, dict(ok=False, code="bad_out_dir", error="a session's records must lie under the server's --root"))
                kw["out_dir"] = real
            try:
                res = getattr(service, parts[1])(**kw)
            except TypeError as e:
                return self._send(400, dict(ok=False, code="bad_args", error=str(e)[:200]))
            except Exception as e:  # noqa: BLE001 - the server stays up; the caller records the failure
                return self._send(500, dict(ok=False, code="server_error", error=f"{type(e).__name__}: {str(e)[:300]}"))
            if parts[1] == "describe" and isinstance(res, dict):
                res = dict(res, root=root_real)             # so a client can tell whether a session's directory is under it
            self._send(200, res)

    return Handler


def serve(service: HelperService, port: int, root: str, host: str = "127.0.0.1") -> ThreadingHTTPServer:
    os.makedirs(root, exist_ok=True)
    return ThreadingHTTPServer((host, port), make_handler(service, root))


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="Qwen/Qwen3-8B"); ap.add_argument("--revision", default=None, help="pin a commit of the model repository"); ap.add_argument("--device", default="auto"); ap.add_argument("--dtype", default="auto")
    ap.add_argument("--anchor-weight", type=float, default=None, help="teach: weight of the locality term (0 = a plastic helper: lessons may spread)"); ap.add_argument("--self-weight", type=float, default=None)
    ap.add_argument("--rehearse", type=int, default=None, help="teach: how many earlier lessons are protected at each new one"); ap.add_argument("--eval-rotations", type=int, default=4)
    ap.add_argument("--port", type=int, default=8791); ap.add_argument("--root", default="runs", help="sessions may write records only under this directory")
    ap.add_argument("--online", action="store_true", help="allow the model to be downloaded"); ap.add_argument("--fake", action="store_true", help="serve the deterministic fake engine")
    ap.add_argument("--system-prompt", default=None); ap.add_argument("--max-new-tokens", type=int, default=256)
    a = ap.parse_args(argv)
    if a.fake:
        from .fake import FakeEngine
        engine = FakeEngine()
    else:
        from .engine import EngineConfig, HelperEngine
        kw = dict(model_id=a.model, revision=a.revision, device=a.device, dtype=a.dtype, local_files_only=not a.online)
        for flag, key in ((a.anchor_weight, "teach_anchor_weight"), (a.self_weight, "teach_self_weight"), (a.rehearse, "teach_rehearse")):
            if flag is not None:
                kw[key] = flag
        if a.system_prompt is not None:
            kw["system_prompt"] = a.system_prompt
        engine = HelperEngine(EngineConfig(**kw))
    httpd = serve(HelperService(engine, ServiceConfig(ask_max_new_tokens=a.max_new_tokens, eval_rotations=a.eval_rotations)), a.port, a.root)
    print(f"helper server listening on http://127.0.0.1:{a.port} (records under {os.path.realpath(a.root)})", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
