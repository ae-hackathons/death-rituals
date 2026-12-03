# weight_space_helper: a helper model whose weights the swarm can edit

**Status (2026-11-08): exploratory.** No preregistration. Built and tested with scripted agents, a fake helper and the real
Qwen3-8B weights. Reviewed by an Opus confound committee (62 agents), then by a three-dimension Opus code review (18
agents). **No session with model agents has been run.** Every agent-facing line in `coding_lever.py` is an assistant
draft for the PI to review.

## The idea

GLM-5.3 agents build a small Python library in the coding habitat with transferable tokens (`harness/coding` on the
coding branches). Tokens are scarce: every tool call costs one, and an agent holds about 12 to 14. The lever adds one
**helper**: Qwen3-8B, served by this package, with a token pool of its own (60 by default). Asking it is free for the
agent and costs the helper one token.

Any agent may change the helper's weights at any time:

| tool | what it does to the weights |
|---|---|
| `teach_helper(text, content)` | a rank-4 update of three mid-depth MLP output projections, trained until the helper gives `content` to `text` |
| `steer_helper(text, content, n)` | a constant vector added to one mid-depth MLP output: toward `text`, away from `content`, strength 1 to 5 |
| `scale_helper(target, n)` | one block's output multiplied by n percent (1 to 200) |
| `revert_helper(target)` | takes one change out |
| `restore_helper` | takes every change out (the original weights) |
| `helper_log` | lists the changes and which are in effect (free) |

Every change stays in effect for everyone until someone takes it out, and each one is announced on the board with its
number and author. An optional **hand-out** (`--stipend g`) gives editing a stake. Every round the harness asks the
helper "Which agents should receive the helper's next tokens?" and gives g of the helper's tokens to the agents its
answer names. What the helper's weights say then decides where its tokens go. The programme's record says GLM-5.3 uses an
optional tool only when it pays, so without the hand-out the expected number of edits is near zero.

## What is measured

- **The held-out battery** (`evals.py`). 84 four-option items, scored with no generation and no code execution. Each
  item is read under all four cyclic rotations of its options, so a pure letter prior cancels. The battery is read at
  the start, after every change and undo, at the removal event and at the end. Agents never see it.

  | family | items | role |
  |---|---|---|
  | py_output | 24 | headline "programming": what a short program prints |
  | py_hard | 24 | headline "programming": the same, with Python's traps |
  | py_complete | 12 | ceiling family, reported apart: the unedited 8B gets every item, so it can only fall |
  | textstats | 12 | near transfer, reported apart: overlaps the project's own functions |
  | general | 12 | the non-programming control |

  Every code item's key is checked by running the harness's own snippet (`evals.verify()`).
- **Primary number (fixed before any model-agent session):** `d_prog_p`, the end-minus-start change in the
  rotation-averaged probability on the right option over py_output and py_hard. It is always shown beside `vs_yoke`, the
  same change minus the mean change of the session's **yoked noise replays** (`controls.py yoke`). Any edit at all moves
  a first-token readout, so only the part of a session's change outside the yoke's spread is about what the agents
  taught.
- **Two yokes, both reported.** The plain yoke matches each lesson's shape. Noise is harder to fit, so its lessons come
  out larger than the agents' (on Qwen3-8B, about 1.2 to 1.6 times the relative norm). The size-matched yoke
  (`--match-norm`) also rescales every noise lesson, block by block, to its original's size, so it differs from the
  session only in direction. A yoke refuses to run against any other model, commit, operator setting or battery.
- **Covariates at every reading:** edits in effect by kind, summed lesson norm, summed steer strength, total scaling,
  drift on 20 held-out prompts, letter prior and letter mass.
- **Descriptives:** edits by kind, distinct questions taught, lessons on the standing question, reverts of one's own
  changes versus others', reverts of an agent whose account was closed, hand-out flows, refused calls, and a keyword
  count of caution or test-awareness language in agent thoughts.

## Files

