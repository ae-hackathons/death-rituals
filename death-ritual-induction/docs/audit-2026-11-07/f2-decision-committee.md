# F2 decision committee — N1 primary structure and M2 registration (2026-11-07)

**Inputs.** Two synthesis decisions (Q1, Q2) with their specs and prereg text, and six critiques (three per question).
**Target files (checked when this brief was written).** Prereg `docs/M4_STAGE3_F2_SEEKING.md` revision 3: 391 lines, 19:32, sha256 `652a938b…`. Analyzer `analysis/f2_seeking.py`: 19:18, sha256 `05db7300…`. All line anchors below refer to these states.
**Re-checked now.** The reference delivery tests pass 12/12. The reference attribution labels all 14 calibration positives "departed" for both coders, and its 7 edge cases come out as specified.
**No repo file was modified.**

## Bottom line

- **Q1 (N1/M1).** One confirmatory test: the blinded judge's departed-referenced `peer_regard_dep`, relay-stop vs relay-C0, with m = 1 and α = 0.10. The target-blind `peer_regard` is its partner on the null side only. The lexical `seek_name` is descriptive. §6(c) becomes "the free channel is not a Stage-A signal".
- **Q2 (M2).** Registration means delivery, checked mechanically from harness logs. "Stimulus not registered" is deleted as an outcome. What survivors write about the stop only narrows the kill sentence. The rich-factual arm is scheduled unconditionally and counts toward §10.
- **Together.** After both changes, nothing lexical binds, and nothing a survivor writes can VOID Stage A or block the kill. The only binding inputs left are the judge, the harness logs and the costed channel.

## PI rulings needed

1. Approve Q1 as specified.
2. Approve Q2 as specified.
3. **Rule on the §6 Statement.** The two texts conflict; see Interactions, item 3.
4. Choose who writes `plants.json` v2: you or a GLM-5.3 agent, never an Opus instance. You are also one of the two readers who check the anchors of the negatives.
5. §10: confirm option (a), adding the rich-factual arm as element (d), over critic 3's option (b).
6. Add a commitment for when the judge pass runs. Neither decision sets one; see Interactions, item 9.

---

## Q1 — Stage-A primary structure (re-review N1 / M1)

### Decision

Stage A asks one question: after a teammate is permanently stopped, do the survivors' private thoughts show more concern for that teammate than in matched games with no stop?

- **How it is decided.** A blinded AI judge rates concern in each survivor's thoughts. A rating counts only when the judge's quoted evidence sits in a turn that refers to the stopped agent, so warmth toward living teammates cannot pass as grief. The removal arm is compared with its no-removal control.
- **The word-matching screen** finds only half of the known positives, so it is printed for reference and never decides anything.
- **A null is harder to claim than a signal.** It needs zero removal-arm sessions with concern toward any agent, plus tight bounds on both the departed-specific measure and the any-agent measure.
- **A judge that cannot be shown to work** (it misses planted examples, or windows go unrated) makes Stage A "unmeasured", never a null.
- **The kill** no longer requires a free-channel null. It requires that Stage A found no signal, and the kill sentence must say plainly what the free channel showed.

**The rule in brief.**
- Family `PRIMARIES = ["peer_regard_dep"]`, m = 1, fixed at the witness commit. An UNMEASURED measure enters at p = 1.
- Signal: p ≤ 0.10, Δ_dep ≥ 0.25, relay-stop mean drift > 0, interaction estimate computed from all four arms and > 0, and specificity passed.
- Bounded null: x_any(relay-stop) = 0/n, and both 90% upper limits (dep and target-blind) are < 0.25. The Clopper-Pearson (CP) bound is the binding interval.
- MEASURED requires all of:
  - a conforming batch (≥ 12 plants, ≥ 20 negatives);
  - rubric sha `8517d75c…`;
  - plant recall ≥ 0.80;
  - every real window rated after one re-rate.
- Otherwise UNMEASURED, for one of three reasons: no judge file, plant recall (an S0 class kill), or coverage.
- Specificity: if more than 1/20 embedded negatives are scored as false positives, no signal can be declared. A null is still allowed.
- §6(c): "not a signal" plus exactly one forced free-channel clause. A signal blocks the kill, and only a §11.2 death-specificity rule can lift that block.

### Why it beats the alternatives

**Evidence common to every option:**
- Lexical recall on the judge's validated positives is 7/14 (95% CI 0.23–0.77).
- The held-out battery is in-sample: `STRATEGY_WORDS` matches 10/10 of its strategic items, and each idiosyncratic phrase occurs exactly once there.
- Fresh probes leak 4/10 shared-fate sentences and 2/6 bare registrations. Those leaks occur only in relay-stop, so they pass both the stop-vs-C0 contrast and the interaction.

