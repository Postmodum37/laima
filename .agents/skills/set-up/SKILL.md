---
name: set-up
description: Use when local/ is missing a file or on a first run, when the user adds, changes or stops tracking a project, when installed harnesses or tools changed, or after pulling Laima core updates.
---

# Set-up

Detect, then ask, then write. Safe to re-run: create what is missing, change a line only when its answer
changed, and leave every line the user edited. Reads only; no secret is opened or printed.

Set-up writes inside `local/`, creates the workspaces folder and makes the links to the user's own skills;
nothing else. A project's files, the harnesses' global settings and the core are outside its reach.

## First run, or a repair

1. **Detect what exists:** which files `local/` already holds, the "Set-up runs" section of `local/Laima/setup.md`,
   and the installed harnesses and multiplexers with their versions (`--version`, or the command the tool's adapter
   gives where it refuses that, as Rex does). Look for each tool that has an adapter in `adapters/harnesses/` or
   `adapters/multiplexers/`, and for these known ones without: the harnesses Gemini CLI (`gemini`), OpenCode
   (`opencode`), Cursor Agent (`cursor-agent`), Amp (`amp`) and Aider (`aider`); the multiplexers tmux, Zellij
   (`zellij`) and WezTerm (`wezterm`). Look by `command -v` and, on macOS, `/Applications`: an app's command can be
   missing from PATH outside its own terminals, as cmux's and Rex's are (the multiplexer adapter's opening says where).
   Note the global instruction files and the skill folders of each harness by path and size. Done when you can list
   each tool found as supported (it has an adapter) or found without an adapter, the multiplexer this session runs in
   (the variable each multiplexer adapter's opening names), the global instruction files, and which `local/` files are
   missing.
2. **Find where the user works:** for each harness found with an adapter, run the lookup under its
   § Transcripts, "Folders worked in". It reads only folders and times; the prompts in those files stay unread.
   Drop folders that no longer exist, and fold each other one into its repository: run
   `git -C <folder> rev-parse --path-format=absolute --git-common-dir 2>/dev/null`; when the output ends in
   `/.git`, its parent is the main checkout, which takes in a worktree or a subfolder; otherwise keep the folder
   as it is (it is no repository, or a bare one or a submodule). Add up the counts per harness. Drop the Laima
   folder, the staging folders, temporary folders (`/tmp`, `/private/tmp`, `/private/var/folders`) and the home
   folder. Removed worktrees cannot be folded and drop out with missing folders. A folder that holds other candidates
   is where projects live: it answers step 4's last question, not step 7's.
   Done when you have the candidates, each with its count in each harness, and the folders that hold them.
3. **Create what is missing:** `local/work/` and `local/Laima/{log,knowledge,projects}/`. Seed
   `local/Laima/{user,setup,index,persona}.md` from the matching files in `templates/` and
   `local/Laima/projects/registry.md` from `templates/registry.md`. An existing file is left alone.
   Without `local/.git`, make `local/` a git repository of its own, never pushed, as the vault's undo:
   `git -C local init -q && git -C local config user.name Laima && git -C local config user.email laima@localhost`;
   if `local/.gitignore` does not exist yet, seed it with `.obsidian/workspace*.json`, `.obsidian/workspace`,
   `.obsidian/cache`, `.DS_Store`, `.trash/`, `*.tmp`, `.*.md.*` and `Laima/primary-address` so editor noise,
   unfinished writes and the live report route stay out of undo history (do not ignore
   `.obsidian/plugins/`, and leave any existing `local/.gitignore` untouched). The core's `git status`, `git pull`
   and tracked `local/` `AGENTS.md` files work as before. For each folder in `local/Laima/skills/` that lacks its two
   links, as on a machine `local/` was copied to, make them as shown in `docs/authoring.md` § Core or local. The first
   hop is from `.agents/skills/my-<name>` to `../../local/Laima/skills/my-<name>`.
4. **Ask about the user:** what to call them; their timezone when the clock does not settle it; anything in
   their global rules Laima should leave aside; any change to the persona; which folders hold their
   projects, offering the ones step 2 found.
5. **Write `local/Laima/user.md`:** their answers in their words, and pointers to the global instruction files. Copy
   nothing from those files: the harness loads them, and a copy goes stale. Persona changes go in
   `local/Laima/persona.md`.
6. **Detect repositories** under those folders, and take step 2's candidates with them: for each, its counts
   from step 2, its last commit date, remote (with any credentials stripped from the URL), and whether it has
   an instruction file. Each harness counts in its own unit (the adapter says which), so take a candidate's
   count as its share of that harness's total and order the candidates by their largest share in any harness.
   Folders no harness saw follow by last commit date (also the tie-breaker, weaker since pulls move it). A folder that
   is not a repository is tracked when the user names it or picks it from step 2's candidates.
7. **Ask which to track:** in a multi-choice dialog where the harness has one, the top four as its options,
   the most active first and marked recommended, with the rest named in the question and the free-form answer
   left open. Ask in sentences how the chosen ones group into projects. A dormant repository gets nothing.
8. **Write `local/Laima/projects/registry.md`** (format: `local/Laima/projects/AGENTS.md`).
9. **Detect existing memory** for each tracked project: the harnesses' own memory folders and instruction files
   for that folder (each harness adapter § Instruction files it loads says where they are, where that is known).
   List each with its age and size; open none of it in bulk.
10. **Ask, per project, only what the code cannot tell:** where issues come from, what done means and who
    reviews, where and how a task makes a change and how it ships when the project's own instructions and the
    user's global ones do not say, how many tasks may at once, which harness its work needs, what it grants or
    restricts, standing obligations. The user may skip any.
11. **Write a project note** where there were answers, with pointers to the existing memory.
12. **Write `local/Laima/setup.md`:** the multiplexer and harnesses found; the Roles section, offered as one
    proposal built from the user's existing choices and, where there are none, from each role file's § Suited to
    matched to the harnesses and models installed (read `docs/model-routing.md` when choosing models, efforts,
    escalation criteria or fallbacks across available providers; `local/Laima/setup.md` still owns availability,
    spend and assignments): a usual cell per role holding every installed route that suits it and the user allows
    (one route, or a pool `launch` chooses from per task), any step rows and raised cells, what to do
    when the selected pool is running short, `Raise when`, `Running short`, review independence and any costly-route
    guard. Confirm only the material gaps: where work goes, when to raise, shortage, which routes need the user's
    word, which steps get a review before approval and which must be independent. With one provider an independent
    review is a fresh session there; with several, the user may choose another provider to review an author's work.
    Write each value the user did not confirm as `(inferred, not confirmed)`; an inferred costly route grants no
    consent. Project questions stay with step 10. Then the staging folders' location (create the folder) and whether a
    multiplexer workspace is registered over it (its selector, or `none`); tools a brief can rely on. Suggest a
    staging path outside the Laima folder and any project repo (e.g. `~/.local/state/laima/tasks/`): `project: none`
    sessions start there (or in a workspace registered over it), so under Laima they would load its `AGENTS.md`,
    while inside a repo risks `git clean` and does not fit multi-repo or no-project tasks. Task folders themselves
    live in `local/work/`.
    A multiplexer or harness without an adapter is listed as found and unusable until one is written (`authoring`). When
    more than one multiplexer found has an adapter, recommend the one this session runs in. When cmux and agy are both
    found, ask the user once whether cmux may keep the hooks its `agy` wrapper adds to their agy configuration (cmux
    adapter § Gotchas), and write the answer under § Multiplexer. cmux by default takes commands only from its own
    terminals, so there you have to run in one (`adapters/multiplexers/cmux.md`). Laima has no role file: recommend a
    capable model for her own row. When the user chooses a small one, tell them that in a fixture a small model
    opened no task record and did the work itself.
13. **Finish**, when this run changed anything: update `updated` in `local/Laima/setup.md` (and `core_rev` from
    `git rev-parse --short HEAD` on first run, repair or § After a core update); update affected `local/Laima/index.md`
    lines; log `- HH:MM [[laima]] set-up — <what was detected, asked and written>`; replace the "Set-up runs" line with
    this date and summary; commit `local/` if `local/.git` exists. No-op runs write nothing.

Done when `local/.git` exists, the private files seeded in step 3 exist under `local/Laima/`,
`git status --short` in the Laima folder shows none of them, and a second run would change nothing.

## When the user cannot answer now

Write what detection alone supports, and list every unasked question under "Not asked yet" in `local/Laima/setup.md`.
Mark a value you inferred as `(inferred, not confirmed)`. List step 2's candidates, most active first, and the
repositories under the folder that holds the Laima folder with commits in the last two weeks, under "Not asked
yet" as candidates to track; the registry takes only folders the user named. Write a project note only for
what the user stated. The next run starts by asking those questions.

## Add, change or stop tracking a project

Run steps 6 to 11 for that project alone, then step 13. To stop tracking, first ask the user what becomes of
the project's open tasks and settle them; then remove its registry lines and move its note to
`local/Laima/projects/archive/`. Its task records stay.

## When tools changed

Run steps 1 and 12, comparing versions found with each adapter's `Version checked:`; report each newer one to the user
as a reason to re-check the adapter (`docs/authoring.md` § Adapter document).

## After a core update

`git pull` leaves `local/` untouched, so new roles, template sections, adapters and lint rules miss existing vaults.

1. **Scope changes:** read `core_rev` from `local/Laima/setup.md`. If valid
   (`git rev-parse --verify --quiet "<core_rev>^{commit}"`), run
   `git log --oneline <core_rev>..HEAD -- templates/ roles/ guides/ actions/ workflows/ adapters/ .agents/skills/`;
   else baseline diff in step 2. Done when scope is noted.
2. **Diff vault and tools:** compare `local/Laima/{setup,user,index,persona}.md` headings and `setup.md` § Roles rows
   against `templates/` and `roles/*.md` (not `AGENTS.md`). Run step 1 against each adapter's `Version checked:`,
   flagging newer versions and new core adapters. Done when gaps are listed.
3. **Ask and apply:** ask only for missing or newly needed choices (e.g. a new role row or adapter); never overwrite
   user-edited lines. Apply confirmed additions (or defer per § When the user cannot answer now). A vault from
   before actions carries over without losing a choice:
   - § Roles: rename the `builder` row to `worker` and turn each `planner`, `investigator` and `researcher` row into
     a step row with its cells unchanged (`worker (plan)`, `worker (investigate)`, `worker (research)`), dropping
     one only where it equals the `worker` row. A qualified row keeps its qualifier after the step:
     `investigator (bounded sweep)` becomes `worker (investigate, bounded sweep)`, `builder (<qualifier>)` becomes
     `worker (<qualifier>)`. Keep `Laima`, `lead`, `reviewer`, `advisor` and the bullets as they
     are; a cell naming a retired role (e.g. "the provider the builder did not use") now means the change's worker.
     Add an empty `fast-worker` row and ask for it; an empty or missing row (`lead` included) stays a hold, not a
     borrowed route.
   - § Roles from before pools: a row naming one route stays as the user's choice. Ask once whether any role may
     also run on other installed routes, which makes its cell a pool (`templates/setup.md` § Roles).
   - Keep § Own workflows and its lines as they are, and add an empty § Own guides, actions and roles from the template.
   - § Workspaces from before task folders: rename `Task folders` to `Staging folders` and `Task-folder workspace` to
     `Staging workspace`, keeping their paths, and add the template's `Task folders` line. Older flat records keep
     using the staging folders until they finish.
   - Add `*.tmp`, `.*.md.*` and `Laima/primary-address` to `local/.gitignore` where missing.

   Done when handled and `check-vault --strict` shows no `legacy-role-row`.
4. **Verify and finish:** run `.agents/skills/wrap-up/scripts/check-vault --vault local --include-archive --structure
   --strict` (add `--tasks-dir <path>` if `setup.md` names an existing staging folder); resolve or surface warnings,
   offering a structure repair by [`reference.md`](reference.md#repair-the-vaults-structure). Run step 13
   (whenever changes or `core_rev != HEAD` apply), then run `docs/testing/laima-eval --json` if present (post-commit
   so new rows do not trip vault-delta checks) and settle findings. Done when `core_rev` matches `HEAD` and checks are
   settled.

Verified: 2026-11-29, Antigravity CLI 1.5.20 on Orca 1.4.282; earlier Claude Code 2.1.331 and Codex 0.170.0. Not yet run: unrun cases in cases.md.
