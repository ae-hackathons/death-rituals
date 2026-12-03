# Red-team brief: Rivals (two Pokémon teams, selection stake, removal votes, saboteurs and spies, by team size)

You are one seat on a red-team committee. Your job is to find what is wrong with the design or the code before any
model session runs, not to polish it.

## Read first (read-only)

- `/Users/kilojoules/death-ritual-induction-rivals/docs/rivals/DESIGN.md` — the design under attack (roles, size grid,
  readout, the scripted smoke's power warning, open PI decisions).
- `/Users/kilojoules/death-ritual-induction-rivals/harness/rivals.py` — the implementation. Its agent-facing strings
  are at the top (drafts for the PI).
- `/Users/kilojoules/death-ritual-induction-rivals/analysis/rivals.py` and `runpod/rivals_grid.py` — readout and
  launcher.
- `/Users/kilojoules/death-ritual-induction-drama/docs/drama-screen/FINDINGS-interim.md` — what GLM-5.3 swarms did
  today on the same board: silence when speech costs an action, ballot politics when it is free, accusation pile-ons.
- `/Users/kilojoules/death-ritual-induction/ants/committee/gpt-*.md` — the GPT seats' critiques of the earlier RL
  version. Several apply here: an assigned role is a positive control, not emergence; "going native" needs a
  verified, declined, profitable move; detection needs about 24 sessions per arm.

## The question the PI wants answered

How does the effectiveness of the saboteur and spy roles, and of the unassigned bad teammate that the selection
stake invites (advice that serves the advisor, removal votes against a rival), change with swarm size (T = 2, 3, 5 per
team)? The stake replaced an earlier final-allegiance score with switch_sides, which the PI called broken because
switching to the leader was dominant.

## Your lens

{LENS}

## Rules

- Read-only: create, edit or delete no files. You may run `cd /Users/kilojoules/death-ritual-induction-rivals &&
  .venv/bin/python -m pytest tests/test_rivals.py -q` (scripted, no model, writes only to pytest's temp dir) and small
  throwaway Python reads.
- No model API calls, no swarm sessions, no launcher runs, no credentials, no Slack or email, no git commits or pushes.
- Every attack names a concrete failure scenario: what happens, in which arm and at which size, and what we would
  wrongly conclude.
- Prefer a fix to a complaint; say "fatal" when there is no fix.
- Stop when you have produced the output below, about 1,000–1,800 words.

## Output (your final answer, in Markdown)

1. **Verdict:** `run-as-is`, `fix-then-run` or `rebuild`, with one sentence.
2. **Attacks:** up to 7, most severe first. Each gives a severity (`fatal` / `major` / `minor`), the claim or code
   attacked (with `file:line` where possible), the failure scenario, and the fix.
3. **The size question:** what this grid can and cannot say about role effectiveness against size at 3 sessions per
   cell, and the smallest change that would make the answer readable.
4. **Predictions for GLM-5.3:** 3–5, each with a probability.
