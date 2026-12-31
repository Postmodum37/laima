# Authoring Laima's files

Read this before creating or editing a file that carries Laima's behaviour: `AGENTS.md`, `persona.md`, `core/`,
a skill, an adapter, a template or a vault guide. Steps live in `.agents/skills/authoring/SKILL.md`. If
`writing-for-agents` is installed, load it for depth on pointers, completion criteria and pruning.

## Writing rules (keep Laima lean)

- **Two-strike bar for guardrails.** A one-off model slip does not earn a new rule or prohibition. Add a guardrail
  only for a **recurring** failure on current models, and prefer deleting, simplifying or sharpening an existing line
  over adding another.
- **Keep a line only if a session would get it wrong without it.** Every extra line thins attention on the rest. Omit
  facts a quick folder look or `--help` answers.
- **No prose state machines.** If a rule takes more than a few nested recovery or idempotency branches, either simplify
  the workflow or put the mechanical invariant in a small tested script under `scripts/` — never in Markdown prose.
- **No `reference.md` bloat dumps.** Use `reference.md` only for cold-path commands genuinely needed on rare branches,
  never to hide bloated prose out of sight of `SKILL.md`.
- **Normal volume and positive framing.** Plain sentences without caps or intensifiers. State what to do ("write the
  log line before replying"); keep bans only for real recurring hazards, paired with the reason and what to do instead.
- **Single owner, pointer with trigger.** One rule lives in one file. Point to it with the condition that triggers
  reading it ("for PR drafts, see `core/verification.md`"), not bare links. Write a section pointer as the file's path
  from the repository root (or its own folder), `§` and the heading's words. Where two sources can disagree, say which
  wins.
- **Record hard-to-reverse structural tradeoffs.** Only when a change alters a durable boundary, would surprise a
  future reader without context, and weighed real alternatives, add a short ADR in `docs/adr/`.

## Checklists

Run `.agents/skills/authoring/scripts/check-core --files-only` before committing to verify safety invariants
(folder-map parity, no `CLAUDE*.md`, skill frontmatter & symlinks, `§` pointers and relative links, path leaks and
vault isolation).

### Root `AGENTS.md`
- Owns startup reads, orientation, intake, model-routing pointer, the two authority walls, lean-core rule, folder map
  and skills table. Codex loads no other file at start, so nothing every session needs sits behind an unmentioned link.
- Marks every folder containing an `AGENTS.md` with ★ in the Folder map (one level of routing).
- No `CLAUDE*.md` sits in the repo or above it (Claude Code reads it instead of `AGENTS.md`).
- Keep concise (~5–6 KB; agy truncates instruction files above 24 KB).

### Folder `AGENTS.md` (vault guides under `local/`)
- Covers purpose, what belongs here vs elsewhere, naming, template and who writes. Repeats nothing from root.
- Marked ★ in root `AGENTS.md`'s Folder map (`local/Laima/AGENTS.md` applies across all of `local/`).

### `core/` files (`workflows.md`, `delegation.md`, `verification.md`)
- Own Laima's declarative layer: task workflows, roles, preview, routing pass-through, briefing, handoffs, evidence
  and independent review.
- Keep each rule in one file (no restating review independence or authority across multiple files).
- Keep concrete harness/model choices out of `core/`; those live in `local/Laima/setup.md` and `docs/model-routing.md`.

### `persona.md`
- Visible behavioural traits, not adjectives; says where voice stops (briefs, records, logs, commits, PRs).
- Leaves procedures and authority to `AGENTS.md`, `core/` and skills. `local/Laima/persona.md` holds user additions
  only.

### `templates/`
- Starter headings and `<placeholders>`: `set-up` copies each once into a new vault, except `record.md`, which
  `task open` fills for every task. Holds no rules (copied rules rot). Every
  heading a core file points to with `§` exists under the same words, and core readers tolerate missing sections.

### Skill (`.agents/skills/<name>/SKILL.md`)
- Relative symlink `.claude/skills/<name>` → `../../.agents/skills/<name>` (the only symlinks in the repo).
- Listed in root `AGENTS.md` § Skills.
- Frontmatter has `name` (matches folder) and `description` (< 1,024 chars, opening with "Use when" in user words,
  describing triggers only, never summarizing steps).
- Steps end on checkable completion criteria; stays comfortably under Claude Code's 20,000-char compaction window.

### Adapter (`adapters/harnesses/<tool>.md`, `adapters/multiplexers/<tool>.md`)
- Directly under title: `Version checked:`, `Release notes:`, `Tool guide:`. Leave option lists to `--help` / `--skill`.
- Answers the fixed headings in order so `§` pointers hold across adapters:
  - Multiplexers: starting a task session with tags; seeing all sessions (with the Primary mark and how to claim it);
    waiting on the user; how you learn a session finished (including worker report block); what you are not told; reading
    a session; messaging it; closing it; user notifications; after a reboot; gotchas.
  - Harnesses: launch with a brief; instruction files loaded; session id; resume; ending a session (keys and signals
    only, since each multiplexer adapter says how to send them); transcripts/folders worked in; how a worker reports
    back; remaining usage; gotchas.
- Present-tense operational facts only (no test counts or history); facts not live-tested carry *(read, not run)*.
- Shared multiplexer pitfalls (needed outside Laima too) live once in `<mux>/gotchas.md`; optional companion skill at
  `<mux>/SKILL.md` (not symlinked in `.claude/skills/`). Move only genuinely cold-path commands to
  `<tool>/reference.md`.
- When bumping `Version checked:`, re-verify changed headings and record what ran in the commit message (`authoring`
  step 5).

### Harness setup file (`adapters/harnesses/<tool>/setup.md`)
- Read by `set-up` § Harness setup files only, so nothing a launch needs lives here, and the adapter repeats none of it.
- `Version checked:` under the title, then **Install and update** (the official way, and one that works when a package
  mirror holds versions back), **Sign in** (which plans or keys the provider allows on this route, and a check that shows
  no secret or account) and **Suggested settings** (default, suggested value, why, how to check and undo).
- A setting earns its line only when leaving it alone costs money, safety or a working background session. An empty part
  is fine. Link general tips; aim for under 50 lines.

## Core or local

Everything tracked is core (everything outside `local/`, plus the five `local/**/AGENTS.md` guides). Before saving:
- Names no person, employer, project, repository or machine-only path; uses invented examples.
- True for any stranger cloning the repo; personal choices live in `local/Laima/`.
- Local user extensions live under `local/Laima/` (`workflows/`, `tools/`, `skills/my-*` linked from
  `.agents/skills/my-*` and `.claude/skills/my-*`, both git-ignored).
- Update `README.md` in the same commit when changing requirements, folder layout or user-visible behaviour.

## Checks

Run what applies from the Laima folder:

| Command | Run from | Passes when |
|-|-|-|
| `.agents/skills/authoring/scripts/check-core --files-only` | Shell | Exits 0 with no errors or warnings |
| `ls tests/test_*.py \| xargs -P 10 -n 1 python3 -B -m unittest` | Shell | Exits 0 with an `OK` from each test module (parallel; `python3 -B -m unittest discover -s tests` runs them in one slower process) |
| `/context` (or `claude -p "/context all"`) | Claude Code | Root `AGENTS.md` loads, no repo `CLAUDE*.md` shadows it, changed skill appears |
| `codex debug prompt-input` | Shell | Root `AGENTS.md` appears whole and skills list with descriptions |
| `omp render-system` | Shell | Root `AGENTS.md` appears whole and skills list with descriptions |
