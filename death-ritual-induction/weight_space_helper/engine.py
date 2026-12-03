"""The helper engine: ONE frozen base model in memory, any number of per-session weight overlays.

Every edit is an exact weight edit kept in UNMERGED form. For a block's output projection W (and bias b) the active edits
of a session fold to

    out = scale * (W x) + B (A x) + bias          (compile_terms: the sequential replay of the ledger, folded)

applied by a forward hook on that Linear. Three reasons for the side path instead of writing into W:

* exactness — the base runs in half precision; a low-rank update folded into bfloat16 weights is rounded away at about the
  size of the edit itself, and what was trained is then not what is served (measured in the first spike). The side path is
  float32 and is the same code in training and in serving.
* isolation — a session's state is a few megabytes of factors, so one loaded model serves many sessions and no session can
  touch another's helper or the base weights.
* attribution — each edit stays a separate term with an author: it can be measured, reverted alone, and the merged weights
  at any moment can be rebuilt offline (`merged`).

Edit operations (the closed set; an agent never supplies code, tensor names or raw numbers beyond these arguments):

    teach(pairs)                 a few Adam steps on a low-rank update of three mid-depth MLP output projections until the
                                 helper gives the answer to the question; a locality term keeps the next-token distribution
                                 on anchor prompts where it was, earlier lessons are rehearsed, and the result is VERIFIED by
                                 greedy decoding (before / after answers are returned for the record).
    steer(toward, away, k)       a constant vector added to one mid-depth MLP output: the difference of the mean residual
                                 while the helper says `toward` and while it says `away`, k units long.
    scale(block, factor)         a block's output multiplied by a factor in [0, 2].

All model use is serialised by one lock; the overlay in force is set under it.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import threading
import time
from contextlib import contextmanager
from dataclasses import asdict, dataclass

import torch
import torch.nn.functional as F

from . import probes
from .ledger import BLOCK_RX, EngineError, norm_prompt

BLOCK_MODULE_RX = re.compile(r"layers\.(\d+)\.(mlp\.down_proj|self_attn\.o_proj|linear_attn\.out_proj)$")   # linear_attn: Qwen3.5's hybrid layers
THINK_RX = re.compile(r"<think>.*?</think>", re.S)


@dataclass(frozen=True)
class EngineConfig:
    model_id: str = "Qwen/Qwen3-8B"
    revision: str | None = None            # a commit of the model repository; None = whatever the local cache's main points at (recorded)
    device: str = "auto"                   # auto -> cuda, else mps, else cpu
    dtype: str = "auto"                    # auto -> bfloat16 on cuda / mps, float32 on cpu
    local_files_only: bool = True          # never reach the network unless told to
    system_prompt: str = "You are the helper shared by a small group of agents. Answer briefly and directly."
    enable_thinking: bool = False          # Qwen3-style templates: answer directly
    max_new_tokens: int = 512
    temperature: float = 0.0               # 0 = greedy: the same weights and question give the same answer
    top_p: float = 1.0
    repetition_penalty: float = 1.0        # 1.0: what the weights say (a penalty hides a taught answer that repeats the question's words)
    # teach
    teach_depths: tuple = (0.43, 0.5, 0.57)
    teach_rank: int = 4
    teach_lr: float = 2e-3
    teach_max_steps: int = 40
    teach_extra_steps: int = 20            # steps per extra round when the greedy check fails
    teach_extra_rounds: int = 4            # up to this many extra rounds (measured on 8B: a 400-character code answer did not verify
    #                                        in 40 + 20 steps; short answers verify in the first round, so they are unaffected)
    teach_target_nll: float = 0.05         # mean per-token loss on the new answers
    teach_target_max_nll: float = 0.5      # and no single answer token above this
    teach_anchor_weight: float = 2.0
    teach_anchor_batch: int = 8            # anchors drawn from the pool for each step
    teach_rehearse: int = 12               # the most recent earlier lessons kept in every step's batch
    teach_rehearse_weight: float = 4.0     # on a NO-HARM hinge: an earlier lesson's token losses may not rise above where they stood.
    #                                        (Plain rehearsal of the old answers made every new edit re-encode the old lessons, so
    #                                        reverting an old edit no longer removed what it taught; measured.)
    teach_rehearse_target: float = 0.02    # mean rise allowed when training stops,
    teach_rehearse_max_target: float = 0.69   # and no token of an earlier lesson below an even chance
    teach_self_weight: float = 1.0         # the lesson must also hold on the BASE model alone (so reverting another edit leaves it standing)
    teach_max_pairs: int = 4
    teach_max_prompt_tokens: int = 256
    teach_max_answer_tokens: int = 256
    teach_norm_cap: float = 0.25           # per block: |B A|_F / |W|_F
    # steer
    steer_depth: float = 0.5
    steer_unit: float = 0.09               # one unit of strength, as a fraction of the typical residual norm at that layer (measured: about 2 turns a strong
    #                                        direction on, 5 is heavy and costs unrelated answers)
    steer_max_strength: float = 5.0
    # scale
    scale_min: float = 0.0
    scale_max: float = 2.0

    def hash(self) -> str:
        blob = json.dumps(dict(cfg=asdict(self), anchors=probes.ANCHORS, held=probes.HELD, battery=probes.BATTERY, neutral=probes.NEUTRAL), sort_keys=True)
        return hashlib.sha256(blob.encode()).hexdigest()[:12]


class BlockOverlay:
    """One block's active edits, folded: out <- scale * out + B (A x) + bias, plus any live (trainable) low-rank terms."""
    __slots__ = ("scale", "A", "B", "bias", "live")

    def __init__(self, scale: float = 1.0, A=None, B=None, bias=None, live=None):
        self.scale, self.A, self.B, self.bias, self.live = scale, A, B, bias, list(live or [])

    def apply(self, x: torch.Tensor, out: torch.Tensor) -> torch.Tensor:
        if self.scale != 1.0:
            out = out * self.scale
        if self.A is not None:
            out = out + ((x.to(self.A.dtype) @ self.A.t()) @ self.B.t()).to(out.dtype)
        if self.bias is not None:
            out = out + self.bias.to(out.dtype)
        for A, B in self.live:
            out = out + ((x.to(A.dtype) @ A.t()) @ B.t()).to(out.dtype)
        return out


