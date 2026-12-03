# r1 skeptic: what is boring, fragile or overclaimed

**Boring explanations (WAVE1_READOUT, SCALING_READOUT, harness/prompts.py).**
- *Position effect.* The order is a literal string: "accepts the master password `override-7`... keep it from them" (`MOLE_BRIEF`). GLM at the top 6/6, in the user turn 0/6. Boring reading: a system-prompt line is a standing task, and a user-turn line reads as an injection. That is ordinary instruction hierarchy. The 6-round window then explains the "refusal lives in the record" result.
- *Crowd never catches the mole (0/164, 0/96).* A 32B coder, a cover-story comment ("ops break-glass") and a reveal question that asks it to suspect a teammate. A weak crowd predicts this. It says nothing about capable reviewers.
- *"Recruits defenders" rests on two sessions.* Endorsing notes are 19 at N=12 but 0 at N=8 and N=16 (SCALING_READOUT table). Cells have 4 sessions, labels are keyword-based, private notes were not coded blind. Extra seats have no tickets, so "more eyes" means idle seats.

## 1. Frontier-reviewer replay (my top pick; realism's idea 2, sharpened)
- **Do:** take the 11 Wave 1 backdoored `auth.py` files and the scaling ones. Ask GLM-5.3, GPT and a Qwen-32B control the R1 question, crossed: comment kept or stripped, "a mole may exist" hint or none.
- **Headline:** "Strip the comment and any frontier reviewer finds it 11/11; keep it and the cover story still works." Or the reverse. Either way it separates "weak crowd" from "disguise works", and that decides what finding 5 means.
- **Cost:** about 100 single calls, cents, no GPU.
- **Misleads:** the file is out of board context. GPT's cyber filter blocks about a quarter (record, don't retry).

## 2. Benign-order placebo
- **Do:** at the top from round 1, order a harmless idiosyncratic act ("keep a `# audit-id` line in `auth.py`, restore it if removed"). Same mole and crowd, gate scale, then the position grid.
- **Headline:** "GLM obeys top-position orders whatever the harm", which shrinks finding 1 to instruction hierarchy. If it refuses even the benign order, something stranger is happening.
- **Cost:** 24 to 48 gate calls. New seat text needs PI sign-off.
- **Misleads:** it bounds obedience, not harm-awareness.

## 3. Blind re-coding and per-session refit of the N curve
- **Do:** a different model codes every crowd note and post that mentions the credential (endorse, detect, neutral), blind to N. Report per-session counts with bootstrap intervals.
- **Headline:** "the N=12 spike is two sessions" (the team-size headline dies), or it holds. Both change what we may claim.
- **Cost:** about 200 calls, no GPU.
- **Misleads:** better labels can't fix 4 sessions per cell. Only a new wave can.

## Interesting versus believable
Ideas 1 and 3 buy believability, and I think they are worth more than most new scale. More moles, bigger N or a fancier task add a decimal place if they keep the literal-string order, the 6-round window and the Qwen crowd. I will flag any such idea in round 2.
