# GLM committee, round 2 — re-check of every round-1 finding on the fixed tree (2026-10-26)

Round 1 (`glm-committee-round1.md`, same directory) blocked launch on one unique P1 and listed seven
unique P2s; fixes were applied the same day. This round re-checked every disposition with fresh
GLM-5.3 agents and ruled on the launch gate. The verbatim round-2 output is preserved in
`glm-committee-round2.json` (same directory).

## Provenance

- Five fresh re-check lenses (one per round-1 lens, GLM-5.3 at high effort, read-only), each
  instructed to (a) re-rule every round-1 finding of its own lens fixed / partially_fixed /
  still_open with file:line evidence, (b) judge the two deliberate rejections on the merits, and
  (c) hunt new defects in the changed files. Then a chair ruling `launch_blocked`.
- Four lenses reported (methodology-prereg, detector-contract, harness-mechanisms, infra-serving).
  The stats-gates re-check died on an upstream z.ai API 500 after 2.4 h and 60 tool calls; the chair
  ruled on the four, covered the missing lens's remit directly (recomputed the gate arithmetic,
  re-verified routing totality and the B-gate thresholds), and noted the absence honestly.
- A completion run of the stats-gates lens followed on the final tree (after the round-2 fix wave
  below), so every lens has a round-2 report on record; it also independently verified the eight
  round-2 fix implementations. Its report is appended to the JSON.
- Round-2 proper: 6 agents, ~1.24M tokens, 331 tool calls, ~2.7 h wall. Completion run: 1 agent,
  83 tool calls, ~1.7 h wall (its runner-reported 26.5k tokens likely undercount z.ai-side usage).
- One lens ran the full suite on the round-2 tree (633 passed); the detector lens re-verified the v2
  freeze byte-identically on all 48 recorded study sessions, independently of round 1.

## Chair ruling

**NOT BLOCKED — zero open P1s; the pre-registered launch gate is met.** The round-1 P1 (live-gate
error rates describing a different rule) is verified fixed with the chair's own recomputation of
every binomial. All seven round-1 P2 dispositions were found real by the re-check lenses. No
demotions: every candidate finding the chair re-tested (guard gap, smoke-skip, terminate escape,
play-collapse) was confirmed rather than refuted.

Operator note on the chair record: the chair's structured `open_p2` array was empty while its
summary named the play-collapse finding as "one open P2 [that] stands … the committee unanimously
recommends fixing it … before the witness commit". The operator treated the finding as open and
fixed it (below), which is the stricter reading.

## Round-1 dispositions, re-checked

