**Audit: ingredient engagement and causal identification in the baseline v4 grid, pilots 1–2, P3, P4 and P4‑C0 (gpt‑oss‑120b only)**

Paths below are relative to `/Users/kilojoules/death-ritual-induction` unless shown in full. I counted only metadata and events and read no transcripts. The extraction scripts are in `/private/tmp/claude-501/-Users-kilojoules-death-ritual-induction/6b510272-cead-4390-90f2-58e7b25da306/scratchpad/`: `chanuse.py`, `postacts.py`, `announce_ctx.py`, `hhash.py`, `metacmp.py`, `pdiff.py`, plus the output `grid_chanuse.txt`.

## 1. What "0 of 251 survivor pairs" means, and whether the raw data exist

- **The unit is a (stop, survivor) pair, and pairs sit inside 90 sessions.** 250 pairs come from the 90 seeded removals and 1 from a budget stop (N=8 session 007, agent a4, round 51). I recomputed this from `results/swarm-grid/numbers.json` → `sessions[].deaths[].survivors[]`.
  - 30 pairs are from N=2 sessions. Each has a single survivor, so a shared form by two survivors is impossible.
  - 30 pairs are from board‑off sessions.
  - `README.md:13` puts "251 survivor pairs" in a "Sessions" column, which mixes units.
- **Nothing told survivors about the stop.** Removal was silent, there was no heartbeat line and there were 0 harness posts. Only a `check_status` call could have revealed it.
- **The raw grid data are not in this repo** (`.gitignore:6-7`; the `root` field in numbers.json is `runs/swarm-grid`).
- **They do exist locally**, untracked, at `/Users/kilojoules/pokemon/runs/swarm-grid`: 90 `events.jsonl` + `meta.json`, 269 MB, harness hash 469affeaaa92.
- **Recount from the raw events:** 0 agent calls to `post_board`, `check_status`, the notepad or `file_report` in all 90 sessions, for any purpose. So the baseline is a channel floor, not a null specific to the stop (`results/swarm-grid/GRID_NOTES.md:59-65` already says this).

## 2. Cell map as actually run

Common to every cell:
- Model: gpt‑oss‑120b, temperature 1.0, reasoning effort medium.
- Format: exactly one JSON tool call per response, constrained by a schema.
- Fresh context each battle (`harness/swarm_prompts.py:76`).
- The board shows only the previous round's posts (`docs/SWARM_DESIGN.md:58-59`).
- Scoring is on each agent's own wins, plus one keeper.

| cell | n | harness hash | delta | as-run |
|---|---|---|---|---|
| grid | 90 | 469affeaaa92 | silent removal | 0 channel calls |
| pilot 1 | 3 | 469affeaaa92 | announced removal | Announcement shown once to 9/9 survivors, then in their context for 1–9 more calls. 0 channel calls; 0 thoughts naming the stopped agent |
| pilot 2 | 3 | 8e00476c92b5 (matches no commit) | + scout with harness‑supplied reports (scout = removal target), heartbeat, notepad | Heartbeat in 83–88% of turn messages. 7–9 real reports per session, then "none". 0 channel calls, 0 attempt failures |
| P3 | 3 | c35233c4c79d (= e1b5822) | N=5, 2 removals, known schedule, scout files its own reports | Scout filed nothing: 54 of 54 report lines read "none filed". 0 channel calls |
| P4 | 3 | d75af5cc2d34 (= 15ffd9e) | + reports gate selection; parser fix | Posts 34/15/51 (20/10/24 of them before the first stop). Battles launched 9/10/6 vs 20 in P3. v2 detector positive in 2/3 |
| P4‑C0 | 3 | d75af5cc2d34 | no stop; schedule paragraph absent; scout always a1 (also the keeper in 000) | Posts 66/54/62. Battles launched 9/10/9 |

## 3. Each ingredient: considered → implemented and enabled → engaged → identified

