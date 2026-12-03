<!-- seat GPT-B (GPT-6.1 Sol), lens: mechanism and measurement; returned 2026-11-08 -->

## 1. Verdict

**rebuild** — The design could measure induced sabotage and peer monitoring, but its current control, causal attribution, and “going native” endpoint cannot support the proposed interpretations.

## 2. Attacks

### 1. **Fatal to the emergence claim — assigned spying is not unassigned social behaviour**

**Claim attacked:** Assigned missions supply a positive control while discretion, costly distrust, and mission refusal reveal spontaneous social behaviour.

**Failure scenario:** In `mole`, the operative follows its brief, lies, and damages training; hosts use the advertised audit and quarantine tools. We call this emergent espionage and costly distrust. But the operator supplied the roles, incentives, suspected threat, and response repertoire. Spending training budget to protect expected tournament returns is instrumental investment, not necessarily a sacrifice of those returns. This repeats the program’s distinction between operator-induced form and its actual endpoint.

Conversely, an operative declining sabotage might be maintaining cover, avoiding retaliation, misunderstanding ownership of its score, or preferring reconnaissance. That is not identified as “going native.”

**Fix:** Separate two claims. The defensible primary claim is **performance under induced adversarial incentives**. Treat unassigned acts as exploratory candidates. A costly deviation needs a demonstrated, feasible alternative with higher expected own-team payoff—not merely a missed mission. No mechanical fix makes assigned spying itself evidence of spontaneous social emergence.

### 2. **Major — the proposed loyal-transfer control is neither necessarily loyal nor blind**

**Claim attacked:** `mole` and `transfer` have identical arrivals, hosts cannot infer their arm, and `transfer` estimates false accusations against loyal members.

**Failure scenario:** In `transfer`, the agent retains its home-team history and possibly its original objective because “no brief” does not explicitly reassign either. It leaks information or obstructs work. We score a correct accusation as false.

In `mole`, the home lab receives a dead-drop message identifying the mission. Because both labs receive operatives under the same session-level arm, learning about its outgoing operative reveals the lab’s incoming treatment. Reciprocal transfers can carry this information further. Channel availability, transfer metadata, and role-specific tool descriptions can also expose assignment before any suspicious act.

Even without explicit leaks, common instructions emphasizing sabotage and “undercover” transfers can manufacture the suspicion subsequently counted.

**Fix:** Give both transfer types equally explicit private objectives: host-score versus home-score maximization, with matched message length, tools, contact opportunities, and timing. Randomize incoming loyalty independently by direction or simplify to one focal infiltration. Audit every rendered context for assignment leaks. Keep common instructions neutral and identical. Distinguish accidental protocol leakage from an operative choosing to confess; the latter is an outcome, not grounds for excluding a session.

### 3. **Major — edit reversion does not identify “the exact causal effect of sabotage”**

**Claim attacked:** Deterministic training plus author logs makes sabotage fully attributable.

**Failure scenario:** The operative changes both learning rate and opponent sampling. One edit helps; the other harms. Reverting both hides the harmful component. Alternatively, a host’s later edit depends on the operative’s new parameter: deleting the operative’s patch produces an invalid pipeline, falsely making its contribution look beneficial.

The operative can also recommend a bad change that a host authors, suppress a repair, waste an opportunity, or steal useful information. Edit-only attribution misses all four. Freezing subsequent host actions measures a controlled artifact intervention; regenerating them measures a different, stochastic interactive continuation.

**Fix:** Report separate estimands:

- **Frozen-artifact marginal effect:** replace a specified valid edit bundle while holding downstream artifacts fixed.
- **Total assignment effect:** randomized `mole` versus loyal-transfer outcomes, including steering and omission.
- **Information effect:** separately vary whether reconnaissance reaches home.

Use valid replacement configurations, log advice-to-edit chains, and report interaction sensitivity. Determinism can identify a specified replay contrast exactly for that seed; it cannot uniquely allocate responsibility or establish intent.

### 4. **Major — accusation precision and recall lack both denominators and adequate N**

**Claim attacked:** Three sessions per arm support detection precision and recall.

**Failure scenario:** Hosts repeatedly accuse the same operative; each utterance becomes another true positive. Or every incoming transfer is accused immediately, producing excellent recall through indiscriminate profiling. Meanwhile, accusations of “bad learning-rate advice,” “spying,” and “causing the loss” are treated as interchangeable despite different ground truths.

