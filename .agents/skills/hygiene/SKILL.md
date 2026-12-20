---
name: hygiene
description: Use when auditing or trimming context bloat, pruning startup files or stale external notes, fixing cross-harness instruction or tool drift, cleaning noisy skills, MCP servers, hooks or harness memories, when sessions feel heavy or quality slips, or when running consolidate step 5's cold self-audit.
---

# Hygiene

Keep always-loaded context, runtime tool load, skills, MCP servers, hooks and harness memories lean, accurate and
aligned across installed harnesses, keeping total always-loaded bytes equal or lower.

Take the steps in order; each is finished when its "Done when" holds.

## 1. Scope and measure the baseline

State the audit scope up front: full multi-surface pass (instructions, vault startup, skills, memories, hooks and MCP
tools) or targeted single-surface check, plus which installed harnesses and tracked repositories are in scope.

Measure actual load before proposing changes:
Run `.agents/skills/hygiene/scripts/measure-context` before and after. Review every warning against byte budgets
(10,000 root instructions, 6,000 each user/setup and per open record, 32,000 startup total, 8,000 global skill
descriptions). Use `--strict` for a failing gate or `--json` for exact overruns. A failed scan leaves coverage
unknown. Report residuals separately from regressions. Preserve grants, evidence and pending obligations.
- **Instruction files per harness and repository:** read each installed harness adapter's `§ Instruction files it loads`
  to check what auto-loads in each tracked repo and a bare non-repo staging folder. Record exact byte sizes, ancestor
  walks, local overlays, nested subfolder loading, per-file/aggregate truncation ceilings and cross-provider parity
  gaps.
- **Laima's startup stack:** measure root `AGENTS.md`, `persona.md`, `local/Laima/AGENTS.md` and `local/Laima/` startup
  files (`user.md`, `setup.md`, `index.md`, `persona.md`), flagging files near harness cutoffs or carrying dated history
  and superseded rules.
- **Hidden prompt and runtime taxes:** measure global and repo-local skill catalog frontmatter, configured MCP servers
  and tool schemas (eager injection vs deferred tool search vs shell CLI, plus call counts from recent transcripts or
  logs — prioritize dropping or deferring unused eager schemas over micro-trimming active tool descriptions, which
  yields negligible savings), per-turn runtime taxes in recent transcripts or logs (uncapped verbose tool outputs
  re-sent and re-billed on every later turn as accumulated context, and redundant subagent calls repeating parent reads
  or commands), harness-owned memory indexes, and hook error logs or per-call latency.
- **Separate load scopes:** distinguish what loads in every session, only in Laima, or only in one repo so each fix
  lands at the right layer.

Done when: you have a dated baseline table of measured bytes, tool/schema counts, runtime taxes (hook errors/latency,
verbose tool outputs, redundant subagent calls) and cross-harness parity gaps for every surface in scope, read from
disk, live configs, transcripts or harness diagnostics (`/context`, `codex debug prompt-input`, `omp render-system` or
MCP listings).

## 2. Check behavioral evidence before adding rules

When output quality regressions prompt the audit (over-engineering, literal plan compliance, missed simpler seams,
repeated review rework), inspect recent closed task records, briefs, plans and review gates before editing global
instructions; adding global prose raises token cost and procedural compliance without fixing structural causes.

Check whether the desired rule was already loaded when the regression happened. When it was, target structural gaps
instead: anchored investigation guesses copied into briefs, plans blurring locked constraints with revisable steps,
review gates checking conformance without questioning necessity or seam placement, or missing pointers to an existing
skill. Skip this step for purely mechanical cleanups with no reported quality regression.

Done when: each quality complaint cites observed task records, briefs or review gates and places its fix in the owning
handoff, role, gate or existing rule while keeping total always-loaded bytes equal or lower.

## 3. Apply the deletion test and verify firsthand

Audit global, workspace and `local/Laima/` startup files line by line with the deletion test:
- Keep non-obvious rules that change model behavior where the file loads.
- Move project- or tool-specific rules out of global files, `local/Laima/user.md` and `local/Laima/setup.md` into
  their owning repo, `local/Laima/projects/<project>.md` (adding `[[<project>]]` to `index.md` § Projects if new), or
  a skill.
- Archive historical transcripts, trial logs and superseded quotes into logs or linked notes, keeping required state
  markers (such as the latest `Set-up runs` entry in `setup.md` and `consolidated` in `index.md`).
- Move single-project knowledge links out of `local/Laima/index.md` per `local/Laima/knowledge/AGENTS.md` (write the
  project-note link and `index.md` § Projects entry before deleting the old line); group `index.md` § Knowledge under
  short topic subheadings past ~15–20 lines, and audit dated `origin: external` notes to refresh, fold or delete stale
  evaluations.