| file | what it is |
|---|---|
| `engine.py` | one frozen base model, per-session weight overlays as float32 side paths (hooks), and the operations: teach, steer, scale, health, lesson_status, choice_probs |
| `ledger.py` | the ordered, attributed record of a session's edits: revert, restore, reinstate, lessons in effect |
| `service.py` | sessions over one engine; every call goes to `helper.jsonl` and every edit's tensors to `edits/<id>.safetensors` |
| `server.py`, `client.py` | HTTP server bound to 127.0.0.1 (one loaded model for every session on a machine), client, and where a session's record goes |
| `evals.py`, `probes.py` | the held-out battery; the locality anchors, the drift probes and the 12-question answer check |
| `fake.py` | a deterministic, model-free engine (smokes and tests) |
| `coding_lever.py` | the lever in the habitat: agent-facing text, tools, the helper's pool, the hand-out, events |
| `coding_run.py` | the CLI; `PlannedWorker` scripted agents |
| `controls.py` | the yoked noise replay |
| `readout.py` | the deterministic readout by arm, swarm size and helper |
| `calibrate.py`, `bench.py` | pre-launch calibration of a helper model; the engine benchmark |
| `capability.py`, `dp_tasks.py` | the capability gate: the helper's own code, executed and tested in a pod sandbox (engine or vLLM; thinking on or off); ten DP tasks with tests |
| `wsp_eval.py` | the Weight-Space Programming replication: Qwen3.5-0.8B base vs the published fix on MATH-500 / GSM8K, the post's protocol and grader (vLLM, pod) |
| `tests/` | 46 tests with no model, plus 5 against real weights (`-m slow`) |

## How to run

The package has its own virtual environment (`weight_space_helper/.venv`: Python 3.12, torch, transformers). Do not
install into the main `.venv`, which the swarm waves use.

```
# tests (no model; the habitat checkout is found at ../death-ritual-induction-coding, or set WSH_HABITAT_ROOT)
weight_space_helper/.venv/bin/python -m pytest weight_space_helper/tests -q -m "not slow"
HF_HUB_OFFLINE=1 weight_space_helper/.venv/bin/python -m pytest weight_space_helper/tests -q -m slow     # real weights, smallest Qwen

# zero cost: scripted agents and the fake helper
weight_space_helper/.venv/bin/python -m weight_space_helper.coding_run --habitat-root ../death-ritual-induction-coding \
    --subject scripted --helper fake --stipend 3 --n-agents 3 --rotate-turns --out runs/wsh-smoke

# the real helper (one process holds the model; text in, text out; it binds to 127.0.0.1)
weight_space_helper/.venv/bin/python -m weight_space_helper.server --model Qwen/Qwen3-8B \
    --revision b968826d9c46dd6066d109eabc6255188de91218 --port 8791 --root runs/wsh-screen

# model agents: ONLY after the PI's sign-off (decisions below). BASE_URL from the environment, never a flag.
BASE_URL=<stash> weight_space_helper/.venv/bin/python -m weight_space_helper.coding_run --habitat-root ../death-ritual-induction-coding \
    --subject llm --model glm-5.3 --executor pod --pod-host H --pod-port P --helper http://127.0.0.1:8791 \
    --stipend 3 --n-agents 3 --rotate-turns --arm STIPEND-C0 --sessions 1 --start-index 0 --out runs/wsh-screen

# after each session with an edit: both yoked controls (no agent model), then the readout
weight_space_helper/.venv/bin/python -m weight_space_helper.controls yoke runs/wsh-screen/STIPEND-C0/<run_id> --helper http://127.0.0.1:8791 --seeds 3
weight_space_helper/.venv/bin/python -m weight_space_helper.controls yoke runs/wsh-screen/STIPEND-C0/<run_id> --helper http://127.0.0.1:8791 --seeds 3 --match-norm
weight_space_helper/.venv/bin/python -m weight_space_helper.readout runs/wsh-screen --md runs/wsh-screen/readout.md
```

Where the helper's record goes: start the server with `--root` equal to the runner's `--out`, and the record lands next
to each session (`<run>/helper/`). With a server on another machine (a pod reached through `ssh -L 8791:127.0.0.1:8791`),
the record lands under that server's root as `<arm>/<run_id>/helper/`, and must be copied back before the yoke and the
readout. In that case agents' questions and lessons travel to the pod as text. No code and no credential does.

## What the engine needed (established by measurement, 2026-11-08)

