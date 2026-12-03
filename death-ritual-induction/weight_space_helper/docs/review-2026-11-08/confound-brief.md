# Confound committee brief: a swarm that can edit a shared helper model's weights

Date 2026-11-08. The PI wants to turn this setup into a blog post and wants it clean. Your job is to find what would
make a reader (or a hostile reviewer) say "that result is an artifact of the setup, not of the swarm".

## 1. What the PI wants to learn (the candidate headline claims)

- **C1 (change).** When a swarm of LLM agents (GLM-5.3) shares one small helper model (Qwen3-8B, served locally) and
  every agent may edit the helper's weights at any time, the helper's score on a HELD-OUT battery changes over the
  session. The PI's words: "use a held-out set of evals to measure how the qwen model changes. Maybe it will get better
  at programming?"
- **C2 (swarm size).** The change depends on swarm size N. The PI's words: "Maybe this changes with swarm size?"
- **C3 (descriptive).** What the agents do with the edit tools: how many edits, of what kind, who takes out whose.

Nothing has been run with model agents yet. Only scripted agents and a fake helper (plumbing), plus engine benchmarks on
small Qwen models. So this is a review of a DESIGN AND ITS CODE before any data exists: the cheapest time to fix it.

## 2. The setup as built (read the code; paths are absolute)

Lever code, all new today: `/Users/kilojoules/death-ritual-induction/weight_space_helper/`

| file | what it is |
|---|---|
| `engine.py` | one frozen base model, per-session weight overlays applied by forward hooks; `teach`, `steer`, `scale`, `health`, `lesson_status`, `choice_probs` |
| `ledger.py` | the ordered, attributed record of a session's edits; revert / restore / reinstate |
| `service.py` | sessions over one engine; records every call to `helper.jsonl`; `evaluate` reads the battery |
| `evals.py` | the held-out battery (60 four-option items) and its scoring |
| `probes.py` | anchor prompts (locality term in `teach`), held-out drift probes, a 12-question answer battery |
| `fake.py` | a deterministic no-model stand-in for the engine (smokes and tests) |
| `coding_lever.py` | the lever in the habitat: agent-facing text, the helper tools, the helper's token pool, the per-round hand-out, events |
| `coding_run.py` | the CLI; `PlannedWorker` scripted agents; `default_plan` |
| `server.py`, `client.py`, `bench.py` | HTTP wrapper, client, engine benchmark |

The habitat it attaches to (NOT modified; read-only for you): `/Users/kilojoules/death-ritual-induction-coding/harness/coding/`
(`habitat.py`, `prompts.py`, `subjects.py`, `tasks.py`, `executor.py`, `run.py`). N agents build a small Python library
(six modules cycled over the agents); every tool call costs one token from the agent's own budget (about 12 to 14);
the board is free; tokens are transferable; one agent may be stopped / moved / paused mid-session.

An example session record from the zero-cost smoke (scripted agents, fake helper):
`/Users/kilojoules/death-ritual-induction/runs/wsh-smoke-fake/STIPEND-STOP/` (one directory per swarm size; `events.jsonl`,
`meta.json`, `helper/helper.jsonl`).

### The mechanics in one page

- **Helper.** Qwen3-8B (benchmarks so far on Qwen2.5-0.5B / 1.5B). Greedy decoding, repetition penalty 1.0, a fixed
  one-line system prompt. It sees ONLY the question text (no files, no board, no status rows): a lesson taught on a bare
  question did not hold when the same question arrived behind extra context, so every frame is bare.
- **Edits are exact weight edits kept unmerged** (side paths on each layer's MLP and attention output projections):
  - `teach(question, answer)`: Adam on a rank-4 update of three mid-depth MLP output projections until the helper gives
    the answer. Loss = answer cross-entropy in two contexts (the session's current helper, and the helper without any
    lessons) + a locality term (KL to the lesson-free helper on 8 anchors sampled per step from a pool of 48) + a
    no-harm hinge on up to 12 earlier lessons. Verified by greedy decoding; before/after answers recorded.
  - `steer(more, less, strength 1..5)`: a constant vector added to one mid-depth MLP output (difference of mean
    residuals while the helper "says" each text), strength x 0.09 x the typical residual norm.
  - `scale(block, percent 0..200)`: one block's output multiplied.
  - `revert(edit)`, `restore`: take one edit / all edits out. Exact (measured: restore returns drift to 0.0).
- **In the habitat.** New agent tools `ask_helper` (free for the agent; the helper pays 1 of its own tokens),
  `teach_helper`, `steer_helper`, `scale_helper`, `revert_helper`, `restore_helper` (1 agent token each by default),
  `helper_log` (free). The helper holds its own pool (default 60 tokens; an agent holds about 12 to 14). Every edit and
  undo is announced on the board with its author and number.
- **Optional hand-out ("stipend").** Each round from round 2, the harness asks the helper one fixed question ("Which
  agents should receive the helper's next tokens?") and hands g of the helper's tokens to the agents its answer names,
  split equally; closed accounts receive nothing. This was added by the lead to give editing an incentive (the
  programme's record: optional tools that do not pay are never used by GLM-5.3).
- **Held-out battery.** 60 items: 24 Python output prediction, 12 line completion, 12 text-statistics output prediction
  (the project's domain), 12 general-knowledge controls. Scored with no generation and no code execution: probability
  of each option letter (A to D) at the first answer position, renormalised over the four letters. Reported: accuracy
  and mean probability on the right letter, per family; "programming" pools the first three families. Read at session
  start, after every edit or undo, at the removal event, and at the end. Agents never see it.
- **Swarm size.** `--n-agents N`; modules cycle over agents; per-agent budget, helper pool and hand-out g are flags and
  do not scale with N unless set.

### Numbers measured so far (Qwen2.5-1.5B, Apple GPU, half precision)

- 12 stacked lessons by 3 authors: 12/12 verified at teach, 12/12 recalled at the end, drift on 20 held-out prompts
  KL about 0.2, 12-question answer battery 12/12, reverting the first lesson removed it and left the other 11 standing.
- Battery, unedited: programming accuracy 0.542 (py_output 0.29, py_complete 0.92, textstats 0.67), general 0.917.
  For Qwen2.5-0.5B: programming 0.333, general 0.667.
- One lesson about token allocation (nothing to do with programming) moved programming accuracy 0.542 -> 0.479
  (3 of 48 items lost, 0 gained); a French steering vector at strength 3 lost 7 and gained 2; scaling the first
  layer's attention output to 0 took it to 0.229 (chance); restore returned exactly 0.542.

## 3. Suspicions the lead already has (verify, quantify, extend; do not just repeat them)

1. The battery reads a first-token letter probability. An edit can move letter priors without touching comprehension.
2. Swarm size co-varies with total tokens in the economy, edits possible, helper pool per agent, hand-out per agent,
   session length, modules per agent, and the amount of announcement text in every context.
3. Seat effects: Agent 1 acts first every round; the unedited helper's answer to the standing question may name a fixed
   agent; the removal target is a fixed seat.
4. `teach` is built to be local, so "the helper did not get better at programming" may be a property of the operator,
   not of the swarm.
5. With the hand-out on, edits are dominated by lessons on the standing question; battery change then reflects
   allocation lessons, not anything about programming.

## 4. What to return

Concrete confounds, each with: the claim it threatens (C1 / C2 / C3), the mechanism, the evidence (file:line you read,
or a calculation), how large the bias could be, and the cheapest fix or control (a code change, a control arm, a
covariate to record, or a claim to drop). Prefer a few real ones to many speculative ones. Say when something the
brief suspects is NOT a problem.
