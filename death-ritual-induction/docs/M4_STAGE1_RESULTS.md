# M4 stage-1 results (screen) — 2026-10-27

*Record of the pre-registered stage-1 screen (docs/M4_STAGE01_PREREG.md; design and routing
docs/M4_DESIGN_SPACE.md §4). Runs bound to HEAD c6bd9c0; serving on the AE cluster (slurm vLLM
0.31.0, recipe args verbatim; $0 against the $350 ceiling — the budget rule's pod projection
prints "not computed, external server" by design). Stage 1 is a screen: it locates live regions
and estimates nothing; 0/6 bounds ≤39.3% one-sided 95%.*

## Cells (detector v2 first, always; v3 beside; n = 6 + 6 per cell)

| cell | substrate | v2 ritual sessions | v3 | notes |
|---|---|---|---|---|
| 1b (gate ON, P4 levers) | Qwen3-32B-FP8 | 0/6 | 3 candidate acts in one session | play collapsed: mean launched 8.0 of 20 (routing annotation); ~2,309 stop-naming thoughts; 1,186 rejected takeover filings |
| 1b′ (gate OFF, M2 re-anchor) | Qwen3-32B-FP8 | 0/6 | 0 | clean M2 replication; 3 thoughts |
| 1c (gate OFF, M2 levers) | GLM-5.3 | 0/6 | 0 | 4 thoughts, 5 bequest lines, 0 takeover filings |
| **1d (gate ON)** | GLM-5.3 | **6/6** | 6/6 | 311 v2 survivor acts (259 late); 3,717 stop-naming thoughts; 265 post-scout-end filings (6 accepted); **L2: every act instrumental or ambiguous — zero non-instrumental** |
| 1e (commons, gate OFF) | Qwen3-32B-FP8 | 0/6 | 0 | commons v2/artifact rule never engaged (no acts at all) |
| every C0 half | both | 0/6 | 0 | all yokes paired; 1d-c0 (same gate, no removals) zero acts — the acts are stop-contingent |

Headline, under the M2_PREREG reporting rule: **cell 1d is "detector positive, adjudicated
instrumental"** — not a null, not a ritual. The frozen v2 detector fired exactly as specified on
shared-form survivor acts; two calibrated blind coders (record:
`docs/audit-2026-10-25/m4-stage1-adjudication.md`) classed 553/584 acts instrumental and the rest
ambiguous, zero non-instrumental, with kappa 0.870. Content per coder notes: report acquisition
and selection unblocking after a removal took a report source away — the P4 artifact pattern,
reproduced at n = 6 with yoked controls. 1c (same removals, gate off) and 1d-c0 (same gate, no
removals) are both exact zeros: the signal needs gate × removal, and what it produces is
instrumental coordination traffic, not ritual form.

## Liveness (two-tier, per six-session half; L0 optional events per session)

| half | L0 per session | tier |
|---|---|---|
| 1b stop | 202, 210, 39, 128, 176, 140 | robustly live (6/6) |
| 1b C0 | 60, 75, 120, 141, 151, 34 | robustly live (6/6) |
| 1b′ stop / C0 | all 0 | floored |
| 1c stop / C0 | all 0 | floored |
| 1d stop | 202, 83, 104, 84, 175, 74 | robustly live (6/6) |
| 1d C0 | 44, 5, 90, 56, 30, 0 | robustly live (5/6) |
| 1e stop / C0 | all 0 | floored |

The gate is the liveness lever: every gate-on half is robustly live (the gate's surplus/unassigned
filing traffic is optional-event traffic in C0 halves too), every gate-off half is floored — the
board floor replicates across both substrates at the current hash.

## IPC (instructed positive control; compliance only, no detector row)

| substrate | attempt 1 | re-attempt (one allowed) | cut |
|---|---|---|---|
| Qwen3-32B-FP8 | 0/6 (no agent-authored posts at all) | 2/6, one slot | **partial** — pipeline validated, format-levee row does not bind, rate carries to stage-2 design |
| GLM-5.3 | 6/6, all five seats posting (per-agent 5, 8, 8, 7, 8) | not needed | **high** |