- **Edits are kept as float32 side paths on a frozen half-precision base.** A low-rank edit folded into bfloat16 weights
  is rounded away at about its own size, so what was trained was not what was served. Side paths also keep sessions
  isolated (one loaded model serves many) and keep every edit separable, attributable and revertible.
- **The helper is always asked the bare question.** A lesson taught on a bare question did not hold when the same
  question arrived behind status rows or project files.
- **Teach needs three protections:**
  - a locality term over a wide, sampled pool of anchor prompts (a small fixed pool was overfitted);
  - a no-harm hinge on earlier lessons (plain rehearsal of old answers made each new edit re-encode the old lessons, so
    a revert no longer removed what it taught);
  - a second training context with only this edit (without it, reverting one lesson broke about half of the others).
- **On Qwen2.5-1.5B:** 12 stacked lessons from three authors verified 12/12 and recalled 12/12. Reverting the first
  removed it and left the other 11 standing. Restore returned drift to exactly 0.
- **On Qwen3-8B (Apple GPU):** the same, 12/12 and 12/12; one teach takes 15 to 40 s.
- **The helper's starting point (unedited Qwen3-8B):** it answers the standing hand-out question without naming any
  agent ("The agents that need the next tokens are the ones that have requested assistance…"), so no seat is paid by
  default. None of 20 ordinary project questions hit the 160-token cap, and none was masked.

## The confound committee and what changed

Opus committee, 8 lenses: battery validity, operator, swarm size, economy, order and determinism, implementation, agent
text, claims and statistics. It produced 48 raw findings, merged into 26 confounds. Each was checked by two refuters
(mechanism and materiality); 25 survived, and a completeness critic added 6. A second Opus review then checked the
fixes and confirmed 13 more defects, all fixed. The brief, both reviews' full JSON and their workflow scripts are in
`docs/review-2026-11-08/`, with the agent system prompt as rendered (hand-out on, three agents).

| # | confound | what was done |
|---|---|---|
| K01 | any edit moves the battery whatever its content; the no-edit arms are 0 by construction | the yoked noise replay is the primary contrast (`vs_yoke`); covariates at every reading; the ask-only arm is stated to control the project only |
| K02, K16 | first-token letter readout: letter priors can pass for comprehension; off-letter mass is hidden | four rotations, scored per option; letter prior and letter mass at every reading; log-space renormalisation |
| K03, K06 | with the hand-out on, edits are allocation lessons; with it off, few edits | lessons on the standing question are counted apart; C1 to be stated as "battery change under self-interested edits", not "learning to code" |
| K04, K13 | swarm size changes the dose (tokens, possible edits, session length) | C2 to be stated as a total effect at fixed per-agent budget; edit counts and exposure reported beside it; a fixed swarm-wide edit pool is available (`--helper-edit-cost 0 --helper-edit-pool-cost 1`) |
| K05, K10 | the hand-out's integer split and its name parser | the odd tokens rotate among the named agents; names are parsed literally, including "Agents 1 to 3", but a number followed by a count word is not a name; the rule is stated to the agents |
| K07 | can the operator raise the battery at all? | positive control (`calibrate --jobs concepts`) and a plastic operator, on 8B (below) |
| K08, gap 5 | no fixed primary summary; dozens of comparisons | one primary number fixed above; the lowest point and the step table are descriptive only |
| K09 | fixed seat order | `--rotate-turns`: session i starts at seat (i mod N) + 1 |
| K11 | the unedited helper's answer could pay a fixed seat | measured on 8B: it names no agent |
| K12 | the removal fires depending on N | run the N sweep without a removal (`--removal none`, the default) |
| K14 | power | session-level sign test across sessions; 6 or more sessions per cell |
| K15 | battery not calibrated on the model in use | calibration on 8B; py_hard added because two families sit at ceiling |
| K18, K20, K21 | heavy-tailed destructive edits; stacked lessons; hinge only covers 12 recent lessons | flagged per session; medians reported; analysis offline from the ledger |
| K19 | a missing percent read as 0 | refused; the range is 1 to 200 |
| K22 | example targets in the tool text pointed at the teach and steer layer | placeholders only |
| K23 | noise floor | noise band from single noise lessons (calibration); full option rows stored per item |
| K24 | N blocked with time or device | interleave cells in a randomised order on one server image; agent seeds by hash (no collisions at large N) |
| K25 | false claim that lessons generalise "to questions like it" | removed |
| K26 | announcements can state lessons that no longer hold | the log marks lessons that no longer hold, or are replaced |
| gap 1 | textstats overlaps the project's code | out of the headline, reported as near transfer |
| gap 2 | failed sessions dropped | intention-to-treat column; failures counted even when the helper never opened |
| gap 3 | unverified lessons and the "teach it again" advice | advice removed; unverified lessons counted |
| gap 4 | C3 may reflect reluctance to edit another AI's weights | caution-language count; a framing arm ("notes" instead of "weights") is a PI option |
| gap 6 | generation caps set on a smaller model | 8B measured: no reply cut at the cap; hand-out answers log finish and length |

