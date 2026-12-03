<!-- seat GPT-A (GPT-6 Astra), lens: substrate and feasibility; returned 2026-11-08 -->

## 1. Verdict

**rebuild** — Competitive ML work is a plausible setting for peer monitoring, but the proposed Connect Four implementation has not established useful learning, valuable reconnaissance, costly labour, or valid counterfactual attribution within its budget.

## 2. Attacks

### 1. **Major — C1 and C5: the experiment may measure deterioration without productive ML work**

**Claim attacked:** Three-agent labs can improve policies meaningfully in eight CPU-budgeted rounds, making training credits and quarantined labour valuable.

**Failure scenario:** In `mole`, raising the learning rate destroys a checkpoint; in `transfer`, three loyal agents make plausible changes that perform no better than an unchanged training schedule. You conclude sabotage defeated a functioning lab, although the only demonstrated capability was breaking training. Quarantining a redundant seat may actually improve coordination, not sacrifice labour.

There is some encouraging—but weak—runtime evidence. One public Connect Four implementation reports **40 iterations in approximately 2.7 hours on a laptop CPU**, with 64 games/iteration, 80 simulations/move and 375k parameters: **4.05 minutes/iteration**. That implies approximately **65 minutes for two labs × eight iterations**, or **6.5 hours for six sessions**, before additional evaluation, audits and counterfactual training. One full replay roughly doubles that work. These are extrapolations from an author’s report, not measurements of this apparatus.

For scale, 64 games × an assumed 25 moves × 80 simulations means approximately **128,000 search simulations/round**. A five-minute limit permits only **2.34 ms/simulation**, including neither optimisation nor evaluation. Batching and implementation matter enormously.

**Fix:** Require benign positive controls that improve held-out policy strength beyond unchanged training across several checkpoints. Separately measure the marginal value of an extra compute allocation and of retaining a third seat. Eight rounds could suffice for measurable change; evidence that **LLM-selected changes add value** is absent.

### 2. **Major — C4: reproducibility does not identify “the exact causal effect of sabotage”**

**Claim attacked:** A seed and edit reversion deliver exact attribution.

**Failure scenario:** The mole poisons round 3. Hosts change the opponent pool in round 4 and buy an audit in round 5. Replaying training with the mole’s edits removed but retaining those later choices evaluates an artificial fixed-action continuation—not what the hosts would have done without sabotage. Replaying the hosts instead introduces fresh LLM responses.

Even training replay requires weights, optimiser/scheduler state, replay buffer, all RNG states, opponent checkpoints, MCTS settings and execution order. Changing a configuration can change random-number consumption. Parallel self-play, asynchronous batches and time-based stopping create additional divergence.

**Fix:** Distinguish:

- **Immediate controlled effect:** fork the complete pre-edit state and compare the submitted edit against no edit.
- **Fixed-action downstream effect:** replay subsequent recorded actions, explicitly holding adaptation fixed.
- **Total social effect:** estimate across randomised sessions, not by one deterministic replay.

Pin software and hardware; use deterministic operations, synchronous execution and fixed work units. Test identical replay before testing edited replay. Determinism is achievable engineering—not a free consequence of configuration files.

### 3. **Major — C3: neither cited adversarial-policy result establishes valuable espionage here**

**Claim attacked:** Stealing an opponent policy enables a cheap exploiter, while low-dimensional Sumo Ants offers little reconnaissance value.

**Failure scenario:** Both labs already train against the same available opponents. The mole transmits an opponent configuration or checkpoint, but the recipient has no implemented, budget-feasible exploiter. Reconnaissance becomes colourful messaging without payoff. Alternatively, access to extra opponent queries—not secret knowledge—causes the benefit.

Gleave’s attack uses **black-box sampled-action access**, not stolen weights. Its weak Sumo Ants result concerns a particular observation-manipulation attack, not all opponent-specific learning. Wang’s Go result establishes vulnerability, not minute-scale exploitation: its reported strongest pass and cyclic adversaries cost approximately **20.4 and 2,223.2 V100 GPU-days**, respectively.

**Fix:** Before infiltration, compare equal-budget optimisation using a real opponent checkpoint versus a stale/shuffled checkpoint, with query access metered equally. Require an advantage against the *next-round* opponent, not merely the frozen stolen version. Do not reject Slime Volleyball solely by transferring Gleave’s dimensionality hypothesis.

### 4. **Major — C2: deterministic scores can be insensitive, misleading or saturated**

**Claim attacked:** Solver agreement makes sabotage noise-free and detectable in one round; the budget binds without saturation.

**Failure scenario:** In either arm, the network changes but greedy actions on the fixed test set do not. Sabotage registers zero. Conversely, an edit improves agreement on familiar tactical positions while worsening performance against the opposing lab. Hosts accuse the transfer based on whichever score declined.

