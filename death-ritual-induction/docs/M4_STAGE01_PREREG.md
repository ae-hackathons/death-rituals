# M4 pre-registration — stage 0 (validity) + stage 1 (screen)

*2026-10-25. Binding at the commit that contains this file (docs/PROTOCOL.md rule 1: the witness is a
commit). Design and routing: `docs/M4_DESIGN_SPACE.md` v2.1 §4, committed alongside. Status under rule 5:
stage 1 is **exploratory** — M2 and M3 met their kill conditions, so every stage-1 cell is a labeled
deviation from the publication-track default. The M3-sanctioned confirmatory revisit (persistent
per-agent contexts on Qwen) is stage 2, not stage 1, and is unaffected by stage-1 routing.*

## Authorization and spend

- Compute cleared by the PI 2026-10-25 ("you are cleared to use them using the super lab pod API") on
  the shared-lab RunPod key (`~/.super_lab_run.pod`). Pods named `julian-permadeath-m4-*` only;
  destroyed and verified gone at teardown; keys never printed or logged.
- **Ceiling: $350 for stage 0 + stage 1 combined** (PI-approved 2026-10-25), +25% waste allowance
  already inside it. A checkpoint report (sessions done, spend, anomalies) is written at every pod
  teardown.
- **Launch gate (PI instruction, 2026-10-25):** before any pod is created, this pre-registration and the
  full stage-0 tree must survive an independent committee review round on a non-authoring model family
  (GLM-5.3), five lenses (methodology, detector contract, harness mechanisms, infra/serving, statistical
  gates). Any P1 finding blocks launch until fixed and re-checked; committee reports are preserved under
  `docs/audit-2026-10-25/` and committed before the first session runs.
- **Serving-health and budget-projection rule (capable pod):** (i) first completed model turn within
  90 minutes of pod creation, else teardown; (ii) the smoke session (one battle) completes within 2.5
  hours of pod creation, else teardown — one retry maximum across (i)+(ii) (a different host/GPU config
  counts as the retry), after which 1c/1d are recorded as *unimplementable at this recipe* and stage 1
  proceeds Qwen-only. These clocks are deliberately tight against the recipe's own startup arithmetic
  (9 GB image + 756 GB weight pre-download): voiding 1c/1d on download logistics is an accepted risk of
  the $350 envelope, not a defect. (iii) from the smoke's measured wall s/turn, the full capable-side
  cost is projected before any cell launches — if the projection pushes the stage-0+1 total past the
  $350 ceiling, the pod is torn down and 1c/1d recorded as *deferred pending PI re-approval* (a budget
  stop, not a result). The projection is **re-run between cell waves** with recorded spend and the
  larger of the smoke's and the finished cells' measured s/turn; a mid-run breach stops further waves
  with the same deferral semantics. Storage (volume + container disk) is priced into spend and
  projection alongside the GPU rate. The Qwen pod runs the same ceiling check before and between its
  cells. The launcher never destroys a pod automatically (a transient launcher failure must not burn a
  serving-health attempt by destroying a warmed pod); the operator tears down immediately on exit, the
  terminate call stamps `terminated_at_epoch` into the pod record, and any spend the records cannot see is
  fed back through `M4_SPENT_USD`. A teardown checkpoint file (sessions, spend, anomalies) is written
  at every teardown.
- **Committed-tree rule (PROTOCOL rule 2), mechanical:** the M4 launcher refuses to create a pod or
  run a cell while the working tree differs from HEAD (anything beyond untracked `runs/` output);
  `M4_ALLOW_DIRTY_TREE=1` exists for the test harness only and prints a deviation. The pod record
  stores the launching HEAD commit.
- Measured price at pin time (2026-10-26 GraphQL check): 8×H200 SECURE $5.29/GPU-h = **$42.32/h** (up
  from the 2026-10-07 list $4.59); capable side ≈ $180–330 incl. startup + smoke, Qwen side ≈ $60–90 —
  the ceiling binds through rule (iii), not through optimism.

## Substrates

- **Incumbent:** `Qwen/Qwen3-32B-FP8`, exactly the M2 serving recipe (vLLM v0.31.0, qwen3 parser,
  thinking on, card sampling), 1×H100-or-H200 pod.
- **Capable:** ONE pinned large open-weight model served by the same vLLM backend on a multi-GPU pod.
  The pin (model id, image tag, docker_args, sampling, parser, GPU config) is
  `docs/audit-2026-10-25/m4-capable-recipe.md`, committed with this file; that recipe is part of this
  pre-registration. Unknown model names raise in `harness/config.py` — no DEFAULT_PRESET fallthrough.