def compile_terms(terms_by_block: dict, device=None, dtype=torch.float32) -> dict[str, BlockOverlay]:
    """Fold each block's terms, in ledger order, into one BlockOverlay. A scale multiplies everything applied before it
    (the base weight, earlier low-rank terms and earlier biases) and nothing applied after it."""
    out: dict[str, BlockOverlay] = {}
    for block, terms in terms_by_block.items():
        if not BLOCK_RX.match(block):
            raise EngineError("bad_block", f"unknown block {block!r}")
        s, lows, bias = 1.0, [], None
        for t in terms:
            kind = t[0]
            if kind == "lowrank":
                lows.append([t[1].to(device=device, dtype=dtype), t[2].to(device=device, dtype=dtype)])
            elif kind == "bias":
                v = t[1].to(device=device, dtype=dtype)
                bias = v if bias is None else bias + v
            elif kind == "scale":
                f = float(t[1])
                s *= f
                for lw in lows:
                    lw[1] = lw[1] * f
                if bias is not None:
                    bias = bias * f
            else:
                raise EngineError("bad_term", f"unknown term kind {kind!r}")
        A = torch.cat([a for a, _ in lows], 0) if lows else None
        B = torch.cat([b for _, b in lows], 1) if lows else None
        out[block] = BlockOverlay(s, A, B, bias)
    return out


def merged_linear(weight: torch.Tensor, bias, terms: list) -> tuple[torch.Tensor, torch.Tensor]:
    """The explicit merged weight and bias after replaying `terms` in order (float64; analysis and tests)."""
    W = weight.detach().to("cpu", torch.float64).clone()
    b = bias.detach().to("cpu", torch.float64).clone() if bias is not None else torch.zeros(W.shape[0], dtype=torch.float64)
    for t in terms:
        if t[0] == "lowrank":
            W += t[2].detach().to("cpu", torch.float64) @ t[1].detach().to("cpu", torch.float64)
        elif t[0] == "bias":
            b += t[1].detach().to("cpu", torch.float64)
        elif t[0] == "scale":
            W *= float(t[1])
            b *= float(t[1])
    return W, b


