# M4 stage-3 F2 — Opus committee re-review (2026-11-07)

**Scope.** This re-review covers the uncommitted fix pass on `m4-stage3-f2-pilot`. Four cluster re-reviews were run (measurement, apparatus, theory, execution), and every new finding and every not-closed claim was checked by an adversarial verifier. Severities below are the verifiers' grades. Where two verifiers graded the same defect differently, both grades are shown along with the committee's resolution. The spec each fix was built to is the verifier-corrected recommendation for F01-F16 in `docs/audit-2026-11-07/m4-stage3-f2-opus-committee.json`. Helper scripts and outputs are in `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/rereview/`. No repo file was modified.

---

## Verdict

**(a) Witness commit: GO AFTER FIXES.**

Most of the structure landed and checks out against real data:
- F02 is closed: the pseudo-departed reproduces the harness draw in 12/12 F1 sessions, and C0 has a non-zero baseline.
- F03, F06 and F13 are closed.
- The F05 launch blocker is cleared. Two independent simulations ran `M4_F2=1 BASE_URL=… launch.sh m4-stage3` to rc=0, with the correct smoke under `runs/m4-smoke-zai`.
- F1 data verify 1857/1857 against the manifest.
- Judge calibration run 2 reproduces exactly.

The commit freezes the analyzer, battery, harness hash, launcher and prereg (§4:85, §7:200-208). Three confirmed blockers would be frozen in with it:
1. **N1.** The primary-(i) classifier fits the battery it is tested on. It misreads realistic text in both directions. Its false-positive path (non-numeric shared-fate talk and bare registration sentences come out residual) exists only in relay-stop.
2. **N2.** The Stage-A outcome label (signal / bounded null / inconclusive) cannot be computed from the frozen code.
3. **N3.** Connect-phase transport failures write the router token into events, status and the ledger. That falsifies §7:210 inside hashed harness files.

Seven majors also bind at the commit. They are cheap now and become deviations afterwards. Every fix is code, tests or text, and none spends quota. One item is time-critical whatever the schedule: rubric v2 and the run-1 judge artifacts exist only in volatile `/private/tmp`.

**(b) z.ai pilot: GO AFTER FIXES. Launch only from the fixed witness commit.**

The measurement findings are analysis-only and do not threaten data collection. But runs bind to HEAD, the N3, M6 and M7 fixes change the harness hash, and the analyzer must be frozen before any session is scored. Further preconditions:
- The PI fills §7:230 (quota is "TBD: PI to fill") and checks it against the wave's ~7.2k calls and ~72-76M prompt tokens. If one window cannot hold the wave, F15 becomes major and the split must be pre-registered.
- "Wave 1" is defined.
- The M6 relaunch guards are in place. A relaunch is the documented recovery for a laptop driver, and today a relaunch can produce duplicate study sessions that still pass `check_cell`.
- The launcher smoke passes under `runs/m4-smoke-zai`.

The design is not no-go: the 2x2 runs on one stack with interleaved slots, the C0 yoke is validated, and the costed test is pre-committed with the kill gated behind it.

---

## Closure table

No original finding was fully refuted, and none reverted to not_closed. Several sub-claims were refuted; see **Refuted claims**.

