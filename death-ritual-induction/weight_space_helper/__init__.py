"""A shared helper model whose weights the agents of a session may edit.

    ledger   the ordered, attributed record of one session's edits (torch-free)
    engine   one frozen base model, per-session overlays, the edit operations (teach / steer / scale) and probes
    probes   the fixed prompt sets behind the locality term and the health readings

See README.md.
"""
