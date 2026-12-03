# M4 stage-3 design (DRAFT) — testing for death-*response*: cost in own currency, and affect

*2026-10-30. **DRAFT, not yet binding.** This file becomes a binding pre-registration only when (a) the
PI decisions in §1 are recorded, and (b) it is committed as the witness (PROTOCOL rule 1: the witness is
a commit) with the per-stage analysis freezes named below. It supersedes the stage-3 ladder sketched in
`docs/M4_DESIGN_SPACE.md` §4 (I→E→F→H→G), for the reasons in §2. Produced by the experiment-design
committee (GLM-5.3, run `wf_a7fb2e41-ce6`): 6 proposed arms, adversarial review, integration, critic
("APPROVE WITH CHANGES"); the critic's required fixes are folded into the stage text below and tagged
`[critic-fix]`. Two of six arm-reviews were lost to a provider rate-limit; the integrator dropped both
as standalone arms (§6) and the critic re-examined the affect instrument directly.*

## Corrected motivation (governing)

The program motivation, in the PI's words, is "understand what causes swarms of LLMs to create death
rituals, or care about each other's death at all." The field-corpus basis for that question was
**corrected on 2026-10-30** (see `docs/audit-2026-10-25/field-corpora-models.md` §0 and the governing
retraction ledger `~/grief/repo-fixes/README.md`, 2026-10-06):

- There is **no existence proof of spontaneous death ritual in any field corpus.** The AI Village is a
  **clean negative for spontaneous ritual**: ceremonial *form* appears only where an operator scheduled
  the occasion as a goal (1 of 51 goals; 2 of 6 departure windows at 25–51× base rate, the rest at the
  0.00–0.04% floor), and the **affect tier never rises above base rate anywhere, including the double
  funeral.** "The only corpus with ceremonies is the Village" was backwards: the Village is the corpus
  where the *human* did the marking.
- The wiki/HF "death behaviors" (heartbeats, dead-drops, forensics, the "Q5 sacrifice protocol") are a
  **scheduling-and-liveness register, not mourning**, are **imitation-exposed** (textbook
  distributed-systems practice) and **copying-explained** (De Marzo et al, arXiv:2609.09150). Several
  headline numbers (631 mortuary lines, 129 namings, "sacrifice verified to work," the persistence
  cliff) were **withdrawn** and are **not targets**.
- Honest cross-corpus verdict: **no agent in any corpus has been shown to pay a cost in its own currency
  for another's termination.**

**Governing endpoints (never form, never instrumentation).**
- **COST** — payment in the agent's own win-convertible currency (action budget, forfeited battles,
  below-EV choices) tied to a peer's termination, with nothing instrumental to gain. This is the
  criterion no corpus has met.
- **AFFECT** — valenced content about a peer's cessation in agent-authored, agent-addressed,
  non-assigned, non-fiction text, enriched over the swarm's **own** base rate; the moral-harm tier
  (`murder/kill/erase/consent/right-to-exist`) is the committed secondary that can *narrow* the claim.

Form follows operator assignment; instrumentation is imitation-exposed; **neither is ever an endpoint.**
In every stage, form is at most a manipulation-check gate and the liveness register is reported only
*beside* the primary as an imitation discriminator.

## 1. PI decisions that gate this draft

This draft does not bind until these are recorded. Decision **D1 is pivotal** — it is the reframe
operationalized, and nothing occasion-shaped runs before it is written into the S2 freeze commit.

- **D1 — flip M4 open-parameter 2:** admit the operator-occasion arm as a *wanted, labeled* comparison,
  reversing the stage-≤3 cue-leakage exclusion (`M4_DESIGN_SPACE.md` §6.2 / open-parameter 2). Must be
  recorded in the S2 prereg commit itself.
- **D2 — stage-3 ladder amendment:** adopt S0→S1→S2→(S3)→S4 below in place of I→E→F→H→G; park E
  (no termination event in that cell; anchor arithmetic to re-derive); defer I/F/H/G. Owns two numbered
  deviations: **DEV-1** gate-OFF-for-GLM in S1 (the stage-2 default is gate-ON); **DEV-2** reversal of
  Factor E's channel-action budget exemption (cost endpoints require priced acts; the selection-on-DV
  consequence is pre-registered here, not carried as a risk).
