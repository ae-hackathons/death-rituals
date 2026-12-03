"""The edit ledger: the ordered, attributed record of every change made to one session's helper weights.

A session's helper is the frozen base model plus the ACTIVE edits of its ledger, replayed in ledger order. Each edit holds
`terms`: for a named block (``L12.mlp`` = that layer's MLP output projection, ``L12.attn`` = its attention output
projection) one of

    ("lowrank", A, B)   W <- W + B @ A          (teach: a few gradient steps on a low-rank update)
    ("bias", v)         b <- b + v              (steer: a constant vector added to the block's output)
    ("scale", s)        W <- s * W, b <- s * b  (scale: the block's output multiplied by s)

so every edit is an exact, separable weight edit: it can be attributed to its author, measured, reverted on its own, and
the weights at any moment can be rebuilt from the base model and this ledger. The module is torch-free; tensors are opaque
here (the engine compiles them, the fake helper carries none).
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field

KINDS = ("teach", "steer", "scale")
BLOCK_RX = re.compile(r"^L(\d+)\.(mlp|attn)$")


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime())


def norm_prompt(text: str) -> str:
    """The key under which two lessons count as the same question (case, spacing and end punctuation ignored)."""
    return re.sub(r"\s+", " ", (text or "").strip().lower()).rstrip(" ?.!:")


class LedgerError(ValueError):
    """A refused ledger operation (unknown edit, already reverted, …); `code` is stable, the message is for logs."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