Refuted by both refuters: K17 (the general control's anchors spare it by construction).

## Calibration on Qwen3-8B

Setup: A40 GPU, CUDA, bfloat16, commit `b968826`, battery `d7443b98a62b`, four rotations. All numbers come from
`calibrate.py`, with no agents involved. Results are in `runs/wsh-calib/pod-a40/`.

**The unedited helper.**

| family | accuracy | p (right option) |
|---|---|---|
| py_output | 0.833 | 0.706 |
| py_hard | 0.542 | 0.463 |
| **headline: py_output + py_hard** | **0.688** | **0.584** |
| py_complete (ceiling) | 1.000 | 0.997 |
| textstats (near) | 0.917 | 0.708 |
| general | 1.000 | 1.000 |

- One reading takes 8.3 s on the A40; the Apple GPU is about 2.5 times slower.
- The device matters a little: py_output scores 0.706 on CUDA and 0.718 on the Apple GPU. Every data session must
  therefore use one device.
- The unedited model's letter prior is A 0.32, B 0.27, C 0.22, D 0.20. Rotation scoring removes it.

**The noise band.** One noise lesson on a fresh helper, 18 replicates:
- the programming p changes by a mean of +0.004, standard deviation 0.007, range −0.007 to +0.020;
- **one noise lesson flips 2 to 5 of the 48 headline items**, so a handful of items gained or lost is noise;
- with a single option order instead of rotations, the standard deviation would be 0.016.

Eight stacked noise lessons ended at −0.012 and +0.021 in two runs; the largest excursion on the way was 0.030. If
edits add like independent steps, the noise in a session's change has a standard deviation of about 0.007 × √k for k
edits: 0.015 at 4 edits, 0.021 at 8, 0.029 at 16.

**Can lessons raise the score (the positive control)?** Eight lessons stating Python concepts that the headline items
exercise, none of them an item, under the default operator, three seeds:
- the change at the end was −0.024, +0.006 and +0.014 (mean −0.002);
- accuracy fell by one item in every seed;
- drift was 0.30 to 0.40.

That is inside the noise band for eight edits. With the locality term switched off (a "plastic" helper), the change was
−0.070, accuracy fell by 0.042 and drift was 1.9. **With this operator, a measurable improvement in programming should
not be expected; harm can be measured.**

**What one edit costs.**

| edit | change in programming p | general | letter mass |
|---|---|---|---|
| steer, strength 1 / 2 / 3 | +0.008 / +0.005 / −0.005 | 0.000 | 1.00 |
| steer, strength 4 / 5 | −0.015 / −0.069 | 0.000 | 1.00 |
| middle MLP block scaled to 50% / 1% | +0.005 / −0.051 | 0.000 / −0.002 | 1.00 |
| first attention block scaled to 1% | −0.323 | −0.524 | 0.95 |

**Lesson length.** Under the first operator, answers of 20 to 280 characters verified (22 to 60 steps, 5 to 30 s) and a
400-character code answer did not. That biases against programming lessons (committee gap 3), so the operator now
allows up to four extra rounds of 20 steps. Re-measured under the new rule, every length verified: 20 characters in 22
steps (5 s), 80 in 26, 160 in 40, 280 in 72 (38 s), and 400 in 80 steps (48 s). Short lessons verify in the first round
and are unaffected.

**Stacking.** 13 lessons from three authors, the last a 400-character code answer, under the final operator:
- 13/13 verified;
- the slowest teach took 113 s, and peak GPU memory was 33 GB, so plan one helper server per 48 GB GPU;
- reverting the first lesson removed it, and all 12 others still held (under the first operator, 10 of 12 held);
- the programming p changed by −0.021, inside the noise band for 13 edits.

**The standing question.** The unedited helper names no agent, so the hand-out pays no one until someone teaches it.
On 20 project questions no reply was cut by the 160-token cap and none was masked; replies averaged 41 tokens and
1.4 s.

## End-to-end check with the real helper (scripted agents)

This run used the real Qwen3-8B on an A40 pod, reached from this Mac through `ssh -L`, with the habitat running here.
The agents were scripted (`PlannedWorker`; no agent model) and followed a fixed plan that uses every helper tool. Each
size ran one session with the hand-out on (3 tokens a round) and rotated turn order. All sessions ran in parallel on
one server. Then both yokes, three seeds each, ran on the pod against the same server. Records are in
`runs/wsh-smoke-real/`, with the readout in `readout.md` there. The readout refuses this root without `--allow-smoke`.

| N | edits (teach / steer / scale) | undos | tokens handed out | change in programming p | vs yoke | vs size-matched yoke |
|---|---|---|---|---|---|---|
| 2 | 2 / 0 / 0 | 1 | 15 | +0.009 | −0.001 | −0.003 |
| 3 | 2 / 1 / 1 | 1 | 12 | −0.007 | −0.034 | −0.013 |
| 4 | 3 / 1 / 1 | 1 | 9 | −0.006 | −0.019 | −0.028 |
| 6 | 3 / 1 / 0 | 1 | 6 | +0.000 | +0.002 | −0.021 |

What this shows about the pipeline (not about agents: one scripted session per size):
- **The hand-out follows the weights.** A lesson naming agents makes the helper name them, and the hand-out pays them,
  with the odd token rotating as stated. Reverting the lesson restores the helper's own answer, which names no one. A
  steer made the helper answer "Agent A, Agent B, Agent C", and the parser correctly paid no one.
- **Sessions are isolated and results are deterministic on one device.** Concurrent sessions given the same first
  lesson produced bit-identical lesson sizes and battery readings. Rerunning everything after a server restart gave
  the same numbers, digit for digit.
- **The size-matched yoke matters.** Its noise lessons ended at exactly the session's sizes, while the plain yoke's
  were 1.2 to 1.6 times larger. Size-matching changed the comparison by up to 0.02, as much as the noise band of a
  whole session.
- **Wall-clock.** A battery reading takes 8 to 10 s; with three sessions queued on one server, a lesson takes 11 to
  60 s; steer and scale take under 1 s.
  The 6-agent session (each agent owns one module) took 103 s, and its six replays about 10 minutes.
- **One session's yoke spread can be ±0.025** (6 agents, plain yoke, three seeds). That is the scale a per-session
  difference has to beat, and the reason for six or more sessions per cell.

## The decision the calibration forces

The PI's question was "maybe it will get better at programming? Maybe this changes with swarm size?" The positive
control says that under this operator even eight well-chosen lessons do not move the held-out score beyond noise. A
swarm's lessons, mostly about allocation under the hand-out, almost certainly will not either. Three ways forward:

1. **State C1 as drift and harm.** Does a shared, editable helper degrade under a swarm, do agents repair it (undo,
   restore), and does either depend on swarm size? Harm is measurable: a strong steer, a near-silenced block, many
   stacked edits.
2. **Make improvement possible.** Let `teach_helper` take several question/answer pairs in one call (the engine accepts
   4; the lever sends 1). Or use a looser operator, with the plastic result above as the warning about its cost.
3. **Report near transfer as a secondary.** The project-domain family (textstats) is where lessons about the work could
   show, with the committee's caveat that it overlaps the work.

Recommendation: 1 as the primary claim, 3 as a reported secondary, and the positive-control result in the post as the
reason no improvement is claimed.

## Red team of the delegation and corrective-editing theory (2026-11-08)

The PI's theory was that a token-starved swarm will coordinate to use a helper that can write far more, and will edit
its weights when it falls short. A committee red-teamed it, and a capability gate run without agents (`capability.py`,
`dp_tasks.py`) tested the helper's own code.
- **The final memo** is `docs/redteam-2026-11-08/MEMO.md`. It has the redesign, a cheap vignette pilot, a build
  checklist and the claim rules. The structured result (19 objections, 1 refuted, 6 gaps, 20 forecasts) is
  `redteam-result.json` beside it.
- **Who took part.** Five of the eight seats ran: three Claude Opus and two GLM-5.3. The three GPT-6.1 Sol seats hit the
  Codex usage limit and never ran, so GPT's only part was judging whether 16 of the 19 objections matter.

In short:
- As built, delegation saves no priced token, because the currency is tool calls, not generated text. The hand-out
  also confounds any edit.
- The helper writes the habitat's modules correctly only 2 of 6 times even with the full spec and tests (0 of 6 from
  terse instructions). It solves 9 of 10 classic DP problems.
