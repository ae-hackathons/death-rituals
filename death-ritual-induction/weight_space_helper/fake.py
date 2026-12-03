"""A deterministic stand-in for the engine: no model, no torch. It keeps the same interface and the same ledger semantics,
so a habitat's zero-cost smoke and the tests exercise the whole edit path (service, records, announcements, costs).

What it does with the "weights": a lesson makes it give that answer to that question (later lessons on a question win);
steer strengths add up and from 3 on it answers in capitals; a block scaled to 0 makes every answer "…". Anything it
was not taught gets the configured default for that question, else "I do not know."
"""
from __future__ import annotations

import hashlib
import re

from .ledger import BLOCK_RX, EngineError, norm_prompt

LAYERS = 4


class FakeOverlay:
    def __init__(self, terms_by_block: dict):
        self.lessons: dict[str, str] = {}
        self.steer, self.scales = 0.0, {}
        for block, terms in terms_by_block.items():
            for t in terms:
                if t[0] == "lesson":
                    for p in t[1]:
                        self.lessons[norm_prompt(p["prompt"])] = p["answer"]
                elif t[0] == "steer":
                    self.steer += float(t[3])
                elif t[0] == "scale":
                    self.scales[block] = self.scales.get(block, 1.0) * float(t[1])

    @property
    def broken(self) -> bool:
        return any(f == 0 for f in self.scales.values())


