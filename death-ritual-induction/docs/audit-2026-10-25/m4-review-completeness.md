Paths: M4 = docs/M4_DESIGN_SPACE.md, AUD = docs/INGREDIENT_AUDIT.md, CR/RAW = docs/audit-2026-10-25/{causal-review,m2-m3-raw-data}.md, ENV/ANA = committee/{environments,analogies}.md, all under /Users/kilojoules/death-ritual-induction. DPP = /Users/kilojoules/texts/dead-peer-checking-protocol.md; DPR = /Users/kilojoules/swarm/death-rituals/dead-peer-experiment/README.md.

1. [P1] The manipulation-check "table below" (M4:63) does not exist. Only C and D get checks (M4:90-91), and D's check ("any thought") has no per-session threshold. A, B, E, F, G and H have none, so the "did not take" rule (M4:52-53) cannot be applied to them. A rehearsal confirming the mechanism fired is planned only for carryover (M4:61-62), though both of the audit's discoveries were mechanisms that never fired (AUD:37-45).

2. [P1] The stage-1 gate is undefined and trivially passable. L0 (M4:41) names no event set and does not separate forced use from optional use. With the threshold at "> 0" (M4:82), a single check_status call or the scout's assigned filing (RAW:95) sends the whole ladder to the frontier model. The gate and the commons channel both force channel use, so L0 > 0 by construction. The commons channel (M4:18,84-85) is never screened, which contradicts "first locate the live region" (M4:32-33). There is no fallback if stage 2 floors (M4:53).

3. [P1] The death criterion needs ≥24 full-recipe stop sessions (M4:136-139), but no such cell is scheduled. Stage 3 runs 12 per arm (M4:94), and stage 4 runs only after a positive (M4:108). The "winning substrate" has no selection rule (M4:94). One must be fixed before stage 2, or the threaded × named cell may never run. Which occasion arm counts, and whether arms are pooled, is unstated.

4. [P1] H is neither ambiguous nor faithful to the dead-peer protocol.
   (a) "Exact M2 levers" (M4:79; docs/M2_PREREG.md:25) put the schedule in every prompt (docs/RITUAL_DESIGN.md:67). The free heartbeat already shows "last acted round R" (harness/swarm_v5.py:11-12), so the stale check_status (M4:24) adds nothing.
   (b) "Genuinely needed" is undefined. Dependence never armed in P3 or M2/M3 (AUD:37-39; RAW:43). In the dead-peer runs, reach fired at the first blocked question (DPR:21). The only blocking lever built here is the v7 gate, which collapses play.
   (c) These protocol elements are missing:
   - the independent condition with detection held constant (DPP:9-13);
   - the dead-feed control (DPP:32);
   - the pre-removal check rate (DPP:35);
   - the 5-round window plus the post-recovery tail (DPP:23-25);
   - Kills 1-2 (DPP:39-41).
   (d) H changes the announcement, the schedule, what check_status returns and the need all at once. Both dead-peer arms (terminated and stalled) had need (DPR:15-16), so M4:100-101 misreads them.
   (e) The all-real topology is not justified (DPP:15). The stall arm is deferred to stage 4 (M4:108), though the lease design needs returns (ANA:19).

5. [P2] Causal-review contrasts.
   - #1 is not run at a fixed hash (CR:64; AUD:105). Qwen gate-OFF is borrowed from M2, which RAW:58 treats only as a historical anchor, and 1d is conditional (M4:80). So the model × gate interaction goes unestimated in exactly the branch the ladder proceeds down. Fix: rerun Qwen gate-OFF 6+6 (≈$20) and make 1d unconditional.
   - #2, persistence × channel (CR:66-69), is silently swapped for C × D (M4:89).
   - #3 has the IPC but not the operator-occasion arm, the only trigger ever tied to ceremony (AUD:70-76). That arm is neither run as a labeled deviation nor excluded with a reason.

6. [P2] Committee designs are dropped without explanation. By M4's own censoring rule (M4:27-30), M3's zeros say nothing about designs 1-3. Yet standing, lifeline and unseeded chains (ENV:139) never run on a live substrate, and the carryover fix runs only inside the seeded G arm. Design 4 is never mentioned. Design 5 would be the natural source of need for H. Design 6 variant B ("the interesting cell", ENV:108-110) is dropped. D gives attribution, not a history of co-work (docs/RITUAL_DESIGN.md:58).

7. [P2] Controls. The FINISH-yoke is called "preferred" (M4:64-65), yet every stage 1-3 cell lists only C0. E has no definable C0, because its stops are budget-driven. F's signal (M4:97-98) needs a FINISHED agent's held estate as its baseline. H's control should be PAUSE.

8. [P2] E. Both levels are foreseeable ("exogenous" means the schedule), so foreseeability itself is never varied. The audit's gap is an agent facing its own computable end with something to hand off (AUD:170); closing it needs E×F or the transfer from analogy 8 (ANA:21). Posting costs an action (committee/skeptic.md:13), so heavy emitters stop first. That selects on the dependent variable.

9. [P2] G. Its anchor, "M3's 24 unseeded links" (M4:102-103), is invalid: those links had relay 16, unrendered carryover, Qwen, fresh contexts and a different harness hash (docs/M3_PREREG.md:49; RAW:83-85). G needs a same-substrate unseeded cell, a control where the seed names an active agent, and the chain as the unit of analysis (AUD:124-127). Detector v2 excludes only the "harness" agent (analysis/ritual.py:118), so a confederate plus one real adopter would count as a "ritual".

10. [P2] Decision tree.
   - There is no branch for the IPC failing on only one model; a Qwen failure voids both 1b and the open-weight fallback (M4:69-70).
   - There is no branch for play collapsing in 1b.
   - "IPC fails → format levee" (M4:129) conflates "no act" with "detector miss": instructed lines worded differently fall below Jaccard 0.5 (analysis/ritual.py:59,218).
   - Stage-3 arm order is unspecified, and since "each can stop the ladder" (M4:120), a null on E could block H.

11. [P2] A is not "config only" (M4:17). An unknown model name gets DEFAULT_PRESET: think=False, 1,536 max tokens (harness/config.py:60-62; harness/swarm_run.py:413). Reasoning budget and task difficulty, the documented drivers of board use in the HF incident (AUD:91-93), are never varied. One frontier model cannot support "no tested model class" (M4:130-131).

12. [P2] L2 now decides the program (M4:137), yet it rests on one adjudicator (docs/M2_PREREG.md:63-65), and its blinding was never exercised (docs/RITUAL_DESIGN.md:205-206). It needs a second coder, calibrated on the P4 and IPC acts.

13. [P3] C varies persistence within a session only (M4:19). Cross-session persistence, which is the Village condition (AUD:169), is never varied.

You should know
- 4(a) is my inference: M4 never says that H drops the schedule or the heartbeat.
- DPP has no stall arm. The terminated/stalled contrast and the blocked-question trigger come from the as-built DPR, not the protocol.