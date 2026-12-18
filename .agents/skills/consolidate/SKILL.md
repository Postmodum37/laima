---
name: consolidate
description: Use when the user asks to consolidate closed-task memory, go over what recent work taught, or fold old logs, or when wrap-up triggers it.
---

# Consolidate

Runs on explicit request and when `wrap-up` step 5 finds due work (unprocessed closures, a foldable log month, or a due
cold self-audit check), never on a schedule. Read `local/Laima/knowledge/AGENTS.md` and
`local/Laima/projects/AGENTS.md` before writing there.

1. **Gather candidates** since `consolidated` in `local/Laima/index.md`. A record is `<id>/<id>.md` or an older flat
   `<id>.md` (`local/work/AGENTS.md`); read a task folder's other files only to trace a lesson.
   - Valid `never` with zero closed records across `local/work/` and `local/work/archive/<YYYY-MM>/` is initialized
     and idle (leave `consolidated` untouched); valid `never` with closed records initializes from all closed records.
   - If `consolidated` is missing or malformed, use `never` as the recovery floor and scan all closed records in both
     `local/work/` and `local/work/archive/<YYYY-MM>/` so no historical closure is skipped; flag the marker for
     one-time repair in step 6.
   Gather the union of:
   - closed records in `local/work/` and `local/work/archive/<YYYY-MM>/` at or after the active floor (`consolidated`,
     or `never` when initializing or recovering; inclusive so same-minute closures are not dropped);
   - records closed, repaired (including recovered older closures and changed historical records) or archived in the
     current `wrap-up` pass, plus closed/archived records reconstructed from pending `local/.git` edits or vault
     commits since the last verified wrap-up boundary (such as a repaired older closure archived in an interrupted pass
     or moved by `finish` before consolidation, even when `closed` precedes `consolidated`; if the boundary cannot be
     proved, conservatively recheck the potentially affected records); and
   - anything the user explicitly asked to remember.
   Deduplicate and merge idempotently when re-reading boundary or recovered historical records. When no qualifying
   record or memory request exists, skip steps 2–4: if `consolidated` is valid (including `never` with zero closed
   records), skip step 6 as well (leaving `consolidated` untouched) and run step 5 alone; if `consolidated` was
   missing or malformed, run step 5 and repair the marker once in step 6. Otherwise gather `lesson:` lines, Decisions,
   review findings, the user's corrections in "Questions and answers", durable project workings in `Outcome` and
   `Timeline` (how changes ship, workspace rules, added or removed tools, recurring gotchas), and the distinct tracked
   projects touched. Done when qualifying records are read (or confirmed absent) and touched projects listed.