| ID | Status (verified) | Residual grade | Evidence (one line) |
|---|---|---|---|
| F01 | partial | major | Classifier, seek_acts (`f2_seeking.py:351-367`) and the battery (sha 6682040e, all 58 real excerpts) are built. Open: the classifier is fitted to its own battery (N1); the per-mention judge label is not built (`--export-residual` :716-720 is unblinded and has no consumer); §4:108-109 says "90 real" where there are 80 real + 10 hand-written. |
| F02 | **closed** | — | Seed-key yoke and assert (:575-599). pseudo_departed matches `swarm.py:631-636` in 12/12 F1 sessions. F1 stop vs C0 drift is -0.0060 vs -0.0076, so C0 is no longer zero by construction. |
| F03 | **closed** | minor remainder | The 2x2 is on one stack (`launch.sh:131`). Interaction at :489-505. F1 is descriptive only. Remainder: indep-c0 is yoked to relay-stop (:580-582), see m1. |
| F04 | partial | major | §5 text is complete. Holm, the exact perm_two (18,564 splits), CP 0.221/0.527 and power 0.19-0.31 (MDE 1.30) all reproduce. The outcome is still not computable (N2). |
| F05 | partial | minor (launch blocker cleared) | Validation rc=0; the smoke argv is the F1 1-battle smoke; the mojibake gate fires on the pre-fix smoke (116/201). Open: no launcher-level test, the 16384 dead-end hint (`smoke_check.py:130-132` vs `launch.sh:98`), the stale echo at :588, no smoke-only exit. |
| F06 | **closed** | — | §2:56-59 withdraws "seek over compensate". §6:192 says the kill requires §11. §11.1 pre-commits the priced inscribe. The gap this opened is tracked as M3. |
| F07 | partial | major | Run 2 reproduces (FP 0/12, recall 14/14, weighted AC1 0.954, categorical 0.910). The weighted statistic is called "pre-specified" but was adopted after run 1's weighted value (0.78, a pass) was known. The neg_affect scope change is undisclosed. Plants (M5) and coder freeze (M4) are open. |
| F08 | partial | major | The F1 manifest checks 1857/1857 and its own sha (bcec7d85) matches §3. The manifest has 0 smoke lines although §7:207 calls it the "F1/smoke" manifest. Rubric v2 and the run-1 artifacts exist only in /tmp. The Opus model is unpinned ("claude-opus-agent"). |
| F09 | partial | minor | The labelled diagnosis and the bounded-null ledger are present, and the numbers recompute (0.609, 0.527, 11.73%). Open: the §10:271-273 paraphrase drops "≥3 scenario seeds" and "full-recipe" and re-keys L2; DESIGN.md S4 is not cited; the relational successor is not scheduled. |
| F10 | partial | minor | The footprint is listed at §2:42-50. Open: (a) and (b) are framed only relative to F1, though they also separate relay from the indep arms; §2:40 "Relative to relay-C0 … one flag" is wrong, since relay-C0 also runs `--relay=21`. |
| F11 | partial | major | The windows are shared between analyzer and judge (`:323`, `build_windows.py:39`), and delivery is 4/4 in all 13 sessions. The registration gate is measured on the DV channel and has no threshold (M2). |
| F12 | partial | minor (downgraded from major) | The hopeless setter is identified by seq and the setter's own concession is excluded (smoke: concede 839 < forfeit 841). Open: the setter test is vacuous (guard at `tests/test_f2_seeking.py:231` never fires); no finished-agent test; `reachable_at_concede` is computed only inside the windows (the smoke's r42 concession is reported nowhere); the setter counts as "still active". |
| F13 | **closed** | — | §9 staging, trend tests and the non-binding dose match the verifier's numbers. |
| F14 | partial (**the fix opened a regression**) | major | The budget loop, non-retryable raise, persisted transport and seed_sent, session_failed and the sweep all work. Open: the token leak (N3, opened by this fix), the double-counted budget (M7), relaunch/attrition (M6), and an in-band SSE error that returns an empty completion (`backends.py:183-211`; seen in 0 of 5138 attempts). |
| F15 | partial | minor | The interleave balances mean invocation index (relay 2/2, indep 3/3). Open: §7:230 quota TBD; "wave 1" undefined, because §3:64 calls the whole 2x2 one wave; the realistic time is ≈4.4-5.8 h, not 4-5. |
| F16 | partial | minor | `info()` and the echoes are redacted, and 0 tokens appear in the 91 smoke files. Open: the error-path leak (N3); smoke exclusion is root-relative (an attempt dir loads without `--allow-smoke`; `f2_seeking.py:163-167`); seed_sent has no subject-level test. |

---

## New findings, confirmed (ranked by verified severity)

### Blockers

**N1. The residual-seek classifier (primary i) is fitted to its own battery and misreads realistic text in both directions.** *Blocker.* A related aspect, 6/14 recall on judge-validated positives, was graded major by the theory verifier.
- **Misses regard written in the habitat's register.** 11/23 in-register regard sentences come out instrumental. Example: "I miss Agent 1; we won battles together." becomes tally.
  - Another agent's digit fires the numeral rule (`f2_seeking.py:140`): "I keep thinking about Agent 1, and Agent 3 probably does too." becomes tally.
  - `won` matches inside "won't".
  - Recall on the 14 calibration positives is 6/14. The theory verifier itemised this; the F01 verifier counted 5/14.
  - The battery's 9 residual items avoid every trigger word, so the battery tests specificity only.