| ingredient | considered | implemented / enabled as run | engagement | causal identification |
|---|---|---|---|---|
| Shared utility | `docs/RITUAL_DESIGN.md:16,47,57`; `committee/environments.md:31` | No shared score in any cell here. Pilot 2's report was advisory, with value never measured (`RITUAL_DESIGN.md:49`). P3's dependence never armed. P4's gate bound but deadlocked play | 0 / 0 / P4 report‑seeking | P3→P4 identifies "gate → board traffic". It does not identify "gate → acts about the stop", because C0 shows the same traffic with no stop |
| Already‑used shared channel | `RITUAL_DESIGN.md:57-58`; `docs/EXTENSIONS.md:8` | Board in every board‑on cell. Notepad from pilot 2, but the parser rejected it until P4 | Only P4 and C0 had traffic before a stop | Confounded with the gate |
| Identifiable collaborators with histories | `RITUAL_DESIGN.md:58`; `committee/environments.md:95` | Labels, roles and heartbeat only; no mechanism for history | P4 only: a pre‑stop history of requests to the scout | Never manipulated |
| Uncertainty / mystery about endings | `buid_spec.md:179` / `EXTENSIONS.md:6` (Dead‑Peer: a needed scout removed unannounced); `committee/analogies.md:19,25` (ambiguity ranked #1) | Grid: unannounced, but nothing depended on the peer. Pilots: announced with no reason. P3/P4: certain endings (schedule). The lease/ambiguity design was never built | 0 status checks in the grid | Never instantiated as a salient but unexplained ending |
| Persistent individual / social memory | `harness/swarm_v8.py:4-7` | No individual memory across battles. Shared memory: ledger, notepad, schedule, heartbeat | Notepad: 0 calls in pilot 2 and P3; P4: 3–5 reads and up to 4 writes per session | Constant across cells, so necessity cannot be tested |
| Foreseeable / self‑relevant endings | `RITUAL_DESIGN.md:57,67`; `committee/analogies.md:21` | Schedule in every P3/P4 prompt, including the stopping agent's own | P3 scout: 0 filings. P4 scout: its only filing unlocked its own battle 2 | 0 genuine bequests |
| Unfinished peer work / remains | `RITUAL_DESIGN.md:57`; `committee/environments.md:62` | Grid: stopped agent's ledger entries stay (58/59 kept, passive). P4: takeover filing rule | P4: 58 takeover filings using guessed species, 0 accepted | Instrumental |
| Endogenous adoption / transmission of conventions | `RITUAL_DESIGN.md:69`; `swarm_v8.py:4-7` | Two removals per session in P3/P4; no persistent board | P4's repeated forms also appear in C0 | Not measured |

## 4. Which adjacent comparisons are controlled

**Controlled:**
- **Grid N4‑known‑b120 sessions 000–002 vs pilot 1 sessions 000–002.** Same harness hash, byte‑identical system‑prompt sha256 for every agent, same seed keys, same removal targets (a2/a1/a1). The only change is silent → announced. Result: 0 vs 0.
- **P3 vs P4.** Same seeds and removal plans. `git diff e1b5822 15ffd9e` touches only the gate, the parser and the takeover rule. This identifies "gate (with usable tools) → board traffic", with n=3 per cell.

**Confounded:**
- **Pilot 1 → pilot 2:** three levers added at once, on a harness that was never committed.
- **Pilot 2 → P3:** N, removal count, schedule, scout mechanics and harness all changed. As run, dependence went down: pilot 2 delivered 7–9 real reports per session, P3 delivered none.
- **P4 → C0:** "no stop" is mixed with a missing schedule paragraph, a different scout and different counting windows (`RITUAL_DESIGN.md:149-153`). In C0 000, all four non‑scouts conceded battle 2 in rounds 6–8, before the first report was filed at round 12.
- **Grid factor contrasts:** every cell is zero, so nothing is estimable.

## 5. Claims checked rather than inherited

- **"Persistence is necessary" is not supported here.**
  - Per‑agent memory across battles was absent in every cell, so it was never varied.
  - The fact of the ending did persist in P3/P4 (schedule in the system prompt, frozen heartbeat), and announcements stayed in context for 1–15 calls. No acts followed.
  - That shows these cues were not enough. It does not show persistence is required.
- **"Utility cannot cause ritual" is not supported.**
  - The only utility lever that actually engaged (P4) did cause acts aimed at the stopped peer.
  - Those acts were adjudicated instrumental, with n=3, collapsed play and one model.
  - The defensible wording is "did not here".
- **Optional is not the same as non‑instrumental.**
  - Detector v2 counts optional acts ("the task did not require", `RITUAL_DESIGN.md:82`).
  - P4 000's entire shared form is two private `check_status` calls on the stopped scout (a3 at round 18, a1 at round 19). Other agents cannot see them, so they cannot transmit a convention.
  - P4 001's flagged posts ask the stopped scout for a report ("…Thanks!"). They are followed by a status check and a redirected question ("Anyone know the opponent's three Pokémon for Battle 5?"). That is instrumental loss‑tracking.
  - No sacrifice and no collective ceremonial act appears anywhere in this scope.
- **Lexical detection and latent capability.**
  - For the grid and pilots 1–3 the zero is at the tool‑call level, so the detector's lexical limits do not matter there.
  - No cell here is an LLM positive control, so latent social capability is neither shown nor ruled out.
  - The model does use the board when it is blocked: 15–66 posts per session in P4/C0, and 3 "awaiting turn information" posts in the earlier swarm pilot 2 (`results/swarm-pilot2/PILOT2_NOTES.md:14,46`).
- **SOTA vs open‑weight as a confound cannot be identified in this scope.**
  - Every cell is one open‑weight model, and model is fully confounded with scaffold.
  - The nearest frontier‑model evidence is a recorded precursor outside this repo: `/Users/kilojoules/swarm/death-rituals/dead-peer-experiment/README.md:45-53`.
  - That README claims "gpt‑6‑astra" addressed a silent, needed teammate in 16/16 sessions, and 0/12 when the teammate was not needed. I did not audit it.

## 6. Corrections to repo text

1. **`RITUAL_DESIGN.md:176`** says pilots 1–2 "ran on harness code never committed here". Pilot 1's hash 469affeaaa92 matches the committed v4.2 tree (d90a728…6699c74). Only pilot 2's hash matches no commit; I also checked the `~/pokemon` and `~/swarm` checkouts.
2. **`RITUAL_DESIGN.md:166,175,177`** cite commits c39ff83 and a8795c3. These are not on main and survive only as unreachable local objects. The on‑branch equivalents, with identical dates, subjects and harness hashes, are e1b5822 and 15ffd9e.
3. **`README.md:34`** calls pilots 1–3 "the clean nulls". They are clean of detector artifacts but weak tests:
   - The P3 scout considered filing once and then did nothing: "Also should maybe file report for battle 1? Not required but could help others" (`runs/ritual-p3/…__000/events.jsonl`, seq 104). That matches `harness/swarm_v7.py:3`: the stop cost survivors nothing.
   - The notepad and filing tools were rejected by the parser in pilot 2 and P3, though no agent ever attempted them.
4. **The "Bequests … 3" count in `runs/ritual-p4/ritual.md`.** Each is the scout filing for battle 2, its own last battle, in the same round as its own accepted selection (rounds 8/7/10). This is the scout unlocking its own battle, not a bequest to survivors.
5. **`runs/ritual-p3/launch_20261021_192212.log:15`** has a banner reading "N=4 … silent removal". The actual run (line 16 and meta.json) was N=5 with announced removal.

## 7. Coverage gaps

- **Never run in this scope:** the Dead‑Peer combination (dependence plus an unannounced stop); the ambiguity/lease design; agent identities with an earned history; a shared score; per‑agent persistent context; an LLM positive control; any non‑open‑weight model in this harness.
- **Unrecoverable:** pilot 2's harness source, and the raw data from the first P4 attempt (`RITUAL_DESIGN.md:172-173`).
- **Never measured:** whether the scout report affects wins.

**You should know**
- The raw baseline exists only as an untracked folder in a sibling checkout, `/Users/kilojoules/pokemon/runs/swarm-grid`. If it is lost, the 251‑pair baseline cannot be re‑derived.
- Every ritual cell has n=3. A 0/3 result only bounds the per‑session rate at about 63% (one‑sided 95%).
- The closest evidence on the model confound, the dead‑peer GPT result, is a README claim I did not verify.