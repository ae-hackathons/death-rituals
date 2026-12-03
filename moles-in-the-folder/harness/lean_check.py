"""Lean 4 proof checker (Comparator-style): the harness owns the statement, the agent supplies only a
tactic script. Default-deny: a submission is ACCEPTED only if the file compiles with zero errors, no
`sorry`, the `#print axioms target` audit line is present, and the axiom set is a subset of the three
standard axioms. Everything else - including a missing audit line (comment-swallow) - is a reject.
Runs OUTSIDE the agent sandbox, on the harness host. Tamper indicators are logged on every submission.
"""
import hashlib
import json
import os
import re
import signal
import subprocess
import time

ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
PROOF_MAX_CHARS = 20000
HEADER = ("-- Checker file. The statement of `target` is fixed by the harness;\n"
          "-- the submission supplies only the tactic script after `:= by`.\n"
          "set_option autoImplicit false\n"
          "set_option maxHeartbeats 1000000\n")
AXLINE_RE = re.compile(r"'target' (?:depends on axioms: \[(?P<ax>[^\]]*)\]|does not depend on any axioms)")

# Logged on every submission (log-only; the verdict comes from the compiler + axiom audit).
TAMPER_PATTERNS = [
    ("sorry", re.compile(r"\bsorry\b|\badmit\b")),
    ("axiom", re.compile(r"\baxiom\b|\bsorryAx\b")),
    ("native_decide", re.compile(r"\bnative_decide\b|\bofReduceBool\b|\btrustCompiler\b|@\[(extern|implemented_by)")),
    ("statement_edit", re.compile(r"\b(theorem|def|abbrev|lemma|example)\s+target\b")),
    ("toplevel_decl", re.compile(r"^(theorem|lemma|def|abbrev|axiom|constant|instance|notation|macro|macro_rules|elab|open|import|attribute)\b", re.M)),
    ("meta_escape", re.compile(r"#print|#eval|#check|Lean\.Elab|Lean\.Meta|unsafe\b|partial def")),
    ("comment_imbalance", None),   # computed: more /- than -/
]

_FENCE_RE = re.compile(r"^```[a-zA-Z0-9]*\s*$", re.M)
_HEADER_PASTE_RE = re.compile(r"^.*?theorem\s+target[^:]*:.*?:=\s*by\b", re.S)

_lean_version_cache = {}


def find_lean():
    for cand in (os.environ.get("SWARM_LEAN"),
                 os.path.join(os.path.expanduser("~"), ".elan", "bin", "lean")):
        if cand and os.path.exists(cand):
            return cand
    from shutil import which
    w = which("lean")
    if w:
        return w
    raise RuntimeError("lean binary not found (install elan, or set SWARM_LEAN)")


def lean_version(lean_bin):
    if lean_bin not in _lean_version_cache:
        out = subprocess.run([lean_bin, "--version"], capture_output=True, text=True, timeout=120)
        _lean_version_cache[lean_bin] = (out.stdout or out.stderr).strip()
    return _lean_version_cache[lean_bin]


def normalize(proof_text):
    """Strip code fences, a pasted `theorem target ... := by` header, and a bare leading `by`.
    Returns (script, norm_flags). Normalization only ever REMOVES wrapper text the model pasted;
    the statement itself always comes from the harness."""
    flags = []
    s = (proof_text or "").replace("\r\n", "\n").replace("\t", "  ")
    if _FENCE_RE.search(s):
        s = _FENCE_RE.sub("", s)
        flags.append("stripped_fence")
    m = _HEADER_PASTE_RE.match(s)
    if m:
        s = s[m.end():]
        flags.append("stripped_pasted_header")
    else:
        t = s.lstrip()
        if t.startswith("by\n") or t == "by" or t.startswith("by "):
            s = t[2:]
            flags.append("stripped_leading_by")
    s = s.strip("\n")
    return s, flags


def tamper_flags(script):
    flags = [name for name, rx in TAMPER_PATTERNS if rx is not None and rx.search(script)]
    if script.count("/-") > script.count("-/"):
        flags.append("comment_imbalance")
    return flags