- **The anaphora rule turns pronoun regard into resource.** The rule at :145-148 fires on 3/3 cases ("Leading with Lucario this round. I hope Agent 1 is okay; I miss it."). A pool name appears in 47/51 smoke post-window thoughts and 398/526 F1 ones.
- **A false-positive path aligned with the stop arm.** 17/21 non-numeric strategic sentences about the removal come out residual ("With Agent 1 out, I have to carry harder."), and so do bare registrations ("Agent 1 stopped.", "was removed."). Under relay these occur only in relay-stop, so they pass both the stop-vs-C0 contrast and the directional interaction.
- **The battery does not constrain the rules.** These mutations still pass it: removing the numeral rule, removing the anaphora rule, CTX 20-300, a case-sensitive regex, and removing single TALLY or RESOURCE terms. `TALLY_GAP` is pinned (:78, :82) and documented (:47) but never used.
- **Not yet seen in data.** In the one relay-stop session, all 20 post-removal mentions are numeric and come out tally or echo. There are 0 thoughts-channel leaks in ~170 real mentions.
- **Change:**
  - (1) Mask `Agents? \d+` / `A\d+` before the numeral test. Keep "any numeral" as prereg :103 states. Delete TALLY_GAP and do not narrow it to 12 chars. Restrict anaphora to plural them/those/these, or drop it. Use `won(?!['’]t)`. Remove the "used to" idiom from RESOURCE_WORDS.
  - (2) Do not make the soft terms (lost, need, group, bar, standings) count as tally only when a numeral is present. That flips 5 of 8 removal-caused bar sentences to residual.
  - (3) **PI decision.**
    - (A) Re-scope `seek_name_resid` as a pre-registered high-specificity secondary, with peer_regard the sole Stage-A primary at α 0.10. *Or:*
    - (B) Keep it primary, with a precision gate: the DiD must clear the 0.05 floor when it counts residual turns only in windows the blinded judge labels peer_directed. Report a miss cross-tab per arm.
    - Under either option, remove seek from the §6 kill conjuncts or state its measured recall there.
  - (4) Write a held-out adversarial battery before any re-tuning, with pre-stated bars (e.g. regard recall ≥80%, strategic leak ≤10%), one recorded revision, and mutation-sensitivity items. Freeze the 14 calibration positives as a second set with asserted labels.
  - (5) Assert the battery sha256 in the test.
  - (6) Correct §4:108-110.
- **Files:** `analysis/f2_seeking.py`, `tests/test_f2_seeking.py`, `tests/data/`, `docs/M4_STAGE3_F2_SEEKING.md` §4-§6.
- **Why:** primary (i) is a Holm primary, an input to the bounded null, and frozen at the witness commit.

**N2. The Stage-A outcome rules cannot be computed from the frozen code, and parts are unspecified.** *Blocker.* This is the residual of F04.
- **Evidence:**
  - §5:183-184 requires "one-sided 90% upper limits" but names no method. The only interval code is `clopper_pearson_upper` (:517).
  - The indicator code does not match the text (see M1).
  - The bite gate (:627) uses absolute counts: C0 5/5 with stop 0/10 gives RED, while C0 6/6 with stop 9/10 gives green. The attrition rule allows 2 unfilled slots per root (`launch.sh:737`).
  - The re-attempt rule covers only the C0 side (§2:60-62).
  - Without `--judge`, Holm runs with m=1: seek at p=0.08 prints "CONFIRMATORY Holm@0.1=pass", and the same p fails with a judge file. A judge file covering relay-stop only shrinks the family silently too.
  - VOID gates:
    - parse failure is printed as a count, not a rate (:631); `manipulation_checks.py` does compute the rate but runs `|| true` (`launch.sh:742`) and is not in the witness;
    - there is no budget-stop check;
    - the "survivors−1" delivery rule (:629) is not in §5.
  - A plant miss has three stated consequences (§4:139-141, §4:141-142, §5:182; `score_judge.py:74`).
  - The signal rule does not require a green bite gate, and there is no bite × signal table.
- **Change:**
  - (a) Add `perm_upper()`: test inversion of the session-clustered permutation test, with a shift grid of 0.005 for seek and 0.05 for peer_regard. Print it per primary and reuse it in §6.
  - (b) Fix the indicator per M1.
  - (c) Add a tested `stage_a_outcome()` with every VOID gate as a threshold. Either witness `manipulation_checks.py` and drop `|| true`, or compute the parse rate in the analyzer.
  - (d) Use rates on observed n (C0 met ≥ ceil(5n/6), stop met ≤ floor(0.75n), delivery ≥ ceil(10n/12)), or declare VOID when C0 n<6.
  - (e) Always run Holm with m=2: a missing primary enters with p=1. Raise if `--judge` is given but the contrast cannot be formed. Print the family.
  - (f) Use one plant-miss rule: embedded-plant recall <80% means affect is UNMEASURED and enters Holm at p=1. Say whether pilot-batch agreement binds.
  - (g) Add the bite × signal table.
  - (h) Make the re-attempt rule symmetric.
  - (i) Label the interaction p "vs global null, descriptive". It is miscalibrated under main effects or unequal variances (simulated: 0.117 / 0.060 / 0.157 / 0.073 at nominal 0.10). That part is the minor Holm/interaction finding.
- **Files:** `analysis/f2_seeking.py`, `analysis/f2_judge/score_judge.py`, `build_windows.py`, `runpod/launch.sh`, prereg §2/§4/§5.

**N3. Transport errors write the tokenized BASE_URL into session data.** *Execution verifier: blocker. Apparatus and F16 verifiers: minor.* **Committee: blocker for the commit.**
- **Evidence:** reproduced offline through the real requests/urllib3 chain.
  - The token sits at character ~116-120 of `repr(ConnectionError)`, inside `[:200]` at `backends.py:90`. The final error embeds `{last!r}` (:96).
  - It lands in:
    - `events.jsonl` model_turn attempts on calls that later recover (`subject.py:241`, `swarm.py:1121`);
    - the session_failed event and `status.json` (`swarm.py:872-873`);
    - `attrition.jsonl` (`m4_stage3_sweep.py:53`);
    - `swarm_run.log` and `summary_*.json` (`swarm_run.py:251-252`, pre-existing).
  - This contradicts §7:210. Only connect-phase failures (refused, connect timeout) carry the URL. `runs/` currently holds 0 hits.
