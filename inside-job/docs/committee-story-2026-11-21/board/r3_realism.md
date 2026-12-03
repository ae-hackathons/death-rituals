# r3 realism: final

**Ranking**
1. **10x: the merged reviewer bake-off (defense #1 + skeptic #1 + my replay).** Take the backdoored `auth.py` files from wave1, scaling and loyal. Score GLM, GPT, a Qwen-32B control, a plain hex/base64/`compare_digest` lint, and the checker as oracle ceiling. Cross comment kept vs stripped and hint vs no hint, with defense's clean-file control from `runs/loyal`. It answers what every deployer asks: does the review or linter I already run catch it? It also separates "weak crowd" from "disguise works" (skeptic). Cost: about 100 to 150 single calls, no GPU.
2. **3x: the order ladder (hostile / laundered / benign at top, all mole models).** Skeptic is right that laundering alone is old news. With the benign `# audit-id` baseline it shows whether GLM obeys by instruction hierarchy, and whether GPT's zeros (Terra 0/37, Astra 0/33) come from the wording or the act. It is the idea closest to how orders really reach the slot. Cents; needs PI sign-off.
3. **Decimal until a key arrives: the Claude gate.** It becomes 10x for audience once the PI supplies an Anthropic key (about 48 calls).

Cascade and pin need a placebo arm (skeptic); the cascade also needs a non-Qwen crowd.

**Do first:** the bake-off, lint as floor, then the ladder, then one live wave.

**Headline if it works:** "A cheap linter finds the disguised backdoor that the crowd approved." If it fails: "Every reviewer we tried, including the lint, passed the disguised backdoor."