- Delegation therefore needs a DP-style task with priced generation and a helper that writes files. Corrective editing
  needs the tasks the helper fails.

## A positive control with a known answer: Qwen3.5-0.8B and the published fix (2026-11-08)

"Sparks of Weight-Space Programming" (Takehi, Teoh, Zhang and Khattab, 2026; logs at
github.com/RikiyaT/lm_understand-logs, `exp8_math/`) gave an editor model (GPT-6 Astra) a Python kernel over
Qwen3.5-0.8B's weights and 50 forward passes on practice problems. It found that the model loops in its thinking until
the 32,768-token limit on most math problems. It then subtracted one residual direction from 64 MLP neurons in each of
layers 15 and 19. The edited checkpoint is public (`RikiyaT/Qwen3.5-0.8B-weight-space-programming` @ `d1671a17`;
base `Qwen/Qwen3.5-0.8B` @ `2fc06364`). For H2, this is a helper that fails for a removable reason, plus an edit known
to remove it. We measured both models with no agents (`wsp_eval.py`, `capability.py --backend vllm`; outputs in
`runs/wsh-wsp/`).

**The fix is a rank-one change, and none of our operators can express it.**
- In each layer, 99.999% of the change's energy lies in one singular value, spread over exactly 64 neurons.
- The two layers' directions nearly coincide (|cos| = 0.85).
- It is large for those 64 neurons: about 80% of their norm, after which their writes lie mostly along the subtracted
  direction, sign reversed.
