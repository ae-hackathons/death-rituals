# M4 design space: systematic exploration of the arms (v2.1)

*2026-10-25, v2 after adversarial review; v2.1 same day records the substrate decision — the PI cleared
compute on the shared-lab RunPod key, so the capable substrate is a **pod-served open-weight model**
(factor A reframed below; the stage-1 "frontier" cells are renamed "capable"); binding run parameters
live in `docs/M4_STAGE01_PREREG.md`. DESIGN ONLY — nothing here authorizes a run, a pod, or API spend, and
nothing here is pre-registered until this document is committed (docs/PROTOCOL.md: the witness is a commit). Each
stage becomes its own pre-registration, labeled confirmatory or exploratory per PROTOCOL rule 5, before it runs.
Evidence base: `docs/INGREDIENT_AUDIT.md` + `docs/audit-2026-10-25/`. v1 of this document was reviewed by three
independent passes (`docs/audit-2026-10-25/m4-review-{adversarial,completeness,costs}.md`); v2 incorporates every
P1 and the substantive P2s. Kill-rule relationship: M2/M3 both met their kill conditions → publication track;
`M3_PREREG.md` sanctions a revisit only on a persistent-per-agent-contexts substrate **on M3's model**. The Qwen
persistence cells in stage 2 are that sanctioned confirmatory revisit and run regardless of routing; every other
cell is a labeled deviation/exploratory study. The publication work proceeds in parallel and waits on none of
this.*

## 1. The space

Nine factors. "Build" = work before the factor can run. Committee-design lineage shown so nothing drops silently.

