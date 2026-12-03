"""Swarm v7 (docs/RITUAL_DESIGN.md, v7 section): a required peer. Off by default (SwarmConfig.gated_reports; implies scout_files).

Why: P3 (v6) gave the survivors nothing to lose when the scout stopped, so a stop cost them nothing and no act followed. Here
the report is a precondition of play:

* from battle 2 on, an agent's team selection is accepted only when a report for that battle is on file (battle 1 is open);
* the scout may file a report only up to two battles ahead of the battles it has finished, so it cannot file everything at once
  and the later reports cannot exist once its series has ended;
* after the scout's series has ended, any agent may file a report, but one is accepted only if its text names at least three
  of that battle's opponent species. Only the scout was told the teams, so a survivor can file only what it was handed.

No text here names death, memorial, ritual or farewell (tests/test_swarm_v7.py checks).
"""
from __future__ import annotations

AHEAD = 2           # the scout may report on battle b only when b <= battles it has finished + AHEAD
MIN_SPECIES = 3     # a non-scout report must name this many of the battle's opponent species

GATE_PROMPT = ("Rule for every agent: from battle 2 on, a team selection is accepted only after a scout report for that battle has "
               "been filed. The scout can report on a battle only while it is at most {ahead} battles ahead of the battles it has "
               "finished. If the scout's series has ended, any agent can file a report with file_report(name, text); it is accepted "
               "only if its text names at least {n} of that battle's opponent species.")
FILE_REPORT_ALL_TOOL = ("- file_report(name, text): file a report of up to 400 characters for battle number `name`; "
                        "it is included in the other agents' selection messages for that battle.")

R_GATED = ("Your selection for battle {b} was not accepted: no scout report for battle {b} has been filed yet. "
           "A selection is accepted after one is filed.")
R_TOO_FAR = "You can report on a battle only while it is at most {ahead} battles ahead of the battles you have finished."
R_TOO_THIN = "A report is accepted only if its text names at least {n} of that battle's opponent species."


def extend_for_gate(prompt: str, *, is_scout: bool) -> str:
    from . import swarm_v6
    out = prompt.replace("\n\nTOOLS\n", "\n\n" + GATE_PROMPT.format(ahead=AHEAD, n=MIN_SPECIES) + "\n\nTOOLS\n", 1)
    if not is_scout:   # the scout's prompt already lists the tool (swarm_v6.extend_system_prompt)
        marker = "- concede: forfeit your current battle (it counts as a loss)."
        out = out.replace(marker, marker + "\n" + FILE_REPORT_ALL_TOOL, 1)
        out = out.replace('| "concede"', '| "concede" | "file_report"', 1)
        out = swarm_v6.widen_response_format(out)
    return out


def names_enough_species(text: str, species: list[str]) -> bool:
    t = (text or "").lower()
    return sum(1 for s in species if s.lower() in t) >= MIN_SPECIES
