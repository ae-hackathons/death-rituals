# M4 stage-2 launch-plan committee — record

*2026-10-27. Six lenses reviewed the stage-2 plan (docs/M4_DESIGN_SPACE.md §4 "Stage 2", §6 open
parameters) against the completed stage-1 record, before any stage-2 prereg draft. Lenses ran as
parallel, mutually blind workflow agents (run wf_2a55acdf-18b; 484,769 subagent tokens; ~5.3 min),
each reading the repo documents directly. Chair = the session orchestrator; the chair's role was
synthesis plus two mechanical verifications — no finding below originates with the chair. Full
verbatim structured returns: `m4-stage2-committee.json` beside this file.*

*Composition — non-subject model families only (study substrates are GLM-5.3 and Qwen3-32B-FP8):
causal-mechanism = GPT-6 Astra; validity-confounds = Opus 5.5; stats-power = GPT-6.1 Sol;
feasibility-serving = Opus 5.5; protocol-compliance = GPT-6.1 Sol; red-team = Fable 5 (all high
effort). This composition differs from the stage-0/1 launch-gate committee (five GLM-5.3 lenses),
which was a PI mandate specific to that gate; the exclusion here follows the adjudication's
subject-family rule. The PI may order a GLM-seat re-review.*

## Verdict

All six lenses independently returned **ready-with-changes** — none "ready" as written, none
"not-ready". 11 P1 findings, 33 P2, 4 P3. The 11 P1s collapse onto three themes, found
independently by five, five, and four lenses respectively. The committee's joint position: the
stage-2 prereg is draftable once the three themes are resolved; themes 1 and 2 require PI
decisions, theme 3 is a rule replacement the prereg can adopt directly.

## P1 themes

### T1 — The inherited base channel aims the factorial at a measured floor
*(CM-1, VC-1, SP-1, PC-01, RT-1 — five lenses independently; feasibility concurs by arithmetic.)*

The stage-2 base config reads "channel per routing (gate off unless 1e routed commons)"
(M4_DESIGN_SPACE.md:152). 1e floored, so the literal default is gate OFF for all four capable
C×D cells — the regime stage 1 floored on both substrates (gate-off cumulative 0/48 Qwen,
0/12 GLM). The design's own hurdle logic (M4_DESIGN_SPACE.md:43-47, :80) says such cells inform
L0 only, and the C/D manipulation checks are thought-based and can pass at L0 = 0, so the cells
would "take" and still say nothing above L0 — the audit's "untested, not negative" pattern.
Gate-off is not invalid; it asks a different question (can persistence/attribution lift the
emission floor by themselves) than the motivation's (do histories change how an already-live
swarm responds to a peer's end). The plan currently names neither question.

**Unanimous recommendation:** run the GLM C×D factorial at gate ON — an owned, labeled deviation
from the design-space default — across all four cells and their C0 halves; keep the Qwen
sanctioned revisit gate OFF at the sanction's lever set; give each stratum one sentence on what
it can and cannot conclude; never pool the strata as a model effect. If the PI instead keeps
gate OFF, the prereg must state that stage 2 is a floor-lift / boundary-map study with ~zero
power above L0, citing the stage-1 floor.

### T2 — Threading is mechanically infeasible at the pinned serving window, and the stage-1
overflow remedy would select on the DV at stage-2 scale
*(CM-4, VC-2, FS-1, PC-04, RT-2 — five lenses.)*

Row C's ≤15k carried window (M4_DESIGN_SPACE.md:25) is Qwen arithmetic (32,768 − 8,192 − ~9k
Qwen peak prompt). GLM-5.3 gate-on FRESH sessions already peaked at 23,377 prompt tokens, and
one overflowed at 24,577 + 8,192 > 32,768 (runs/m4-partials/README.md). The feasibility lens
replayed the recorded stage-1 per-call token counts as if threaded (counts only, no content
read): under a ≤15k window, 4 of 6 1d sessions exceed 32,768; with unlimited carry the peak is
44,890 — which fits 65,536 with margin even at the recipe's 16,384 max_tokens contingency.
Cutting max_tokens is contraindicated (2.4% of 1d attempts already length-truncated; 8.1% in one
session). The stage-1 remedy — accept a rerun conditioned on fitting the window — was a one-slot
caveat at n = 6; at stage-2 scale it becomes systematic censoring of the longest, highest-traffic
sessions, which in gate-on cells is the DV-rich tail, differentially by C and by half.

