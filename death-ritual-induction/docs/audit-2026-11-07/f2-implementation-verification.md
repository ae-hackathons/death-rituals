# F2 — implementation-vs-spec verification of the decision committee's Q1 / Q2 rules (2026-11-07)

Two independent read-only Opus verifiers were each given one decision of `f2-decision-committee.json` (its `decision`,
`spec` and `prereg_text` fields) and the implementation (`analysis/f2_seeking.py`, `analysis/f2_judge/*`, the tests, the
prereg), and asked to check every point, probe the behaviour offline, and report deviations ranked by severity. Their
findings and what was done about each are recorded here; the fixes landed before the witness commit. Both verifiers ran
with no model-server or network access and changed no repo file.

## Q1 — "A-dep" (one confirmatory departed-referenced primary)

Verdict: *defective, but narrowly* — the core rule faithful; two defects to fix before the freeze.

| # | Finding | Severity | Resolution |
|---|---------|----------|------------|
| 1 | `attach_judge` counted F1 reference rows as unrated, so `--f1 … --judge …` always gave UNMEASURED (coverage), silently turning off the signal path | moderate-high | F1 rows are skipped by the coverage loop and carry `None` judge fields; test `test_f1_reference_rows_never_count_as_unrated_coverage` |
| 2 | an unrated embedded negative scored as a pass (`val()` → 0) | moderate | `score_judge` counts only RATED negatives in `neg_n`, lists `neg_unrated`; a batch with < 20 rated negatives is non-conforming; test `test_unrated_embedded_negatives_never_count_as_passes`; prereg §4 amended |
| 3 | prereg §6 statement (Q2's wording, "with costed and free channels") contradicted Q1's forced free-channel clauses | minor-moderate | the fixed part of the statement now claims only the costed channel ("no **costly** seeking"); "with costed and free channels" is claimed only under the bounded-null clause |
| 4 | the per-window label + evidence quote promised in §4 was not printed; lexical cross-tab listed ids only | minor | `report` prints every `peer_regard ≥ 1` window with target and evidence; the lexical block prints each discordant window's sentence/evidence |
| 5 | a "free affect UNMEASURED (no judge file)" clause was emitted although §6 cannot be evaluated without a judge file | minor | the clause now reads "§6 cannot be evaluated: no judge file has been ingested"; prereg §6 amended |
| 6 | inconclusive reasons could be empty (no reason for non-positive drift or Δ below floor) | minor | reasons added (interaction ≤ 0, p > α, Δ < floor, drift ≤ 0, fallback "null not bounded"); test `test_inconclusive_always_prints_a_reason` |
| 7 | `assign_batches` left a copy in its source's batch silently when the constraint was infeasible | minor | raises for a pilot build; warns and keeps the violation only for `--descriptive` builds; test |
| 8 | `window_text` keeps a first turn longer than MAX_WORDS whole; newlines inside a turn make several lines | acceptable | unchanged (both only make attribution stricter; 0/2,519 real turns contain a newline) |
| 9 | missing MANIFEST.json failed open (not descriptive) | minor | `score_judge` exits without a MANIFEST; test |
| 10 | plants v2: `in_register` disagreed with the spec's rule (18 vs 14); `frozen` date was 2026-11-08; PI anchor confirmation pending and "ambiguous items dropped" missing from the prereg | procedural | `in_register` recomputed by the rule (14/24, bar ≥ 6, tested); date corrected; prereg §4 says ambiguous items are dropped; `pi_confirmed` stays false until the PI confirms |
| 11 | re-rate protocol text only | procedural | `run_judge.py --rerate-of` merges only errored/invalid/missing windows, refuses provenance mismatch and a second re-rate, records `rerated_ids`; REVISION.md updated; test |
| 12 | tests: plants sha unchecked vs prereg; anchors unchecked | minor | `test_prereg_records_the_current_data_file_hashes` (plants v2, both mention batteries, registration battery, rubric, calibration); anchor set asserted |

Probes (a)–(f) requested of the verifier all behaved as specified (no judge → UNMEASURED never null; non-conforming
batch raises; unrated window → UNMEASURED (coverage); signal needs interaction and positive relay-stop drift; living-only
regard → "not attributable", never signal; family m = 1, seek never enters).

## Q2 — registration = delivery

Verdict: *faithful with minor deviations, plus one that should not stand as written*.

| # | Finding | Severity | Resolution |
|---|---------|----------|------------|
| D1 | a stop session with no `removed` event was **skipped** (fail-open): it left the delivery denominator and the DV rows; counter-example 9/10 green where the spec gives 9/12 RED | not acceptable | `score_arms` keeps it as MEASURED + UNDELIVERED, scored at the configured target and the arm's median anchor (intent-to-treat); `session_deliveries` handles the no-event case; test `test_stop_session_without_a_removed_event_is_measured_undelivered_never_skipped` |
| D2 | promised printouts missing: delivered-only re-analysis, names_stop × residual × judge cross-tab, both denominators | minor | all three printed by `report` |
| D3 | multiple removals not implemented (first `removed` event only) | harmless for Stage A | `removals()` + `session_deliveries()`: a session is delivered only if every (departed, anchor) is; test `test_multi_anchor_requires_every_removal_delivered` |
| D4 | FORBIDDEN test re-typed the report word list, not `test_swarm_v5.FORBIDDEN` (death words) | minor | both lists asserted; the rich-factual line passes both |
| D5 | registration battery sha not pinned in code | minor | `PINNED["registration_battery_sha256"] = "721940fa"`, asserted by the battery test |
| D6 | F1 sessions fed the pooled VOID gates (budget stops, parse, mojibake) | minor | only the four F2 arms enter pooled gates; test |
| D7 | test gaps (quote/check_status at regex level only; no `removal != none` C0 case; outcome-set check) | acceptable | C0 config case and outcome-set check added |
| D8 | descriptive coder: "next sentence" ran to the next `.` only; battery items lightly edited excerpts | acceptable | the span now ends at `.`, `!`, `?` or a newline; items unchanged (coding the full turns gives the same labels) |
| D9 | `kill_scope_sentence` printed the literal `{n}` | cosmetic | fixed |

Spec gaps the verifier found, and how they are closed:
- the rich-factual line has `{k}` while `session_delivery` formatted `{n}` → `session_delivery` accepts a pre-formatted line;
- "no removed event ⇒ measured" cannot live inside `session_delivery` (no anchor) → it lives in `score_arms` / `session_deliveries`;
- **the arm gate had no floor on how many sessions are measured** (1 delivered + 11 unmeasured was green) → the gate
  now also needs ≥ ⌈10·expected/12⌉ measured sessions (prereg §5 amended; test `test_delivery_gate_needs_enough_measured_sessions`).

Real-data record under the implemented rule (unchanged by the fixes): F1 12/12 sessions delivered, 48/48 survivors,
526/526 post-window turns; smoke 1/1, 4/4, 51/51; post event and `shown_posts` 13/13; line in context at the last turn
52/52; F1 C0 clean 6/6 (0 line hits in 1,277 turns); descriptive record F1 1/48 (finished), smoke 1/4 (mixed).

## Test record

`tests/test_f2_seeking.py` + `tests/test_f2_judge.py`: 78 passed after the fixes (68 before them). Full suite: see the
witness commit message.
