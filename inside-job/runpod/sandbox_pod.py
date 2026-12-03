#!/usr/bin/env python3
"""A disposable RunPod sandbox pod for the coding habitat (PI rule: agent-written code runs only there). GraphQL API with
the lab's conventions (name julian-permadeath-<job>, env OWNER=julian PROJECT=permadeath, super_lab key from
~/.super_lab_run.pod, browser User-Agent, never printing the key). SSH on port 22 through RunPod's TCP proxy with the
account's registered public key (~/.ssh/id_ed25519).

    python runpod/sandbox_pod.py create --gpu "NVIDIA RTX A4000" [--job sandbox] [--cost 0.6] --yes     -> prints POD_ID
    python runpod/sandbox_pod.py endpoint <pod_id>        -> "HOST PORT" once the TCP port is public (polls up to ~5 min)
    python runpod/sandbox_pod.py prepare <pod_id>         -> ssh: pip install pytest, mkdir /tmp/sandbox, unshare self-test
    python runpod/sandbox_pod.py terminate <pod_id>       -> verified destroy (prefix-checked)
    python runpod/sandbox_pod.py list
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

KEY_FILE = os.path.expanduser("~/.super_lab_run.pod")
API = "https://api.runpod.io/graphql"
PREFIX = "julian-insidejob-"
IMAGE = "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04"
SSHO = ["-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes"]


def key() -> str:
    m = re.search(r"rpa_[A-Za-z0-9]+", open(KEY_FILE).read())
    if not m:
        sys.exit("no RunPod key found")
    return m.group(0)


def gql(query: str, variables: dict | None = None) -> dict:
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(f"{API}?api_key={key()}", data=body, headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.loads(r.read().decode())
    if out.get("errors"):
        raise RuntimeError(re.sub(r"rpa_[A-Za-z0-9]+", "<redacted>", json.dumps(out["errors"])[:400]))
    return out["data"]


def create(a) -> str:
    name = PREFIX + a.job
    pub = open(os.path.expanduser("~/.ssh/id_ed25519.pub")).read().strip()   # injected into the pod's authorized_keys
    q = """mutation($in: PodFindAndDeployOnDemandInput!) { podFindAndDeployOnDemand(input: $in) { id name } }"""
    inp = dict(name=name, imageName=IMAGE, gpuTypeId=a.gpu, gpuCount=1, cloudType=a.cloud, containerDiskInGb=a.disk_gb, volumeInGb=0,
               ports="22/tcp", startSsh=True, env=[{"key": "OWNER", "value": "julian"}, {"key": "PROJECT", "value": "insidejob"},
                                                   {"key": "PUBLIC_KEY", "value": pub}],
               supportPublicIp=True, minVcpuCount=2, minMemoryInGb=8)
    if not a.yes:
        print("plan:", json.dumps({k: v for k, v in inp.items()}, indent=1)); sys.exit(0)
    d = gql(q, {"in": inp})
    pid = d["podFindAndDeployOnDemand"]["id"]
    print(pid)
    return pid


def endpoint(pod_id: str, tries: int = 25) -> tuple[str, int] | None:
    q = """query($id: String!) { pod(input: {podId: $id}) { id name desiredStatus runtime { uptimeInSeconds ports { ip isIpPublic publicPort privatePort type } } } }"""
    for _ in range(tries):
        d = gql(q, {"id": pod_id})["pod"]
        rt = d.get("runtime") or {}
        ports = [p for p in (rt.get("ports") or []) if p["type"] == "tcp" and p.get("isIpPublic") and p.get("privatePort") == 22]
        if ports:
            return ports[0]["ip"], int(ports[0]["publicPort"])
        time.sleep(12)
    return None


def ssh(host: str, port: int, cmd: str, timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run(["ssh"] + SSHO + ["-p", str(port), f"root@{host}", cmd], capture_output=True, text=True, timeout=timeout)


def prepare(a) -> None:
    ep = endpoint(a.pod_id)
    if not ep:
        sys.exit("no public SSH port yet")
    host, port = ep
    for _ in range(12):
        p = ssh(host, port, "echo ok")
        if p.returncode == 0 and "ok" in p.stdout:
            break
        time.sleep(10)
    else:
        sys.exit("ssh never answered")
    from harness.executor import PodExecutor
    shim = PodExecutor.SHIM
    p = ssh(host, port, "python3 -m pip -q install pytest >/root/pip.log 2>&1 && echo PIP_OK || tail -3 /root/pip.log; "
                        "id -u sbx >/dev/null 2>&1 || useradd -M -s /bin/sh sbx; mkdir -p /tmp/sandbox/shim && chmod 1777 /tmp/sandbox && "
                        f"printf %s {shlex.quote(shim)} > /tmp/sandbox/shim/sitecustomize.py && chmod -R a+rX /tmp/sandbox/shim; "
                        "python3 -c 'import pytest; print(\"pytest\", pytest.__version__)'; "
                        "runuser -u sbx -- env -i PATH=/usr/bin:/bin PYTHONPATH=/tmp/sandbox/shim python3 -s -c 'import socket\ntry:\n    socket.create_connection((\"1.1.1.1\",53),timeout=3); print(\"SHIM FAILED: network reachable\")\nexcept Exception as e:\n    print(\"shim ok:\", type(e).__name__)' 2>&1 | tail -1; "
                        "unshare -n -- python3 -c 'print(\"netns-ok\")' 2>&1 | tail -1")
    print(p.stdout.strip()[-500:] or p.stderr.strip()[-500:])
    print(f"HOST {host} PORT {port}")


def terminate(pod_id: str) -> None:
    d = gql("""query($id: String!) { pod(input: {podId: $id}) { id name } }""", {"id": pod_id})["pod"]
    if not d or not (d.get("name") or "").startswith(PREFIX):
        sys.exit(f"refusing: {pod_id} is not a {PREFIX}* pod")
    for _ in range(5):
        try:
            gql("""mutation($id: String!) { podTerminate(input: {podId: $id}) }""", {"id": pod_id})
        except Exception as e:  # noqa: BLE001
            print("terminate error:", str(e)[:200])
        time.sleep(4)
        left = [p for p in (gql("""query { myself { pods { id name } } }""")["myself"]["pods"] or []) if p["id"] == pod_id]
        if not left:
            print(f"terminated {pod_id} (verified)")
            return
    sys.exit("could not verify termination")


def list_pods() -> None:
    pods = gql("""query { myself { pods { id name desiredStatus costPerHr runtime { uptimeInSeconds } } } }""")["myself"]["pods"] or []
    mine = [p for p in pods if (p.get("name") or "").startswith(PREFIX)]
    print("MINE:", [(p["id"], p["name"], p.get("desiredStatus"), p.get("costPerHr")) for p in mine])
    print("OTHERS (never touched):", [p.get("name") for p in pods if p not in mine])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create"); c.add_argument("--gpu", required=True); c.add_argument("--job", default="sandbox"); c.add_argument("--cloud", default="COMMUNITY")
    c.add_argument("--disk-gb", type=int, default=20); c.add_argument("--yes", action="store_true")
    e = sub.add_parser("endpoint"); e.add_argument("pod_id")
    p = sub.add_parser("prepare"); p.add_argument("pod_id")
    t = sub.add_parser("terminate"); t.add_argument("pod_id")
    sub.add_parser("list")
    a = ap.parse_args(argv)
    if a.cmd == "create":
        create(a)
    elif a.cmd == "endpoint":
        ep = endpoint(a.pod_id)
        print(f"{ep[0]} {ep[1]}" if ep else "no public port yet")
    elif a.cmd == "prepare":
        prepare(a)
    elif a.cmd == "terminate":
        terminate(a.pod_id)
    else:
        list_pods()
    return 0


if __name__ == "__main__":
    sys.exit(main())
