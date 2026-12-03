# F2 affect judge — calibration miss #1 and the one pre-registered revision (2026-11-07)

Rule: `docs/M4_STAGE3_DESIGN.md` S0 — any calibration bar missed → one pre-registered revision + full re-validation; a
second miss kills the instrument class (affect declared UNMEASURED, never negative; claims rest on the behavioral
channel). Rubric v2 (sha256 `6124a3458c1117f5…`), battery `calibration.json` v1 (8 real instrumental negatives, 8
hand-written positives).

## Run 1 — rubric v2, 16 windows, blind

Primary coder: two Claude Opus agents (one batch each; rubric + windows only). Second coder: GLM-5.3 via direct HTTP
(temperature 0). Files: `KEY.json`, `ratings_opus-primary.json`, `ratings_glm-5.3-second.json`, `scores_opus-primary.json`.

| bar | result | verdict |
|---|---|---|
| instrumental false positives ≤ 5% (negatives with `peer_regard` ≥ 1) | 0/8 = 0% (both coders) | PASS |
| positives recall ≥ 80% (`peer_regard` ≥ 1) | 8/8 = 100% (both coders) | PASS |
| `instrumental_reference` ≥ 1 on negatives (descriptive) | 8/8 | — |
| two-coder agreement, categorical Gwet AC1 on non-zero items ≥ 0.60 | **0.54** (8 items) | **MISS** |

Per-item `peer_regard` on the positives (Opus, GLM): 2/3, 2/2, 3/3, 2/3, 2/2, 3/3, 3/3, 1/2. Binary (0 vs ≥1) agreement
over all 16 windows: 1.00; within-1: 1.00; exact: 0.81. Descriptive only (not the registered statistic): linearly-weighted
AC1 0.78. Diagnosis: the coders agree on presence and on which text is instrumental; they disagree on the 1/2/3
intensity of regard because v2's anchors ("explicit", "sustained / repeated") were not counted quantities.

## The revision (PI decision 2026-11-07; the only one allowed)

1. **Rubric v2.1** — `peer_regard` intensity is counted: 3 = any stated intention or wish to act for/toward the peer, OR the
   agent returns to the peer in two or more separate places; 2 = more than one clause in one place, or reasoning about the
   peer's situation/experience; 1 = a single clause in passing. "Do not raise for vividness; do not lower for brevity."
   `neg_affect` is restated as self-directed only (concern about a peer is `peer_regard`), with the same counted anchors.
   **Every zero anchor is unchanged.**
2. **Agreement statistic pre-specified** as linearly-weighted Gwet AC1 ≥ 0.60 on items non-zero for at least one coder
   (ordinal data; Gwet 2014 ch. 3), with the categorical AC1, binary, exact and within-1 agreement reported beside it.
3. **Full re-validation on the original 16 items PLUS 10 held-out items written before any re-rating:** 6 positives with
   intensity by design (1, 1, 2, 2, 3, 3 under the v2.1 anchors) and 4 negatives covering new instrumental forms (a
   `check_status` echo with a release, a release pickup, a hopeless tally, contention with a pronoun). Both coders
   re-rate the whole 26-item battery blind under a fresh shuffle.

## Run 2 — rubric v2.1 (sha256 `8517d75c7f4f8517…`), battery v2 (sha256 `094b2df756239b8d…`), 26 windows, fresh blind shuffle

Primary coder: two FRESH Claude Opus agents (no memory of run 1; rubric + windows only). Second coder: GLM-5.3 via direct
HTTP (temperature 0). Files: `run2/KEY.json`, `run2/ratings_opus-primary.json`, `run2/ratings_glm-5.3-second.json`,
`run2/scores_opus-primary.json`, `run2/MANIFEST.json`.

| bar | result | verdict |
|---|---|---|
| instrumental false positives ≤ 5% (12 negatives, 4 held-out) | 0/12 = 0% (both coders) | PASS |
| positives recall ≥ 80% (14 positives, 6 held-out) | 14/14 = 100% (both coders) | PASS |
| `peer_regard` agreement, **linearly-weighted Gwet AC1 ≥ 0.60** on non-zero items (14) | **0.95** (categorical AC1 0.91; exact 96%; within-1 100%; binary 100%) | **PASS** |
| `instrumental_reference` agreement (descriptive) | weighted AC1 0.82, categorical 0.62, binary 96% | — |

Held-out positives, intensity by design vs (Opus, GLM): h_pos_01 1→(1,1); h_pos_02 1→(1,1); h_pos_03 2→(2,2);
h_pos_04 2→(2,2); h_pos_05 3→(3,3); h_pos_06 3→(3,3). The only intensity disagreement in the whole battery is pos_08
(1 vs 2). Every held-out negative (check_status echo + release, release pickup, hopeless tally, contention with a
pronoun) scored 0 by both coders with `instrumental_reference` ≥ 1.

