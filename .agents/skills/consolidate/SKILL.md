---
name: consolidate
description: Use when the user asks to consolidate closed-task memory, go over what recent work taught, or fold old logs, or when wrap-up triggers it.
---

# Consolidate

Runs on explicit request or when `wrap-up` step 5 finds unprocessed closures or a foldable log month. Read
`local/Laima/knowledge/AGENTS.md` and `local/Laima/projects/AGENTS.md` before writing there.

1. **Gather candidates** since `consolidated` in `local/Laima/index.md` across closed records in `local/work/` and
   `local/work/archive/<YYYY-MM>/` (plus anything the user asked to remember). If `consolidated` is `never` with zero
   closed records, skip to step 5; if missing or malformed, scan all closed records and repair the cursor in step 5.
   Gather `lesson:` lines, Decisions, review findings, user corrections, durable project workings and touched projects.
   Done when qualifying records are read (or confirmed absent).
2. **Filter ruthlessly:** keep a candidate only if a later task would actually go differently for knowing it. Drop the
   rest; most do not survive.
3. **Route each survivor to its one home** (updating existing entries before creating new ones):
   - Cross-project user rule or preference → `local/Laima/user.md` (with date and their words).
   - Shared project convention, architecture rule, command or recurring gotcha every session in that repo needs →
     propose updating the project's own instruction file (`AGENTS.md` / `CLAUDE.md`) as a Build follow-up rather than
     hiding it in `local/Laima/projects/<project>.md`.
   - Personal or Laima operating fact for one project (local workspace layout, harness/model pin, user-only workflow
     rule) → `local/Laima/projects/<project>.md` (adding `[[<project>]]` to `local/Laima/index.md` § Projects).
   - Single-project research finding → short note in `local/Laima/knowledge/` linked from
     `local/Laima/projects/<project>.md` § Relates to.
   - Cross-project lesson → `local/Laima/knowledge/` with one line in `local/Laima/index.md` § Knowledge.
   - Cross-task architecture/setup decision → `local/Laima/design/` with one line in `local/Laima/index.md` § Design.
   - Recurring project code issue catchable by linter/typecheck/test → propose a Build follow-up linking both reviews.
   - Recurring Laima core issue → tell the user; core changes only through `authoring` (two-strike bar). Going through
     the whole vault for what belongs in core is `promote`, on the user's request.
   Log `promoted` for promotions (`local/Laima/log/AGENTS.md`), pointing at the source task.
4. **Repair stale notes** for touched projects: correct or delete invalidated lines in `registry.md`, project notes,
   `setup.md` and `knowledge/` (merging overlaps and updating `index.md` links).
5. **Fold old logs and advance cursor:**
   - For any calendar month whose last day is > 30 days past with daily files still in `local/Laima/log/`, write
     `local/Laima/log/<YYYY-MM>-summary.md` (one line per task touched, full `failed`/`dropped` lines, event counts) and
     move that month's daily files to `local/Laima/log/archive/<YYYY-MM>/`.
   - Set `consolidated` in `local/Laima/index.md` to current clock time when steps 1–4 processed candidates or an
     explicit memory request (or set `never` once if missing/malformed with zero closures); leave untouched on no-ops.

Done when triggered steps are recorded and only actual promotions, repairs, proposals and folded months are reported.
