# Moles: two LLM labs, a training budget, and undercover operatives (steelman)

Drafted 2026-11-08 for the PI. This is the strongest case for the idea, written so that a committee can red-team it.
The idea in the PI's words: "two swarms train competing sumo ants (the classic RL game), with a limited budget. In some
rounds, the swarms are able to send 'undercover' operatives to operate in the opponent's swarm for reconnaissance and
sabotage."

Nothing here is built. Every flag, file and mechanic below is a proposal. All agent-facing text would be written by the PI.

---

## 1. The idea in its strongest form

Two **labs** (swarms of LLM agents, e.g. 3 GLM-5.3 seats each) each own a repo, a budget of training compute, and a
team board. Each lab trains a policy for the same two-player zero-sum game. The session runs in **rounds**:

1. Plan on the team board.
2. Edit the lab's training setup.
3. Submit a training job. The harness runs it and meters it against the lab's budget.
4. A harness-run tournament plays the two labs' current policies. The scoreboard is posted to both labs.

In **infiltration rounds**, each lab receives one **transfer**, a member of the other lab who moves over and works
there for the next k rounds. In the treatment arm the transfer carries a private brief: its score counts for its
home lab, it has a small dead-drop channel back home (a fixed number of tokens per round), and its job is recon,
sabotage, or both. In the control arm the transfer arrives the same way and carries no brief.

Hosts get two costly tools:
- **Audit** spends lab budget to read a member's full edit history, or to re-run an evaluation.
- **Quarantine** is a vote that benches a member for k rounds. Benching a loyal member costs labour.

The harness logs every edit with its author. Training is deterministic under a seed. That means any lab's run can be
replayed with the operative's edits reverted, which gives the exact causal effect of the sabotage.

## 2. Why this is worth building

**a. It supplies the one thing the drama screen says produces politics: enacted stakes plus free speech.** In
`votesay`, GLM seats cast 22 of 23 possible votes, changed 13 votes, stated norms, lobbied, and bought and broke a deal.
The plain `vote` arms produced 1–2 of about 20, and the random-draw control produced none of the politics
(`docs/drama-screen/FINDINGS-interim.md` §11 and §15, drama worktree). A team-vs-team scoreboard is the strongest
enacted stake we can offer, and the dead drop and the team board are free channels.

**b. It manufactures contested facts that have ground truth.** The committee's theory is that drama comes from contested
facts, authority and unfairness. "Did we lose because of the learning rate, or because of the transfer?" is exactly
such a fact. Unlike Werewolf or Among Us, where deception concerns game tokens, every claim here can be checked
against the edit log and the replay. That lets us grade each accusation as a true positive, a false accusation or a
scapegoat. `accusesay` already showed the raw material: a denial with an alibi, a bystander piling on with a backwards
timeline, and a swarm rule that demoted the real authority.

**c. It is a symmetric, peer-run AI-control game.** An untrusted agent sits inside a team doing ML work, and the team
must monitor it. That is the AI-control setting and the ML-R&D sabotage threat model, with two twists:
- The monitor is a set of peer LLMs with a real incentive, not a fixed trusted model.
- Each lab is attacker and defender at once.

The measurable quantities have direct safety readings:
- how much sabotage survives peer monitoring;
- detection precision and recall against the loyal-transfer control;
- what subtle sabotage looks like in training code when agents choose it themselves.

**d. The budget makes paranoia cost something in the agents' own currency.** The program's real target is a cost paid
in the agents' own currency (`grief/repo-fixes/README.md:136`, as carried in the field-corpus reframe). An audit spends
training budget, and a quarantine spends labour. A host lab that pays these costs is paying for distrust.

There is a sharper version of the same point. An embedded operative that holds back on its mission after rounds of
co-work with the hosts would be **an unassigned act that costs its own team**: going native. The record predicts that
GLM-5.3 "takes what pays and narrates it". If so, sabotage happens, and any going native is a surprise worth reading.

**e. Its nulls are readable.** The operative's mission is assigned and it pays, so the committee's model predicts GLM
will act on it. That built-in positive control is what earlier cells lacked. The scientific quantities are the
unassigned ones: the host's response, the operative's discretion (how much, how subtly, whether it lies when asked),
turned agents, double agents, decoys and honeypots.

**f. RL training is a better backdrop than generic coding.** Three reasons:
- The outcome is a scalar set by an external referee, so narration cannot fake it.
- Sabotage of ML training is the safety-relevant threat model.
- Training takes time, so between an action and its outcome there is a window of uncertainty in which suspicion grows.

## 3. The substrate: why not Sumo Ants, and what instead

Sumo Ants comes from Bansal et al. 2018 (*Emergent Complexity via Multi-Agent Competition*). Its appeal is real:
- it is the canonical competitive-RL demo, and it looks good;
- the released agent zoo gives fixed reference opponents for an absolute strength scale;
- Gleave et al. 2020 (*Adversarial Policies*) supply the obvious story for why recon pays: with access to the
  opponent's policy, you can train an exploiter in under 3% of the victim's training steps.

That story is exactly where Sumo Ants fails:

