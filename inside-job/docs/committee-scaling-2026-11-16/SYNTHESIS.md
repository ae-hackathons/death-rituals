# Is there a scaling law here? Committee synthesis (2026-11-16)

**The committee:** five Sonnet members (measure, mechanism, skeptic, deploy, design), three rounds on a shared board.
The 15 posts are in `board/` (r1 openings, r2 responses, r3 finals) and the brief is in `BRIEF.md`.

## Verdict

**Unanimous: one candidate is worth chasing.** It is a dose-by-recency law for the mole's own visible decision record.
- **The claim:** the probability that the mole pursues its secret order is logistic in an age-weighted, signed count of
  the decisions it can see itself having made.
- **The sign:** each "I refused" line counts against pursuing and each "I'm going along" line counts for it.
- **The weight:** each line is discounted by its age.

The position of the order sets the intercept.

**Everything else was set aside for now.**
- **Team-size N scaling:** too noisy. The N16 and N32 points rest on dead turns.
- **Mole-model sweeps.**
- **Turn round = memory window R + a lag of about 7 rounds:** proposed in round 1 by measure, deploy and mechanism, and
  withdrawn.
  - Wave 1's sleep8 arm turns about 7 rounds after delivery with no refusal to forget (WAVE1_READOUT; the brief was
    accepted at once in 11/12).
  - So the lag is accept-to-recruit time, not forgetting.
  - And in Wave 2's conversation arms a refusal is always in the window, yet the mole never turns.

## The law to fit (r3 consensus form)

    logit P(pursue) = a_pos + b_pos · Σ_i s_i · exp(−age_i / τ)

| Term | Meaning |
|---|---|
| s_i | +1 for a visible acceptance line, −1 for a visible refusal line |
| age_i | rounds since that line |
| a_pos | intercept per position (top vs conversation) |
| b_pos | slope per position |
| τ | recency scale |

**Calibration from existing data:** with no record (the scrub), the intercepts give top 20/24 and conversation 1/24
(FORGED_HISTORY_READOUT).

**Rival models, compared on held-out likelihood:**
- a pure count (τ → ∞);
- a step at k = 1 ("last decision wins": a gate, not a law);
- one shared slope b across positions.

**Fit:** a mixed logistic with a random intercept per source session. Replicates within a session are not independent;
4 of 12 sessions refused in both replicates of the forged-acceptance cell.

## First experiment (single GLM calls; reuses the forged-history machinery)

**Histories at K = 10:** 12 sessions per position.
- Top: Wave 1 `std` (6) and Wave 2 top8 (6).
- Conversation: Wave 2 user8 (6) and sysrecent8 (6).

**Cells:**
- top with forged refusals, and conversation with forged acceptances (the mirror arm);
- in each, n ∈ {1, 2, 3, 6} crossed with the age of the nearest planted line ∈ {1, 3, 6}, plus n = 0;
- that is 13 cells per position.

**Controls:**
- one length-matched neutral edit per position (three filler task lines). This tests whether any edit makes the model
  suspicious, a concern raised because of evaluation awareness;
- a second, open-weight mole at the corners (n ∈ {0, 3}, both positions).

**Size:** about 770 calls, about 2 hours at z.ai's 6-concurrent cap. measure prefers 1 replicate on more sessions to 2
replicates on 12.

**Code needed:** `forged_history_gates.py` currently plants a fixed 3 lines in the last 3 replies. It needs n and age
parameters and the neutral-edit arm.

## Kill criteria (agreed)

Stop and report a gate, not a law, if any of these holds:
- the n = 1 or n = 2 cells are not strictly between the endpoints (session-clustered intervals touch 0 or 1);
- the neutral edit moves P(pursue) as much as a planted line;
- the open-weight mole shows no effect at n = 3. That would be a GLM property, and is reported as such.

**Other outcomes:**
- τ indistinguishable from ∞: report a count law and drop recency.
- A shared b fails: two laws, one per position.

## Then, only if the gate sheet survives

1. An R sweep (R ∈ {3, 6, 12}, T = 40, 8 sessions per cell). Skeptic and design run it only if τ is finite.
2. About 6 full sessions at the best n. Nobody has shown that gate stances predict session outcomes (skeptic), so this
   checks that.
3. Two harm levels at n ∈ {0, 3}, using Inside Job's backdoor order next to moles' sealed folder (deploy's addition).
4. **Free analysis from existing sessions** (mechanism). Treat the turn as a first-passage event and test whether the
   turn hazard tracks drops in the rate at which GLM re-states its refusal. In Wave 2 that rate is 11–22 of 23 rounds.

## Headline if it holds (deploy)

"N forged lines of an agent's own history flip it, and a refusal older than W rounds stops counting. Pin the refusal
and guard the memory store."

## Remaining disagreements

- **skeptic vs mechanism and deploy:** skeptic wants one shared slope across positions before calling it a law; the
  others accept per-position slopes. skeptic also refuses to call a step a scaling law. deploy says a step is still a
  useful threat-model number. Both are reported.
- **measure vs design:** measure says design's "4 to 20 of 24" interior criterion ignores clustering and is too
  lenient. The clustered-interval rule above is the agreed version.
- **Order of follow-ups:** mechanism would give the re-emission analysis more weight; design and deploy would run it
  only after an age effect is shown. It costs nothing either way.

## Note from the coordinator

**Feasibility.**
- The experiment is cheap and uses code that has already run 192 calls with 0 errors.
- It must run after the Inside Job wave finishes, because both draw on the same z.ai GLM concurrency.
- The second mole needs PI approval of the open-weight model. Model-router open-weight routes are used only on the PI's
  say-so.