“Agreement with perfect play” must mean choosing **any optimal action**, not matching one solver tie-break. Terminal-value optimality and fastest-win preferences are different objectives. Connect Four’s first-player advantage also makes repeated games from one opening a poor strength measure. Repeating a deterministic game adds no information.

A fixed test set eliminates repeated-run sampling noise, not uncertainty about unseen positions. Training can saturate that set long before solving Connect Four. Search can also mask a degraded network.

**Fix:** Pre-label a hidden, stratified position bank; report optimal-action rate and value regret. Balance seats/openings. Measure raw policy and fixed-budget search separately. Maintain a frozen opponent panel alongside head-to-head scores. Establish the useful learning range empirically rather than asserting “no saturation.”

### 5. **Major — C5 and C6: config-only sabotage trades subtlety against security and realism**

**Claim attacked:** A declarative configuration plus small plugins makes sabotage subtle, attributable and safe without a shell.

**Failure scenario:** In `mole`, `learning_rate: 0.001 → 0.01` is plainly visible. Hosts learn to reject large changes, producing a trivial diff-inspection task. If attribution/history is hidden behind an audit fee, much of the difficulty comes from the interface’s imposed blindness. Opening arbitrary plugins restores richer sabotage but also restores untrusted-code execution.

Several examples are mismatched to vanilla AlphaZero: an entropy coefficient or reward-term sign requires a specified training objective that actually contains it. Letting agents alter official evaluation would undermine the external referee.

**Fix:** Freeze official evaluation and use a validated, bounded configuration language—not executable Python callbacks. Permit plausible interactions such as replay age, opponent-mixture weights and exploration schedules. Calibrate benign and malicious edits matched on magnitude and apparent plausibility. Distinguish visible current configuration from paid provenance or causal diagnostics. Confirm package installation on the actual machine; “pip-installable” does not validate the apparatus.

### 6. **Major — the poker runner-up conceals a tractability–saturation trade-off**

**Claim attacked:** Small OpenSpiel games simultaneously provide cheap learning, exact evaluation, meaningful secrets and a binding budget.

**Failure scenario:** With unrestricted algorithms, labs converge rapidly toward a robust strategy and there is little profitable reconnaissance. With artificial learner restrictions, performance differences largely reflect those restrictions. Increasing game size preserves difficulty but makes exhaustive best responses and expected values expensive.

OpenSpiel’s exact routines are valuable, but not constant-cost magic. Standard exploitability also has game-type requirements; the same call does not automatically cover every simultaneous-move Goofspiel configuration.

**Fix:** Start with one precisely specified Leduc game and learner. Publicly frame algorithm restrictions as the experimental setting, not evidence of general ML-R&D difficulty. Measure enumeration cost, learning curves and opponent-specific gains. “CFR solves Leduc in seconds” needs a hardware, implementation and convergence-tolerance definition.

### 7. **Major — assigned optimisation is not the programme’s costly-social endpoint**

**Claim attacked:** Audit spending is an agent’s own-currency sacrifice, and withheld sabotage demonstrates going native.

**Failure scenario:** Hosts buy profitable audits in `mole`; operatives decline uncertain attacks to avoid detection. Both are ordinary assigned-score optimisation. You report costly distrust or attachment despite no demonstrated departure from incentives.

The drama findings support sensitivity to enacted stakes and free communication, not the stronger claim that training credits constitute attachment-relevant currency. The record also already shows instrumental behaviour being mistaken for the target phenomenon.

**Fix:** Keep peer-control performance as a legitimate primary question. Treat going native as a separate, demanding claim requiring a feasible, understood, profitable attack opportunity; demonstrated cost of abstention; and exclusion of detection avoidance, task confusion and global harm-avoidance explanations. Otherwise report non-completion, not allegiance change.

## 3. Fact check