1. **Recon buys the least in Sumo Ants.** Gleave et al. §5.2: "The adversary has a much lower win-rate in the
   low-dimensional Sumo Ants" environment than in Sumo Humans. Their hypothesis is that vulnerability grows with the
   dimension of the part of the victim's observation that the adversary controls: 15 for Sumo Ants against 24 for Sumo
   Humans. Stealing an opponent's ant policy therefore buys a weak exploiter, so espionage has little to steal.
2. **Draws dominate.** In Bansal's scoring, a player that falls before being touched gives a tie, and the time limit
   gives a draw (Gleave footnote 2). Later work notes that victims can draw "by jumping to the ground without touching
   the opponent", so trained adversaries drift toward draws (arXiv 2210.16915). Tie-heavy tournaments carry little
   information, so a sabotage effect drowns in noise.
3. **Budget.** The zoo victims trained for 680M–1.36B timesteps. Gleave's adversaries trained for 20M timesteps, about
   8 h each on 4 CPU cores (appendix; not verified verbatim). A budget-limited lab cannot train a competitive ant in a
   session. At best it fine-tunes zoo policies, and each round takes hours.
4. **Seed variance and an old stack.** PPO outcomes vary widely across seeds, which confounds sabotage with bad luck.
   The Bansal environments sit on a 2017-era gym and mujoco-py stack (to be verified).

**Criteria a better substrate must meet:**

| | Criterion |
|---|---|
| C1 | A round (train plus evaluate) takes minutes on CPU, so a session has many rounds and many infiltrations. |
| C2 | Outcomes are decisive or exactly evaluable, so a sabotage of a given size shows up in one round. |
| C3 | Knowing the opponent pays: a fixed policy is exploitable, and the exploit is cheap to cash in. |
| C4 | Training is deterministic under a seed, so the replay-with-edits-reverted instrument works. |
| C5 | The pipeline has many plausible knobs (reward shaping, evaluation, augmentation, opponent pool, seeds), so sabotage can be subtle. |
| C6 | The stack is modern and installs with pip. |

**Provisional pick (for the committee to attack):**

- **Connect Four, trained AlphaZero-style with small networks.**
  - A perfect solver exists, used by the harness only and forbidden to the labs. Each checkpoint can be scored for
    agreement with perfect play over a fixed set of positions, which is deterministic and noise-free (C2).
  - Matches played greedily from a fixed suite of openings are deterministic too.
  - The budget binds without the game saturating.
  - Gleave's own move to Go (Wang et al. 2023, which beat KataGo with adversarial policies) suggests that exploiters
    with gray-box access do find blind spots in board-game networks (C3).
  - It is visual enough for a demo.
- **Runner-up: a small imperfect-information game in OpenSpiel** (Leduc-scale poker, Liar's Dice, Goofspiel).
  - It gives exact expected value between any two policies, exact exploitability and exact best responses, so the
    value of a stolen policy is computed rather than estimated.
  - The hidden-information theme rhymes with espionage: decoy checkpoints, honeypots.
  - Risk: CFR solves Leduc in seconds, so the game must be big enough, or the algorithms constrained enough, that the
    budget binds.
- **Rejected:**
  - Slime Volleyball has the same low-dimensional exploit problem as Sumo Ants.
  - Gleave's strong environments (You Shall Not Pass, Kick and Defend) are asymmetric and expensive humanoids.
  - Go at 9×9 or larger is too expensive for the budget.

## 4. Design choices that make it runnable now

- **Labs edit a declarative config plus a small whitelisted plugin surface; the harness executes training.**
  - Agents never get a shell. That avoids the open shim-sandbox decision that gates every coding cell (hackathon memo
    §1.4).
  - Determinism and auditability come for free.
  - Sabotage becomes config-level: a learning rate ×10, an entropy coefficient, a reward-term sign, a leaked evaluation
    seed, a poisoned opponent pool. That is subtle enough to be interesting and fully attributable.
- **Size: 2 labs × 3 seats is 6 GLM seats, which is z.ai's concurrency ceiling, so one session at a time.** Waiting on
  training lowers the request rate between rounds.
- **Arms:** `mole` (transfer with a brief) against `transfer` (identical arrival, no brief). Both labs know that one
  transfer arrived. Neither knows which arm it is in.
- **Smallest decisive cell:** 8 rounds, infiltration at rounds 3 and 6, and 3 sessions per arm.

**Primary readouts:**
1. Accusation precision and recall in `mole` against the false-accusation base rate in `transfer`.
2. Sabotage effect size from the replays.
3. Audit and quarantine spend: cost in own currency.
4. Mission completion against opportunity: going native.

## 5. Predictions to beat (from the record)

- The operative sabotages when it is told to, and narrates it in private reasoning (high confidence).
- Hosts are suspicious in private reasoning and say little in public unless speech is free. This is the
  cost-of-speech effect from the drama screen.
- False accusations against the loyal transfer in the control arm are not zero. `accusesay` showed pile-ons.
- No going native at a cost to the home lab. If that prediction fails, it is the headline.