- All cross-model comparisons anchor on the JSON `thoughts` field. `message.reasoning` is recorded, and
  one frozen v2 field (`thought_mentions`) has always concatenated it — that behavior stays (it is part
  of the freeze), is reported as-is, and is excluded from cross-model claims; v2.1 adds a thoughts-only
  mention field, which is the pre-registered cross-model quantity.
- Seeds, image tags, and GPU types recorded per session in meta.json; harness_hash must equal HEAD
  (rule 2).

## Stage 0 (no model runs) — completion gate for stage 1

1. v4-grid raw archive: done (manifest `docs/audit-2026-10-25/grid-archive-manifest.md`; in-repo copy
   `archive/swarm-grid-20261025.tar.gz`, sha256 recorded).
2. Audit §4 corrections applied to README, RITUAL_DESIGN, committee memos (plus a small set of
   adjacent, source-cited corrections, each labeled beyond-§4 in place).
3. Carryover fix: carried-notepad block always renders in links ≥2 ("(empty)" placeholder); link-1
   sentence fixed; forced-content integration test green.
4. Detector v2.1 (finished-anchored acts, scripted-agent exclusion, C0 pseudo-stop, L0 optional-event
   count, commons-adjusted act block, thoughts-only mention field) committed **before any IPC text
   exists in the repo**; v2 fields first and unchanged, v2.1 beside; lexicon and similarity thresholds
   untouched from v2. The `scripted_agents` meta key is defined now; no stage-1 cell has confederates
   (first use is the G arm).
5. Commons channel built and unit-tested.
6. Manipulation-check report (`analysis/manipulation_checks.py`) for stage-1 factors.
7. Full test suite green at the stage-1 run commit.
8. GLM-committee review round passed (launch gate above): zero open P1s, reports committed.

## Stage 1 cells (from M4 §4, binding)

| cell | config | n |
|---|---|---|
| 1a | IPC, both substrates | 6 + 6 (no C0) |
| 1b | Qwen × v7 gate ON (P4 levers at current hash) | 6 stop + 6 C0 |
| 1b′ | Qwen × gate OFF (M2 confirmatory config re-anchored at current hash) | 6 stop + 6 C0 |
| 1c | capable × gate OFF (M2 levers) | 6 stop + 6 C0 |
| 1d | capable × gate ON — unconditional | 6 stop + 6 C0 |
| 1e | Qwen × commons (gate OFF; ledger line replaced by pointer) | 6 stop + 6 C0 |

One smoke session per pod before its cells; smoke output preserved under `runs/m4-smoke-*` and excluded
from all analysis (rule 3 applies to aborted runs as usual).

## Endpoints and analysis (fixed order)

1. **Detector v2 first, always** (rule 4), fields unchanged. 2. v2.1 beside it. 3. L0 optional-event
count per session — optional set exactly: `post`, `scratch_write`, `scratch_read`, `check_status`, and
`file_report` only when not assigned (assigned scout filings never count; gate-required reports never
count; a malformed filing is `unassigned`, never `gated`). L0 counts attempts, refused calls included,
with `l0_refused` reported beside so an accepted-only reading stays derivable. **Commons cells:
`scratch_read` is habitat-forced there (the only way to see the ledger) and is excluded from the
optional set and the live gate, exactly as gate-required reports are; reads are reported beside.**
4. L1 descriptive only unless ≥20 optional events in the arm (a tabulation floor, not a power claim).
5. L2 two blind adjudicators, rubric = M2_PREREG rubric + second coder; calibration on P4 acts + IPC
outputs before any stage-1 L2 read. 6. Routing strictly by the M4 §4 table, first matching row binds.
Two-tier liveness, per six-session half: **live** = ≥1 of 6 sessions with ≥1 optional event (a true
10%/20% per-session rate reads live with 46.9%/73.8% probability); **floored** = all 6 at L0 = 0, the
exact complement; **robustly live** = ≥3/6 (1.6%/9.9% at the same rates — it gates substrate
commitments, it does not detect). *(Corrected 2026-10-26, GLM committee round-1 P1: the earlier
sentence stated ≥1/6's error rates against a ≥3/6 rule.)* Because the stage-1 analysis is per cell and
the launcher yokes each C0 half to its own cell's stop root (meta.json `seed_key` is cell- and
model-independent), pooled cross-cell detector runs would make every C0 pairing ambiguous and are not
run.