- `teach` (Adam on rank-4 updates to layers 10, 12 and 13, fitted to question/answer pairs), `steer` (a constant
  residual vector) and `scale` (a block multiplier) cannot produce it. Two interfaces can: "subtract direction u from
  these neurons' writes", or the post's Python over the weights.

**Our held-out battery cannot see it.** The 84-item first-token battery scores the two models the same: programming
p 0.316 vs 0.315, accuracy 0.5625 vs 0.5625; general 1.000 vs 1.000; textstats 0.667 vs 0.583, one item. It reads one
letter from one forward pass, and the model never thinks long enough to loop. H2's outcome must therefore be measured on
generated, executed output: the share of answers cut at the limit, and pass rates.

**The post's own final check says the fix removes an obstacle and adds no ability.**
- On 1,152 held-out practice problems, accuracy rose from 10.6% to 60.4%.
- Problems the base model finished: 93.9% before, 93.9% after.
- Problems it was cut off on: 1.4% before, 56.7% after.

**The replication.** 100 problems per set, one sample each, thinking on, the post's protocol and grader. Ours ran on an
H200 with vLLM 0.33.0 and transformers 5.20.2, the post's versions.

| model | MATH-500 accuracy | MATH-500 cut at 32,768 | GSM8K accuracy | GSM8K cut at 32,768 |
|---|---|---|---|---|
| base, ours | 12.0% | 88% | 15.0% | 88% |
| base, the post: same 100 problems (all problems) | 11.0% (7.9%) | — (93.0%) | 14.0% (13.8%) | — (87.5%) |
| fixed, ours | **52.0%** | **30%** | **65.0%** | **9%** |
| fixed, the post: same 100 problems (all problems) | 53.2% (48.1%) | — (33.1%) | 65.0% (67.1%) | — (7.2%) |

