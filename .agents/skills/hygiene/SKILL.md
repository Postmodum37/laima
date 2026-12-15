---
name: hygiene
description: Use when auditing or trimming context bloat, cross-harness instruction or tool drift, noisy skills, MCP servers, hooks or harness memories, when sessions feel heavy or output quality slips despite existing rules, or when carrying out consolidate step 5's periodic cold self-audit.
---

# Hygiene

Keep always-loaded context, skills, MCP servers, hooks and harness memories lean, accurate and aligned across the
harnesses the user runs. Measure before changing anything, verify every proposed deletion or collapse firsthand against
live files and guards, back up untracked files before editing them, and keep total always-loaded bytes equal or lower.
Tracked project repositories stay untouched unless the user explicitly scopes them, and any change to Laima's core
files routes through `authoring` and stays local until the user approves publishing.

Take the steps in order; each is finished when its "Done when" holds.

## 1. Scope and measure the baseline

State the audit scope up front: a full multi-surface pass (instructions, vault startup, skills, memories, hooks and
MCP tools) or a targeted single-surface check, plus which installed harnesses and tracked repositories are in scope.

Measure actual load before proposing changes:
Run `.agents/skills/hygiene/scripts/measure-context` for the byte baseline.
Run `.agents/skills/hygiene/scripts/measure-calls <session-log>` for tool-call metrics from a Codex, Claude Code or OMP
session log (calls per session, top commands, identical repeated read-only calls, bytes returned per tool; unknown
where the log does not carry the metric).
Run `.agents/skills/wrap-up/scripts/status` for the one-call sessions + open-tasks + pending-reports summary
(unknown where a source is unavailable).
- **Instruction files per harness and repository:** read each installed harness adapter's `§ Instruction files it loads`
  to check what auto-loads in each tracked repository and in a bare non-repo task folder. Record exact byte sizes,
  ancestor walks, local overlays, nested subfolder loading, per-file and aggregate truncation ceilings, and
  cross-provider parity gaps.
- **Laima's own startup stack:** measure root `AGENTS.md`, `persona.md`, `local/Laima/AGENTS.md` and the `local/Laima/`
  files read at start (`user.md`, `setup.md`, `index.md`, `persona.md`), flagging any file approaching a harness cutoff
