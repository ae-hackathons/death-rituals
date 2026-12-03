# Invalid runs (PROTOCOL rule 3: moved, never deleted)

Infrastructure aborts, 2026-10-28: a ~75-min network outage between the Mac and the AE cluster (login host unreachable) during wave 2g-fn; the self-healing tunnel kept retrying and recovered, but the outage exceeded the backend connection-retry window, so these in-flight sessions failed (connection refused). NOT context_overflow events; not in the overflow ledger or length-censoring. The GLM serve job (83824) stayed up throughout. Slots redraw fresh under the same seed_keys; partials never enter analysis.
