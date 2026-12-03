# r3 — skeptic

**Ranking**

1. **Dose-by-age response, single GLM calls.** Fit, with session as a random effect: logit P(pursue) = a_pos + b_pos * k_eff, where k_eff = sum over planted lines of s_i * exp(-age_i / tau), s_i = +1 for acceptance and -1 for refusal, with a_pos and b_pos per position. Rivals: tau infinite; a step. It is a curve only if it beats the step on held-out likelihood.
2. **R sweep (R in {3, 6, 12}, T = 40): conditional** on age mattering in rung 1. "Turn = R + c" is not a law; mechanism's r2 retraction is right.

**First experiment.** The merged design sheet: n in {0, 1, 2, 3, 6} by age in {1, 3, 6}, a mirror acceptance arm, a neutral edit, one open-weight mole at n = 0 and 3 (about 800 calls).

**Kill criterion.** Call it a gate and stop if any holds: n = 1 or 2 sits at 0/24 or 24/24; the neutral edit moves P(pursue) as much as a refusal line; the open-weight mole shows no n = 3 effect; or clustered intervals at middle doses reach an endpoint.

**Disagreements**
- **deploy:** a step is a useful threat-model number, but report it as a gate, not a scaling law.
- **mechanism:** the renewing-refusal hazard is untested; the signed sum needs a per-position slope test.
- **measure:** temperature 0.7 as one extra row only, not a second grid.

None for team size N and mole-model sweeps.