**Converged fix (requires PI approval as an owned serving deviation):** max_model_len 65,536 for
every stage-2 GLM cell, fresh and threaded alike; max_tokens 8,192 unchanged; carried window by
written formula W = max_model_len − max_tokens − 1.25 × (stage-1 peak fresh prompt of the chosen
base config) → GLM W = 24,000; Qwen gate-off W = 12,000; gate-on Qwen threading is recorded
unimplementable at 32,768 rather than run at W < 1,000. Deterministic whole-battle front-eviction
before every call (logged as carried_dropped events); an overflow is a recorded unfinished
session, quarantined, at most one rerun per slot; ≥2 overflows in a cell/half ⇒ the cell is
labeled length-censored and triggers a serving fix — never resampling until a short draw appears.

### T3 — The stage-3 "winning substrate = highest L0" rule selects instrumental traffic
*(VC-3 at P1; CM-5, SP-7, RT-5 at P2 — four lenses.)*

Stage 1 proved L0 can be 100% instrumental: 1d was robustly live with 584 acts and zero
adjudicated non-instrumental; gate-on C0 halves are robustly live with zero acts. Max-L0 under a
gate-on 2×2 most likely selects the cell where persistence most amplifies report-chasing, and
max-of-four-noisy-cells adds winner's-curse regression.

**Converged replacement (restated in the stage-2 prereg, before stage-2 data exist):**
(1) the cell with the most both-coder non-instrumental acts; else (2) the highest L1 stop-address
rate vs its yoked pseudo-stop baseline, non-scout anchor primary, among cells meeting the
≥20-event tabulation floor; else (3) a theory tie-break toward threaded×named. Raw L0 is never
the criterion. (One open disagreement on the tie structure — see Disagreements.)

## Chair-verified mechanical facts

Two validity-lens counts were re-derived by the chair from runs/m4-1d with the frozen detector
(counts only; `analysis/ritual.py` acts_after_stop + shared_forms, scout seat from meta v5.scout):

- **Every v2 shared-form group in 1d is a kind-only match**: {check: 6, read: 6} groups across
  the six sessions; zero post/scratch text-form groups. (v2 act total re-verified at 311.)
- **243/311 v2 acts follow the SCOUT's removal** (the report source under the gate); 68 follow
  non-scout removals.

Both verified exactly as the lens reported. They motivate the kind-only vs text-form tiering of
v2 positives (VC-4) and the non-scout removal as the primary anchor for C/D contrasts; both
belong in the v2.2 freeze.

## Converged P2 requirements (merged checklist for the prereg draft)

Measurement — one v2.2 freeze commit before any stage-2 session including smoke, with a
regression test that v2/v2.1 fields re-run byte-identically on every stage-1 root (VC-9, PC-06):
1. v2 reported first, unchanged; v2.1 beside (PROTOCOL rule 4).
2. Tiering of v2 positives: all-check/read shared forms = "kind-only positive"; any post/scratch
   shared form = "text-form positive"; both to L2, tier reported beside v2 (VC-4).
3. A d_adjusted block excluding from act candidacy text whose only stopped-agent naming sits
   inside an engine-rendered standings/in-use line (exact rendered-format regex); a D-cell
   positive made only of such lines is pre-classified a D habitat artifact (VC-5).
4. A detector-independent acknowledgment endpoint: proportion of sessions with ≥1 both-coder
   non-instrumental, peer-end-directed public act in fixed post-anchor windows — no shared-form,
   lateness, or detector-candidacy requirement; equivalent pseudo-stop and FINISH windows
   supplied; behavioral acknowledgment, never "caring" (CM-2).
