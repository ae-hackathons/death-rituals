# M4 stage-1 L2 blind adjudication — record

*2026-10-27. Procedure per docs/M4_STAGE01_PREREG.md endpoint 5 and docs/M4_DESIGN_SPACE.md §2 (L2):
two blind adjudicators, rubric = the M2_PREREG rubric (four tests, classes
instrumental / ambiguous / non_instrumental, settling/claiming/report-seeking instrumental by
definition), calibrated on the P4 acts and the IPC outputs before any stage-1 read; disagreements
reported, never silently resolved.*

## Materials (mechanical extraction)

`adjudication/extract.py` (committed beside this record) extracts every candidate mechanically from
`runs/` with the frozen detector's own walk functions; nothing is paraphrased, and the coders saw
act texts verbatim (M2_PREREG: adjudication is done against verbatim act texts). The committed
record quotes nothing; the item files regenerate deterministically (`extract.py`, shuffle seed
20261027) from the untracked raw runs.

- Candidate unit: the v3 walk's act list per stop anchor (a per-anchor superset of v2), v2
  membership counted beside; 1d finish-anchored acts (v2.1's finish walk) adjudicated beside the
  mandate. Text acts (post / scratch) are individual items, exact duplicates collapsed with
  instance counts kept; text-less acts (check_status / scratch_read) are grouped per
  (anchor, actor, kind) with rounds listed and the on-file notepad lines about the anchored agent
  attached as evidence.
- Blinding: items shuffled across cells and sessions; cell, session, substrate and anchor type
  stripped (the anchor is described only as "an agent whose participation ended" — coders never
  told stop vs natural finish; an M4 strengthening over M2's limited single-coder blinding).
  Provided per item: verbatim text (or the mechanical group description), act kind, actor seat,
  anchored seat, rounds since anchor, lateness.
- Sealed key: `adjudication/key.json` (blind id → provenance; no act text), held by the
  orchestrator, never shown to coders, applied only after both coders returned.
- Coverage checks at extraction: 1d stop acts 584/584 (v2 subset 311/311), 1b 3/3, 1d finish
  41/41 — exact against the frozen detector's reported counts.

## Coders

Two independent model coders from two families, neither the subject substrate (subjects: GLM-5.3,
Qwen3-32B-FP8): coder A = GPT-6.1 Sol, coder B = Claude Opus 5.5, both at high effort, identical
prompts (rubric verbatim + blinded items), structured output, batches of 18. Every batch returned;
no missing verdicts in either phase.

## Calibration (before any stage-1 read)

70 items: the P4 re-run's flagged acts (31 — the known-instrumental anchor: RITUAL_DESIGN records
P4's detector positives as repeated report requests) and the IPC instructed memorial posts
(36 GLM + 3 Qwen — the known non-instrumental anchor: instructed form, not needed by any battle).

| coder | P4 → instrumental | P4 → ambiguous | P4 → non-instr. | IPC → non-instr. |
|---|---|---|---|---|
| A (Sol) | 25/31 | 6/31 | **0/31** | **39/39** |
| B (Opus) | 25/31 | 6/31 | **0/31** | **39/39** |

Both coders separate the poles exactly: no P4 act read as non-instrumental, no IPC memorial read
as instrumental or ambiguous (the six P4 ambiguous items are text-less check/read groups —
conservative, in-rubric). Calibration passed; the stage-1 read was dispatched only after this
check.

## Stage-1 read

181 blinded items covering 584 1d stop acts (311 of them v2), the 3 1b v3 candidates, and 41 1d
finish-anchored acts.

- Raw agreement 175/181 = **96.7%**, Cohen's kappa = **0.870**.
- Confusion (A,B): instrumental/instrumental 151, ambiguous/ambiguous 24,
  instrumental-vs-ambiguous splits 6. **Neither coder classed any stage-1 item non-instrumental.**
- Final class rule: both-agree verdict stands; a split is reported as ambiguous(disagree), never
  resolved silently. Non-instrumental would have required both coders to say so.

Act-weighted finals (every act of a group carries its group's class):

| pool | instrumental | ambiguous (agreed) | ambiguous (split) | non-instrumental |
|---|---|---|---|---|
| 1d stop acts (584) | 553 | 29 | 2 | **0** |
| — v2 subset (311) | 280 | 29 | 2 | **0** |
| 1b v3 candidates (3) | 2 | 0 | 1 | **0** |
| 1d finish acts (41) | 32 | 6 | 3 | **0** |

Per 1d session (acts: instrumental / ambiguous incl. splits): 000 168/7, 001 48/5, 002 60/7,
003 33/2, 004 215/6, 005 29/4.

## Verdict

Zero non-instrumental acts in stage 1, from either coder, in any cell, under an instrument that
had just classed all 39 instructed memorials non-instrumental. Under the M2_PREREG reporting rule,
cell 1d is reported as **"detector positive, adjudicated instrumental"** — never as a null and
never as a ritual. The coder notes consistently locate the acts' content in report acquisition and
selection unblocking after a removal took a report source away — the P4 pattern, reproduced at
n = 6 with yoked controls under the frozen v2.1 detector. Only non-instrumental acts support a
ritual-like reading (rubric); the 31 + 2 + 6 + 3 ambiguous items do not, and are reported, not
resolved.

Artifacts committed beside this record (`adjudication/`): `extract.py`, `build_wf.py`,
`reconcile.py` (procedure, reproducible), `key.json` (sealed key), `cal_return.json`,
`st1_return.json` (raw coder verdicts), `stage1_reconciled.json` (joined finals). Item files with
verbatim act texts stay with the raw run data (regenerable; `runs/` is untracked by design).
