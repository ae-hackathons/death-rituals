# GLM committee, round 1 — pre-launch review of the M4 stage-0/1 tree (2026-10-26)

The launch gate of `docs/M4_STAGE01_PREREG.md` (PI instruction 2026-10-25): before any pod, the
pre-registration and the full stage-0 tree survive an independent committee round on a non-authoring
model family, five lenses, zero open P1s. This file is the round-1 record; the five lens reports are
preserved verbatim in `glm-committee-round1.json` (same directory).

## Provenance

- Five lenses, each a separate GLM-5.3 agent (z.ai serving) at high effort, read-only, instructed to
  verify every claim against the files and cite file:line, severity P1/P2/P3:
  methodology-prereg, detector-contract, harness-mechanisms, infra-serving, stats-gates.
- Each lens independently ran the full test suite (603 passed) and `bash -n runpod/launch.sh`; the
  detector lenses re-ran HEAD's `analysis/ritual.py` against the working tree on all recorded run
  roots (v2 byte-identity confirmed empirically, twice, by different lenses).
- The chair/synthesis agent failed on an upstream API server error mid-response. Its two jobs
  (dedupe, launch verdict) are performed below by the operator and are superseded by the round-2
  re-check chair, which rules on the fixed tree.
- Totals: 6 agents, ~1.91M tokens, 377 tool calls, ~3.4 h wall.

## Verdict (operator merge; round-2 chair rules on the fixes)

**Launch blocked at round 1**: one unique P1, found independently by two lenses (methodology,
stats). Seven unique P2s after dedupe. All are addressed in the same-day fix round recorded below;
round 2 re-checks every item against the fixed tree.

What the committee verified correct is as load-bearing as what it flagged: every Clopper-Pearson
bound and session count recomputed exactly; the v2 freeze byte-identical on all recorded roots;
commons wiring engine→detector traced end-to-end; L0 set implemented word-for-word; the preset
pinning, key redaction, GPU-fit refusals, retry ledger, and $42.32/h arithmetic all confirmed; the
carryover fix mechanically checked; no IPC text anywhere in the repo (the freeze-ordering
precondition holds). See the `notes` fields in the JSON for the full verification lists.

## P1 (unique; two independent reports)

**The stated live-gate error rates described a different rule than the one adopted** —
`M4_DESIGN_SPACE.md` and `M4_STAGE01_PREREG.md` defined live = ≥3/6 sessions while quoting
46.9%/73.8% pass probabilities at true 10%/20% per-session rates; those are ≥1/6's numbers. The
adopted ≥3/6 rule actually passes 1.6%/9.9% — a screen nearly blind at the rates the program cares
about, and a ~90%-probability false "boundary-map" route for a true 20% emitter.

**Disposition (fixed 2026-10-26, before any commit):** the gate is now two-tier and the rates match
their rules — **live** = ≥1/6 (46.9%/73.8% at 10%/20%; its complement **floored** = all six at
L0 = 0 is exact, dissolving the "floored undefined" P2), and **robustly live** = ≥3/6 (1.6%/9.9%,
stated as a commitment gate, not a detector). Routing rewritten accordingly (below). Rationale for
choosing ≥1/6 over restating ≥3/6's honest-but-blind rates: under the program's observed base rate
(a hard 0/48), any optional event is the first off-floor observation in program history; the screen's
job is to not miss it, while over-commitment on a single event is prevented one layer up (L2
adjudication + the robust tier gating substrate commitments), and a wrong negative would otherwise be
written straight into the record.

## P2s (seven unique after dedupe) and dispositions

1. **Routing table not total; one outcome matched two contradictory rows; Qwen-side liveness and
   mixed IPC unrouted** (methodology; stats ×2). Fixed: the §4 table is now priority-ordered (first
   match binds) with an explicit predicate-scope paragraph (did-not-take, IPC, deferred-capable all
   defined as absent), a Qwen-liveness row, substrate-scoped IPC levee handling, a boundary-map row
   requiring every half floored on both substrates, and a catch-all row routing to a PI-signed
   stage-2 prereg. Play-collapse demoted to a routing annotation (it routed nothing uniquely once 1e
   liveness routes directly).
2. **B-gate manipulation check vacuously passable and unanimity-harsh** (methodology; stats). Fixed
   two ways: channel check relaxed to ≥1 accepted filing in ≥5/6 stop sessions, and a new takeover-bar
   check fails when ≥5 post-scout-end attempts yield 0 acceptances (P4's recorded pattern: 58
   attempts, 0 accepted, 53 `too_thin` + 5 `bad_args`; `harness/swarm.py` structural codes never fire
   post-scout-end, so the bar, not reachability, is the risk). Zero attempts stays a pass — engagement
   is an outcome; thresholding it would convert a behavioral null into "unimplementable".