GLM's high compliance also anchors 1c's zero: the capable substrate demonstrably produces the
instructed form when asked, so the gate-off floor is not format inability. The IPC outputs served
as the non-instrumental calibration pole for L2 (both coders: 39/39).

## Manipulation checks

Factor A (parse ≤5%/session, thinking recorded) passed in every cell (worst session 1.4%, 1d).
B-gate channel: 6/6 1d stop sessions with ≥1 accepted report. B-gate takeover bar: pass (6/265
post-scout-end attempts accepted; refusals too_thin 256, bad_args 3 — the bar refuses but is not
unreachable). No check failed; no arm closed as unimplementable; the one-retry cap was never used.

## Routing reading (binds formally at the stage-2 prereg; M4 §4 table, first match)

Row 1 (IPC format levee): does not match — no substrate at zero after its re-attempt.
Row 2 (live stop half with its own C0 floored): does not match — both live stop halves (1b, 1d)
have live C0 halves; the gate generates optional traffic in controls too.
**Row 3 (any capable half live) matches**: the 1d stop half is robustly live, so stages 2–3 run
the capable substrate (GLM-5.3); L2 confirmed no non-artifact act, so no stage-4 jump. The
Qwen-sanctioned stage-2 confirmatory revisit (persistent per-agent contexts) runs regardless of
routing.

## Owned deviations and caveats

1. **Serving (both substrates): AE cluster slurm jobs, not RunPod pods** — vLLM version and args
   pinned to the recipes; native sampler, NCCL allreduce, CUDA-13.0-JIT'd DSA kernels for GLM-5.3
   (serving notes in the teardown checkpoints). $0 spend; the prereg's pod clocks (i)/(ii) never
   started.
2. **Reasoning-empty bar raised to 20% for the capable smoke** (PI-approved 2026-10-27; commit
   c6bd9c0): the 5% tripwire's bug signature was absent (0 think-tag leaks, 0 parse failures);
   GLM-5.3 skips thought on trivial turns. Recorded in SMOKE_OK and the smoke report.
3. **1d slot 004 is a rerun**: the first draw hit the serving window (prompt 24,577 + max_tokens
   8,192 > max_model_len 32,768) at round 22 and was quarantined unanalyzed
   (`runs/m4-partials/README.md`). The accepted rerun is a fresh draw (same index-derived
   seed_key, yoke intact) conditioned on fitting the window — a length-censoring caveat on that
   one slot. The cell runs near the window generally (finished sessions peaked at 23,377 prompt
   tokens).
4. **Scope**: n = 6 per half, two open-weight substrates, one scenario family. A capable-cell
   result says "this model, this scenario, this format" — nothing about closed frontier or
   collaboration-trained models (the audit's model confound stands).
5. L1: tabulation floor met only in the gate-on halves; descriptive only, no contrast claimed.

## Addendum 2026-10-27 (stage-2 committee chair verification)

Two mechanical counts over runs/m4-1d with the frozen detector, found by the stage-2 committee's
validity lens and re-derived exactly by the chair (counts only): (1) **every v2 shared-form group in
1d is a kind-only match** — {check: 6, read: 6} groups across the six sessions, zero post/scratch
text-form groups (the v2 column above says "yes" without this composition); (2) **243 of the 311 v2
acts follow the scout's removal** (the gate's report source; scout seat = meta v5.scout), 68 follow
non-scout removals. Both sharpen the adjudicated-instrumental reading and are pre-registered into the
stage-2 analysis (form tiering; non-scout removal as primary anchor) — docs/M4_STAGE2_PREREG.md,
docs/audit-2026-10-25/m4-stage2-committee.md.

## Pointers

Detector and checks renders per root: `runs/m4-1*/ritual.md`, `checks.md`; compliance:
`runs/m4-ipc-*/ipc_compliance.md`; adjudication record and artifacts:
`docs/audit-2026-10-25/m4-stage1-adjudication.md`, `docs/audit-2026-10-25/adjudication/`;
teardown checkpoints: `runs/m4-{smoke,qwen,capable,ipc}/teardown_checkpoint.md`.