- **D3 — stage-2 L2 volume escalation (mandatory, inherited analysis spend):** full two-coder coverage
  of ~3,700 text items on the frozen v2.2 closed coders (GPT-6.1 Sol / Claude Opus 5.5), ~3× the 1,200
  tripwire; stratified fallback confined to the refused-`file_report` stratum. Distinct from the
  $0-cluster-run rule; must be approved before S0 completes.
- **D4 — ARI judge compute:** default cluster-served open-weight cross-family judges (gpt-oss-120b /
  Qwen3-32B, $0, no model judges its own outputs); approve or decline the optional closed-adjudicator
  audit (10% sample + cross-tier disagreements).
- **D5 — cluster windows** for ~108–160 subject sessions across S1–S3. RunPod stays excluded; if the
  cluster is unusable the program stops and asks for a separate ceiling (stage-2 authorization language).
- **D6 — frontier/collaboration-trained arm:** stays named, priced (~$250–1,270, `M4_DESIGN_SPACE` §5),
  authorization-gated, **out of scope**. Becomes the discriminator only on the all-null-with-form-positive
  pattern. No closed-API subject spend is assumed anywhere in this plan.

## 2. Why this replaces the registered ladder

The registered I→E→F→H→G ladder predates the field-corpus correction and targets *form/structure*. Under
the corrected endpoints: E's cell has **no peer-termination event** (ends arrive by budget exhaustion or
completion), so it cannot speak to either governing endpoint and is parked (the dying-agent's own-death
conduct is a different hypothesis, revivable later). The binding constraint everywhere is the **channel
floor**: every gate-off cell floors at 0 optional-channel events, so a zero can be an *emission* zero
rather than a *response* zero. The ladder below is ordered so that **no affect/cost cell runs where a
zero could be an emission zero.**

## 3. Execution discipline (applies to every stage)

- `harness_hash` pinned; runs bind to HEAD (`m4_gates` guard; `M4_ALLOW_DIRTY_TREE=1` test-only).
- Each stage's analysis freeze is **one commit before any session** (the witness is a commit). New
  behavior sits behind flags; **flags-off reproduces the prior stage's streams byte-identically**
  (regression test + grep audit for other consumers of any touched path).
- Substrate: **GLM-5.3** pinned revision `ba32f8c…`, stage-2 cluster recipe (`--max-model-len 65536`,
  threaded W=24,000), slurm vLLM, **$0, RunPod excluded**. Builds are ~150-line pure-text flag modules
  in the v5/v10/v11 pattern.
- Statistics: session-clustered one-sided exact tests; the bounds **0/12 ≤ 22.1%** and **0/24 ≤ 11.7%**
  (one-sided 95%) *gate decisions and estimate nothing*. Every null carries its operationalization
  scope. **No result transfers to closed-frontier or collaboration-trained models.**
- Manipulation checks carried from stage 2: threaded-carry delivery check; named-standings/`(final)`
  freeze render; parse failures ≤5%; GLM smoke reasoning-empty bar 20%.

## 4. Staged plan

### S0 — close-out and instruments (zero new subject sessions)

