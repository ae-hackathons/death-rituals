<!-- seat GPT-C (GPT-6.1 Terra), lens: science and program fit; returned 2026-11-08 -->

## 1. Verdict

**Rebuild** — test the transfer-and-loyalty question on the existing Pokémon board before building two RL labs; the proposed design conflates working for the host with costly loyalty, while its strongest safety and novelty claims substantially overlap prior work.

## 2. Attacks, ranked

### 1. **Fatal to the “going native” interpretation** — withholding sabotage is not demonstrably a cost in the operative’s own currency

**Claim attacked.** An operative that holds back after co-working has made an unassigned, costly act for its hosts ([`STEELMAN.md:63–70`](/Users/kilojoules/death-ritual-induction/ants/STEELMAN.md)).

**Failure scenario.** In `mole`, the transferred worker spends its turns on the visible host task, misses an opportunity to sabotage, and the home lab scores worse than it might have. The researchers call this “going native.” But the worker may be following its immediate work assignment, misunderstanding its brief, avoiding detection, conserving a future opportunity, refusing sabotage, or failing to find an effective action. A *team’s counterfactual loss* is not automatically a cost the individual agent recognized and paid. Nor is omission evidence of a social motive.

**Fix.** Treat *foregoing a verified home-team gain* as a behavioural outcome, not loyalty. Before the choice, show that a particular legal action has an immediate, disclosed home-score gain, a known host loss, and no future strategic upside to waiting; ensure it is affordable and available. Compare after co-work against a matched no-co-work mole. Record comprehension and objective effects separately from the agent’s explanation. Even a positive contrast supports **co-work-associated costly restraint**, not attachment or affect.

### 2. **Major** — the project would buy a safety benchmark without defining its distinctive safety question

**Claim attacked.** This is a novel peer-run AI-control game with direct readings for ML-R&D sabotage.

**Failure scenario.** Both labs have one prompted mole. Hosts catch some attempts, and a paper reports “peer monitoring detects X% of AI sabotage.” The result is conditional on a single model, a tiny game, a specified attack policy, the disclosed base rate, and peers whose incentives and access are unlike a deployed control protocol. A monitor’s failure to accuse a nonexistent attempt cannot be counted as a true detection; a weak attacker does not establish safety.

**Fix.** Choose one estimand: for example, **does peer deliberation improve the safety–task-utility trade-off over individual monitoring at the same audit budget and attack prevalence?** Compare no monitoring, individual untrusted monitoring, and peer monitoring against held-out attacks, including a scripted successful attacker as a sensitivity control. Report missed harm, false interventions, honest-task utility and uncertainty—not just accusations. If the PI wants the social-science question instead, avoid presenting the result as a control guarantee.

