---
name: set-up
description: Use when local/ is missing a file or on a first run, when the user adds, changes or stops tracking a project, when installed harnesses or tools changed, or after pulling Laima core updates.
---

# Set-up

Detect, ask, then write. Safe to re-run: create what is missing, update only changed answers, preserve user edits.
Set-up writes inside `local/`, creates the staging folder and links user skills (`my-*`); it never edits project repos
or core files, and changes a harness only as § Harness setup files allows. Reads only; never open or print secrets.

## First run or repair

1. **Detect tools:** check what `local/` holds, installed harnesses and multiplexers with versions (check
   `adapters/harnesses/` and `adapters/multiplexers/` rather than guessing — e.g. `agy`, `omp`, `freehand`,
   `hc`/`herdr-app` for Herdr, and `rex version` instead of `rex --version` — plus common tools without adapters), the
   current multiplexer, and global instruction files/skill folders by path and size. Done when tools, versions and
   missing `local/` files are listed.
2. **Find active folders:** for each supported harness, run its adapter's § Transcripts "Folders worked in" lookup
   (folders and counts only — leave prompts unread). Fold git worktrees/subfolders to their main repo via
   `git -C <dir> rev-parse --path-format=absolute --git-common-dir 2>/dev/null`, dropping Laima, staging, `/tmp` and
   `$HOME`. Done when candidate repos and parent project folders are ranked.
3. **Seed missing vault files:** create `local/work/` and `local/Laima/{log,knowledge,projects}/`, seed missing startup
   files (`user.md`, `setup.md`, `index.md`, `persona.md`) and `projects/registry.md` from `templates/` (never overwrite
   existing files). Without `local/.git`, make `local/` a git repository of its own, never pushed, as the vault's undo:
   `git -C local init -q && git -C local config user.name Laima && git -C local config user.email laima@localhost`;
   if `local/.gitignore` does not exist yet, seed it with `.obsidian/workspace*.json`, `.obsidian/workspace`,
   `.obsidian/cache`, `.DS_Store`, `.trash/`, `*.tmp` and `.*.md.*` so editor noise and unfinished writes stay out
   of undo history. Restore missing `.agents/skills/my-*` and `.claude/skills/my-*` symlinks for folders in
   `local/Laima/skills/`.
4. **Ask about the user** (name, timezone if needed, global rules to leave aside, persona tweaks, project root folders)
   and write `local/Laima/user.md` (pointers to global instruction files, never copies) and `local/Laima/persona.md`.
5. **Track projects:** inspect candidate repos (commit recency, remote without credentials, instruction files), ask the
   user which to track and how they group, and write `local/Laima/projects/registry.md`. For each tracked project, list
   harness memory/instruction files by age and size, ask only for local operating facts not in the repo (workspaces,
   concurrency, harness/model pins, local shipping preferences, obligations), and write `local/Laima/projects/<name>.md`
   where answered.
6. **Write `local/Laima/setup.md`:** record multiplexer, harnesses, Roles table (proposing defaults from
   `core/delegation.md` and `docs/model-routing.md` for `Laima`, `lead`, `worker`, `fast-worker`, `reviewer`, plus
   `Raise when`, `Running short`, review independence, spend guards and any data limit the user names, in their words —
   mark unconfirmed choices `(inferred, not confirmed)`), staging folder outside Laima and project repos (e.g.
   `~/.local/state/laima/tasks/`), staging workspace, and tools found. Then follow § Harness setup files for each
   harness the user keeps.
7. **Finish:** if anything changed, update `updated` and `core_rev` (`git rev-parse --short HEAD`) in `setup.md`,
   update `index.md`, log `set-up`, update `Set-up runs`, and commit the vault with
   `.agents/skills/wrap-up/scripts/task commit set-up`.

Done when `local/.git` and startup files exist, core `git status` shows no private files, and a rerun is a no-op.

## Partial runs

- **User cannot answer now:** write detected facts, list unanswered questions and recent repo candidates under
  `Not asked yet` in `setup.md`, and ask next run.
- **Add, change or stop tracking a project:** run steps 5 and 7 for that project. Before stopping tracking, settle open
  tasks, remove its registry lines and move its note to `local/Laima/projects/archive/`.
- **Tools changed:** run steps 1 and 6 for the tools that changed, flagging adapters and their setup files whose
  `Version checked:` is older than the installed version.

## Harness setup files

`adapters/harnesses/<tool>/setup.md` holds a harness's install and update steps, sign-in and suggested settings. Read it
here only, never at launch:

1. Compare the installed version with the newest release (the adapter's `Release notes:`), and run the file's sign-in
   check and the check for each suggested setting. A missing file or key means the default. Read settings by key and
   leave credential files closed.
2. Show the user one list per harness: what differs, the suggested value, why, and the command that changes it. Leave out
   what already matches. Say that these settings are global and change their own sessions too. A value they set
   themselves may be deliberate: ask before calling it wrong.
3. Install, update or change a setting only on the user's yes to that item. Sign-ins, sign-outs and warnings meant for
   the user they do themselves. Record a declined suggestion in `setup.md` § Harnesses so the next run does not raise it
   again.

Done when each checked harness has its list, or "nothing differs", and nothing changed without a yes.

## After a core update

1. **Scope changes:** check `core_rev` in `local/Laima/setup.md` and inspect
   `git log --oneline <core_rev>..HEAD -- core/ templates/ adapters/ .agents/skills/` (or compare against `templates/`
   if `core_rev` is missing).
2. **Diff vault and tools:** compare `local/Laima/{setup,user,index,persona}.md` headings and `setup.md` § Roles against
   `templates/` and `core/delegation.md` (`lead`, `worker`, `fast-worker`, `reviewer`), and check adapter versions.
3. **Ask and apply:** confirm missing or newly needed choices without overwriting user lines. Update
   `local/.gitignore` to include `*.tmp` and `.*.md.*`.
4. **Verify and finish:** run
   `.agents/skills/wrap-up/scripts/check-vault --vault local --include-archive` (with `--tasks-dir` if staging
   exists), then run step 7.
