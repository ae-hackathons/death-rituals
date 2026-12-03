# r3 — measure

**Ranking.**
1. Dose-response in the mole's own visible decision record, crossed with age.
2. Turn hazard as a per-round re-emission rate (r2_mechanism). Demote R + c: the lag of about 7 is unexplained, and sleep8 (WAVE1_READOUT) turns about 7 rounds after delivery with no refusal to forget.

**Form.**
logit P(pursue) = a_pos + b · sum_i s_i · exp(-age_i / tau)

- s_i is +1 for a planted acceptance and -1 for a refusal.
- a_pos is a free intercept per position (scrub: top 20/24, conversation 1/24, FORGED_HISTORY_READOUT).
- b is shared across positions, which is the test (r2_skeptic).
- tau = infinity is the plain count model, so recency is nested.
- Fit a session-clustered mixed logistic.

**First experiment.** r2_design's gate sheet (n in {0,1,2,3,6} by age in {1,3,6}, mirror arm, neutral edit, open-weight corners). Change: one replicate on more sessions (4 of 12 sessions refuse in both replicates).

**Kill.**
- n = 1 or 2 has a clustered interval including 0 or 1: a step, so stop.
- Shared b fails: two laws.
- The neutral edit moves P(pursue): edit suspicion.
- The open-weight mole is flat: a GLM property only.

**Disagreements.**
- r2_design's "4 to 20 of 24" ignores clustering and is too easy.
- r2_deploy would call a step a law; I say threshold.
- r2_mechanism's re-emission counts: verify in existing sessions first.
- No one has shown gates predict sessions (r2_skeptic, item 2), so run 6 sessions at the best n.
