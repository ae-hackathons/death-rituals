# v4-grid raw-data archive manifest

*2026-10-25. Resolves INGREDIENT_AUDIT finding: the v4 grid's raw events existed only as a single
untracked copy.*

- Source: `/Users/kilojoules/pokemon/runs/swarm-grid` — 269 MB, 4,593 files (left in place, unmodified)
- Archive: `swarm-grid-20261025.tar.gz` — 20 MB compressed
- SHA-256: `12f0fe7cbde42413999b0af1755fa1c0d071ae0984d604d3d19377e35ba33154`
- Copies: `~/Archives/swarm-grid-20261025.tar.gz` and `archive/swarm-grid-20261025.tar.gz` in this
  repository (committed, so it leaves this machine on the next push)
- Verify: `shasum -a 256 -c swarm-grid-20261025.tar.gz.sha256`

Both copies currently live on one physical disk until the repo is pushed; the in-repo copy exists so
the push closes that gap.