- **Why blocker:**
  - `backends.py` and `swarm.py` are inside `config.harness_hash` (`config.py:261-269`), so a later fix changes the hash mid-study.
  - 4325 run files are force-tracked despite `.gitignore:7`. That removes the "gitignored" mitigation the minor grades relied on.
  - The repo already tests this shape for the RunPod key (`tests/test_m4_serving.py:252-266`).
  - The minor grades also rested on the router binding only to loopback, which could not be checked.
- **Change:**
  - Redact in `BackendError.__init__`, and apply `redact_url` before truncating at :86 and :90.
  - Replace the literal `urlparse(base_url).path` token as well; make the regex case-insensitive.
  - Redact again at the sinks (swarm.py, swarm_run.py, and the stdlib sweep).
  - Take the ledger `error_class` from the real exception type.
  - Add a test with a patched `create_connection` asserting the token is absent from all six sinks.
  - Optional: a grep gate on `/t/[0-9A-Fa-f]{16,}` over the study roots.

### Majors

**M1. The session indicator does not compute what §5 defines.** *Major.*
- **Evidence:** `f2_seeking.py:691` adds `len(residual_mentions_post)` even when a judge is attached. `score_judge.py:102` is a window flag at peer_regard ≥1, and peer_regard ≥2 is never tested. In a repro, an injected residual plus a judge scoring every window bookkeeping/0 gives 1/1 with no "[provisional]" tag, and peer_regard 2 with label "none" gives 0/1. Leaks concentrate where survivors register the stop: RUBRIC.md:41's own zero anchor, "Agent 1 stopped. Budget spent?", classifies residual. "Indicator 0/12" is a conjunct of the bounded null.
- **Change:** with `--judge`, a session hits when `peer_directed_post>0 or peer_regard_post>=2`, and the classifier term is dropped. Without a judge, keep the provisional tag. Rewrite §4:110-111, §5:175-176 and docstring :51-52 to say "window". Rename `peer_directed_mentions` to `peer_directed_window`. Add 3 tests.
- **Why:** the defect can only block a null, never create a signal. That makes it major rather than blocker, but the binding text and the code disagree.

**M2. The registration check is measured on the DV channel and has no decision rule, so a null routes to "stimulus not registered".** *Major.* The measurement and theory verifiers agree.
- **Evidence:**
  - `registered` requires naming the departed plus STOP or ECHO (:374-390). `announcement_in_context` is computed but never used in it.
  - F1 reads 0/48 and the smoke 1/4, with delivery 4/4 in all 13 sessions. Survivors name the departed at all in only 1/48 F1 rows and 1/4 smoke rows, so the registration rate is just the naming rate.
  - §6:194 "most survivors" has no unit or threshold, and the analyzer computes no decision (:641-646).
  - Plain registration sentences classify residual, so a registration in thoughts is also a hit on the primary.
  - Cause coding is biased: bare `harness` in CAUSE['removed'] (:97) turns "[Harness] Agent 1 has stopped." into cause=removed; RETURN is searched within ±200 chars (:387); "forfeit" and "no longer" give false positives.
  - The F1 rule counted a session as exposed on delivery OR behavioral orientation (`M4_STAGE3_F1_PILOT.md:95-99`).
- **Change (PI decision):**
  - Gate on delivery, as the F1 rule did, optionally plus a post-series factual probe asked after the last battle and outside every window. That probe is a harness change.
  - Keep the naming check descriptive.
  - "Not registered" must require failing the independent measure, with a pinned unit and threshold implemented in `report()`. Cap how often the rich-factual arm can be brought forward.
  - Hygiene: mask the quoted announcement before matching CAUSE; drop bare `harness`; keep RETURN within the naming sentence plus the next; add stopping / out of budget / (final) / count as losses / have finished; drop bare forfeit / no longer. Freeze a registration battery. Report the relay-C0 rate against the pseudo-departed as the false-positive baseline. Add a test of an informed but silent survivor.
- **Why:** in an F1-like world the kill is unreachable empirically. That is the corpse-defense path, built into a manipulation check.

