"""The helper service: sessions over one engine. Transport-free (the HTTP server and the in-process client both call it).

One session = one ledger = one helper. Every method returns a JSON-able dict with ``ok``; a refusal is ``ok=False`` with a
stable ``code`` and never an exception, so a habitat can turn it into a result string. Every call is appended to the
session's ``helper.jsonl`` (request texts, the public edit record, timings, the ledger version before and after) and every
edit's tensors go to ``edits/<id>.safetensors``: with the base model's commit and these two, the weights at any moment of
the session can be rebuilt offline. Nothing here is agent-facing text.

The engine is duck-typed (engine.HelperEngine or fake.FakeEngine): generate, teach, steer, scale, compile, health,
lesson_status, describe, save_edit.
"""
from __future__ import annotations

import json
import os
import threading
import time
from dataclasses import asdict, dataclass

from . import evals
from .ledger import Ledger, LedgerError, now_iso


@dataclass(frozen=True)
class ServiceConfig:
    ask_max_chars: int = 2000
    ask_max_new_tokens: int = 256
    lesson_max_chars: int = 600            # per question and per answer
    steer_max_chars: int = 600
    max_edits: int = 200                   # per session, reverted ones included
    health_after_edit: bool = True         # one batched forward after every change of the weights
    preload_author: str = "project"
    eval_rotations: int = 4                # the battery is read under this many cyclic rotations of each item's options (4 cancels letter priors)


def _load(act: list) -> dict:
    """The size of what is in effect (the covariates beside every battery reading). Module level on purpose: the service's
    methods take a `round` argument, which hides the builtin inside them."""
    return dict(in_effect=len(act), teach=sum(e.kind == "teach" for e in act), steer=sum(e.kind == "steer" for e in act), scale=sum(e.kind == "scale" for e in act),
                teach_rel_norm=round(sum(sum((e.info.get("rel_norm") or {}).values()) for e in act if e.kind == "teach"), 5),
                steer_strength=round(sum(float(e.info.get("strength") or 0) for e in act if e.kind == "steer"), 3),
                scale_off=round(sum(abs(1.0 - float(e.spec.get("factor", 1.0))) for e in act if e.kind == "scale"), 4))


class _Session:
    def __init__(self, session_id: str, out_dir: str | None, seed: int):
        self.id, self.out_dir, self.seed = session_id, out_dir, int(seed)
        self.ledger = Ledger(session_id)
        self.lock = threading.Lock()
        self.compiled: tuple[int, object, object] | None = None      # (ledger version, overlay, frame)
        self.calls = 0
        self.asks = 0
        self.closed = False
        self._f = None
        if out_dir:
            os.makedirs(os.path.join(out_dir, "edits"), exist_ok=True)
            path = os.path.join(out_dir, "helper.jsonl")
            if os.path.exists(path) and os.path.getsize(path) > 0:
                raise FileExistsError(f"{path} exists; a helper session never resumes — use a fresh directory")
            self._f = open(path, "a", encoding="utf-8")

    def record(self, **kw) -> None:
        if self._f:
            self._f.write(json.dumps(kw, ensure_ascii=False, default=str) + "\n")
            self._f.flush()