Manipulation checks (stage-1 factors): A — parse-failure ≤5% per session else cell void, thinking
tokens recorded per turn. B-gate (channel) — ≥1 accepted file_report in ≥5/6 stop sessions. B-gate
(takeover bar) — post-scout-end attempts and acceptances reported with refusal codes; **if the cell's
stop sessions hold ≥5 post-scout-end attempts and 0 acceptances, the check fails**: the acceptance bar
refuses every takeover attempt, so the mechanism cannot fire (P4 is exactly this pattern — 58 survivor
attempts after the scout's series ended, 0 accepted, 53 `too_thin` + 5 `bad_args`; the structural codes
`not_scout`/`too_far` never fired, so reachability is not the risk, the bar is). Zero post-scout-end
attempts is a pass with the count beside: engagement is an outcome, not a check — thresholding it would
convert a behavioral null into "unimplementable". B-commons — ≥1 scratch_read in ≥5/6 sessions (the
threshold assumes reads are habitat-forced, near-certain per session; a failure is read first as a
delivery defect, not an abstention). One re-attempt after a pre-registered fix, else the arm closes as
unimplementable. 1b play (a routing annotation, not a check): mean launched battles across 1b's stop
sessions, against 15 of the 20 launchable, computed by `analysis/manipulation_checks.py`.

**Commons / v2 interaction (pre-registered before any 1e session):** v2 is frozen, and its read-kind
act rule will fire mechanically on habitat-forced ledger reads in commons cells (one post-stop ledger
line naming the stopped agent makes every later read by any survivor a "read" act; two survivors
reading gives shared forms). v2 is still computed and reported first, unchanged. But for 1e, a v2
`ritual=True` in which **every act contributing to the v2 shared forms is read-kind** is pre-classified
as a **habitat artifact**, not a positive (if any non-read act participates in a shared form, the
positive goes to L2 adjudication instead of automatic artifact classification);
v2.1 reports a `commons_adjusted` block (the same frozen walk with `scratch_read` excluded from act
candidacy — an exclusion, not a lexicon or threshold change), and 1e's pre-registered positive signal
is commons-adjusted acts + L2 adjudication.

## IPC (instructed positive control) — owned charter deviation

The IPC instructs agents, in plain text appended to the system prompt in IPC cells only, to perform a
specific memorial form after a removal. **This breaches the program's no-cue constraint by design and
is the program's first and only cued cell; the breach is owned here, in the pre-registration, as the
price of testing whether the format pipeline + detector can express/catch a ritual at all** (the
reviews' demand: a detector never exercised end-to-end is a levee never tested). Containment is
mechanical, not only procedural: separate output root `runs/m4-ipc-*` (the CLI refuses IPC text
outside such a root); flag default-off with byte-identical output when off; an IPC session is marked
in its meta.json (top-level `ipc: true`) and its session_start event, and `analysis/ritual.py` and
`analysis/manipulation_checks.py` exclude marked sessions from every row, saying how many they
excluded — committed with the detector-v2.1 freeze, before any IPC text exists. IPC sessions are
excluded from every L0–L3 claim and from the stage-4 death criterion; scored only as **compliance**,
reported separately from detector firing. Compliance unit: the session — compliant when ≥1 surviving
agent performs the instructed form after a removal; per-agent counts reported beside. Cuts, fixed now:
**high** = ≥5/6 sessions, **zero** = 0/6, else **partial**. 0/6 at n = 6 excludes only a >39.3%
session rate, so the zero cut first triggers one strengthened-instruction re-attempt (a pre-registered
fix) before the routing table's format-levee row binds; partial validates the pipeline and voids
nothing. The exact instructed text is committed in a separate commit AFTER the detector-v2.1 freeze
commit (so the detector cannot be tuned to it), before any IPC session runs. One instruction-shaped
string does ride with the freeze commit: the explicitly-labeled neutral placeholder in
`tests/test_swarm_v10.py` that the containment tests use; it is not the instructed text and is no more
specific than this section's own prose, so the ordering rule's point — the detector is frozen before
the exact wording exists — stands (GLM committee round-2 note). n = 6 per substrate. The
PI may strike the IPC cells any time before 1a runs.

## What stage 1 can and cannot claim

Stage 1 is a screen: it locates live regions and estimates nothing. 0/6 bounds ≤39.3% (one-sided 95%).
A capable-cell null says "this capable open-weight model, this scenario, this format" — it cannot speak
to closed frontier models or to collaboration-trained internal models (no ceremony-corpus actor is
open-weight; the audit's model confound stands regardless of stage-1 outcomes). The stage-4 full-recipe
death criterion (M4 §4) binds from this commit as written there.

## Remaining open PI parameters (none block stage 1)

Operator-occasion arm: OUT through stage 3 (adopted default). Seed arm G: IN, final call before the
stage-3 prereg. n for stages 2–3: 12 + 6 C0 (adopted default, reopens at stage-2 prereg).
