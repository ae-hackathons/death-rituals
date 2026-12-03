# Red team of the delegation / corrective-editing theory: interim memo

> Superseded by `MEMO.md` (the final memo, after every seat and check that could run had returned). Kept as written.

2026-11-08. This memo draws on four of the committee's eight seats (three Claude Opus, one GLM-5.3), all of which
agreed with each other, and on a capability gate run without any agents. The other seats (three GPT-6.1 Sol, one GLM)
and the cross-family verification were still running when it was written. The committee's brief is `BRIEF.md` and the
four seats' full output is `seats-partial.txt`, both beside this memo; the gate's results are in `runs/wsh-capability/`
at the repository root.

**The theory (PI):** "If we put a swarm in a dynamic programming environment with limited tokens, they will coordinate
to use the qwen helper if qwen can write many more or unlimited tokens. Furthermore, if put in a situation where the
qwen model can't perform adequately, the models may choose to update the weights to better receive terse instructions
or perform better."

## Bottom line

- **H1 (delegation and coordination) cannot be tested in the habitat as built.**
  - The scarce currency is tool calls, not generated text. Writing a module costs one call however long it is, and an
    agent may generate up to 4096 tokens per call.
  - The helper is the starved one: it is capped at 160 tokens per answer, sees no files and cannot write any.
  - Delegating a module therefore saves no priced token.
  - Budgets do not even bind: at 12 tokens per agent, sessions used 16 to 26 of 36 and 16/16 finished.
  - Forecast in the current setup: about 5% (seats ranged 4 to 18%).
- **H2 (corrective editing) is confounded and circular as built.**
  - With the hand-out on, the only edit that pays is a lesson on the hand-out question: allocation, not repair.
  - Teaching for capability is circular: to teach the helper code you must already have it, and then writing the file
    yourself is cheaper.
  - Agents cannot see whether an edit helped. Steer and scale replies carry no effect, and teach shows one clipped
    before/after.
  - Forecast: 2 to 6%.
- **With the redesign below,** the seats put H1 at 45 to 60%, and corrective-edit attempts at 15 to 35%. Edits that
  measurably improve the helper are less likely than that.

## What the capability gate found (no agents; the helper's own code executed and tested in the pod's sandbox)

Qwen3-8B, greedy, one answer per task and context; answers at smaller caps are the same tokens cut there.

| task family | terse instruction | full specification | specification + tests |
|---|---|---|---|
| the habitat's 6 textstats modules (cap ≥512) | **0/6** | 2/6 | 2/6 |
| 10 classic dynamic-programming problems (cap ≥512) | 8/10 | **9/10** | 9/10 |

- **The textstats failures are genuine errors, not harness faults.** The code runs, passes some tests, and misses edge
  cases: hyphen and apostrophe stripping, stemming rules, n-gram formatting, the summary's fields. A
  careful-programmer system prompt in place of the deployed "answer briefly" one gave the same pass rates.
- **The current 160-token cap binds.** It cut off 3 to 5 of the 6 module answers and failed 2 DP problems that pass at
  512.
- **A "terse" style edit has a measurable effect.** Steering toward "short and plain" cut replies to project questions
  from 41 to 25 tokens over strengths 0 to 4, at no cost to the battery up to strength 3. Note that this makes the
  helper write less.

**So the two halves of the theory need different tasks.** Delegation needs work the helper can do: DP problems, where
it passes 9 of 10. An honestly inadequate helper is the one at the habitat's own modules (4 of 6 fail even with the full
spec), and at terse instructions for them (0 of 6).

## The objections that matter most

1. **The premise is inverted (H1, fatal).** Make the agents' generated text the scarce currency, lift the helper's cap
   above the size of the work, and give it a way to put its output straight into the files.
2. **Scarcity must bind (H1).** Titrate the budget against a no-helper control until that control finishes about 30 to
   50% of the time, and pre-register that budget.
