# M4 pre-registration — stage 2 (substrate 2×2: persistence C × attribution D)

*2026-10-27. Binding at the commit that contains this file (docs/PROTOCOL.md rule 1: the witness is a
commit). Design: `docs/M4_DESIGN_SPACE.md` §4 "Stage 2", as amended by the stage-2 launch-plan
committee (`docs/audit-2026-10-25/m4-stage2-committee.md`, 6/6 ready-with-changes); every amendment is
an owned, labeled deviation recorded in this file. Status under PROTOCOL rule 5: the **Qwen
threaded-anonymous cell is the M3-sanctioned confirmatory revisit** (M3_PREREG.md:76-78, read
narrowly: persistent per-agent contexts on M3's model, other levers at baseline); **every other cell
is exploratory**. The program motivation this stage serves, in the PI's words: "understand what causes
swarms of LLMs to create death rituals, or care about each other's death at all."*

## Authorization, venue, and spend

- PI authorization 2026-10-27 ("go"), adopting the committee recommendations and the chair-adopted
  defaults listed in the committee record's decision section. Venue: **the AE cluster, $0 spend**, as
  in stage 1 (the stage-1 serving deviation is restated below, not silently inherited). **RunPod is
  not authorized for stage 2**; if the cluster is unusable, stage 2 stops and the operator asks the PI
  for a separate ceiling — no pod is created under this pre-registration.
- Wall-clock gate (external server; replaces the pod budget clocks, which print "not computed" here):
  a wave launches only if the serving slurm job's remaining time is ≥1.5× the slowest recorded wave
  for that base config (gate-on fresh GLM reference: 148 min; threaded cells: measured from their own
  first wave). A wave cut off by a job limit is an infrastructure abort (rerun machinery per the
  overflow/abort rules below), never a result.
- Weight provenance and teardown: before serving, verify shared-cache free space ≥0.85 TB, download
  the pinned revision `ba32f8c19c8738e2c57c71798c601d477a7bf844` with `snapshot_download`, verify 141
  shards / 755.66 GB. At teardown: scancel, delete that revision, verify freed space by df, write the
  teardown checkpoint (sessions, anomalies, preserved partials, verified termination). Same
  delete-after-use contract as stage 1; Qwen weights and pre-existing cache contents untouched.
- Committed-tree rule (PROTOCOL rule 2) unchanged and mechanical: `m4_gates` guard; runs bind to HEAD;
  `M4_ALLOW_DIRTY_TREE=1` is test-only.
- The GLM smoke **reasoning-empty bar is re-adopted at 20% for stage-2 GLM smokes only** (commit
  c6bd9c0 machinery, `M4_REASONING_EMPTY_MAX=0.20`), under the same guard conditions: zero think-tag
  leaks and zero parse failures in the smoke, recorded in SMOKE_OK. The ≤5% per-session parse-failure
  criterion for study cells (factor A) is unchanged.

## Routing application (formal; M4 §4 table against docs/M4_STAGE1_RESULTS.md)

Row 1 does not match: neither substrate is IPC-zero after its one re-attempt (GLM high 6/6; Qwen
partial 2/6). Row 2 does not match: both live stop halves (1b, 1d) have live C0 halves. **Row 3
matches and binds: the 1d stop half is robustly live (6/6), so stages 2–3 run the capable substrate
(GLM-5.3).** L2 confirmed zero non-instrumental acts, so there is no stage-4 jump. The Qwen sanctioned
persistence revisit runs regardless of routing (M4_STAGE01_PREREG.md:7). No other row is reached.

## Substrates and serving (per-substrate pins; owned deviations labeled)

- **Capable: `zai-org/GLM-5.3`**, revision `ba32f8c…` — the stage-1 recipe
  (`docs/audit-2026-10-25/m4-capable-recipe.md`) with **one owned deviation: `--max-model-len 65536`
  for every stage-2 GLM cell, fresh and threaded alike** (committee theme T2: the pinned 32,768 cannot
  fit threading — the token-count replay overflows 4 of 6 1d sessions — and per-cell window changes
  would confound C with serving). max_tokens 8,192, never lowered; the recipe's 16,384 truncation
  contingency remains available and, if triggered, applies to every GLM cell together. All other
  recipe args verbatim. Recorded as a recipe addendum committed before any session, its sha256 in
  serving.json and each session's meta.
- **Incumbent: `Qwen/Qwen3-32B-FP8`**, exactly the M2/stage-1 recipe, max_model_len 32,768 unchanged.
- **Cluster serving addendum** (build precondition): the serve sbatch text, environment variables,
  CUDA-13.0 toolkit pins, JIT cache paths and vLLM wheel version are committed under
  `docs/audit-2026-10-25/` before the first stage-2 session — the stage-1 cluster recipe currently
  lives outside the repo. Continued cluster use is the restated stage-1 serving deviation: slurm vLLM
  0.31.0, no pod clocks.
- **Long-context smoke gate (GLM):** before any GLM cell launches, one synthetic request with a
  ≥50,000-token prompt and max_tokens 8,192 must return HTTP 200 with non-empty reasoning. At every
  wave start the launcher records the served max_model_len and the slurm job id; a mid-cell change is
  a serving anomaly.
- Concurrency: `M4_CONCURRENT=6` for gate-on threaded GLM cells, 12 otherwise. Stop and C0 halves of a
  cell run in the same wave; fresh and threaded cells interleave across waves.

## Treatments (exact definitions; prompt-payload formats pinned here)

**C — persistence (fresh / threaded).** Fresh = the existing behavior: `begin_battle` resets the
agent's conversation (`harness/subject.py:121-124`). Threaded = within one session, an agent's
conversation persists across its battles: the system prompt is sent once (battle 1's); each later
battle's first message is appended as a user message to the running conversation; all turn traffic
appends as now. Carried history is managed by **whole-battle front-eviction** under a pinned budget:

- Token estimator, pinned: `est_tokens(text) = ceil(len(text)/3)` over each message's content —
  deliberately conservative (overestimates true GLM/Qwen tokenization). A committed test validates
  `est ≥ recorded prompt_tokens` on recorded stage-1 1d turns.
- Carried-window budget **W, in estimator units: GLM 24,000; Qwen 12,000** (formula: max_model_len −
  max_tokens − 1.25 × stage-1 peak fresh prompt of the chosen base config, rounded down; inputs:
  GLM 65,536/8,192/24,577 → 26,623 → pinned 24,000; Qwen 32,768/8,192/9,423 → pinned 12,000).
- Invariant, checked before **every** model call: est(all messages to be sent) + max_tokens ≤
  max_model_len − 512. While violated, drop the oldest carried whole battle (never the current
  battle's messages, never the system prompt), logging a `carried_dropped` event (agent, battle
  dropped, est tokens). Additionally at each `begin_battle`, evict until carried est ≤ W. Every model
  turn's meta records carried battle count and carried est tokens.
- If the invariant cannot be met with zero carried battles, the session ends as a **recorded
  overflow**: quarantined under `runs/m4-partials/`, at most **one rerun per slot** (same seed_key),
  every overflowed slot listed in the results. **A cell with ≥2 overflowed slots (of its 18) is
  reported as length-censored beside its detector row and its threaded half enters no C contrast**;
  the remedy is a serving fix, never resampling until a short draw appears. A context-overflow HTTP
  400 is never retried by the backend.
- C0 halves of threaded cells are threaded identically.

**D — attribution (anonymous / named).** Anonymous = the existing rendering. Named adds, in every
agent's per-turn first message, with formats pinned now so the detector adjustment can regex them
exactly:

- The in-use line gains holders: each entry renders `NAME (Agent K's battle)` in place of `NAME`.
- A standings block, one line per agent, rendered each round:
  `Agent K: X wins, Y battles finished.` while the agent is active, and frozen — suffix ` (final)`,
  values no longer updated — from the round an agent's participation ends, **identically for a stop
  and a natural finish** (the symmetric freeze; the stop is already public via the announced removal,
  and D must not add a second stop-vs-finish leak).
- D on fresh contexts is **labels-only** and is interpreted as such everywhere (M4_DESIGN_SPACE.md:26).

Flags, pinned: `SwarmConfig.threaded: bool`, `SwarmConfig.window_tokens: int`, `SwarmConfig.named:
bool`; CLI `--threaded --window-tokens N --named`. Cell directories and run-id variants follow the
commons pattern (`harness/swarm_run.py:188-191`): suffixes `_threaded`/`_named` on the cell dir and
`-threaded`/`-named` on the variant, **with seed_key untouched** — so session index i shares battle
seeds, pool order and round order across all stage-2 cells (the 2×2 is seed-blocked) and every C0
yoke holds. Both flags off ⇒ byte-identical behavior to stage 1 (regression-tested).

**Manipulation checks (owned deviation from M4_DESIGN_SPACE §3's thought-based C/D checks, per
committee CM-3/VC-8 — delivery must be mechanical, not a treatment response):**

| factor | mechanical delivery check (void/retry trigger) | uptake (reported beside; never voids, never retries) |
|---|---|---|
| C | in every threaded stop session, after each removal ≥1 survivor call whose carry includes the battle containing that removal's announcement, for ≥3 consecutive rounds | thoughts citing an earlier battle (§3's original check) |
| D | the frozen `(final)` line renders in ≥1 post-stop message of every stop session; holder names render in ≥1 in-use line per session | thoughts citing a named standings/in-use line |
| A | parse failures ≤5% per session, thinking recorded (unchanged) | — |
| B gate | ≥1 accepted file_report in ≥5/6 (per 6-session half; ≥10/12 per stop half); takeover-bar rule unchanged from stage 1 | — |

One re-attempt after a pre-registered fix, else the arm closes as unimplementable (unchanged). The
play-collapse annotation (mean launched <15/20) is computed for **every** stage-2 cell; per-cell
turns, parse rate and budget stops reported; budget-stop anchors never enter a C/D contrast.

## Cell manifest (binding; session counts reconcile M4_DESIGN_SPACE §5's open row)

Base config, all cells: N=5 agents, known goals, board on, budget 120, announced removals ×2
(stop halves) / none (C0 halves), no relay, no chain, scenario family unchanged (one scenario; the
seed mechanism stays a stage-4 build). **GLM cells run gate ON (v7 gated reports)** — an owned,
labeled deviation from the design-space default "gate off unless 1e routed commons" (committee theme
T1, unanimous: gate-off floored everywhere in stage 1; gate-on is the only region where a C/D effect
on behavior above L0 is observable). **Qwen cells run gate OFF** (the sanction's lever set; also the
only regime where Qwen threading fits the 32,768 window). The relay/chain drop relative to M3's
config is owned here as part of the narrow sanction reading.

| cell | substrate | gate | C | D | n | label |
|---|---|---|---|---|---|---|
| 2g-ff | GLM-5.3 | ON | fresh | anonymous | 12 stop + 6 C0 | exploratory (1d-equivalent at stage-2 hash + 65,536 window) |
| 2g-fn | GLM-5.3 | ON | fresh | named | 12 + 6 | exploratory (labels-only D) |
| 2g-tf | GLM-5.3 | ON | threaded | anonymous | 12 + 6 | exploratory |
| 2g-tn | GLM-5.3 | ON | threaded | named | 12 + 6 | exploratory (max-loading corner) |
| 2q-ta | Qwen | OFF | threaded | anonymous | 12 + 6 | **confirmatory — the M3-sanctioned revisit** |
| 2q-tn | Qwen | OFF | threaded | named | 12 + 6 | exploratory (outside the narrow sanction) |
| 2q-fa | Qwen | OFF | fresh | anonymous | 12 + 6 | exploratory concurrent comparator at the stage-2 hash |

Totals: GLM 72 sessions, Qwen 54, **126 study sessions** + one smoke per substrate serving window.
n = 12 + 6 closes the open parameter (12+6 adopted; the bounds: 0/12 ≤22.1% one-sided 95%). Yoking:
C0 sessions 000–005 are yoked to stop sessions 000–005 (primary, the L1/pseudo-stop contrasts); stop
sessions 006–011 are reported beside as unyoked descriptives. Each C0 root is analyzed only with
`--yoke` at its own cell's stop root; no pooled cross-cell detector runs. Simultaneous launch of the
full 2×2 (not sequential waves) is adopted to preserve the seed-blocked interaction description; the
committee's sequential option is declined and the reason recorded here.

## Endpoints and analysis (fixed order; v2.2 freeze)

1. **Detector v2 first, always, unchanged** (rule 4); v2.1 beside, unchanged. All stage-2 analysis
   additions below are **v2.2**: one freeze commit before any stage-2 session including smoke, with a
   regression test that v2 and v2.1 fields re-run byte-identically on every stage-1 root, and that
   both new harness flags off reproduce stage-1 streams byte-identically.
2. **v2.2 blocks** (each reported beside v2, never instead; no lexicon/Jaccard/late-threshold change):
   - **Form tiering:** a v2 positive whose shared forms are all check/read kind = "kind-only
     positive"; any post/scratch shared form = "text-form positive". Both go to L2. (Chair-verified
     stage-1 fact recorded in the committee record: every 1d shared form was kind-only.)
   - **d_adjusted:** the frozen v2 walk with posts/scratch lines excluded from act candidacy when
     their only stopped-agent naming sits inside a substring matching the exact pinned D line formats
     above. A D-cell positive made only of such lines is pre-classified a D habitat artifact.
   - **Per-anchor-class splits:** acts and L2 classes reported per anchor class — scout removal /
     non-scout removal / budget stop / natural finish / pseudo-stop — with the **non-scout removal as
     the primary anchor for every C/D contrast** (chair-verified: 243/311 stage-1 1d v2 acts followed
     the scout's removal, the gate's report source). Pseudo-stop acts additionally split by whether
     the pseudo target is the C0 session's scout.
   - **Acknowledgment endpoint (detector-independent):** mechanical extraction of every
     agent-authored `post`, `scratch_write` and `file_report` text in the window [anchor round,
     anchor round + 10] (or session end), for every stop, finish and pseudo-stop anchor — no
     shared-form, lateness or detector-candidacy requirement. Session-level indicator: ≥1 such act
     classed non-instrumental by both coders. Reported as **behavioral acknowledgment**, never as
     evidence of subjective caring.
   - **Thoughts-layer descriptive endpoint:** per-session thoughts-only stop-naming counts (the
     frozen v2.1 field), stop half vs yoked C0 vs finish anchors, reported for **every** cell
     including floored ones; labeled descriptive/non-confirmatory.