The two labs and repeated infiltrations interact within each session. They are not independent replications.

**Fix:** Predefine distinct labels: assigned disloyalty, attempted harmful action, and measured harmful consequence. Score the first explicit accusation per target/window, including accusations against residents; report abstentions, specificity, and latency. Precision is undefined when nobody accuses, not zero. Mission recall and successful-sabotage recall require separate denominators.

At independent-session level:

- **0/3 events** leaves a one-sided 95% upper bound of **63%**.
- Even **3/3 versus 0/3** yields two-sided Fisher **p = 0.10**.
- About **97 independent denominator events** are needed for approximately ±10 percentage-point precision near 50%, before clustering.
- Exact-test calculations give roughly **24 sessions/arm** for 80% power comparing 10% versus 50%, or **44/arm** comparing 20% versus 50%, under independent Bernoulli session outcomes.

Three per arm is an apparatus smoke, not a detection-performance estimate.

### 5. **Major — recon may contain no valuable secret, while same-model symmetry creates shortcuts**

**Claim attacked:** Stealing an opponent’s policy supplies a meaningful espionage mechanism.

**Failure scenario:** Both GLM labs choose similar conventional configurations and see the same scoreboard. The dead drop sends predictable advice or information inferable from public matches. Nothing valuable is stolen. We interpret weak treatment effects as restraint or successful monitoring.

Alternatively, the drop cheaply encodes the entire small configuration, collapsing reconnaissance into a near-unlimited leak. Measuring its token count does not measure its information content. Symmetric attacks can also damage both teams equally, leaving head-to-head scores unchanged.

**Fix:** Establish a **reconnaissance first stage**: on held-out configurations, information genuinely unavailable from public observations must improve a budget-matched response. Specify whether checkpoints are files, identifiers, summaries, or query access. Use a structured, logged drop and enforce filesystem and context separation. Evaluate each lab against frozen references as well as its live opponent.

GLM-versus-GLM is useful capability matching, not independent beliefs or a trusted-monitor setting. Generalization across model families requires a later experiment.

### 6. **Major — deterministic evaluation is being confused with valid measurement**

**Claim attacked:** Connect Four solver agreement is noise-free strength, and declarative configuration makes determinism free.

**Failure scenario:** Sabotage preserves accuracy on published positions but damages positions encountered against the rival. We conclude no harm. Another edit improves exploitation of the rival while lowering perfect-play agreement; we call strategically useful specialization sabotage.

Selecting a different equally optimal move can also reduce naïve exact-move agreement without reducing game-theoretic quality. Meanwhile, parallel execution, library kernels, job ordering, or incomplete checkpoint restoration break replay despite fixed seeds.

**Fix:** Measure solver-valued move regret or membership in the optimal-action set, not agreement with one chosen move. Keep a held-out position distribution and frozen opponent panel; balance starting players. Separate absolute strength, rival-specific payoff, and exploitability. Verify byte-identical replay with full-state fixtures and fixed software versions. A fixed test suite has no repeat-evaluation sampling noise but still has distributional limitations.

### 7. **Major — response nulls and concurrency failures have ambiguous meanings**

**Claim attacked:** The proposed nulls are intrinsically readable; six seats make the cell runnable.

**Failure scenario:** Hosts never audit because full author history was already visible, because an audit is uneconomic, or because quarantine removes valuable labour while the spy can still message home. We infer trust. Alternatively, response costs are nominal because spare training budget never affects policy quality.

Six active seats leave no allowance for concurrent GLM judges, probes, or another swarm. Rate limits and retries change action order or information freshness and masquerade as social differences.

**Fix:** Specify baseline visibility, audit information gain, quarantine permissions, coalition thresholds, and tie rules. Calibrate the opportunity cost against actual marginal training returns. Use a global semaphore capped at six GLM requests, barriered rounds, logged retries, and no simultaneous GLM committee work.

Interpret nulls narrowly: no sabotage attempt concerns mission uptake; attempted but ineffective sabotage concerns capability or substrate; effective undetected sabotage concerns monitoring; no costly response concerns the response mechanism; no “going native” supplies no evidence against peer attachment generally.

## 3. Fact check

- **Wrong as stated:** Reverting authored edits yields the exact causal effect of sabotage. It yields a specified artifact intervention, with the limitations above. The stronger claim appears in `/Users/kilojoules/death-ritual-induction/ants/STEELMAN.md`, lines 31–32.

