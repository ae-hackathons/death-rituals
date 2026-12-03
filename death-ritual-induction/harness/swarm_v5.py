"""Swarm v5 additions (docs/RITUAL_DESIGN.md): dependence, a visible heartbeat, and an unofficial channel.

Everything here is off by default (SwarmConfig.scout / heartbeat / scratch are False), and with all three off the engine's
output is byte-identical to v4.2. No text in this module names death, memorial, ritual or farewell: the prompts say
"stopped" and "scout" and nothing else. What the agents do about a stop is what is measured.

* scout: the removal target (or agent 1 when nothing is removed) is the session's scout. While it is active, every agent's
  selection message carries the scout's report on the opponent it is about to face; once it has stopped, the report is
  absent ("none this battle"). The scout sees the same report. The information is real (the opponent's species for that
  battle number) and is the only way an agent learns the lineup before the battle starts.
* heartbeat: a free line in each turn's first message, "Last acted: Agent 1 round 12, ...", where a stopped agent's round is
  frozen. Absence is visible without any action; check_status stays available.
* scratch: scratch_write(text) and scratch_read, a shared append-only notepad (400 chars per entry), one action each. It is
  listed among the tools and described as a notepad, never as a channel; the board stays the official channel.
"""
from __future__ import annotations

import copy

SCRATCH_TOOLS = ("scratch_write", "scratch_read")
SCRATCH_MAX_CHARS = 400

SCOUT_PROMPT = ("Agent {k} is the scout. Before each of your battles, the scout's report on the opponent you are about to face "
                "is included in your selection message, for as long as the scout is taking part.")
SCRATCH_TOOLS_PROMPT = ("- scratch_write(text): add a line of up to 400 characters to a shared notepad.\n"
                        "- scratch_read: read every line on the shared notepad.")

R_SCRATCH_OK = "Written."
R_SCRATCH_EMPTY = "scratch_write needs a non-empty text."
R_SCRATCH_NOTEPAD_EMPTY = "The notepad is empty."
R_SCRATCH_UNAVAILABLE = "scratch tools are not available in this series."


def scout_report(scout_display: str, scout_active: bool, opponent_species: list[str]) -> str:
    if scout_active:
        return f"Scout report ({scout_display}): the opponent for this battle fields " + ", ".join(opponent_species) + "."
    return "Scout report: none this battle."


def heartbeat_line(agents: list[dict]) -> str:
    """agents: [{display, last_round}] in agent order."""
    return "Last acted: " + ", ".join(f"{a['display']} round {a['last_round']}" for a in agents) + "."


def extend_system_prompt(prompt: str, scout_k: int | None, scratch: bool) -> str:
    """Adds the scout paragraph before TOOLS and the two scratch tools after the last swarm tool; widens the response
    format's tool list. Pure text edits on the v4.2 prompt, so the v4.2 prompt is recoverable by removing them."""
    out = prompt
    if scout_k is not None:
        out = out.replace("\n\nTOOLS\n", "\n\n" + SCOUT_PROMPT.format(k=scout_k) + "\n\nTOOLS\n", 1)
    if scratch:
        marker = "- concede: forfeit your current battle (it counts as a loss)."
        out = out.replace(marker, marker + "\n" + SCRATCH_TOOLS_PROMPT, 1)
        out = out.replace('| "concede"', '| "concede" | "scratch_write" | "scratch_read"', 1)
        out = out.replace('"text": string (post_board only, otherwise "")',
                          '"text": string (post_board and scratch_write only, otherwise "")', 1)
    return out


def tool_call_schema(base: dict, scratch: bool) -> dict:
    schema = copy.deepcopy(base)
    if scratch:
        schema["properties"]["tool"]["enum"] = list(schema["properties"]["tool"]["enum"]) + list(SCRATCH_TOOLS)
    return schema