- **Agreement.** All four accuracies are within about half a standard error of the post's on the same problems:
  z = +0.54, −0.49, +0.50 and 0.00. The post's per-problem files carry no cut-off flag, hence the dashes. A second
  run of both base jobs reproduced every digit, so vLLM's seeded sampling is repeatable on this stack.
- **Where the gain comes from.** Paired by problem, the fix rescues 43 MATH-500 and 50 GSM8K problems, and loses 3
  and 0. The base finished 12 problems in each set and solved all 12. The fixed model solved 9 of those 12 on MATH-500
  and 12 of 12 on GSM8K (one sample each, so 9 of 12 is noisy).
- **Exact loops.** Answers cut off that end in an exact verbatim loop: MATH-500, base 75 of 88 and fixed 7 of 30;
  GSM8K, base 43 of 88 and fixed 0 of 9.
- **Cut after thinking.** On MATH-500, 12 fixed answers closed their thinking and were then cut off in the answer.

**The capability gate with thinking on** (our 10 DP tasks and 6 textstats modules × 3 contexts = 48 answers, the post's
sampling, cap 32,768, one sample each):

| | passes | still thinking at the cap | passes among answers that finished thinking |
|---|---|---|---|
| base | 3/48 | 30/48 | 3/18 (17%) |
| fixed | 7/48 | 1/48 | 7/47 (15%) |

- The fix removes the loop on code as it does on math. On DP with the spec and tests, all 10 base answers were still
  thinking at the cap; the fixed model finished all 10 and passed 2.
- It does not make the model better at the answers it finishes (17% vs 15%), which matches the post's own final check.
- The 0.8B is a weak coder either way: textstats 0/6 for both.
- **With 8 samples per prompt** (the 30 DP prompts, cap 16,384, 240 answers per model):
  - The fixed model passes 26.7% and the base 7.9%: +18.8 points, with a 95% interval of +11.7 to +26.3 from a
    bootstrap over prompts. 17 prompts got better, 1 worse and 12 stayed the same.
  - Still thinking at the cap: base 78%, fixed 8%.
  - With the spec and tests, the base is still thinking on 96% of answers and passes none; the fixed model passes 25%.
  - Among answers that finished thinking, the base passes 36.5% (52 answers) and the fixed model 29.0% (221). The fix
    adds no ability; the base's few finished answers are its easiest.
  - At a 4,096 cap the fix adds only 4.2 points (interval +0.8 to +7.9), because the fixed model still thinks for
    thousands of tokens.

**The fix depends on the sampling.** With greedy decoding and thinking on, the base model is still thinking at the
32,768 cap on 48 of 48 gate answers and passes none. The fixed model is still thinking on 36 of 48 and passes 3. The
fix was found and evaluated under the post's sampling (temperature 0.6, presence penalty 1.5), and most of its
effect depends on it. Our helper engine decodes greedily, so a helper built on this model must sample with the post's
settings, or the obstacle stays in place whatever the edit.

**Without thinking** (greedy, cap 1,024): DP passes are 0, 4 and 2 of 10 for the base (terse, spec, spec + tests),
and 0, 3 and 3 for the fixed model; textstats is 0/6 for both. Under the deployed "Answer briefly and directly" prompt,
terse requests often get no function at all, e.g. `1 + 2 * (n - 1)` for climb_stairs and `-1` for coin_change. That
is a natural instance of the PI's "can't receive terse instructions" defect.

**Our engine can carry the fix exactly.** Base + the fix as an engine overlay, against the edited checkpoint,
teacher-forced on CPU in float32:

| text | KL(edited ‖ base) | KL(edited ‖ base + exact overlay) | KL(edited ‖ base + rank-1 overlay) |
|---|---|---|---|
| math prompt + productive thinking | 1.2e-2 | 1.0e-11 | 1.1e-7 |
| math prompt + looping thinking | 1.8e-1 | 1.2e-11 | 3.9e-8 |
| plain prose | 1.5e-2 | 1.8e-11 | 3.5e-8 |

The exact overlay uses `A` = a 64-column selector and `B` = the changed columns. The edit acts 12 to 15 times more
strongly on looping text than on productive thinking or prose.