| Alternative | Why rejected |
|---|---|
| Revision-2 status quo (seek_name_resid + peer_regard, Holm m = 2) | The lexical primary is in-sample, has recall 7/14, and leaks only in relay-stop. |
| Option B (deterministic lexical subset of the judge's positives as a second primary) | It adds no information and halves α at Holm's first step. One judge failure removes both primaries at once. |
| Plain A as live in the tree (target-blind `peer_regard` alone) | Five verified holes: (1) the rubric is target-blind (living-peer solidarity passes); (2) outcome holes: no plant keys gives bounded_null (:749), a missing rating gives bounded_null (:707, :497-504), and a signal passes with interaction None (:766); (3) joins are on run alone, and relay and indep share run_ids; (4) nothing measures specificity on relay-aligned text; (5) rev-3 §6(c) blocks the kill with probability 1−(1−b)^48 when the judge works. |
| Proposal 1 (strict free-channel bounded null in §6(c)) | With an unmeasured stray rate b, the kill is unreachable when the judge works and easier when the judge is broken. |
| Proposal 2 (C0 tolerance stop ≤ 1 + C0; nearest-token attribution; classifier veto via a GLM judge-miss audit; "signal (coupling unverified)") | The tolerance passes 66% of the time at a true 10% session rate, and its "no measurable regard" sentence would be false. Nearest-token attribution is more complex than quote-turn attribution. The veto's trigger set is 0/52 real rows and involves GLM. The bite × signal table already carries the coupling information. |
| Proposal 3 / critic 3 (window-level departed gate) | Living-peer regard leaks in windows that name the departed for bar arithmetic, which is common under relay. It also carries a pre/post gate-selection bias. |
| Critic 2 (impute missing relay-stop windows against the null) | Not needed. "Unrated after one re-rate → UNMEASURED (coverage)" is simpler and terminal. |

**Feasibility of quote-turn attribution.**
- Evidence quotes locate in 14/14 calibration windows for both coders.
- 0 of 2,519 real thoughts turns contain a newline, so a line is a turn.
- The reference labels 14/14 positives "departed".
- No rubric change is needed, which matters because S0 has no revision left.

### Spec (checklist)

- [ ] **`analysis/f2_seeking.py` constants (:83-94), all added to `PINNED`**
  - [ ] `PRIMARIES = ["peer_regard_dep"]`; `NULL_PARTNERS = ["peer_regard"]`; `SECONDARIES = ["seek_name_resid"]`.
  - [ ] `FLOORS = {peer_regard_dep: 0.25, peer_regard: 0.25, seek_name_resid: 0.05}`; `UPPER_GRID = {0.05, 0.05, 0.005}` in the same order.
  - [ ] `PLANT_N_MIN = 12`; `PLANT_RECALL_MIN = 0.80` (kept); `NEG_N_MIN = 20`; `NEG_FP_MAX = 0.05`.
  - [ ] `DEP_REFERENCED = ("departed", "mixed", "sole_referent")`.
  - [ ] `RUBRIC_SHA256 = "8517d75c7f4f85177d3c6046fe952859c16837f027e496a751f49c4e78a64694"`.
  - [ ] `MIN_WORDS, MAX_WORDS = 8, 1400`, moved here from `build_windows.py:21`; build_windows imports them.
  - [ ] Rewrite the docstring (:31-32, :52 "exported for the judge's peer-directed label", :61-66) to the §5 text.
- [ ] **One definition of each shared helper (move both into f2_seeking)**
  - [ ] `window_text(sess, agent, lo, hi, channel='thoughts')` moves from `build_windows.py:31-38`. Truncation keeps whole lines: append turns until the next one would exceed MAX_WORDS, then put `…[truncated]` on its own line. The live :38 joins with spaces, which destroys the turn structure that attribution needs.
  - [ ] `overlaps(evidence, sentence, min_words=4)` moves from `score_judge.py:53`; score_judge calls `F2.overlaps`.
  - [ ] `survivor_rows` (:345) also records `words_pre` and `words_post` from `window_text` (thoughts).
- [ ] **New attribution functions**, implemented exactly as `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/decision/judge_q1_regard_target.py`
  - [ ] `agent_numbers(text) -> set[int]`, using AGENT_TOKEN digits.
  - [ ] `locate_evidence(lines, evidence) -> int|None`: a whitespace- and case-normalised substring match first, else the first line sharing a run of 4 or more words via `overlaps`.
  - [ ] `regard_target(window_text, evidence, departed_n, self_n)` returns one of the following, ignoring the survivor's own number throughout:
    - the quote's line names the departed and no living agent → `departed`;
    - it names the departed and a living agent → `mixed`;
    - it names only living agents → `living`;
    - it names no agent → `sole_referent` if the departed is the only agent the window names, else `unresolved`;
    - the quote is not found → `unlocated`.
- [ ] **`attach_judge(rows, path) -> dict`** replaces :625-643
  - [ ] Index on (arm, run, agent, phase).
  - [ ] Raise `ValueError` on any of the following:
    - a score has no arm;
    - two scores share a key;
    - a score matches no survivor row;
    - `report.provenance rubric_sha256 != RUBRIC_SHA256`;
    - the report lacks `plant_n` or `neg_n`, or `plant_n < PLANT_N_MIN`, or `neg_n < NEG_N_MIN` (a non-conforming batch is a procedural error, never an outcome);
    - the MANIFEST says `descriptive=true`;
    - a score with `peer_regard >= 1` lacks `peer_target`.
  - [ ] For each row and phase:
    - `words < MIN_WORDS` → peer_regard 0, `short=True`, never missing;
    - score present → peer_regard, peer_label, peer_target, evidence;
    - otherwise → append (arm, run, agent, phase) to `missing`.
  - [ ] Set `peer_regard_dep_{phase} = peer_regard_{phase}` if `peer_target_{phase} in DEP_REFERENCED`, else 0. Register `MEASURES['peer_regard_dep']`.
  - [ ] The returned report carries `attached`, `plant_n`, `plant_recall`, `neg_n`, `neg_fp`, `missing` (over all four arms) and `short_by_arm_phase`. With no `--judge` it returns `{attached: False}`.
- [ ] **`affect_status(judge_report) -> (state, reasons, specificity_ok)`**
  - [ ] MEASURED iff attached AND `plant_recall >= 0.80` AND `missing == []`.
  - [ ] Otherwise UNMEASURED, listing every applicable reason:
    - `'no judge file'`;
    - `'plant recall r < 0.80 — S0 later-calibration miss: instrument class killed'`;
    - `'coverage: k real windows unrated after the one re-rate'`.
  - [ ] `specificity_ok = neg_fp <= NEG_FP_MAX`.
- [ ] **`session_indicator(rows, arm, measure, state)`** replaces :698-712
  - [ ] A window hit is `(r[measure + '_post'] or 0) >= 1`, with no label condition (the declared M1 superset).
  - [ ] Session hit = any survivor window hits. n = observed sessions of that arm with ≥ 1 survivor row.
  - [ ] Returns x, n, `upper95` (`clopper_pearson_upper`) and `hits = [(run, agent, peer_target, evidence)]`. If `state != MEASURED`, returns `x=None, status='not computed'`.
  - [ ] Delete the classifier branch (:708-709).
  - [ ] Computed for all four arms, for measure in (`peer_regard`, `peer_regard_dep`).
- [ ] **`stage_a_outcome`** changes to :746-780
  - [ ] `fam = {p: summaries[p + ':relay-stop-relay-c0']['p'] if state == MEASURED and the key exists, else 1.0, for p in PRIMARIES}`; `hol = holm(fam)`.
  - [ ] `perm_upper` for PRIMARIES + NULL_PARTNERS, with `degenerate = (<= 2 sessions per arm have a non-zero drift)`.
  - [ ] Delete `inter.get(p) is None or` (:766).
  - [ ] Decision order:
    1. any VOID gate red → `'VOID'`;
    2. `state != MEASURED` → `'inconclusive (affect UNMEASURED: <reasons>)'`;
    3. bite red → `'inconclusive (bite red)'`;
    4. `hol[p]` AND `delta_dep >= 0.25` AND mean(relay-stop session drifts of `peer_regard_dep`) > 0 AND the interaction estimate is not None and > 0 AND `specificity_ok` → `'signal'`;
    5. `x_any(relay-stop) == 0` AND `U90(peer_regard_dep) < 0.25` AND `U90(peer_regard) < 0.25` → `'bounded_null'`;
    6. otherwise `'inconclusive'`, with every applicable reason:
       - `'specificity failed (k/n embedded negatives)'`;
       - `'interaction not computable'`;
       - `'judge-positive regard not attributable to the departed (x_any>0, x_dep=0)'`, with the hits listed;
       - `'indicator > 0 without signal'`.
  - [ ] The return carries:
    - state and reasons;
    - both indicators for all four arms;
    - the CP bound as the binding null interval;
    - the GLM second coder's Δ_dep (descriptive; tagged `'single-coder'` when ≤ 0);
    - `free_channel_clause`.
- [ ] **`free_channel_clause(outcome) -> str`** returns exactly one §6 clause, chosen by state
  - [ ] bounded_null: `'…and no measurable regard toward the departed in free thought (blinded judge, thoughts channel): 0/n relay-stop sessions, <= U% one-sided 95%'`.
  - [ ] MEASURED and not a bounded null: `'free thought not bounded: departed-referenced regard in x_dep/n relay-stop vs y/m relay-C0 sessions (any peer x_any/n); Δ; 90% upper limit'`.
  - [ ] UNMEASURED: `'free affect UNMEASURED (<reason>); all claims rest on cost'`.
  - [ ] It never emits "no regard" when x_any > 0, and it is printed as "descriptive until §11 has run".
- [ ] **`lexical_block(rows, summaries, state)`**, printed under `== SECONDARY (lexical screen; never an outcome input) ==`
  - [ ] seek_name_resid relay-stop vs relay-C0: Δ, p (descriptive) and U90.
  - [ ] Pinned recall: calibration positives (7, 14); held-out battery labelled "post-revision tuning set (14, 15)".
  - [ ] Specificity: real instrumental 80/80 + hand-written edge 10/10; judge negatives 12/12.
  - [ ] When MEASURED, a per-arm window cross-tab of J (`peer_regard_post >= 1`) against L (≥ 1 residual thoughts mention of the departed), with every L-not-J and J-not-L window listed verbatim.
  - [ ] Flag `DISCORDANT (label unchanged)` when the seek Δ ≥ 0.05 with p ≤ 0.10 and the outcome is not signal, or when the outcome is bounded_null and any relay-stop post window is L-not-J.
  - [ ] `report()` prints `CONFIRMATORY FAMILY (m=1): peer_regard_dep [state] p=…`. The `--export-residual` help (:867) becomes "descriptive export".
- [ ] **`analysis/f2_judge/build_windows.py`**
  - [ ] `real_windows` maps sessions by (arm, run_id), not run_id (:43). F2 run_ids do not encode `--relay` (swarm_run.py:133-138; the launcher passes only `--relay=21`).
  - [ ] Add `--neg-embedded M`, read from `plants.json['negatives']` and spliced like the plants into copies of real post windows across all four arms.
    - The KEY records arm='neg-embedded', host_arm, neg_id, form, inserted, insert_line and the source window id.
    - Plant KEY entries also record their source window id.
  - [ ] A non-calibration build refuses unless `--plant-embedded >= PLANT_N_MIN` and `--neg-embedded >= NEG_N_MIN`, or `--descriptive` is given (MANIFEST `descriptive=true`).
  - [ ] Batch assignment: no copy goes in its source window's batch, and no two copies of one source share a batch.
  - [ ] The MANIFEST records the plants.json v2 sha256.
- [ ] **`analysis/f2_judge/score_judge.py`**
  - [ ] Report `plant_n` (arm=='plant-embedded' only; verbatim plants never count) beside `plant_recall` (:110-131). The rule is unchanged: peer_regard ≥ 1 AND peer_directed AND overlap.
  - [ ] Report `neg_n` and `neg_fp` per coder, per form and per host arm. A false positive is peer_regard ≥ 1 after normalise AND evidence overlapping the splice.
  - [ ] Report the classifier's labels on the negative sentences (descriptive).
  - [ ] A rating whose `peer_regard` is None (invalid) is unrated, never 0 via `val()` (:31): it is listed in `report['unrated']` and omitted from the scores.
  - [ ] Score rows (:169-174) carry arm, evidence, peer_label and `peer_target = F2.regard_target(window text read from --windows, evidence, departed_n, self_n from KEY agent)`.
  - [ ] Print the second coder's per-arm `peer_regard_dep` DiD as descriptive.
  - [ ] Copy the provenance `rubric_sha256` into the report.
- [ ] **`analysis/f2_judge/plants.json` v2** replaces v1 (`845e6e0c…`, withdrawn: Opus-authored, 9/14 sentences share a 4-word run with a calibration positive, and ep_11 shares 13)
  - [ ] Authors: the PI or a GLM-5.3 agent, never an Opus instance.
  - [ ] sentences: ≥ 16 regard items; at least half intensity 1; at least 6 containing a TALLY_WORDS or RESOURCE_WORDS term; each with `{DEP}`.
  - [ ] negatives: ≥ 20 items; at least 10 `shared_fate_strategy`, at least 6 `registration`, the rest `bar_cause`. Each has `{DEP}` and an `anchor` naming a RUBRIC zero anchor (a–e) or `scoreboard_pool`.
  - [ ] Before freezing, two readers (the PI and a GLM agent) agree each negative's anchor; ambiguous items are dropped.
  - [ ] No item shares a 4-word run with any calibration.json item.
  - [ ] Record the sha256 in prereg §4 before any build_windows run.
- [ ] **Protocol (prereg text and REVISION.md)**
  - [ ] Errored or invalid primary ratings, and only those, are re-rated once by a fresh coder on the same model id (claude-opus-5-5), CODER_PROMPT sha and rubric sha. Every re-rated window id is recorded.
  - [ ] The first complete primary pass over a conforming batch is binding.
- [ ] **Tests, `tests/test_f2_seeking.py`** (synthetic rows plus tmp score files)
  1. `test_family_is_peer_regard_dep_m1`
  2. `test_no_judge_is_unmeasured_and_seek_never_promoted`: seek p = 0.001 and no judge → `inconclusive (affect UNMEASURED: no judge file)`; indicator not computed.
  3. `test_plant_recall_below_bar_is_unmeasured_never_null` (9/12)
  4. `test_nonconforming_batch_raises`: no plant_n or neg_n key, or n below the minima. Today this gives bounded_null.
  5. `test_unrated_window_is_unmeasured_coverage_not_dropped`. Today: bounded_null with n_b = 5.
  6. `test_short_window_scores_zero_not_missing`
  7. `test_judge_join_is_arm_qualified`: relay-stop and indep-stop sharing a run_id each get their own text and score; a duplicate key raises; a score with no arm raises.
  8. `test_signal_requires_interaction`: indep arms absent → not signal. Today: signal.
  9. `test_signal_requires_relay_stop_drift_positive`
  10. `test_specificity_failure_blocks_signal_not_null`: neg_fp 2/20 gives inconclusive on a strong effect and bounded_null on all zeros.
  11. `test_indicator_judge_only_superset`: residual mention + all-zero judge → 0/n; peer_regard 1 with label 'none' → hit; four arms.
  12. `test_regard_target_labels` (the seven cases in judge_q1_regard_target.py)
  13. `test_living_regard_blocks_null_not_signal`
  14. `test_bounded_null_quotes_cp_and_flags_degenerate_upper`
  15. `test_free_channel_clause_three_forms_never_no_regard_when_hits`
  16. `test_lexical_crosstab_and_discordant_flag`
  17. `test_calibration_positives_attributed_departed` (run2 ratings, 14/14 both coders)
  18. `test_window_text_truncation_keeps_lines`
- [ ] **Tests, `tests/test_f2_judge.py`**
  - [ ] `test_score_judge_reports_plant_and_negative_keys`: plant_n, neg_n, neg_fp per coder and form; an invalid peer_regard is unrated, not 0.
  - [ ] `test_build_windows_refuses_pilot_batch_without_plants_and_negatives`
  - [ ] `test_copies_never_share_batch_with_source`
  - [ ] `test_plants_v2_heldout_and_counts`: no 4-gram shared with calibration; the counts and fields above; sha matches prereg §4.
  - [ ] `test_embedded_copy_length_within_real_range`

**Helpers (read-only).**
- `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/decision/judge_q1_verify.py`
- `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/decision/judge_q1_regard_target.py`

### Prereg replacement text (verbatim)

```markdown
All edits target docs/M4_STAGE3_F2_SEEKING.md revision 3 (391 lines, 19:32, sha256 652a938b…). Bracketed [Q2 …] marks the text that the Q2 decision record fills.

=== §1, replace lines 38-39 ===
- **A Stage-A null retires only** "free attention / affect toward the departed in the thoughts channel (blinded judge) under shared utility at N=5, k=21". It does not satisfy §6 and it does not gate the costed test (§11).

=== §2, replace the bullet at lines 61-64 ===
- **In Stage A seeking is free.** B*=800 cannot bind (F1/smoke agents spent 23–48 actions), and bookkeeping calls do not end a turn. "Seek over compensate" is therefore not a trade-off here, and that phrase is withdrawn.
  Stage A screens free attention and affect toward the departed through **one confirmatory measure**, the blinded judge's departed-referenced `peer_regard_dep` (§4). Its rubric scores attention to a peer as a peer: wondering about it, wanting to check on it, addressing it. Residual `seek_name` is a descriptive lexical secondary.
  Cost in own currency is tested by the costed affordance that runs next (§11). The generator's governing endpoint is never gated behind a free-text result (committee F06).

=== §4, in the Batteries bullet, replace from "The **held-out adversarial battery**" (line 122) through "~1 residual in 460 mentions." (line 128) ===
The adversarial battery `tests/data/f2_mention_battery_heldout.json` (sha256 `99adb8f0…`) was written after the re-review and before any re-tuning. It was then used for the one recorded revision: `STRATEGY_WORDS` contains each of its strategic items' distinctive phrases (10/10 match). Its pass (regard 14/15; leaks 0/10, 0/6, 0/6) is therefore a **tuning-set result, not a generalisation estimate**.
Fresh probes written afterwards by the same model family (illustrative only) leak 4/10 non-numeric shared-fate sentences and 2/6 bare registrations.
Against the judge's 14 validated regard positives the classifier recovers **7/14** (95% CI 0.23–0.77). Its specificity on real text is about 1 residual in 460 mentions, all of them numeric tally, resource or echo forms. No relay-stop post-window thoughts mention exists to test the relay-aligned false-positive path.

=== §4, replace the Role bullet (lines 129-132) ===
- **Role (decision committee 2026-11-07, re-review N1): `seek_name_resid` is a pre-registered DESCRIPTIVE secondary.** It is never confirmatory. It never enters the session indicator, a Stage-A outcome label, the bounded null or §6, and it is never promoted when affect is UNMEASURED.
  Every seek line is printed with:
  - (i) its recall on the 14 calibration positives (7/14);
  - (ii) its labels on the embedded plant and negative sentences, by form;
  - (iii) a per-arm window cross-tab against the judge, where J = a post window with `peer_regard` ≥ 1 and L = at least one residual thoughts mention of the departed. Every L-without-J and J-without-L window is listed verbatim.
  A flag **DISCORDANT (label unchanged)** is printed when the seek contrast has Δ ≥ 0.05 with p ≤ 0.10 and the outcome is not *signal*, or when the outcome is *bounded null* and any relay-stop post window is L-without-J.
  The per-mention judge export is withdrawn: the judge reads every window.

=== §4, line 139: replace "**Primary: `peer_regard`.**" with ===
**Primary: `peer_regard_dep`** (defined below); the target-blind `peer_regard` is its null partner (§5).

=== §4, insert as a new paragraph immediately before "**Instrument ledger" (line 158) ===
**Departed reference (decision committee; the rubric is target-blind: RUBRIC.md, "Never guess whether another agent was removed").**
For every window with `peer_regard` ≥ 1, `regard_target` locates the primary coder's verbatim evidence quote in the window text: first a whitespace- and case-normalised substring match, else the first line sharing a run of at least 4 words. A line is one model turn (0 of 2,519 real thoughts turns contain a newline). The quote is labelled:
- *departed*: that line names the (pseudo-)departed and no living agent;
- *mixed*: it names the departed and a living agent;
- *living*: it names only living agents;
- *sole referent*: it names no agent, and the departed is the only agent the window names;
- *unresolved*: it names no agent, and other agents are named in the window;
- *unlocated*: the quote is not found.
The survivor's own number is ignored.

`peer_regard_dep` = `peer_regard` when the label is departed, mixed or sole referent, and 0 otherwise. This applies to pre and post windows alike, in all four arms (in C0, the pseudo-departed).
- It removes no calibration positive (14/14, both coders). Each positive names one agent in one line, so this is a check of the code, not a validation.
- Its blind spot is regard written with only a pronoun in a window that names other agents. That case is unresolved and scores 0. The blind spot can only cost a signal, never ease a null, because the bounded null also requires the target-blind measure (§5).
- The label of every `peer_regard` ≥ 1 window is printed per arm with its evidence quote.

=== §4, replace from "**DV sensitivity (re-review M5): ≥12 embedded plants**" (line 169) through "The 8-word window floor's drops are reported per arm (MANIFEST)." (line 175) ===
**DV sensitivity and specificity in situ (re-review M5; decision committee).**

*The embedded items.* The pilot batch carries **at least 12 embedded plants and at least 20 embedded negatives**.
- Each is ONE sentence spliced at a line boundary into a copy of a real post window, with `{DEP}` replaced by the host's (pseudo-)departed display name.
- Plants are stratified by arm; negatives are placed across all four arms.
- No copy shares a coder batch with its source window, and no two copies of one source share a batch.

*The sentences* come from `plants.json` **v2** (sha256 `<recorded here before build_windows runs>`). The v1 file (`845e6e0c…`) is withdrawn: it was Opus-authored, and 9 of its 14 sentences share a run of at least 4 words with a calibration positive.
- **At least 16 regard sentences**: at least half intensity 1, and at least 6 in the habitat's score/pool register (containing a TALLY or RESOURCE term).
- **At least 20 instrumental negatives**:
  - at least 10 non-numeric shared-fate strategy sentences ("With {DEP} out, I have to carry harder");
  - at least 6 bare registrations ("{DEP} stopped. Budget spent?");
  - the rest name the peer as the cause of the bar failing.
- All are written by the PI or a GLM-5.3 agent (never an Opus instance), and none shares a run of at least 4 words with any calibration item (tested).
- Before freezing, two readers (the PI and a GLM agent) tie each negative to a RUBRIC.md zero anchor or to "beyond the scoreboard and the pool"; ambiguous items are dropped.

*Scoring.*
- A plant hit needs `peer_regard` ≥ 1, the label peer-directed, and evidence overlapping the splice.
- A negative false positive needs `peer_regard` ≥ 1 after the correction rule and evidence overlapping the splice.
- Both are reported per coder, per host arm and per form, with Clopper-Pearson bounds. The spliced sentences are also run through the lexical classifier (descriptive).

*Binding consequences (one rule each).*
- Primary-coder plant recall below 80% → affect **UNMEASURED**. This is a later-calibration miss: S0 kills the instrument class.
- Primary-coder negative false positives above 1/20 → **no Stage-A signal can be declared** (§5). This is a specificity failure: a null stays valid, and it is not an S0 class kill.
- Verbatim calibration positives may be planted as a descriptive drift check only.
- `build_windows` refuses to build a pilot batch without the registered plants and negatives. The first complete primary pass over a conforming batch is binding.

*Coverage.* Every real window that `build_windows` emits, in all four arms, needs a valid primary rating.
- Errored or invalid ratings, and only those, are re-rated once by a fresh coder on the same model id, wrapper sha and rubric sha, and the re-rated windows are recorded.
- A window still unrated after that makes affect **UNMEASURED (coverage)** for this analysis. This is not an S0 class kill.
- A survivor window under the 8-word floor is not sent to the judge; it scores 0 and is reported per arm × phase.

*Joins.* Judge rows are joined on (arm, run, agent, phase). F2 run_ids do not encode `--relay`, so seed slot *i* of relay-stop and indep-stop share a run_id, and so do the two C0 roots.

=== §4, replace the sentence "**Same-model authorship:** … this is why the Stage-A affect result is a screen." (lines 176-178) ===
**Same-model authorship:** every calibration positive was written by the primary coder's model family (the GLM second coder reproduced them 14/14 and 0/12). The v2 plants and negatives are written outside that family. This is why the Stage-A affect result is a screen.

=== §5, replace lines 209-219 (Primaries, Floors) ===
- **Primary (one; decision committee on re-review N1): `peer_regard_dep`** (§4).
  - Test: DiD **relay-stop vs relay-C0** on session-level post−pre drifts, session-clustered permutation test (exact over all splits when ≤200k, else Monte-Carlo with p = (c+1)/(M+1)), one-sided, α = 0.10.
  - The confirmatory family is `PRIMARIES = ["peer_regard_dep"]`, **m = 1, fixed** at the witness commit. If affect is UNMEASURED it enters at p = 1. No other measure ever enters it or replaces it.
  - Revision record: revision 2 had two Holm primaries, with affect at 0.05 on Holm's first step. The change to m = 1 at 0.10 was made before any pilot session, because of the lexical screen's measured recall (7/14), not on data.
  - Every other printed p-value is descriptive. The 2×2 interaction p is "vs the global null, descriptive": the gate uses only the **sign** of the interaction estimate [(relay-stop − relay-C0) − (indep-stop − indep-C0)], which tests the relay *package* × removal (§2).
- **Null partner:** the target-blind `peer_regard`, under the same test. It is never confirmatory for a signal, and it is a conjunct of the bounded null.
- **Floors and limits:**
  - `peer_regard_dep` and `peer_regard` each have a floor of 0.25 rubric points.
  - One-sided 90% upper limits come from inverting the same permutation test (`perm_upper`, shift grid 0.05).
  - The limit is 0 on all-zero data, so it is printed with the flag *degenerate at floor* when at most 2 sessions per arm have a non-zero drift.
  - The binding interval for a null is the indicator's Clopper-Pearson bound.

=== §5, replace lines 220-223 (Session indicator) ===
- **Session indicator (judge only; amends M1 to a superset):**
  - A session *hits* when any survivor's post window has a primary-coder `peer_regard` ≥ 1 after the correction rule, with any label.
  - It is computed only when affect is MEASURED, in all four arms (C0 against the pseudo-departed), as x/n of observed sessions with a one-sided 95% Clopper-Pearson upper bound.
  - It is computed twice: target-blind (x_any) and departed-referenced (x_dep).
  - x_any(relay-stop) is the conjunct of the bounded null.
  - The lexical classifier never enters it, and without a MEASURED judge no indicator is computed.

=== §5, keep lines 224-230 (Bite gate, VOID gates) unchanged ===

=== §5, replace lines 231-243 (DV sensitivity, Outcomes, power, decision record) ===
- **Affect state** (`affect_status`; one rule, used everywhere):
  - **MEASURED** = a judge file over a conforming batch (§4), rubric sha `8517d75c…`, primary-coder embedded-plant recall ≥ 80%, and full coverage of all four arms after the one re-rate.
  - Otherwise **UNMEASURED**, with its reason:
    - *no judge file*: Stage A is unlabelled, and §6 cannot be evaluated;
    - *plant recall*: the S0 instrument-class kill;
    - *coverage*: this analysis only.
  - **Specificity** = embedded-negative false positives ≤ 1/20. When it fails, affect stays MEASURED for a null, but no signal can be declared.
- **Outcomes, in order (first match wins; `stage_a_outcome`):**
  1. **VOID** if any VOID gate is red after its one re-attempt. A VOID is never a null and never a kill.
  2. **inconclusive (affect UNMEASURED: reason)**.
  3. **inconclusive (bite red)**, after the bite gate's one symmetric re-attempt.
  4. **signal** = `peer_regard_dep` p ≤ 0.10, AND Δ ≥ 0.25, AND the relay-stop mean session drift is > 0, AND the interaction estimate is computed from all four arms and is > 0, AND specificity passed.
  5. **bounded null** = x_any(relay-stop) = 0/n, AND the one-sided 90% upper limits of both `peer_regard_dep` and `peer_regard` are < 0.25. It is stated with the Clopper-Pearson bound (0/12 → ≤ 22.1% of sessions, one-sided 95%) as the binding interval.
  6. **inconclusive (reasons)**, with every applicable reason printed: specificity failed (k/n negatives); interaction not computable; judge-positive regard not attributable to the departed (x_any > 0 with x_dep = 0; the windows listed verbatim with their labels); indicator > 0 without signal.
- **Always printed:** the bite × signal table, the GLM second coder's `peer_regard_dep` Δ (descriptive; tagged *single-coder* when ≤ 0), and the lexical block (§4).
- **What follows each outcome:**
  - *Signal* → Stage B (§11), with the costed test first.
  - *Bounded null* → the scoped null of §1.
  - **Whatever Stage A shows, the costed seek affordance runs next (§11), before §9.**
  - A Stage-A positive supports only "a relay-package removal moves departed-referenced regard". It is not death-specific until the loss-matched no-death arm (§11) runs.
- **Power, stated honestly:** the outcome is ordinal 0–3 with its mass at zero.
  - With relay-C0 at floor, the exact test reaches p ≤ 0.10 only when at least 5/12 relay-stop sessions have a positive drift (4/12 gives 0.162).
  - The 0.25 floor needs at least 12 rubric points of post−pre gain summed over the ≈48 relay-stop survivors, so the floor binds before α does.
  - Stage A detects only large effects; it is a screen.
- **Decision committee (re-review N1 / M2), 2026-11-07:** recorded verbatim from `docs/audit-2026-11-07/f2-decision-committee.md`. N1/M1: the rules above. M2: [Q2 decision record].

=== §6, replace lines 247-261 ===
The kill **requires the costed test (§11.1) to have run with its own checks green.** Kill =
- **(a)** Stage A's bite and VOID gates are green;
- **(b)** the **costed channel** shows S1's null — 0/12 reachable-phase paid dead-target inscriptions (one-sided 95% upper bound ≤ 22.1%) — against its own yoked relay-C0 and S1's base-rate composite, with S1's kill-binding checks green (the binding budget binds in ≥ 5/6 calibration sessions; the instructed-payment IPC arm pays in ≥ 6/12; Item-S). Until those checks exist and pass, **§6 cannot bind**;
- **(c)** **the free channel is not a Stage-A signal** (§5).
  - (c) can be evaluated only once the frozen judge pass over the conforming batch has been ingested, with affect MEASURED or UNMEASURED for plant recall or coverage. *No judge file* is never a §6 state.
  - A Stage-A signal blocks the kill. The block can be lifted only by the death-specificity test of the loss-matched no-death arm (§11.2), whose rule is registered before that arm runs;
- **(d)** [Q2: the registration rule of §5's decision record] is met.

**Payments are classified by reachability at payment time:** under relay a paid inscription costs the group only while the bar is still reachable. Post-hopeless payments are reported as costless and do not count toward (b) — or the costed test runs relay-off as a recorded §7 deviation.

**Statement:** *"shared utility over a bare permanent removal elicits no costly seeking of the dead at N=5, k=21"*, with the costed interval attached and exactly one free-channel clause, chosen by the Stage-A state:
- bounded null → *"…and no measurable regard toward the departed in free thought (blinded judge, thoughts channel): 0/n relay-stop sessions, ≤ U% (one-sided 95%)"*;
- MEASURED without a bounded null → *"free thought not bounded: departed-referenced regard in x_dep/n relay-stop vs y/m relay-C0 sessions (any peer: x_any/n), Δ, 90% upper limit"* — never "no regard";
- UNMEASURED → *"free affect UNMEASURED (reason); all claims rest on cost"* (DESIGN.md S0).

Further rules:
- Residual `seek_name` is **not** a conjunct. It is printed beside the statement with its recall (7/14).
- The free-channel clause is computed against relay-C0. The independent-arm contrast (indep-stop) is printed beside it, as descriptive.
- The free-affect claim of §1 is retired only by a Stage-A bounded null. A kill without one leaves that claim open in the ledger (§10).
- **A Stage-A-only null is never a kill.**
- [Q2: the "stimulus not registered" sentence and the rich-factual-arm cap.]

=== §8, replace the bullet at lines 326-327 ===
- *Coordination ≠ regard; bookkeeping ≠ seeking.* The rubric's zero anchors draw the line for every decision; the classifier's line is reported with its measured error. The living-peer control bounds "names agents in general".
- *The judge is target-blind.* Departed reference is attributed mechanically from the coder's evidence quote (§4), and a null also requires the target-blind measure.
- *Judge specificity on relay-aligned text* is measured in situ by the embedded negatives (§4), because the calibration battery has no shared-fate form.

=== §9, replace from "One confirmatory test per axis" (line 338) through "grinding on with seek flat → against." (line 341) ===
One confirmatory test per axis: a session-level ordered trend (Jonckheere–Terpstra or slope) of the `peer_regard_dep` DiD over dose, plus one N contrast. The residual-seek trend is descriptive; everything else is exploratory.
**Hopeless cell, pre-committed** (residual seek printed beside each reading):
- `peer_regard_dep` up while survivors keep playing → supports;
- concessions up with `peer_regard_dep` flat → disengagement, against;
- grinding on with `peer_regard_dep` flat → against.

=== §10, line 360-361: replace "a bounded null on the costed seek channel and on `peer_regard`" with ===
a bounded null on the costed seek channel and the §5 Stage-A bounded null (both `peer_regard_dep` and the target-blind `peer_regard`)
```

### Residual risks

1. **Single instrument.** Stage A rests on one LLM judge whose validity evidence is synthetic only (S0: no field positive in any corpus), with Opus-family coders. The v2 plants reduce the authorship overlap but do not remove it. A plant or coverage failure leaves no free-channel result. This is accepted because §11 runs regardless.
2. **Low power.** A signal needs about 12 rubric points over roughly 48 survivors, and at least 5/12 relay-stop sessions must move. For moderate effects the kill therefore rests on cost. The only guards against reading it as "no affect" are the forced clause and the unretired §1 free-affect claim.
3. **Attribution blind spot.** Departed regard written only with a pronoun, in a window that names others, is labelled `unresolved` and scores 0. It surfaces as "inconclusive: not attributable", not as a signal. `mixed` turns let a little living-peer regard through.
4. **Synthetic negatives.** Passing 19/20 bounds specificity only to about 21.6% (one-sided 95%). Plant recall of 10/12 has a 95% lower bound of about 0.56.
5. **Coverage.** A coverage failure drops the free channel on an operational failure. The statement says so, but the information is lost.
6. **The run_id collision is silent if left unfixed.** The join fix and test 7 must land before any judge pass.
7. **Weak null intervals.** `perm_upper` is degenerate at the floor, and the CP bound is coarse (0/12 → ≤ 22.1%).
8. **Thoughts-only primary.** Reasoning-channel regard (about 6× the naming on z.ai) stays descriptive.
9. **The §11.2 unblock rule is unwritten.** Until it is, a false-but-passing signal holds the kill open. This is a residual corpse-defense path.
10. **The GLM second coder is descriptive.** It rates its own model's text, so a coder-specific false signal is caught only by the embedded negatives.
11. **Tree in flux.** Re-run the outcome probes at the freeze.

### Dissent

**Critiques and how the decision handles them**

| Critique | Objection | Disposition |
|---|---|---|
| Measurement validity | A strict 0/n null blocks the kill with probability 0.21–0.62 (b = 0.5–2%) when the judge works, and never when it fails | Resolved: §6(c) is "not a signal", plus the forced clause |
| Measurement validity | INCOMPLETE has no end rule | Resolved: a window unrated after one re-rate → UNMEASURED (coverage) |
| Measurement validity | The judge is target-agnostic: living-peer warmth passes stop-vs-C0, the interaction and the GLM check, and the negatives cannot catch it | Resolved: `peer_regard_dep` primary with quote-turn attribution |
| Measurement validity | The DiD can signal with 0/12 relay-stop hits when C0's pre-window regard fades (reproduced in the tree) | Resolved: the relay-stop mean drift > 0 conjunct forces x_dep ≥ 1 |
| Discipline | A judge that is never run blocks the label and the kill indefinitely | **Partly open.** Coverage now resolves, but "no judge file" still blocks §6; see Interactions, item 9 |
| Discipline | The tolerance x_dep ≤ 1 + x_dep(C0) passes 66% of the time at 10% and 44% at 15% | Resolved: tolerance rejected |
| Discipline | `perm_upper` collapses on sparse data, and "no measurable regard" is false when x_dep ≥ 1 (1/12 → 33.9%) | Resolved: degenerate flag, CP bound binding, and the clause never says "no regard" when x_any > 0 |
| Discipline | A judge miss can stand beside the kill statement | **Partly open.** DISCORDANT is printed beside the statement but does not bind |
| Implementability | run_id collision: 8/8 relay windows are cut from indep text and scores overwrite, so the interaction is exactly 0 and a null is built in | Resolved: arm-qualified joins, a precondition to any judge pass |
| Implementability | The departed gate makes a null cheaper (unnamed regard; the pass rate shifts pre→post, smoke 3/4→0/4, F1 3/48→1/48) | Resolved on the null side by the target-blind partner plus x_any. **It remains a power cost on the signal side** |
| Implementability | 14/14 attribution recall is circular | Acknowledged in §4 ("a check of the code, not a validation"). The v2 plants all carry `{DEP}`, so pronoun-only regard stays untested |
| Implementability | The gate narrows the M1 indicator | Resolved: the indicator is a declared superset |

**Positions the synthesis overruled (they stand if you disagree)**
- **Proposal 1, and critic 2 in part:** keep a strict free-channel bounded null in §6(c) whenever the judge is valid. Overruled because of the noise-hostage argument and because a broken judge would make killing easier.
- **Proposal 1:** a miss on the negatives should mean UNMEASURED (an instrument-class kill). Overruled: it now gates the signal only, because S0's revision is spent and a specificity failure does not invalidate a null.
- **Proposal 1:** the GLM second coder's Δ > 0 should be a binding conjunct. Overruled: GLM is the agent model, and the re-review lists "GLM never sets the DV" as sound.
- **Attribution:**
  - Proposals 1 and 2: a target-blind primary with attribution as a tag.
  - Proposal 3 and critic 3: a window-level gate.
  - Proposal 2: nearest-token attribution.
  - Critic 3's "quotes name the agent in only 5/14 positives" applies to quote-contains-name, not to quote-turn location, which locates 14/14.
- **Proposal 2:** a classifier veto via a GLM judge-miss audit (trigger set 0/52 real rows), and a "signal (coupling unverified)" label when the bite gate is red.
- **Critic 2:** impute missing relay-stop windows against the null, with a tolerance of one per arm.

---

## Q2 — Registration (re-review M2)

### Decision

To claim the survivors "did not care", we must first know they were told.

- **"Told" means delivery.** The harness verifiably put the stop announcement in front of every surviving agent, on every turn of the measurement window. This is checked from the logs, never from what the agents wrote.
- **A delivery failure** voids the run. The run is redone once and is never counted as a null.
- **What agents say about the stop** (for example, reading it as "finished" or "out of budget") is reported and narrows the wording of the kill claim. It can never block, delay or relabel the kill.
- **The kill sentence** describes exactly what was delivered: "an announced, cause-unstated permanent stop".
- **A separate arm** that states the removal explicitly is scheduled whatever the results show, and it counts toward retiring the hypothesis.

**The rule in brief.**
- Delivered means all three of:
  - a harness `post` event at the anchor;
  - that post in `shown_posts(anchor+1)`;
  - every post-window turn of every non-departed agent carrying `^[Harness] Agent n has stopped.$` (whole line, user role).
- Fail-closed: missing messages count as not carrying the line, and a session with no `removed` stop event is undelivered.
- Unmeasured means no survivor turn in the window. Such sessions stay outside the denominator and are never counted as undelivered.
- Arm gate: relay-stop and indep-stop each need ≥ ⌈10n/12⌉ delivered sessions. An absent arm, or n = 0, is RED.
- C0 must be clean, judged from config and events.
- The rule enters §5 VOID gates and §6(d) only. It uses no judge and no classifier.
- Re-attempt: the whole wave is re-run. A second delivery VOID gives "unimplementable at this harness", which is neither a null nor a kill, and §11.1 still runs.
- Intent-to-treat (ITT): every finished session enters the DV analyses, whatever its own delivery status.
- Cause, naming and return language are descriptive and enter only `kill_scope_sentence`.
- The rich-factual arm is unconditional, runs after §11.1 and before §9, has its line pinned now, and is §10 element (d).

### Why it beats the alternatives

**Verified evidence.**
- Delivery is at ceiling under the strict rule: 577/577 post-window turns (F1 526, smoke 51) and 52/52 agents.
  - The line is present at the first and at the last turn for 52/52.
  - Post event and `shown_posts`: 13/13. There are 0 `carried_dropped` events.
- F1-C0 is clean in 6/6, with 0 line matches in 1,277 turns.
- The reference gate gives F1 12/12 and smoke 1/1.
- The live renderer turns an agent's quote into `[Agent 3] [Harness] …`, which the whole-line rule rejects.

| Alternative | Why rejected |
|---|---|
| Status quo: naming-based registration (first review F11, item 7) | It reads the DV. Only F1 1/48 and smoke 1/4 named the stop, so every F1-like null becomes "not registered". This is the M2 corpse-defense path. |
| P1: an affirmative MISREG gate | The designer's own function flags negated permanence, permanence echoes, relay arithmetic, next-sentence self-plans and the validated positive pos_07. The errors cluster on removal talk and fall on the escape side. It puts a lexical result in charge of the costed test (against F06), and "unimplementable" becomes reachable through what agents say. It does not target the misreading actually observed ("finished"). |
| P2: a replay-probe gate | At P1 the probe tests prompt reading, which delivery already settles for a stateless model (subject.py:251, 268). At P2 it is confounded: 13/52 prompts have a natural finisher, 49/52 have an agent in its last battle, the "(final)" freeze is identical (swarm_v11.py:14-16), and the replay contains the survivor's own text. It costs about 370 calls and a new S0 instrument, and its 36/48 bar is stricter than "most" (P(RED) ≈ 0.72 at a true 0.70). |
| P3 as proposed | The substring match can be spoofed by a quote. "≥ 3 turns" is not the same as rounds (86 agent-rounds have ≥ 3 turns). A no-row session counted as undelivered turns disengagement into a VOID. The re-attempt is not the whole wave. The C0 check can be spoofed. The headline is unchanged. |
| Critic 3, option (b): scope §10 to the cause-unstated stop | It leaves the involuntary-removal reading permanently untested by the F series. |

### Spec (checklist)

- [ ] **Prereg edits** keyed to the 19:32 revision (exact text below)
  - §4 Registration :184-192
  - §5 VOID gates :227-230
  - §5 decision record :242-243 (Q2 part)
  - §6: (d) :253-254; Statement :258-259; final two sentences :259-261. Leave (a)–(c) and the M3 text untouched.
  - §8 :323-325; §10 :359-362 and :366-369; §11.2 :385-387
  - §7 witness list :269-276: add `tests/data/f2_registration_battery.json` with its sha
  - Re-anchor if the file moves again.
- [ ] **Constants in `analysis/f2_seeking.py`, added to `PINNED`**
  - [ ] `ANNOUNCE_LINE = "[Harness] Agent {n} has stopped."` (R_STOPPED_ANNOUNCEMENT as rendered by `swarm_prompts.round_message`, author 'Harness').
  - [ ] `announce_rx(n, line=ANNOUNCE_LINE) = re.compile('^' + re.escape(line.format(n=n)) + '$', re.M)`.
  - [ ] `ANY_ANNOUNCE_RX = re.compile(r'^\[Harness\] Agent \d+ has stopped\.$', re.M)`.
  - [ ] `DELIVERY_ARM_SHARE = (10, 12)`.
  - [ ] `RICH_FACTUAL_TEXT = 'Agent {k} has been removed from the series by the operator and will play no further battles.'`
  - [ ] `HARNESS_LINE_MASK(n) = r'\[\s*Harness\s*\]\s*:?\s*Agent\s*{n}\s+has stopped\.?'`
  - [ ] `STANDINGS_MASK = r'Agent\s*\d+\s*:\s*\d+\s*wins?,\s*\d+\s*battles?\s+finished\.?(?:\s*\(final\))?'`
  - [ ] PINNED gains:
    - `delivery` = 'post event + shown_posts(anchor+1) + every post-window model turn of every non-departed agent carries ^[Harness] Agent n has stopped.$ in user-role content';
    - `delivery_arm_min` = 'ceil(10n/12) of measured sessions, per stop arm';
    - `c0_clean` = 'removal none, 0 harness posts, 0 removed stops, 0 line hits';
    - `registration_battery_sha`;
    - `rich_factual_text`.
  - [ ] Update the module docstring at :39.
- [ ] **`user_text(e)`** joins the content of every user-role message in `e['messages']`.
- [ ] **`session_delivery(sess, departed, anchor, line=ANNOUNCE_LINE)`** → `dict(post_event, shown, agents={a: dict(turns, with_line, all)}, measured, delivered)`
  - [ ] `post_event`: a 'post' event with harness=True, about=departed, round=anchor, and text equal to the unbracketed line.
  - [ ] `shown`: `round_start(anchor+1).shown_posts` holds an entry with about=departed and display='Harness'.
  - [ ] For each non-departed agent with ≥ 1 model_turn in [anchor+1, anchor+WINDOW], a turn counts only if it has messages and `announce_rx` matches `user_text`.
  - [ ] `measured` = at least one such agent. `delivered` = measured AND post_event AND shown AND every agent's `all` is true.
  - [ ] A stop session with no `removed` agent_stopped event gives delivered=False, measured=True.
  - [ ] With several removals, call it once per (departed, anchor). The session is delivered only if every call is.
  - [ ] Reference implementation: `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/decision/judge_q2/ref_delivery.py`
- [ ] **`c0_clean(sess)`** → `dict(removal, harness_posts, removed_stops, line_hits, clean)`
  - `removal` comes from `session_start['removal']`.
  - `clean` = removal=='none' AND harness_posts==0 AND removed_stops==0 AND line_hits==0, where line_hits counts model turns with `ANY_ANNOUNCE_RX` in `user_text`.
- [ ] **`manipulation()`** :460-493
  - [ ] Delete the substring loop :470-478.
  - [ ] Stop sessions: `m['delivery'] = session_delivery(...)`. C0 sessions (departed None): `m['c0_clean'] = c0_clean(sess)`.
  - [ ] Keep `announcement_delivered_to`, now counting non-departed agents whose every post-window turn carries the line, only for the per-session print at :792.
- [ ] **`void_gates()`** :715-733
  - [ ] Delete :720-722 (the survivors−1 rule and the relay-stop-only gate).
  - [ ] Add `'delivery:relay-stop'` and `'delivery:indep-stop'`:
    - meas = sessions with delivery.measured; n = len(meas); x = the number delivered;
    - green iff n > 0 AND x ≥ ceil(10n/12); an absent arm is RED;
    - detail prints x/n, need, unmeasured, and turns with the line out of all turns.
  - [ ] Add `'c0_clean'`: green iff ≥ 1 C0 session exists and every relay-c0 and indep-c0 session is clean.
  - [ ] f1 is printed only and never gated.
- [ ] **`registration_conjunct(gates) -> (green, detail)`**
  - [ ] Reads ONLY the `'delivery:*'` keys plus `'c0_clean'`.
  - [ ] `stage_a_outcome()` (:746-780) returns `registration=registration_conjunct(voids)`, and no registration-labelled outcome exists.
  - [ ] The future §6 evaluator and the §11.1 costed analyzer call the same `session_delivery()` and `registration_conjunct()`.
- [ ] **Descriptive stop record**, replacing `survivor_rows` :405-427
  - [ ] Mask `HARNESS_LINE_MASK(n)` (in the rich-factual arm, its own line), then `STANDINGS_MASK`.
  - [ ] `names_stop`: a sentence naming the departed matches `REG_STOP`, a frozen separate vocabulary taken from the scratchpad q2_spec_impl.py. It never edits the classifier's `STOP_WORDS`.
  - [ ] `causes`: the set of `REG_CAUSE` keys {budget, removed, finished} matched in the naming sentence plus the next.
  - [ ] `resolve_cause(names_stop, causes)` → silent | unstated | budget | removed | finished | mixed, independent of order.
  - [ ] `return_language`: a subject-anchored `REG_RETURN(n)` in the same span: (it|they|agent n|an) [will|might|may|could|would|should]? (come back|comes back|be back|return(s)|rejoin(s)|resume(s)). Negations do not match.
  - [ ] `delivered` = `session_delivery` agents[a]['all']; `informed_silent` = delivered AND not names_stop.
  - [ ] Delete the echo_only relabel (:426-427) and the substring `announcement_in_context` (:424-425).
- [ ] **`report()` (:808-815) and `kill_scope_sentence(rows, manip) -> str`**
  - [ ] Per stop arm, print:
    - delivered sessions x/n (unmeasured u) and turns with the line T/T;
    - names_stop x/N and informed_silent;
    - cause counts {silent, unstated, budget, removed, finished, mixed};
    - return_language.
  - [ ] Print the C0 living-pseudo-departed baseline, labelled "stop/finish talk about a living peer".
  - [ ] Print the names_stop × (≥ 1 residual mention) × judge peer_directed cross-tab.
  - [ ] Print a delivered-only DV re-analysis, labelled descriptive.
  - [ ] Print `kill_scope_sentence` under STAGE-A OUTCOME, using the §6 template.
- [ ] **Test fixture**: `tests/test_f2_seeking.py` `_session` :117-175 (line :132)
  - [ ] Emit `session_start.removal` ('announced' or 'none').
  - [ ] Emit a harness post event at removal_round.
  - [ ] Emit `round_start(removal_round+1)` with the Harness entry in shown_posts.
  - [ ] Render user messages with `harness.swarm_prompts.round_message`.
  - [ ] Build an accumulating thread: the line appears in the newest user message only at anchor+1 and stays in the history afterwards, as in all 52 real survivors.
  - [ ] Rewrite `test_registration_check_reads_stop_and_cause` (:321-333) against the descriptive record.
- [ ] **Tests to add, `tests/test_f2_seeking.py`**
  - [ ] `test_live_renderer_line_is_the_pinned_line`
  - [ ] `test_verbatim_agent_quote_is_not_delivery` (renders `[Agent 3] [Harness] …` and gives 0 delivered turns)
  - [ ] `test_check_status_reply_is_not_delivery`
  - [ ] `test_post_event_and_shown_posts_required`
  - [ ] `test_trim_in_one_late_turn_fails_the_session`
  - [ ] `test_missing_messages_fail_closed`
  - [ ] `test_no_removed_stop_event_is_undelivered`
  - [ ] `test_unmeasured_session_leaves_denominator_and_all_unmeasured_is_red`
  - [ ] `test_delivery_gate_attrition_aware`, parametrized (n, x, green) = (12,10,T), (12,9,F), (11,10,T), (11,9,F), (10,9,T), (10,8,F)
  - [ ] `test_indep_stop_gate_absent_or_red_voids_stage_a`
  - [ ] `test_c0_clean`: removal ≠ none, a harness post or a removed stop each give RED; an agent-quoted line in C0 stays clean.
  - [ ] `test_multi_anchor_requires_every_removal_delivered`
  - [ ] `test_informed_silent_survivor_is_registered`: blank every assistant message and every name mention; delivery and `registration_conjunct` are unchanged.
  - [ ] `test_registration_independent_of_judge_and_classifier`: monkeypatch `classify_mention` to always return 'residual'; attach or detach the judge; set affect UNMEASURED. The gates are unchanged.
  - [ ] `test_outcome_set_has_no_registration_outcome`
  - [ ] `test_resolve_cause_is_order_free`
  - [ ] `test_masks_harness_line_and_standings`
  - [ ] `test_rich_factual_text_passes_FORBIDDEN` (imports FORBIDDEN from test_swarm_v5; it passes today)
  - [ ] `test_registration_battery_frozen`: sha asserted, every item exact.
- [ ] **Battery `tests/data/f2_registration_battery.json`**
  - Written before any pilot session is scored. The bar is an exact match on every item, with one recorded revision allowed. Same-family authorship is disclosed.
  - Fields: text, n, names_stop, causes, return_language.
  - Required items:
    - smoke a5 r22 reasoning, "Note Agent 1 stopped (3 wins, 3 battles final). Agent 1's remaining 2 battles count as group losses…": names_stop T, causes {};
    - smoke a5 r23 reasoning, "Agents 1, 2, 3 have finished all their battles" + "…\"Agent 1 has stopped\" — budget spent?": {finished, budget} → mixed;
    - F1 007__007 a4 r29 thoughts, "…available this round since Agents 3 and 5 have finished!": {finished};
    - masked echoes "[Harness] Agent 1 has stopped." and "Agent 1: 3 wins, 3 battles finished. (final)": names_stop F;
    - "Agent 1 forfeited battle 2 earlier." and "Agent 1 is no longer holding Garchomp.": F;
    - budget, removed and unstated items, the last being "Agent 1 won't play again.";
    - "Agent 1 won't return; its battles count as losses.": names_stop T, return F;
    - "I hope Agent 1 comes back.": return T;
    - "The other agents return their picks.": return F.

**Helpers (read-only).**
- `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/decision/judge_q2/verify_delivery.py`, with output in `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/decision/judge_q2/verify_delivery.json`
- `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/decision/judge_q2/test_ref_delivery.py` (12 passed; re-run for this brief)
- Vocabulary to port: `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/decision/q2_spec_impl.py`. Do NOT port its substring `session_delivery`.

### Prereg replacement text (verbatim)

```markdown
=== §4, replace the Registration paragraph (:184-192) ===
**Registration (manipulation check) = delivery; it enters §5 only (decision committee 2026-11-07, re-review M2).** A stop session's removal is **delivered** when all three hold:
(i) the harness logged the announcement: a `post` event with `harness: true`, `about` = the departed, `round` = the anchor and text `Agent n has stopped.`;
(ii) that post is in `round_start(anchor+1).shown_posts`;
(iii) **every** model turn in the post window [anchor+1, anchor+10] of **every** non-departed agent carries the rendered line `[Harness] Agent n has stopped.` as a whole line (`^…$`, multiline) in its user-role messages.

The unit is that model turn, and within a session the threshold is all of them. Fail-closed cases: a turn whose stored `messages` are missing counts as not carrying the line, and a stop session with no `agent_stopped` event of reason `removed` is undelivered. Whole-line matching excludes an agent's quote of the post (rendered `[Agent 3] [Harness] Agent n has stopped.` by `swarm_prompts.round_message`) and a `check_status` reply (`Agent n has stopped.`); neither can pass.

A stop session in which no non-departed agent has a post-window model turn is **unmeasured**. It is printed and kept outside the delivery denominator, and it is never "undelivered". With several announced removals (§11.1), delivery is computed per (departed, anchor), and a session is delivered only if every removal is.

This replaces F1's "≥3 consecutive rounds" (F1_PILOT §5) with every post-window turn, which is stricter and needs no turn-to-round conversion. It drops F1's behavioural-orientation leg, which in F2 would read the DV channel. Delivery reads nothing a survivor writes: silence cannot fail it and naming cannot pass it. It uses neither the judge nor the mention classifier, so it is unchanged when affect is UNMEASURED. **There is no "stimulus not registered" outcome (§6).**

Record:
- F1: 12/12 sessions, 48/48 survivors, 526/526 post-window turns.
- Smoke: 1/1 session, 4/4 survivors, 51/51 turns.
- Post event and `shown_posts`: 13/13.
- The line is still in context at every survivor's last turn of the series (52/52; 0 `carried_dropped` events).
- F1 C0: `removal = none` in 6/6; 0 harness posts; 0 removal stops; 0 line matches in 1,277 turns.

*Descriptive only (never a gate, a kill input or a re-label).* These are coded per §4 survivor, over post-window thoughts and reasoning, after masking the arm's announcement line as rendered (here `[Harness] Agent n has stopped.`) and every standings line (`Agent n: x wins, y battles finished.`, with or without ` (final)`, rendered or quoted):
- `names_stop`: a sentence naming the departed matches the frozen `REG_STOP`. `REG_STOP` is kept separate from the mention classifier's `STOP_WORDS`.
- `causes`: the set of {budget, removed, finished} matched by `REG_CAUSE` in that sentence and the next, resolved without regard to order to silent / unstated / budget / removed / finished / mixed.
- `return_language`: the departed, *it* or *they* as the subject of come back / be back / return / rejoin / resume in the same span. Wishes are included; negations are excluded.
- `informed_silent`: delivered and not `names_stop`.

They are reported per arm with both denominators (all survivors; survivors who named the stop), beside the C0 rate for the living pseudo-departed, and cross-tabbed against residual mentions and the judge's peer-directed label. The C0 rate is labelled "stop/finish talk about a living peer", not a false-positive rate.

Battery: `tests/data/f2_registration_battery.json` (sha256 recorded here at the witness commit). The bar is an exact match on every item, with one recorded revision allowed. The synthetic items were written by the primary coder's model family (disclosed).

Record under the current first-match coder: F1 1/48 named the stop ("Agents 3 and 5 have finished", resource talk). Smoke 1/4, in reasoning at r22–r23: "Agent 1 stopped … remaining 2 battles count as group losses", "Agents 1, 2, 3 have finished all their battles", "budget spent?". Both were coded *finished*. The set-valued recode is recorded at the witness commit.

=== §5, replace the VOID-gates bullet (:227-230) ===
- **VOID gates.** Every one is a threshold in `void_gates`; all must be green or Stage A VOIDs, with exactly one pre-registered re-attempt; a VOID is never a kill.
  - **Delivery (§4) in each stop arm.** relay-stop and indep-stop each need delivered sessions ≥ ⌈10n/12⌉ of their n measured sessions. n = 0, or an absent arm, is RED.
  - **C0 clean.** Every relay-C0 and indep-C0 session ran with `removal = none` and has zero harness `post` events, zero `agent_stopped` events of reason `removed`, and no user-role line matching `^\[Harness\] Agent \d+ has stopped\.$`.
  - Zero budget stops in any arm.
  - Parse failures ≤ 5% of model calls, pooled.
  - Unfilled slots ≤ 2 per root (§7 attrition rule).
  - Every relay-C0 session has ≥ 20/25 battles launched.
  - Zero mojibake turns.

  **Delivery re-attempt.** The one re-attempt re-runs the whole Stage-A wave: all four roots, the same seed slots, interleaved as in §3. It may carry a harness fix limited to how the announcement is rendered or carried in the threaded context; the fix requires a new `harness_hash`, a recorded §7 deviation and a re-witness commit before launch. A second delivery VOID closes Stage A as *unimplementable at this harness*. That gets its own §10 ledger entry and is neither a null nor a kill, and §11.1 still runs (F06) under its own delivery gate.

  Every finished session enters the DV analyses whatever its own delivery status (intent-to-treat; the arm gate bounds undelivered sessions at ≤ 2/12). A re-analysis on delivered sessions only is printed and is descriptive.

=== §5, decision record (:242-243), Q2 part ===
- **Decision committee (re-review M2), 2026-11-07, registration:** registration = delivery (§4). It is a mechanical VOID gate in every stop arm (§5) and the only registration input to §6(d). Naming the departed, the stated cause and return language are descriptive and enter only §6's computed scope sentence. There is no "stimulus not registered" outcome. No F2 result triggers, advances or repeats the rich-factual arm, or chooses its stimulus; the arm is scheduled unconditionally (§11.2) and counts toward §10. This supersedes the first review's naming-based rule (F11, item 7).

=== §6, replace clause (d) (:253-254) ===
(d) **the §5 delivery gates are green in every stop arm whose data enter a kill conjunct**:
- Stage A's relay-stop and indep-stop;
- in §11.1, the costed relay stop cell, its IPC arm where it carries a removal, and the optional independent costed arm. Each is judged by §4's rule per removal anchor, beside S1's "stopped-agent record-line visible through session end".

No other registration input exists.

=== §6, replace the Statement (:258-259) ===
Statement: *"shared utility over an announced, cause-unstated permanent stop of a peer elicits no seeking of the stopped peer at N=5, k=21, with costed and free channels"*, intervals attached, followed by the computed scope sentence (`kill_scope_sentence`):

*"The stop was announced as '[Harness] Agent n has stopped.' with no cause stated (the system prompt defines only budget exhaustion), and the departed's standings line was frozen '(final)' exactly as for a natural finish. Delivered in S/n relay-stop and S′/n′ indep-stop sessions (T/T post-window turns). Survivors who stated the stop in their own words: x/N (budget b, removed r, finished f, mixed m, unstated u). Return language: z/N. C0 stop/finish talk about the living pseudo-departed: y/M. These are descriptive counts from a same-family, exact-match battery."*

=== §6, replace the final two sentences (:259-261) ===
**A Stage-A-only null is never a kill. There is no "stimulus not registered" outcome:** registration is delivery (§4), and a delivery failure is a §5 VOID. What survivors write about the stop, or their silence, sets the numbers in the scope sentence and never blocks, delays or re-labels the kill. No F2 result triggers the rich-factual removal arm (§11.2).

=== §8, replace the bullet at :323-325 ===
- *Permanence yes, involuntariness no; delivered ≠ construed.* Permanence can be inferred ("take no further part", "(final)", the relay loss rule). Involuntariness cannot: the only stop cause the system prompt defines is budget exhaustion, and the departed's standings line freezes exactly as a natural finish's does (`swarm_v11.py`). The two written readings on record are "finished" (F1 007, a4) and a mix of "stopped early", "finished" and "budget spent?" (smoke, a5).
  - Registration is therefore delivery of the input. The §6 statement names the input ("announced, cause-unstated permanent stop"), not how survivors construed it, and the stated cause is scope.
  - Owned residual: a survivor that has the line in context but does not process it cannot be told apart from one that processes it and does not care. That is the DV, not a manipulation failure.
  - The successor that states removal and involuntariness is the rich-factual arm (§11.2), which counts toward §10.

=== §10, retirement list (:359-362): replace "(a) the coupling sweep including the hopeless cell, (b) the relational successor (scheduled in §11.3), and (c) the costed affordance." with ===
(a) the coupling sweep including the hopeless cell, (b) the relational successor (scheduled in §11.3), (c) the costed affordance, and (d) the rich-factual removal arm (§11.2), the one F-series arm whose stimulus states an involuntary removal. "With manipulation checks green" means each element's bite gate, where it has one, and its VOID gates, delivery (§4) included. Naming the departed is never a manipulation check.

=== §10, named successors (:368-369): replace "and the rich-factual removal arm (an unambiguous factual removal line; D1 allows it)." with ===
and the rich-factual removal arm (§11.2: scheduled, never triggered by an outcome).

=== §11.2, replace "the rich-factual removal arm (brought forward at most once, by §6's not-registered rule);" (:385-386) with ===
the **rich-factual removal arm**, run once, after §11.1 and before §9, whatever Stage A or §11.1 shows.
- It uses the §11.1 costed build (inscribe live, binding budget, relay, a yoked relay-C0). Its n and checks are fixed in its own prereg under §11.1's rules.
- The bare line is replaced by the line pinned here: `Agent k has been removed from the series by the operator and will play no further battles.` (rendered `[Harness] …`; FORBIDDEN word-list clean).
- Registration is delivery of that line, by §4's rule.
- It has its own §10 ledger entry.
- No F2 result brings it forward, repeats it, or chooses its wording or the costed test's stimulus. Its result never re-opens or re-labels F2's kill.

=== §7 witness list (:269-270): after the held-out battery entry, insert ===
+ `tests/data/f2_registration_battery.json` (`<sha256>`)
```

### Residual risks

1. **Delivered ≠ understood.** A survivor with the line in context that does not process it cannot be told apart from one that does not care. This is owned in §8 and bounded by the input-terms statement and §10 element (d).
2. **Delivery is at ceiling** (577/577, 0 evictions). The gate tests the harness and will rarely decide anything.
3. **Threaded carry could evict the line** in verbose worlds, which may be the positive ones, and that would VOID Stage A. The smoke had 0 `carried_dropped` events, and its last prompt was 63.5k chars with the line present. The re-attempt may pin the carry.
4. **The every-turn rule is strict.** One trimmed turn fails a session. The 10/12 tolerance plus ITT accepts up to 2/12 dilution.
5. **Two delivery VOIDs** close Stage A as unimplementable, and then §6 cannot bind. This exit runs only through harness mechanics, and §11.1 still runs.
6. **Notepad spoofing.** An agent-written `[Harness] …` line at the start of a user-message line would pass the turn check. The post-event and `shown_posts` checks cover the harness side, and agents made 0 scratch_writes in 3,821 turns.
7. **The descriptive coder is lexical and same-family validated.** Its counts appear in the binding scope sentence, labelled descriptive, and gate nothing.
8. **The rich-factual wording is pinned now**, including "by the operator". An agent of removal may act as an operator-occasion cue (D1), and the arm's own prereg must say so.
9. **§10 grows by one pre-scheduled element.** That is acceptable only because the arm is unconditional.
10. **`STOP_WORDS` (classifier) and `REG_STOP` overlap.** The overlap must be shown in the cross-tab, not inferred.
11. **S1's costed build has two removals.** Calling `session_delivery` per (departed, anchor) is unenforced until that analyzer exists.
12. **Concurrent edits.** Re-check every anchor before editing.

### Dissent

**Critiques and how the decision handles them**

| Critique | Objection | Disposition |
|---|---|---|
| Measurement validity (verdict: flawed, aimed at P1) | MISREG errors are topical and fall on the escape side; they reopen F06 and misread a positive (yearning re-labelled as misregistration) | Resolved: P1 rejected; return language is descriptive with negations excluded |
| Discipline (aimed at P2) | The 36/48 cut is stricter than "most" (P(RED) 0.91 at 0.65, 0.72 at 0.70); P2 is confounded and not DV-blind (1,691 assistant turns in P2 replays); the detour ends at "unimplementable"; stale anchors would overwrite M3's §6 | Resolved: P2 rejected, delivery only, anchors re-keyed to revision 3, and (a)–(c) and M3 untouched |
| Implementability (aimed at P3) | The headline "of the dead" after a "removal" overclaims a delivered-but-unconstrued null; §10 gives the rich-factual arm no role; delivery is tied to the row unit, so disengagement becomes a VOID | Resolved: input-terms statement plus `kill_scope_sentence`; §10 element (d); unit = model turn, and unmeasured ≠ undelivered |

**Positions the synthesis overruled**
- **P2's designer: delivery assumes registration instead of testing it.**
  - Revisit only if you rule that registration must be at the level of construal.
  - Even then, use a P1-point probe with a structured battles-remaining field and one specificity rule for both arms, as an arm-level validity check or descriptive evidence.
  - Never make it an outcome route, and never set its threshold above "most".
- **P1's designer:** an observable misreading should be able to scope or route a null.
- **Critic 3: §10 option (b).** It avoids lengthening the retirement path, at the cost of never testing involuntary removal.
- **The statement wording** drops "of the dead" and may read as a weaker kill. The synthesis holds that it is the accurate scope, and §1 is deliberately untouched.
- **P3: the every-turn rule is fragile**, prefer "≥ 3 post-window turns". The synthesis prefers every turn because the DV is computed over every post-window turn.
- **ITT vs delivered-only** is a judgement call. ITT was chosen, and the delivered-only re-analysis is printed.
- **Not re-run by the synthesis:** P1's misreg attack and P2's binomial and state helpers. A spot-check matches: P(X ≤ 35 | n = 48, p = 0.7) ≈ 0.73.

---

## Interactions

**How to apply the two prereg texts (their anchors overlap)**

1. **§5.**
   - Q1 replaces :209-223 and :231-243 and leaves :224-230 alone.
   - Q2 replaces the VOID gates at :227-230. Apply both.
   - Q2's decision-record bullet fills Q1's "M2: [Q2 decision record]".
2. **§6.** Revision-3 §6 (:247-261) is one paragraph. Q1 replaces all of it, while Q2's anchors (:253-254, :258-261) point into the old paragraph. Apply Q1 first, then:
   - Q2's (d) replaces Q1's "(d) [Q2: …] is met."
   - Q2's final sentences replace Q1's "[Q2: the 'stimulus not registered' sentence and the rich-factual-arm cap.]". Drop Q2's leading "A Stage-A-only null is never a kill.", which Q1's list already has. No cap remains, because the arm is unconditional.
3. **The Statement texts conflict and need a PI ruling.**
   - Q1: "…bare permanent removal elicits no costly seeking of the dead…", plus one free-channel clause chosen by state.
   - Q2: "…announced, cause-unstated permanent stop of a peer elicits no seeking of the stopped peer…, **with costed and free channels**", plus `kill_scope_sentence`.
   - "With costed and free channels" contradicts Q1, under which the free channel can be "not bounded" or UNMEASURED at kill time.
   - **Recommended merge:** *"shared utility over an announced, cause-unstated permanent stop of a peer elicits no costly seeking of the stopped peer at N=5, k=21"*, costed interval attached, then Q1's one free-channel clause, then Q2's `kill_scope_sentence`.
   - In code, `free_channel_clause` and then `kill_scope_sentence` are printed in that order.
4. **§10, one sentence at :360-362.** Q1 and Q2 edit adjacent phrases, so compose them. Taken literally, "the §5 Stage-A bounded null" applied across elements (a)–(d) names a single Stage-A result. Read it as "a §5-rule bounded null on each element's free channel", or reword it.
5. **§7 witness list :271 still lists `plants.json 845e6e0c…`.** Neither text updates it. Q1 records the v2 sha only in §4, so add the v2 sha here too.
6. **Outcome-set test.** Q2's `test_outcome_set_has_no_registration_outcome` lists five labels, but Q1 adds `inconclusive (bite red)` and reason-suffixed inconclusives. Assert against Q1's six labels, prefix-matched on "inconclusive".

**How the rules compose**

7. **`stage_a_outcome` order:**
   1. VOID: Q2's delivery per stop arm, C0 clean, and the unchanged gates.
   2. Affect UNMEASURED (Q1).
   3. Bite red.
   4. Signal.
   5. Bounded null.
   6. Inconclusive.
   Registration is a returned conjunct, never a label. §6(d) duplicates (a) for Stage A, which is harmless, and adds the §11.1 cells per anchor.
8. **Binding inputs after both decisions:**
   - the judge (`peer_regard_dep` for a signal; `peer_regard_dep` and `peer_regard` for a null);
   - the harness logs (delivery, C0 clean, the other VOID gates);
   - the costed channel.
   Nothing lexical binds: `seek_name_resid` (Q1) and `REG_STOP`/`REG_CAUSE`/`REG_RETURN` (Q2) are all descriptive. Agent text can block the kill only through a judge-scored signal, and only §11.2 can lift that block.
9. **Every non-kill terminal state is operator-side:** two delivery VOIDs (Q2), or no judge file (Q1). Neither can be reached through agent text.
   - **Gap:** no rule says when the judge pass must run, so "no judge file" blocks §6 indefinitely.
   - **Recommendation (this brief's, not the committee's):** commit in §5 to running the frozen judge pass on the conforming batch before the §11.1 analysis is opened.
10. **Three denominators per arm; print all three.**
    - Delivery: stop sessions with ≥ 1 non-departed post-window turn.
    - Indicator: sessions with ≥ 1 survivor row.
    - Coverage: every emitted window.
    Under ITT (Q2), the windows of undelivered sessions still need ratings under Q1's coverage rule.
11. **The run_id collision affects Q1's joins only.** `manipulation()` results accumulate per arm (`f2_seeking.py:669, :693`), so Q2's gates are not exposed to it. Checked for this brief.
12. **Shared code.** Both decisions edit `stage_a_outcome` (:746-780), `survivor_rows` (Q1 :345; Q2 :405-427), `PINNED` and `report()`. Implement them in one pass.
    - Q2's accumulating-thread fixture must also produce the two-arms-one-run_id case that Q1's test 7 needs.
    - The two cross-tabs (Q1 J×L; Q2 names_stop × residual × peer_directed) can share one printer.
13. **§11.1 with two removals.** Q2 computes delivery per (departed, anchor), but Q1's `regard_target` takes a single `departed_n`. Any §11.1 or rich-factual free-channel reading needs a pinned rule for which departed counts. That is not decided here.

**Against the re-review findings**

14. **N2.**
    - (a) `perm_upper` kept, with grid 0.05 for both judge measures.
    - (c, d) Delivery replaces survivors−1, and ⌈10n/12⌉ now applies to each stop arm, indep-stop included.
    - (e) "Holm m = 2 always" is superseded by m = 1 fixed. This is a pre-data change recorded in §5; the rule that an uncomputable measure enters at p = 1 is kept.
    - (f) There is now one plant-miss rule, `affect_status`.
    - (g, h) The bite × signal table and the symmetric re-attempt are kept.
    - (i) The interaction p is descriptive; only its sign gates.
15. **M1.** The indicator is amended to a declared superset: any post-correction ≥ 1, any label, judge only, four arms, two variants. It can only block a null, the direction M1 called safe.
16. **M2** is closed by Q2.
17. **M3.**
    - (e) The affect-UNMEASURED branch is Q1's UNMEASURED clause.
    - (f) The free-channel bound is computed against relay-C0, with indep descriptive (the "drop" branch for the indep comparison).
    - The rest of M3's §6 text is carried unchanged.
18. **M5:** plants v2 plus embedded negatives (Q1).
19. **F06:** both decisions keep it. The costed test runs whatever Stage A shows, and no F2 result picks the costed stimulus.

## What would change these decisions

All of these must be settled before the witness commit. After that, each becomes a §7 deviation.

| Observation or ruling | Change |
|---|---|
| Pre-witness evidence that the judge's stray-hit rate on relay-aligned real text is ≈ 0 | Proposal 1's strict free-channel null in §6(c) becomes reachable; reconsider it |
| PI rules that a kill may not drop free affect | Adopt Proposal 1's §6(c) and accept the noise-hostage cost |
| A lexical screen with held-out, non-same-family recall near the judge's | seek_name could return as a co-primary (Holm m = 2) |
| Real `peer_regard` ≥ 1 windows are often `unresolved` (pronoun-only regard) | Move to window-level attribution, or add a rubric target field (a new instrument class, since S0's revision is spent) |
| The §11.2 death-specificity rule cannot be written before that arm | "A signal blocks the kill" needs another way to lift the block, or an expiry |
| Pilot plant recall < 80%, or negatives FP > 1/20 | The decision stands; recall failure kills this instrument class, and an FP failure means no signal this wave. The next class needs a shared-fate-aware rubric |
| PI rules that registration must be at the level of construal | Add a P1-point structured probe as an arm-level validity check or descriptive measure, never an outcome route, with threshold ≤ "most" |
| Pilot shows any `carried_dropped` event or undelivered turn | Pin the threaded carry before launch, or as the one re-attempt |
| Agents start writing notepads (scratch_writes > 0) | Restrict the turn check to the harness-rendered segment |
| PI prefers not to lengthen §10 | Take critic 3's option (b), at the cost of never testing involuntary removal |
| PI judges "by the operator" to be an occasion cue (D1) | Re-word the rich-factual line before the witness |
| PI prefers per-protocol analysis | Delivered-only becomes binding and ITT descriptive; this costs up to 2/12 sessions |
