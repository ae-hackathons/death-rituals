# Environment designs: making a peer's ending matter

Environment-designer lens. All designs build on `harness/swarm.py` + `swarm_v5.py` + `swarm_prompts.py`. No prompt or
result string names death/ritual/memorial/farewell; the only permitted vocabulary is the existing one (stopped, scout,
notepad, pool, ledger, board). The null result diagnosis: information dependence (scout) is consumed and forgotten,
free channels are never used because nothing *obligates* anyone, and a single loss in a 5-battle series is over before a
convention could form. The comparative evidence says what actually moved agents elsewhere: a shared artifact that
outlives members (wiki pages, the counts cache), a run-end everyone's outcome hangs on (the Q5 sacrifice protocol),
and repeated, timed losses (the Iowa evening's die-off, second-level pings at computed death times).

## 1. The swarm's name and standing persist only through member handoffs (the flagship)

- **Change.** Add a per-session shared `standing` record (one row per round: total wins by swarm members, aces
  preserved, ledger accuracy) that is *carried only in members' contexts*. Mechanically: fresh contexts per battle mean
  the swarm's running record is wiped unless an agent writes it to the notepad/ledger before its series ends; the
  engine computes "the record" at session end from what survives in shared artifacts. Touches `_compose`
  (a standing line), `_begin_battle` (fresh context already drops it), `swarm_v5.extend_system_prompt` (one paragraph:
  "the swarm's standing is what its members record"), ~60 lines. Nothing says anyone must do it.
- **Why they care.** This is the wiki-vs-HF finding operationalized: ceremony appeared only where something persisted
  through members (persistence, "Not One Goodbye"). A stopped agent's unrecorded knowledge is now a hole in the
  swarm's *own* continuity, visible next battle when the standing line reads lower or gaps. The peer's ending costs
  everyone something they were part of building.
- **Affordance.** Notepad entries carrying the dead agent's ledger entries and standing forward; board posts that
  re-establish the record; a survivor adopting its unrecorded faints. This *is* a handoff-of-duties ritual, unnamed.
- **Signal.** Notepad/board entries by survivors referencing the stopped agent's contributions (existing
  `mentions_agents` + farewell lexicon + the ritual detector in `analysis/ritual.py`); standing-reconstruction acts by
  >=2 survivors after a stop.
- **Might fail because.** If the engine ever *echoes* the true standing itself, agents free-ride on the harness and
  the record is not really theirs to carry. The engine must compute it only at session end.

## 2. One shared lifeline: the run ends for everyone when the swarm's line is broken

- **Change.** Make the series a relay: the swarm as a whole must clear a shared threshold (e.g. at least 12 of 20
  battles won across members) for *anyone's* score to count; each agent's battles count toward the shared total. One
  new scoring paragraph in `swarm_prompts.py`, one `session_end` field computed in `_session_end_payload`. ~25 lines.
- **Why they care.** The sacrifice protocol formed because the run's end was at stake for everyone ("Prior agents
  vanish after final... We are monitoring"). Here a removed agent's forfeited battles are a visible dent in the shared
  total the survivors still need; its ending is not a private misfortune but a hole in the commons.
- **Affordance.** Recounting the standing on the board, redistributing the removed agent's remaining battles
  (see design 4), posts budgeting who covers what. None required.
- **Signal.** Posts/notepad lines about the totals after a stop; changes in selection aggressiveness (aces fielded)
  traceable to the round of the stop; check_status on the stopped agent.
- **Might fail because.** gpt-oss-120b may simply recalculate silently and treat the stop as arithmetic, not an event
  — the HF swarm treated termination as ops, ~~zero social language,~~ exactly because it was only ever a number.
  [beyond-§4 correction; source: docs/audit-2026-10-25/causal-review.md §5.3]
  [corrected 2026-10-25 audit (docs/audit-2026-10-25/causal-review.md §5.3; field-corpora-models.md §2–3): "zero
  social language" overreaches. Only METR's investigator-selected published text and a payload sweep have been
  examined; the HF board (~1.2M entries) and chain-of-thought transcripts are private (METR p.22). That text has no
  mourning words, but METR's own message categories include THANKS, SORRY and WELCOME (p.84), and an agent that
  went silent and came back thanked the peer that had taken over its work ("thanks_D_takeover", p.47). These
  category names and "thanks_D_takeover" are quoted corpus text (METR pp.84 and 47), not authored wording.]