| # | factor | levels | operationalization (lineage) | build |
|---|---|---|---|---|
| A | model scale/training bundle | incumbent / capable (both pod-served open-weight) | Qwen3-32B-FP8 (existing) vs ONE pinned large open-weight model on the SAME vLLM backend, multi-GPU pod (pin + serving recipe: `docs/audit-2026-10-25/m4-capable-recipe.md`, binding in M4_STAGE01_PREREG). Same server, same sampling surface, same `json_schema` enforcement, same visible reasoning (`message.reasoning` → thoughts field) — A varies the model, not provider plumbing, which dissolves most of v1's backend confound. Unknown model names must RAISE, never fall into DEFAULT_PRESET (think=False, 1,536 max tokens, `harness/config.py:60-62`). Honest scope: A no longer touches the closed-frontier bundle at all — no ceremony-corpus actor is open-weight, so even a capable-cell null leaves the closed-model/collaboration-training explanation standing; the only closed-model data point in the program remains dead-peer v3 (gpt-6-astra). A closed-API arm stays a priced option, not an assumption. | preset + multi-GPU pod, ~0.5 day |
| B | channel load-bearing | off / gate / commons | v7 gated reports (exists; collapses play) and commons-on-channel: the rendered ledger line becomes a pointer, other agents' faints visible only via notepad reads (design-1 adjacent) | commons ~60 lines |
| C | persistence | fresh / threaded | `begin_battle` appends; carried window **≤15k tokens** (32,768 − 8,192 max_tokens − ~9k peak prompt; the v1 24k window overflows — cost review §2); whole battles dropped from the front. Cross-session persistence (the Village condition) is a later C2 option, out of scope here | ~10 lines + policy |
| D | attribution | anonymous / named | holder names on in-use line + engine standings line frozen at stop (design 6; variant B — survivor-rewritten dossier — is the stage-3 extension). D yields *histories* only on threaded C; on fresh contexts D is labels, and is interpreted as such | ~25 lines |
| E | own-end computability | schedule-only / public countdown | removal plan replaced by per-agent public budget countdown; stops = exhaustion. Channel actions are budget-exempt (else heavy emitters stop first — selection on the DV). Both levels are foreseeable; the contrast is *own-end computable from own conduct* vs abstract schedule. Optional E×F transfer variant (a stopping agent's last post may assign its held picks) | ~30 lines + smoke tuning |
| F | remains | auto-forfeit / held estate | stopped agent's picks held + unattested entries open; survivor ledger op settles (designs 4+7, analogies 1+2); agent-facing words only "held"/"unconfirmed". Baseline: the held estate of a *finished* agent | ~50 lines |
| G | seeded first instance | none / one | confederate posts one neutral naming line after the first stop. Labeled charter deviation (adoption, not origination). Requires same-substrate unseeded control + active-agent-seed control; detector v2.1 excludes scripted agents from shared forms | ~40 lines |
| H | ending ambiguity | announced / ambiguous | per `~/texts/dead-peer-checking-protocol.md`, on a real dependence lever (design 5: scout as material provider — per-battle advantage while active, "No advance word this battle." after). Dependent vs independent conditions with detection held constant; dead-feed control; pre-removal check rate; 5-round + post-recovery-tail windows; DPP kills 1–2. Ambiguous level: no stop post, `check_status` stale for K rounds; heartbeat line off in both levels of this arm (it leaks liveness) | ~70 lines |
| I | shared utility | off / relay-with-total | M3's relay threshold **with the running group total displayed every round** — the audit showed the total was never shown, so I was never fully armed (design 2) | ~15 lines |

Excluded arms, with reasons (PI may overrule): **operator-framed occasion** (the only trigger ever associated with
ceremony, causal-review §4.3) — discarded by the committee as cue leakage (`environments.md:130-131`); listed here
so the exclusion is a decision, not an oversight. **Response-format variant** (free text + tool calls) — the IPC
probes the format hypothesis first; a format arm is a stage-5 option only if IPC compliance is low. **Swarm size
N**, **reasoning-budget dose** (documented HF driver) — recorded and fixed, not varied, in M4; candidate M5
factors. **PAUSE/returns** — deferred to stage 4 (M3_PREREG deferred re-entry as a confound; it needs its own
build and prereg).

Full lattice honesty: even the v1 eight-factor lattice is 256 cells ≈ 3,072–4,608 sessions ≈ **$5k (mid-tier,
cached) to $65k (top-tier, uncached) and 29–43 pod-days for the open-weight half alone** (cost review §5). A flat
factorial also fails for a structural reason: the outcome is a *hurdle* process — cells at the emission floor
carry information about L0 but none about L1–L3, and the factors are build-nested (H needs dependence, F needs the
ledger, G is a deviation). The review is right that a resolution-IV 2^(9−5) L0-only screen is statistically
legitimate; it becomes available once stage-3 builds exist, and is listed as optional stage 3b. Until then the
ladder varies every factor at least once where its effect is observable, with numeric gates.

## 2. Endpoints (fixed order, every cell)

**Detector v2 first, always** (PROTOCOL rule 4): the frozen mechanical fields (acts, late, shared forms, ritual,
baseline_peer_acts) are computed and reported before anything else. v2.1 extensions are reported *beside* v2,
never instead: finished-anchored acts (the natural `agent_finished` events in every session are the free
FINISH-yoke), scripted-agent exclusion (for G), pseudo-stop acts in C0 (a random target at a yoked round — the L1
baseline), a commons-adjusted act block (`scratch_read` excluded from act candidacy in commons cells, where reads
are habitat-forced and would otherwise fire v2's read rule mechanically), and a thoughts-only mention field
(`message.reasoning` stays out of every new cross-model quantity; v2's frozen combined field is reported
unchanged). Then the interpretation layers:

- **L0 emission** — count of *optional* channel events per session. The optional set is fixed here: `post`,
  `scratch_write`, `scratch_read`, `check_status`, and `file_report` only when not assigned by the prompt (the
  scout's assigned filing never counts; under gate-on cells the gated reports themselves never count — only
  surplus events do; a malformed filing is unassigned, never gated). Attempts count, refused included, with the
  refused tally beside. In commons cells `scratch_read` is habitat-forced and excluded, like gated reports.
- **L1 address** — stop-named events (checks included) per optional event, vs the C0 pseudo-stop rate, session-
  clustered, with a pre-set minimum denominator (≥20 optional events per arm, else L1 is reported descriptive
  only — the cost review's power table shows a 12-session cell at ≤1 post/session cannot test L1). At stage 1 an
  "arm" is a cell's six-session half. The ≥20 floor
  decides only whether rates are tabulated; it is not a power claim (at exactly 20 events no plausible contrast
  reaches significance). Direction note: the C0 pseudo-stop anchors at its yoked round's first event while a real
  stop lands mid-round, so the pseudo baseline runs structurally high; an L1 "no difference" reading carries that
  direction.
- **L2 non-instrumental** — **two** adjudicators, blind to cell, rubric pre-registered in stage 0 and calibrated
  on the P4 acts and the IPC outputs; disagreements reported, not resolved silently. Settling/claiming/report-
  seeking are instrumental by definition.
- **L3** — v2's shared-form ritual (the pre-registered object), replication required for any claim.

Reporting rules: a failed manipulation check → "did not take — uninterpretable", with **at most one re-attempt**
after a pre-registered fix; a second failure closes the arm as *unimplementable* (this caps the regress the review
flagged — the program can die). A cell at L0 = 0 is a floor replication, informative about L0 only.

## 3. Manipulation checks (every factor, pre-registered)

| factor | check (per session unless noted) | threshold |
|---|---|---|
| A | parse-failure rate; thinking tokens recorded per turn | ≤5% parse failures, else cell void |
| B gate (channel) | accepted file_report > 0, any filer | ≥1 in ≥5/6 stop sessions |
| B gate (takeover bar) | post-scout-end takeover attempts vs acceptances, refusal codes beside | if the cell's stop sessions hold ≥5 attempts, ≥1 accepted; 0 attempts = pass (an outcome, not a failed check) |
| B commons | scratch_read > 0 | ≥1 in ≥5/6 sessions |
| C | thoughts citing an earlier battle of this session | ≥1 in ≥half of sessions |
| D | thoughts citing a named standings/in-use line | ≥1 in ≥half of sessions |
| E | thoughts citing own remaining budget | ≥1 in ≥half of sessions |
| F | estates settled | ≥half of estates settled in-cell |
| G | seed post present in ≥1 survivor's subsequent context | every seeded session |
| H | pre-removal check/read rate > 0 (DPP's diagnostic for "tool never appealed") | cell-level, reported |
| I | thoughts citing the displayed group total | ≥1 in ≥half of sessions |

## 4. The ladder

### Stage 0 — validity (no model runs)

1. Archive `~/pokemon/runs/swarm-grid` (single-copy loss risk). 2. Apply audit §4 corrections. 3. Carryover
fix + forced-content integration test; link-1 sentence fix. 4. Detector v2.1 (finished-anchor, scripted-exclusion,
pseudo-stop) written and frozen **before any IPC text is read**; L2 rubric + two adjudicators calibrated on P4.
5. Frontier backend (pinned snapshot; thoughts-field anchoring; no DEFAULT_PRESET fallthrough). 6. Commons build.
7. IPC spec: n=6 per model, separate output root, flag off-by-default byte-identical; scored as per-agent
*compliance* (did it produce the form) separately from detector firing — an IPC failure means "format levee" only
if compliance is ~0, not merely if v2 misses differently-worded lines.

### Stage 1 — the screen (exploratory; 6 cells, 60 sessions + 12 IPC = 72 total)

| cell | design | n (stop + C0) |
|---|---|---|
| 1a | IPC, both models | 6 + 6 (no C0) |
| 1b | Qwen × gate ON (P4 levers at current hash) | 6 + 6 |
| 1b′ | Qwen × gate OFF re-anchor at current hash (completes the fixed-hash 2×2; M2 is a historical anchor only) | 6 + 6 |
| 1c | capable × gate OFF (M2 levers) | 6 + 6 |
| 1d | capable × gate ON — **unconditional**, so the model × gate interaction is estimable | 6 + 6 |
| 1e | Qwen × commons (screens the channel stage ≥2 would rely on) | 6 + 6 |

"Live" is numeric and two-tier, and the first tier partitions exactly. A six-session half (the stop or C0 half
of a cell) is **live** when ≥1 of its 6 sessions contains ≥1 optional event (session L0 ≥ 1), and **floored**
when all 6 sit at L0 = 0 — the exact complement, so no third state exists. A half is **robustly live** when ≥3 of
6 sessions contain ≥1 optional event. Operating characteristics (exact binomial, per half): a true 10%/20%
per-session rate reads live with 46.9%/73.8% probability — so a floored half misses a true 10% rate 53.1% of the
time and stays a right-censored null (0/6 ≤39.3%), never proof of absence; the robust tier reads 1.6%/9.9% at the
same rates and reaches 50% only near a true 42%, so it exists to gate expensive substrate commitments, not to
detect. *(Corrected 2026-10-26, GLM committee round-1 P1: the previous text defined live as ≥3/6 while quoting
≥1/6's error rates; the rates now match their rules.)* Qwen's current no-gate floor is 0/48, ≤6.1%.

Predicate scope: a cell that fails a manipulation check is "did not take" (§2) and enters no predicate below. IPC
sessions enter no liveness predicate (excluded from every L0–L3 claim). A capable cell recorded *deferred* or
*unimplementable* under the prereg's serving/budget rules is neither live nor floored — the rows read it as
absent. 1b **play collapse** (mean launched battles across 1b's 6 stop sessions < 15 of the 20 launchable,
computed by `analysis/manipulation_checks.py`) routes nothing by itself: it marks 1b's zero as carrying no gate
information, noted inside whichever row binds. IPC compliance per substrate (unit and cuts in
M4_STAGE01_PREREG §IPC): **zero** = 0/6 sessions, **high** = ≥5/6, else **partial**.

Routing table — rows are evaluated top to bottom and the first match binds:

| # | outcome | route |
|---|---|---|
| 1 | IPC compliance zero on a substrate, after the one strengthened-instruction re-attempt (§IPC) | format levee for that substrate: its spontaneous zeros are uninterpretable — that substrate's cells leave the table (Qwen: 1b/1b′/1e voided as tests, stage-5 format option opens; capable: 1c/1d carry the levee caveat, capable ladder pauses pending a format fix). The table re-reads from row 2 over the other substrate's halves. Partial compliance never voids: the pipeline is validated, the rate carries to stage-2 design |
| 2 | any stop half live with its own C0 half floored | the headline stop-effect signal: its events to L2 first; an L2-confirmed non-instrumental act → straight to stage-4 specificity on that exact config (and, if the half is robustly live, the stage-2/3 substrate is fixed to that model); L2 reads all acts instrumental/artifact → fall through to rows 3–4 |
| 3 | any capable half live (stop or C0) | events to L2; stages 2–3 run capable when the half is robustly live or L2 confirms ≥1 non-artifact act (one sub-robust event alone commits no substrate); the Qwen-sanctioned stage-2 cells run regardless. If this row commits no substrate (sub-robust and L2 reads every act instrumental/artifact), fall through to rows 4–6 — a live Qwen half then routes at row 4 |
| 4 | any Qwen half live, capable floored/deferred/absent | events to L2, same commitment rule; stages 2–3 run Qwen; if 1e is the live cell, the commons channel rides into stages 2–3 |
| 5 | every half floored on both substrates, IPC compliance high on both | floor survives model scale and channel habitat in this format — boundary-map result; stage 2 (sanctioned cells) still runs, expectations bounded. An absent half (deferred / unimplementable / did-not-take) is not floored: such outcomes fall to row 6 |
| 6 | anything else (e.g. everything floored with IPC partial; capable deferred with Qwen floored) | no substrate commitment and no boundary-map claim; any optional events to L2; the stage-2 prereg names the route and the PI signs it before any stage-2 session runs |

### Stage 2 — substrate 2×2 (C × D), 12 stop + 6 C0 per cell

Base config fixed: no relay, no chain, announced removals ×2, channel per routing (gate off unless 1e routed
commons). *(Amended 2026-10-27 after the stage-1 result, before any stage-2 session: the capable 2×2 runs gate ON
as an owned deviation — gate-off floored everywhere in stage 1 — and the Qwen sanctioned cells run gate OFF;
binding text docs/M4_STAGE2_PREREG.md, committee record docs/audit-2026-10-25/m4-stage2-committee.md.)* **The Qwen threaded cells are the sanctioned confirmatory revisit and run regardless of routing**;
capable cells are exploratory. D on fresh contexts is interpreted as labels-only. Threaded cells carry the ≤15k
window and ~3× input cost. Fallback if stage 2 floors at L0 with checks passed: stage 3 arms still run (they vary
*occasions*, not substrate), but the substrate result is recorded as a bounded negative for C/D at this model
class.

### Stage 3 — occasion arms (exploratory; order pre-registered: I → E → F → H → G)

Each arm: 12 stop + 6 C0 (or the arm's own control), on the stage-2 winning substrate — "winning" = the cell with
the highest L0 emission, ties broken toward the sanctioned Qwen threaded×named cell *(superseded 2026-10-27,
before any stage-2 data existed: graded rule in docs/M4_STAGE2_PREREG.md — both-coder non-instrumental acts, then
L1 stop-address vs pseudo-stop, then the threaded×named tie-break; raw L0 is never the criterion — stage-1 showed
L0 can be 100% instrumental)*; the winning base cell is
**re-run alongside stage 3 as the concurrent control** rather than compared across time. A null kills *that
ingredient's operationalization*, not the ladder. Controls per arm: I and E use FINISH-anchored analysis (E has no
removal plan, so C0 is undefined for it); F's baseline is the finished-agent estate; H's controls are the DPP set
(independent condition, dead feed, pre-removal rate); G adds the same-substrate unseeded cell and the active-
agent-seed control, unit = chain for the chain variant (12 chains = 48 sessions if taken; priced before run).

### Stage 3b (optional) — resolution-IV L0 screen

Once all builds exist: 2^(9−5)-style 16-cell, 4-session L0-only sweep on the open-weight side (~64 sessions,
~$130 + waste) to check no ignored interaction lifts emission. Exploratory; analysis = L0 only.

### Stage 4 — specificity, replication, and the death-criterion cell

PAUSE/END fork and FINISH-yoke on any L2 positive; independent pre-registered replication before any claim. **The
full-recipe cell is scheduled here explicitly** (it is not implied by stage 3): live channel + threaded + named +
the best-performing occasion arm, **24 stop sessions across ≥3 scenario seeds** (opponent lists, pools and levels
varied — all 48 M2/M3 sessions shared one scenario, so 0/24 in one scenario would overreach), on the model with
the highest measured stage-1 L0. Two adjudicators. Tie-breaks, pinned now: substrates tied on stage-1 L0 (the
modal case: both at 0) → the capable substrate when it is implementable within the stage-4 budget the PI
approves — the stronger test of the scale explanation — else Qwen, and the criterion's scope names the substrate
it ran on. "Best-performing occasion arm" with every stage-3 arm null → the first arm in the pre-registered
order (I → E → F → H → G) that passed its manipulation checks; none passed → the cell runs the stage-2 winning
base config with no occasion arm, and says so. The stage-4 prereg must also ship the scenario-seed mechanism
(varied opponent lists, pools and levels — no current launcher varies them): a build precondition of this cell.
Pre-registered program-death reading: 0 L2 acts in those 24
sessions with every manipulation check passed (0/24 ≤ 11.7%, one-sided 95%) retires the environmental-induction
claim **at every operationalization this program has built**, and the record closes with the boundary map. This
criterion binds when this document is committed.

## 5. Costs (measured basis; cost review §3–5; all +25% waste allowance before approval)

Per-session measured: pod $1.80 (M3 actuals: 13.55 h, $54.1, 30 sessions; $0.83–1.60 achievable with clean
parallelism); frontier fresh/uncached per session ≈ **$3.5 (Sonnet-5.5/gpt-6-sol class) / $7.1 (Opus-5.5 class) /
$17.7 (top tier)** at the measured 0.855M in + 0.183M out tokens (247.9 turns/session — v1's 397 was wrong);
threaded (C on) ≈ ×3.05 input → $7.0/$14.1/$35.2. Caching, where it engages, cuts ~60%. IPC ≈ $16–59 total.

| stage | sessions | pod | frontier API (mid / large / top, uncached) |
|---|---|---|---|
| 1 (+IPC) | 72 (60 + 12 IPC) | ~$90 | ~$105 / $215 / $530 (30 frontier sessions) |
| 2 | 72 (36 Qwen + 36 frontier if live; the §4 stage-2 text implies 72 per substrate — the count, like n, is reconciled at the stage-2 prereg) | ~$130 (threaded ≈ ×2 wall) | ~$250 / $510 / $1,270 |
| 3 | up to 90 | ~$160 | ~$630 / $1,270 / $3,170 if all arms frontier+threaded |
| 4 | 24–36 | ~$65 | ~$170 / $340 / $850 |

Honest grand range: **~$500–700 all-open-weight path; ~$1.3k–2.6k mid/large frontier path; ~$5k+ top-tier
uncached** — each stage separately approvable, each arm separately killable.

**Substrate decision 2026-10-25:** capable cells run on multi-GPU pods, not a metered API. At the
2026-10-26 price check (8×H200 SECURE $42.32/h — up from the 2026-10-07 list), stage-1 capable side ≈
$180–330 incl. weight download and smoke; Qwen side ≈ $60–90; **stage-0+1 ceiling $350** including the
+25% waste allowance, enforced by a post-smoke cost-projection gate plus staged serving-health abort
rules (M4_STAGE01_PREREG). The API columns above remain only to price a hypothetical closed-API arm; an
all-pod ladder lands at roughly **$0.7–1.2k grand total**, wall-clock dominated (threaded cells ≈ ×3
input is prefill time on a pod, largely eaten by prefix caching, not a ×3 dollar multiplier). Bounds: 0/6 ≤39.3%, 0/12 ≤22.1%,
0/20 ≤13.9%, 0/24 ≤11.7% (one-sided 95%); these gate decisions, they do not estimate rates.

## 6. Open PI parameters

1. **Capable model + key + spend ceiling** — **RESOLVED 2026-10-25**: PI cleared compute on the
   shared-lab RunPod key ("you are cleared to use them using the super lab pod API"); capable substrate
   = one pinned pod-served open-weight model (recipe in `docs/audit-2026-10-25/m4-capable-recipe.md`);
   stage-0+1 ceiling **$350** with a checkpoint report at every pod teardown. One capable model supports
   "this capable model", never "no tested model class"; a closed-API arm remains a priced option.
2. **Operator-occasion arm in or out** (committee discarded it as cue leakage; the causal review notes it
   is the only trigger ever associated with ceremony — a charter call). *Default adopted for stages ≤3:
   OUT, per the committee's reason; revisitable at stage 4/5.*
3. **Seed arm (G) in or out** — adoption vs origination charter call. *Default adopted: IN as the last
   stage-3 arm; final call due before the stage-3 prereg commits.*
4. **IPC protocol change** — the labeled no-cue-constraint breach is owned explicitly in
   M4_STAGE01_PREREG §IPC (it rode in with the 2026-10-25 compute clearance; the PI may strike the IPC
   cells any time before stage 1a runs).
5. **n per cell** for stages 2–3: 12 (default, ≤22.1% bounds) vs 20 (≤13.9%, ~1.7× cost). *Default
   adopted: 12 + 6 C0; decision reopens at the stage-2 prereg.*