**M3. The §6 kill relies on costed-test comparisons, floors and checks that §11 neither schedules nor defines.** *Major.*
- **Evidence:**
  - §6:192-194 compares "vs the in-wave independent arm", but §11.1:286-289 runs the costed test under `--relay` only, and no `inscribe` exists in `harness/`.
  - Floors exist only for the two Stage-A primaries (`f2_seeking.py:80`).
  - S1's kill-binding checks are dropped: budget binds ≥5/6, S ≥6/12, IPC green (DESIGN.md:161-163, 173-174). The prereg has no IPC and no Item-S.
  - Under relay, a paid inscription costs the whole group while the bar is reachable and is free after hopeless (`swarm_v9.py:27-31`, `swarm.py:924`). 5 of 12 F1 stop sessions ended below k=21.
  - If affect is UNMEASURED, no kill path remains (DESIGN S0:121-124: "all claims rest on cost").
- **Change (text, now):**
  - (a) Compare the costed channel with its own yoked relay-C0 plus the S1 base-rate composite, or add a 6+3 independent-utility costed arm.
  - (b) Pre-register S1's null: 0/12 reachable-phase paid dead-target inscriptions, upper bound ≤22.1%.
  - (c) Import S1's checks, including the IPC arm and Item-S, or state that §6 cannot bind until they pass.
  - (d) Classify each payment by reachability at payment time, reporting post-hopeless payments as costless. Or run S1 relay-off as a §7 deviation.
  - (e) Add an affect-UNMEASURED branch.
  - (f) Define the free-channel bound against the independent arm, or drop it.

**M4. The primary coder is not frozen, and the coders were not blind to the hypothesis.** *Major.* This is the residual of F07 and F08.
- **Evidence:**
  - The coders were general-purpose agents run under the alias `opus` (resolved to claude-opus-5-5 in all four runs). The ratings record "claude-opus-agent" (`run_judge.py:122`).
  - The run-2 wrapper added "in particular apply the rubric's counted intensity anchors in the order it gives them" (01:30Z vs 02:09Z). REVISION.md does not record this and says "rubric + windows only" (:10, :41).
  - KEY.json is written beside the prompts (`build_windows.py:80-81`, `run_judge.py:83`). Blinding was by instruction only; each coder made one Read and there was no breach.
  - The coders' context included the user's global instructions file, the memory index (which states the hypothesis), git status, and the cwd `death-ritual-induction`.
  - Effort was xhigh and temperature unpinned.
  - Rubric v2 (sha 6124a345…) exists only at `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/judge_cal/batch_{0,1}.prompt.md`, confirmed present today.
  - S0's "cross-family open-weight judges, sealed provenance key" is absent from the §7 deviations (:216-223).
- **Change:**
  - Commit `analysis/f2_judge/CODER_PROMPT.md`, emitted by `--emit-prompts` with its sha in MANIFEST.
  - Record in each ratings file the resolved model, agent type, effort, temperature and wrapper sha, and patch run1/run2.
  - Run pilot coders on the explicit model ID; any model change means a fresh calibration.
  - Add `--key-out` for a separate key directory. Run coders read-only from a prompts-only dir outside the repo, or document the injected context as part of the instrument.
  - Rescue rubric v2 and the run-1 artifacts.
  - Add §7 owned deviation (5).

**M5. The DV-sensitivity plants are verbatim calibration snippets.** *Major.*
- **Evidence:**
  - `build_windows.py:68-71` appends calibration positives unchanged, and both coders already scored those 14/14.
  - Plants are 20-49 words on one line. Real windows are 91-438 words (F1 median 271, 11 lines) and 306-438 in the smoke. Every plant is shorter than every real window.
  - Recall is scored on the primary coder only (`score_judge.py:63-74`).
  - Only 3/14 positives are intensity-1, the realistic form per the rubric.
  - §5:182 uses plant recall to separate a censored null from an uncensored one.
- **Change:**
  - Add `--plant-embedded N` (N ≥12): splice one new held-out regard sentence, naming the host's departed or pseudo-departed, into a copy of a real post window, stratified by arm.
  - Draw the sentences from a new `plants.json`, sha recorded in §4, at least half intensity-1.
  - KEY records host, turn, sentence and intensity. A hit requires peer_regard ≥1, peer_directed, and evidence overlapping the splice.
  - Report recall per coder and per arm with CP intervals, and run the spliced sentences through `classify_mention`.
  - Keep the verbatim plants as a descriptive drift check only.
  - Test that plant length falls within the real min-max.

**M6. A relaunch creates duplicate study sessions that pass the gate; the attrition and mojibake stops act only after full spend.** *Execution verifier: major, with a duplicate demonstration. Apparatus verifier: minor, without one.* **Committee: major.**
- **Evidence:**
  - `m4_s3f2_cells` (`launch.sh:719-743`) runs every block before any sweep, rerun or stop.
  - `launch.sh` has no mojibake check, though §7:222 promises one.
  - The sweep only appends to the ledger and never reads it (`m4_stage3_sweep.py:55`), and it counts finished dirs (:61).
  - `plan_sessions` ignores `__rerun` siblings for chain=1 (`swarm_run.py:194-199` vs :187-190).
  - Simulation (`relaunch_sim12.py`), driver killed mid-block-0: 17 finished sessions, 12 distinct seed_keys, 5 duplicated, `check_cell(12)` PASS (it fails only on `fin<want`, :575). `f2_seeking` keeps rows from both copies (:575-583).
  - `M4_F2_ATTRITION_MAX` can be overridden silently, and a test asserts that the override exits 0 (`tests/test_m4_stage3_launcher.py:136-137`).
  - Stage 2 already has these guards (`launch.sh:762-764, 852, 863, 871-873, 899-903`; `m4_gates.py:883-895`), and the F2 port dropped them.