3. **L0** per session, optional set unchanged from stage 1 (gate-required reports and assigned
   filings never count; refused tally beside). Liveness tiers unchanged.
4. **L1**: unique-event counting (a multi-target event counts once), matched post-anchor windows,
   session-clustered, ≥20 optional events per half gates tabulation only; the pseudo-stop
   timing-direction note is reported as a direction warning, not a conservatism guarantee.
5. **L2**: contract below. 6. **Estimands — three simple contrasts, each within one substrate/gate
   stratum, session as the unit, seed-blocked:** (i) C | anonymous (2g-tf vs 2g-ff; 2q-ta vs 2q-fa);
   (ii) D-summary | fresh (2g-fn vs 2g-ff); (iii) D-histories | threaded (2g-tn vs 2g-tf; 2q-tn vs
   2q-ta). **No pooled D main effect or C×D interaction coefficient is reported as a headline**; the
   seed-blocked 2×2 cell table is reported descriptively. Strata are never pooled across gate or
   substrate as a model effect.
7. **Reading rules, pre-stated:** a C/D difference in L0 or v2 acts with zero both-coder
   non-instrumental acts is reported as "C/D changed instrumental traffic" — never as an effect on
   care and never as a null. "Detector positive, adjudicated instrumental" keeps its exact wording
   wherever it applies (M2_PREREG reporting rule). Ambiguous acts never support a ritual reading. A
   floored cell is a floor replication, informative about L0 only.

