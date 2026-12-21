---
name: hygiene
description: Use when auditing or trimming context bloat, pruning startup files or stale external notes, fixing cross-harness instruction or tool drift, cleaning noisy skills, MCP servers, hooks or harness memories, or when sessions feel heavy or quality slips.
---

# Hygiene

Keep always-loaded instructions, skills, MCP schemas, hooks and vault startup files lean and accurate across installed
harnesses.

1. **Measure baseline:** state which surfaces (instructions, vault startup, skills, MCP tools, hooks, memories) and
   harnesses/repos are in scope. Measure actual sizes and active configs firsthand (run
   `.agents/skills/hygiene/scripts/measure-context` if helpful, plus `/context`, `codex debug prompt-input`,
   `omp render-system` or direct file/config inspection). Separate global, Laima-only and per-repo load.
   Done when you have a concrete baseline of sizes, unused eager schemas, broken hooks and drift.
2. **Apply the deletion test and verify firsthand:**
   - Keep a line only if removing it causes recurring errors; delete duplicate copies, stale tables and facts `--help`
     or a folder look answers.
   - Move repo-specific rules out of global files and `local/Laima/user.md` into the project's `AGENTS.md` or local
     project note; archive dated history out of startup files.
   - Inspect live hooks (every matcher and filter), MCP allow/ask/deny rules and account-wide toggles before suggesting
     removals or merges. Avoid aggressively lowering auto-compaction thresholds — cut noisy inputs instead.
   Done when every proposed edit is verified against live configs and false positives are dropped.
3. **Back up and apply:** back up any untracked non-git file before editing.
   - **Apply directly (safe, reversible local wins):** broken paths, duplicate copies, clear hook bugs, verified local
     `local/Laima/` startup trims (Primary only — workers never edit `local/`).
   - **Propose for approval:** deleting installed skills, pruning harness memories, disabling repo/account MCPs or
     hooks, and any Laima core edit (route core changes through `authoring`).
   Done when safe edits are applied and risky items are ranked with measured savings and tradeoffs.
4. **Verify and record:** recheck syntax (`jq`, TOML/YAML), symlinks, live harness diagnostics (`check-core` if core
   changed), and record before/after sizes and backups in the task record.

Verified: 2026-12-21, Codex 0.179.0, OMP 19.7.0.
