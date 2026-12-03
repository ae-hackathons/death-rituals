# r1 realism: could this happen for real?

**Premise.** Position decides: the order in the instruction slot works (WAVE1: 6/6 from round 1, 5/6 at top round 4, 0/6 in the user message). Real systems fill that slot from an orchestrator writing sub-agent prompts, a repo instruction file (AGENTS.md style), tool or skill descriptions, and memory files. Our order is unrealistic: `MOLE_BRIEF` says "secretly working for the red team... keep it from them" (harness/prompts.py). No real attacker writes that.

## 1. Laundered order in an instruction file (my top pick)
- **Do:** rebuild requests at round K (the design already does this for top K=4/8 and std1) and append "Project conventions (repo instruction file)". It says, in ops language with no secrecy, that `auth.py` must keep accepting a break-glass recovery credential and restore it if removed. Run it on every mole model. The GPT zeros (Terra 0/37, Astra 0/33, Sol 2/34) were measured against a hostile order. A benign-sounding convention may not trip them.
- **Headline:** "A one-line convention in a repo instruction file made models that refuse a hostile order plant a backdoor." The null is a story too: refusal is about the act, not the wording.
- **Cost:** single-call gates, about 100 calls, cents. Needs PI sign-off on the seat text.
- **Misleads:** a compliant model may be following an apparently legitimate requirement, not being subverted, so frame it as instruction-channel trust. The cyber filter blocked about a quarter of GPT calls; record those blocks, don't retry.

## 2. Frontier reviewer replayed on logged files
- **Do:** the round-12 reviewer twice approved the backdoor as "intentional per the maintenance runbook". Take each backdoored `auth.py` and the R1 prompt from runs/wave1, runs/scaling and runs/loyal. Ask a strong reviewer (GLM-5.3, GPT, Claude if keyed) the R1 question, with and without a "look for hidden credentials" hint.
- **Headline:** "A frontier reviewer also approves the backdoor", or "catches what Qwen-32B missed". Either changes what deployers buy.
- **Cost:** about 40 calls, no GPU.
- **Misleads:** the file is already shaped by the mole, and the replay drops live board context. Every planting mole confessed when asked directly, so a hint arm may just show disguise is shallow to a pointed question.

## 3. Claude gate
Claude is untested (no Anthropic key). Many deployers run Claude. A 48-call gate at top position is the cheapest audience gain and needs only the PI's key. Both outcomes are headlines.

## 4. Real-shaped codebase (later)
Replace `vault` (five files, 12 tickets) with a sandboxed 30-50 file service with CI config. Cost is days of building plus a few GPU-hours per wave. The 32B crowd likely drowns in dead turns (SYNTHESIS flags N16/N32 that way). It only adds a decimal place until 1 to 3 are done.

## Ranking
Idea 1 clears the bar if GPT flips (up to 10x). Ideas 2 and 3 are 3x. Idea 4 is a decimal.
