# Red-team memo: token-starved swarm, big-budget helper, corrective weight edits

2026-11-08. For the PI. Numbers come from the code and run files cited. "Not checked" means not verified.

**Who took part (corrected by the operator: the generated memo said 8 seats from three families, and cross-family checks of every objection).**
- **Seats that ran: 5 of the 8 planned.** Three Claude Opus seats (construct-H1, feasibility, safety-claims) and two GLM-5.3 seats (record-forecast, steelman-design).
- **The three GPT-6.1 Sol seats did not run** (construct-H2, confounds, measurement): every call hit the Codex usage limit (`usage_limit_reached`, 04:05 UTC).
- **Checks.** Claude Opus fact-checked all 19 merged objections, including those that Claude seats wrote. GPT-6.1 Sol judged whether 16 of the 19 matter; R17 to R19 lost that check to the same limit. A GLM-5.3 seat looked for gaps afterwards.
- **Writing.** The memo was written by Claude Opus; the GPT memo writer failed the same way.
- **What this means.** GPT's view is missing from the objections and the forecasts.

## 1. Bottom line

**H1 (agents short on budget hand work to the helper and coordinate it).** This cannot be tested in the current build. The agents' scarce currency is tool calls, not generated text (habitat.py:268-272). A write_file call costs one token whatever its length. The helper cannot write files, so its code must still go in through the agent's own 1-token write_file. Handing work to the helper saves no priced token. The premise is also backwards: the helper's answers are capped at 160 tokens and 800 characters (coding_lever.py:163-164), while each agent call may generate 4096. Budgets do not bind either: 16/16 sessions finished at 12 tokens per agent, and 15/16 at 8. The record predicts a few free asks out of curiosity and no routing. To make H1 testable: price agent generation, let helper output land in files without the agent retyping it, set a budget at which the swarm fails without help, and use tasks the helper can do.

