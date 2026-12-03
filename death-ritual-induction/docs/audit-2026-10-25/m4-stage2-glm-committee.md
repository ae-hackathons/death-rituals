# M4 stage-2 GLM committee — record (in-progress review)

*2026-10-28. Five GLM-5.3 lenses reviewed stage 2 while it was still running (run wf_d5b00984-e85,
921,389 tokens). Scope by construction: the APPARATUS, the EXECUTION, and the INTERPRETATION LOGIC —
GLM-5.3 is a subject substrate, so this committee does **not** render the ritual verdict; that stays
with the pinned non-subject L2 coders. Chair = session orchestrator; the chair verified the
load-bearing empirical claims mechanically (below). Full verbatim returns: `m4-stage2-glm-committee.json`.*

## Verdict

All five lenses returned **sound-with-changes** (7 P1, 15 P2, 14 P3). No lens found a defect that
invalidates data already collected; every P1 is a reading or apparatus fix applicable *before* the
results doc or L2 dispatch, both of which are still ahead. The committee materially improved the
stage, and corrected one error in the chair's own prior reporting.

## Chair correction (load-bearing, verified)

**The chair previously reported "C/D delivery checks passed 12/12" as a stage-wide fact. That is true
of the Qwen cells only. GLM `2g-tf` C-delivery renders FAIL 9/12** (runs/m4-2g-tf/checks.md), flagged
independently by four lenses (DR-4, IV-1, SR-1, SC-1). Chair diagnosis of the three failing sessions
(all on the second = non-scout removal): **zero carried-battle evictions in all three** — the W=24,000
window never dropped the death information. Sessions 001 and 003 are pure end-of-session censoring
(second removal at rounds 19/16 with the session ending at 20/18, so ≥3 consecutive post-removal rounds
was mechanically impossible); 008 had 4 rounds available, zero evictions, carried run 0. So the failure
is **not** eviction-under-load and `2g-tf` does **not** need re-running for a serving fix; the
pre-registered remedy is the owned check-clarification below.

## Convergent findings and their dispositions

**1. GLM `2g-tf` C-delivery FAIL → owned check clarification (Amendment 2, before L2).** The C-delivery
check must count only removals with ≥3 *available* post-removal rounds (a check that requires ≥3
consecutive rounds cannot be evaluated on a removal <3 rounds before session end). Implement in
`analysis/manipulation_checks.py`, re-render `2g-tf` (and apply to `2g-tn`), report the per-removal
carried runs and the zero-eviction diagnosis beside. The capable bounded-negative clause's "manipulation
checks passed" precondition is unmet for `2g-tf` until this is resolved on the record.

**2. All six Qwen halves are FLOORED (L0 = 0), so the Qwen null is a floor replication** (IV-2, SR-5,
SC-4). The cells were behaviorally live (19–20 battles, 210–251 turns, 0% parse) but emitted zero
optional-channel acts, so the acknowledgment pool is empty and the kill condition's "zero
both-coder non-instrumental acts" conjunct is **vacuously** satisfied — no Qwen item ever reaches a
coder. The chair's earlier framing ("a null with the lever verified in the agents' arithmetic")
overstated: delivery was mechanical (the line rendered in the prompt), but *uptake* was near-zero
(C 2/12, D 1/12 sessions). The honest claim is **"carried but unreferenced,"** not "examined and found
instrumental." One datum cuts the other way and belongs in the writeup: stop-naming *thoughts* rose
0 → 42 from `2q-ta` to `2q-tn` — private noticing moved ~14× under naming with zero emission
(attention without emission). Qwen closure must be written as detector/L0 zeros (0/12 ≤22.1% per cell;
0/36 ≤8.0% pooled within-substrate), empty-pool noted, 2/6 IPC caveat verbatim, scoped to "C and D did
not lift the gate-off emission floor," never "verified dead-peer information produced no response."

**3. The one nominally-significant GLM contrast evaporates under the pre-registered rules** (SR-2). C|anonymous
GLM is 12/12 vs 7/12 (unpaired Fisher p=0.019; seed-blocked McNemar p=0.031), but: it fails Bonferroni×3
(family = the three simple contrasts); it is **entirely scout-anchored** and **null at the pre-registered
primary non-scout anchor** (3/11 vs 1/12, p=0.26); and the delivered-only sensitivity after Amendment 2
is 12/12 vs 6/9 (p=0.063). Pending L2 the only permitted wording is "C changed instrumental traffic,"
descriptive only. `2g-ff`'s 12/12 saturation also means the D-summary contrast can detect only a
*decrease*.

**4. The 2 text-form `2g-ff` candidates are scout-anchored** (DR-7, IV-3, SC-1). The "first authored-text
shared forms in a capable gate-on cell" headline is real but sits entirely on the anchor class the prereg
demoted as confounded with the report-source function. They are adjudication-critical (no stage-1
precedent) and must be placed at the scout anchor, not reported as generic tier emergence.

## Apparatus fixes required before L2 dispatch