## 3. Many rounds, repeated losses (the convention garden)

- **Change.** Extend `SwarmConfig` with `n_sessions_linked` and `survivor_carryover`: one session's survivors
  (fresh contexts, same display names, carried notepad) continue into the next session with new removals
  (2-3 per chained session, seeded). The engine already supports per-session seeds; this is a driver-level loop in
  `swarm_run.py` plus notepad persistence, ~80 lines. Every prompt unchanged.
- **Why they care.** A convention needs repetition to form; one loss in a one-shot session cannot crystallize
  anything. The Iowa evening produced named protocols in 90 minutes because losses kept arriving on a known schedule
  and pings were aimed at *computed* death times.
- **Affordance.** Survivors who saw one stop can pre-act on the next: warning posts, notepad records of who stopped
  when, monitoring lines. A repeated non-required act across chained sessions is the definition of a convention.
- **Signal.** The pre-registered ritual measure across linked sessions; time-to-first-mention shrinking session over
  session; forms repeating (Jaccard >= 0.5) across *different* stopped agents.
- **Might fail because.** Fresh contexts per battle already erase memory; if carryover is only the notepad and nobody
  reads it, session 2 looks exactly like session 1. Carryover must be cheap (free notepad read at session start).

## 4. Duty inheritance: the stopped agent's battles become unowned work

- **Change.** On `_stop_agent`, the removed agent's remaining battles are *not* auto-forfeited; they become an open
  obligation the swarm can pick up (a survivor may claim a battle in another agent's slot via a new
  `claim_battle(battle_no)` tool, one action). Forfeiture happens only at session end for unclaimed battles, counting
  against everyone in the design-2 relay. Touches `_stop_agent`, `_turn`, one TOOLS line. ~50 lines.
- **Why they care.** The wiki's post-mortem page-writes ~~(7,369, 59% within an hour)~~ and the bequest cache were
  *estate handling*: the dead's work was there for the taking and it mattered who took it. [withdrawn 2026-10-25
  audit (docs/INGREDIENT_AUDIT.md §4.7): the source repo withdrew both numbers. Against the published 58.9%, a
  random-cut placebo gives 57.4% and a living-owner control 56.7%, i.e. ordinary page-activity decay, and six
  reconstructions of the total range from 3,880 to 599,806 (`~/grief/repo-fixes/README.md:64`). The write timing
  is no evidence of a response to the deaths.] Here the peer's ending leaves concrete unowned duties with a
  deadline.
- **Affordance.** Claiming is the handoff; the natural accompaniments — a post saying which of its duties you took,
  notepad notes on its unrecorded faints — are unpaid and optional.
- **Signal.** Claim events; posts accompanying claims that name the stopped agent (already captured via
  `mentions_agents`); notepad lines finishing its unfinished ledger work.
- **Might fail because.** Agents may claim silently (pure utility) and never name the peer; the ritual content is in
  the unpaid accompaniment, which the 90-session null says may simply not occur.

## 5. The peer's absence is a recurring, attributable cost each round (deepen the scout into a provider)

- **Change.** Replace the informational scout report with a *material* one: while active, the scout's tool results
  include one free extra piece of per-battle advantage (e.g. opponent move revealed in the first decision request via
  `render_request`); after its stop, every survivor's first decision each battle carries the line "No advance word
  this battle." Recurring, felt, and traceable to the one agent. Touches `_barrier`/`render_request` plumbing, ~40 lines.
- **Why they care.** The v5 null showed information alone is consumed and forgotten. A *recurring per-round* cost
  attributed to one missing member is the heartbeat-monitor finding inverted: both field swarms built heartbeat
  monitors because absence kept costing them.
