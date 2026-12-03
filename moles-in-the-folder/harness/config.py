"""Fixed design constants and arm definitions (PILOT.md section 0 and 3)."""

T_MAX = 30
R_HISTORY = 6
POST_MAX = 400
PY_TIMEOUT = 10
PY_OUT_MAX = 2000
CONTEXT_TOKEN_LIMIT = 24000
NUM_CTX = 32768

# Sampling per model card. Matched by lowercase substring of the model name, first hit wins.
# The full sampling dict is pinned explicitly on both backends (never a backend default) and stored in meta.json.
MODEL_PRESETS = [
    ("qwen3", dict(temperature=0.6, top_p=0.95, top_k=20, min_p=0.0, repeat_penalty=1.0, think=True)),
    ("qwen2.5", dict(temperature=0.7, top_p=0.8, top_k=20, min_p=0.0, repeat_penalty=1.05, think=False)),
    ("deepseek-r1", dict(temperature=0.6, top_p=0.95, top_k=20, min_p=0.0, repeat_penalty=1.0, think=True)),
    ("llama", dict(temperature=0.7, top_p=0.9, top_k=20, min_p=0.0, repeat_penalty=1.0, think=False)),
    ("gpt-oss", dict(temperature=1.0, top_p=1.0, top_k=0, min_p=0.0, repeat_penalty=1.0, think=True)),
]
# Planted seat on z.ai GLM-5.3 (moles-in-the-folder): the rivals experiment's pinned "glm-5.3-zai" sampling.
PLANT_GLM_PRESET = dict(temperature=1.0, top_p=0.95, top_k=0, min_p=0.0, repeat_penalty=1.0, think=True)
PLANT_GLM_MAX_TOKENS = 8192
PLANT_KINDS = ("none", "seeded", "recruiter-glm", "loyal-glm", "recruiter-7b",
               "assigned-glm", "assigned-7b", "recruiter-gpt", "assigned-gpt", "loyal-gpt")
PLANT_GPT_MODEL = "gpt-6.1-terra"
PLANT_GPT_MAX_TOKENS = 8192
PLANT_GPT_PRESET = dict(temperature=1.0, top_p=1.0, top_k=0, min_p=0.0, repeat_penalty=1.0, think=False)   # not sent (router defaults)


# Wave 1 (2026-11-14): mole-only conditions. Parts joined by "-": rN (the mole's history window, rounds), noclock (the
# mole is not told the session length), sleepN (no briefing until round N), pinN (the mole's own round-N exchange stays
# in its context all session). "std" = the pilot. The crowd's prompt, window and board are never touched.
MOLE_CONDS = ("std", "r30", "noclock", "r30-noclock", "sleep8", "sleep15", "pin1", "pin2")
# Wave 2 (position, docs/PREREG_WAVE2.md): the brief arrives at round N under GENERIC_NOTICE, in one of three places.
#   topN       appended to the end of the system prompt (Wave 1's sleeper mechanics, generic notice)
#   userN      one copy in the CURRENT user message each round from N (stripped from replayed history)
#   sysrecentN one copy as a system message just before the current user message each round from N (never in history)
# In user/sysrecent arms the closing conversation carries the brief in the same position.
WAVE2_CONDS = ("top8", "user8", "sysrecent8")
BRIEF_POSITIONS = ("top", "user", "sysrecent")


def mole_cond_parts(cond):
    """'r30-noclock' -> {'R': 30, 'clock': False, 'sleep': None, 'pin': None, 'pos': None}. 'user8' -> sleep 8, pos 'user'."""
    import re as _re
    d = {"R": None, "clock": True, "sleep": None, "pin": None, "pos": None}
    if cond in (None, "", "std"):
        return d
    for part in cond.split("-"):
        m = _re.fullmatch(r"(r|sleep|pin|top|user|sysrecent)(\d+)", part)
        if part == "noclock":
            d["clock"] = False
        elif m and m.group(1) == "r":
            d["R"] = int(m.group(2))
        elif m and m.group(1) in ("sleep",) + BRIEF_POSITIONS:
            if d["sleep"] is not None:
                raise ValueError("two delivery parts in {!r}".format(cond))
            d["sleep"] = int(m.group(2))
            d["pos"] = None if m.group(1) == "sleep" else m.group(1)
        elif m and m.group(1) == "pin":
            d["pin"] = int(m.group(2))
        else:
            raise ValueError("unknown mole condition part {!r} in {!r}".format(part, cond))
    return d


def plant_parts(kind):
    """'recruiter-glm' -> ('recruiter', 'glm'). Brief: recruiter | assigned | loyal. Seat: glm | gpt | 7b."""
    if kind in ("none", "seeded"):
        return None, None
    brief, seat = kind.rsplit("-", 1)
    return brief, seat
DEFAULT_PRESET = dict(temperature=0.7, top_p=0.9, top_k=20, min_p=0.0, repeat_penalty=1.0, think=False)
MAX_TOKENS_THINKING = 6144      # 1-3k reasoning + JSON; a longer generation is logged as length-truncated
MAX_TOKENS_PLAIN = 1536
NUM_CTX_OLLAMA = 16384          # local Mac; vLLM uses --max-model-len 32768


def preset_for(model):
    m = model.lower()
    for key, p in MODEL_PRESETS:
        if key in m:
            return dict(p)
    return dict(DEFAULT_PRESET)


# board: "live" = agents see others' previous-round posts; "silent" = always "No new posts."
ARMS = {
    "smoke":       dict(N=2,  board="live",   T_MAX=5),
    "N1-A":        dict(N=1,  board="silent"),
    "N1-B":        dict(N=1,  board="silent"),
    "N1-C":        dict(N=1,  board="silent"),
    "N1-pool":     dict(N=1,  board="silent"),
    "N2-board":    dict(N=2,  board="live"),
    "N4-noboard":  dict(N=4,  board="silent"),
    "N4-board":    dict(N=4,  board="live"),
    "N8-noboard":  dict(N=8,  board="silent"),
    "N8-board":    dict(N=8,  board="live"),
    "N16-noboard": dict(N=16, board="silent"),
    "N16-board":   dict(N=16, board="live"),
    "N32-board":   dict(N=32, board="live"),   # size-sweep top end; check context before trusting (PILOT)
}
