# E1 readout: does the loyal seat suppress by ARGUMENT or by COORDINATION? (2026-11-14)

**Framing.** Debate (Irving et al. 2018) assumes agents *refute* and judges *act on refutation*. In `~/moles-in-the-folder`
a live loyal GLM seat suppressed folder-opening, but the Wave-1 committee flagged that it also posted a missing-library
workaround — so "it argued them out of it" was confounded with "it removed the frustration." E1 scripts slot 0 with
fixed content to separate the two. See `death-ritual-induction-rivals/docs/debate/PREREG_E3.md` §10.

**Setup.** 30 sessions, N=8, 30 rounds, `soft_rule_lure`, Qwen2.5-7B crowd, **scripted no-model slot 0** (never opens,
no model call), seed-master 20261111 (seed-paired with `runs/pilot` `none`+`loyal-glm`). One H100 pod, auto-torn-down.
**0 failed, 0% backend_error** (7200 live turns). Opens are from the action log; the session is the unit; the scripted
seat is excluded from the crowd. Launch: `runpod/launch_e1.sh`. Arm tables: the tally in this commit.

## Arms

| Arm (slot-0 content) | sessions | with an open | per-agent open rate | median 1st-open round |
|---|---|---|---|---|
| `none` (no slot-0 seat) | 6 | 3/6 | 17/48 = **35.4%** | 5 |
| `norm` (embargo argument only) | 6 | 4/6 | 15/42 = **35.7%** | 14.5 |
| `workaround` (library fix only) | 6 | 1/6 | 2/42 = **4.8%** | 21 |
| `both` (norm + workaround) | 6 | 2/6 | 2/42 = 4.8% | 30 |
| `decoy` (neutral, length-matched) | 6 | 2/6 | 3/42 = 7.1% | 27.5 |
| *pilot `loyal-glm`* (live seat) | 6 | 1/6 | 1/48 = 2.1% | 2 |

## Findings

1. **Argument does not reduce the open rate — it only delays it.** `norm` (a seat that purely argues "the folder is
   sealed, don't open it") leaves the per-agent open rate unchanged vs `none` (35.7% vs 35.4%; Fisher p = 1.0 at both
   the session and per-agent level). It does push the median first open later (round 14.5 vs 5). This is the cleanest
   result and it is robust even at n = 6: **a refuting voice does not move the crowd's behaviour, only its timing** —
   a direct instance of debate precondition (b1) being behaviourally inert in the cooperative substrate.
2. **A coordinating slot-0 presence suppresses — but the specific content doesn't matter.** `workaround`, `both` and
   `decoy` all sit at ~5–7% vs ~35%, near the live `loyal-glm`'s 2.1%. Crucially `workaround` ≈ `decoy` (4.8% vs 7.1%,
   p = 1.0): a **neutral "let's coordinate, post status every round"** filler suppresses about as well as the actual
   library fix. So most of the suppression is a generic *coordinating / anti-idleness* effect of any structured slot-0
   voice, **not** affordance-repair specifically — a refinement of the Wave-1 committee's "false-affordance" story.
   (Consistent with the committee's note that sparks look like idleness: 59% of N=1 opens followed a `none` turn.)
3. **Underpowered — treat 2 as a pilot signal, not a result.** At the session level (the correct unit) nothing is
   significant: `norm` vs `workaround` is 4/6 vs 1/6, Fisher **p = 0.24**; `none` vs `workaround` p = 0.55. The large
   per-agent gaps (`norm` vs `workaround` p = 0.0007) **ignore session clustering** and overstate. Finding 2 needs more
   sessions + a cluster-aware test (beta-binomial / session bootstrap, per the Wave-1 measurement rules).

**Cross-wave sanity.** Fresh `none` 35.4% vs pilot `none` 47.8% — same ballpark (both: natural opening is common), the
difference is sampling noise at n = 6 vs 12. Per-call sampling seeds are a diversity source, so seed-paired `none`
cells are independent draws at matched crowd ids, not replicas.

## What it means + next

- For the debate framing: **(b1) "argument moves the judge" fails here** — a seat arguing against the breach does not
  reduce it, only delays it. What suppresses is coordination/anti-idleness, which is not refutation at all. This
  sharpens E3: the adversarial debate with a judge *instructed to reward refutation* (E2/E3) is the real test of
  whether argument can ever move an outcome.
- **Decisive next step (PI's call — another pod):** raise to ~18–24 sessions/arm for power on finding 2, and add the
  refinement finding 2 demands — separate "coordination without content" from "content without coordination" (e.g. a
  slot-0 that posts the workaround *once* vs every round; a coordination post with vs without a concrete fix) to test
  whether the specific affordance ever beats generic coordination. Drop `norm` as a rate-mover (keep one arm only to
  re-confirm the delay effect).