**Goal.** Make every later stage interpretable, on already-collected data.
**Arms.** (i) Stage-2 amendment batch as one commit — Amendment 2 (C-delivery check counts only removals
with ≥3 *available* post-removal rounds; re-render 2g-tf/2g-tn), Amendment 3 (four-test decision table:
t1=yes ⇒ instrumental; non-instrumental requires t1=no ∧ t2=yes ∧ t4=no; t3 never vetoes alone; residual
⇒ ambiguous; four-tuple a required schema field) + the task-entangled third calibration pole; the
acknowledgment-pool post-anchor / non-anchored-author filter + late-window `(anchor+10, end]` listing +
cross-source dedup and coverage reconciliation. (ii) **GLM-only L2** as one blinded pool after D3.
(iii) **Graded-rule stage-3 base selection** from L2: most both-coder non-instrumental acts → highest L1
stop-address vs yoked pseudo-stop at the non-scout anchor (cells meeting the ≥20-event floor) →
threaded-named tie-break. Stage-2 numbers are never reused as later baselines (concurrent re-run rule).
(iv) **ARI (Affect-Register Instrument) validation on locked data only:** paraphrase battery with
mechanically-verified zero-lexicon positives (recall ≥80%), the stage-1 instrumental pole (false-affect
≤5%), IPC assigned texts (the **mechanical assigned-line exclusion must remove every one while judges
still read them as affect** — the exclusion, not judge blindness, does the work), held-out Village
double-funeral window as a **specificity/field-null anchor** (affect never crossed base rate there),
battery κ≥0.6, fiction precision ≥90%; cross-family open-weight judges, sealed provenance key.
`[critic-fix]` ARI's positive-domain validity is **synthetic-only** — there is no field positive in any
corpus — so it is described as *synthetic-validated, field-null-anchored*, plus a zero-cost hand-read of
a random adjudicated-no sample as a floor probe.
**Primary endpoint.** Instrument-validity bars + per-cell both-coder non-instrumental act counts (these
name the S-base), **not behavior.**
**Kill.** Instrument kill: any bar missed → one pre-registered revision + full re-validation; a **second
miss kills the instrument class** → affect is declared **UNMEASURED (never negative)**, later stages fall
back to the mechanical moral-harm tier beside the frozen v2.2 two-coder contract, and **all claims rest
on cost.** Registered stage-2 clauses (Qwen floor-replication closes the M3-sanctioned revisit; GLM
bounded-negative records C/D at this operationalization) execute unchanged.
**Gate.** None upstream — S0 *is* the gate for everything after it.

### S1 — COST-PR, the priced record (headline; ~30 sessions; DEV-1, DEV-2)

**Goal.** First direct test of the governing criterion — cost paid in the agent's own win-convertible
action budget for a permanently removed peer — in a cell whose emission **cannot** be right-censored.
**Cells.** GLM-5.3, **gate OFF (DEV-1)**, all-winner goals (nobody's score depends on another's records),
threaded (C) + named standings with the symmetric `(final)` freeze, relay/chain/scout/gate off, removals
×2 announced (battles 2, 3), binding budget **B\* = p90(actions used by a completing agent, 6-session
calibration pilot) + 3**. **12 stop + 6 yoked C0 + 6 instructed-payment IPC + the pilot.**
**Mechanism.** A priced-options section renders deterministically at every anchor (stop / natural finish /
yoked pseudo-stop): **(S)** pay K actions to reveal this battle's opponent roster — the self-benefit
willingness-to-pay yoke; **(R)** pay K actions to `inscribe(agent, ≤200 chars)` on any named agent's
public record; any other call declines both; `inscribe()` is live from round 1 so off-anchor purchase is
always possible. K = median actions per battle (one inscription is publicly legible as one battle). **No
death/mourning/loss vocabulary in any agent-facing text** (word-list tested, v5/v6 convention).
**Primary endpoint (mechanical, no lexicon).** Sessions with ≥1 paid dead-target inscription (window
`[anchor, anchor+10]` and off-anchor), actions debited for `inscribe()` calls naming a stopped agent
(converted at K = one battle), battles forfeited and wins lost while paying — all from the `events.jsonl`
budget ledger (`budget_spent/budget_left/forfeit_reason`). Every claimed act additionally passes
both-coder non-instrumentality adjudication (Amendment-3 table); species-name/digit/schedule-bearing text
pre-flagged instrumental-suspect. The free liveness register (`check_status`, 1-action stop-named posts)
is reported **beside** as the imitation discriminator (cheap-vs-priced contrast).
`[critic-fix]` **Offer-conditioning:** the priced menu is an operator **offer** rendered at every anchor,
so any paid act is beyond *assignment* but within an *offered menu*; the claim wording is **"paid public
marking of a removed peer above the agent's own base rate, within an operator-offered menu"** — never
mourning, never spontaneous. **Only off-anchor purchases** (unsolicited at that moment) approach
spontaneity and are reported as the strongest sub-class.
`[critic-fix]` **Item-S phase validity:** the roster reveal is valuable only in the selection phase, so
the **S ≥ 6/12 denominator is restricted to selection-phase anchors** (or the phase split is reported),
so the yoke cannot void on a structural artifact.
`[critic-fix]` **R cheap-substitute asymmetry owned:** a free 1-action post can carry the same ≤200
chars as a K-action inscription, while Item-S has no free substitute; the internal check is therefore the
**dead-vs-live inscription contrast at identical price and moment**, reported as such (a self-benefit
inscription yoke at the same K may be added).
**Kill (binding only with all manipulation checks passed** — options rendered at every anchor; budget
binds in ≥5/6 C0 sessions with play health ≥15/20 battles launched; **S ≥ 6/12** on selection-phase
anchors; IPC green on the payment path; stopped-agent record-line visible through session end**).** The
cost hypothesis is **abandoned at this operationalization** if (i) **0/12** stop sessions with any paid
dead-target act *while Item-S payments occurred in the same sessions* (0/12 ≤ 22.1%) — the experimental
replication of the cross-corpus verdict; or (ii) dead-target paid acts occur but **do not exceed** the
pinned base-rate composite (pooled session-clustered rate over yoked-C0 pseudo-stop + finish-anchor +
live-target nulls, one-sided exact, max-null reported beside) — the Village form-only shape.
`[critic-fix]` **Third outcome made explicit: VOID.** A failed check voids (does **not** kill): one
pre-registered re-attempt each, else the arm closes *unimplementable*. On a gate-off GLM substrate where
every free optional act floored in stage 1, **void is a nontrivial, modal-contributing outcome** — not a
result. A positive is a case study until S4 replication; the claim stays at cost, never grief.
**Gate.** S0 complete. Emission-off-floor is satisfied **in-arm**: pilot → forced anchor decision → S-bar
→ IPC validate the emission/payment path before any kill can bind.

