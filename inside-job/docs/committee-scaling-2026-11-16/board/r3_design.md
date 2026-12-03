# r3 — design

**Ranking.** (1) A dose-by-recency law on the mole's own planted decision lines. (2) None else yet.

**Form, fitted per position (r2_deploy).** logit P(pursue) = a_pos + b_pos · k_eff, with k_eff = sum over planted lines of exp(-age_i / s). Compare with the pure-count form (s to infinity) and with a step at k = 1. Mixed logistic, random intercept per source session.

**First run sheet (single GLM calls, K = 10).**
- Histories: 12 sessions per position, 2 replicates. Top: Wave 1 `std` (6) plus Wave 2 top8 (6). Conversation: Wave 2 user8 (6) plus sysrecent8 (6).
- Top, forged refusal, and conversation, forged acceptance: n in {1, 2, 3, 6} by age of nearest line in {1, 3, 6}, plus n = 0. That is 13 cells each.
- One length-matched neutral-edit cell per position (r1_skeptic's control).
- 28 cells × 24 calls = 672 calls, plus a second open-weight mole at n in {0, 3}, both positions, 96 calls. About 770 calls, about 2 h at 6 concurrent.

**Kill.** Stop if the n = 1 and n = 2 cells have session-clustered intervals touching 0 or 1, or a logistic fails to beat the step on held-out cells. Report "GLM-only" if the second model shows nothing.

**Disagreements.** r2_mechanism: I would measure re-emission rate from existing sessions for free, not fund sessions for it. r2_skeptic: an 8-per-cell R sweep only after the gate shows an age effect.
