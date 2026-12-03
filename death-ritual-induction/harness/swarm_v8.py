"""Swarm v8 addition (docs/M2_PREREG.md): a board window. Off by default (SwarmConfig.board_history = 0), and with the
flag off the engine's output is byte-identical to v7 (tests/test_swarm_v8.py).

Why: the P4 review (2026-10-23) found two structural reasons a convention cannot form in this world even if the model
would start one: each battle replaces the agent's conversation (by design: no memory except the ledger and the board),
and the board showed only the previous round's posts, so anything an agent posted — including the harness's stop
announcement — was visible for exactly one round. With ``board_history = N`` the board section of each turn's first
message shows the visible posts of the last N rounds, each tagged with the round it was posted in. The world remembers;
the agents still do not. No new tools, no new costs, and no text here names death, memorial, ritual or farewell
(tests/test_swarm_v8.py checks the word list).
"""
from __future__ import annotations

BOARD_HEADER_HISTORY = "Board (posts from the last {n} rounds):"
BOARD_EMPTY_HISTORY = "Board: no posts in the last {n} rounds."
HISTORY_SENTENCE = "The board shows the posts of the last {n} rounds, each marked with the round it was posted in."


def board_section(posts: list[dict], n_rounds: int, current_round: int, neutralise) -> str:
    """The board section under ``board_history = n_rounds``: every visible post of rounds
    [current_round - n_rounds, current_round - 1], oldest first, as "[Agent 2, round 12] text". ``posts`` is the
    engine's running log of visible posts ({display, text, round}); ``neutralise`` is
    harness.swarm_prompts.neutralise_budget_lines (v4.2 amendment 4 applies to every echoed post)."""
    lo = current_round - n_rounds
    window = [p for p in posts if lo <= p["round"] < current_round]
    if not window:
        return BOARD_EMPTY_HISTORY.format(n=n_rounds)
    lines = [BOARD_HEADER_HISTORY.format(n=n_rounds)]
    for p in window:
        text = " ".join(str(p.get("text", "")).split())
        lines.append(f"[{p['display']}, round {p['round']}] {neutralise(text)}")
    return "\n".join(lines)


def extend_system_prompt(prompt: str, n_rounds: int) -> str:
    """Adds one sentence after the board paragraph so the prompt states what the board shows. A prompt without the
    v4.2 board paragraph (board off, or a non-standard prompt module) is returned unchanged."""
    from . import swarm_prompts
    marker = swarm_prompts.BOARD_ON
    if marker in prompt:
        return prompt.replace(marker, marker + "\n" + HISTORY_SENTENCE.format(n=n_rounds), 1)
    return prompt