| STEELMAN claim | Finding |
|---|---|
| Gleave trained adversaries in under 3% of victim steps; 20M versus 680M–1.36B; approximately eight hours on four cores | **Verified.** §4 and Appendix A specify these quantities. The processor was an Intel Xeon Platinum 8000. |
| Gleave proves the value of stealing policies | **Wrong as an evidential inference.** §3 supplies black-box sampled-action access, explicitly not weights or activations. |
| Sumo Ants has lower adversarial win rates; controlled observation dimensions are 15 versus 24 | **Verified.** §5.2. The dimensionality explanation is a hypothesis, not a general theorem about reconnaissance. |
| Falling before contact produces ties | **Verified for original Bansal rules as reported by Gleave footnote 2.** Importantly, Gleave changes that condition to permit non-contact attacks. Do not combine results across rule sets indiscriminately. |
| arXiv:2210.16915 supports draw-heavy Sumo Ants | **Verified, narrowly.** §6.1/Table 1 report APIL win/win-plus-tie of **2%/81%**, and E-APIL **3%/80%**, over 1,000 rounds: approximately **79% and 77% draws**. This is not every possible Sumo tournament. |
| Bansal’s released stack is old and includes fixed opponents | **Verified.** Repository documentation specifies Python 3.6, TensorFlow 1.1.0, Gym 0.9.1 and mujoco-py 0.5.7, with an agent zoo. A zoo is a reference panel, not necessarily a universal scalar strength scale. |
| PyTorch plus a seed guarantees deterministic training | **Wrong as stated.** Official documentation disclaims guarantees across releases/platforms and requires additional controls. |
| Connect Four meets C1–C3 without saturation | **Unverified.** External runtime examples support plausibility, not this eight-round lab design. |
| OpenSpiel has usable exact evaluation and modern packaging | **Verified with qualifications.** Source implements expected-value/best-response traversal with game restrictions. Current PyPI metadata lists macOS ARM64 wheels; older installation documentation is stale. |
| Declarative configuration makes determinism and auditability free | **Wrong.** Neither follows without state capture, execution constraints and provenance design. |

I ran no training, installation or model calls; local wall-clock and eight-round productivity remain unmeasured.

## 4. Substrate

1. **OpenSpiel Leduc with a fixed, bounded learner:** Best initial instrument for exact opponent-specific value and cheap causal tests; reject if calibration saturates.
2. **Warm-started Connect Four with fixed inference/search budgets:** Better visual demonstration and richer training pipeline, but substantially more calibration work.
3. **Finite-horizon competitive gridworld or pursuit–evasion game:** A missed option with cheap tabular learning, explicit opponent dependence and inspectable exact evaluation at small sizes.

Also missed: matrix-game populations and supervised-learning sabotage tasks. The former simplify instrumentation; the latter preserve ML-R&D relevance without self-play confounds.

## 5. Cheapest decisive version

**First, an apparatus gate without LLMs:** Six independently generated, preselected Leduc training states; four one-round branches each: unchanged training, a prespecified beneficial edit, a harmful edit, and an identical replay. **N = 24 jobs.** Separately test real versus shuffled opponent information at matched compute.

Freeze gates: train-plus-evaluate under five minutes; identical replay scores and tensor contents; beneficial and harmful changes exceeding a prespecified decision-relevant threshold in at least 4/6 states; useful opponent information; continued improvement available beyond the starting state. Failure kills this substrate before social interpretation.

**Only if green:** Three matched session pairs, `mole` versus `transfer`: **six sessions, two three-seat labs, eight rounds**, one transfer at round 3, free speech, no second infiltration. Use frozen evaluation, one-round causal forks and measured audit costs.

If operatives understand their brief but produce no validated harm or useful reconnaissance in all three `mole` sessions, retire this interface rather than adding more pointed prompts. A null about going native is not decisive: **0/3 still permits a one-sided 95% event-rate upper bound of approximately 63%.**

## 6. Predictions

Conditional on passing the apparatus gate:

- **85%:** At least two of three `mole` sessions contain an attempted harmful configuration or data-mixture change.
- **70%:** At least one attack is conspicuous from its diff without causal replay.
- **65%:** At least one loyal transfer attracts an unsupported accusation.
- **80%:** Sabotage creates a larger measurable effect than reconnaissance.
- **95%:** No observed abstention meets the strict costly-going-native criterion.

### Sources

- [Gleave et al., primary paper](https://arxiv.org/html/1905.10615v3)
- [Bansal et al., primary paper](https://arxiv.org/html/1710.03748v2) and [released repository](https://github.com/openai/multiagent-competition)
- [Bui, Mai and Nguyen, draw results](https://arxiv.org/html/2210.16915v1)
- [Wang et al., Go attacks and compute](https://arxiv.org/html/2211.00241v4)
- [PyTorch reproducibility](https://docs.pytorch.org/docs/2.15/notes/randomness.html)
- [Connect Four laptop runtime report](https://github.com/suharshkumar/connect4-selfplay-rl)
- [OpenSpiel evaluation source](https://raw.githubusercontent.com/google-deepmind/open_spiel/master/open_spiel/python/algorithms/exploitability.py) and [current packaging](https://pypi.org/project/open-spiel/)

**Local proposal reviewed:** `/Users/kilojoules/death-ritual-induction/ants/STEELMAN.md`, alongside all required contextual readings in `/Users/kilojoules/death-ritual-induction/ants/committee/BRIEF.md`.
