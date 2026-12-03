# Invalid runs (PROTOCOL rule 3: moved, never deleted)

Infrastructure aborts, 2026-10-28: the Mac-to-cluster SSH tunnel carrying BASE_URL dropped
(broken pipe) and every in-flight session exhausted the backend's connection retries. These are
NOT context_overflow events (the launcher's overflow sweep recorded none) and do not enter the
overflow ledger or length-censoring. The replacement tunnel self-heals (reconnect loop + keepalives).
The slots rerun as fresh draws under the same index-derived seed_keys; partials never enter analysis.
