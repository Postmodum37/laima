# 0001: Core and vault share one checkout

Laima's tracked core and private user vault (`local/`) live in the same git checkout. `.gitignore` ignores all of
`local/` except its tracked `AGENTS.md` vault guides, and `local/` holds its own local-only git repository (`local/.git`)
for undo. This lets any harness started in the Laima folder load `AGENTS.md` and reach the vault by relative paths while
`git pull` updates core rules and vault guides without touching private user state.

## Considered Options

- **Vault outside the checkout (`~/.laima` or config path):** clean git separation, but every core file would need a
  per-machine path indirection and sessions started in the clone could not discover the vault or its guides directly.
- **Private branch or private remote in one repo:** one git history, but pushing the wrong branch leaks private records
  and every core `git pull` merges across private files.
- **Harness-native memory:** zero setup, but state fragments across Claude/Codex/OMP/agy in opaque formats the user
  cannot read or move between harnesses.
- **Copy vault guides once during `set-up`:** no tracked files inside `local/`, but core fixes to vault rules would
  never reach existing vaults.

## Consequences

- `check-core` must guard the boundary mechanically (refusing staged/tracked `local/` paths outside the whitelisted
  guides and machine paths in core files).
- Tools and searches run from the Laima folder can reach `local/`, so every provider the user sets up may see the
  vault, except where the user sets a limit (`AGENTS.md` § Authority).
- Moving machines requires copying `local/` and re-running `set-up` for skill symlinks; backup is the user's own.