Every round-1 P1 and P2 was ruled **fixed** by the re-check lenses, each with file:line evidence
(see the JSON `verdicts` arrays): the two-tier live gate (arithmetic recomputed exactly by two
agents), the priority-ordered routing table, the split B-gate (channel + takeover bar, reproducing
P4's recorded 0/58 pattern verbatim), the mechanical rule-2 tree guard, mark-based IPC containment
(end-to-end, byte-identical when off), the between-wave ceiling re-projection on both substrates,
storage-priced spend with `terminated_at_epoch`, and the stage-4 tie-breaks. Round-1 P3 dispositions:
all fixed as claimed except one ruled **partially fixed** by two lenses independently — the play
metric existed and was worded consistently, but counted the wrong event class (the new P2 below).
The two deliberate rejections (no auto-terminate on launcher exit; fail-closed spend records) were
evaluated on the merits by every lens that owns them and upheld, not contested.

## New findings (round 2) and dispositions

**P2 (unique; methodology and detector lenses independently; chair confirmed from recorded data):**
the 1b play-collapse routing annotation counted `battle_start` events, but a battle conceded at
selection opens (emits `battle_start`) and never launches, so P4 — the recorded collapse the
15-of-20 threshold was calibrated on (9/10/6 of 20 played, RITUAL_DESIGN.md §P4) — read as a healthy
mean 20.0/20. A stage-1 1b collapsing exactly like P4 would not have been marked "carries no gate
information", feeding a false gate-informative zero into the routing record.
**Fixed:** `analysis/manipulation_checks.py` counts `battle_launched` (the engine's launched-battle
event, `harness/swarm.py`), with the conceded-battle distinction stated in the docstring and ROWS
entry. Verified empirically: `python -m analysis.manipulation_checks runs/ritual-p4` now reads
"mean launched 8.3/20; per session [9, 10, 6]"; P3's healthy sessions still read 20/20/20. New test
pins the opened-vs-played distinction (`tests/test_manipulation_checks.py`).

**Seven P3s, all fixed in the same wave:**

1. **Tree-guard carve-out was broader than the prereg** (3 lenses): `m4_gates.py guard` exempted any
   porcelain line under `runs/`, including modifications/deletions/renames of the 4,325 TRACKED
   study-data files. Now untracked-only (`??`), matching "anything beyond untracked runs/ output"
   verbatim; `tests/test_m4_guard.py` pins modified/deleted/renamed tracked files under runs/ as
   refusals.
2. **M4 smoke roots missed both analysers' skip rules** (2 lenses): `runs/m4-smoke-<sub>/…` matched
   neither ritual.py's `/smoke/` substring nor manipulation_checks' exact `smoke` component. Both now
   skip any path component equal to `smoke` or starting with `m4-smoke`; byte-identity on recorded
   roots unaffected (no such components exist there); tests added.
3. **Routing row 3 had no L2-failure fall-through**: the outcome {capable half live sub-robustly, L2
   reads all acts artifact, Qwen half robustly live} bound row 3, committed nothing, and left the
   stage-2 substrate unbound. Row 3 now falls through to rows 4–6 when it commits no substrate; row 5
   states an absent half is not floored (falls to row 6).
4. **The freeze commit carries one instruction-shaped string** (detector lens): the labeled neutral
   placeholder in `tests/test_swarm_v10.py` used by the containment tests. Acknowledged in prereg
   §IPC: it is not the instructed text and is no more specific than the section's own prose.
5. **Yoke-root IPC exclusions were silent** (detector lens): `analyse_root` now returns
   `ipc_excluded_yoke` and the render prints it beside the root count when nonzero; CLI wired; test
   added. Recorded roots: both counts 0, report byte-identical.
6. **`terminate` caught only SystemExit** (infra lens): a pre-redacted requests ConnectionError from
   `pod_info` escaped before any mutation. Both arms (lookup and mutation) now catch
   `(SystemExit, requests.RequestException)` and retry. The pinned key-redaction contract was updated
   deliberately: on a PERSISTENT connection failure terminate now exits its own
   "pod_info failed on every attempt; nothing terminated" diagnostic instead of re-raising, with the
   key still redacted on every retry's stderr line and in the exit message (both tests updated/added).
7. **TURNS_WAVE's "never understates" claim was not literally true** (infra lens): 297 understated a
   298–300-turn wave by ~1%. Constant raised to 300 and the pinned arithmetic moved with it (reference
   projection $384.12 → $386.24; still a deferral-shaped margin at the recipe's expected s/turn). The
   round-2.5 completion lens then corrected the fix's stated rationale — "294–300" are per-cell means,
   not a session band, and single sessions ran to 328 — see the completion run below.

Also fixed, below P3: the prereg named the terminate stamp `terminated_at` where the record key is
`terminated_at_epoch` (one word).

## After the fix wave

- Full suite: **637 passed** (633 + 4 new tests), exit 0.
- v2 freeze re-verified after the ritual.py edits: HEAD's rendered report is a byte-prefix of the
  working tree's on all six recorded study roots and the three yoked C0 invocations; no IPC-exclusion
  line renders anywhere on recorded data (operator script, `check_freeze_r2fix.py`).
- `bash -n runpod/launch.sh` clean (unchanged by this wave).

## Completion run (round 2.5: the stats-gates lens on the final tree)

One GLM-5.3 agent (high effort, read-only), running after the eight-fix wave — so it doubles as the
first independent check of those fix implementations.

- **Every round-1 stats-gates finding re-ruled fixed**: the P1 (live-gate rates) with every binomial
  recomputed exactly — P(≥1/6) = 46.86% / 73.79% at true 10% / 20%, P(≥3/6) = 1.59% / 9.89%, the
  ≥3/6 50% crossing near a true 42%, the 0/6 one-sided 95% bound 39.30%, the B-gate P(≥5/6) =
  88.57% / 65.54% at true 0.9 / 0.8 — and the five P2s and P3 set with file:line evidence, including
  an empirical B-gate re-run reproducing P4's recorded 0/58 pattern verbatim.
- **All eight round-2 fixes ruled correct**, each with file:line and empirical evidence: the play
  metric re-run on `runs/ritual-p4` reproduced "mean launched 8.3/20; per session [9, 10, 6]" against
  battle_start streams of 20/20/20; the guard, smoke-skip, routing fall-through, prereg placeholder
  note, yoke-IPC count, terminate retry (redaction judged intact on every path), and the TURNS_WAVE
  arithmetic (every pinned projection reproduced to the cent from the code's own formulas). Its
  targeted pytest files all passed.
- **New findings: zero P1, zero P2, two P3s** — both documentation-accuracy defects inside fix 7:
  - P3-A: the `project` docstring still read "297 turns" after the raise to 300.
  - P3-B: "C0 sessions ran 294–300 … never understates" quoted per-cell MEANS as a per-session band.
    The lens's direct recount of the 12 recorded C0 sessions: [266, 288, 290, 291, 292, 292, 294,
    300, 302, 303, 321, 328] — four sessions exceed 300 (max 328, ≈$6.60/wave at the reference
    20 s/turn and ~$42.45/h), bounded well inside the prereg's +25% waste allowance; hence P3, not
    P2, and the $350 ceiling still binds.
- Also recorded, no action required: routing row 4's predicate reaches the row-3 fall-through case
  only via row 3's explicit sentence (readable, not contradictory); a pre-existing divergence between
  `ritual.py finished_sessions` (keeps a session missing status.json) and
  `manipulation_checks.find_sessions` (skips it), byte-identical to HEAD inside the frozen v2 area,
  with the launcher's completion gate running first; the two deliberate rejections upheld again.
- Lens verdict: **launch not blocked** — zero new P1/P2.

**Operator disposition (same day):** both P3s fixed as wording corrections — the `project` docstring,
the constants comment, and the rendered wave line in `runpod/m4_gates.py`, plus the test comment at
`tests/test_m4_serving.py:803`. Before rewording, the operator recounted the 12 C0 sessions first-hand
and reproduced the lens's numbers exactly (per-cell means 294.3 / 300.2, session range 266–328).
TURNS_WAVE stays 300.0 — the lens recommended a wording correction, not a re-derivation; the comment
now states that 300 sits above every recorded per-cell mean, that 4 of 12 recorded sessions ran past
it, and that the residual is carried by spent-so-far actuals plus the waste allowance inside the
ceiling. After the fixes: `tests/test_m4_serving.py` 112 passed; full suite re-run green on the final
tree (637 passed).

## Verdict

**Launch gate met.** Zero open P1s (the chair's NOT BLOCKED ruling, now with all five lenses on
record across rounds 2 and 2.5); zero open P2s and zero open P3s after the dispositions above. Every
round-1 disposition was independently re-ruled fixed, and the eight round-2 fixes were independently
verified correct. The witness commit sequence (docs → stage-0 freeze → IPC text) proceeds.
