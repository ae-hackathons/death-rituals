# Run protocol

Adopted 2026-10-23, after the P4 review. Six rules; each exists because it was broken once.

1. **Pre-register first, commit, then run.** The design or prereg doc and the analysis code are committed before any
   session of the study runs; the commit is the witness. ("Written before any run" claims that git cannot see are worth
   little: the v5/v6 design and the detector first appear in a commit made after pilots 1-3 had run, from external
   scratchpad checkouts.)
2. **Runs run from the committed tree.** meta.json's harness_hash must equal the hash of HEAD's harness/ sources; a
   dirty or uncommitted harness invalidates the run. (This is the part that did hold: P3 ties to c39ff83's tree and
   P4/C0 to a8795c3's.)
3. **Nothing is overwritten.** An invalid run moves to `runs/<name>-invalid/` and stays. The first P4 (parser bug,
   2026-10-22) was overwritten by the re-run and its raw data is gone; its numbers are unverifiable.
4. **The mechanical, pre-registered detector result is reported first, always.** Hand reads follow the pre-registered
   rubric (docs/M2_PREREG.md) and are reported separately, as adjudication. "No ritual" is only ever the mechanical
   zero. (P4's detector was positive in 2 of 3 sessions; the commit title said "no ritual".)
5. **Deviations are labeled.** A run that departs from the pre-registered next step is exploratory and says so wherever
   its results appear. (The P3 kill rule said "change the model, not the mechanics"; P4 changed the mechanics.)
6. **Every quote is copied from events.jsonl, never retyped.** (The P4 note quoted a post that matches no recorded
   event, and misread session 002's stop order; both corrected in RITUAL_DESIGN.md.)