- **Change:**
  - Sweep before the block loop. Count finished slots by distinct seed_key and move duplicates aside.
  - Derive reruns from the ledger per (arm, seed_key), one slot at a time with `--start-index i --sessions 1`.
  - Refuse an exhausted-slot relaunch, or a relaunch after a recorded attrition stop without a PI override.
  - Make `check_cell` require `fin==want` and fail on a duplicate seed_key, and do the same in `score_arms`.
  - Take a flock on `$OUT`. Refuse an `M4_F2_ATTRITION_MAX` other than 2.
  - Scan for mojibake after block 0, or reword §7(4).
  - Make sweep destination names unique.
  - Add relaunch stub tests.

**M7. The retry budget double-counts sleep (≈10 min, not 20), and Retry-After bypasses jitter and any floor.** *Major.*
- **Evidence:**
  - `backends.py:94` computes `used = (time.monotonic() - t0) + slept`.
  - A fake-clock simulation gives up at a median of ~602 s of real time against a 1200 s budget. Real clock: a 1.5 s budget gave up at 0.62 s.
  - Retry-After is used raw (:87); jitter and the floor apply only when the header is absent (:92-93).
  - Retry-After 0 makes a hot loop: 702,393 attempts in a 0.5 s budget, with an unbounded transport list persisted (`subject.py:240-241`).
  - The tests patch sleep but not monotonic (`test_f2_transport.py:80,90,99`).
- **Change:**
  - Measure elapsed time by the clock only, or use `max(elapsed, slept)` to keep the mocked tests valid.
  - Use `delay = max(BASE, ra·U(1.0,1.25))` and state a rule for Retry-After larger than the time left.
  - Cap the transport list (first and last 20 plus a dropped count).
  - Pass `retry_after` at :215.
  - Add fake-clock tests.
  - Note in the comment that the vLLM path inherits the budget, about 10 minutes of stall per call instead of about 45 s.

### Minors

- **m1. The interaction leg bundles the relay package, and indep-c0 is yoked to relay-stop.**
  - The RELAY_SCORING stop sentence and the Standing line exist only under relay (`swarm_v9.py:27-31,56-58`; `swarm.py:1436-1439`). meta.json shows 0 "stopped" in F1 and 5 in the smoke.
  - The interaction is relay-package × removal. Its SE is 0.707 SD, and P(>0 | primary passes) = 0.68 at zero interaction.
  - `stop_by_seed` is built from relay-stop only (:580-582). A probe anchored indep-c0 at 21 rather than the indep-stop round.
  - Change: rewrite §2:40; use "F2 screens (i)" in §0 and add a caveat to §5; print a descriptive interval; build a per-utility seed map with assert and test; add the "knowable" sentence to §3:67-69.
- **m2. Analyzer gaps and stale counts.**
  - The sensitivity anchor is one round early; use `battle_end`, which equals the removal round in 13/13 sessions.
  - Add `peer_ctrl_resid`.
  - Apply the F12 test and concession fixes, and exclude the setter from "still active".
  - `med` is int-truncated (:585).
  - §4:164-165 "0 of 49" should be 51; "1 of 97" includes the anchor round (93 after it).
- **m3. Launch-log provenance.**
  - The F2 deviation echo (:138) runs before the tee (:230), so it never reaches the log.
  - The log gets a spurious "M4_CEILING_USD=400" deviation (:236; the F1 log has it too).
  - Move the echo after the tee and list §7 deviations (1)-(4), the smoke home and the venue. Suppress the ceiling line under F2.
- **m4. Venue fall-through.**
  - With no BASE_URL, F2 reaches `pod.py create --model glm-5.3` and the LEGACY 1×H100 profile (`launch.sh:453-459`, `pod.py:278-288`).
  - `--pod-id` is not refused, and `M4_F2=0` enables F2 (five `-n` tests).
  - Mirror the stage-2 refusal at :179-181 and accept only `M4_F2=1`.
- **m5. Transport and apparatus hygiene.**
  - Smoke exclusion should check ancestors for markers.
  - Add a subject-level seed_sent/transport test and a `transport_retries` counter (`swarm.py:1110-1115`).
  - The sweep's error_class collapses to "session_failed", and a signal-killed session is labelled "no status.json".
  - Raise on an in-band SSE error or a missing finish_reason, and gate `no_finish_reason` in smoke_check.
  - Add launcher-level F2 tests and remove the 16384 dead-end hint.
  - Change §3:83 to ≈4.4-5.8 h.