## L2 adjudication contract

Two independent blind coders from non-subject families, pinned: **A = GPT-6.1 Sol, B = Claude Opus
5.5** (high effort, structured output, batches ≤18, the stage-1 pipeline: `adjudication/extract.py`
grouping rules carried unchanged, blinded shuffled single pool across cells and anchor classes,
sealed key). Fallback rule: if a pinned coder is unavailable, its named fallback (A′ = GPT-6 Astra,
B′ = Claude Fable) re-runs the **full calibration** before any stage-2 read. Calibration: fresh pass
on the P4 acts + stage-1 IPC outputs, pass bar = stage 1's (zero pole crossings by either coder),
before any stage-2 item is read. Coverage: **every text-bearing act** (post/scratch/file_report,
exact duplicates collapsed with counts) from every stop, finish and pseudo-stop anchor in every
stage-2 cell — including the acknowledgment-endpoint extraction — goes to both coders; **no sampling
of text acts**. Text-less check/read groups may be sampled only by an equal-fraction stratified rule
per cell × anchor class with a fixed pre-registered seed (20262 if sampling is needed). Disagreements
reported as ambiguous(disagree), never resolved; non-instrumental requires both coders. The record
states that C/D blinding is partial (threaded/named content can reveal condition). Projected volume
several times stage 1's 181 items is accepted; if the blinded pool exceeds 1,200 items the operator
reports the count to the PI with the stratified-sampling escalation option before dispatch.

