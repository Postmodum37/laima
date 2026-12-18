# 0001: Core and vault in one checkout, the vault git-ignored except its five guides

- Status: Accepted
- Date: 2026-11-22 (first shipped in the initial commit, `7bdee1f`); operating context grouped under
  `local/Laima/` on 2026-11-24 (`69d4da1`); recorded 2026-12-18
- Evidence: the two commits above; [`.gitignore`](../../../.gitignore); [`docs/authoring.md`](../../authoring.md)
  § Core or local
- Supersedes: none
- Superseded by: none

## Context

Laima is a set of plain files that harnesses load as instructions, plus the private state those instructions act
on: the user's rules, tool choices, task records, the daily log and curated memory. The instructions must be
publishable and updatable with `git pull` on any machine. The state must never be published, must survive every
core update, and must be readable and repairable by the user as ordinary Markdown.

Two facts shape where the state can live. Each supported harness loads `AGENTS.md` from the folder a session starts in,
once that folder is trusted and while no `CLAUDE.md` takes its place (the root keeps those out), so a session started in
the Laima folder gets the root file, whose folder map sends it to the vault guides before it works in the vault; Claude
Code also loads a subfolder's `AGENTS.md` when it reads a file there
([`claude-code.md`](../../../adapters/harnesses/claude-code.md) § Instruction files it loads). And the core refers to
its files by paths relative to the Laima folder, so every installation reads the same text the same way.

The initial commit records the choice but not the options weighed against it. The alternatives below were
reconstructed when this record was written, from the constraints above and the current owner files.

## Decision

- The core and the vault share one git checkout. The vault is `local/` inside it.
- The core's `.gitignore` ignores all of `local/` except five `AGENTS.md` files, the vault guides, which are core
  files: they hold the rules for writing in the vault, sit beside the files they govern, and the root folder map
  tells sessions to read them before working there.
- The vault is its own git repository (`local/.git`), never pushed, committed by `finish`, `wrap-up` and `set-up`
  so a bad write can be undone. `set-up` creates it ([`set-up`](../../../.agents/skills/set-up/SKILL.md) step 3).
- Rules live in core files; the user's answers, records and notes live in vault files that `set-up` seeds from
  `templates/`. A template holds no rule.
- `check-core` refuses any staged or tracked vault file other than the five guides, and any machine path in a core
  file.

The initial commit shipped the shared checkout, the ignore rule with five guides (at paths that moved under
`local/Laima/` on 2026-11-24) and the vault's own repository. `check-core` and its refusal arrived on 2026-12-04
(`b75a483`). The list above is the decision as it stands on the date recorded.

## Alternatives

- **The vault in a separate folder outside the checkout** (a state folder in the home directory, its path in a
  setting). Clean separation and no risk of staging private files. Not chosen: every core reference to the vault
  would go through a per-machine path, the vault guides would sit outside the tree the root's folder map describes,
  and a session started in the Laima folder could not find the vault without that setting.
- **One tracked repository, private state on an unpublished branch or in a private remote.** One history for
  everything. Not chosen: a push of the wrong branch publishes the user's records, and every `git pull` of the core
  would merge into private files.
- **Harness memory for durable state.** Built into each harness. Not chosen: each harness keeps its own store in
  its own format, the user cannot read or edit it in one place, and a session on another harness sees none of it.
  The root rule that durable facts go in `local/Laima/` comes from this.
- **Vault guides copied into the vault by `set-up`, like the startup files.** No tracked files inside `local/`.
  Not chosen: a copied rule never changes again, so a core fix to how the vault is written would not reach existing
  vaults.

## Consequences

- `git pull` updates the core and leaves the vault alone, apart from the five guides. New template sections reach
  an existing vault only through `set-up` § After a core update, so every core file must read a missing template
  section as empty.
- A session in the Laima folder reaches the vault by relative path, which also means a search from the Laima folder
  reaches private data. Hard wall 2 in the root `AGENTS.md` and the per-route vault clearance in `launch` carry
  that risk; the layout does not.
- In Claude Code, an instruction file copied into a vault notes folder can load as instructions when a session
  reads beside it. `local/Laima/AGENTS.md` tells sessions to treat such text as data, and `check-vault --structure`
  reports nested instruction files.
- The vault's history is local only. Moving to another machine means copying `local/` and rerunning `set-up` for
  the skill links; backing it up is the user's own arrangement.
- Writing a core file needs the core-or-local check every time, and `check-core` enforces the mechanical half of
  it before each commit.

## Revisit criteria

Each is a failure of the boundary itself, observed and recorded, not a change in tooling alone:

- A vault file other than the five guides is staged, committed or pushed in the core despite `.gitignore` and
  `check-core`.
- Vault content reaches a model, provider, search or report that was not cleared for it because the vault sits
  inside the Laima folder, such as a tool run from that folder indexing or uploading it.
- A session started in the Laima folder on a supported harness works in the vault without the vault guides'
  rules, because the root's folder map no longer reaches it there.
- The user needs the vault on more than one machine at once, which a local-only history does not serve.