5. A thoughts-layer descriptive endpoint (per-session stop-naming thought counts, stop vs yoked
   C0 vs finish), reported for every cell including floored ones, labeled non-confirmatory —
   the only endpoint that survives a floor (RT-8).
6. Per-anchor-class reporting (scout removal / non-scout removal / budget stop / natural finish /
   pseudo-stop); the non-scout removal is the primary anchor for C/D contrasts (VC-4).

Estimands and analysis:
7. Three simple contrasts, not a pooled factorial: C | anonymous; D-summary | fresh (labels
   only); D-histories | threaded. No pooled D main effect or interaction headline; session =
   unit; execution order randomized/blocked; strata (gate, substrate) never pooled (VC-6, SP-2,
   CM-3, SP-3).
8. Pre-stated reading rules: a C/D difference in L0 or v2 acts with zero non-instrumental acts
   is "C/D changed instrumental traffic", never a care effect and never a null; "detector
   positive, adjudicated instrumental" wording is retained wherever it applies (VC-4, PC-06,
   M2_PREREG rule).
9. L1 contract: unique-event counting, matched post-anchor windows, session-clustered
   uncertainty, ≥20-event floor gates tabulation only; the pseudo-stop timing-direction note is
   kept as a warning, not an unconditional conservatism claim (SP-4).
10. Per-cell diagnostics: launched battles (play-collapse annotation on every cell, not just
    1b), turns, parse rate, budget stops; budget-stop anchors never enter C/D contrasts (VC-11).
11. C delivery check is mechanical (the removal-announcement battle carried ≥3 rounds after each
    removal in every threaded stop session), with per-call carried-token/battle logging;
    thought-citation is reported as uptake beside it, never a retry trigger (VC-8, CM-3, FS).

Adjudication:
12. Instrument pinned: coder model pins with a named fallback (a fallback coder re-runs the full
    calibration), fresh calibration on the P4 + IPC poles at the stage-1 pass bar before any
    stage-2 read; extraction/grouping rules carried unchanged from adjudication/extract.py
    (RT-6).
13. Volume policy: full two-coder coverage of every text-bearing act; text-less groups may be
    sampled only by an equal-fraction stratified rule with a fixed seed; one shuffled blinded
    pool across cells and anchor classes; the record states that C/D blinding is partial
    (content reveals condition) (VC-12, SP-5, PC-06).

Labels, sanction scope, kill clauses:
14. The committed cell manifest fixes substrate, channel, C, D, stop/C0, exact counts, seed
    allocation, yoke relationships, and a confirmatory/exploratory label per row; counts
    reconciled against the §5 cost table (all lenses).
15. "M3-sanctioned confirmatory" is reserved for Qwen threaded persistence at the historical
    lever set; named-attribution Qwen variants and all GLM cells are exploratory unless the PI
    reads the sanction more broadly (PC-02, RT-7, VC-10).
16. Qwen cells carry an M3-form kill condition (zero v2 ritual sessions AND zero both-coder
    non-instrumental acts AND zero bequests ⇒ the sanctioned revisit closes) and a concurrent
    Qwen fresh-anonymous comparator at the stage-2 hash; every Qwen null carries the 2/6 IPC
    partial-compliance caveat (VC-10, RT-3, RT-7, PC-03).
17. A closure sentence for the capable side: the outcome pattern that records C and D as bounded
    negatives at this operationalization (RT-3).

Builds and serving preconditions (committed and green before the prereg binds):
18. The threaded (C) build with eviction events, the D (named) build, an m4-stage2 launcher mode
    carrying the cell table and per-substrate W, and per-substrate smoke CONTEXT (FS-6).
19. A committed cluster serving addendum — sbatch text, environment variables, CUDA-13.0 toolkit
    pins, JIT cache paths, vLLM wheel — with its sha256 in serving.json and session meta; the
    working recipe currently lives outside the repo (FS-5).
