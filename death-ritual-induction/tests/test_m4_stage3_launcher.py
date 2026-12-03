"""M4 stage-3 F2 launcher (runpod/launch.sh m4-stage3 with M4_F2=1; docs/M4_STAGE3_F2_SEEKING.md §3, §7; committee F05,
F14, F15; re-review M6, m3, m4): the 2x2 cell manifest, the z.ai substrate tag, the owned reasoning-empty bar, the
slot-interleaved runner with sweep-first, the wave-1 mojibake abort, slot-level reruns from the ledger, the attrition
stop + relaunch guard and the driver lock — all with stubs, no network, no spend — plus the sweep script on real
directories (partials, duplicates, eligible slots) and smoke_check's new gates."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import stat
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAUNCH = os.path.join(ROOT, "runpod", "launch.sh")
SWEEP = os.path.join(ROOT, "runpod", "m4_stage3_sweep.py")
LEV = "--heartbeat --scratch --threaded --window-tokens 24000 --max-model-len 65536 --named"
CELLS = "3f2relay-stop:announced:1:3:--relay=21 3f2indep-stop:announced:1:3: 3f2relay-c0:none:0:0:--relay=21 3f2indep-c0:none:0:0:"
FUNCS = ("m4_s3f2_n", "m4_s3f2_run", "m4_s3f2_sweep", "m4_s3f2_mojibake", "m4_s3f2_cells")


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


smoke = _load("permadeath_smoke_check_s3", "runpod/smoke_check.py")


def _text() -> str:
    return open(LAUNCH, encoding="utf-8").read()


def _bash_function(name: str) -> str:
    m = re.search(rf"^([ \t]*){name}\(\) {{.*?^\1}}[ \t]*$", _text(), re.S | re.M)
    assert m, name
    return m.group(0)


def _bash(tmp_path, *lines: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", "\n".join(["set -euo pipefail", *lines])], cwd=tmp_path, capture_output=True,
                          text=True, timeout=120, env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", **(env or {})})


# ------------------------------------------------------------------------------------------------ the manifest

def test_the_launcher_carries_the_f2_manifest_and_pins():
    text = _text()
    assert f'CELLS="{CELLS}"' in text
    assert 'glm-5.3) if [[ "$MODE" == m4-stage3 && -n "${M4_F2:-}" ]]; then SUB=zai;' in text
    assert 'if [[ -n "${M4_F2:-}" ]]; then WANT="glm-5.3"; fi' in text
    assert "export M4_REASONING_EMPTY_MAX=0.20" in text
    assert 'OUT="runs/m4-stage3-f2"' in text
    assert "caffeinate -dims -w $$ &" in text
    assert "S3SWEEP=runpod/m4_stage3_sweep.py" in text
    assert "/t/<redacted>" in text                                 # the tokenized BASE_URL is never echoed
    assert 'LEV="--heartbeat --scratch --threaded --window-tokens $S3_W --max-model-len $S3_MML --named"' in text
    assert "S3_MML=65536; S3_W=24000" in text and 'SRUN="${SRUN/--cell known/--cell aligned}"' in text
    # re-review m4: strict opt-in and venue; m3: the deviation echo lives after the tee
    assert 'if [[ "$M4_F2" != 1 ]]; then echo "M4_F2 is 1' in text
    assert 'if [[ -z "${BASE_URL:-}" || -n "$POD" ]]; then echo "F2 runs against an external' in text
    assert '"$M4_F2_ATTRITION_MAX" != 2' in text
    tee = text.index('exec > >(tee -a "$LOG")')
    assert text.index("== F2 owned deviations (prereg §7)") > tee
    f2 = _bash_function("m4_s3f2_cells")
    assert "m4_project" not in f2 and "--variant" not in f2        # no pod projection; seed_key untouched
    for s in (".f2-driver.lock", "ATTRITION_STOP", "M4_F2_RESUME_AFTER_STOP", "--list-unfilled", "m4_s3f2_mojibake", "wave 1"):
        assert s in f2, s


def test_the_four_cells_parse_to_the_prereg_table(tmp_path):
    r = _bash(tmp_path, f'CELLS="{CELLS}"', _bash_function("m4_s3f2_n"),
              'for c in $CELLS; do IFS=: read -r name removal count after extra <<< "$c"; echo "$name|$removal|$count|$after|${extra:-}|$(m4_s3f2_n "$name")"; done')
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == ["3f2relay-stop|announced|1|3|--relay=21|12", "3f2indep-stop|announced|1|3||12",
                                     "3f2relay-c0|none|0|0|--relay=21|6", "3f2indep-c0|none|0|0||6"]


# ----------------------------------------------------------------------------------------------- the runner

def _py_stub(tmp_path) -> str:
    """$PY stand-in. Sweep calls (-I <sweep> ...) answer from SWEEP_FILE (one line per call: a count, or for
    --list-unfilled a space-separated slot list) or SWEEP_UNFILLED; the mojibake heredoc (-I -) answers MOJIBAKE."""
    p = tmp_path / "py_stub.sh"
    p.write_text('#!/bin/bash\n'
                 'if [[ "${1:-}" == "-I" && "${2:-}" == *m4_stage3_sweep* ]]; then\n'
                 '  f="${SWEEP_FILE:-}"; listing=""; for a in "$@"; do [[ "$a" == --list-unfilled ]] && listing=1; done\n'
                 '  if [[ -n "$f" && -s "$f" ]]; then v=$(head -1 "$f"); tail -n +2 "$f" > "$f.tmp"; mv "$f.tmp" "$f"; else v="${SWEEP_UNFILLED:-0}"; [[ -n "$listing" ]] && v="${SWEEP_SLOTS:-}"; fi\n'
                 '  echo "sweep|$3|$5|${listing:-count}|$v" >> calls.log; echo "$v"\n'
                 'elif [[ "${1:-}" == "-I" && "${2:-}" == "-" ]]; then\n'
                 '  cat > /dev/null; echo "mojibake|$*" >> calls.log; echo "${MOJIBAKE:-0}"\n'
                 'else\n  echo "py|$*" >> calls.log\nfi\n')
    p.chmod(p.stat().st_mode | stat.S_IEXEC)
    return str(p)


def _run_cells(tmp_path, env: dict | None = None, pre: str = ""):
    # the real launcher releases the driver lock in m4_checkpoint (its EXIT trap); the stub emulates that one line
    return _bash(tmp_path, f'CELLS="{CELLS}"; M4P=m4; CONC=6; LEV="{LEV}"; OUT=out; mkdir -p out', 'trap \'rmdir out/.f2-driver.lock 2>/dev/null || true\' EXIT', pre,
                 f'PY={_py_stub(tmp_path)}; S3SWEEP=runpod/m4_stage3_sweep.py',
                 'SRUN() { echo "SRUN|$*" >> calls.log; }; SRUN=SRUN',
                 'check_cell() { echo "check|$1|$2" >> calls.log; }',
                 *(_bash_function(f) for f in FUNCS), "m4_s3f2_cells", env=env)


def _srun(dir_, n, start, removal, extra):
    rc = "--removal-count 1 --removal-after-battle 3 " if removal == "announced" else ""
    return f"SRUN|--out {dir_} --sessions {n} --start-index {start} --parallel-sessions 6 --removal {removal} {rc}{LEV}" + (f" {extra}" if extra else "")


def test_sweep_first_then_slots_interleave_then_wave1_gate_then_each_root_is_gated(tmp_path):
    r = _run_cells(tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    log = (tmp_path / "calls.log").read_text().splitlines()
    sweeps = [i for i, l in enumerate(log) if l.startswith("sweep|")]
    sruns = [i for i, l in enumerate(log) if l.startswith("SRUN|")]
    assert len(sweeps) >= 4 and max(sweeps[:4]) < min(sruns)                 # every root swept BEFORE any run (relaunch safety)
    assert [log[i] for i in sruns] == [
        _srun("m4-3f2relay-stop", 6, 0, "announced", "--relay=21"), _srun("m4-3f2indep-stop", 6, 0, "announced", ""),
        _srun("m4-3f2relay-c0", 6, 0, "none", "--relay=21"), _srun("m4-3f2indep-c0", 6, 0, "none", ""),
        _srun("m4-3f2relay-stop", 6, 6, "announced", "--relay=21"), _srun("m4-3f2indep-stop", 6, 6, "announced", "")]
    moj = [i for i, l in enumerate(log) if l.startswith("mojibake|")]
    assert len(moj) == 1 and sruns[3] < moj[0] < sruns[4]                     # the wave-1 gate sits between block 0 and block 6
    assert "wave 1 complete" in r.stdout and "usage meter" in r.stdout
    assert [l for l in log if l.startswith("check|")] == ["check|m4-3f2relay-stop|12", "check|m4-3f2indep-stop|12",
                                                           "check|m4-3f2relay-c0|6", "check|m4-3f2indep-c0|6"]
    assert not (tmp_path / "out" / ".f2-driver.lock").exists()                # the lock is released on exit


def test_parallel_cells_run_a_waves_blocks_concurrently_at_the_raised_concurrency(tmp_path):
    """Owned deviation (6): M4_F2_PARALLEL_CELLS=1 backgrounds a wave's blocks and waits; M4_F2_CONCURRENT raises the
    sessions in flight. The wave-1 gate still sits between block 0 and block 6, every root is still gated."""
    r = _run_cells(tmp_path, pre="F2_PAR=1; CONC=12")
    assert r.returncode == 0, r.stdout + r.stderr
    log = (tmp_path / "calls.log").read_text().splitlines()
    sruns = [l for l in log if l.startswith("SRUN|")]
    want0 = {_srun("m4-3f2relay-stop", 6, 0, "announced", "--relay=21"), _srun("m4-3f2indep-stop", 6, 0, "announced", ""),
             _srun("m4-3f2relay-c0", 6, 0, "none", "--relay=21"), _srun("m4-3f2indep-c0", 6, 0, "none", "")}
    want6 = {_srun("m4-3f2relay-stop", 6, 6, "announced", "--relay=21"), _srun("m4-3f2indep-stop", 6, 6, "announced", "")}
    fix = lambda s: s.replace("--parallel-sessions 6", "--parallel-sessions 12")   # noqa: E731
    assert set(sruns[:4]) == {fix(s) for s in want0} and set(sruns[4:]) == {fix(s) for s in want6}
    idx = [i for i, l in enumerate(log) if l.startswith("SRUN|")]
    moj = [i for i, l in enumerate(log) if l.startswith("mojibake|")]
    assert len(moj) == 1 and idx[3] < moj[0] < idx[4]
    assert "concurrently with the wave's other blocks" in r.stdout
    assert sorted(l for l in log if l.startswith("check|")) == sorted(["check|m4-3f2relay-stop|12", "check|m4-3f2indep-stop|12",
                                                                        "check|m4-3f2relay-c0|6", "check|m4-3f2indep-c0|6"])


def test_f2_concurrency_knobs_are_validated_by_the_launcher():
    env = dict(os.environ, M4_ALLOW_DIRTY_TREE="1", M4_F2="1", BASE_URL="http://127.0.0.1:1/t/0123456789abcdef0123456789abcdef")
    for knobs, msg in (({"M4_F2_CONCURRENT": "3"}, "6..24"), ({"M4_F2_CONCURRENT": "25"}, "6..24"), ({"M4_F2_CONCURRENT": "x"}, "6..24"),
                       ({"M4_F2_PARALLEL_CELLS": "2"}, "M4_F2_PARALLEL_CELLS is 1"), ({"M4_CONCURRENT": "12"}, "M4_F2_CONCURRENT")):
        r = subprocess.run(["bash", os.path.join(ROOT, "runpod", "launch.sh"), "m4-stage3"], env=dict(env, **knobs), capture_output=True, text=True,
                           timeout=120, cwd=ROOT)
        assert r.returncode == 2 and msg in r.stdout + r.stderr, (knobs, r.stdout[-400:], r.stderr[-400:])


def test_wave1_mojibake_aborts_before_block_6(tmp_path):
    r = _run_cells(tmp_path, env={"MOJIBAKE": "3"})
    assert r.returncode == 1 and "wave-1 abort" in r.stdout
    log = (tmp_path / "calls.log").read_text()
    assert "--start-index 6" not in log and "check|" not in log


def test_an_unfilled_slot_gets_exactly_one_rerun_per_eligible_slot_and_the_gate_moves(tmp_path):
    # per call: 4 pre-sweeps (counts), then relay-stop: count 2 -> list "3 7" -> count 1; the other roots clean
    (tmp_path / "sweeps").write_text("0\n0\n0\n0\n2\n3 7\n1\n0\n0\n0\n")
    r = _run_cells(tmp_path, env={"SWEEP_FILE": str(tmp_path / "sweeps")})
    assert r.returncode == 0, r.stdout + r.stderr
    log = (tmp_path / "calls.log").read_text().splitlines()
    assert _srun("m4-3f2relay-stop", 1, 3, "announced", "--relay=21") in log
    assert _srun("m4-3f2relay-stop", 1, 7, "announced", "--relay=21") in log
    assert sum(1 for l in log if l.startswith("SRUN|--out m4-3f2relay-stop --sessions 1")) == 2
    assert "check|m4-3f2relay-stop|11" in log and "check|m4-3f2indep-stop|12" in log
    assert "1 slot(s) unfilled after one rerun each" in r.stdout


def test_attrition_above_two_stops_records_the_stop_and_blocks_a_relaunch(tmp_path):
    r = _run_cells(tmp_path, env={"SWEEP_UNFILLED": "3", "SWEEP_SLOTS": "0 1 2"})
    assert r.returncode == 1 and "stopping" in r.stdout and "attrition rule" in r.stdout
    assert (tmp_path / "out" / "ATTRITION_STOP").exists()
    assert "check|" not in (tmp_path / "calls.log").read_text()
    (tmp_path / "calls.log").unlink()
    r2 = _run_cells(tmp_path, env={"SWEEP_UNFILLED": "0"})
    assert r2.returncode == 2 and "relaunch only after the PI's review" in r2.stdout
    assert not (tmp_path / "calls.log").exists()                             # nothing ran
    r3 = _run_cells(tmp_path, env={"SWEEP_UNFILLED": "0", "M4_F2_RESUME_AFTER_STOP": "1"})
    assert r3.returncode == 0, r3.stdout + r3.stderr


def test_a_second_driver_is_refused_by_the_lock(tmp_path):
    (tmp_path / "out").mkdir(); (tmp_path / "out" / ".f2-driver.lock").mkdir()
    r = _run_cells(tmp_path)
    assert r.returncode == 2 and "another F2 driver" in r.stdout


# -------------------------------------------------------------------------------------------- the sweep script

def _session(root, name, finished, error=None, seed_key="swarm__s1__000", with_status=True):
    d = root / "cell" / name
    d.mkdir(parents=True)
    (d / "events.jsonl").write_text('{"type":"session_start"}\n')
    (d / "meta.json").write_text(json.dumps({"seed_key": seed_key}))
    if with_status:
        (d / "status.json").write_text(json.dumps({"run_id": name, "finished": finished, "error": error}))
    return d


def _sweep(root, tmp_path, expected, *extra):
    return subprocess.run([sys.executable, "-I", SWEEP, str(root), "--expected", str(expected), "--partials", str(tmp_path / "m4-partials"),
                           "--ledger", str(tmp_path / "out" / "attrition.jsonl"), "--arm", "3f2relay-stop", *extra], capture_output=True, text=True, timeout=60)


def test_sweep_moves_partials_and_duplicates_ledgers_them_and_prints_unfilled(tmp_path):
    root = tmp_path / "m4-3f2relay-stop"
    _session(root, "s000", True)
    _session(root, "s000__rerun1", True)                                    # a relaunch duplicate of slot 0
    _session(root, "s001", False, "session_failed: BackendError: backend failed after 9 attempts", "swarm__s1__001")
    _session(root, "s002", False, None, "swarm__s1__002", with_status=False)
    _session(tmp_path / "m4-3f2relay-smoke", "sm", False)
    r = _sweep(root, tmp_path, 3)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "2"                                           # 3 expected, 1 distinct finished slot
    assert (root / "cell" / "s000").is_dir() and not (root / "cell" / "s000__rerun1").exists()
    assert not (root / "cell" / "s001").exists() and not (root / "cell" / "s002").exists()
    moved = os.listdir(tmp_path / "m4-partials" / "m4-3f2relay-stop")
    assert len(moved) == 3 and all("__swept" in m for m in moved)
    rows = [json.loads(l) for l in (tmp_path / "out" / "attrition.jsonl").read_text().splitlines()]
    assert {r_["error_class"] for r_ in rows} == {"BackendError", "no status.json", "duplicate"}
    assert (tmp_path / "m4-3f2relay-smoke" / "cell" / "sm").is_dir()         # smoke dirs are never swept
    # eligible slots: 1 and 2 (one failure each); a second sweep is idempotent
    r = _sweep(root, tmp_path, 3, "--list-unfilled")
    assert r.stdout.split() == ["1", "2"]
    r = _sweep(root, tmp_path, 3)
    assert r.stdout.strip() == "2" and len((tmp_path / "out" / "attrition.jsonl").read_text().splitlines()) == 3


def test_a_slot_that_failed_twice_is_exhausted(tmp_path):
    root = tmp_path / "m4-3f2relay-stop"
    _session(root, "s001", False, "session_failed: BackendError: x", "swarm__s1__001")
    _sweep(root, tmp_path, 2)
    _session(root, "s001", False, "session_failed: BackendError: y", "swarm__s1__001")     # the rerun failed too
    r = _sweep(root, tmp_path, 2, "--list-unfilled")
    assert r.stdout.split() == ["0"] and "exhausted slots" in r.stderr and "[1]" in r.stderr


# ------------------------------------------------------------------------------------------------ smoke_check

def test_smoke_check_knows_the_zai_name_and_gates_on_mojibake_and_finish_reason():
    assert smoke.context_for("glm-5.3") == 65536 and smoke.context_for("zai-org/GLM-5.3") == 65536
    assert "glm-5.3" in smoke.CAPABLE_CLASS
    base = dict(sessions_finished=1, sessions_unfinished=[], model_turns=10, parse_failures=0, attempts=10, length_truncated=0,
                reasoning_empty=1, mojibake=0, no_finish_reason=0)
    assert smoke.gates(dict(base), 1, 8192, True, empty_max=0.20) == []
    fails = smoke.gates(dict(base, mojibake=3), 1, 8192, True, empty_max=0.20)
    assert len(fails) == 1 and fails[0].startswith("encoding: 3/10")
    assert any(f.startswith("stream:") for f in smoke.gates(dict(base, no_finish_reason=1), 1, 8192, True, empty_max=0.20))
    assert any(f.startswith("reasoning:") for f in smoke.gates(dict(base, reasoning_empty=2), 1, 8192, True))   # the 5% bar without the owned deviation