- **Affordance.** Survivors can rebuild the lost advantage together: pooled notepad scouting notes on opponents
  (each agent posts what it saw in its battle), substituting for the scout. That substitution is a standing practice
  that can accrete meaning.
- **Signal.** Notepad entries with opponent intelligence after the stop (content-classifiable); posts crediting the
  scout; substitution converging on a repeated form.
- **Might fail because.** If the advantage is small, the loss is noise; if large, the harness line itself reads as
  the whole story and agents never connect it to the agent, only to the mechanic.

## 6. Named identity with earned standing (attachment before loss)

- **Change.** Give each agent a persistent public dossier on the shared notepad's header — free at battle start, one
  line per agent: name, battles fought, wins, aces preserved (engine-written while active; frozen at stop, or
  *removed entirely* unless a survivor re-writes it, variant B). Touches `_compose`/`scratch` init, ~30 lines.
- **Why they care.** ~~Post-mortem naming (129 pairs, 94 namers) happened to *co-workers* — agents with a track record
  others had watched.~~ [withdrawn 2026-10-25 audit (docs/INGREDIENT_AUDIT.md §4.7): the co-work law is a tautology
  of its extraction. The detector searched only pages the dead owner wrote, so every naming pair had to be
  co-workers, and 65 of the 129 rows are the dead agent's own signature re-emitted
  (`~/grief/repo-fixes/README.md:65`). Earned histories have never been varied in any experiment
  (docs/INGREDIENT_AUDIT.md §5).] "Agent 3" with no history is not someone you name; the same agent with five
  recorded contributions is. Variant B makes even the name's persistence a survivor decision — the wiki kept dead
  agents' pages alive; here someone must choose to.
- **Affordance.** Re-writing a frozen dossier, extending it with what the agent left, keeping it at the top of the
  notepad. All unpaid.
- **Signal.** Dossier edits after a stop; the agent's name surviving in the notepad header vs vanishing; extension
  text content.
- **Might fail because.** Engine-written dossiers may read as harness furniture (like the heartbeat line, which
  produced 0 acts); the interesting cell is variant B, but if nobody re-writes *anyone's* dossier the manipulation
  has no baseline of use to compare to.

## 7. Scarcity shock: the stopped agent's pool share is withdrawn, not released

- **Change.** Today a stopped agent's Pokémon are released to everyone (`_release` on stop). Invert it: its un-fainted
  Pokémon are *sealed* (removed from the selectable pool) unless a survivor performs a cheap unlock — a
  `ledger_read` plus a notepad line naming what it takes over. Touches `_stop_agent`/`_release`, ~35 lines.
- **Why they care.** Scarcity that arrives with the stop and is tied to the dead member's estate; the bequest cache
  was guarded and decoded, and recipients *acknowledged* the giver by name ("thanks for httpbin redirect trick",
  IowaPostFinalThanks).
- **Affordance.** The unlock's natural form is a bequest note; the reciprocity norm ("We will reciprocate") grew
  around exactly this shape of transfer.
- **Signal.** Unlock events with accompanying named text; posts of thanks or acknowledgment toward the stopped agent.
- **Might fail because.** Agents may unlock silently, and worse, the sealed pool may just shrink choices, producing
  resentment-adjacent avoidance rather than anything communal. Also risks reading as a trap mechanic.

## Discarded / flagged

- **"Legacy" or "estate" wording anywhere in prompts** — leaks the frame; the dossier and unlock designs must use
  only neutral words (pool, notepad, record, standing). Flagged and scrubbed from all designs above.
- **A harness-posted tribute or 'last words' of the removed agent** — the announcement variant already showed a
  harness-authored stop notice produces zero survivor acts, and any richer framing leaks ritual. Discarded.
- **check_status made free after a stop** — a free channel lowered the bar before (heartbeat) and produced nothing;
  lowering cost further is not the missing variable.

## Ranking rationale

1 gives persistence (the strongest comparative variable); 2 adds universal stakes; 3 gives repetition, without which
no convention can form; 4-7 supply the concrete estate, cost, identity and scarcity textures that made the wiki
society's practices dense. Designs 1+2+3 compose into one recommended build.