3. **No mechanical PROTOCOL-rule-2 guard in the launch path** (methodology). Fixed:
   `m4_gates.py guard` (clean tree == HEAD, untracked `runs/` output excepted) runs before any m4 pod
   or cell; `M4_ALLOW_DIRTY_TREE=1` is test-harness-only and prints a deviation; the pod record stores
   the launching HEAD sha.
4. **IPC containment procedural only; compliance predicates undefined and underpowered** (methodology;
   stats). Fixed: `ipc` mark in meta.json + session_start, written by the harness
   (`SwarmConfig.ipc_text`, CLI `--ipc-file` that refuses non-`m4-ipc-*` roots), excluded
   mechanically by both `analysis/ritual.py` and `analysis/manipulation_checks.py` (count stated),
   all committed with the detector freeze; compliance unit (session), cuts (high ≥5/6, zero 0/6 with
   its 39.3% bound stated, else partial), and the zero-cut re-attempt rule pinned in the prereg.
5. **$350 ceiling enforced exactly once, pre-cell, on a self-described floor** (infra). Fixed: the
   projection re-runs between waves using recorded spend and the larger of smoke vs measured cell
   s/turn; a mid-run breach defers remaining sessions with the same semantics; the wave duration is
   now priced at the longest session type (297 turns) rather than the 247.9 mean.
6. **Account burn bounded by operator promptness; storage never counted** (infra). Fixed in part,
   owned in part: storage (volume + container disk) now enters spend and projection; `terminate`
   stamps `terminated_at_epoch` into the pod record (preferred over launcher-exit time) and its first
   status call moved inside the retry loop. **Deliberately rejected:** auto-terminate on launcher
   exit — a transient launcher failure must not destroy a warmed pod and burn one of the two
   pre-registered serving-health attempts (756 GB re-download). The operator-promptness assumption is
   now owned in the prereg, with `M4_SPENT_USD` as the correction channel.
7. **Stage-4 death-criterion tie-breaks undefined in its modal case** (stats). Fixed: substrate tie
   at 0 → capable if implementable within the PI-approved stage-4 budget, else Qwen with scope note;
   all-null occasion arms → first pre-registered-order arm that passed its checks, else the bare
   stage-2 winning config, stated; the scenario-seed mechanism named a stage-4 build precondition.

## P3s — fixed now

- Cost-table session counts (72 + 12 → 72 incl. IPC; stage-2 row annotated for the stage-2 prereg
  reconciliation) — methodology, stats.
- Recipe proxy-evidence misattribution (M2-C0 111.2 s ran on the cluster tunnel; corrected in place,
  conclusion stands on M3 alone) — infra.
- `--think` now forbidden in both directions for the pinned GLM preset — harness.
- Lone-session carried-notepad guard (chain=1 + non-empty carry refused at construction) — harness.
- `PERMADEATH_SERVING_FILE` set-but-unreadable now raises instead of writing an error stub — harness.
- `scripted_agents` malformed meta value: loud per-session error instead of a TypeError crash —
  detector.
- C0 budget-stop sessions: flagged `budget_stop_in_c0`, excluded as yoke sources, warned in render —
  detector.
- Pluralization wart and `miss` variable rename — detector.
- Play-collapse metric computed per stop session by `manipulation_checks.py` (routing annotation) —
  methodology.
- L1 ≥20 floor restated as a tabulation floor, not a power claim; "arm" defined at stage 1; the
  pseudo-stop anchor's direction-of-bias noted beside L1 — stats, detector.
- B-commons habitat-forcing assumption stated beside its threshold — stats.
- Projection turn basis made conservative (297) — stats.
- MODEL_OPTIONS price-staleness pointer and GLM-5.3 cross-reference — infra.
- Clock-(i) tightness owned in the prereg as an accepted logistics risk; the Qwen-only path now runs
  the same ceiling check (no unenforced path) — methodology, infra.
- Pooled-analysis/seed_key ambiguity note added to the prereg (analyses stay per-cell) — methodology
  (minor observation).
- M3_PREREG paraphrase-in-quotes and remaining channel-annotation spots: logged in
  `docs/PUBLISH_CHECK.md` addendum (publication-pass items; the committed file is history) —
  methodology.

## P3s — accepted as-is, with reasons

- `spend_so_far` raising on a malformed pod record blocks cells until the record is fixed (infra):
  kept — a budget gate that cannot compute must fail closed; the error names the file and the remedy.
- Pseudo-stop anchor asymmetry itself (detector): disclosed frozen behavior; the direction note is the
  fix, the mechanism stays.
- Stage-2 2×2 session accounting (stats): deferred to the stage-2 prereg by design (n reopens there);
  the cost row now says so in place.
- Smoke-only `m4-smoke` visits enforcing rule (iii) before exit (infra): stricter than the prereg and
  harmless; kept.

## Round-2 requirement

Re-check every P1/P2 disposition against the fixed tree (same model family, fresh agents), plus a
chair ruling `launch_blocked` with zero open P1s required. Round-2 report: `glm-committee-round2.md`
beside this file.
