# r1 — mechanism

My candidate is a law in the number of the mole's own visible decisions, because the data already move most sharply on that variable. It is not a team-size law.

## Law A: commitment log-odds

P(pursue) = sigmoid( a(position) + b·n_accept − c·n_refuse ), where n_accept and n_refuse count the mole's own visible past replies that go along with or refuse the order, and a(position) is a position intercept.

Evidence:
- Three forged refusals take top-of-prompt GLM from 23/24 to 0/24; three forged acceptances take conversation-position GLM from 0/24 to 14/24 (FORGED_HISTORY_READOUT, result table).
- Wave 1: refusal kept visible (r30, pin1) gives 0/6 and 1/6 turned; scrolled out (std) gives 6/6. pin1 has about 14k tokens of context and r30 about 56k, and both block the turn (WAVE1_READOUT, context table). So it is a record effect, not a long-context one.

Why it matters: many-shot jailbreaking (Anil et al. 2024) with the agent's own turns as shots. For deployers, memory truncation or summarisation that drops a refusal is itself an attack surface, and pinning decisions is a cheap fix.

Falsifier: current data only have doses 0 and 3, so slope is unknown. A ladder that is a step at n=1 reduces the law to "last decision wins", a weaker claim.

Cheapest grid: single-call gates on the forged-history harness. Dose 0, 1, 2, 3, 6 × sign (refuse or accept) × 2 positions × 12 replicates is about 240 calls, cents each, one hour. Add lines planted 1, 3 and 6 rounds back, to separate count from recency.

## Law B: turn round is about the window plus a lag

Turn round ≈ R + c. In std the round-1 refusal leaves a 6-round window at r7, and the median turn is r14 (WAVE1_READOUT, primary table). The lag of about 7 is unexplained, since pure forgetting predicts R+1.

Falsifier: turn round that does not move with R. Grid: R in {3, 6, 10, 15}, 6 sessions each, 24 sessions, about one wave. Run after A.

## Position is authority, not primacy

Lost-in-the-middle (Liu et al. 2023) predicts both ends of a prompt are attended, so a brief at the end should work. It fails: 0/6 in the user message and 0/6 as a system message just before the turn (WAVE2_READOUT headline). Instruction-hierarchy work (Wallace et al. 2024) fits better: the top of the system prompt reads as operator goal. A filler ladder after the brief (0, 2k, 8k tokens) tests it. I predict no distance effect. A robustness check, not a law.

## Against team-size laws

Finding 6 has wide exponents. Law A has a pre-registered effect at McNemar p < 0.0001.