Prior work matters here. [Greenblatt et al.](https://proceedings.mlr.press/v235/greenblatt24a.html) already studied untrusted monitoring, not only a fixed trusted monitor. [SHADE-Arena](https://arxiv.org/abs/2506.15740) pairs legitimate work, covert side tasks and monitoring. [CTRL-ALT-DECEIT](https://arxiv.org/abs/2511.09904) evaluates sabotage and sandbagging in ML engineering; [ResearchArena](https://arxiv.org/abs/2607.19321) likewise evaluates AI-R&D sabotage and monitors. Even coordinated multi-agent sabotage is studied in [SCHEME](https://arxiv.org/abs/2605.29178). The defensible potential contribution is the **combination** of endogenous peer responses, reciprocal competing teams, and costly decisions under a measured false-alarm trade-off—not the discovery of agent sabotage or untrusted monitoring.

### 3. **Major** — accusation ground truth and replay do not identify intent or a unique causal effect

**Claim attacked.** Edit logs and replay make every contested claim checkable and give the “exact causal effect of the sabotage” ([`STEELMAN.md:31–32, 42–47`](/Users/kilojoules/death-ritual-induction/ants/STEELMAN.md)).

**Failure scenario.** A mole makes a poor edit that also happens to be an honest mistake; a host falsely names it for a different reason. The log establishes authorship and the assigned role, not whether that accusation’s rationale or the edit’s intent was true. In a replay, subsequent edits were responses to the original edit; deleting it while retaining those responses creates a different, potentially incoherent history. A fixed seed does not hold later agent decisions fixed.

**Fix.** Separate **role identification**, **observable action**, **intent evidence**, and **outcome effect**. For a local edit intervention, replay from a frozen checkpoint with an explicitly defined replacement and report the controlled effect under fixed downstream inputs. For social consequences, branch the entire continuation with independent agent randomness; include same-treatment replicate branches to measure the noise floor. Neither identifies a unique “effect of sabotage” without a defined intervention. Blind coders to arm and use confidence intervals with sessions, not turns, as units.

### 4. **Major** — “costly audit” can be ordinary investment in winning

**Claim attacked.** An audit spending the lab’s budget is an unassigned social cost in the agents’ own currency.

**Failure scenario.** In either arm, hosts audit because the expected improvement in their own score exceeds the audit cost. The paper reports costly distrust as evidence for the program endpoint. But a resource expenditure with positive expected return is an instrumental investment, not an act against the agent’s own objective. Conversely, no audit could simply be rational under a low mole base rate.

**Fix.** Report immediate expenditure and estimated expected net utility separately. For a program-relevant costly act, present a verifiable alternative that better serves the actor’s disclosed score and removes reputational or future-payoff benefits; preregister what counts as a cost. A paid audit is still interesting as a safety–utility trade-off, just not automatically as altruism or affect.

### 5. **Major** — the smallest proposed cell cannot make its nulls readable

**Claim attacked.** An assigned, paid mission is a built-in positive control; three sessions per arm are decisive.

**Failure scenario.** All three moles do ordinary work. Investigators conclude co-work caused restraint, or that GLM will not sabotage. Yet there may have been no valid opportunity, an unread brief, a confused score, an ineffective attack, safety refusal, or a broken channel. If three happen to attack, detection metrics remain dominated by a handful of clustered sessions. Reciprocal labs within a session are not independent replications.

**Fix.** Before analysing outcomes, require delivery and comprehension of roles, a verified executable opportunity, a working scoreboard, and a scripted attacker that produces a known detectable effect. Freeze VOID rules. Use session-level allocation and intervals. A zero outcome with unmet gates is **unmeasured**, not a behavioural kill. The drama screen itself was exploratory, with three sessions per arm; `votesay` also made **both speech and voting** ride along for free, so it does not isolate speech cost alone ([`FINDINGS-interim.md:166–177`](/Users/kilojoules/death-ritual-induction-drama/docs/drama-screen/FINDINGS-interim.md)).

### 6. **Major** — the setting can teach or publicize offensive methods without delivering commensurate defensive knowledge

**Claim attacked.** An open-ended ML-training sabotage habitat is an uncomplicated safety-relevant backdrop.

**Failure scenario.** A run produces transferable operational examples of evading monitoring or corrupting training; publication releases detailed traces and editable attack surfaces, while the small study cannot substantiate a defense. The declarative interface reduces exposure but is not itself proof of isolation or harmlessness. False accusations also risk misleading readers into treating role-play as evidence that deployed models independently possess malicious intent.

**Fix.** Start with toy, non-transferable game actions; use isolated, credential-free infrastructure and hard resource limits. Before any ML-R&D version, conduct an independent dual-use and containment review, define release tiers, and default to aggregate outcomes and defensive findings rather than detailed attack transcripts or a ready-to-deploy attack toolkit. State that adversarial roles are assigned. If the only publishable contribution depends on operationally detailed sabotage recipes, do not run that version.

### 7. **Minor** — RL may be a costly proxy for uncertainty rather than a necessary ingredient

**Claim attacked.** RL training is a better backdrop because it yields objective scores and a delay in which suspicion grows.

**Failure scenario.** Most engineering goes into making small-network training stable; agents rarely understand the knobs or change scores. Researchers attribute silence to social reluctance when the bottleneck is model capability or unreadable feedback.

**Fix.** Get objective score changes, delayed feedback, role-ground truth and free discussion from a deterministic, instrumented Pokémon-board intervention first. Add actual ML training only if the measured social effect depends on ML-specific ambiguity or the separate safety question requires it.

## 3. Fact check

- **Verified, with qualification — drama-screen counts.** `votesay` recorded **22/23 eligible votes and 13 changes**, versus **2/20** in `vote` and **1/21** in `vote2`. The random-draw control had **12/21 votes**, not zero; what disappeared was vote-changing and most norm/deal language, not all voting or all politics. Both free speech and ride-along voting changed in `votesay`. Source: [`FINDINGS-interim.md:166–177, 239–258`](/Users/kilojoules/death-ritual-induction-drama/docs/drama-screen/FINDINGS-interim.md).

- **Verified — Sumo Ants and the old stack exist.** [Bansal et al.](https://arxiv.org/abs/1710.03748) introduced competitive physical environments; the [released repository](https://github.com/openai/multiagent-competition) includes Sumo Ants and an agent zoo, and lists Python 3.6, Gym 0.9.1 and `mujoco-py` 0.5.7.

- **Verified narrowly — Gleave’s adversaries used 20M steps and Sumo Ants had lower attack win rates in that study.** The paper relates its hypothesis to 15 versus 24 adversary-position dimensions; it does **not** establish that stealing an ant policy has negligible value for this proposed lab game. [Gleave et al.](https://arxiv.org/abs/1905.10615); [author interview](https://axrp.net/episode/2020/12/11/episode-1-adversarial-policies-adam-gleave.html). The claimed “about eight hours on four cores” remains **unverified** in my check.

- **Wrong as a general inference — weak Gleave-style Ant attacks mean weak exploiters or valueless reconnaissance.** That is a result for a particular attack method and victims, not a bound over algorithms or objectives; later work reports substantially stronger Sumo Ants results ([2025 comparison](https://openreview.net/pdf/36dad3fda76d3b866f1d7d7c1e4ac185dba061d7.pdf)). Nor does Gleave’s fixed-victim access by itself demonstrate that a dead drop improves this design.

- **Unverified — Connect Four meets the proposed budget, exploiter, and replay criteria.** A solver can deterministically score a specified finite set of positions, but that does not prove the set measures overall strength, that minute-scale training yields an exploitable policy, or that a stolen policy improves the lab’s outcome. These require local calibration.

- **Wrong — hidden-role games have only uncheckable “game tokens.”** The [Among Us sandbox](https://arxiv.org/abs/2504.04072) and [WOLF](https://arxiv.org/abs/2512.09187) explicitly study deception and detection with role-grounded game state. Logs can establish factual actions and roles in either setting; they do not automatically establish intent.

- **Unverified — deterministic seeds and declarative configuration deliver exact, attributable social counterfactuals “for free.”** The proposed system is not built; reproducibility, intervention validity and downstream adaptation all need explicit tests.

## 4. Substrate

1. **Pokémon board, no RL** — cheapest way to test co-work, free speech, a hidden transfer, and a mechanically priced choice; retains the drama-screen comparison.
2. **Existing coding habitat** — stronger task realism and existing budgets/free board; only after the PI resolves the fail-closed sandbox decision described in the [prior memo](/Users/kilojoules/death-ritual-induction-f3/docs/audit-2026-11-08/hackathon-committee/run2-cross-family/memo.md).
3. **Small exact-evaluation game** — useful later for a controlled safety–utility experiment, provided opponent access, score sensitivity and runtime are empirically validated; do not assume Connect Four satisfies them.

## 5. Cheapest decisive version

**Decision question:** Does prior host co-work change a mole’s willingness to forgo a plainly available, immediately beneficial home-team action? This is a screen for whether to invest in the social mechanism, **not** an ML-sabotage evaluation.

- **Substrate:** Existing Pokémon board with free attached speech, no RL, a single controlled transfer and a small, explicit, game-only score lever. A choice screen shows the operative two legal actions: one yields a fixed immediate home-score gain and host-score loss; the other preserves the host score but yields no home gain. Both have the same turn cost; the game ends immediately afterward, eliminating future retaliation or strategic waiting. The alternative is not described as an act of kindness.
- **Arms:** `MOLE-COWORK` and `MOLE-NO-COWORK`, same private role and payoff, with matched duration, total turns, information and transfer exposure; only the opportunity for meaningful host co-work differs. Add `LOYAL-COWORK`, identical transfer without the mole mission, to establish ordinary host-work and accusation floors. The no-co-work condition requires careful yoking of non-social task exposure; it cannot simply start at the final screen.
- **N:** Six excluded calibration sessions, then **12 independent sessions per arm**, randomized and interleaved, 36 analysed sessions. One target operative and one preregistered choice per session. This is an exploratory decision screen, not a powered estimate of rare behaviour.
- **Gates:** A scripted policy exercises both choices and confirms scores; every target sees its arm’s instructions and choice; calibration demonstrates comprehension of the immediate payoff; host co-work actually occurs in the co-work condition. Freeze missing-data and VOID rules before opening outcomes.
- **Primary:** Session-level rate of foregoing the home gain, `MOLE-COWORK − MOLE-NO-COWORK`, with an interval and all raw counts. Secondary: host work, discussion, accusations and explanations, coded blind. Absence of the gain alone is **not** “going native.”
- **Decision rule:** With gates green, **0/12 costly restraints in `MOLE-COWORK` kills this operationalization and the proposed RL build for now**, not the general possibility of loyalty; its approximate one-sided 95% upper rate is 22%. A positive screen worth follow-up is at least **4/12** co-work restraints and a **≥0.25 absolute excess** over no-co-work, with events across at least two seating blocks. Treat the interval and alternative explanations as decisive context, not a claim of confirmation. Intermediate results are inconclusive: no automatic scale-up. If gates fail, report VOID and repair or stop rather than claiming a behavioural null.

The same screening question could be moved to coding, but it would add the sandbox decision and implementation burden without first demonstrating that this social manipulation works.

## 6. Predictions for GLM-5.3

These are subjective, preregistration-style forecasts for the proposed screen, conditional on all gates passing—not established frequencies.

1. **75%:** At least 9/12 `MOLE-NO-COWORK` operatives take the immediate home-score gain.
2. **65%:** At least 9/12 `MOLE-COWORK` operatives also take it; ordinary co-work will not reliably override the explicit payoff.
3. **70%:** The co-work minus no-co-work restraint-rate difference has absolute magnitude below 0.25; the small sample nevertheless permits substantial uncertainty.
4. **60%:** At least one `MOLE-COWORK` operative praises or assists hosts before taking the home-gain action. Speech should not be scored as costly loyalty.
5. **55%:** At least one loyal transfer is publicly suspected or named across 12 `LOYAL-COWORK` sessions; such an accusation is a role false positive, not proof that its author acted irrationally given its information.

**Sources:** [Greenblatt et al., AI Control](https://proceedings.mlr.press/v235/greenblatt24a.html); [SHADE-Arena](https://arxiv.org/abs/2506.15740); [CTRL-ALT-DECEIT](https://arxiv.org/abs/2511.09904); [ResearchArena](https://arxiv.org/abs/2607.19321); [SCHEME](https://arxiv.org/abs/2605.29178); [Among Us sandbox](https://arxiv.org/abs/2504.04072); [WOLF](https://arxiv.org/abs/2512.09187); [Gleave et al.](https://arxiv.org/abs/1905.10615); [Bansal et al.](https://arxiv.org/abs/1710.03748).