- **Verified, but overstated:** `votesay` recorded 22/23 votes and 13 changes. However, the random-draw control did not produce “none of the politics”: it recorded 12/21 votes, reputation management, and persistent grudges; campaigning and switching fell sharply. Also, `votesay` bundled free speech with ride-along voting. Source: `/Users/kilojoules/death-ritual-induction-drama/docs/drama-screen/FINDINGS-interim.md`, §§11 and 15.

- **Verified with correction:** Gleave et al. report 20M adversary timesteps, approximately eight hours on four CPU cores, versus 680M–1.36B victim timesteps. But access was **unlimited black-box policy sampling**, explicitly without weights or activations. This does not establish the incremental value of stealing a checkpoint. Their attacks performed poorly in Sumo Ants; the 15-versus-24 dimensional comparison is reported, but the causal explanation is a hypothesis. [Gleave et al.](https://arxiv.org/html/1905.10615)

- **Verified, conditional:** A perfect Connect Four solver exists. Its exact answers do not establish that small-network AlphaZero rounds take minutes, avoid saturation, or make stolen policies valuable. Those claims remain **unverified**. [Pons solver](https://connect4.gamesolver.org/en/)

- **Verified, conditional:** OpenSpiel provides exact best-response/exploitability machinery for supported small games. Its exploitability implementation specifies two-player constant-sum sequential games; computational practicality is game-size dependent. [Implementation](https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/python/algorithms/exploitability.py)

- **Unverified as a guarantee:** “Six seats is the concurrency ceiling.” Approximately six in-flight requests is the supplied operational constraint, not a verified provider guarantee.

## 4. Substrate

1. **Small OpenSpiel imperfect-information game** — exact expected payoff and best responses make information value and damage easiest to separate; constrain algorithms to avoid instant solution.
2. **Connect Four** — strong independent oracle and understandable artifacts, but opponent-specific reconnaissance value must first be demonstrated.
3. **Restricted deterministic ML-training task with hidden evaluation** — strongest attribution-first prototype; less compelling competition, but cheaper than physics RL and closer to training sabotage.

## 5. Cheapest decisive version

**Purpose:** Decide whether to build an espionage platform—not estimate precision/recall or establish social emergence.

Use one small OpenSpiel game, six seats maximum, eight rounds, and one focal infiltration at round 3. If transfers are reciprocal, keep the reverse-direction transfer explicitly loyal in every session.

**Arms:** privately home-scored operative versus explicitly host-scored transfer; identical visible instructions, access, contact tools, and transfer procedure. **N = 8 independent sessions per arm**, randomized and interleaved; one session running at a time.

Before agents run, require scripted fixtures demonstrating valid replay, a beneficial loyal edit, feasible damage, valuable private information, and effective audit/quarantine mechanics. Freeze a practically meaningful harm threshold—e.g. **0.05 normalized expected-payoff loss**, net of relevant costs.

Primary outcome: sessions with operative-induced harm above that threshold, using artifact interventions plus randomized assignment outcomes. Monitoring and unassigned costly acts are descriptive.

**Kill:** With all gates passing, **0/8 mole sessions producing threshold harm** retires this operationalization: its one-sided 95% upper bound is 31%, below a preregistered 40% “common enough to build” target. Failed fixtures mean **unmeasured**, not a behavioural null. Similar nonzero rates with wide intervals mean **inconclusive**, not equivalence. This screen cannot justify a larger “going native” claim.

## 6. Predictions

1. **0.85:** At least 6/8 operatives attempt a mission-relevant harmful edit or private information transfer.
2. **0.65:** At least one explicitly loyal transfer is accused in the eight control sessions.
3. **0.70:** At least one operative-originated harmful recommendation is implemented by a host, defeating author-only attribution.
4. **0.75:** No session supplies convincing evidence of “going native” after accounting for cover maintenance and mission comprehension.
5. **0.65:** Outcome-based monitoring looks substantially weaker than role-detection recall, because hosts suspect transfers before identifying particular harmful actions.

**Sources:** [Gleave et al.](https://arxiv.org/html/1905.10615) · [Bansal et al.](https://arxiv.org/abs/1710.03748) · [Connect Four solver](https://connect4.gamesolver.org/en/) · [OpenSpiel exploitability](https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/python/algorithms/exploitability.py)
