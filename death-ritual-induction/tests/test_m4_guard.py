"""PROTOCOL rule 2, mechanical (docs/M4_STAGE01_PREREG.md, "Committed-tree rule"): runpod/m4_gates.py `guard` and its
wiring in runpod/launch.sh (the guard before every M4 mode; M4_ALLOW_DIRTY_TREE=1 for the test harness only; git_head
in the pod record). Every git repo here is a scratch one made by the test — never this repo, which is mid-edit."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATES_PY = os.path.join(ROOT, "runpod", "m4_gates.py")
LAUNCH = os.path.join(ROOT, "runpod", "launch.sh")


def _git(repo, *args: str) -> str:
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(repo), "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, timeout=60, env=env)
    assert r.returncode == 0, f"git {args}: {r.stderr}"
    return r.stdout.strip()


def _guard(cwd) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", GATES_PY, "guard"], cwd=cwd, capture_output=True, text=True,
                          timeout=60, env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(cwd)})


def _repo(tmp_path, name="repo"):
    repo = tmp_path / name
    repo.mkdir(parents=True, exist_ok=True)
    (repo / "tracked.txt").write_text("committed\n")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "init")
    return repo


def _bash_function(name: str) -> str:
    """The definition of `name` in launch.sh, verbatim (top-level or indented), to run on its own."""
    m = re.search(rf"^([ \t]*){name}\(\) {{.*?^\1}}[ \t]*$", open(LAUNCH, encoding="utf-8").read(), re.S | re.M)
    assert m, name
    return m.group(0)


# ------------------------------------------------------------------------------------------------- the guard itself

def test_a_clean_tree_passes_and_prints_head(tmp_path):
    repo = _repo(tmp_path)
    r = _guard(repo)
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.strip() == _git(repo, "rev-parse", "HEAD")
    assert "PROTOCOL rule 2" not in r.stdout


def test_untracked_runs_output_is_allowed_quoted_paths_included(tmp_path):
    repo = _repo(tmp_path)
    (repo / "runs" / "m4-pods").mkdir(parents=True)
    (repo / "runs" / "m4-pods" / "abc123.json").write_text("{}")
    (repo / "runs" / "café.json").write_text("{}")   # git quotes non-ASCII porcelain paths; the runs/ prefix still reads
    r = _guard(repo)
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.strip() == _git(repo, "rev-parse", "HEAD")


def test_a_tracked_modification_fails_and_lists_the_line(tmp_path):
    repo = _repo(tmp_path)
    (repo / "tracked.txt").write_text("edited\n")
    r = _guard(repo)
    assert r.returncode == 1
    assert " M tracked.txt" in r.stdout
    assert "PROTOCOL rule 2: M4 runs run from the committed tree. Commit or stash first." in r.stdout
    assert "M4_ALLOW_DIRTY_TREE=1 skips this for the test harness only." in r.stdout


def test_an_untracked_file_outside_runs_fails(tmp_path):
    repo = _repo(tmp_path)
    (repo / "stray.txt").write_text("x")
    r = _guard(repo)
    assert r.returncode == 1 and "?? stray.txt" in r.stdout and "PROTOCOL rule 2" in r.stdout


def test_the_runs_carve_out_is_untracked_only(tmp_path):
    # round-2 P3: the prereg's exception is "untracked runs/ output" — the tracked study data under runs/ is part of
    # HEAD, so a modification, deletion, or rename of it (even runs/ -> runs/) is a tree != HEAD and refuses
    repo = _repo(tmp_path)
    (repo / "runs").mkdir()
    (repo / "runs" / "keep.json").write_text("{}")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "track runs/keep.json")
    assert _guard(repo).returncode == 0                                # tracked and clean: passes
    (repo / "runs" / "keep.json").write_text('{"edited": true}')       # modified TRACKED file under runs/: refused
    r = _guard(repo)
    assert r.returncode == 1 and " M runs/keep.json" in r.stdout and "PROTOCOL rule 2" in r.stdout
    _git(repo, "checkout", "--", "runs/keep.json")
    (repo / "runs" / "keep.json").unlink()                             # deleted tracked file under runs/: refused
    r = _guard(repo)
    assert r.returncode == 1 and " D runs/keep.json" in r.stdout
    _git(repo, "checkout", "--", "runs/keep.json")
    _git(repo, "mv", "runs/keep.json", "runs/kept.json")               # a rename is tracked state, runs/ -> runs/ included
    r = _guard(repo)
    assert r.returncode == 1 and "runs/keep.json -> runs/kept.json" in r.stdout
    _git(repo, "commit", "-q", "-m", "rename inside runs")
    _git(repo, "mv", "runs/kept.json", "escaped.json")                 # runs/ -> outside: refused
    r = _guard(repo)
    assert r.returncode == 1 and "runs/kept.json -> escaped.json" in r.stdout


def test_outside_a_git_repo_the_guard_fails_with_the_error(tmp_path):
    norepo = tmp_path / "norepo"
    norepo.mkdir()
    r = _guard(norepo)
    assert r.returncode == 1 and "not a git repository" in (r.stdout + r.stderr).lower()
    assert "PROTOCOL rule 2" not in r.stdout                           # a git failure is its own message


# ------------------------------------------------------------------------------------------------- launch.sh wiring

def test_launch_sh_wires_the_guard_and_documents_the_escape_hatch():
    text = open(LAUNCH, encoding="utf-8").read()
    assert '$PY -I "$GATES" guard || exit 2' in text
    assert "M4_ALLOW_DIRTY_TREE=1 skips the committed-tree guard" in text                        # the header's one line
    assert "!! DEVIATION: M4_ALLOW_DIRTY_TREE=1 (the PROTOCOL rule-2 tree guard is skipped: test harness only)" in text
    # inside the m4 validation block: after the argument checks, before the capable retry ledger touches anything
    assert text.index("M4_CONCURRENT is the sessions in flight") < text.index('"$GATES" guard')
    assert text.index('"$GATES" guard') < text.index("USED=$(m4_retry_ledger)")


def test_launch_sh_blocks_a_dirty_tree_before_anything_and_the_escape_hatch_skips_the_guard(tmp_path):
    # the launcher and the gates helper in a scratch git repo; two missed-clock records sit under untracked runs/
    # (allowed by the guard), so the retry ledger is the next gate: reaching its message proves the guard passed
    repo = tmp_path / "repo"
    (repo / "runpod").mkdir(parents=True)
    (repo / ".venv" / "bin").mkdir(parents=True)
    shutil.copy(LAUNCH, repo / "runpod" / "launch.sh")
    shutil.copy(GATES_PY, repo / "runpod" / "m4_gates.py")
    os.symlink(sys.executable, repo / ".venv" / "bin" / "python")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "init")
    pods = repo / "runs" / "m4-pods"
    pods.mkdir(parents=True)
    miss = {"clock": "i", "epoch": 1_800_000_000, "why": "no completed model turn"}
    for pid in ("aaa111", "bbb222"):
        (pods / f"{pid}.json").write_text(json.dumps({"pod_id": pid, "profile": "zai-org/GLM-5.3", "clock_missed": miss}))

    def run(extra_env=None):
        return subprocess.run(["bash", str(repo / "runpod" / "launch.sh"), "m4-capable"], capture_output=True,
                              text=True, timeout=60,
                              env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", **(extra_env or {})})
    clean = run()
    assert clean.returncode == 2 and "both attempts are used" in clean.stdout      # past the guard, to the next gate
    (repo / "stray.txt").write_text("x")
    dirty = run()
    assert dirty.returncode == 2 and "?? stray.txt" in dirty.stdout and "PROTOCOL rule 2" in dirty.stdout
    assert "both attempts" not in dirty.stdout                                     # the guard sits before the ledger
    assert sorted(os.listdir(repo / "runs")) == ["m4-pods"]                        # nothing written, no log either
    skipped = run({"M4_ALLOW_DIRTY_TREE": "1"})
    assert skipped.returncode == 2 and "both attempts are used" in skipped.stdout  # the test-harness escape hatch


def test_m4_register_pod_stores_the_launching_head(tmp_path):
    repo = _repo(tmp_path)
    head = _git(repo, "rev-parse", "HEAD")
    (repo / "create.json").write_text(json.dumps({"pod_id": "abc123", "cost_per_hr": 42.32,
                                                  "volume_gb": 900, "container_disk_gb": 80}))
    r = subprocess.run(["bash", "-c", "\n".join(["set -euo pipefail", f"PY={sys.executable}", "MODE=m4-capable",
                                                 _bash_function("m4_register_pod"),
                                                 "m4_register_pod abc123 create.json 1234567"])],
                       cwd=repo, capture_output=True, text=True, timeout=60,
                       env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin"})
    assert r.returncode == 0, r.stdout + r.stderr
    rec = json.loads((repo / "runs" / "m4-pods" / "abc123.json").read_text())
    assert rec["git_head"] == head                        # the prereg: the record stores the launching HEAD commit
    assert (rec["created_at_epoch"], rec["created_by_mode"]) == (1234567, "m4-capable")
    assert (rec["cost_per_hr"], rec["volume_gb"], rec["container_disk_gb"]) == (42.32, 900, 80)
