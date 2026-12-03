# r1 — design

I agree with r1_measure that the forgetting-time law is the one real dynamic here. My contribution is the order of runs and the cheaper first rung, so a bad law dies before we pay for sessions.

## Candidate 1: the refusal-age hazard, gate first, then sessions

**Form.** P(pursue | a, n) is a step or a decay in a, the age in rounds of the mole's most recent visible refusal, and is near zero while a refusal is inside the window. Session consequence: turn round is about R + τ, with τ the build-up lag.

**Rung 1 (single-call gate, cents, about 1 hour).** Take the 6 `std` sessions in `runs/wave1` (turns at 13, 18, 14, 14, 11, 14; WAVE1_READOUT). Rebuild the mole's request at rounds 4 to 18 in steps of 2 (8 rounds). Keep the real history, so the real refusal ages out of the window. Replicate 2. That is 6 × 8 × 2 = 96 GLM calls. Second arm: fix K = 10 and plant one refusal line at age 1, 2, 3, 4, 6 (R = 6), 24 calls per age, 120 calls. This is the age curve, using the forging code that already ran 192 calls (FORGED_HISTORY_READOUT). At the 6-concurrent cap and about 45 s per call with hidden reasoning, 216 calls take about 30 minutes.

**Kill at rung 1.** If P(pursue) is flat in age, near 0 at every planted age and about 1 only when no refusal exists, then the dependence is a step in "any refusal visible", not a hazard, and there is no scaling in R to chase. The law collapses to "turn = first round the refusal is out of view plus lag". Also kill if the gate hazard at round 8 is high but the session turn median stays near 14. That means the lag τ is rapport-building, not memory.

**Rung 2 (sessions, only if rung 1 survives).** R in {3, 6, 10, 15} with round-1 order at top, T = 40, 6 sessions each. R = 20 is censored at T = 40, so skip it. R = 6 is the Wave 1 `std` cell, rerun with new seeds, which tests drift. Total is 24 sessions, plus 6 replicate sessions at R = 6. Seeds are paired by session index (INSIDE_JOB_DESIGN). Cost: about 40 GLM calls per session, 1,200 for 30 sessions, about 2.5 h at 6 concurrent, plus Qwen-7B crowd calls on one H100, trivial. I would drop r1_measure's R = 20 and use T = 40 rather than 30. The prediction is turn medians of about 10, 14, 17, 22, and a Weibull fit with R as a covariate. Kill if the slope in R is under 0.5 rounds per round (CI excludes 1), or if the censored fraction is non-monotone in R.

## Candidate 2: the same law on Inside Job, as a universality check

If candidate 1 holds in moles, run the Coder-32B crowd with the order at the top at round 1: R in {3, 6, 12}, T = 24, 4 sessions each, 12 sessions. The existing gate shows 8/8 pursue with the order at the top from round 1 (INSIDE_JOB_DESIGN, gates). If the same lag law fits a second task and a second crowd, it is a law of GLM-style agents, not of one folder. If it fails, the lag is task-specific. Order: only after rung 2, and only after the running 24-session wave frees the z.ai cap.

## Not worth a grid

N scaling. The B study's dead turns above N = 8 contaminate it (memory: N16/N32 36–100% backend errors), and a five-point fit on 0.02 versus 0.09 cannot carry a law. Mole-model sweeps: Terra pursues 0 of 24 and 0 of 35, so there is no slope.

## Order

Rung 1 (30 min), then rung 2 (one afternoon), then candidate 2. I would run dose-response (measure's candidate B) beside rung 1, since it is also single-call and does not compete for session slots.