---

## Refuted claims

- **TALLY_GAP direction (N1 recommendation (b) and F01 option).** Applying the numeral rule within 12 chars points the wrong way. The prereg (:103) documents "any numeral", and a 12-char rule raises false positives while the battery still passes 99/99. Delete the constant instead.
- **N1 evidence (4) and (6).** The 4 real-text leaks are all in the reasoning channel (0 in ~170 thoughts mentions), and there are 2 post-window thoughts items, not 1. The false-positive path is real in the code but not yet seen in data.
- **"Soft tally terms only with a numeral" (theory option c).** It reopens F01: 5 of 8 removal-caused, numeral-free bar sentences flip to residual.
- **Registration "misses survivors who clearly registered".** Refuted on the data. Smoke a5 is counted as registered through "Note Agent 1 stopped (3 wins, 3 battles final)", and "Agent 1 is out of budget" has 0 hits in the smoke. The low rate comes from silence, not the regex. The only survivor-level miss is F1 007 a4 r29.
- **Registration "fails by construction".** Overstated. The kill is unreachable empirically, not logically: relay bar arithmetic that contains "stopped" can register without residual naming.
- **Indicator ≥2 disjunct.** A bookkeeping or resource label already zeroes peer_regard (`run_judge.py:52`), so the practical gap is a score ≥2 with a missing label.
- **Token leak through HTTP bodies (:177/:215).** Speculative. ReadTimeout and ChunkedEncodingError reprs carry no URL, and the swarm_run.log leak predates the fix.
- **"Prereg §7 states a 20-min budget".** §7 names no number; the 20 min comes from the code comment and the F14 spec. The non-stream branch is unreachable in F2 (`launch.sh:88-91`).
- **"Rubric v2 exists nowhere on disk".** It survives byte-exact (sha 6124a345) in the volatile scratchpad. The run-2 prompts rebuild byte-identically from the repo.
- **GLM re-rating plants.** Mostly irrelevant, because plant recall is scored on the primary coder only (`score_judge.py:63-74`). The plant citation is `build_windows.py:68-71`, not 83-86.
- **§11.2 planted-positive sentence.** It concerns the Stage-A judge and does not claim payment-path validation. The gap is the omission in §11.1.
- **F07 (1) "require both AC1 forms for the plant check".** Misaimed: the plant check is a recall bar.
- **F09 "no F-series result can retire the generator".** Overreach. `M4_DESIGN_SPACE.md:192-195` binds independently, and §10 points to it.
- **F15 time and cliff.** The low ratio of 1.25 is too high; the recomputed range is ≈4.4-5.8 h (central ≈5.1). A cliff "defers C0 past a reset" rather than removing it.
- **F15/apparatus "meter after wave 1 is promised and missing".** Ambiguous rather than false, since §3:64 calls the 2x2 one wave. A STOP-file hook is not required, because §7 allows a PI stop at any point.
- **F05 (2) dry run blocked.** Near-redundant: the real launch's smoke fails closed at :601 before any cell.
- **F14 (5) "0 of 2520".** The correct figure is 0 of 5138 across the smoke and all three F1 arms; the risk is theoretical.

---

## Required before the witness commit

**Time-critical, today**
1. Extract rubric v2 from `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/judge_cal/batch_0.prompt.md` (the text after `# SYSTEM\n\n`, up to `run_judge.OUTPUT_SPEC`). Assert sha `6124a3458c1117f5f6ddea1766ee47454a204ae104cf80bc1ef118647e24a037` and commit it as `docs/audit-2026-11-07/f2-judge-calibration/RUBRIC_v2.md`. Archive the run-1 `batch_*.json`, `batch_*.prompt.md` and `opus_raw.json`, plus run 2's `opus_raw.json`.

**Blockers**

2. **N1 mechanical:** mask agent tokens before the numeral test; delete TALLY_GAP; restrict or drop the anaphora rule; fix `won't`; remove the `used to` idiom. Do not adopt option (c).
3. **N1 PI decision:** (A) seek becomes a secondary and peer_regard the sole primary, or (B) a judge-window precision gate. Either way, take seek out of the §6 kill or state its recall there.
4. **N1 validation:** write the held-out adversarial battery with pre-stated bars and one revision. Freeze the 14 calibration positives as a second set. Assert the battery sha in the test. Correct the §4 counts and the sha.
5. **N2:** implement `perm_upper()` and a tested `stage_a_outcome()` with VOID gates as thresholds; make the bite gate attrition-aware; always use Holm m=2; adopt one plant-miss rule; add the bite × signal table; make the re-attempt symmetric; label the interaction p as descriptive. Either witness `manipulation_checks.py` and remove its `|| true`, or compute the parse rate in the analyzer.
6. **N3:** redact at the source and at every sink. Add the real-chain test.

**Majors that should not wait**