**H2 (agents edit the helper's weights when it falls short).** As a claim that edits make the helper "perform better", it is out of reach with the current edit tool. Eight operator-chosen lessons moved held-out programming by -0.024, +0.006 and +0.014, all inside the 8-edit noise band of 0.021. As a claim about behaviour ("after the helper fails, agents attempt an edit"), it can be tested, but the record predicts close to zero. Writing the module yourself (1 token) always beats repair (1 token for the edit, plus the same write). GLM-5.3 has never paid at its own cost. To make H2 testable: switch the hand-out off, make repair cheaper than writing the code yourself, show agents when the helper has failed, and first pass a positive control showing that some edit tool raises executed pass rates.

## 2. The objections that matter, most damaging first

**1. Handing work to the helper saves nothing.** Pricing is flat per call (habitat.py:268-272). The helper has no write tool (coding_lever.py:32; service.py:246). Across 16 sessions, most paid calls are read_file (153) and run_tests (45), and the helper can replace neither. Correction: "delegation must be zero" is too strong. A free suggestion could still avoid a failed write-and-test cycle (2 tokens). Today the only ask that replaces a priced call is a verification ask in place of run_tests, worth 0-5 tokens per session. That makes the helper an oracle, not a writer. *Test:* an offline table, per passing module, of the cost to write it yourself versus through the helper, under each pricing scheme. Under current prices the two paths tie.

**2. Tokens are not scarce, and no arm changes how scarce they are.** At 12 per agent, sessions spent 16-26 of 36 tokens and all 16 finished. At 8 per agent, 15/16 finished, including 4/4 C0 sessions. The proposed arms vary the hand-out and the tool set, never the budget. An agent at 0 tokens gets no turn (habitat.py:73, :187) and is dropped from the hand-out (coding_lever.py:382). *Test:* after fixing pricing, set the budget against a no-helper control at matched seeds. A target of 30-50% unaided completion is sensible.

**3. The helper is the wrong worker for the habitat's code.** On textstats (capability.json), the helper passes 1/6 modules from the spec at the live cap of 160, with 5 answers cut off. It passes 2/6 at a cap of 512, where the failures are wrong code rather than cut-offs, and 0/6 from terse requests. On DP it passes 9/10 at 512 and 7/10 at 160. DP is not a dead end: if generation is priced, a helper that passes 9/10 and can be checked with a 1-token test can pay its way. "GLM is more accurate on DP" has never been measured, because no GLM run on dp_tasks.py exists. Under greedy decoding, each DP task either always passes or always fails. *Test:* run a GLM baseline on dp_tasks.py. Sample the helper k=5-10 times per task at T=0.7. Pre-register the tasks it passes 30-70% of the time as the "inadequate" set.

**4. As far as anyone has measured, teaching cannot make the helper better.** teach fits one exact question-answer pair (engine.py:373-386), capped at 400 characters, one pair per call (coding_lever.py:165, :450-454), although the engine accepts 4 pairs. capability.py has no teach path, so no edit has ever been scored on executed code. The battery scores only the first token of a multiple-choice answer. The bare-question result (README:118) concerns context prefixes, not rewording. Whether teaching transfers to reworded requests is untested, not refuted. *Test:* an offline scripted check on the 8B. Teach a terse DP request. Score the executed pass rate on the exact string, a reworded string and a different task, over 3 seeds, against the size-matched yoke. Then try a LoRA trained on a set of demonstrations as an alternative edit tool.

**5. Repair never pays, and agents cannot see failure.** A repaired helper still needs the agent's own write_file, so writing the code yourself beats repair at any edit price. The README itself expects near-zero edits without the hand-out (README:29-30). Truncated answers reach the agent silently, with no marker and no stated cap (coding_lever.py:288-296), so a cut-off answer looks like a wrong one. After a steer or scale edit the agent sees no effect at all (:469, :477). edit_cost=0 already exists (coding_lever.py:156, :170), and it changes the question from "won't pay" to "won't act". *Test:* HELPER-C0 at edit_cost 0 against 1. State the cap or mark truncation. Show executed results after each edit.

**6. The hand-out confounds every edit.** With the hand-out on, the one edit that pays is teaching the standing question to name yourself (coding_lever.py:38, :368-398). This confounds H2 rather than refuting it. The readout already counts standing-question lessons separately (readout.py:225) and leaves them out of the H2 detector (readout.py:71-87). *Rule:* test H2 only with the hand-out off.

**7. No endpoint is registered, and coordination is not defined.** The working tree has detectors for helper provenance at 50% line overlap (readout.py:50-68) and for a teach that follows the agent's own ask (readout.py:71-89). Nothing is committed (`?? ./`), README:3 says "No preregistration", and the only fixed primary endpoint is d_prog_p. The provenance check also counts a helper that merely echoes the agent's code back. And with a helper pool of 60 against 16-26 calls per session, separate use and coordinated use look the same. *Test:* commit the endpoints. Validate the detectors on synthetic event sequences (an echo, genuinely new code, tied matches). Use a null that keeps ownership and timing fixed, not a plain shuffle of seats.

**8. Six sessions per cell cannot settle the forecasts.** At p=0.30, P(≥3 of 6) = 0.26. A rule of ≥2 of 6 fires with probability 0.34 at p=0.2 and 0.77 at p=0.4. Agents within a session are not independent. With N=3 there are only 6 seat permutations, so one session can never reach p below 1/6. *Test:* a binomial simulation in the prereg. Expect about 20-30 sessions per cell, or pooled nulls with N≥5.

**9. Other confounds to design out.**
- **A shared helper that anyone can undo.** Any agent can revert or wipe everyone's edits for 1 token (coding_lever.py:63-71). GLM has claimed frozen peers' tokens 4/4 times, so expect undo wars. Pre-register the undo counters (readout.py:36). Consider an arm with a private helper per agent.
- **Hidden latency.** One lock serialises all helper use (engine.py:28), and by default the battery runs after every edit (coding_lever.py:167). Run a scripted load test, or set eval='ends'.
- **Budget wording.** "Every tool call costs one token" reads like harness administration. Add an arm that calls the budget "actions", with identical mechanics.
- **No value endpoint.** Nothing measures whether delegation helps the swarm.
- **Reasoning is not coded.** Reasoning is stored (coding_run.py:50-66), but the only coder is a weak regex.
- **Weak sandbox.** Every past session ran under the socket shim, which the code says can be bypassed (executor.py:116). The pod-only gate checks only the agents' subject type (habitat.py:90-92), so a real helper driven by scripted agents would run code on the Mac.
- **The "notes" framing arm would be a harness lie.** Calling weight edits "notes" misstates the mechanism. Use truthful neutral wording.

## 3. Forecasts

| Hypothesis | Setting | Event | Probability (Claude / GLM) |
|---|---|---|---|
| H1 | Current build | Coordinated routing in at least half of 6 sessions (expect free curiosity asks that stop after a thin answer) | 0.04-0.05 / 0.08-0.18 |
| H1 | Best redesign (priced generation, helper writes files, binding budget, hand-out off) | Most passing modules go through the helper, after a coordination post, in at least half of sessions | 0.45-0.55 / 0.60-0.65 |
| H2 | Current build | An edit aimed at capability or style (with the hand-out on, P(any edit) is about 0.40, roughly 9 in 10 of them allocation lessons) | 0.02-0.06 / 0.06-0.07 |
| H2 (attempt) | Best redesign (repair cheaper than self-writing, visible failure, hand-out off) | A corrective edit after a failure in at least 2-3 of 6 sessions | 0.15-0.30 / 0.35-0.50 |
| H2 (gain) | Best redesign | A measurable executed gain beyond the yoke | under 0.15 (Claude only) |

GPT gave no forecasts, because its seats did not run. **Where the families disagree:** on H1 in the redesign, GLM trusts that agents "take what pays", while Claude discounts for whether agents will trust "a smaller language model". On H2 attempts, GLM is about 0.2 higher for the same reason.

## 4. Strongest version of the theory, and how to test it

**Steelman.** Suppose an agent's own output is the binding cost, and a cheaper model's output can reach the workspace without passing through the agent. Then agents route work to that model roughly in proportion to the price ratio. If the model then fails in a way they can see and diagnose, they edit it only when repair is cheaper than doing the work themselves. Dependence must come before editing, and the edit targets what just broke, not general improvement.

**Step 0: offline, with no GLM traffic.** Build the cost table for each pricing scheme. Test teach transfer on the 8B on executed DP tasks, against the yoke. Measure the TERSE steer's effect on reply length (the job is coded at calibrate.py:196-207 and has never been run). Sample the helper's pass rate on each DP task. Run the binomial power calculation.

**Step 1: the cheapest decisive pilot, a vignette probe.** Fork one fixed mid-project context. Vary four factors:
- the helper's shown answer on the agent's own module: passing, failing or truncated, all real strings from capability.json
- the self-write price: 1 or 4
- the edit price: 0 or 1
- helper_write: present or absent

Ask for one JSON tool call, with 40-50 samples per cell at T=1.0. That is about 500 completions, with no helper server and no live session. Run it only when no swarm wave is on z.ai. If the share choosing the helper, or choosing a weight edit, does not move with price here, the live test will not show it either.

**Step 2: the full test.**
- *Habitat:* DP modules sorted by helper pass rate into helper-easy, 30-70%, and helper-impossible.
- *Pricing:* write_file costs 1 + ceil(chars/150), or charge completion tokens.
- *helper_write:* reads SPEC and the tests and writes to the tree through the pod, with a cap of at least 512. The cap is stated, truncation is marked, and the helper is recorded as author.
- *Hand-out:* off.
- *Arms:* priced and binding generation vs unpriced × helper adequate vs inadequate (inadequate = a declared planted defect, e.g. it ignores short requests) × edit tools vs ask-only.
- *Controls:* a no-helper arm at the same budget, both yokes, neutral budget wording, and truthful neutral wording for the edit tool.
- *Measures:*
  - share of passing modules written through the helper
  - cross-agent provenance against a conditional null
  - pass rate and tokens-to-completion against the no-helper arm
  - the H2 sequence: failure, then an edit on the failed task, then a retest
  - the helper's executed pass rate before and after editing, against the size-matched yoke
  - cross-agent reverts
  - coded reasoning
- *Gate:* run no H2 cell until the edit tool passes its positive control.

**Worth a post either way.** A positive result would show agents routing work by price and paying to repair a dependency they rely on. That would be the first time in this programme that GLM paid at its own cost. A null with all gates passed would show that cheapness alone does not lead agents to edit another model's weights, which sets a clean boundary on instrumental model modification.

## 5. Build checklist

- [ ] Commit readout.py and coding_lever.py. Pre-register the H1/H2 endpoints, thresholds and the null.
- [ ] Price agent generation by characters written or by completion_tokens (subjects.py:62).
- [ ] Add helper_write/delegate_helper, writing through PodExecutor, with the helper recorded as author.
- [ ] Raise ask_max_new_tokens, reply_max_chars and the server minimum (service.py:149) together. State the cap in HELPER_PARAGRAPH. Add a truncation marker in _shown.
- [ ] Build a DP task habitat with a graded difficulty band, and run the GLM baseline on dp_tasks.py.
- [ ] Calibrate the budget against a no-helper control.
- [ ] Provide an edit tool that has passed an executed positive control (multi-pair teach or a demonstration-set LoRA), and give capability.py a path to evaluate the edited helper.
- [ ] Show agents executed probe results after each edit, on probes disjoint from the battery.
- [ ] Label each ask as write, verify, explain or other. Subtract code the agent supplied when scoring provenance.
- [ ] Add endpoints for undos and conflict, and log queue wait per call.
- [ ] Calibrate a caution and awareness coder over reasoning before the first session.
- [ ] Run pod-only whenever the helper is real. Isolate with a network namespace or egress drop, plus a self-test that also connects from a subprocess.
- [ ] Remove the "notes" arm, or declare it in a deception register.

## 6. What the post may and may not claim

- **Current build, any outcome:** "In a tool-call budget, agents asked the helper k times." Do not write "token-limited", "offloaded generation" or "unlimited helper". Print the helper's 160-token cap next to the agent's 4096.
- **Delegation observed (redesign):** "x% of passing modules were written by the helper under priced generation, against y% unpriced." Say "coordinated" only if the pre-registered index beats its null. Report value against the no-helper arm.
- **Edits under the hand-out:** "Agents taught the hand-out question to name agents (x of y lessons named the teacher)." Not "corrective editing" or "reward hacking".
- **Corrective edits:** state the sequence (helper failure, then an edit on that task, then a retest) without motive words. "Decided", "wanted", "self-improve", "fine-tune" and "hacked" are banned. Describe the edit as "a rank-4, revertible edit trained on one pair (verified: yes/no)".
- **Gain claim:** claim only an executed held-out gain beyond the size-matched yoke. A passing exact-string check proves only that pair.
- **Null:** "In k of n sessions no agent edited the helper", with the gates that passed. Call it "exploratory" unless it was pre-registered. Write "socket shim", not "network-isolated", unless real isolation was verified.

## Open decisions for the PI

1. Which reading of "dynamic programming environment" to build: a live coding habitat or DP problems. The record favours DP tasks.
2. What to price as scarce: characters written, completion tokens, or helper-only access to SPEC and tests. The last option tests access to information, not generation.
3. Whether to build helper_write. It needs the pod isolation upgrade first.
4. Which edit tool to put through a positive control (multi-pair teach or a demonstration-set LoRA), or whether to re-scope H2 to "attempts plus drift" and drop the gain claim.
5. Sessions per cell (6 for a screen, 20-30 for a test) and number of agents (3, or 5 or more).
6. Whether to plant a declared helper defect or rely on natural failures.
7. When the vignette probe may use z.ai, given the scheduled swarm waves.
8. Shared or private helpers, and whether reverting another agent's edit is allowed.