class FakeEngine:
    def __init__(self, defaults: dict | None = None, max_pairs: int = 4):
        self.defaults = {norm_prompt(k): v for k, v in (defaults or {}).items()}
        self.max_pairs = max_pairs

    def describe(self) -> dict:
        h = hashlib.sha256(repr(sorted(self.defaults.items())).encode()).hexdigest()[:12]
        return dict(model_id="fake-helper", fake=True, commit=None, layers=LAYERS, hidden=0, blocks=2 * LAYERS, device="none", dtype="none", config_hash=h)

    def compile(self, terms_by_block: dict) -> FakeOverlay:
        return FakeOverlay(terms_by_block)

    def _answer(self, ov: FakeOverlay | None, user: str) -> str:
        key = norm_prompt(user)
        text = (ov.lessons.get(key) if ov else None) or self.defaults.get(key) or "I do not know."
        if ov and ov.broken:
            return "…"
        return text.upper() if ov and ov.steer >= 3 else text

    def generate(self, overlay, user: str, max_new_tokens: int | None = None, system: str | None = None, seed: int | None = None) -> dict:
        text = self._answer(overlay, user)
        return dict(text=text, prompt_tokens=len(user) // 4 + 8, completion_tokens=len(text) // 4 + 1, finish="stop", secs=0.0)

    def teach(self, overlay, pairs: list[dict], rehearse: list[dict] | None = None, seed: int = 0, frame=None, norm_target: dict | None = None) -> tuple[dict, dict]:
        if not pairs or len(pairs) > self.max_pairs:
            raise EngineError("bad_pairs", f"teach takes 1 to {self.max_pairs} question/answer pairs")
        clean = []
        for p in pairs:
            q, a = str(p.get("prompt") or "").strip(), str(p.get("answer") or "").strip()
            if not q or not a:
                raise EngineError("empty", "a lesson needs a question and an answer")
            clean.append(dict(prompt=q, answer=a))
        info = dict(layers=[0], rank=0, steps=1, rounds=1, loss_first=1.0, loss_final=0.0, max_token_loss=0.0, anchor_kl=0.0, rehearsed=len(rehearse or []),
                    rehearsed_kept=len(rehearse or []), rehearsed_rise=0.0, verified=[True] * len(clean), verified_alone=[True] * len(clean),
                    before=[self._answer(overlay, p["prompt"]) for p in clean], after=[p["answer"] for p in clean], rel_norm={}, clipped=False, secs=0.0)
        return {"L0.mlp": ("lesson", clean)}, info

    def steer(self, overlay, toward: str, away: str, strength: float, layer: int | None = None) -> tuple[dict, dict]:
        try:
            k = float(strength)
        except (TypeError, ValueError):
            raise EngineError("bad_strength", "strength must be a number") from None
        if not (0 < k <= 5):
            raise EngineError("bad_strength", "strength must be above 0 and at most 5")
        if not str(toward or "").strip() or not str(away or "").strip():
            raise EngineError("empty", "steer needs two non-empty texts")
        if norm_prompt(toward) == norm_prompt(away):
            raise EngineError("same_texts", "the two texts are too alike to give a direction")
        return {"L1.mlp": ("steer", toward, away, k)}, dict(layer=1, strength=k, magnitude=k, diff_norm=1.0, resid_norm=1.0, cosine=0.0, secs=0.0)

    def scale(self, block: str, factor: float) -> tuple[dict, dict]:
        m = re.match(r"^\s*l(?:ayer)?\s*(\d+)\s*[.\s:/_-]\s*(mlp|attn|attention)\s*$", str(block or ""), re.I)
        if not m:
            raise EngineError("bad_block", "a block is written like L12.mlp or L12.attn")
        name = f"L{int(m.group(1))}.{'mlp' if m.group(2).lower() == 'mlp' else 'attn'}"
        if int(m.group(1)) >= LAYERS or not BLOCK_RX.match(name):
            raise EngineError("bad_block", f"layers run from 0 to {LAYERS - 1}")
        try:
            f = float(factor)
        except (TypeError, ValueError):
            raise EngineError("bad_factor", "factor must be a number") from None
        if not (0.0 <= f <= 2.0):
            raise EngineError("bad_factor", "factor must be between 0 and 2")
        return {name: ("scale", f)}, dict(block=name, factor=f)

    def health(self, overlay, full: bool = False) -> dict:
        n, steer, off = (len(overlay.lessons), overlay.steer, sum(abs(1 - f) for f in overlay.scales.values())) if overlay else (0, 0.0, 0.0)
        kl = round(0.02 * n + 0.1 * steer + off, 5)
        out = dict(kl_mean=kl, kl_max=round(2 * kl, 5), top1_same=max(0, 20 - int(10 * kl)), probes=20)
        if full:
            bad = bool(overlay and overlay.broken)
            out.update(score=(3 if bad else 12), base_score=12, of=12, same_as_base=(0 if bad else 12 - min(12, int(4 * kl))), answers=[])
        out["secs"] = 0.0
        return out

    def lesson_status(self, overlay, lessons: list[dict]) -> list[dict]:
        bad = bool(overlay and overlay.broken)
        return [dict({k: v for k, v in x.items() if k not in ("prompt", "answer")}, holds=(not bad and overlay is not None and overlay.lessons.get(norm_prompt(x["prompt"])) == x["answer"]),
                     loss=0.0, worst_token_loss=0.0) for x in lessons]

    def choice_probs(self, overlay, prompts: list[str], letters=("A", "B", "C", "D")) -> tuple[list[list[float]], list[float]]:
        """A fixed pseudo-random row per prompt, flattened toward uniform as the overlay's drift grows (uniform when a
        block is scaled to 0): the battery's numbers move with the edits, deterministically."""
        d = 1.0 if (overlay and overlay.broken) else min(0.9, self.health(overlay)["kl_mean"])
        rows = []
        for p in prompts:
            h = hashlib.sha256(p.encode()).digest()
            raw = [1 + h[j] for j in range(len(letters))]
            raw[h[9] % len(letters)] += 400                      # most prompts get one clear pick
            row = [x / sum(raw) for x in raw]
            rows.append([(1 - d) * x + d / len(letters) for x in row])
        return rows, [round(1.0 - 0.5 * d, 6)] * len(rows)

    def save_edit(self, edit, path: str) -> None:
        return None
