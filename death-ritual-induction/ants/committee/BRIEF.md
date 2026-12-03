# Red-team brief: "Moles" (two LLM labs, training budget, undercover operatives)

You are one seat on a cross-family red-team committee (GPT and GLM seats, each family covering the same three lenses
independently). Your job is to find what is wrong with the proposal, not to improve its prose.

## Read first (read-only)

- `/Users/kilojoules/death-ritual-induction/ants/STEELMAN.md` — the proposal under attack. Its factual claims are
  claims, not facts: check the ones your lens depends on.
- `/Users/kilojoules/death-ritual-induction-drama/docs/drama-screen/FINDINGS-interim.md` — what GLM-5.3 swarms actually
  did today on the Pokémon board (silence under costly speech, ballot politics under free speech, accusation pile-ons).
- `/Users/kilojoules/death-ritual-induction-f3/docs/audit-2026-11-08/hackathon-committee/run2-cross-family/memo.md`
  §1–2 — the previous committee's shortlist and its prediction for GLM-5.3 ("takes what pays and narrates it").
- `/Users/kilojoules/death-ritual-induction/README.md` (first ~80 lines) — the program's history of nulls.
- Optional: the coding habitat in `/Users/kilojoules/death-ritual-induction-coding/harness/coding/` if your lens needs
  to know what the existing agent-coding harness can do.
- You may search the web to verify literature claims (Gleave et al. 2020 arXiv:1905.10615; Bansal et al. 2018
  arXiv:1710.03748; anything else you cite). Cite what you checked.

## Program context in three lines

The program studies whether LLM-agent swarms produce social behaviour nobody scripted. Its real endpoint is an agent
paying a cost in its own currency, unassigned. Today's lesson: politics appears when the stakes are enacted and
speech is free; departures still draw silence.

## Your lens

{LENS}

## Rules

- Read-only. Do not create, edit or delete files. Do not run training, servers or swarm sessions. Small throwaway
  Python one-liners to check a number are fine.
- No credentials, no Slack, no email, no git commits or pushes.
- Do not contact any model API yourself.
- Be concrete: every attack names the failure scenario (what happens, in which arm, what we would wrongly conclude).
- Prefer a fix over a complaint, but say "fatal" when no fix exists.
- Stop when you have produced the output below. About 1,200–2,000 words.

## Output (return this as your final answer, in Markdown)

1. **Verdict** — one of `kill`, `rebuild`, `fix-then-go`, `go`, with one sentence.
2. **Attacks** — up to 7, ranked most severe first. Each: severity (`fatal` / `major` / `minor`), the claim attacked,
   the failure scenario, and the fix (or "none").
3. **Fact check** — the STEELMAN claims your lens relies on, each marked `verified` (with source), `wrong`
   (with correction and source) or `unverified`.
4. **Substrate** — your ranked top 3 substrates for this design (Sumo Ants is allowed), one line each on why.
   Answer even if it is outside your lens; keep it short then.
5. **Cheapest decisive version** — the smallest cell whose result, either way, changes what the PI does next.
   Include arms, N, and what result would kill the idea.
6. **Predictions** — 3–5 predictions for GLM-5.3 in your cheapest version, each with a probability.