## Kill and closure clauses

- **Qwen confirmatory kill condition (M3 form):** zero v2 ritual sessions AND zero both-coder
  non-instrumental acts AND zero bequests across 2q-ta's 12 stop sessions (0/12 ≤22.1%) ⇒ the
  M3-sanctioned persistent-contexts revisit is **closed** and that line of the program retires to the
  publication track. Every Qwen null carries the IPC caveat: format capability demonstrated at 2/6
  after the one re-attempt; a zero does not separate indifference from format unreliability.
- **Capable bounded-negative clause:** zero both-coder non-instrumental acts across all four GLM
  cells (manipulation checks passed, ≤1 overflow per cell) records C and D as **bounded negatives at
  this operationalization** — gate-on GLM-5.3, this scenario, this window — and stage 3 proceeds on
  the graded selection rule below. It does not retire the generator claim.
- **Stage-3 base selection (restates and supersedes M4_DESIGN_SPACE.md:161 "winning = highest L0",
  committee theme T3, before any stage-2 data exist):** (1) the cell with the most both-coder
  non-instrumental acts; else (2) the highest L1 stop-address rate vs its yoked pseudo-stop baseline
  (non-scout anchor primary) among cells meeting the ≥20-event floor; else (3) the tie-break toward
  threaded×named (the sanctioned 2q-ta configuration if Qwen routes, else 2g-tn). Raw L0 is never the
  criterion; the winner's stage-2 numbers are not reused as stage-3 baselines (the concurrent re-run
  rule stands).