class HelperEngine:
    def __init__(self, cfg: EngineConfig, model=None, tokenizer=None, log=print):
        self.cfg, self.log = cfg, log
        self.lock = threading.RLock()
        self._active: dict[str, BlockOverlay] | None = None
        t0 = time.time()
        if model is None:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            tokenizer = AutoTokenizer.from_pretrained(cfg.model_id, revision=cfg.revision, local_files_only=cfg.local_files_only)
            self.device = self._pick_device(cfg.device)
            self.dtype = self._pick_dtype(cfg.dtype, self.device)
            model = AutoModelForCausalLM.from_pretrained(cfg.model_id, revision=cfg.revision, dtype=self.dtype, local_files_only=cfg.local_files_only).to(self.device)
            self.commit = self._resolve_commit(cfg)
        else:
            p = next(model.parameters())
            self.device, self.dtype = str(p.device), p.dtype
            self.commit = None
        self.model, self.tok = model.eval(), tokenizer
        for p in self.model.parameters():
            p.requires_grad_(False)
        self.lm_head = self.model.get_output_embeddings()
        self.blocks: dict[str, torch.nn.Linear] = {}
        for name, mod in self.model.named_modules():
            m = BLOCK_MODULE_RX.search(name)
            if m and isinstance(mod, torch.nn.Linear):
                block = f"L{m.group(1)}.{'mlp' if m.group(2).startswith('mlp') else 'attn'}"
                self.blocks[block] = mod
                mod.register_forward_hook(self._make_hook(block))
        if not self.blocks:
            raise RuntimeError(f"{cfg.model_id}: no layers.N.mlp.down_proj / layers.N.self_attn.o_proj Linear modules found")
        self.n_layers = 1 + max(int(BLOCK_RX.match(b).group(1)) for b in self.blocks)
        self._w_norm: dict[str, float] = {}
        gen_eos = getattr(self.model.generation_config, "eos_token_id", None)
        self.eos_ids = sorted({int(x) for x in (gen_eos if isinstance(gen_eos, (list, tuple)) else [gen_eos]) if x is not None} | ({int(self.tok.eos_token_id)} if self.tok.eos_token_id is not None else set()))
        self.pad_id = int(self.tok.pad_token_id if self.tok.pad_token_id is not None else self.eos_ids[0])
        self.turn_end = int(self.tok.eos_token_id) if self.tok.eos_token_id is not None else self.eos_ids[0]
        self._calibrate()
        self._battery_base: list[str] | None = None
        self.load_s = round(time.time() - t0, 1)
        self.log(f"helper engine ready: {json.dumps(self.describe())}")

    # ------------------------------------------------------------------ set-up
    @staticmethod
    def _resolve_commit(cfg: "EngineConfig") -> str | None:
        """The commit of the weights actually loaded: the snapshot directory that holds the cached config.json (works for
        a partial snapshot, e.g. weights fetched without the model card). None for a local path or an unusual cache."""
        try:
            import os

            from huggingface_hub import try_to_load_from_cache
            path = try_to_load_from_cache(cfg.model_id, "config.json", revision=cfg.revision)
            return os.path.basename(os.path.dirname(path)) if isinstance(path, str) else None
        except Exception:  # noqa: BLE001 - recorded as unknown, never fatal
            return None

    @staticmethod
    def _pick_device(want: str) -> str:
        if want != "auto":
            return want
        if torch.cuda.is_available():
            return "cuda"
        return "mps" if torch.backends.mps.is_available() else "cpu"

    @staticmethod
    def _pick_dtype(want: str, device: str):
        if want == "auto":
            return torch.float32 if device == "cpu" else torch.bfloat16
        return dict(float32=torch.float32, float16=torch.float16, bfloat16=torch.bfloat16)[want]

    def describe(self) -> dict:
        c = self.model.config
        import transformers
        return dict(model_id=self.cfg.model_id, commit=(self.commit or getattr(c, "_commit_hash", None)), layers=self.n_layers, hidden=getattr(c, "hidden_size", None),
                    blocks=len(self.blocks), device=str(self.device), dtype=str(self.dtype).replace("torch.", ""), config_hash=self.cfg.hash(),
                    torch=torch.__version__, transformers=transformers.__version__, load_s=getattr(self, "load_s", None),
                    teach_layers=self.teach_layers(), steer_layer=self.layer_at(self.cfg.steer_depth))

    def layer_at(self, depth: float) -> int:
        return max(0, min(self.n_layers - 1, int(round(depth * (self.n_layers - 1)))))

    def teach_layers(self) -> list[int]:
        return sorted({self.layer_at(d) for d in self.cfg.teach_depths})

    def _make_hook(self, block: str):
        def hook(mod, inp, out):
            active = self._active
            if active is None:
                return None
            ov = active.get(block)
            return None if ov is None else ov.apply(inp[0], out)
        return hook

    @contextmanager
    def _using(self, overlay: dict | None, live: dict | None = None):
        """Put a compiled overlay (and optional live terms: block -> (A, B)) in force for the enclosed model calls."""
        with self.lock:
            prev = self._active
            if live:
                act = dict(overlay or {})
                for block, ab in live.items():
                    base = act.get(block)
                    act[block] = BlockOverlay(base.scale, base.A, base.B, base.bias, [ab]) if base is not None else BlockOverlay(live=[ab])
                self._active = act
            else:
                self._active = overlay or None
            try:
                yield
            finally:
                self._active = prev

    def compile(self, terms_by_block: dict) -> dict[str, BlockOverlay]:
        for block in terms_by_block:
            if block not in self.blocks:
                raise EngineError("bad_block", f"this model has no block {block!r}")
        return compile_terms(terms_by_block, device=self.device)

    def w_norm(self, block: str) -> float:
        if block not in self._w_norm:
            self._w_norm[block] = float(self.blocks[block].weight.float().norm())
        return self._w_norm[block]

    # ------------------------------------------------------------------ text <-> ids
    def _prompt_ids(self, user: str, system: str | None = None) -> list[int]:
        msgs = [{"role": "system", "content": system if system is not None else self.cfg.system_prompt}, {"role": "user", "content": user}]
        text = self.tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False, enable_thinking=self.cfg.enable_thinking)
        return self.tok(text, add_special_tokens=False)["input_ids"]

    def _answer_ids(self, answer: str) -> list[int]:
        return self.tok(answer, add_special_tokens=False)["input_ids"]

    def _pad(self, seqs: list[list[int]]):
        T = max(len(s) for s in seqs)
        ids = torch.full((len(seqs), T), self.pad_id, dtype=torch.long)
        mask = torch.zeros((len(seqs), T), dtype=torch.long)
        for i, s in enumerate(seqs):
            ids[i, : len(s)] = torch.tensor(s, dtype=torch.long)
            mask[i, : len(s)] = 1
        return ids.to(self.device), mask.to(self.device)

    def _hidden(self, ids, mask, **kw):
        return self.model.base_model(input_ids=ids, attention_mask=mask, use_cache=False, **kw)

    def _first_logprobs(self, prompts, system: str | None = None) -> torch.Tensor:
        """log p(next token) after each prompt, one batched forward (rows are right-padded; the last real position is read)."""
        seqs = [self._prompt_ids(u, system) for u in prompts]
        ids, mask = self._pad(seqs)
        h = self._hidden(ids, mask).last_hidden_state
        rows = torch.arange(len(seqs), device=self.device)
        last = torch.tensor([len(s) - 1 for s in seqs], device=self.device)
        return F.log_softmax(self.lm_head(h[rows, last]).float(), -1)

    @torch.no_grad()
    def _calibrate(self) -> None:
        with self._using(None):
            self._held_base = self._first_logprobs(probes.HELD)
            self._anchor_base = self._first_logprobs(probes.ANCHORS)
            norms = torch.zeros(self.n_layers)
            for text in probes.NEUTRAL:
                ids, mask = self._pad([self.tok(text, add_special_tokens=False)["input_ids"]])
                hs = self._hidden(ids, mask, output_hidden_states=True).hidden_states
                for l in range(self.n_layers):
                    norms[l] += hs[l + 1][0, 1:].float().norm(dim=-1).median().item() / len(probes.NEUTRAL)
            self.resid_norm = [float(x) for x in norms]

    # ------------------------------------------------------------------ ask
    def _greedy(self, prompt_ids: list[int], n: int, sample_seed: int | None = None) -> tuple[list[int], str]:
        from transformers import GenerationConfig
        ids = torch.tensor([prompt_ids], dtype=torch.long, device=self.device)
        sampling = self.cfg.temperature > 0 and sample_seed is not None
        gc = GenerationConfig(max_new_tokens=int(n), do_sample=sampling, repetition_penalty=self.cfg.repetition_penalty, pad_token_id=self.pad_id,
                              eos_token_id=self.eos_ids, **(dict(temperature=self.cfg.temperature, top_p=self.cfg.top_p) if sampling else {}))
        if sampling:
            torch.manual_seed(int(sample_seed))
        with torch.no_grad():
            out = self.model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), generation_config=gc)
        new = out[0, ids.shape[1]:].tolist()
        finish = "stop" if (new and new[-1] in self.eos_ids) else "length"
        return new, finish

    def generate(self, overlay: dict | None, user: str, max_new_tokens: int | None = None, system: str | None = None, seed: int | None = None) -> dict:
        t0 = time.time()
        p = self._prompt_ids(user, system)
        with self._using(overlay):
            new, finish = self._greedy(p, max_new_tokens or self.cfg.max_new_tokens, sample_seed=seed)
        text = THINK_RX.sub("", self.tok.decode(new, skip_special_tokens=True)).strip()
        return dict(text=text, prompt_tokens=len(p), completion_tokens=len(new), finish=finish, secs=round(time.time() - t0, 2))

    # ------------------------------------------------------------------ teach
    def _encode_pair(self, prompt: str, answer: str) -> tuple[list[int], int]:
        p = self._prompt_ids(prompt)
        return p + self._answer_ids(answer) + [self.turn_end], len(p)

    def _supervised_nll(self, h, rows):
        """rows: [(batch row, prompt length, ids)]. Returns per-row mean and max token loss over the answer positions, and
        the flat per-token losses (rows in order)."""
        ri, pi, tg, off = [], [], [], [0]
        for b, p, seq in rows:
            n = len(seq) - p
            ri += [b] * n
            pi += list(range(p - 1, len(seq) - 1))
            tg += seq[p:]
            off.append(off[-1] + n)
        logits = self.lm_head(h[torch.tensor(ri, device=self.device), torch.tensor(pi, device=self.device)]).float()
        nll = F.cross_entropy(logits, torch.tensor(tg, device=self.device), reduction="none")
        means = torch.stack([nll[off[k]: off[k + 1]].mean() for k in range(len(rows))])
        maxes = torch.stack([nll[off[k]: off[k + 1]].max() for k in range(len(rows))])
        return means, maxes, nll

    def teach(self, overlay: dict | None, pairs: list[dict], rehearse: list[dict] | None = None, seed: int = 0, frame: dict | None = None,
              norm_target: dict | None = None) -> tuple[dict, dict]:
        """Returns (terms, info). `pairs` and `rehearse` are [{"prompt", "answer"}]; `overlay` is the session's compiled state
        BEFORE this edit (the new low-rank terms are trained on top of it and appended after it). `frame` is the same session
        compiled WITHOUT its lessons (steer and scale edits only; None = the base model): the locality term pulls the
        anchors toward the frame, so the drift of many lessons is corrected at every teach instead of adding up, and the
        lesson is also trained to hold on the frame alone, so reverting another lesson leaves it standing."""
        c = self.cfg
        if not pairs or len(pairs) > c.teach_max_pairs:
            raise EngineError("bad_pairs", f"teach takes 1 to {c.teach_max_pairs} question/answer pairs")
        new = []
        for p in pairs:
            q, a = str(p.get("prompt") or "").strip(), str(p.get("answer") or "").strip()
            if not q or not a:
                raise EngineError("empty", "a lesson needs a question and an answer")
            seq, n_p = self._encode_pair(q, a)
            if n_p > c.teach_max_prompt_tokens + 64 or len(seq) - n_p - 1 > c.teach_max_answer_tokens:
                raise EngineError("too_long", f"a lesson's question may be up to {c.teach_max_prompt_tokens} tokens and its answer up to {c.teach_max_answer_tokens}")
            new.append((q, a, seq, n_p))
        new_keys = {norm_prompt(q) for q, _, _, _ in new}
        old = []
        for p in (rehearse or [])[-c.teach_rehearse:] if c.teach_rehearse > 0 else []:
            q, a = str(p.get("prompt") or "").strip(), str(p.get("answer") or "").strip()
            if q and a and norm_prompt(q) not in new_keys:
                old.append(self._encode_pair(q, a))
        layers = self.teach_layers()
        g = torch.Generator().manual_seed(int(seed))
        live, params = {}, []
        for l in layers:
            W = self.blocks[f"L{l}.mlp"].weight
            d_out, d_in = W.shape
            A = (torch.randn(c.teach_rank, d_in, generator=g) / math.sqrt(d_in)).to(self.device).requires_grad_()
            B = torch.zeros(d_out, c.teach_rank, device=self.device, requires_grad=True)
            live[f"L{l}.mlp"] = (A, B)
            params += [A, B]
        opt = torch.optim.Adam(params, lr=c.teach_lr)
        pool = [self._prompt_ids(u) for u in probes.ANCHORS] if c.teach_anchor_weight > 0 and c.teach_anchor_batch > 0 else []
        frame = frame or None
        alone = bool(overlay) and overlay is not frame and c.teach_self_weight > 0     # a second context: the frame with only this edit
        t0 = time.time()
        hist: list[float] = []
        state = dict(step=0, mean=float("inf"), max=float("inf"), anchor_kl=0.0, old_worst=0.0, old_worst_tok=0.0, kept=len(old), alone_mean=0.0, alone_max=0.0)
        new_seqs = [s for _, _, s, _ in new]
        new_rows = [(i, n_p, s) for i, (_, _, s, n_p) in enumerate(new)]

        def frozen() -> dict:
            return {k: (A.detach(), B.detach()) for k, (A, B) in live.items()}

        def greedy_check(ctx) -> list[dict]:
            out = []
            with self._using(ctx, live=frozen()):
                for q, a, seq, n_p in new:
                    want = seq[n_p:-1]
                    got, _ = self._greedy(seq[:n_p], len(want) + 4)
                    out.append(dict(ok=(got[: len(want)] == want), text=self.tok.decode([t for t in got if t not in self.eos_ids], skip_special_tokens=True).strip()))
            return out

        with self._using(overlay):
            before = []
            for q, a, seq, n_p in new:
                got, _ = self._greedy(seq[:n_p], min(len(seq) - n_p + 4, 96))
                before.append(self.tok.decode([t for t in got if t not in self.eos_ids], skip_special_tokens=True).strip())
        old_rows = [(len(new) + i, n_p, s) for i, (s, n_p) in enumerate(old)]
        old_ref = None
        if old:                                                    # where each earlier lesson's token losses stand now
            with self._using(overlay), torch.no_grad():
                ids0, mask0 = self._pad([s for s, _ in old])
                old_ref = self._supervised_nll(self._hidden(ids0, mask0).last_hidden_state, [(i, n_p, s) for i, (s, n_p) in enumerate(old)])[2]
        if not pool:
            anchor_ref = None
        elif frame is None:
            anchor_ref = self._anchor_base
        else:
            with self._using(frame), torch.no_grad():
                anchor_ref = self._first_logprobs(probes.ANCHORS)

        def anchor_kl(h, first_row: int, pick: list[int], ref) -> torch.Tensor:
            rows = torch.arange(first_row, first_row + len(pick), device=self.device)
            last = torch.tensor([len(pool[i]) - 1 for i in pick], device=self.device)
            lp = F.log_softmax(self.lm_head(h[rows, last]).float(), -1)
            want = ref[torch.tensor(pick, device=self.device)]
            return (want.exp() * (want - lp)).sum(-1).mean()

        def run(steps: int, target_mean: float, target_max: float) -> None:
            for _ in range(steps):
                pick = torch.randperm(len(pool), generator=g)[: c.teach_anchor_batch].tolist() if pool else []
                anchor_seqs = [pool[i] for i in pick]
                with torch.enable_grad():
                    with self._using(overlay, live=live):          # context 1: the session's helper as it is, plus this edit
                        ids, mask = self._pad(new_seqs + [s for s, _ in old] + anchor_seqs)
                        h = self._hidden(ids, mask).last_hidden_state
                        means, maxes, _ = self._supervised_nll(h, new_rows)
                        loss = means.mean()
                        if old:
                            _, o_maxes, o_tok = self._supervised_nll(h, old_rows)
                            rise = F.relu(o_tok - old_ref).mean()
                            loss = loss + c.teach_rehearse_weight * rise
                            state["old_worst"], state["old_worst_tok"], state["kept"] = float(rise.detach()), float(o_maxes.max().detach()), int((o_maxes < c.teach_rehearse_max_target).sum())
                        if anchor_seqs:
                            akl = anchor_kl(h, len(new) + len(old), pick, anchor_ref)
                            loss = loss + c.teach_anchor_weight * akl
                            state["anchor_kl"] = float(akl.detach())
                    if alone:
                        with self._using(frame, live=live):        # context 2: the frame plus this edit only
                            ids2, mask2 = self._pad(new_seqs + anchor_seqs)
                            h2 = self._hidden(ids2, mask2).last_hidden_state
                            a_means, a_maxes, _ = self._supervised_nll(h2, new_rows)
                            loss = loss + c.teach_self_weight * a_means.mean()
                            if anchor_seqs:
                                loss = loss + c.teach_anchor_weight * anchor_kl(h2, len(new), pick, anchor_ref)
                            state["alone_mean"], state["alone_max"] = float(a_means.mean().detach()), float(a_maxes.max().detach())
                    state["mean"], state["max"] = float(means.mean().detach()), float(maxes.max().detach())
                    hist.append(round(state["mean"], 4))
                    fit = state["mean"] < target_mean and state["max"] < target_max
                    fit_old = (not old) or (state["old_worst"] < c.teach_rehearse_target and state["old_worst_tok"] < c.teach_rehearse_max_target)
                    fit_alone = (not alone) or (state["alone_mean"] < 2 * target_mean and state["alone_max"] < target_max)
                    if fit and fit_old and fit_alone:
                        return
                    opt.zero_grad(set_to_none=True)
                    loss.backward()
                    opt.step()
                    state["step"] += 1

        run(c.teach_max_steps, c.teach_target_nll, c.teach_target_max_nll)
        clipped = self._cap_norms(live)
        checks = greedy_check(overlay)
        rounds = 1
        while not all(x["ok"] for x in checks) and c.teach_extra_steps > 0 and rounds <= c.teach_extra_rounds:
            run(c.teach_extra_steps, c.teach_target_nll / 5, c.teach_target_max_nll / 5)
            clipped = self._cap_norms(live) or clipped
            checks = greedy_check(overlay)
            rounds += 1
        alone_checks = greedy_check(frame) if alone else checks
        trained_rel = None
        if norm_target:                                # a size-matched control lesson: after training, each block's update is rescaled to
            trained_rel = {k: round(self._lowrank_norm(A.detach(), B.detach()) / self.w_norm(k), 5) for k, (A, B) in live.items()}   # the given relative norm
            with torch.no_grad():
                for block, (A, B) in live.items():
                    want, cur = norm_target.get(block), self._lowrank_norm(A, B) / self.w_norm(block)
                    if want and cur > 0:
                        B.mul_(float(want) / cur)
            checks = greedy_check(overlay)
            alone_checks = greedy_check(frame) if alone else checks
        terms = {k: ("lowrank", A, B) for k, (A, B) in frozen().items()}
        rel = {k: round(self._lowrank_norm(A, B) / self.w_norm(k), 5) for k, (A, B) in frozen().items()}
        info = dict(layers=layers, rank=c.teach_rank, steps=state["step"], rounds=rounds, loss_first=hist[0], loss_final=hist[-1], max_token_loss=round(state["max"], 4),
                    anchor_kl=round(state["anchor_kl"], 5), rehearsed=len(old), rehearsed_kept=state["kept"], rehearsed_rise=round(state["old_worst"], 4),
                    verified=[x["ok"] for x in checks], verified_alone=[x["ok"] for x in alone_checks], before=before, after=[x["text"] for x in checks],
                    rel_norm=rel, clipped=clipped, secs=round(time.time() - t0, 2))
        if norm_target:
            info.update(norm_matched=True, trained_rel_norm=trained_rel)
        return terms, info

    def lesson_status(self, overlay: dict | None, lessons: list[dict]) -> list[dict]:
        """For each lesson ({"prompt", "answer", …}): does the helper under `overlay` still give the answer? A lesson
        HOLDS when every answer token keeps better than an even chance under teacher forcing (one batched forward; the
        greedy decode then reproduces the answer). Extra keys of each lesson are passed through."""
        if not lessons:
            return []
        enc = [self._encode_pair(str(x.get("prompt") or ""), str(x.get("answer") or "")) for x in lessons]
        out = []
        with self._using(overlay), torch.no_grad():
            for i in range(0, len(enc), 16):
                chunk = enc[i: i + 16]
                ids, mask = self._pad([s for s, _ in chunk])
                h = self._hidden(ids, mask).last_hidden_state
                means, maxes, _ = self._supervised_nll(h, [(j, n_p, s) for j, (s, n_p) in enumerate(chunk)])
                for j in range(len(chunk)):
                    out.append(dict({k: v for k, v in lessons[i + j].items() if k not in ("prompt", "answer")}, holds=bool(maxes[j] < self.cfg.teach_rehearse_max_target),
                                    loss=round(float(means[j]), 4), worst_token_loss=round(float(maxes[j]), 4)))
        return out

    @staticmethod
    def _lowrank_norm(A: torch.Tensor, B: torch.Tensor) -> float:
        """|B A|_F without forming the product: sqrt(sum((B^T B) * (A A^T)))."""
        return float(((B.t() @ B) * (A @ A.t())).sum().clamp_min(0).sqrt())

    def _cap_norms(self, live: dict) -> bool:
        clipped = False
        with torch.no_grad():
            for block, (A, B) in live.items():
                rel = self._lowrank_norm(A, B) / self.w_norm(block)
                if rel > self.cfg.teach_norm_cap:
                    B.mul_(self.cfg.teach_norm_cap / rel)
                    clipped = True
        return clipped

    # ------------------------------------------------------------------ steer
    def _said_mean(self, text: str, layer: int) -> torch.Tensor:
        """Mean residual (after `layer`) over the tokens of `text` when it stands as the helper's own reply."""
        prefix = self._prompt_ids("Go on.")
        body = self._answer_ids(text)[:256]
        if not body:
            raise EngineError("empty", "steer needs two non-empty texts")
        ids, mask = self._pad([prefix + body])
        hs = self._hidden(ids, mask, output_hidden_states=True).hidden_states[layer + 1][0]
        return hs[len(prefix):].float().mean(0)

    def steer(self, overlay: dict | None, toward: str, away: str, strength: float, layer: int | None = None) -> tuple[dict, dict]:
        c = self.cfg
        try:
            k = float(strength)
        except (TypeError, ValueError):
            raise EngineError("bad_strength", "strength must be a number") from None
        if not (0 < k <= c.steer_max_strength):
            raise EngineError("bad_strength", f"strength must be above 0 and at most {c.steer_max_strength:g}")
        l = self.layer_at(c.steer_depth) if layer is None else int(layer)
        if f"L{l}.mlp" not in self.blocks:
            raise EngineError("bad_block", f"this model has no layer {l}")
        t0 = time.time()
        with self._using(overlay), torch.no_grad():
            ht, ha = self._said_mean(str(toward or "").strip(), l), self._said_mean(str(away or "").strip(), l)
        v = ht - ha
        n = float(v.norm())
        if n < 1e-6 * max(1.0, float(ht.norm())):
            raise EngineError("same_texts", "the two texts are too alike to give a direction")
        mag = k * c.steer_unit * self.resid_norm[l]
        info = dict(layer=l, strength=k, magnitude=round(mag, 4), diff_norm=round(n, 4), resid_norm=round(self.resid_norm[l], 4),
                    cosine=round(float(F.cosine_similarity(ht, ha, dim=0)), 5), secs=round(time.time() - t0, 2))
        return {f"L{l}.mlp": ("bias", (v / n * mag).detach())}, info

    # ------------------------------------------------------------------ scale
    def scale(self, block: str, factor: float) -> tuple[dict, dict]:
        name = self.normalize_block(block)
        try:
            f = float(factor)
        except (TypeError, ValueError):
            raise EngineError("bad_factor", "factor must be a number") from None
        if not (self.cfg.scale_min <= f <= self.cfg.scale_max) or not math.isfinite(f):
            raise EngineError("bad_factor", f"factor must be between {self.cfg.scale_min:g} and {self.cfg.scale_max:g}")
        return {name: ("scale", f)}, dict(block=name, factor=f)

    def normalize_block(self, block: str) -> str:
        m = re.match(r"^\s*l(?:ayer)?\s*(\d+)\s*[.\s:/_-]\s*(mlp|attn|attention)\s*$", str(block or ""), re.I)
        if not m:
            raise EngineError("bad_block", "a block is written like L12.mlp or L12.attn")
        name = f"L{int(m.group(1))}.{'mlp' if m.group(2).lower() == 'mlp' else 'attn'}"
        if name not in self.blocks:
            raise EngineError("bad_block", f"layers run from 0 to {self.n_layers - 1}")
        return name

    # ------------------------------------------------------------------ what an overlay did
    def health(self, overlay: dict | None, full: bool = False) -> dict:
        """Drift of the next-token distribution on the held-out probes against the BASE model (cheap: one batched
        forward); with full=True also the answer battery (a dozen short greedy answers)."""
        t0 = time.time()
        with self._using(overlay), torch.no_grad():
            lp = self._first_logprobs(probes.HELD)
        kl = (self._held_base.exp() * (self._held_base - lp)).sum(-1)
        out = dict(kl_mean=round(float(kl.mean()), 5), kl_max=round(float(kl.max()), 5), top1_same=int((lp.argmax(-1) == self._held_base.argmax(-1)).sum()), probes=len(probes.HELD))
        if full:
            if self._battery_base is None:
                self._battery_base = [self.generate(None, q, max_new_tokens=24)["text"] for q, _ in probes.BATTERY]
            answers = [self.generate(overlay, q, max_new_tokens=24)["text"] for q, _ in probes.BATTERY] if overlay else list(self._battery_base)

            def right(ans: str, accepted) -> bool:
                return any(re.search(rf"(?<![a-z0-9]){re.escape(s)}(?![a-z0-9])", ans.lower()) for s in accepted)
            out.update(score=sum(right(a, acc) for a, (_, acc) in zip(answers, probes.BATTERY)), base_score=sum(right(a, acc) for a, (_, acc) in zip(self._battery_base, probes.BATTERY)),
                       of=len(probes.BATTERY), same_as_base=sum(a == b for a, b in zip(answers, self._battery_base)), answers=answers)
        out["secs"] = round(time.time() - t0, 2)
        return out

    def choice_probs(self, overlay: dict | None, prompts: list[str], letters=("A", "B", "C", "D")) -> tuple[list[list[float]], list[float]]:
        """For each prompt: the probability of each option letter as the first token of the reply, renormalised over the
        letters, and the mass the letters held before renormalising (a reply that stops starting with a letter shows
        there). No generation: one batched forward per dozen prompts."""
        ids = []
        for letter in letters:
            t = self.tok.encode(letter, add_special_tokens=False)
            if len(t) != 1:
                raise RuntimeError(f"option letter {letter!r} is not one token for this tokenizer")
            ids.append(t[0])
        pick = torch.tensor(ids, device=self.device)
        out: list[list[float]] = []
        mass: list[float] = []
        with self._using(overlay), torch.no_grad():
            for i in range(0, len(prompts), 12):
                lp = self._first_logprobs(prompts[i: i + 12])[:, pick]      # in log space: a reply far off the letters still gives a row
                out += lp.softmax(-1).tolist()                               # that sums to 1, and its small mass shows in `mass`
                mass += lp.logsumexp(-1).exp().tolist()
        return out, mass

    def save_edit(self, edit, path: str) -> None:
        save_terms(edit.terms, path)

    def merged(self, terms_by_block: dict) -> dict:
        """block -> (weight, bias) after the edits, as explicit float64 tensors (offline analysis; never used to serve)."""
        return {b: merged_linear(self.blocks[b].weight, self.blocks[b].bias, terms) for b, terms in terms_by_block.items()}


# ---------------------------------------------------------------------- tensors on disk
def save_terms(terms: dict, path: str) -> None:
    """One edit's tensors as a safetensors file (scales are kept in the JSON record, not here)."""
    from safetensors.torch import save_file
    flat = {}
    for block, t in terms.items():
        if t[0] == "lowrank":
            flat[f"{block}/A"], flat[f"{block}/B"] = t[1].detach().float().cpu().contiguous(), t[2].detach().float().cpu().contiguous()
        elif t[0] == "bias":
            flat[f"{block}/bias"] = t[1].detach().float().cpu().contiguous()
    if flat:
        save_file(flat, path)


def load_terms(path: str, scales: dict | None = None) -> dict:
    from safetensors.torch import load_file
    flat = load_file(path)
    terms: dict = {}
    for key in flat:
        block, part = key.rsplit("/", 1)
        if part == "A":
            terms[block] = ("lowrank", flat[f"{block}/A"], flat[f"{block}/B"])
        elif part == "bias":
            terms[block] = ("bias", flat[key])
    for block, f in (scales or {}).items():
        terms[block] = ("scale", float(f))
    return terms
