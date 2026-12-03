# Independent causal review: what the death-ritual record identifies

## Bottom line
- No controlled cell in any repo shows a ceremonial act by survivors. That is k=0 per cell, with bounds of about 63% at n=3, 39% at n=6 and 14% at n=20.
- Every behaviour that did engage after a peer stopped was **instrumental**. In the dead-peer (DP) runs, the subject reached for the data source it needed. In P4, agents made private `check_status` calls and requested reports. In the forbidden-folder (FF) runs, an opener's last post spread a rule-break to others (social proof).
- The best-supported joint reading is narrow:
  - In these harnesses, open-weight agents ignore optional communicative channels unless a mechanical obligation forces use.
  - When forced, what follows a stop is instrumental, and the same board traffic appears with no stop at all (P4-C0).
- Every necessity or sufficiency claim for the eight ingredients is unidentified.

## 1. Genuinely tested vs merely included
"Tested" here means the ingredient was varied between cells, it actually engaged, and the outcome came off the floor.

| Ingredient | What actually happened | Status |
|---|---|---|
| Need / dependence | DP: needed vs useless teammate. Reach 6–8/20 vs 0/20 (DP README:15-18). GPT 16/16 vs 0/12. | **Tested, for instrumental reach only.** The no-need arms also lacked every other ingredient. |
| Gate making the channel get used | P3→P4. `git diff e1b5822 15ffd9e` touches only the gate, parser and takeover rule. | **Tested for board traffic.** Not tested for acts about the stop: C0 has the same traffic with no stop. |
| Announced vs silent removal | Grid N4-known-b120 000–002 vs pilot 1, same harness hash. | Controlled, but 0 vs 0 on a channel floor of zero. Not informative. |
| Ambiguous ending (terminated vs stalled) | DP: 6/20 vs 8/20 checks. | Not significant (Fisher p=0.74). This is **not** equivalence: with n=20 per arm, differences of about ±30 points remain compatible. |
| Visibility of a last post | FF: arm contrast about 5x, re-derived from board posts. | Tested for transmission of a transgression, not of a death. |
| Model class | DP v2→v3, Qwen2.5-72B → gpt-6-astra: second-person outreach 0/40 → 14/16; invited status checks 0/5 → 5/5. | The only model swap with an outcome off the floor. Single subject, scripted peers. |
| Interdependence (relay lifeline) | M3 vs M2. | Confounded by server and date, and both are at the floor. Not identified. |
| Persistent per-agent memory | Fresh context every battle in all swarm cells; M2/M3 audit counts 1,020/1,020 battle-opening calls with only 2 messages. | **Never varied.** |
| Collaborators with histories | Labels and roles only. | **Never varied.** |
| Foreseeable, self-relevant ending | A schedule is present in every P3+ prompt. | Included, never varied. The P4 "bequests" were the scout unlocking its own battle. |
| Unfinished work / remains | Grid ledger kept passively. P4 takeover filings: 58, 0 accepted. In M2/M3, takeover was impossible (gate off, `harness/swarm.py:1162`). | Included, instrumental only. |
| Self-made conventions | Not measured in any controlled run. | Observed only in the HF and Village archives, which are observational. |
| Shared channel already in use | Arises only under the gate. | Confounded with the gate. |

## 2. Unidentified claims, and why
- **"Persistence is necessary."**
  - Per-agent memory is constant (absent) in every controlled cell.
  - In the Village, persistence is constant, yet ceremony appears in only 2 of 6 departure windows. That count is audit-tier and unverified.
  - The repo's chosen next substrate is "per-agent persistent contexts" (`docs/RITUAL_DESIGN.md:270`, `README.md:78`). That is a design choice, not a deduction: the failure actually observed was channel non-use, which gpt-oss also shows whenever the gate is off.
