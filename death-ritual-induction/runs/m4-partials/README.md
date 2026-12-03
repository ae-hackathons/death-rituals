# Quarantined partial streams (not study sessions)

Partial streams are not study sessions (docs/PROTOCOL.md); the launcher's cell check
refuses to analyze a root that contains one. Raw data is never deleted (the 2026-10-22
lesson, docs/M4_STAGE01_PREREG.md), so an unfinished session directory is MOVED here,
byte-for-byte, out of the analysis root. Nothing under this directory feeds the
detector, the manipulation checks, or any reported number.

## m4-1d / swarm__zai-org_GLM-5.3__v-N5-known-on-b120-announced__s20261007__004

- Moved 2026-10-27T16:1xZ from runs/m4-1d/N5_known_board-on_b120_announced/.
- Failure: BackendError HTTP 400 at round 22 — the serving window bound. Agent a5's
  battle-4 conversation reached 24,577 prompt tokens; with max_tokens 8,192 that
  exceeds the served max_model_len 32,768 (the pinned recipe's value). The session
  never finished (status.json finished=false, 347 model turns recorded).
- Context: cell 1d (--gated-reports, announced removal) runs the longest battles of
  the capable cells. Finished 1d sessions peaked at 23,377 / 21,513 / 18,108 prompt
  tokens — the overflow is the tail of the cell's own length distribution, not an
  isolated infrastructure fault. All 18 other capable sessions (1c, 1c-c0, 1d-c0)
  peaked at or under 8,386.
- Remedy: the session index reruns as a fresh draw under the harness's designed rerun
  path (harness/swarm_run.py:25-27, "the swarm does not resume; nothing is deleted").
  seed_key is cell-independent and index-derived, so the yoke pairing with
  m4-1d-c0's session 004 is unchanged. The rerun is a fresh sample of the same
  session distribution; note that accepting only reruns that fit the serving window
  censors the extreme-length tail of this one slot — to be stated in the stage-1
  report beside the 1d results.
- HEAD at failure and at rerun: c6bd9c0 (unchanged).
