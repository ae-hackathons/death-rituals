# F2 pilot — z.ai quota / rate-limit record (prereg §7; owned deviation (6))

Plan tier and window limits: not supplied by the PI before launch (see §7). Observed behaviour instead (figures
corrected 2026-11-08 ~06:00Z after the z.ai-workflow committee's recount of events.jsonl; the first version of this
file quoted a 5-minute window):

- 05:02–05:48Z, launcher smoke + wave-1 relay-stop block, **6 sessions in flight**: 1,198 completed calls in 42 min
  (≈28.5/min over the block; 23–70/min minute to minute, ~44/min mean over the first 20 min while prompts were short);
  **0 refusals**; 2 transport retries in the block (one 500 upstream read timeout, one 502 stream read timeout). Every
  session finished (30–42 min, 190–208 calls, 1.8–2.2M prompt tokens each). The phase was demand-limited.
- 05:48Z onward, relaunch with `M4_F2_CONCURRENT=12 M4_F2_PARALLEL_CELLS=1`: **18 F2 sessions + 1 F3 smoke in flight**.
  z.ai answers HTTP **429 code 1302 "Rate limit reached for requests" with no Retry-After header**; the local
  model-router then puts its single credential into a short cooldown and bounces every other session's call locally
  as HTTP 429 `model_cooldown` with a small Retry-After (≈ 2–3 s) — in the first 7 minutes 227 upstream 1302s vs 360
  router cooldown refusals (61% of refusals never reached z.ai), 1 × 500, 1 × 502. The harness backs off (3 s base,
  cap 60 s, budget 1,200 s per call) and counts `transport_retries`. **Completed calls/min 39, 64, 77, 87, 84, 96, 73
  (steady ≈ 80–95/min, ≈ 1 refusal per completed call)**; per-session pace ≈ 60% of the 6-in-flight pace; latency p50
  4.7 s, p90 17.5 s, p99 66 s, max 322 s; 87% of calls needed no retry; longest chain 13 refusals; **no call failed**
  (a failure needs ≈ 20 consecutive refusals within 20 min).
- Reading (committee, medium confidence): the account ceiling behaves like a **concurrent-request cap of ≈ 8–10**
  (Little's law: ≈ 8 in flight × ≈ 6 s per call ≈ 80/min), not an RPM/TPM quota; 18 sessions in flight therefore gives
  the ceiling's throughput at the price of ≈ 1 refusal per call. A client-side global in-flight limiter (after the
  pilot) or a router cooldown change would remove the refusals without losing throughput. No 1308/1310 (window quota)
  code has been seen. Run date is a Sunday UTC (off-peak per third-party reports of a weekday 06:00–10:00Z peak
  multiplier; unverified for this account).

The usage-meter reading after wave 1 and the transport_retries totals per arm are appended below when wave 1 completes.

## Usage-meter reading 1 (PI screenshot, z.ai console, refreshed 2026-11-07 21:51:18 local ≈ 05:51Z)

- **Plan tier limits (GLM Coding Plan, Personal):** 5-hour window **28K credits**; weekly window **140K credits**
  (weekly reset 2026-11-11 06:13 local; 5-hour reset 18:01 local).
- **Used at 05:51Z:** 5-hour 7% = 2.13K / 28K; weekly 15% = 21.62K / 140K (the weekly figure includes everything before
  the pilot: the F2 smoke, the plants-v2 generation and earlier probes).
- Pilot spend to that moment ≈ 1,540 calls (1,198 relay-stop + the launcher smoke 201 + the first minutes of the 18
  relaunched sessions + the F3 smoke) → roughly **1.4 credits per call** (≈ 1 credit per 7k prompt tokens; the unit is
  not documented — refine with reading 2). Projection: the whole 36-session pilot (≈ 7,200 calls) ≈ 10K credits ≈ 36%
  of one 5-hour window and ≈ 7% of the week.
- **Reading:** the credit windows are not the binding limit at any concurrency we can reach; the binding limit is the
  per-account concurrent-request cap (1302 refusals) and wall-clock. At the measured ceiling (≈ 90 completed calls/min)
  a 5-hour window would admit ≈ 27k calls ≈ 3.7 pilots, and the week ≈ 14 pilots. Quota therefore permits running the
  F2 waves, the F3 smoke and an F3 pilot back-to-back; the schedule is set by the concurrency cap, not by credits.

## Wave 1 complete (2026-11-08 ~07:05Z): transport record per arm (committee check: load is confounded with arm for the relay-stop block)

Per-session covariate table: `transport_covariates_wave1.json` (start/end, in-flight at start, refusals per 100 calls, share of calls
with a retry, completion tokens per call, reasoning-empty share, overlap with the F3 smoke). Summary at the snapshot:
relay-stop slots 0–5 ran alone at 6 in flight with 0 refusals; indep-stop / relay-c0 / indep-c0 slots 0–5 ran together at 18 (+1 F3 smoke)
with ≈ 0.4–1.0 refusals per completion (≈ 60% router cooldowns). All 24 wave-1 sessions finished; 0 failed; 0 parse failures;
0 mojibake turns (the wave-1 gate passed). Wave 2 (stop roots slots 6–11, 12 in flight) started ≈ 07:05Z.
Usage-meter reading 2: PI to read the console after wave 1 (requested).

## F2 pilot complete (2026-11-08 07:52:05Z): 36/36 sessions finished, 0 failed, 0 moved aside; every check_cell passed
(relay-stop 12/12, indep-stop 12/12, relay-c0 6/6, indep-c0 6/6); wave 2 (stop roots slots 6–11) ran at 12 in flight
from ≈ 07:05Z. Wall clock 05:02 → 07:52 = 2 h 50 min (the prereg's 6-in-flight projection was ≈ 5 h). Final per-arm
transport covariates: `transport_covariates_final.json` (relay-stop median 19 refusals / 100 calls — its first block ran
alone at 6; indep-stop 80; the C0s ≈ 100; completion tokens per call 477–531; reasoning-empty 9–13%; the F3 smokes
shared the endpoint from ≈ 05:46Z and ≈ 07:35Z). Usage-meter reading 2: PI to read the console (requested).

## Own serving, measured (super-lab pod rx0i1dmflc2nx9, 8xH200 SXM, vLLM 0.31.0 pinned recipe, 2026-11-08 07:54–08:22Z)
24 sessions in flight (F2 N=3 C0 x12 from the main tree; F3 N=4 pairs stop x6 + c0 x6 from the F3 worktree): peak 174
completed calls/min, ~95/min steady, ~120/min averaged over the 28.5-min batch (3,390 calls, 31.5M prompt tokens); zero
refusals. Per session (median): F2 N=3 122 calls / 1.0M prompt tokens / 20 min; F3 N=4 stop 148 calls / 1.4M / 25 min;
F3 N=4 C0 170 calls / 1.8M / 28 min; for reference the z.ai F2 N=5 pilot ran 196–230 calls / 1.9–2.4M / 41–66 min per
session. Pod cost: ~64 min to serve (download + load + DeepGEMM warm-up) + 28.5 min of batches = ~1h36m ≈ $68, plus $9.55
of false starts; ≈ $0.85 of batch time per N=3/N=4 session once serving. Projection for a 36-session N=5 pilot
(~7,600 calls): ~50–60 min of batch time ≈ $40 + ~$45 of start-up. The pod was terminated 08:24Z.