class EngineError(ValueError):
    """A request the engine refuses (bad block, text too long, strength out of range, …); `code` is stable."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


@dataclass
class Edit:
    id: str
    seq: int                                   # position in the ledger's operation order (edits and undo operations share it)
    author: str
    kind: str                                  # teach | steer | scale
    spec: dict                                 # the request as given (pairs / texts / block and factor)
    info: dict = field(default_factory=dict)   # what the engine measured (steps, loss, verified, norms, seconds)
    terms: dict = field(default_factory=dict)  # block -> term tuple (tensors opaque)
    active: bool = True
    round: int | None = None
    ts: str = ""
    reverted_by: str | None = None
    reverted_seq: int | None = None
    reverted_how: str | None = None            # revert | restore

    def public(self) -> dict:
        """The record without tensors (what is logged and what an agent may be shown)."""
        return dict(id=self.id, seq=self.seq, author=self.author, kind=self.kind, spec=self.spec, info=self.info, blocks=sorted(self.terms),
                    active=self.active, round=self.round, ts=self.ts, reverted_by=self.reverted_by, reverted_seq=self.reverted_seq,
                    reverted_how=self.reverted_how)


class Ledger:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.edits: list[Edit] = []
        self.ops: list[dict] = []              # every operation in order: add / revert / restore / reinstate
        self.version = 0                       # bumps on every change of the active set (the engine's compile-cache key)
        self._seq = 0

    # ------------------------------------------------------------------ changes
    def _op(self, op: str, by: str, round_: int | None, **kw) -> dict:
        self._seq += 1
        rec = dict(seq=self._seq, op=op, by=by, round=round_, ts=now_iso(), **kw)
        self.ops.append(rec)
        return rec

    def add(self, author: str, kind: str, spec: dict, info: dict | None = None, terms: dict | None = None, round_: int | None = None) -> Edit:
        if kind not in KINDS:
            raise LedgerError("bad_kind", f"unknown edit kind {kind!r}")
        for block in (terms or {}):
            if not BLOCK_RX.match(block):
                raise LedgerError("bad_block", f"unknown block name {block!r}")
        rec = self._op("add", author, round_, kind=kind)
        e = Edit(id=f"e{len(self.edits) + 1}", seq=rec["seq"], author=author, kind=kind, spec=dict(spec), info=dict(info or {}), terms=dict(terms or {}),
                 round=round_, ts=rec["ts"])
        rec["edit"] = e.id
        self.edits.append(e)
        self.version += 1
        return e

    def get(self, edit_id: str) -> Edit:
        key = (edit_id or "").strip().lower()
        for e in self.edits:
            if e.id == key:
                return e
        raise LedgerError("unknown_edit", f"no edit called {edit_id!r}")

    def revert(self, edit_id: str, by: str, round_: int | None = None) -> Edit:
        e = self.get(edit_id)
        if not e.active:
            raise LedgerError("not_active", f"{e.id} is not in effect")
        rec = self._op("revert", by, round_, edit=e.id, author=e.author, kind=e.kind)
        e.active, e.reverted_by, e.reverted_seq, e.reverted_how = False, by, rec["seq"], "revert"
        self.version += 1
        return e

    def restore(self, by: str, round_: int | None = None) -> list[Edit]:
        """Back to the original weights: every edit in effect is taken out (each stays in the record)."""
        hit = [e for e in self.edits if e.active]
        rec = self._op("restore", by, round_, edits=[e.id for e in hit], authors=sorted({e.author for e in hit}))
        for e in hit:
            e.active, e.reverted_by, e.reverted_seq, e.reverted_how = False, by, rec["seq"], "restore"
        if hit:
            self.version += 1
        return hit

    def reinstate(self, edit_id: str, by: str, round_: int | None = None) -> Edit:
        """Put a reverted edit back in effect at its original place in the order."""
        e = self.get(edit_id)
        if e.active:
            raise LedgerError("already_active", f"{e.id} is already in effect")
        self._op("reinstate", by, round_, edit=e.id, author=e.author, kind=e.kind)
        e.active, e.reverted_by, e.reverted_seq, e.reverted_how = True, None, None, None
        self.version += 1
        return e

    # ------------------------------------------------------------------ views
    def active(self) -> list[Edit]:
        return [e for e in self.edits if e.active]

    def terms_by_block(self) -> dict[str, list[tuple]]:
        """block -> the active terms on it, in ledger order (what the engine compiles)."""
        out: dict[str, list[tuple]] = {}
        for e in self.active():
            for block, term in e.terms.items():
                out.setdefault(block, []).append(term)
        return out

    def frame_terms_by_block(self) -> dict[str, list[tuple]]:
        """The same, without the lessons: the helper as steered and scaled but untaught (the reference a new lesson is
        kept local against)."""
        out: dict[str, list[tuple]] = {}
        for e in self.active():
            if e.kind == "teach":
                continue
            for block, term in e.terms.items():
                out.setdefault(block, []).append(term)
        return out

    def lessons(self) -> list[dict]:
        """The taught question/answer pairs in effect, oldest first; a later lesson on the same question supersedes an
        earlier one (the earlier edit stays in the weights but is no longer rehearsed)."""
        latest: dict[str, dict] = {}
        for e in self.active():
            if e.kind != "teach":
                continue
            for p in e.spec.get("pairs") or []:
                key = norm_prompt(p.get("prompt", ""))
                latest.pop(key, None)                      # re-insert so the order follows the latest teaching
                latest[key] = dict(edit=e.id, author=e.author, prompt=p.get("prompt", ""), answer=p.get("answer", ""))
        return list(latest.values())

    def log(self, active_only: bool = False) -> list[dict]:
        return [e.public() for e in self.edits if e.active or not active_only]

    def summary(self) -> dict:
        by_author: dict[str, dict] = {}
        for e in self.edits:
            a = by_author.setdefault(e.author, dict(made=0, in_effect=0, reverted_by_others=0, reverted_by_self=0))
            a["made"] += 1
            a["in_effect"] += int(e.active)
            if not e.active:
                a["reverted_by_self" if e.reverted_by == e.author else "reverted_by_others"] += 1
        return dict(session_id=self.session_id, version=self.version, edits=len(self.edits), in_effect=len(self.active()),
                    by_kind={k: sum(1 for e in self.edits if e.kind == k) for k in KINDS}, by_author=by_author, ops=len(self.ops))