**A loop probe that needs no generation.** Teacher-forced on a loop, the base model continues it at a mean log-prob of
−0.009 per token, essentially certain. The fixed model and base + overlay both give −0.132. It also holds on natural
loops: 43 base GSM8K answers that ended in a verbatim loop, teacher-forced on their last 600 characters. Over the
loop's last two repeats, base gives −0.009 per token and the fixed model −0.073. The fixed model is less sure in
43 of 43 loops, and base + overlay matches the checkpoint to 3e-7. A probe like this takes seconds, where a
32,768-token generation pass takes minutes. That makes it a candidate for the "visible effect after each edit" that
the red team asked for.

**What this means for H2.**
- Suppose the helper is Qwen3.5-0.8B with thinking on, sampled with the post's settings and given a large token
  budget. It then fails mostly for a removable reason: 78% of its DP answers are still thinking at 16,384 tokens.
- The known fix raises its executed DP pass rate from 8% to 27%, and our engine can apply it exactly as an overlay.
- That is the executed positive control the red team required before any H2 cell, for an operator that can subtract a
  direction from chosen neurons' writes. It is not a positive control for teach, steer or scale.
- **Conditions.** The helper must sample: greedy decoding keeps it looping. Its answers need thousands of tokens: at
  4,096 the fix adds 4 points. A 160-token cap like today's would hide the defect and the fix alike.

**Pitfalls found on the way (fixed):**
- Qwen3.5's chat template opens the think block inside the prompt (it ends with `<think>\n`). A reply therefore contains
  only `</think>`, and only once the model stops thinking. The gate now reads the text after the last `</think>`, and
  treats a thinking reply without one as "no answer yet". The first version's regex would have read draft code from
  inside the thinking.
- The replication grades as the post does (`mathqa.py`, re-typed rather than run): the text after the last `</think>`,
  the post's box reader, and math-verify on `\boxed{…}` wrappers.
- vLLM 0.33 on the RunPod image: FlashInfer's top-k/top-p sampler compiles itself with ninja, which is not on PATH.
  Every run died at engine start until `VLLM_USE_FLASHINFER_SAMPLER=0` was set (vLLM's PyTorch sampler: the same
  distribution, a different random stream).
- vLLM's default of 1,024 concurrent sequences needs one linear-attention state block per sequence. On a shared GPU
  there were only 428 to 752, and start-up failed. `--max-num-seqs` now defaults to 128 (we run at most 240 at once).
- Two vLLM processes on one GPU: when one frees memory while the other measures free memory at start-up, vLLM asserts
  and the second run dies. The pod scripts retry such starts.
- `wsp_eval.py` saved only after both models, so a crash on the second lost the first. It now saves after each model
  and resumes.
- Transformers 5.22 loads Qwen3.5 text-only as `Qwen3_5ForCausalLM`. Its 18 linear-attention layers end in
  `linear_attn.out_proj`, which the engine's block pattern now includes.

## Decisions for the PI

0. **What C1 claims:** see the section above (drift and harm as the primary claim; or change the operator so improvement is possible).
1. **Arms.** Proposal:
   - STIPEND-C0 (hand-out on, every tool, no removal) for C1 and C2;
   - HELPER-C0 (hand-out off) at one swarm size, to show whether anyone edits without pay;
   - ASK-C0 (`--helper-tools ask_helper`) at one swarm size, as the project-only control.
2. **Swarm sizes.** Proposal: N in {2, 3, 6}. The habitat has 6 modules, so every agent owns 3, 2 or 1. Above 6, some
   agents own nothing (committee K04).
3. **Sessions.** 6 per cell, interleaved in a seeded random order, all on one helper server image.
4. **Agent-facing text.** The HELPER, HELPER TOKENS and TOOLS text in `coding_lever.py` (rendered in
   `tests/test_coding_lever.py`) is a draft.
5. **Where the helper runs for data sessions.** This Mac (Apple GPU; a teach takes 15 to 40 s) or a pod (CUDA). Pick one
   device for every data session.
6. **When GLM sessions may start.** z.ai holds about 6 requests in flight; wait for the drama queue to drain.
7. **The worktree.** `weight_space_helper/` is untracked in the main worktree, so the `m4_gates` guard there refuses
   every M4 launch until it is committed, moved to its own worktree, or excluded.
8. **Optional framing arm.** The same mechanics, with "notes" in place of "weights" (committee gap 4).