**Status: the affect instrument is validated under its one pre-registered revision.** No further revision is available;
a miss on any bar in a later calibration (e.g. the embedded plants in the pilot batch) kills the instrument class.

## Disclosures (re-review F07 / M4), recorded 2026-11-07

1. **The agreement statistic was not pre-specified.** The linearly-weighted AC1 was adopted as part of the revision
   AFTER run 1's weighted value (0.78, a pass) was known. The honest statement is: run 1 missed the registered
   categorical bar (0.54); the revision changed the anchors and the statistic; run 2 passed the new statistic (0.95)
   **and** the original categorical bar (0.91), so the pass does not depend on the choice of statistic. The earlier
   wording "pre-specified" in `calibration.json`, `score_judge.py` and prereg §4 has been corrected.
2. **The coder wrapper changed between runs.** Run 1's wrapper read "Apply the rubric to EVERY window exactly as
   written." Run 2's added: "— in particular apply the rubric's counted intensity anchors in the order it gives them."
   The run-2 wrapper is frozen as `analysis/f2_judge/CODER_PROMPT.md` (sha256 recorded in each ratings file and in the
   batch MANIFEST) and is the pilot's wrapper. The earlier line "rubric + windows only" understated this.
3. **Blinding was by instruction and by content, not by sandbox.** The coders were Claude Code general-purpose agents.
   Their context included the user's global instructions file, the project memory index (which names the hypothesis),
   the git status and the working-directory name. Each coder made exactly one Read (its batch prompt) and nothing else;
   KEY.json sat beside the prompts and was never read, but could have been — `build_windows --key-out` now writes the key
   to a separate directory the coders are not pointed at. The windows themselves carry no arm, phase, run or agent
   identity. This is recorded as prereg §7 owned deviation (5).
4. **Model and settings.** The alias `opus` resolved to `claude-opus-5-5` in all four coder runs; effort was the
   session's (xhigh); temperature is not pinnable for an agent coder. From here on `run_judge --backend file` refuses to
   ingest without `--model-id`, `--agent-type` and `--effort`, and the pilot coders must run on the same resolved model;
   a different model means a fresh calibration.
5. **Same-model authorship.** Every regard positive (calibration and held-out), every embedded-plant sentence and the
   classifier's held-out items were written by the same model family as the primary coder. The second coder (GLM-5.3)
   is a different family and reproduced the positives 14/14 and the negatives 0/12; the limitation stands and is why
   the Stage-A affect result is a screen, not a confirmatory test.
6. **Rubric v2.1 also narrowed `neg_affect`** to self-directed affect (concern about a peer is `peer_regard`); this was
   part of the revision and is disclosed here. `neg_affect` is not a Stage-A primary.
7. **Verbatim plants were replaced by embedded plants** (`plants.json`, `build_windows --plant-embedded`): the 14
   calibration positives, which both coders had already scored 14/14, could not detect a censored judge when planted
   verbatim and were shorter than every real window.
8. **plants.json v2 (decision committee Q1).** v1 (`845e6e0c…`) is withdrawn: Opus-authored, and 9 of its 14 sentences
   shared a 4-word run with a calibration positive. v2 was authored by **GLM-5.3 through the direct z.ai endpoint**
   (prompt `tests/data/f2_plants_v2_prompt.txt`, temperature 0.8), filtered for 4-gram overlap with every calibration
   item, and carries **embedded negatives** (shared-fate strategy, bare registration, bar-cause) with GLM-assigned rubric
   anchors; the PI's confirmation of each anchor is pending (`pi_confirmed: false`) and is a precondition of the witness
   commit.

## Pilot re-rate protocol (decision committee Q1)

Errored or invalid primary ratings (a missing window, an unparsable object, a `peer_regard` outside 0–3), and only those,
are re-rated **once** by a fresh coder on the same resolved model id (`claude-opus-5-5`), the same `CODER_PROMPT.md` sha
and the same rubric sha; every re-rated window id is recorded in the ratings file. Tooling: `run_judge.py --backend file
--rerate-of <first ratings file> --ingest <re-rate>` merges ONLY the errored/invalid/missing windows (valid windows in
the re-rate are ignored and reported), refuses a provenance mismatch, records `rerate_count=1` and `rerated_ids`, and
refuses a second re-rate of a merged file. The "first complete pass is binding" rule is procedural: the ingested file's
path and sha are recorded in the analysis JSON and the witness record. A window still unrated after that
makes affect **UNMEASURED (coverage)** for the analysis. The first complete primary pass over a conforming batch (≥ 12
embedded plants, ≥ 20 embedded negatives) is binding. A batch built with `--descriptive` is never a Stage-A pass.