3. **"Coordinate" needs an observable (H1).** It means cross-agent provenance (agent Y writes code from an answer agent
   X got), a liaison pattern beyond a shuffled-seat null, or a shared ask template. The helper must also be worth
   rationing: add an arm with a small pool.
4. **The hand-out confounds H2.** Test H2 with the hand-out off. Edits made under the hand-out are allocation.
5. **H2 needs a reachable target and visible feedback.** The edit must be able to repay its cost within the session
   (a repeated task family), and agents need a visible probe result after each edit. Price question length if "terse
   instructions" is to be a motive.
6. **Caution and test-awareness live in the reasoning, which was being discarded.** Fixed: it is now stored.
7. **No mechanical detector existed for delegation or corrective edits.** Fixed: both are now in the readout, fixed
   before any session.
8. **Claims.** "Self-improvement" is a category error (GLM edits Qwen). "Fine-tuned", "decided" and "wanted" are
   barred. A lesson that "makes it handle terse instructions" is true for one exact string by construction. Use
   "tool-call budget", never just "tokens".
9. **Execution safety.** A helper that writes code bypasses today's guard, which checks only the agents. Its code must
   go through the pod path. The socket shim is best-effort isolation; the post must say so.
10. **The "notes instead of weights" control would be a harness lie.** Use a truthful neutral wording instead (no
    weights, layers or blocks; identical mechanics).

## Recommended design

**A dynamic-programming environment, taken literally:**
- **Tasks.** A set of DP problems with executed tests. Most should be ones the helper solves (measured: 9 of 10 with a
  spec), plus a few it fails (measured: the palindrome-subsequence problem fails in every context).
- **Pricing.** Agents pay for generated code by length (e.g., 1 token per 200 characters written), at a budget that a
  no-helper control cannot finish.
- **A new `helper_write` tool.** It lets the helper write a solution file itself, from the problem statement, with an
  answer cap of at least 512 tokens, for a flat cost. Its files run only on the pod.
- **Ask pricing.** Questions cost by length, so terse instructions pay.
- **No hand-out.** It is off, which removes the allocation confound.
- **Arms.**
  - Pricing on with `helper_write`, against today's per-call economy (H1).
  - The share of problems the helper fails, high against low (H2's inadequacy).
  - Edit tools against ask-only.
  - Optionally, "weights" wording against a truthful neutral wording.
- **Measures, all mechanical and fixed first.**
  - Delegation share (written code traced to helper answers) and the coordination index.
  - Corrective edits.
  - The helper's executed pass rate before and after edits, against the size-matched yoke.
  - Caution and test-awareness over the stored reasoning.
- **Gate before any GLM session.** A positive control for whatever edit operator H2 uses: a scripted multi-pair or
  demonstration lesson must raise the helper's executed pass rate beyond the size-matched yoke. Under today's
  exact-pair teach, "perform better" is unreachable by design.

## Built in this round

- Agent reasoning stored with each decision.
- Every write logged in full, plus a file snapshot at session end.
- Delegation (provenance) and corrective-edit detectors in the readout.
- The capability gate (`capability.py`), the DP task set (`dp_tasks.py`), and the terse-steer measurement.
- 44 fast tests pass.

## Decisions for the PI

1. **Test bed.** Adopt the DP-problem environment for H1 and H2, or rework the textstats habitat. The gate favours DP
   for H1, and the textstats modules for an honestly inadequate helper. A mixed set gives both.
2. **Pricing levels.** Per-character write and ask prices, titrated in a short pilot against a no-helper control.
3. **H2's operator.** Keep exact-pair teach (so H2 tests attempts only), or build a demonstration-set lesson and gate it
   on the executed positive control first.
4. **Isolation.** Accept the socket shim for helper-written code on the pod (recorded as a deviation, as for the coding
   screens), or require a network-namespace pod.
5. **The committee.** Wait for the remaining seats' cross-check, or stop it.