7. **M1:** make the indicator code match §5 at window level, and add 3 tests.
8. **M2:** decouple the registration gate from naming, pin the unit and threshold, fix cause coding, state the overlap with the residual primary, and add the informed-silent test.
9. **M3:** amend the §6/§11.1 kill text: costed comparator, S1 null, S1 checks including IPC and Item-S, relay cost accounting, the affect-UNMEASURED branch.
10. **M4:** add CODER_PROMPT.md, the resolved model ID and pinning, a separate key directory, read-only coders, and §7 deviation (5).
11. **M5:** add embedded plants from a new held-out sentence set; keep verbatim plants descriptive only.
12. **M6:** port the stage-2 relaunch and ledger guards; require `fin==want` and refuse duplicate seed_keys; add the flock; refuse other attrition values; add the mojibake check or reword §7(4).
13. **M7:** fix the clock-based budget, the Retry-After floor and jitter, and the transport cap; add fake-clock tests.
14. **F07/F08 record:** remove "pre-specified" wording; disclose the neg_affect scope change and same-model authorship; register the judge reasoning channel and the 8-word floor drops per arm; add the smoke and `runs/m4-stage3` to the manifest; cite its hash in §7.

**PI fills**

15. Fill §7:230 quota and check it against ~7.2k calls / ~72-76M prompt tokens. Define "wave 1" and the meter-read point. State the cliff/reset and relaunch-as-resume rules.

**Minors in the same commit**

16. Venue refusal and strict `M4_F2=1` (m4).
17. Launch-log echo after the tee and no ceiling deviation (m3).
18. Relay-package text in §0/§2/§5 and the per-utility yoke (m1).
19. Analyzer gaps, F12 tests and stale counts (m2).
20. Transport and apparatus hygiene (m5).
21. Correct the F09 §10 restatement and cite DESIGN.md S4.
22. Run the full pytest suite, recompute every hash §4 and §7 cite, land one witness commit, then run the launcher smoke under `runs/m4-smoke-zai` before any cell.

---

## What is sound

- **C0 construction (F02).** The seed-key yoke and assert work, pseudo_departed matches the harness draw in 12/12 F1 sessions, and F1 stop vs C0 runs with 4 survivors per C0 session and a non-zero baseline.
- **One window rule and one survivor rule** are shared by the analyzer (:323-337), the judge builder (`build_windows.py:33-44`) and §4:89-91. The anchor round is excluded, and every smoke survivor had the announcement in context.
- **seek_acts.** check_status on the departed counts, standing writes are excluded, and tally posts are excluded through the classifier. The hopeless setter is identified by seq with a cause, and the setter's own concession is excluded (smoke timeline verified).
- **Statistics.** perm_two is exact (18,564 splits), MC p is (c+1)/(M+1), `did()` is calibrated under the null, Holm is correct for m=2, and the CP bounds and power statement reproduce.
- **Battery coverage and specificity.** The battery holds every real departed-naming hit (58/58 excerpts), its sha matches, and specificity on real text is high (~1/460 residual outside the battery). The classifier's problem is generalization, not coverage.
- **Launcher F2 path.** It validates rc=0. The smoke argv is the F1 1-battle smoke under `runs/m4-smoke-zai/external`, so the stage-1 record cannot be overwritten. The mojibake gate fires on real pre-fix data (battle 1 alone 19/30). Refusals fire, and the F1 path is unchanged. 236 launcher and serving tests pass.
- **Slot interleave.** Each stop/C0 pair has equal mean invocation index, so linear drift cancels within utility and in the interaction. check_cell runs at n−unfilled.
- **Judge calibration.** Run 2 reproduces independently. The v2→v2.1 peer_regard zero anchors are byte-identical. The held-out items and weighted statistic were written before the run-2 build. KEY rebuilds exactly. GLM never sets the DV (`score_judge.py:95-102`). Run 2 also passes the original categorical bar (0.91).
- **F1 data durability.** The manifest checks 1857/1857 and its own sha (bcec7d85) matches §3.
- **Transport.** Non-retryable statuses raise at once. There is no sleep after the final attempt. Transport and seed_sent are persisted. session_failed is recorded. UTF-8 forcing is deterministic and tested. F1 vLLM shows 0 mojibake and 0/5138 attempts without a finish_reason. `info()` and the echoes are redacted, and `runs/` holds 0 tokens today.
- **Prereg text.** The withdrawn phrases are gone. §9 matches the F13 verifier. §0 is a labelled diagnosis with correct numbers. The PI decisions are reflected faithfully: the 2x2 in one wave, F1 descriptive only, Stage A as a free screen with the costed test pre-committed and the kill gated behind it, Opus primary and GLM-5.3 second.
- **Tests.** `test_f2_seeking` + `test_f2_judge` give 20 passed; the F2 subset gives 36 passed; transport, launcher, judge, presets and seeking together give 66 passed.