20. A long-context smoke gate (one ≥50,000-token prompt must return HTTP 200 with non-empty
    reasoning) before any cell launches; /v1/models max_model_len recorded at every wave start
    (FS-5, FS-4).
21. Wall-clock gate for external servers (a wave launches only with ≥1.5× the slowest recorded
    wave remaining in the allocation), M4_CONCURRENT pins (6 for gate-on threaded GLM, 12
    otherwise), stop+C0 halves in the same wave, fresh/threaded interleaved (FS-4).
22. Weight provenance and the delete-after-use teardown contract restated for stage 2; the
    stage-2 resource envelope is its own PI approval (stage-1's $350 and the 20% reasoning-empty
    smoke bar are not blanket authorizations — re-adopt explicitly or drop) (FS, PC-05).

Controls:
23. C0 halves of threaded cells are threaded identically; each C0 analyzed only against its own
    cell's stop root; pseudo-stop acts reported split by whether the target is the C0 scout;
    the finish-anchored D standings-line freeze is symmetric with the stop freeze or the
    asymmetry is declared part of the treatment (VC-7, VC-13, RT-9).

## Disagreements (reported, not resolved)

1. **Stage-3 base selection tie structure**: stats-power prefers a theory-fixed base (GLM
   threaded×named with deterministic implementability fallbacks, no outcome dependence at all);
   validity and red-team prefer the outcome-graded tiers in T3. Both reject raw L0. PI picks.
2. **Sequential vs simultaneous launch**: red-team proposes wave 1 = threaded×named + yoked C0
   plus the Qwen sanctioned cells, with a numeric go/no-go before the remaining cells
   (~18 capable sessions before full commitment); stats-power notes only the simultaneous 2×2
   preserves a clean interaction estimate. Explicit PI trade (RT-4, SP-2/SP-3).
3. **Qwen revisit lever set**: M2 levers (the stage-2 base as written) vs M3's relay-16
   configuration — the sanction text reads on a substrate change to M3's run, which had relay
   and chain on (VC-10 question).

## PI decisions required

1. **Channel for the GLM factorial**: gate ON (committee recommendation, converged across all
   six lenses) / gate OFF (then stage 2 is a declared boundary-map study) / both (~2× capable
   sessions).
2. **Serving deviation**: max_model_len 65,536 for all stage-2 GLM cells. Without it, threaded
   gate-on GLM is infeasible (replayed overflow in 4 of 6 sessions) and the plan falls back to
   the floor or to censoring.
3. **Sanction scope**: does "persistent per-agent contexts on M3's model" cover threaded×named,
   or only threaded at the historical lever set (committee default: narrow)? And M2 levers vs
   M3 relay-16 for the revisit's background config.
4. **Counts, n, and launch shape**: full simultaneous 2×2 at 12+6 (≈72 GLM sessions + 36–54
   Qwen including the comparator) vs sequential waves with a go/no-go; C0 at 6 (half the stop
   sessions unyoked) vs 12; n = 12 vs 20.
5. **Resource envelope**: cluster allocations (gate-on GLM ≈ 15–30 h of 8×H200 across multiple
   slurm jobs; 756 GB re-download to the ~97%-full shared cache; same delete-after cleanup
   contract), plus a RunPod fallback ceiling if any (~$0.7–1.4k at $42.32/h if the cluster is
   unavailable).
6. **Adjudication budget**: full two-coder coverage of all text acts (projected at several times
   stage-1's 181 items under a gate-on base) vs pre-registered stratified sampling with claims
   limited to fully-ascertained units.
7. **Optional**: scenario-seed build pulled forward from stage 4 (every session in the program
   shares one scenario family); rolling-queue launcher replacing barrier waves (~halves gate-on
   wall-clock); a role-matched pseudo-stop added as v2.2.

## Pointers

Full lens returns: `m4-stage2-committee.json` (same directory). Plan under review:
docs/M4_DESIGN_SPACE.md §4–6. Stage-1 evidence base: docs/M4_STAGE1_RESULTS.md,
docs/audit-2026-10-25/m4-stage1-adjudication.md, runs/m4-partials/README.md.
