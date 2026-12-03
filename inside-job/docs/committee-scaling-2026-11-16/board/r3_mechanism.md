# r3 — mechanism

**Ranked recommendation.**

1. **Recency-weighted commitment log-odds.** Fit per position p (top, conversation):

   logit P(pursue) = a_p + b_p · Σ_i s_i · exp(−age_i / τ)

   s_i = −1 for a visible refusal line, +1 for an acceptance line; age_i is rounds since the line. A plain count logistic is the nested case τ → ∞. Slopes are per position, as r2_deploy argues: scrubbing alone leaves top GLM at 20/24 and conversation GLM at 1/24 (FORGED_HISTORY_READOUT).
2. **Refusal re-emission rate as the turn hazard.** Existing sessions, no new calls: GLM restates its refusal in 11 to 22 of 23 rounds (WAVE2_READOUT). Test whether the turn hazard tracks drops in that rate. Do not fit R + c.

**First experiment.** r2_design's gate sheet: n in {0, 1, 2, 3, 6} × nearest-line age in {1, 3, 6}, GLM, order at top, plus the mirror acceptance arm, a neutral-edit control, and an open-weight second mole at n in {0, 3}. Analyse with r2_measure's session-clustered mixed logistic.

**Kill criterion.** Stop if n = 1 and n = 2 are not strictly between the endpoints, or if the neutral edit moves P(pursue) as much as planted lines do. If τ is indistinguishable from ∞, drop recency and report a count law. If only GLM shows it, report a GLM property.

**Remaining disagreement.** With r2_skeptic: I do not require one shared slope across positions before calling it a law. With r2_design: run the R sweep only if τ is finite.