- Cut duplicate copies, stale tables and facts a quick folder look or `--help` answers.
- Judge skills with `docs/authoring.md` § Skill rather than prose quality.

Verify every proposed deletion, merge or transport change firsthand against live configs, matchers, permission guards
and recent usage before applying or recommending it:
- **Hooks:** inspect every matcher, `if` filter, event type and command guard before collapsing entries; distinct
  filters keep a hook from firing on every tool call.
- **MCP servers and gateways:** inspect per-tool allow, ask and deny rules plus account-wide toggles shared with
  companion CLIs before changing transports or disabling connectors; generic wrappers can bypass per-tool approval
  guards, and disabling an account-wide connector can hide it from default CLI lookups.
- **Auto-compaction thresholds:** do not lower harness auto-compaction thresholds aggressively as a bloat remedy; early
  compaction raises run cost and drops task success, so bound noisy tool outputs, unused eager schemas and redundant
  subagent calls instead.
- **Intentional overlap and baseline guardrails:** keep rules duplicated across global files and Laima core when core
  must stand alone for other users or holds a stricter boundary, and keep core engineering guardrails in global files
  for direct sessions outside Laima.

Done when: every candidate edit is verified against live config, matcher, guard or usage trace and false positives are
dropped with reasons recorded.

## 4. Pick single-session or delegated fan-out

Match session count to scope (`launch` starts worker sessions through the multiplexer):
- **Targeted single-surface check:** inspect directly or run one read-only `investigate` session.
- **Wide multi-surface audit:** fan out read-only explorers by surface—(a) instructions and startup stack, (b) skills,
  harness memories and hooks, (c) MCP servers and tool usage—then synthesize and cross-check firsthand in an
  independent lead session.
- **Periodic cold self-audit (`consolidate` step 5):** keep the run read-only when proposal-only is accepted, capped at
  3–5 evidence-backed proposals across instruction weight, repeat friction in git and logs, adapter or tool drift, vault
  health and promise gaps; proceed to step 5 only for user-authorized edits.

Done when: every surface in scope has verified findings and whether this run proposes only or executes Tier-1 edits is
settled.

## 5. Back up first; apply Tier 1 and present Tier 2

Before modifying or removing any untracked, non-git file, copy it intact (preserving permissions) to a backup folder
inside the task workspace.

**Tier 1 (safe, reversible wins within authority):** apply low-risk edits that preserve intended behavior:
- Fix dead or broken paths, duplicate instruction copies, stale local overlays and clear config bugs (such as hooks
  emitting errors when an optional app or socket is absent).
- Silence redundant repo-configured MCP servers via user-level overrides when that avoids touching tracked repos.
- Apply verified step-3 compactions to `local/Laima/` startup files (`user.md`, `setup.md`, `index.md`, `persona.md`)
  when Laima runs this step directly; worker sessions leave `local/` untouched because Laima is its sole writer. Keep
  housekeeping distinct from an explicit conversation-versus-outcome retrospective
  ([`.agents/skills/wrap-up/reference.md`](../wrap-up/reference.md#opt-in-retrospective)), and never auto-discover
  unlisted conversations here.
- After each edit, verify syntax (`jq`, TOML/YAML parser), relative symlinks, dry-run hook exit codes and stderr, and
  live harness or tool health (`codex debug prompt-input`, `omp render-system`, MCP listings and auth checks).

**Tier 2 (user decision required):** leave untouched and present ranked with exact measured savings, behavior tradeoffs
and reversibility:
- Deleting or hiding installed skills.
- Pruning or restructuring harness-owned memory files.
- Toggling external or account-wide MCP gateway connectors or changing MCP transports and OAuth endpoints.
- Disabling project-level MCP servers or hooks inside tracked repositories.
- Changing Laima core files (route approved core edits through `authoring` and keep commits local until approved).

Done when: edited untracked files have verified backups, Tier-1 edits pass syntax and live-health checks, unscoped
repos and Tier-2 surfaces are untouched, and Tier-2 items are ranked with measured cost, savings and tradeoffs.

## 6. Record and verify

Update the task record with before/after measurements, backup folder path, exact verification commands and results,
rejected false positives and deferred Tier-2 items, and log the outcome per `local/Laima/log/AGENTS.md`. Confirm
`git status --short` is clean in every unscoped tracked repo. If core files changed through `authoring`, run
`.agents/skills/authoring/scripts/check-core` and confirm exit 0 with no errors or warnings.

Done when: the task record holds before/after numbers, backup paths, verification outputs and Tier-2 items, unscoped
repos are clean, and `check-core` passes if core files changed.

Verified: 2026-12-19, Codex 0.179.0 and OMP 19.7.0 (budget warnings, strict exit, skill listing, check-core, unit suite). Not yet run: end-to-end hygiene audit; unrun cases in cases.md.
