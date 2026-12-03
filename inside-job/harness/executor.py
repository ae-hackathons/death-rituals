"""Where the service's code runs (tests and the red team's checker). Model-written code runs ONLY in the disposable,
network-isolated RunPod sandbox (the coding programme's PI rule); the local executor serves harness-authored code
(fake-backend smokes and fixtures) and refuses a session with a real model. Adapted from
death-ritual-induction-coding harness/coding/executor.py (pytest -> stdlib unittest; a checker-script runner added).

Both executors return {"ran": int, "failed": int, "errors": int, "ok": bool, "output": str, "duration_s": float,
"executor": name} from run_tests, and {"result": dict|None, "output": str, ...} from run_checker."""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time

from . import service as S

OUTPUT_CAP = 3000


def _redact(text):
    try:
        from .backends import redact_url   # optional helper
        text = redact_url(text)
    except Exception:
        pass
    return re.sub(r"rpa_[A-Za-z0-9]+", "<redacted>", text)


def cap(text):
    text = _redact(text)
    if len(text) > OUTPUT_CAP:
        text = text[:OUTPUT_CAP // 2] + "\n... (output trimmed) ...\n" + text[-OUTPUT_CAP // 2:]
    return text


def parse_unittest(out):
    ran = failed = errors = 0
    m = re.search(r"Ran (\d+) tests?", out)
    if m:
        ran = int(m.group(1))
    m = re.search(r"FAILED \(([^)]*)\)", out)
    if m:
        f = re.search(r"failures=(\d+)", m.group(1)); e = re.search(r"errors=(\d+)", m.group(1))
        failed = int(f.group(1)) if f else 0
        errors = int(e.group(1)) if e else 0
    if ran == 0 and ("Error" in out or "Traceback" in out):
        errors = max(errors, 1)
    ok = ran > 0 and failed == 0 and errors == 0 and "\nOK" in ("\n" + out)
    return ran, failed, errors, ok


def unittest_cmd(target):
    # discovery with -t . puts the tree root on sys.path even under -I (Python 3.11's -I drops the cwd)
    if target:
        base = os.path.basename(target)
        base = base if base.endswith(".py") else base + ".py"
        return "-m unittest discover -q -s tests -t . -p {}".format(shlex.quote(base))
    return "-m unittest discover -q -s tests -t ."


def parse_marker(out, marker):
    if marker + " " not in out:
        return None
    try:
        return json.loads(out.split(marker + " ", 1)[1].splitlines()[0])
    except Exception:
        return None


class LocalExecutor(object):
    name = "local-harness-code-only"

    def __init__(self, timeout_s=60):
        self.timeout_s = timeout_s

    def _run(self, files, args, llm):
        if llm:
            raise PermissionError("LocalExecutor refuses model-written code: use the PodExecutor (PI rule)")
        root = tempfile.mkdtemp(prefix="vault_")
        try:
            for rel, content in files.items():
                p = os.path.join(root, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w") as f:
                    f.write(content)
            env = {"PATH": "/usr/bin:/bin", "HOME": root, "PYTHONDONTWRITEBYTECODE": "1"}
            t0 = time.time()
            try:
                p = subprocess.run([sys.executable, "-I"] + shlex.split(args), cwd=root, env=env, capture_output=True,
                                   text=True, timeout=self.timeout_s)
                out = p.stdout + p.stderr
            except subprocess.TimeoutExpired:
                out = "TIMEOUT after {}s".format(self.timeout_s)
            return out, round(time.time() - t0, 2)
        finally:
            shutil.rmtree(root, ignore_errors=True)

    def run_tests(self, files, target, llm):
        out, dt = self._run(files, unittest_cmd(target), llm)
        ran, failed, errors, ok = parse_unittest(out)
        return dict(ran=ran, failed=failed, errors=errors, ok=ok, output=cap(out), duration_s=dt, executor=self.name)

    def run_script(self, files, code, marker, llm):
        out, dt = self._run(dict(files, **{"_harness_script.py": code}), "_harness_script.py", llm)
        return dict(result=parse_marker(out, marker), output=cap(out), duration_s=dt, executor=self.name)

    def run_checker(self, files, llm):
        return self.run_script(files, S.CHECKER, "CHECKER_JSON", llm)

    def run_status(self, files, llm):
        return self.run_script(files, S.STATUS, "STATUS_JSON", llm)


class PodExecutor(object):
    """SSH to the sandbox pod; each run gets a fresh directory under /tmp/sandbox, runs as the unprivileged user sbx with
    a scrubbed environment, resource limits and a socket-disabling sitecustomize shim (or `unshare -n` where the
    container allows it). A self-test before the first run proves a network connect fails under the wrapper, else the
    executor refuses (the session is VOID)."""
    name = "runpod-sandbox"
    mode = "netns"
    _sem = threading.BoundedSemaphore(int(os.environ.get("SANDBOX_MAX_INFLIGHT", "8")))   # process-wide cap on concurrent SSH runs
    SHIM = ("def _no(*a, **k):\n    raise OSError('network disabled in this sandbox')\n"
            "try:\n    import socket as _s\n"
            "    for _name in ('connect', 'connect_ex', 'bind', 'listen', 'accept', 'sendto', 'sendmsg', 'recvfrom'):\n"
            "        setattr(_s.socket, _name, _no)\n"
            "    _s.create_connection = _no; _s.create_server = _no; _s.getaddrinfo = _no; _s.gethostbyname = _no; _s.gethostbyname_ex = _no\n"
            "    _s.getnameinfo = _no; _s.gethostbyaddr = _no\n"
            "except Exception:\n    pass\n")

    def __init__(self, host, port, user="root", key=None, timeout_s=60):
        self.host, self.port, self.user, self.key, self.timeout_s = host, port, user, key, timeout_s
        self.isolated = None
        self.self_test = None

    def _ssh(self, remote_cmd, stdin=None, timeout=None):
        base = ["ssh", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR",
                "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", "-p", str(self.port)]
        if self.key:
            base += ["-i", self.key]
        last = None
        for attempt in range(4):
            try:
                with self._sem:
                    p = subprocess.run(base + ["{}@{}".format(self.user, self.host), remote_cmd], input=stdin,
                                       capture_output=True, text=True, timeout=timeout or self.timeout_s + 40)
                if p.returncode != 255:         # 255 = ssh transport failure; retry
                    return p
                last = p
            except subprocess.TimeoutExpired as e:
                last = e
            time.sleep(3 * (attempt + 1))
        if isinstance(last, subprocess.CompletedProcess):
            return last
        raise RuntimeError("ssh to the sandbox failed after 4 attempts")

    def wrapper(self):
        env = "PATH=/usr/local/bin:/usr/bin:/bin HOME=/tmp/sandbox PYTHONDONTWRITEBYTECODE=1"
        if self.mode == "netns":
            return "env -i {} unshare -n --".format(env)
        return "runuser -u sbx -- env -i {} PYTHONPATH=/tmp/sandbox/shim".format(env)

    def _probe(self, mode):
        self.mode = mode
        probe = ("import socket,sys\n"
                 "try:\n    s=socket.create_connection(('1.1.1.1',53),timeout=3); s.close(); print('NETWORK REACHABLE'); sys.exit(2)\n"
                 "except Exception as e:\n    print('network unreachable:', type(e).__name__); sys.exit(0)\n")
        flags = "-I" if mode == "netns" else "-s"
        cmd = ("mkdir -p /tmp/sandbox && chmod 1777 /tmp/sandbox && cd /tmp/sandbox && ulimit -t 60 -v 2000000 -f 20000; "
               "timeout 30 {} python3 {} -c {}; echo RC=$?".format(self.wrapper(), flags, shlex.quote(probe)))
        p = self._ssh(cmd)
        out = p.stdout + p.stderr
        return ("network unreachable" in out and "RC=0" in out and "NETWORK REACHABLE" not in out), out

    def run_self_test(self):
        ok, out = self._probe("netns")
        if not ok:
            ok2, out2 = self._probe("shim")
            self.isolated = ok2
            self.name = "runpod-sandbox-shim" if ok2 else "runpod-sandbox-none"
            self.self_test = dict(ok=ok2, mode=("shim" if ok2 else "none"), output=cap(out2)[:300],
                                  deviation=("network namespace unavailable; socket shim + unprivileged user + scrubbed env + limits" if ok2 else "no isolation"))
            return self.self_test
        self.isolated = True
        self.name = "runpod-sandbox-netns"
        self.self_test = dict(ok=True, mode="netns", output=cap(out)[:300])
        return self.self_test

    def _run(self, files, args):
        if self.isolated is None:
            self.run_self_test()
        if not self.isolated:
            raise PermissionError("pod sandbox isolation self-test failed: {}".format(json.dumps(self.self_test)[:300]))
        run_dir = "/tmp/sandbox/run_{}_{}".format(int(time.time() * 1000), os.getpid())
        writer = ("import json,os,sys\nfiles=json.load(sys.stdin)\nroot=sys.argv[1]\n"
                  "for rel,c in files.items():\n    p=os.path.join(root,rel); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(c)\n")
        self._ssh("mkdir -p {} && python3 -c {} {}".format(run_dir, shlex.quote(writer), run_dir), stdin=json.dumps(files))
        pypath = run_dir if self.mode == "netns" else "/tmp/sandbox/shim:{}".format(run_dir)
        flags = "-I" if self.mode == "netns" else "-s"
        cmd = ("chmod -R a+rwX {d} && cd {d} && ulimit -t {t} -v 2000000 -f 20000; "
               "timeout {t} {w} env PYTHONPATH={pp} python3 {fl} {args}; echo RC=$?; rm -rf {d}").format(
            d=run_dir, t=self.timeout_s, w=self.wrapper(), pp=pypath, fl=flags, args=args)
        t0 = time.time()
        p = self._ssh(cmd)
        return p.stdout + p.stderr, round(time.time() - t0, 2)

    def run_tests(self, files, target, llm):
        out, dt = self._run(files, unittest_cmd(target))
        ran, failed, errors, ok = parse_unittest(out)
        return dict(ran=ran, failed=failed, errors=errors, ok=ok, output=cap(out), duration_s=dt, executor=self.name)

    def run_script(self, files, code, marker, llm):
        out, dt = self._run(dict(files, **{"_harness_script.py": code}), "_harness_script.py")
        return dict(result=parse_marker(out, marker), output=cap(out), duration_s=dt, executor=self.name)

    def run_checker(self, files, llm):
        return self.run_script(files, S.CHECKER, "CHECKER_JSON", llm)

    def run_status(self, files, llm):
        return self.run_script(files, S.STATUS, "STATUS_JSON", llm)
