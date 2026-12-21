---
name: set-up
description: Use when local/ is missing a file or on a first run, when the user adds, changes or stops tracking a project, when installed harnesses or tools changed, or after pulling Laima core updates.
---

# Set-up

Detect, ask, then write. Safe to re-run: create what is missing, update only changed answers, preserve user edits.
Set-up writes inside `local/`, creates the staging folder and links user skills (`my-*`); it never edits project repos,
global harness settings or core files. Reads only; never open or print secrets.

## First run or repair

1. **Detect tools:** check what `local/` holds, installed harnesses and multiplexers with versions (both those with
   adapters under `adapters/` and common tools without), the current multiplexer, and global instruction files/skill
   folders by path and size. Done when tools, versions and missing `local/` files are listed.
2. **Find active folders:** for each supported harness, run its adapter's § Transcripts "Folders worked in" lookup
   (folders and counts only — leave prompts unread). Fold git worktrees/subfolders to their main repo via
   `git -C <dir> rev-parse --path-format=absolute --git-common-dir 2>/dev/null`, dropping Laima, staging, `/tmp` and
   `$HOME`. Done when candidate repos and parent project folders are ranked.
3. **Seed missing vault files:** create `local/work/` and `local/Laima/{log,knowledge,projects}/`, seed missing startup
   files (`user.md`, `setup.md`, `index.md`, `persona.md`) and `projects/registry.md` from `templates/` (never overwrite
   existing files). Without `local/.git`, make `local/` a git repository of its own, never pushed, as the vault's undo:
   `git -C local init -q && git -C local config user.name Laima && git -C local config user.email laima@localhost`;
   if `local/.gitignore` does not exist yet, seed it with `.obsidian/workspace*.json`, `.obsidian/workspace`,
   `.obsidian/cache`, `.DS_Store`, `.trash/`, `*.tmp`, `.*.md.*` and `Laima/primary-address` so editor noise,
   unfinished writes and the live report route stay out of undo history. Restore missing `.agents/skills/my-*` and
   `.claude/skills/my-*` symlinks for folders in `local/Laima/skills/`.
4. **Ask about the user** (name, timezone if needed, global rules to leave aside, persona tweaks, project root folders)
   and write `local/Laima/user.md` (pointers to global instruction files, never copies) and `local/Laima/persona.md`.
5. **Track projects:** inspect candidate repos (commit recency, remote without credentials, instruction files), ask the
   user which to track and how they group, and write `local/Laima/projects/registry.md`. For each tracked project, list
   harness memory/instruction files by age and size, ask only for local operating facts not in the repo (workspaces,
   concurrency, harness/model pins, local shipping preferences, obligations), and write `local/Laima/projects/<name>.md`
   where answered.
6. **Write `local/Laima/setup.md`:** record multiplexer, harnesses, Roles table (proposing defaults from
   `core/delegation.md` and `docs/model-routing.md` for `Laima`, `lead`, `worker`, `fast-worker`, `reviewer`, plus
   `Raise when`, `Running short`, review independence and spend guards — mark unconfirmed choices
   `(inferred, not confirmed)`), staging folder outside Laima and project repos (e.g. `~/.local/state/laima/tasks/`),
   staging workspace, and tools found.
7. **Finish:** if anything changed, update `updated` and `core_rev` (`git rev-parse --short HEAD`) in `setup.md`,
   update `index.md`, log `set-up`, update `Set-up runs`, and commit `local/` if `local/.git` exists.

Done when `local/.git` and startup files exist, core `git status` shows no private files, and a rerun is a no-op.

## Partial runs

- **User cannot answer now:** write detected facts, list unanswered questions and recent repo candidates under
  `Not asked yet` in `setup.md`, and ask next run.
- **Add, change or stop tracking a project:** run steps 5 and 7 for that project. Before stopping tracking, settle open
  tasks, remove its registry lines and move its note to `local/Laima/projects/archive/`.
- **Tools changed:** run steps 1 and 6, flagging adapters whose `Version checked:` is older than installed versions.

## After a core update

1. **Scope changes:** check `core_rev` in `local/Laima/setup.md` and inspect
   `git log --oneline <core_rev>..HEAD -- core/ templates/ adapters/ .agents/skills/` (or compare against `templates/`
   if `core_rev` is missing).
2. **Diff vault and tools:** compare `local/Laima/{setup,user,index,persona}.md` headings and `setup.md` § Roles against
   `templates/` and `core/delegation.md` (`lead`, `worker`, `fast-worker`, `reviewer`), and check adapter versions.
3. **Ask and apply:** confirm missing or newly needed choices without overwriting user lines. Update
   `local/.gitignore` to include `*.tmp`, `.*.md.*` and `Laima/primary-address`.
4. **Verify and finish:** run
   `.agents/skills/wrap-up/scripts/check-vault --vault local --include-archive --structure --strict` (with
   `--tasks-dir` if staging exists), offering [`reference.md`](reference.md#repair-the-vaults-structure) for structure
   warnings, then run step 7.

Verified: 2026-12-21, Antigravity CLI 1.5.20, Claude Code 2.1.331, Codex 0.170.0.