or carrying dated history and superseded rules.
- **Volatile content in always-loaded files:** providers cache only an unchanged prompt prefix, so always-loaded
  files hold stable content only — `measure-context` flags ISO-dated lines, today/yesterday state and live counts in
  the first 20 lines of the global instruction files and Laima's startup files (`AGENTS.md`, `persona.md`, `user.md`,
  `setup.md`, …). Judge each hit: move volatile lines (dates, today's state, counts) out of the top to read on demand
  later in the session, or drop them when a lookup answers them. Where a harness session log records cached input
  tokens (each adapter's `Session log` row names the fields), report the cached share from it; where it does not, the
  share is unknown — never estimate it.
- **Hidden prompt and runtime taxes:** measure skill catalog frontmatter rendered per harness (global and repo-local),
  configured MCP servers and tool schemas (eager injection vs deferred tool search vs shell CLI, plus actual call
  counts from recent transcripts or logs), harness-owned memory indexes, and hook error logs or per-call latency.
- **Separate load scopes:** distinguish what loads in every session, what loads only in Laima, and what loads only in
  one repository, so a fix lands at the right layer.

Done when: you have a dated baseline table of measured bytes, tool or schema counts, hook errors or latency, and
cross-harness parity gaps for every surface in scope, read directly from disk, live configs, transcripts or harness
diagnostics (such as `/context`, `codex debug prompt-input`, or the harness's MCP listing).

## 2. Check behavioral evidence before adding rules

When the audit is prompted by output quality regressions (over-engineering, literal plan compliance, missed simpler
seams, repeated review rework), inspect recent closed task records, briefs, plans and review gates before editing
global instructions. Adding more global prose to fight quality regressions raises token cost and procedural compliance
without fixing structural causes.

Check whether the desired rule was already loaded when the regression happened. When it was, look for structural gaps
instead: anchored investigation guesses copied into briefs, plans that blur locked constraints with revisable steps,
review gates that check conformance without questioning necessity or seam placement, or missing context pointers to an
existing skill. When the user asked only for a mechanical cleanup with no quality regression reported, skip this step.

Done when: for each quality complaint in scope, every proposed remedy cites the observed task records, briefs or review
gates and places the fix in the owning handoff, role, gate or existing rule while keeping total always-loaded bytes
equal or lower.

## 3. Apply the deletion test and verify firsthand

Audit global, workspace and `local/Laima/` startup instruction files line by line with the deletion test:
- Keep non-obvious rules that change model behavior in the environments where the file loads.
- Move project- or tool-specific rules out of global files into their owning repository, project note or skill.
- Archive historical transcripts, trial logs and superseded quotes out of startup files into logs or linked notes.
- Batch edits to always-loaded files: collect the changes and land them through `authoring`/`consolidate` in one
  pass, not ad hoc edits across sessions — each edit busts the cached prefix for every later session.
- Cut duplicate copies, stale tables and facts that a quick look at the folder or `--help` answers.
- When the audit judges a skill itself, use the review rubric in `docs/authoring.md` § Skill rather than prose quality.

Verify every proposed deletion, merge or transport change firsthand against live configs, matchers, permission guards
and recent usage before executing or recommending it:
- **Hooks:** inspect every matcher, `if` filter, event type and command guard before collapsing entries that look
  alike; distinct filters keep a hook from firing on every tool call.
- **MCP servers and gateways:** inspect per-tool allow, ask and deny rules, plus account-wide toggles shared with
  companion CLIs, before changing a transport or disabling a connector; routing calls through a generic wrapper tool
  can bypass per-tool approval guards, and turning off an account-wide connector can hide it from default CLI lookups.
- **Intentional overlap and baseline guardrails:** keep rules that look duplicated across global files and Laima core
  when core must stand alone for other users or holds a stricter boundary, and keep core engineering guardrails in
  global files for direct sessions started outside Laima.

Done when: every candidate edit has been checked against its live config, matcher, guard or usage trace, and every
false positive has been dropped with the reason recorded.

## 4. Pick single-session or delegated fan-out

Match session count to scope (`launch` handles starting any worker sessions through the multiplexer):
- **Targeted single-surface check:** inspect directly or run one read-only `investigate` session.
- **Wide multi-surface audit:** fan out read-only explorer sessions by surface—for example, (a) instruction files and
  startup stack, (b) skills, harness memories and hooks, and (c) MCP servers and tool usage—then synthesize and
  cross-check their findings firsthand in an independent lead session.
- **Periodic cold self-audit (`consolidate` step 5):** keep the run read-only when the user accepted a proposal-only
  audit, capped at 3–5 evidence-backed proposals across instruction weight, repeat friction in git and logs, adapter or
  tool drift, vault health and promise gaps; proceed to step 5 only for edits the user authorizes.

Done when: every surface in scope has verified findings and whether this run proposes only or executes Tier-1 edits is
explicitly settled.

## 5. Back up first; apply Tier 1 and present Tier 2

Before modifying or removing any untracked, non-git file, copy it intact (preserving permissions) to a backup folder
inside the task workspace.

**Tier 1 (safe, reversible wins within authority):** apply low-risk edits that preserve intended behavior:
- Fix dead or broken paths, duplicate instruction copies, stale local overlays and clear config bugs (such as hooks
  emitting errors when an optional app or socket is absent).
- Silence redundant repo-configured MCP servers through user-level overrides when that avoids touching tracked project
  repositories.
- Compact `local/Laima/` startup files (`user.md`, `setup.md`, `index.md`, `persona.md`) when Laima runs this step
  directly, keeping active rules and required state markers (such as the latest `Set-up runs` entry) intact and
  archiving history to logs or linked notes. Worker sessions leave `local/` untouched because Laima is its sole writer.
- After each edit, verify syntax (`jq`, TOML/YAML parser), relative symlinks, dry-run hook exit codes and stderr, and
  live harness or tool health (such as `codex debug prompt-input`, MCP listings and auth checks).

**Tier 2 (user decision required):** leave these untouched and present them ranked with exact measured savings,
behavior tradeoffs and reversibility:
- Deleting or hiding installed skills.
- Pruning or restructuring harness-owned memory files.
- Toggling external or account-wide MCP gateway connectors or changing MCP transports and OAuth endpoints.
- Disabling project-level MCP servers or hooks inside tracked repositories.
- Changing Laima core files (route approved core edits through `authoring` and keep commits local until approved).

Done when: every edited untracked file has a verified backup, every Tier-1 edit passes syntax and live-health checks,
unscoped repositories and Tier-2 surfaces remain untouched, and every Tier-2 item is presented with measured cost,
savings and tradeoffs.

## 6. Record and verify

Update the task record with before/after measurements, the backup folder path, exact verification commands and results,
rejected false positives, and deferred Tier-2 items, and log the outcome per `local/Laima/log/AGENTS.md`. Confirm
`git status --short` is clean in every tracked project repository outside the audit's edit scope. If any core file
changed through `authoring`, run `.agents/skills/authoring/scripts/check-core` and confirm it exits 0 with no errors or
warnings.

Done when: the task record holds before/after numbers, backup paths, verification outputs and the Tier-2 decision list,
unscoped repositories are clean, and `check-core` passes if core files changed.

Verified: 2026-12-08, Codex 0.174.0 (skill listing; check-core and unit suite). Not yet run: end-to-end hygiene audit; unrun cases in cases.md.