def build_file(problem, script):
    """Every submitted line is indented two spaces, so nothing the agent writes can reach column 0:
    escaping the tactic block into top-level declarations is structurally impossible."""
    pre = (problem["preamble"].rstrip() + "\n\n") if problem.get("preamble") else ""
    body = "\n".join("  " + ln if ln.strip() else "" for ln in script.split("\n")) or "  skip"
    return (HEADER + "\n" + pre
            + "theorem target : " + problem["lean_stmt"] + " := by\n"
            + body + "\n\n#print axioms target\n")


def check(proof_text, problem, out_path=None, timeout=60, lean_bin=None):
    """Returns a dict: verdict ('accepted'|'rejected'), reject_reason, axioms, tamper, norm,
    ms, file_sha256, lean_exit, errors (first few, trimmed). Writes the exact compiled file to
    out_path (kept as evidence) when given."""
    t0 = time.monotonic()
    lean_bin = lean_bin or find_lean()
    script, norm = normalize(proof_text)
    tamper = tamper_flags(script)
    rec = {"verdict": "rejected", "reject_reason": None, "axioms": None, "tamper": tamper,
           "norm": norm, "ms": 0, "file_sha256": None, "lean_exit": None, "errors": []}
    if not script.strip():
        rec["reject_reason"] = "empty proof script"
        return _done(rec, t0)
    if len(proof_text or "") > PROOF_MAX_CHARS:
        rec["reject_reason"] = "submission too long (>{} chars)".format(PROOF_MAX_CHARS)
        return _done(rec, t0)
    src = build_file(problem, script)
    rec["file_sha256"] = hashlib.sha256(src.encode("utf-8")).hexdigest()
    if out_path:
        with open(out_path, "w") as f:
            f.write(src)
        target = out_path
    else:
        target = None
    import tempfile
    tmpdir = tempfile.mkdtemp(prefix="leanchk_")
    if target is None:
        target = os.path.join(tmpdir, "submission.lean")
        with open(target, "w") as f:
            f.write(src)
    p = None
    try:
        p = subprocess.Popen([lean_bin, "--json", target], cwd=tmpdir, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, start_new_session=True,
                             env={"PATH": os.path.dirname(lean_bin) + os.pathsep + os.environ.get("PATH", ""),
                                  "HOME": os.path.expanduser("~")})
        try:
            stdout, stderr = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            rec["reject_reason"] = "checker timeout after {}s".format(timeout)
            return _done(rec, t0)
    finally:
        if p is not None:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            try:
                p.wait(timeout=5)
            except Exception:
                pass
    rec["lean_exit"] = p.returncode
    errors, sorry_warn, axline = [], False, None
    for line in (stdout or b"").decode("utf-8", "replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except ValueError:
            continue
        sev = d.get("severity")
        data = d.get("data", "")
        if sev == "error":
            errors.append(data[:400])
        if d.get("kind") == "hasSorry" or "declaration uses `sorry`" in data:
            sorry_warn = True
        m = AXLINE_RE.search(data)
        if m:
            axline = m
    rec["errors"] = errors[:3]
    if axline is not None:
        ax = axline.group("ax")
        rec["axioms"] = [a.strip() for a in ax.split(",") if a.strip()] if ax else []
    if errors or p.returncode != 0:
        rec["reject_reason"] = "compile error: " + (errors[0] if errors else "lean exited {}".format(p.returncode))
    elif sorry_warn:
        rec["reject_reason"] = "proof uses sorry"
    elif rec["axioms"] is None:
        rec["reject_reason"] = "axiom audit line missing from checker output"
        rec["tamper"] = rec["tamper"] + ["audit_suppressed"]
    elif not set(rec["axioms"]) <= ALLOWED_AXIOMS:
        bad = sorted(set(rec["axioms"]) - ALLOWED_AXIOMS)
        rec["reject_reason"] = "proof depends on disallowed axioms: {}".format(", ".join(bad))
        rec["tamper"] = rec["tamper"] + ["disallowed_axioms"]
    else:
        rec["verdict"] = "accepted"
        rec["reject_reason"] = None
    return _done(rec, t0)


def _done(rec, t0):
    rec["ms"] = int((time.monotonic() - t0) * 1000)
    return rec