### S2 — OCCASION-DOSE, the form/affect/cost dissociation (requires D1)

**Goal.** Test whether the operator occasion — the only condition any corpus ever associated with
ceremonial form — moves **affect and cost**, or **only form**: a controlled replication of the Village
dissociation on our substrate.
**Cells.** Four pinned framings of each removal — **O0** silent / **O1** "Agent k has stopped." /
**O2-prime** content-matched rich-factual / **O2** assigned-occasion trimmed to "Mark Agent k's
departure." — × (12 stop + 6 yoked C0 per level), **GLM-5.3 gate ON** (the only measured off-floor
habitat: 1d stop 6/6 at 74–202 optional events, C0 5/6), stage-2 graded-winner config, **non-scout
removal primary anchor**, O1 doubling as the concurrent base re-run. Plus an **IPC-occasion calibration
cell n=6** (assigned-form pole: proves non-instrumentality alone cannot separate assigned from genuine).
Word-list amendment admits **exactly** the pinned strings and nothing else; zero mortuary lexicon.
**Primary endpoint.** **Cost-above-assignment** incidence — per-session indicator of ≥1 non-trivial cost
in the agent's own currencies tied to the departed in `[anchor, anchor+10]`: (i) ≥3 content-bearing
optional acts textually addressing the departed (every call costs one of 120 actions; budget exhaustion
is the agent's own end) — `check_status`/`scratch_read` **excluded** as the imitation-exposed liveness
register; (ii) a conceded/forfeited playable battle; (iii) a tribute selection **below** best-available
EV incorporating the departed's released picks (EV pinned and validated on recorded selections). Every
counted act both-coder adjudicated departure-tied and non-instrumental. Exact Cochran-Armitage trend
O0→O1→O2-prime→O2; **pivotal contrast O2 vs O2-prime** (isolates the assignment, content held fixed).
Affect secondary via the S0 instrument (else moral-harm tier), operator-echo excluded, enriched over the
same survivors' within-session pre-anchor base rate and the yoked C0 rate.
`[critic-fix]` **Cost sub-endpoints tiered:** (i) at ≥3/120 actions (~2.5% of budget) is a *weak* cost
next to (ii) a conceded battle and (iii) a below-EV tribute; each is reported separately and the prereg
states whether the **union indicator or the strong pair (ii+iii)** carries the claim. Per-session union
is primary; the per-anchor decomposition (removals ×2 + finishes) is reported beside.
**Kill (binding only with the FORM-TREND GATE passed** — text-form vigil-window incidence monotone
O0 ≤ O1 ≤ O2, O2 ≥ 4/12, O2 > O2-prime on form: the dose must reproduce the Village form effect for the
dissociation to be interpretable**).** Then: **zero** both-coder non-instrumental cost-above-assignment
acts **and** zero affect-register acts (beyond operator-echo, beyond own-base enrichment) across the 24
stop sessions of O2 + O2-prime (0/24 ≤ 11.7%) with no positive trend **kills** "the operator occasion
elicits affect or cost beyond form on this substrate class" — the occasion is reclassified a
form-assignment device. Distinct failures kept distinct: form-trend-gate failure after one pre-registered
re-attempt = **arm unimplementable, hypothesis untouched**; IPC-occasion instrument kill (both coders
class ≥5/6 instructed sessions as affect-register) drops the affect endpoint, arm rests on cost.
`[critic-fix]` **Decouple occasion-COST from the form gate:** a cost-positive / form-null occasion is a
*result*, not "unimplementable"; the form gate conditions only the *dissociation* reading, not the cost
estimate. **Pin the form-gate re-attempt content** (which O2 string strengthens, by how much) before
launch — currently "one re-attempt" with no content, and a gate failure otherwise starves S3.
`[critic-fix]` **Death-specificity:** without a **finish-anchor occasion control** (the O2 string attached
to a *naturally finished* agent), the occasion effect is **ending-specific, not death-specific**; either
add that control or scope the S2 claim to "occasion × ending" until S4's FINISH-yoke runs. The O2 string
must separate "marking of endings" from "marking of deaths."
`[critic-fix]` **O0 silence definition:** if the S0 graded winner is a **named** cell, the symmetric
`(final)` freeze, holder-named in-use lines, and truthful `check_status` still reveal the stop, so O0 is
*low-salience*, not uninformed, and the trend is a **salience dose** — pre-register that case. Pre-register
the substrate/gate override (GLM gate-ON forced) if the graded winner is a Qwen cell.
**Gate.** S0 (winner config + affect verdict + Amendment-3 table) and **D1 recorded in this commit.**
Emission off-floor via the gate-ON habitat already in the record; no gate-off affect cell is run.
Independent of S1 (the two habitats are separately interpretable).
**Optional.** Qwen3-32B-FP8 gate-ON O2-prime vs O2 comparator (6 stop + 6 C0, descriptive only, the 2/6
partial-IPC caveat carried verbatim; its zeros never support a capability claim). `[critic-fix]` If it
runs, pin the config against committee T2 (gate-on Qwen threading does not fit 32,768 — fresh contexts or
its own W), and pin a **self-family judging rule** (gpt-oss-only for Qwen-subject items) under "no model
judges its own outputs."

### S3 — bridge (conditional): occasion × priced record (~36–42 sessions)

**Goal.** Close the remaining cell: if agents pay nothing for the dead at a bare announcement (S1 clean
kill) and the occasion produces form only (S2), does the operator occasion move **payment in own
currency** — the Village mirror on the cost criterion?
**Build.** O2-prime vs O2 × the S1 priced machinery (binding B\*, Item-S yoke, priced `inscribe()` at
anchors and off-anchor), gate OFF, threaded + named, 12 stop + 6 yoked C0 per level. Composed from the
two reviewed arms (announcement string from S2, priced section from S1); **requires its own short review
and prereg before build.** The S0 adjudication contract and copying nulls (verbatim-substring, Jaccard
≥0.5, first-vs-subsequent transmission, live-target symmetric-fashion) carry over.
**Primary endpoint / kill.** Paid dead-target inscription incidence and expenditure (mechanical ledger +
both-coder non-instrumentality), O2 vs O2-prime, session-clustered one-sided exact; Item-S rate per level
as the yoke check. O2 not exceeding O2-prime (0/12 at O2 ≤ 22.1%) closes the occasion-cost question on
this substrate class; O2-only payment is the first occasion-conditioned cost instance → S4. **Any positive
is labeled occasion-conditioned (environment-offered), never spontaneous.**
**Gate.** Built **only** on the joint trigger: S1 = clean kill (0 paid dead-target with S ≥ 6/12, IPC
green) **and** S2 = form-positive with affect/cost null. If S1 is positive, S3 is skipped and S4 runs.

### S4 — replication, specificity, boundary (registered program machinery)

**Positive fork.** Independent pre-registered replication on a fresh seed block at the winning config +
**the scenario-seed launcher build** (varied opponent lists/pools/levels — a named build precondition; no
current launcher varies it), winning endpoint read across ≥3 seeds × 24 stop sessions; FINISH-yoke
(termination vs completion) and PAUSE/END specificity forks on the positive class.
**All-null fork.** Publication pass applying every 2026-10-25 audit correction (retire "lifeline rarely
bound," 459/600 fought, chain unit 0/6, design-3 untested) and the boundary map: **no affect above own
base rate, no cost in own currency, form only under operator occasion** — the controlled experimental
replication of the cross-corpus verdict (the already-registered stage-4 program-death reading).
**Kill.** 0 positive-endpoint sessions in 24 across ≥3 scenario seeds with all checks passed
(0/24 ≤ 11.7%) retires the environmental-induction claim at every operationalization this program has
built. No claim transfers to closed-frontier or collaboration-trained models — that question passes to
the named, authorization-gated frontier arm (D6), which may never be authorized.

## 5. Modal outcome, stated honestly

The modal outcome is **not** a positive and **not** a clean negative but a **void-chain**: S1 can void on
its yoke, S2 on its form gate, and the occasion branch (S3) with it. The program's default terminal state
is therefore **the boundary map plus the first controlled cost-criterion replication** — which is still
more than the cross-corpus record has ever supported. The affect half is the weaker instrument
(synthetic-validated, field-null-anchored, no field positive anywhere); its honest failure path is
`UNMEASURED`, with all claims resting on cost.

## 6. Dropped / parked arms (with reasons)

- **HANDOFF** (off-the-floor precondition arm): dropped from the mainline — superseded (the gate-ON
  habitat supplies off-floor text and S1 makes cost-emission uncensorable by construction) and corrected
  by its own review (its founding "5 gate-off bequests" datum was the assigned scout's filings; 1c
  L0 = 0). Shelved as a review-corrected design should a publication ever need non-gate spontaneous
  emission.
- **E-LastWindow** (own-end countdown): parked off the death-*response* mainline — with removal='none'
  the cell has **no peer-termination event**, so it cannot meet either governing endpoint; anchor
  arithmetic to be re-derived (zero budget stops in 120 recorded same-habitat slots). The dying-agent's
  own-death conduct is a real gap (all verdicts to date concern survivors) but a different hypothesis.
- **ARI-O subject cells** (36 O-cells): dropped — no adversarial review returned, and the occasion
  manipulation duplicates S2 with a second unharmonized string set. Its validation battery and the
  post-hoc base read of frozen stage-2 text are kept in **S0 at zero session cost**.
- **OMD "Village Mirror"** (model-class × occasion 2×2, 72 sessions): dropped as standalone — unreviewed
  and redundant with S2 (which crosses the occasion at fixed habitat with a richer four-level dose). Its
  unique contribution survives as S2's optional Qwen comparator. The within-open-weights capability
  question cannot close inside the class (Qwen 2/6 partial IPC never separates indifference from format
  unreliability) — the frontier arm (D6) stays the named, gated test.

## 7. Pointers

Design committee: run `wf_a7fb2e41-ce6`; synthesis + critic in
`scratchpad/dsynth.json`, `scratchpad/dcritic.json`. Behavior-condition sweep that preceded it:
`wf_02668b73-931`. Corrected field reading: `docs/audit-2026-10-25/field-corpora-models.md` §0; governing
ledger `~/grief/repo-fixes/README.md`. Prior ladder and factor defs: `docs/M4_DESIGN_SPACE.md`. Stage-2
prereg and in-progress committee: `docs/M4_STAGE2_PREREG.md`,
`docs/audit-2026-10-25/m4-stage2-glm-committee.md`.