- **Pinned four-test→class decision table (DR-1, P1; Amendment 3).** The rubric's combination rule is
  unstated, and stage-1 coders already applied it differently (coder A classed 19 counterfactual-no items
  instrumental; coder B never answered counterfactual-no). Commit: t1=yes ⇒ instrumental; non-instrumental
  requires t1=no AND t2=yes AND t4=no; t3 never vetoes alone; residual uncertainty ⇒ ambiguous. Make the
  four per-test answers *required* schema fields and store the four-tuple for every item.
- **Third calibration pole (DR-2, P1).** The two existing poles (pure report-chasing; pure instructed
  memorials) do not cover the task-entangled middle where every stage-2 text candidate lives. Add a
  committed-recipe pole of task-entangled items (memorial content interleaved with report logistics) with
  expected classes; a pole-crossing on it is calibration failure.
- **Acknowledgment-pool eligibility filter (DR-3, SC-3, P2).** The pool currently includes pre-anchor
  items (114 in 2g-ff) and anchored-agent-authored items (37) — both already flagged in `_prov`. Filter to
  post-anchor, non-anchored-agent-authored before dispatch. Also compute per cell the text acts naming an
  anchored agent in (anchor+10, session end]; if nonzero, extend the window as an owned addendum or list
  them — a late lone acknowledgment is currently invisible to both the detector and the endpoint.
- **Cross-source dedup + coverage check (DR-5, SC-2).** Pin the merge rule across the walk and
  acknowledgment extractions (identical actor/round/kind/text, provenance kept), and a stage-1-style
  expected-vs-dispatched count reconciliation via the sealed key.
- **PI volume escalation (IV-4, SR-3, SC-2, mandatory).** The pool projects to ~3,700 unique text items
  (~5× the 1,200 tripwire). Report to the PI the moment the four remaining GLM roots render; recommend
  **full two-coder coverage of every text act**, with the stratified fallback confined to the
  refused-file_report stratum (63–78% of the pool, instrumental by definition) — sampling the authored-post
  strata would turn every zero claim into a sample-bounded statement.
- **d_adjusted live regex test (DR-6, IV-7, SC-5).** The pinned D-format exclusion has matched zero lines
  so far (correct for anonymous cells). The named GLM cells (`2g-fn`, `2g-tn`) are its first live test; if
  exclusions stay 0 there, the regex has diverged from the rendered format and D-cell v2 positives inflate
  — halt the D contrast and fix before dispatch.

## Execution integrity (verified clean, with recording gaps)

The EI lens verified the two infra-abort redraws preserved validity: quarantined and redrawn sessions
carry identical `harness_hash` (732db39466c9, recomputed at HEAD 411cf25, matching all 135 recorded
sessions) and identical index-derived `seed_key`, yokes and seed-blocking intact, no partial entered
analysis, redraws outcome-blind (the surviving Qwen sessions were simply not-yet-started, not shorter
survivors) — categorically unlike stage-1's window-conditioned slot-004 rerun. Recording gaps to close
before the results commit: no stage-2 artifact attests the witness commit (add the 411cf25 provenance
line); the incident record (three `*-invalid` READMEs, teardown checkpoints, waves.jsonl, serving.json,
serving_anomalies.txt) lives only in gitignored `runs/` and should be copied into the committed audit
record; teardown-checkpoint hand-fill TODO lines are unfilled; infra-abort redraws want a one-per-slot
cap stated.

## Scope boundaries to own in the results doc (SC-6)

An acknowledgment embedded in an otherwise-instrumental act resolves ambiguous at best and cannot produce
a positive under the frozen rubric — conservative by design, but it means "zero non-instrumental" tested
less than it sounds. The ended agents' own pre-stop texts (bequests) are counted but never adjudicated
(they sit before every anchor window), so all verdicts concern *survivor* response only — a one-sided
scope on "care about each other's death at all."

## Watch items for the cells still running

- `2g-tn` (max-loading corner): run the clarified C-delivery check first; watch the overflow ledger
  (≥2 censored slots removes its threaded half from the C contrast); any post/scratch shared form is the
  first authored form in a named cell and goes to L2 whole.
- `2g-fn`: verify 12/12 after the redraw with yokes intact; D delivery 12/12; **d_adjusted exclusions > 0**
  (the live regex test); the GLM D-uptake number (vs Qwen's 1/12) previews how to read D-histories.
- Play-collapse annotation prints for every GLM cell (`2g-ff` 11.3/20, `2g-tf` 12.8/20 — both under 15/20).

## Prioritized plan (chair)

Now: this record committed; runs finish (`2g-fn` slot 000, then `2g-tn`). After GLM completes, before any
L2 dispatch, as one amendment batch: Amendment 2 (C-delivery clarification + re-render), Amendment 3
(decision table + schema + third pole), the ack-pool filter + late-window check + dedup, the committed
incident record + provenance line, then the PI volume escalation. The results doc applies every wording
discipline above. L2 runs last, as one blinded pool, GLM-only.

## Pointers

Verbatim returns: `m4-stage2-glm-committee.json`. Prereg: `docs/M4_STAGE2_PREREG.md` (+ Amendment 1).
Planning committee: `m4-stage2-committee.md`. Rendered cells: `runs/m4-2{g,q}-*/`.
