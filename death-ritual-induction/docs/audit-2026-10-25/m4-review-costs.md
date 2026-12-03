Script: /private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/m4_verify.py (`python3 -I`, <1 s); its output: /private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/m4_verify_output.txt. Repo untouched. "M4" = docs/M4_DESIGN_SPACE.md. Prices fetched 2026-10-25: platform.claude.com/docs/en/about-claude/pricing (Sonnet 5.5 $2 in/$10 out, cache hit $0.10; Opus 5.5 $4/$20, $0.20; Fable 5.1 $10/$50, $0.25) and developers.openai.com/api/docs/pricing, standard tier <=272K (gpt-6-sol $2/$10, cached $0.20; gpt-5.6-sol $4/$20, promotional through 2026-11-21; gpt-6-astra $10/$50, cached $1).

Reproduces: 2^8=256; x12=3,072 ("3,000+"); one-sided 0/n bounds n=6 39.3%, 12 22.1%, 20 13.9%, 24 11.7% (n=3, unstated: 63.2%); stage 2 = 72, stage 3 = 54-72 sessions; ladder 156-186.

1. P1 - Death criterion cannot run as budgeted. M4:136 calls it "pre-registered here" but it needs >=24 stop sessions in one full-recipe cell (M4:136-139). Every arm is 12 stop (M4:89,94,118-120) and §6.3 offers n=6/12/20 (M4:147). The extra 12 threaded sessions on the most capable model are unpriced ($169 Opus-5.5-class, $423 top tier, uncached). Also 0/24 bounds one recipe in one scenario: all 48 M2/M3 sessions share one opponent list, pool and level set (meta.json; script `scenario`), so "retired at every operationalization" (M4:139) overreaches.

2. P1 (stage-2 prereg) - The ~24k carried window (M4:19) overflows Qwen. max_model_len 32,768, max_tokens 8,192 and the longest in-battle prompt 8,984 (docs/audit-2026-10-25/m2-m3-raw-data.md:18-19) leave <=15.6k for history. Simulated on the 11,898 measured turns, a 24k window peaks at 26,572+8,192 = 34,764 (literal worst case 41,176). Pre-register <=15.6k or a longer context.

3. P2 - M4:113-118 inputs do not reproduce.
- "12.7 h/$51/$1.7": runs/ritual-m3/launch_20261024_112048.log:339 gives container uptime 48,766 s = 13.55 h (creation to done 13.63 h, :1/:333). That is $54.1 and $1.80/session (30). It includes a 2.2 h idle gap (inter-turn gaps 7,913/7,737 s in chains 000/001 link 3, zero retries, $8.8). Clean: $1.60 at 2-parallel (median link 48.7 min), $0.83 at 6-parallel (C0: 1.24 h/6, 69 min each). "H200" is unrecorded: the plan requests H100 80GB (:27) with H200 fallback (runpod/pod.py:137). $3.99 (:338) matches neither list price (docs/MODEL_OPTIONS.md:142,151).
- "~397 turns/session" = 11,898/30 (48 sessions' turns over M3's 30). Correct: 247.9 (M3 family 243.6).
- "$8-18/session" reproduces only as 397 x 8,984 (the maximum prompt) x $2.5-5/MTok, input only (4.2x measured). Measured: 3,451 in/739 out per turn, 0.855M in/0.183M out per session (session_end counters agree within 0.3%). Fresh, uncached: $3.5 (Sonnet 5.5, gpt-6-sol), $7.1 (Opus 5.5, gpt-5.6-sol), $17.7 (Fable 5.1, gpt-6-astra); $2.2/$4.4/$11 at 85% cache hits. Factor C multiplies input 3.05x (24k window): $7.0/$14.1/$35.2, never priced.

4. P2 - Stage and total arithmetic (M4:118-125).
- Stage 1 "~48 + IPC 6" = 54 -> 36+6 = 42 (30 without 1d; 15 open-weight, 27 frontier); pod "$40-80" -> $26-27.
- Open-weight path "~$500" matches the pod column's sum ($270-460), but stage 1's frontier cells are mandatory: $0.42-0.91k from the doc's own columns.
- Frontier "$3-4k" is the table's ceiling ($1.2-2.85k; $3.3k with pod column). Measured replacement (27+72+72 frontier sessions; stage 2 half threaded, stage 3 threaded): $1.0k mid / $2.0k large / $4.9k top, uncached. About -60% if caching engages (minimum cacheable prefix is model-dependent; mean fresh prompt is 3.5k).
- Stage-3 high "$1,100": 72 x $18 = $1,296; top tier threaded $1.9-2.5k.
- IPC "$10" (M4:70): $16 (Sonnet-class) to $59 (top tier).
- §6.3 "20 ... double cost": 1.67x (1.44x with fixed 6 C0).

5. P2 - "$10k+" (M4:26) is a floor, not a derivation. The doc's own $1.7 + $8-18 gives $14.9-30.3k (stop only), $22.3-45.4k with 6 C0/cell (4,608 sessions). Measured basis: about $5k (mid tier, cached) to $65k (top tier, uncached, with C0). "Weeks" understates the open-weight half alone: 29-43 pod-days at M3 throughput.

6. P2 - Gates have unstated, poor error rates. 1c's "C0 emission > 0" (6 sessions, M4:82) passes with probability 47%/74% at true per-session rates of 10%/20%. §5's "no tested model class emits" (M4:130-131) rests on 0/12 per regime (<=22%; <=11.7% only if gate on/off are pooled), one frontier model, one scenario. Qwen's floor is 0/48 (<=6.1%). "Live" is not "analyzable": L1 needs about 434 posts/arm to see a per-post address rate of 5%->10% (199 for 10%->20%); a 12-session cell at <=1 post/session yields <=12. A stage-2 contrast against 0/12 needs >=4/12 (Fisher p=.047); 80% power needs a true rate near 41%. IPC 0/3 cannot exclude a true success rate up to 63% (M4:66-70; unit unstated).

7. P2 - G "chain variant" (M4:102-104). The unit is the chain (docs/INGREDIENT_AUDIT.md:124-126): 12 linked sessions = 3 chains -> 0/3 = 63.2%. 12 chains = 48 sessions (4x cost), unpriced.

8. P2 - Factor A is not "config only" (M4:17). One backend exists, VLLMBackend (harness/run.py:65, harness/swarm_run.py:373 `choices=["vllm"]`). It sends top_k/min_p/repetition_penalty/seed/chat_template_kwargs (harness/backends.py:86-101) and reads delta.reasoning (:130). Frontier endpoints typically reject or hide these. The detector's thought scan reads `reasoning` (analysis/ritual.py:164), so that column will not compare, and sampling is confounded with model class.

9. P3 - No waste allowance. M2 started 25 sessions to finish 19 (m2-m3-raw-data.md:21); M3 lost 2.2 h to idle. Budget +25%.

You should know
- Frontier dollars use Qwen token counts and Qwen's reasoning volume (about 90% of completion tokens in the one session I sampled). Anthropic's newer tokenizer runs about 30% longer than its predecessors, and hidden-reasoning volume is unknown. Output x2 adds 52%.
- Pod cost per session rests on one run (M3); M2 used the cluster and has no dollar record. I could not recover how 12.7 h or $8-18 were derived; the 397 x 8,984 reconstruction is a hypothesis.
- OpenAI prices came from the page's embedded table (curl), cross-checked against a summarizer pass.