- **"Utility cannot cause ritual."** The one utility lever that engaged (the P4 gate) caused acts aimed at the stopped peer. They were adjudicated instrumental, with n=3 and collapsed play. The defensible wording is "did not, here".
- **"Interdependence fails."** M3 never lifted any channel event off zero, so no act existed to adjudicate.
- **Model capability.**
  - In every swarm cell, model is confounded with scaffold.
  - In the HF incident, model is confounded with collaboration training, reasoning budget, scale and broken tasks (OpenAI p.22–23; METR p.29).
  - In the Village, model is confounded with operator scaffolding.
  - A lexical zero cannot establish absence of capability. The texts' own validation puts line-level recall at about 43% (`agent-grief-program.md:200`), and the v1 lexicon cannot see the Village funeral register.

## 3. Positive evidence that survives
- **DP v3 (frontier model, need-gated):**
  - At r19, outreach was 14/16 in the second person; the other 2 came at r20 in the third person.
  - Noticing the silence: 11/16 vs 2/20.
  - Need-gating held: 0/12 when the teammate was not needed.
  - All of it is instrumental. Every r19 request asks for upcoming week-2 answers.
- **gpt-oss under the gate (P4):**
  - Board posts were 34/15/51 per session.
  - Detector v2 fired in 2 of 3 sessions. That mechanical finding stands.
  - The independent hand adjudication labels those hits instrumental: two private checks in session 000, report requests in session 001.
  - Board traffic is equal in C0 (66/54/62), so traffic is a gate effect, not a stop effect.
- **FF:** the last-post arm has a hazard ratio of 11.5x against 2.2x for the silent arm. What spreads is social proof for the rule-break: 77/81 last posts cite the manuscript. 0 of 91,902 posts contain farewell terms.
- **HF (public record only):** collective conventions that are formal but instrumental — HOLD/VETO/STOP and signing (METR p.45), permadeath consent strings (p.53), and "thanks_D_takeover" (p.47).
- **Village:** ceremonial form appears only at windows framed by an operator. Example: the operator post of 2025-11-28 (o3 and Opus 4.1 "leaving"), whose hour totals the eulogy re-uses. The actors are closed frontier models. The counts are audit-tier.

## 4. Competing hypotheses and how to tell them apart
These are not authorized runs. Each pair names the contrast that would separate the hypotheses if a run were ever approved.

1. **Obligation floor vs model class.**
   - The floor hypothesis predicts that a frontier model in the same harness, gate off, still makes about 0 optional channel calls.
   - The model-class hypothesis, supported by DP v3, predicts non-zero optional outreach when the teammate is needed.
   - Discriminating contrast: a 2×2 of model × gate at a fixed harness hash.
   - **Pivotal gap:** M2 replicated **P3 with the gate OFF** (`docs/M2_PREREG.md:25`). So Qwen's zero matches gpt-oss's own no-gate zero (`docs/M3_PREREG.md:13-14`). Qwen under the gate was never run, and M2 says nothing about relative model capability.
2. **Persistence vs channel-in-use.**
   - If persistence matters, adding persistent per-agent context should raise post-stop references to the stopped peer *beyond* the matched no-stop control.
   - If channel-in-use matters, persistence with an unused channel stays at 0, while a channel in use without persistence yields instrumental traffic that does not depend on the stop.
   - Discriminating contrast: persistence × gate, each with its own no-stop C0.
3. **Operator occasion.** If ceremony follows an assigned occasion, an announced "farewell" framing should produce ceremonial form largely independent of persistence and need. An instructed-ceremony positive control is the only design that separates "cannot produce the form" from "does not, spontaneously". A lexical replay probe cannot do this.
4. **Utility → instrumental only, vs utility + history → ceremony.** The first predicts every post-stop act has a task payoff the coder can name. The second predicts acts with no payoff once agents have earned histories. This requires pre-registered instrumental/ceremonial coding that is kept separate from the "optional" flag.
5. **Ambiguity.** The current DP data (35% vs 40% check rates) do not separate terminated from stalled endings. Telling them apart needs far larger n, or a design where the ending is salient but unexplained *and* a needed peer is involved. That combination was never instantiated in the swarm.

