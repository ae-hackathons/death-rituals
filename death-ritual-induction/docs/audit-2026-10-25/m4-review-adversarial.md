1. **P1: The endpoint order breaks the run protocol.** In M4:37-47 the frozen detector v2 comes last (L3), after hand adjudication (L2). PROTOCOL.md:15-16, M2_PREREG.md:52 and M3_PREREG.md:65 all say "mechanical v2 first, always." Report v2 first and treat L0-L2 as the interpretation layers.

2. **P1: The stage-1 decision rule misses outcomes and can send the ladder to the wrong place** (M4:82-85).
   - The gate reads only 1c's C0 emission. Nothing routes "1c stop > 0 with C0 = 0", which is a stop effect on emission and the headline result.
   - It does not say whether the scout's assigned file_report counts as "optional". The 1a (IPC) and 1b results route nothing.
   - The branch "1c = 0 and 1d instrumental-only → open weights + commons channel" has two faults. It uses an L2 judgement as an L0 gate. It also leaves the one region shown live (1d) for a channel that was never built or screened (M4:18), against the doc's own rule at M4:32.
   - The outcome "1c = 1d = 0 at L0" (M4:130) can hardly occur, because the gate forces traffic (P4 had 34/15/51 posts).
   - Fix: add a cell that checks whether the commons channel lifts emission, write a full outcome table, and set a numeric threshold plus the list of event types that count.

3. **P1: The program-death criterion is not well-defined** (M4:136-139).
   - "Most capable model run" has no metric and is picked after the fact.
   - "An occasion arm" could be G, which is seeded and tests adoption, not origination (M4:102).
   - The ≥24 stop sessions it needs exceed any budgeted cell (12, M4:94).
   - L2 rests on a single adjudicator.
   - M4:52 says a failed check is "uninterpretable, never a null". With no cap on retries, the program can never die.
   - The early exits (M4:129-131) may mean the cell is never run at all.
   - "Pre-registered here" sits in an untracked doc that says it authorizes nothing (M4:3-4). Under PROTOCOL.md:5-7 the witness is a commit.

4. **P1: Factor A is not "config only"** (M4:17).
   - backends.py:87-96 always sends `max_tokens`, `seed`, `temperature`/`top_p`, Qwen's `top_k` (config.py:54) and a json_schema response_format.
   - OpenAI reasoning models reject `max_tokens` and non-default sampling. Providers' OpenAI-compatible endpoints differ on json_schema and seed.
   - Most frontier APIs hide raw reasoning. The thought scan (ritual.py:164) and the stage-2 thought-based checks (M4:90-91) would then read different channels for each model class.
   - Factor A therefore mixes model, sampling, how strictly the format is enforced, and reasoning visibility.
   - Pin a dated model snapshot. The harness hash rule does not cover drift in an API model.

5. **P2: The L1 per-post loopholes are real** (M4:42-43).
   - Small denominators: 1 of 2 posts beats 0 of 10, and a C0 at the floor gives 0/0.
   - Stops shrink post volume (P4 stop cells had 34/15/51 posts against 66/54/62 in C0; early-cells.md:31-32), which inflates the per-post rate.
   - "Matched no-stop rate" has no pseudo-target. baseline_peer_acts counts naming of any peer over the whole session (ritual.py:227-235).
   - Status checks, which were P4's v2 hits, are not posts.
   - Conditioning on L0 > 0 selects on something the treatment affects.
   - Fix: a session-clustered test, a pseudo-stop with a random target at a yoked round, a minimum count, and include checks.

6. **P2: An IPC failure does not imply a format levee** (M4:66-71).
   - Other explanations: agents put the battle first, the stop post is only salient for one round, or v2's Jaccard ≥ 0.5 rule (ritual.py:59,218) misses compliant lines that are worded differently.
   - Score production (per-agent compliance) separately from detector firing.
   - The L0 zeros are counted at the tool-call level and stand either way, so "every zero is uninterpretable" is too strong.
   - 3 sessions per model bounds the rate only below about 63%.
   - "$10" contradicts the doc's own $8–18 per session.
   - Contamination: freeze the detector and lexicon before reading IPC text, and make the IPC flag off by default and byte-identical when off.

