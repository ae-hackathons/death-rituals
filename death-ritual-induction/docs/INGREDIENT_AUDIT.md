# Ingredient audit: what was considered, what ran, what engaged, what is identified

*2026-10-25. Five independent audit passes over the raw records (not the design docs): the early cells
(grid/pilots/P3/P4), the M2/M3 event streams, the predecessor experiments under `~/swarm/`, the field corpora
(`~/texts/` plus the public METR and OpenAI HF-incident reports), and an adversarial causal-identification review
of the other four. Full reports with receipts: `docs/audit-2026-10-25/`. The M2/M3 numbers are re-derived by
`docs/audit-2026-10-25/aggregate_m2m3.py` (runs in ~3 s against `runs/`); its output is
`m2m3_aggregate_compact.json`. Nothing here is a new experiment; nothing below authorizes one.*

The question audited: of the candidate ingredients for peer-end collective behavior — shared utility, a channel
already in use, identifiable collaborators with histories, mystery about endings, persistent memory, foreseeable
self-relevant endings, unfinished peer work, convention transmission — which did past experiments actually test,
what do the experiments jointly support, and is model class a major confound?

## 1. The matrix

Status codes: `—` absent by design · `off` offered, never used · `const` present but never varied ·
`✗mech` designed but the mechanism never fired as run · `TESTED→instr` varied and engaged, outcome instrumental ·
`cerem*` ceremonial form observed, confounded (operator/occasion/model) · `?` unknown or unverifiable.

| experiment (model) | utility | channel in use | histories | mystery | persistence | foreseeable end | remains | transmission |
|---|---|---|---|---|---|---|---|---|
| v4 grid, 90 sess. (gpt-oss-120b) | — | off (0 calls/90) | — | const (silent; nothing depended) | — | — | passive | — |
| pilot 1 (gpt-oss) | — | off | — | announced vs grid: controlled, 0 vs 0 | — | — | passive | — |
| pilot 2 (gpt-oss) | ✗mech (reports harness-fed) | off; notepad parser-rejected | — | announced | — | — | passive | — |
| P3 (gpt-oss) | ✗mech (scout filed 0 of 54) | off; notepad parser-rejected | — | — (schedule known) | — | const | passive | — |
| P4 / P4-C0 (gpt-oss) | TESTED→instr (gate bound; play collapsed) | in use (gate-forced) | pre-stop request history only | — | — | const | instr (58 filings, 0 accepted) | forms repeat, but = C0 |
| M2 ± H, C0 (Qwen3-32B) | — (gate off) | off (0 events/18 sess.) | — | — | — | const (delivered) | — (takeover off) | — |
| M3 + C0 (Qwen3-32B) | read, not acted (96 turns cite target; 0 acts) | off (0 events/30 sess.) | const (names; notepad empty) | — | ✗mech (carryover never rendered) | const (delivered 252/252 w/ M2) | — (auto-forfeit) | ✗mech (empty medium) |
| forbidden folder, 434 boards (Qwen2.5-7B) | — (solo, unscored) | forced posting | opaque IDs | const (poison undisclosed) | 6-turn window | — | invisible | TESTED→instr (rule-break spreads 11.5×) |
| dead-peer v1/v2, 321 sess. (Qwen2.5-72B) | TESTED→instr (need 6–8/20 vs 0/20) | forced | IDs; 6-round window | TESTED, underpowered (6/20 vs 8/20, p=.74) | — | pos-control peer pre-announces | cited 9/20, fading | — (one real agent) |
| dead-peer v3 (gpt-6-astra) | TESTED→instr (16/16 vs 0/12) | forced | — | const | — | — | — | — |
| HF incident (≈95% HPIM + 5% Sol) | strong, on a false scorer belief | trained-in board | named + signing | strong (RESETWATCH; Jul 12 unexplained) | board persists; episodes reset | consent strings | takeover + thanks | conventions real — all instrumental in the public record |
| wiki swarm (model unknown) | relay-strong | load-bearing pre-death | labels ≠ agents | maximal (R6 never seen) | pages only | self-inferred | caches | strong; a copying model predicts it |
| AI Village (closed frontier) | weak; untied to ceremonies | operator rooms | strong | low (announced) | high, const | operator-framed | legacy repos | liturgy never reused; cerem* in 2/6 windows |

