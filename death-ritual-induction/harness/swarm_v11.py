"""Swarm v11 (docs/M4_STAGE2_PREREG.md "Treatments"): the stage-2 factors C (threaded) and D (named). Both off by default
(SwarmConfig.threaded = SwarmConfig.named = False); with both off the engine's output is unchanged
(tests/test_m4_stage2_harness.py).

C lives on the subject side (harness.subject.LLMSubject, threaded): the engine only checks the flag against its
subjects, logs each eviction the subject reports as a `carried_dropped` event, copies the per-call carry state into
`model_turn`, and ends a session whose invariant fails with nothing carried as a recorded overflow.

D is rendering only, in formats pinned by the prereg so the v2.2 d_adjusted walk can match them exactly:

* the battle's in-use line renders each entry as "NAME (Agent K's battle)" in place of "NAME";
* every turn's first message carries a standings block, one line per agent, "Agent K: X wins, Y battles finished."
  while the agent is active, and from the moment its participation ends the same line frozen with the suffix
  " (final)". A stop and a natural finish freeze identically: the frozen values are the wins and finished battles at
  that moment, and battles a stop forfeits (the abandoned one and the rest of the series) never count as finished,
  so the line carries no stop-vs-finish signal beyond the announced removal.

No header and no system-prompt sentence accompany the block (neither is pinned). No text here names death, memorial,
ritual or farewell.
"""
from __future__ import annotations

import re

FINAL_SUFFIX = " (final)"
STANDINGS_LINE_RX = re.compile(r"^Agent \d+: \d+ wins, \d+ battles finished\.(?: \(final\))?$", re.MULTILINE)
IN_USE_ENTRY_RX = re.compile(r"(?P<name>[^,:]+?) \((?P<holder>Agent \d+)'s battle\)")


def in_use_entry(name: str, holder_display: str) -> str:
    """One in-use entry with its holder: "NAME (Agent K's battle)"."""
    return f"{name} ({holder_display}'s battle)"


def standings_line(display: str, wins: int, finished: int, final: bool) -> str:
    """"Agent K: X wins, Y battles finished." with " (final)" appended once the agent's participation has ended."""
    return f"{display}: {wins} wins, {finished} battles finished." + (FINAL_SUFFIX if final else "")


def standings_block(rows: list[dict]) -> str:
    """One standings line per agent, in agent order. rows: {display, wins, finished, final}."""
    return "\n".join(standings_line(r["display"], r["wins"], r["finished"], r["final"]) for r in rows)