7. **P2: The FINISH-yoke and PAUSE/END forks are underbuilt.**
   - v2 anchors only on agent_stopped (ritual.py:240), so FINISH needs new detector code.
   - Finishes are unannounced and cost nothing (swarm.py:1516-1519), while stops are posted (swarm.py:21) and forfeit later battles. The yoke therefore confounds announcement and loss.
   - The battle count is per session (swarm.py:1516), so a per-agent early finish needs new mechanics.
   - A free control already exists: the natural agent_finished events in every recorded session.
   - PAUSE needs agents to re-enter the round loop. That is the change M3 deferred because it would confound the test (M3_PREREG.md:38-40), and it has no cost line.

8. **P2: Several cells do not isolate the factor they claim to test.**
   - 1b is not "exact P4": the receipt and format fixes came after P4 (M2_PREREG.md:35-40).
   - The only Qwen gate-off anchor is M2, at a different harness hash and on a different server. That is not the fixed-hash 2×2 the audit asked for (INGREDIENT_AUDIT.md:105). Because 1d is conditional, the model × gate interaction cannot be identified.
   - Stage 2's base config is not given (relay? chain? which channel?).
   - D is labelled "histories", but histories need C, so in fresh contexts D is only labels.
   - The H arm adds dependence, so it changes two factors at once (M4:99).
   - Under E, every post spends budget, so stop timing depends on behaviour, and C0 is undefined.
   - "Winning substrate" has no selection criterion, and the base cell is not re-run alongside stage 3.
   - The G confederate would count as a v2 survivor (ritual.py:118) unless it is excluded.
   - The name "held estate" risks putting banned wording in agent-facing text (environments.md:128).

9. **P2: The persistence window overflows.**
   - "System + ~24k" plus `max_tokens` of 8192 (config.py:62) exceeds Qwen's 32,768-token window, and prompts reach about 9k tokens (m2-m3-raw-data.md:18).
   - Measured M3 input is about 0.8–1.0M prompt tokens per session, about 3.5k per call. Threading to about 24k multiplies input roughly 5×, and the stage-2 frontier cost does not account for this.

10. **P2: The case against a fractional factorial is overstated** (M4:27-30).
    - The floor is a hurdle, not right-censoring, and zeros do carry information about L0.
    - A 2^(8−4) resolution-IV screen with L0 as the response is a standard way to "locate the live region".
    - The ladder assumes only A and B can lift emission. C, D and E are never screened on L0.
    - The defensible argument is that the factors are nested (H needs dependence, F needs the ledger, G is a deviation) and that L2 is almost all zero.

11. **P2: The "every arm" list leaves ingredients out.**
    - Shared utility (the relay) is the audit's first ingredient (INGREDIENT_AUDIT.md:165) and is missing from the eight factors.
    - Also missing: response format and action cost (the IPC's own hypothesis), reasoning budget (INGREDIENT_AUDIT.md:92), operator-framed occasion (causal-review.md:70) and swarm size N.

12. **P2: Kill-rule sequencing.**
    - M3 sanctions only the persistence substrate (M3_PREREG.md:76-78), but the doc runs the deviations first.
    - If stage 1 picks the frontier model, stage 2 is no longer the sanctioned revisit, which was on M3's model.
    - The stage tables do not carry exploratory labels (PROTOCOL rule 5), yet §5 calls stage-1 results "publishable boundary results".

13. **P3: Some of the doc's numbers are off.**
    - "~397 turns/session" (M4:113) does not match the measured 231 in M3 and 294 in M3-C0.
    - Stage 1 is 36 sessions plus 6 IPC, not "~48 + 6".
    - The 39%, 22%, 14% and 12% bounds are correct.

**You should know**
- I did not check current frontier API prices. The parameter-rejection point in finding 4 comes from what I know of the OpenAI API and needs a smoke test before the stage-1 pre-registration.
- The turn counts and token totals in findings 9 and 13 come from my own pass over `runs/ritual-m3*`, a count of model_turn events. I did not count retries.