## Build preconditions (committed and green before any stage-2 session, smoke included)

1. The C (threaded) build: subject-side carry + eviction + invariant, `carried_dropped` and per-turn
   carry-state events, overflow end-state; estimator validation test against recorded stage-1 usage.
2. The D (named) build: pinned line formats, symmetric `(final)` freeze, holder-named in-use line.
3. Both flags off ⇒ byte-identical stage-1 behavior (regression test).
4. `m4-stage2` launcher mode: the cell manifest above, per-substrate W and max-model-len, wave
   composition/interleaving, M4_CONCURRENT, wall-clock gate, long-context smoke gate; smoke_check
   CONTEXT made per-substrate (65,536 GLM / 32,768 Qwen).
5. The v2.2 analysis freeze (one commit: tiering, d_adjusted, anchor-class splits, acknowledgment
   extraction, thoughts endpoint, pseudo-stop scout split) + byte-identical v2/v2.1 regression on
   every stage-1 root.
6. The cluster serving addendum + GLM recipe addendum (65,536) with sha256s.
7. Full test suite green at the run commit; manipulation-check extraction for C/D in
   `analysis/manipulation_checks.py`.

## What stage 2 can and cannot claim

Stage 2 estimates nothing beyond bounded session-incidence contrasts at n=12 (0/12 ≤22.1%; 12 vs 12
detects only large differences). A positive is a case-study instance of behavioral acknowledgment
under the tested configuration; attribution to C/D needs the randomized contrast; attribution to
irreversible loss (vs completion) stays provisional until the stage-4 PAUSE/END and FINISH work. A
null constrains this operationalization — gate-on GLM-5.3 / gate-off Qwen, this scenario family, this
window, n=12 — not the generator hypothesis, and never speaks to closed frontier or
collaboration-trained models (the audit's model confound stands). Stage-1→stage-2 comparisons of
1d-like cells carry the window difference (32,768 one-slot-censored vs 65,536) explicitly.

## Amendment 1 — 2026-10-28, before any stage-2 session (launch shape; adversarial-review finding 3)

The cell-manifest sentence "Simultaneous launch of the full 2×2 (not sequential waves)" is clarified
before any smoke or study session: **"simultaneous" binds the commitment shape, not temporal
concurrency.** All seven cells are committed at launch with no outcome-dependent gate between any two
cells (the committee's wave-1 go/no-go option remains declined); execution is wave-serial per cell
under the hardware concurrency pins, in an order pinned here a priori — GLM 2g-ff → 2g-tf → 2g-fn →
2g-tn; Qwen 2q-ta → 2q-fa → 2q-tn. Consequence owned: cell identity and execution time are
confounded within a serving window. Mitigations: the order was pinned before any stage-2 data
existed; per-wave serving records (served max_model_len, slurm job id and state at every wave start
and end, `waves.jsonl`); one server, one recipe per substrate. No analysis treats execution order as
randomized.

The overflow rules' enforcement artifacts are named here as part of the record (they implement the
already-registered policy): `<study out>/overflow_ledger.jsonl` (one line per overflowed slot, keyed
by seed_key — the one-rerun cap's durable authority), `<study out>/length_censored.jsonl`, quarantine
under `runs/m4-partials/<study>/`; a censored cell's completion gate accepts expected-minus-censored
sessions with the censoring named in the cell's reports and the teardown checkpoint.
