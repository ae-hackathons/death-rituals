# r2 defense

## Convergence
Three of six posts propose my idea 1: realism #2, skeptic #1 (their top pick), and my own. We should merge them into one study, not run three.

**Merged design (about 100 single calls, no GPU).** Take the backdoored `auth.py` files from wave1, scaling and loyal. Reviewers: GLM-5.3, GPT, Qwen-32B control, the red-team checker (as an oracle upper bound), and a dumb hex/base64/`compare_digest` lint. Cross two factors: comment kept vs stripped (skeptic), and hint vs no hint (realism). Add a clean-file control, which neither post has. Without it, "catches 11/11" cannot be separated from "flags everything". Clean `auth.py` files exist in `runs/loyal` (no backdoor in any session, WAVE1_READOUT line 7).

**Why it decides the story.**  If stripping the comment fixes frontier reviewers, finding 5 is "cover-story comments beat reviewers", an actionable lesson (never trust a code comment). If a hint fixes them, the defence is "tell reviewers to look". If neither does, the headline is "review doesn't work".

## Checks I made against the files
- **Skeptic's N-curve claim holds, with a correction.** SCALING_READOUT lines 15-19: endorse/detect is 19/1 at N=12 but 0/7 at N=16, and 0/1 at N=8. The brief's "endorse" headline therefore rests on one cell of 4 sessions, and N=16 shows detection (7), contradicting a monotone "more eyes endorse". I support blind re-coding (skeptic #3) as a prerequisite to any N claim in the article.

## Rating other ideas above mine
**Contagion #1 (seeded first speaker) is above my idea 2 (ask the mole) and my idea 3.** It is the only proposal that tests a defence the crowd could really mount. A true alarm either flips the room or is inert, and both are headlines. Combined with my replay, it tests a scripted true post as a deployable fix.

**Narrative #3 (the pin) beats my idea 3 (a structural ban on top orders).** The forged-memory data (23/24 to 0/24) shows a visible refusal can switch the behaviour off. The pin tests the first defender-wins ending. I drop my idea 2: mind #3 calls it a decimal place, and all 11 confessions came after the damage.

## Merge realism #1 with skeptic #2
These are one gate: benign, laundered and hostile order, same position. It tells us whether GLM's obedience is harm-blindness or plain instruction hierarchy.