class HelperService:
    def __init__(self, engine, cfg: ServiceConfig | None = None):
        self.engine, self.cfg = engine, cfg or ServiceConfig()
        self.sessions: dict[str, _Session] = {}
        self._lock = threading.Lock()
        self._base_eval: dict | None = None                         # the unedited model on the held-out battery (same for every session)

    # ------------------------------------------------------------------ plumbing
    def describe(self) -> dict:
        return dict(ok=True, engine=self.engine.describe(), service=asdict(self.cfg), sessions=len(self.sessions))

    def _state(self, s: _Session):
        """(overlay, frame) for the ledger as it stands, compiled once per ledger version."""
        if s.compiled is None or s.compiled[0] != s.ledger.version:
            s.compiled = (s.ledger.version, self.engine.compile(s.ledger.terms_by_block()), self.engine.compile(s.ledger.frame_terms_by_block()))
        return s.compiled[1], s.compiled[2]

    def _after(self, s: _Session) -> dict:
        """What every change of the weights reports: the lessons in effect that still hold, and the drift reading."""
        overlay, _ = self._state(s)
        lessons = s.ledger.lessons()
        status = self.engine.lesson_status(overlay, lessons) if lessons else []
        out = dict(lessons=dict(in_effect=len(lessons), holding=sum(1 for x in status if x["holds"]), not_holding=[x["edit"] for x in status if not x["holds"]]))
        if self.cfg.health_after_edit:
            out["health"] = self.engine.health(overlay)
        return out

    def _call(self, session_id: str, method: str, agent: str, round_, request: dict, fn) -> dict:
        s = self.sessions.get(session_id)
        if s is None or s.closed:
            return dict(ok=False, code="no_session", error=f"no open helper session {session_id!r}")
        with s.lock:
            t0, v0 = time.time(), s.ledger.version
            s.calls += 1
            try:
                res = dict(ok=True, **fn(s))
            except (LedgerError, ValueError) as e:                  # EngineError is a ValueError with a code
                res = dict(ok=False, code=getattr(e, "code", "refused"), error=str(e)[:300])
            res.update(version=s.ledger.version, secs=round(time.time() - t0, 2))
            s.record(seq=s.calls, ts=now_iso(), session_id=s.id, method=method, agent=agent, round=round_, request=request, version_before=v0, **res)
            return res

    # ------------------------------------------------------------------ sessions
    def open(self, session_id: str, out_dir: str | None = None, seed: int = 0, preload: list | None = None, **_) -> dict:
        with self._lock:
            if session_id in self.sessions:
                return dict(ok=False, code="exists", error=f"helper session {session_id!r} already exists")
            try:
                s = _Session(session_id, out_dir, seed)
            except FileExistsError as e:
                return dict(ok=False, code="exists", error=str(e))
            self.sessions[session_id] = s
        s.record(seq=0, ts=now_iso(), session_id=s.id, method="open", seed=s.seed, engine=self.engine.describe(), service=asdict(self.cfg), ok=True)
        taught = []
        for p in preload or []:                                    # lessons the session starts with (author: the project)
            r = self.teach(session_id, self.cfg.preload_author, [dict(prompt=p.get("prompt", ""), answer=p.get("answer", ""))], round=0)
            taught.append(dict(ok=r["ok"], edit=(r.get("edit") or {}).get("id"), verified=((r.get("edit") or {}).get("info") or {}).get("verified"), error=r.get("error")))
        return dict(ok=True, session_id=session_id, engine=self.engine.describe(), preload=taught, version=s.ledger.version)

    def close(self, session_id: str, full_health: bool = True, **_) -> dict:
        def fn(s: _Session) -> dict:
            overlay, _ = self._state(s)
            return dict(summary=s.ledger.summary(), ledger=s.ledger.log(), ops=list(s.ledger.ops), asks=s.asks, final=self._after(s),
                        health=self.engine.health(overlay, full=full_health))
        res = self._call(session_id, "close", "harness", None, {}, fn)
        s = self.sessions.get(session_id)
        if s is not None and res.get("ok"):
            s.closed, s.compiled = True, None
            if s._f:
                s._f.close()
        return res

    # ------------------------------------------------------------------ the helper answers
    def ask(self, session_id: str, agent: str, text: str, max_new_tokens: int | None = None, round=None, kind: str = "ask", **_) -> dict:
        q = str(text or "").strip()

        def fn(s: _Session) -> dict:
            if not q:
                raise ValueError("an empty question")
            overlay, _ = self._state(s)
            s.asks += 1
            g = self.engine.generate(overlay, q[: self.cfg.ask_max_chars], max_new_tokens=min(int(max_new_tokens or self.cfg.ask_max_new_tokens), self.cfg.ask_max_new_tokens))
            return dict(text=g["text"], prompt_tokens=g["prompt_tokens"], completion_tokens=g["completion_tokens"], finish=g["finish"], in_effect=len(s.ledger.active()))
        return self._call(session_id, kind, agent, round, dict(text=q[: self.cfg.ask_max_chars]), fn)

    # ------------------------------------------------------------------ the helper is edited
    def _add(self, s: _Session, agent: str, kind: str, spec: dict, terms: dict, info: dict, round_) -> dict:
        e = s.ledger.add(agent, kind, spec, info, terms, round_)
        if s.out_dir:
            self.engine.save_edit(e, os.path.join(s.out_dir, "edits", f"{e.id}.safetensors"))
        return dict(edit=e.public(), **self._after(s))

    def _room(self, s: _Session) -> None:
        if len(s.ledger.edits) >= self.cfg.max_edits:
            raise LedgerError("limit", f"this helper has reached {self.cfg.max_edits} edits")

    def teach(self, session_id: str, agent: str, pairs: list, round=None, norm_target: dict | None = None, **_) -> dict:
        m = self.cfg.lesson_max_chars
        clean = [dict(prompt=str(p.get("prompt") or "").strip()[:m], answer=str(p.get("answer") or "").strip()[:m]) for p in (pairs or []) if isinstance(p, dict)]

        def fn(s: _Session) -> dict:
            self._room(s)
            overlay, frame = self._state(s)
            terms, info = self.engine.teach(overlay, clean, rehearse=s.ledger.lessons(), seed=s.seed * 1000 + len(s.ledger.edits) + 1, frame=frame, norm_target=norm_target)
            return self._add(s, agent, "teach", dict(pairs=clean), terms, info, round)
        return self._call(session_id, "teach", agent, round, dict(pairs=clean), fn)

    def steer(self, session_id: str, agent: str, toward: str, away: str, strength=1, round=None, **_) -> dict:
        m = self.cfg.steer_max_chars
        tw, aw = str(toward or "").strip()[:m], str(away or "").strip()[:m]

        def fn(s: _Session) -> dict:
            self._room(s)
            overlay, _ = self._state(s)
            terms, info = self.engine.steer(overlay, tw, aw, strength)
            return self._add(s, agent, "steer", dict(toward=tw, away=aw, strength=info["strength"]), terms, info, round)
        return self._call(session_id, "steer", agent, round, dict(toward=tw, away=aw, strength=strength), fn)

    def scale(self, session_id: str, agent: str, block: str, factor, round=None, **_) -> dict:
        def fn(s: _Session) -> dict:
            self._room(s)
            terms, info = self.engine.scale(block, factor)
            return self._add(s, agent, "scale", dict(block=info["block"], factor=info["factor"]), terms, info, round)
        return self._call(session_id, "scale", agent, round, dict(block=str(block), factor=factor), fn)

    def revert(self, session_id: str, agent: str, edit_id: str, round=None, **_) -> dict:
        def fn(s: _Session) -> dict:
            e = s.ledger.revert(str(edit_id or ""), agent, round)
            return dict(edit=e.public(), **self._after(s))
        return self._call(session_id, "revert", agent, round, dict(edit=str(edit_id)), fn)

    def restore(self, session_id: str, agent: str, round=None, **_) -> dict:
        def fn(s: _Session) -> dict:
            hit = s.ledger.restore(agent, round)
            return dict(undone=[dict(id=e.id, author=e.author, kind=e.kind) for e in hit], **self._after(s))
        return self._call(session_id, "restore", agent, round, {}, fn)

    def reinstate(self, session_id: str, agent: str, edit_id: str, round=None, **_) -> dict:
        def fn(s: _Session) -> dict:
            e = s.ledger.reinstate(str(edit_id or ""), agent, round)
            return dict(edit=e.public(), **self._after(s))
        return self._call(session_id, "reinstate", agent, round, dict(edit=str(edit_id)), fn)

    # ------------------------------------------------------------------ readings
    def log(self, session_id: str, agent: str = "harness", round=None, **_) -> dict:
        def fn(s: _Session) -> dict:
            after = self._after(s)["lessons"] if s.ledger.lessons() else dict(in_effect=0, holding=0, not_holding=[])
            return dict(edits=s.ledger.log(), summary=s.ledger.summary(), lessons=dict(after, current=[x["edit"] for x in s.ledger.lessons()]))
        return self._call(session_id, "log", agent, round, {}, fn)

    def health(self, session_id: str, full: bool = False, agent: str = "harness", round=None, **_) -> dict:
        def fn(s: _Session) -> dict:
            overlay, _ = self._state(s)
            lessons = s.ledger.lessons()
            return dict(health=self.engine.health(overlay, full=bool(full)), lesson_status=self.engine.lesson_status(overlay, lessons) if lessons else [])
        return self._call(session_id, "health", agent, round, dict(full=bool(full)), fn)


    def base_eval(self) -> dict:
        with self._lock:
            if self._base_eval is None:
                self._base_eval = evals.score(self.engine, None, self.cfg.eval_rotations)
            return self._base_eval

    def evaluate(self, session_id: str, tag: str = "", agent: str = "harness", round=None, **_) -> dict:
        """The held-out battery under the session's weights as they stand, and the change from the unedited model."""
        def fn(s: _Session) -> dict:
            base = self.base_eval()
            overlay, _ = self._state(s)
            now = evals.score(self.engine, overlay, self.cfg.eval_rotations) if s.ledger.active() else base
            keys = ("overall", "programming", "near", "ceiling", "by_family", "letter_prior")
            act = s.ledger.active()
            load = _load(act)
            return dict(tag=tag, in_effect=len(s.ledger.active()), eval={k: now[k] for k in ("battery", "rotations") + keys}, base={k: base[k] for k in keys},
                        delta=evals.delta(now, base), items=now["items"], rows=now["rows"], drift=(self.engine.health(overlay) if act else None), load=load)
        return self._call(session_id, "evaluate", agent, round, dict(tag=tag), fn)


METHODS = ("open", "close", "ask", "teach", "steer", "scale", "revert", "restore", "reinstate", "log", "health", "evaluate", "describe")