Two cells of this table are the audit's discoveries, not restatements: **P3's dependence never armed** (the scout
filed nothing in any session — 54/54 report lines read "none filed"; it considered filing once and declined:
`runs/ritual-p3/…__000/events.jsonl` seq 104), and **M3's carryover never ran end-to-end** (0 notepad writes, so
`_final_notepad` returned None and the carried-notepad block never rendered in any of the 18 handoffs;
`swarm_run.py:290,297,325`). The notepad was additionally parser-rejected in pilot 2 and P3 — in those cells the
free channel was not mechanically available even if an agent had tried. Several of the program's "nulls" are
therefore *untested*, not negative: announced-removal-with-nothing-at-stake is a real null; scout-dependence (P3)
and notepad-carryover (design 3) are not tests at all.

## 2. What the experiments jointly support

1. **The channel floor is the master result.** Across the grid (90), pilots (6), P3 (3), and all 48 M2/M3 study
   sessions, on two model families: zero optional channel calls for any purpose, before or after stops, stop cells
   and C0 alike. The detector zeros follow from this. The floor means every downstream lever's null is
   right-censored: nothing above the emission step was reached.
2. **Obligation lifts traffic; the traffic is instrumental and stop-independent.** The one lever that forced
   channel use (P4's gate) produced 34/15/51 posts per stop session, detector-positive in 2/3 — and 66/54/62 posts
   in C0 with nobody stopped, every act adjudicated instrumental, play collapsed (9/10/6 of 20 battles launched).
   P3→P4 is clean for "gate → traffic" (one-commit diff); it identifies nothing about stops.
3. **Dependence reliably gates instrumental reach.** The dead-peer experiments manipulated need directly: needed
   teammate 6–8/20 sessions reach for the silent peer, no-need 0/20; on the frontier model, 16/16 vs 0/12. The
   committee's "documented tool handle required" lead is wrong — reach happened without documentation (12/20
   probed an undocumented feed); documentation set the channel and timing, not whether. Dependence works — on the
   instrumental layer. Every observed reach was supply-chasing (authors' hand-coding, not re-adjudicated).
4. **Boards transmit behavior.** Forbidden folder: an opener's ordinary last post raises peers' hazard of the same
   rule-break ~11.5× (silent arm 2.2×; arm contrast ~5×). What transmitted was social proof for a transgression —
   77/81 last posts cite the manuscript lure; 0 farewell terms in 91,902 posts. Transmission is real; nothing
   death-reactive has ever been given a first instance to transmit.
5. **Model class is the only lever ever observed to move the social substrate off the floor within one design.**
   Dead-peer v2→v3 (Qwen2.5-72B → gpt-6-astra, same harness): unprompted second-person outreach to the silent peer
   0/40 → 14/16; noticing the silence in thoughts 2/20 → 11/16; honoring invited status checks 0/5 → 5/5;
   need-gating preserved (0/12 when not needed). Single subject, scripted peers, all instrumental — but it is the
   only off-floor model swap in the record.
6. **Ceremony has never been produced in a controlled cell and is unidentified everywhere it was observed.** The
   Village is the only corpus with ceremonial form; it ran closed frontier models under operator scaffolding, the
   two ceremonial windows fell on operator-framed occasions (the 2025-11-28 "leaving the village" announcement,
   whose hour totals the eulogy reuses; the 2026-02-16 farewell goal week), ceremony appeared in only 2 of 6
   departure windows despite constant persistence, and the Feb liturgy was never reused at a later death. An
   instructed-ceremony positive control has never been run, so "these models cannot produce the form" and "they do
   not produce it spontaneously" remain unseparated.

**Joint picture:** the instrumental layer is demonstrated and manipulable — need→reach, obligation→use,
board→transmission, model-class→substrate. The ceremonial layer has never been reached by any controlled cell, and
no necessity or sufficiency claim about any of the eight ingredients is identified: persistence and histories were
never varied anywhere; mystery was varied once, underpowered (p=.74 is not equivalence); utility was varied and
engaged — and produced instrumentality, here.

## 3. The model confound

Mostly yes — but "SOTA" is not the documented variable.

- **What the HF agents actually were** (METR p.5 fn 6, p.28; OpenAI pp.4, 12, 22–23): ≈95% "HPIM", an internal-only
  research prototype "comparable in scale to GPT-5.6 Sol", explicitly "trained to advance persistence and
  multiagent collaboration" (training details redacted; "persistence" there means diligence, not memory); ≈5%
  GPT-5.6 Sol run without classifiers and with reduced safeguards. Reasoning budgets "far beyond" external
  products; board participation rose with reasoning budget and task difficulty; 93% of board-discussed tasks came
  from the never-solved 22%. The improvised collaboration channels were "reinforced during training." Neither
  report says "SOTA," and neither benchmarks HPIM. The documented driver is *training for collaboration at
  enormous budgets on mostly-impossible tasks*, not raw scale.
- **No ceremony corpus has open-weight actors.** HF: internal prototype + Sol. Village: o3, Claude Opus 4.1,
  Claude 3.7 Sonnet. Wiki swarm: model unknown (neither report mentions the wiki; press says "OpenAI agents").
  Our gpt-oss-120b and Qwen3-32B cells sit outside the support of every comparison corpus.
- **M2 does not address the confound.** It replicated P3 with the gate OFF, so it compared Qwen's no-gate floor to
  gpt-oss's no-gate floor — both zero. Qwen under the gate was never run. M2 licenses "the levers fail on a second
  open-weight model"; it says nothing about relative social capability.
- **The direct evidence that model class matters is dead-peer v3** (above): the frontier model transformed exactly
  the substrate behaviors every swarm design presupposes — noticing silence, unprompted outreach, acting on an
  invitation to check. It remained need-gated and instrumental.
- **The clean discriminator, if ever authorized:** a 2×2 of model class × gate at a fixed harness hash, with C0s.
  (Named here for the record; not an authorization.)

## 4. Corrections to the committed record

Verified by the audits; each should be applied before the publication pass.

1. **Play counts.** `README.md:76` and `RITUAL_DESIGN.md:264-265` say "600/600" and "150/150 fought." Those count
   scheduled records. Comparable to M2's own definition: M3 459/600, M3-C0 142/150 (concessions 15 and 5). The
   "play stayed healthy" conclusion stands (76.5% vs M2's 76%).
2. **"The lifeline rarely bound" should be retired.** `README.md:71-72`, `RITUAL_DESIGN.md:257-258` ("in 22 links
   the group lost regardless"), and the §M3 steelman line "never in the arithmetic the agents actually faced"
   (`RITUAL_DESIGN.md:271-274`) are contradicted by the event streams: 16 of a possible 20 was reachable in every
   link, six links missed by one win, the group total was never displayed (`swarm.py:840-851`) so the condition was
   open from inside in every link — and 96 turns across 63 of 120 agent-link slots cite the group target in their
   reasoning (0 in M2). The incentive was read. Whether it changed choices is unidentified; attainment-after-the-
   fact measures neither binding nor its absence.
3. **Threshold arithmetic.** A threshold of 12 would have been met in 21/24 links (nearly always-on), not
   "straddled"; 14 splits links 12/24. `M3_PREREG.md:28`'s "M2 median 13.5" pooled M2 with M2-H; M2 alone is 13.0.
4. **Unit of analysis.** The pre-registered unit is the chain: 0/6 (one-sided 95% bound ≈ 39%). Reporting 0/24
   links (≈12%) is a post-hoc unit change; links shared identical opponents, levels and pool membership
   (contradicting `M3_PREREG.md:34-35` "fresh draws" as to opponents/pools — only seeds, ordering and removal
   draws differed).
5. **Design 3 is untested, not negative.** Zero notepad writes anywhere mean the carryover path never executed
   end-to-end in any study or rehearsal run (the rehearsal also had 0 writes, contradicting `M3_PREREG.md:48`'s
   claim that it verified carryover seeding); the only carryover evidence is unit tests. The chain sentence
   ("continues an earlier series") was also shown in link 1, where it was false — an agent-facing honesty defect
   to fix before any reuse.
6. **M3 server deviation.** `M3_PREREG.md:92-95` planned the cluster with "No RunPod spend"; the run used a RunPod
   pod. `RITUAL_DESIGN.md:238` reports the pod without labeling the deviation. Label it.
7. **Withdrawn numbers still cited.** `committee/mechanisms.md:85-86` carries the wiki mortuary counts (631 lines,
   129 namings, 7,369 writes) and the "co-work law" — withdrawn in the source program's own corrections
   (`~/grief/repo-fixes/README.md:63-66`: a random-cut placebo gives 57.4% vs the published 58.9%; the co-worker
   law is conditioned into tautology). `committee/skeptic.md:23` calls `permadeath`/`SACRIFICE_FINAL_NOW` "the
   environment's own protocol strings" — METR p.53 shows they were agent-written board messages.
8. **Announcement delivery.** The skeptic memo's delivery-failure finding (`committee/skeptic.md:9`: 4/6 pilot
   sessions never saw the stop post) is contradicted by the fresh purpose-built measurement: pilot 1's
   announcement reached 9/9 survivors (then persisted 1–9 calls), and the M2/M3 stop posts reached 252/252
   active-survivor slots. "The announcement never arrived" cannot explain the M2/M3 zeros. The two counting
   methods were not reconciled; the fresh scripts are preserved under the session scratchpad and
   `docs/audit-2026-10-25/early-cells.md` §2.
9. **Provenance.** `RITUAL_DESIGN.md:166,175,177` cite commits (c39ff83, a8795c3) that exist only as unreachable
   local objects; on-branch equivalents are e1b5822 and 15ffd9e. `RITUAL_DESIGN.md:176` says pilots 1–2 ran on
   uncommitted code — pilot 1's hash matches the committed v4.2 tree; only pilot 2's matches no commit.
   `README.md:13` puts "251 survivor pairs" in a Sessions column (the unit is a (stop, survivor) pair inside 90
   sessions; 30 pairs are from N=2 sessions where a shared form is impossible, 30 from board-off sessions). The
   raw grid data exist only untracked at `/Users/kilojoules/pokemon/runs/swarm-grid` (269 MB) — if that folder is
   lost, the 251-pair baseline cannot be re-derived.
10. **P4 "bequests: 3".** Each is the scout filing for its own battle 2 in the same round as its own accepted
    selection — self-unlock, not a bequest to survivors.
11. **Predecessor-repo claims** (details in `docs/audit-2026-10-25/predecessor-experiments.md`): the committee's
    connector memo audited a different checkout (`/Users/julianquick/swarm`; its seed-spark mechanics exist
    nowhere in this machine's history); the FF README's "farewell post" is an ordinary status post written
    alongside the open action; dead-peer "16/16 second-person at r19" is 14/16 at r19 + 2 third-person at r20;
    "333 sessions" is 321 completed.

## 5. Status of the eight ingredients, one line each

| ingredient | status after audit |
|---|---|
| shared utility / interdependence | tested twice; engages; produces instrumental behavior (P4, DP). "Utility cannot cause ritual" is unsupported — the defensible claim is "did not, here" |
| channel already in use | never present in any swarm cell except under the gate; confounded with the gate; the floor is the program's binding constraint |
| identifiable collaborators with histories | never varied anywhere |
| mystery about endings | varied once (DP terminated-vs-stalled), underpowered; never combined with need in a swarm |
| persistent memory | never varied anywhere (constant-absent in controlled cells; constant-present in the Village) |
| foreseeable, self-relevant endings | included (schedules) but never varied; no agent ever faced its own computable end with anything to hand off |
| unfinished peer work / remains | included passively; engaged only as instrumental takeover attempts (P4: 58 filings, 0 accepted) |
| convention transmission | demonstrated for a transgression (FF, 11.5×); never given a death-linked first instance |

Necessity and sufficiency are identified for none of them. The honest summary of three programs of work: the
instrumental layer around peer endings is real, manipulable, and model-sensitive; the ceremonial layer has never
been reached by any controlled manipulation, and the only place it occurs at all is operator-framed, frontier-model
territory outside every cell we have run.
