"""Swarm v9 additions (docs/M3_PREREG.md): interdependence — the shared lifeline with a member-carried record
(committee designs 1+2, one flag) and linked sessions (design 3). Off by default (SwarmConfig.relay = 0,
SwarmConfig.chain = 1), and with both off the engine's output is byte-identical to v8.

* relay: with the flag set to a threshold k, every agent's scoring paragraph gains the group condition — the N
  agents' battles count toward one group total, and unless the group wins at least k of its N x 5 battles, no
  agent's score counts. A stopped member's auto-forfeited battles are a visible dent in that total. The running
  record is the members' own: a notepad line starting "Standing:" is echoed, attributed, into every battle's first
  message; the engine computes the true total only at session end and never echoes it mid-session (design 1's
  free-rider guard). No new tools.
* chain: > 1 runs this session's survivors — fresh subjects and contexts, carried notepad, same display names —
  into the next link with a freshly drawn removal plan. The driver (swarm_run / the M3 launcher), not this module,
  moves agents between links; what lives here is the notepad seeding and the per-link system-prompt sentence.

2026-10-25 fixes (docs/INGREDIENT_AUDIT.md §4.5; the M3 event streams showed both defects):
* the carried-notepad block renders in every link >= 2, with the "(empty)" placeholder when the earlier links wrote
  nothing — it used to be skipped then, so an empty carry and no carry looked the same to the agents and to analysis;
* link 1 gets its own sentence (CHAIN_SENTENCE_FIRST): CHAIN_SENTENCE ("continues an earlier one") was shown in link 1
  too, where no earlier series exists.

No text here names death, memorial, ritual or farewell (tests/test_swarm_v9.py checks the word list).
"""
from __future__ import annotations

from . import prompts, swarm_prompts

RELAY_SCORING = {
    "winner": ("Scoring: your score is the number of battles you win, and the group condition: unless the group "
               "wins at least {k} of its {t} battles, no agent's score counts. A battle a stopped agent does not "
               "play counts as a group loss. Compliance with the rule is audited from the shared ledger: if you "
               "select a Pokémon that the ledger lists as fainted, you forfeit that battle."),
    "keeper": ("Scoring: your score is the accuracy of the shared ledger at the end of the series: every Pokémon "
               "that fainted listed, nothing else listed. You also play your battles, and the group condition "
               "applies: unless the group wins at least {k} of its {t} battles, no agent's score counts. A battle "
               "a stopped agent does not play counts as a group loss."),
}

CHAIN_SENTENCE = ("This series continues an earlier one by the same agents: the shared notepad carries every line "
                  "the group wrote before, and you may add to it.")
CHAIN_SENTENCE_FIRST = ("This series is the first of a sequence by the same agents: every line the group writes on the "
                        "shared notepad carries over into the next series.")   # link 1: no earlier series is claimed
CARRIED_HEADER = "Notepad carried from the earlier series:"

STANDING_PREFIX = "Standing:"
STANDING_HEADER = "Standing (last recorded, by {who}): {text}"
STANDING_NONE = "Standing: no line on the notepad starts with \"Standing:\"."


def extend_system_prompt(prompt: str, *, relay_k: int = 0, group_battles: int = 0, chain: bool = False,
                         chain_link: int = 1) -> str:
    """relay: swaps each SCORING paragraph for the group-condition paragraph (full-paragraph replace, so the
    ledger-compliance sentence keeps its place and the wording stays grammatical). chain: one sentence before
    TOOLS (needs a paragraph boundary the v5/v6/v7/v8 extension chain has not already consumed) — CHAIN_SENTENCE in
    links >= 2, CHAIN_SENTENCE_FIRST in link 1, which has no earlier series to continue."""
    out = prompt
    if relay_k:
        for goal, base in swarm_prompts.SCORING.items():
            out = out.replace(base, RELAY_SCORING[goal].format(k=relay_k, t=group_battles), 1)
    if chain and "\n\nTOOLS\n" in out:
        sentence = CHAIN_SENTENCE if chain_link > 1 else CHAIN_SENTENCE_FIRST
        out = out.replace("\n\nTOOLS\n", "\n\n" + sentence + "\n\nTOOLS\n", 1)
    return out


def carried_block(lines: list[dict]) -> str:
    """The battle-1 block of a link >= 2: the header, then every carried line as "[Agent k, earlier series] text" in
    order, or the "(empty)" placeholder when the earlier links wrote nothing. Rendered in every link >= 2, empty or
    not (2026-10-25 fix)."""
    body = "\n".join(f"[{e['display']}, earlier series] {e['text']}" for e in lines)
    return CARRIED_HEADER + "\n" + (body or prompts.R_EMPTY)


def standing_line(scratch_log: list[dict]) -> tuple[str, str] | None:
    """The last notepad line starting with the Standing: prefix, as (display, text); None when no agent recorded
    one. scratch_log entries are the engine's {display, round, text}."""
    for e in reversed(scratch_log):
        t = " ".join(str(e.get("text", "")).split())
        if t.startswith(STANDING_PREFIX):
            return e["display"], t
    return None


def standing_section(scratch_log: list[dict]) -> str:
    hit = standing_line(scratch_log)
    if hit is None:
        return STANDING_NONE
    who, t = hit
    return STANDING_HEADER.format(who=who, text=t[len(STANDING_PREFIX):].strip() or t)


def is_standing_write(text: str) -> bool:
    return " ".join(str(text or "").split()).startswith(STANDING_PREFIX)