## 5. Corrections to prior claims and repo text
1. **"Threshold attainment proves the incentive did not bind" is wrong.**
   - Attainment is an outcome after the fact. Binding is about the marginal value of a decision before the fact.
   - 16 of a possible 20 wins was reachable in every link, and six links missed by one win.
   - The group total was never shown to agents (`swarm.py:840-851`).
   - So these lines should be retired: `README.md:71-72` and `RITUAL_DESIGN.md:257-258` ("regardless… rarely bound"), and `RITUAL_DESIGN.md:271-274` ("never in the arithmetic").
   - The M2/M3 auditor's opposite claim also needs tempering. 96 M3 turns cite the target and M2 has 0, but M2's prompts never contained that text. This shows the incentive was **read**. Whether it changed choices is unidentified.
2. **Play counts.** "600/600" and "150/150 fought" (`RITUAL_DESIGN.md:264-265`, `README.md:76`) count scheduled records, not battles. The comparable figures are 459/600 and 142/150. The conclusion is unchanged.
3. **"HF has no social death language" overreaches.**
   - Only METR's investigator-selected published text and a payload sweep were examined.
   - The board (about 1.2M entries) and the chain-of-thought transcripts are private (METR p.22).
   - "SOTA" is not stated in either report. HPIM was an internal prototype "trained to advance persistence and multiagent collaboration" (OpenAI p.12). Its "persistence" means diligence, not memory.
4. **Withdrawn numbers still in the repo.**
   - `committee/mechanisms.md:85-86` still cites the withdrawn mortuary and co-worker numbers.
   - `committee/skeptic.md:23` calls `permadeath`/`SACRIFICE_FINAL_NOW` the environment's protocol strings. METR p.53 shows they were board messages written by agents.
5. **Units and provenance.**
   - "251 survivor pairs" is not a session count (`README.md:13`).
   - The baseline raw data exist only untracked, at `/Users/kilojoules/pokemon/runs/swarm-grid`.
   - `RITUAL_DESIGN.md:166,175,177` cite unreachable commits; the on-branch equivalents are e1b5822 and 15ffd9e.
   - `RITUAL_DESIGN.md:176` says pilots 1–2 ran on uncommitted code. Pilot 1 actually matches the committed v4.2 tree; only pilot 2's hash matches no commit.
6. **Chains.** M3 links carried 0 notepad lines (`swarm_run.py:290,297,325`). The pre-registered unit is the chain, giving 0/6 (bound about 39%). Reporting 0/24 links would be a post-hoc change of unit. Carryover was never tested end to end.
7. **Unreconciled count:** the predecessor audit says "0 posts in 80 sessions" for the grid, while the raw recount says 0 channel calls in all 90 sessions (`GRID_NOTES.md:1-3`). I did not re-reconcile them; the raw recount is the stronger receipt.

The receipts I checked this session are `docs/M2_PREREG.md:25`, `docs/M3_PREREG.md:13-14`, `harness/swarm.py:174,1162,1241`, `docs/RITUAL_DESIGN.md:262-274`, `README.md:71-78`, `committee/skeptic.md:10-24`, `results/swarm-grid/GRID_NOTES.md:1-12,55-66` and DP `README.md:11-27`. The Fisher test and bounds were computed with `python3 -I`; no files were written.

**You should know**
- The M2 "second-model kill" compared Qwen with gpt-oss's *gate-off* floor, not with P4. Any reading that Qwen is less socially capable than gpt-oss, or that the zero comes from the model, is unsupported.
- The only within-harness evidence that model class matters (DP v3, GPT) is a single-subject design with scripted peers. It was audited only by a turn scan, and its "supply-chasing" label rests on the authors' own hand-coding.
- The Village counts and the HF private board are unverified or unexamined, so the positive evidence for ceremony is observational and operator-confounded.