2. **Test each candidate:** would a later task go differently for knowing it? Drop the ones that fail; most do.
3. **Route each survivor to its one home**, updating or merging an existing entry before adding a new one:
   - a cross-project preference or rule of the user → `local/Laima/user.md`, in their words, with the date;
   - a fact about one project that its own files do not hold (shipping or workspace rules, tool or session limits) →
     `local/Laima/projects/<project>.md` rather than `user.md`, creating the note when missing and adding
     `[[<project>]]` to `local/Laima/index.md` § Projects;
   - a research finding (`origin: external` or detailed evidence) that only one project uses → a short note in
     `local/Laima/knowledge/` linking the task folder's research, linked from `local/Laima/projects/<project>.md`
     § Relates to per `local/Laima/knowledge/AGENTS.md` (creating a `## Relates to`-only project note and adding
     `[[<project>]]` to `local/Laima/index.md` § Projects when missing);
   - a lesson or outside fact that crosses projects → `local/Laima/knowledge/`, with one line in
     `local/Laima/index.md` § Knowledge (if an addition pushes § Knowledge past about 15–20 lines, note it for
     `hygiene` rather than doing a full startup-file prune here);
   - a decision that spans tasks → `local/Laima/design/`, with one line in `local/Laima/index.md` § Design;
   - a way Laima herself should work differently → tell the user; the core changes only through `authoring`;
   - a review finding about a project's code that a record from an earlier task holds too, and that a linter, type
     checker or test could catch → propose a Build with the exact check. Since consolidation has no task, put the ask
     in an open follow-up for that project and link both reviews as sources. See "Ask and answer in the record" in
     [the task records guide](../../../local/work/AGENTS.md#localwork-task-records).
   Log `promoted` for the moves described in `local/Laima/log/AGENTS.md`, pointing at the source task.
4. **Repair what went stale** from the tasks in step 1. For each touched tracked project, read its `registry.md` line
   and existing `local/Laima/projects/<project>.md` (if any): create a missing note when durable facts surfaced, and
   correct or delete lines that those tasks invalidated (removed tools or MCP servers, expired sessions, changed
   branches or deploys). Correct or delete any other note, registry line or setup row shown to be wrong, with the task
   as the reason; merge overlapping `local/Laima/knowledge/` notes on the same topic and delete superseded ones; update
   pointers in `local/Laima/index.md` and any linking project note when their targets change (write replacement project
   links and `index.md` § Projects entries before removing an old `index.md` line). Leave broad four-file startup
   pruning, Knowledge list grouping and periodic `origin: external` audits to `hygiene`.
5. **Fold old logs and check cold self-audit eligibility** (runs independently of step 1 closures, because time passing
   alone can make a month foldable or an audit deferral due). For any calendar month whose last day is more than 30
   days past and whose daily files are still in `local/Laima/log/` (a month with its summary and no daily files left
   there is done), write `local/Laima/log/<YYYY-MM>-summary.md` (one line per task touched: id, project, workflow,
   outcome, link; then every `failed` and `dropped` line, and every `finished` line whose outcome is `failed`, in full;
   then counts per event), built from every daily file of that month, any already archived included. Then move that
   month's remaining daily files to `local/Laima/log/archive/<YYYY-MM>/`. Nothing is deleted.

   Check cold self-audit eligibility on every `consolidate` run using this single rule (shared with `wrap-up` step 5).
   First determine the **latest audit state** across both self-audit tasks (`local/work/` and `archive/`) and logged
   audit dispositions (`local/Laima/log/`, `archive/`, and `*-summary.md`):
   - **Suppression guards (checked first; suppress every offer, month folds included):** skip while a self-audit task
     is open in `local/work/`, or while the latest audit state is an active deferral whose target date has not yet
     arrived.
   - **Due triggers (when unsuppressed, any one makes an offer due):**
     1. the latest audit state is an unresolved deferral whose target date has arrived (superseded once a later
        decline, deferral or completed self-audit task is recorded; checked independently of closures and folds);
     2. a **completed** month fold (`local/Laima/log/<YYYY-MM>-summary.md` exists **and** no `<YYYY-MM>-DD.md` daily
        files remain in `local/Laima/log/` — finish moving remaining daily files first on a partial fold) has no
        recorded self-audit task, decline or deferral covering that month or occurring at or after its fold (surviving
        interruption after moving the last daily file and after committing the vault before step 10 delivers); or
     3. about 25–30 tasks have closed since the latest audit baseline across `local/work/` (including `archive/`) and
        `local/Laima/log/` (including `archive/` and `*-summary.md`), even when `consolidated` has already advanced
        past them (before the first audit or disposition, measure from the vault's earliest closed task).
   When due, offer a read-only cold self-audit via `hygiene` (proposal-only on a fresh context, capped at 3–5
   evidence-backed proposals across instruction weight, repeat friction in git and logs, adapter/tool drift, vault
   health and promise gaps; edits nothing, leaving core changes to `authoring` on the user's word). Carry a due offer
   through delivery and explicit disposition: folding a month, committing before step 10 speaks, or queuing an
   unanswered offer never clears eligibility. Once the user accepts (opening a self-audit task), declines or defers,
   record the disposition (naming any folded month covered and any deferral target) on today's `wrap-up` or `answered`
   log line or the self-audit task so later runs wait for the deferral target, a later folded month or another 25–30
   closed tasks.
6. **Advance or repair `consolidated` only when needed** (take the first matching branch):
   - Set `consolidated` in `local/Laima/index.md` to the clock time (only after steps 2–4 finish) when steps 1–4
     processed a candidate at or after the active floor (including closures recovered from `never` or a
     missing/malformed cursor), an explicit memory request, or a Git-recovered replay that wrote new or repaired
     knowledge.
   - Else, if `consolidated` was missing or malformed with zero closed records across `local/work/` and
     `local/work/archive/<YYYY-MM>/` and no explicit memory request, write `consolidated: never` once so the next idle
     run writes nothing.
   - Else — including a valid cursor with zero candidates, or a Git-recovered-only replay that yielded no new or
     repaired knowledge — leave `consolidated` untouched.

Done when every triggered step's result is recorded and only actual promotions, repairs, folded months, proposals or
due self-audit offers are reported (omit skipped no-op steps).

Verified: 2026-12-16, Codex 0.178.0 and OMP 19.7.0 (skill listing, check-core, CLI command/link tests); 2026-11-26, Codex 0.172.0 on Herdr and Claude Code 2.1.327/2.1.328. Not yet run: live judgment cases in cases.md.
