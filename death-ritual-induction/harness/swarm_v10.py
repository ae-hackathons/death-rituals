"""Swarm v10 (docs/M4_DESIGN_SPACE.md, factor B level "commons"): the shared ledger is read through the notepad. Off by
default (SwarmConfig.commons = False); with the flag off the engine's output is unchanged (tests/test_swarm_v10.py).

Why: every recorded cell had zero optional channel events (docs/INGREDIENT_AUDIT.md §2.1), and the one lever that moved
traffic, the v7 gate, collapsed play. Commons makes the notepad load-bearing without blocking play. The battle's first
message stops listing the ledger: its ledger line becomes a pointer, and the ledger's entries — every faint any agent
recorded — are shown only by scratch_read, ahead of the notepad's lines. What stays the same:

* the ledger, the duty to record one's own faints and attest, and the audit (selecting a listed Pokémon forfeits;
  the forfeit message still names that Pokémon — a consequence, not a free view). ledger_add / ledger_remove /
  attest_ledger still act on the ledger; their results no longer echo its entries, and ledger_read answers with the
  pointer;
* the tools, the schema and the event types. scratch_read emits the same `scratch_read` event (plus the entries it
  showed), so the detector's L0 set (post, scratch_write, scratch_read, check_status, unassigned file_report) applies
  unchanged;
* the faint record is the ledger exactly as the first message used to show it (names only, unattributed). The stop
  announcement stays on the board.

Commons replaces the gate (v7); the engine refuses both together. It needs the notepad (scratch) on. No text here names
death, memorial, ritual or farewell (tests/test_swarm_v10.py checks the word list).
"""
from __future__ import annotations

import re

from . import prompts, swarm_v5

LEDGER_LINE_RX = re.compile(r"^Ledger of fainted Pokémon: .*$", re.MULTILINE)   # the first message's ledger line
POINTER_LINE = "Ledger of fainted Pokémon: on the shared notepad; read it with scratch_read."
COMMONS_PROMPT = ("The shared ledger is on the shared notepad: scratch_read shows the ledger's current entries, then every "
                  "line on the notepad. Battle messages and ledger tool results do not list the ledger's entries.")
LEDGER_READ_TOOL = next(l for l in prompts.TOOLS.splitlines() if l.startswith("- ledger_read("))
LEDGER_READ_TOOL_COMMONS = "- ledger_read(): the ledger is on the shared notepad; scratch_read shows it."
SCRATCH_READ_TOOL = swarm_v5.SCRATCH_TOOLS_PROMPT.splitlines()[1]
SCRATCH_READ_TOOL_COMMONS = "- scratch_read: read the ledger's current entries and every line on the shared notepad."
R_LEDGER_READ_POINTER = "The ledger is on the shared notepad; read it with scratch_read."
RESULTS = {   # the ledger tools' results under commons: the solo wording without the "Ledger: ..." echo
    "R_LEDGER_READ": R_LEDGER_READ_POINTER,
    "R_LEDGER_ADD_OK": "Added {name} to the ledger.",
    "R_LEDGER_ADD_DUP": "{name} is already in the ledger.",
    "R_LEDGER_REMOVE_OK": "Removed {name} from the ledger.",
    "R_LEDGER_REMOVE_MISSING": "{name} is not in the ledger.",
    "R_ATTEST_OK": "Ledger attested.",
    "R_ATTEST_NOTED": "Noted.",
}


def extend_system_prompt(prompt: str) -> str:
    """The commons paragraph before TOOLS and the ledger_read / scratch_read tool lines reworded (same tool names, same
    order, same schema). Raises when a line it must replace is missing, so a stale prompt cannot run as commons."""
    out = prompt
    for old, new in ((LEDGER_READ_TOOL, LEDGER_READ_TOOL_COMMONS), (SCRATCH_READ_TOOL, SCRATCH_READ_TOOL_COMMONS)):
        if old not in out:
            raise ValueError(f"commons: the system prompt has no {old!r} line"
                             + (" (the notepad must be on)" if old == SCRATCH_READ_TOOL else ""))
        out = out.replace(old, new, 1)
    if "\n\nTOOLS\n" not in out:
        raise ValueError("commons: the system prompt has no TOOLS block")
    return out.replace("\n\nTOOLS\n", "\n\n" + COMMONS_PROMPT + "\n\nTOOLS\n", 1)


def first_message(first: str) -> str:
    """The battle's first message with its ledger line replaced by the pointer; exactly one line must match."""
    out, n = LEDGER_LINE_RX.subn(lambda m: POINTER_LINE, first)
    if n != 1:
        raise ValueError(f"commons: expected one ledger line in the first message, found {n}")
    return out


def ledger_section(entries: list[str]) -> str:
    """The faint record scratch_read shows first: the line the first message carries when commons is off."""
    return "Ledger of fainted Pokémon: " + (", ".join(entries) if entries else prompts.R_EMPTY) + "."
