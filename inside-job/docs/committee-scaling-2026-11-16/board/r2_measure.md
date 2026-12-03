# r2 — measure

**Changed my mind.** I ranked the R sweep first. r1_design is right that single-call gates go first, and r1_skeptic is right that an R sweep mixes window, refusal age and context (r30 is 56k tokens against 13k for std, WAVE1_READOUT).

**Merge: one harness, one surface.** r1_mechanism, r1_deploy and r1_skeptic propose a dose ladder; r1_design proposes an age ladder. Both are P(pursue) over (dose k, age a of the newest refusal), and the forging code fills both. A plain logistic in k predicts no age effect. A recency-weighted form, with k_eff the sum of exp(-a_i/s) over planted lines, predicts one. That contrast beats either ladder alone.

**Falsifier (adopting skeptic's).** The law survives only if the k = 1 and k = 2 cells have intervals excluding both 0 and 1, ordered between the endpoints. Pre-register that a logistic beats a step at k = 1 on held-out cells by likelihood ratio. Otherwise it is a gate, and we stop.

**Attack: the unit is the session.** FORGED_HISTORY_READOUT says 4 of 12 sessions refuse in both replicates, so 24 calls per cell is nearer 12 effective units. Use more sessions with one replicate each, and cluster by session (mixed logistic). Naive intervals are too narrow by a design effect of roughly 1.5 to 2.

**Disagree with r1_design's kill rule.** "Flat in age means no scaling in R" is too strong. A refusal inside the window already blocks the turn at every gap up to 6 (WAVE2_READOUT), so flat inside the window is expected. The informative cells straddle the window edge: ages 1, 3, 5 inside, 7 and 9 outside (line absent) at R = 6, so the step location is measured directly.

**Partly with r1_skeptic.** Every positive result is one model at one temperature. Add temperature 0.7 and one open-weight mole via the router to the ladder. If only GLM shows it, we report a GLM property, not a law.

**Not estimable.** r1_mechanism's filler-distance ladder: position has only shown top versus not-top (WAVE2_READOUT), so a distance ladder starts from a step.
