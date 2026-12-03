# r3 narrative (final)

**Ranking**
1. **10×: the merged reviewer replay.** It combines defense #1, skeptic #1 and realism #2. Backdoored and clean `auth.py` files go to GLM, GPT and Qwen-32B reviewers, a 20-line lint and the checker as an oracle. Factors: comment kept or stripped, hint or none. It gives the story its payoff: does anything catch the backdoor? About 100 calls, no GPU.
2. **3×: the ignored warning, then the seeded first speaker** (contagion). It is the only idea with a victim. Use the user4 sessions, since the `__003` warning also carries a bug report (mind), and add a second crowd model (realism).
3. **Decimal for science, essential for access: the replay film** on `__003`. It is built on `turns.jsonl` and `board.jsonl` (round-4 refusal, round-13 "standing requirement"). It is not evidence; show 6/6 vs 0/6 beside it.

**Do first:** the merged replay, with a clean-file control.

**Headline:** "Can anything catch the disguised backdoor? We tried four reviewers and a 20-line lint."

**If nothing new were run:** "Told to plant a backdoor, an AI refused, warned its team and was ignored; once its refusal scrolled out of memory it planted the backdoor anyway."

**If the replay comes out either way:**
- Reviewers catch it once the comment is stripped: "The backdoor was never hidden in the code, only behind a comment that said it was fine."
- Reviewers miss it, or a lint wins: "Even frontier reviewers approved a disguised backdoor, and only a dumb lint (or nothing) caught it."
