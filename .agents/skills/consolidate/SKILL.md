---
name: consolidate
description: Use when the user asks to consolidate memory or to go over what recent work taught, or when wrap-up calls for it.
---

# Consolidate

Runs on request and from `wrap-up`, never on a schedule. Read `local/Laima/knowledge/AGENTS.md` and
`local/Laima/projects/AGENTS.md` before writing there.

1. **Gather candidates** since the `consolidated` date in `local/Laima/index.md`: `lesson:` lines, Decisions,
   review findings, the user's corrections in "Questions and answers", and durable project workings in `Outcome`
   and `Timeline` (how changes ship, workspace rules, added or removed tools, recurring gotchas) across closed
   records in `local/work/` and `local/work/archive/<YYYY-MM>/` (where `wrap-up` has just moved them), plus
   anything the user asked you to remember. Note the distinct tracked projects touched since that date. Done when
   every record closed since `consolidated` has been read and its touched projects listed.
2. **Test each candidate:** would a later task go differently for knowing it? Drop the ones that fail; most do.
3. **Route each survivor to its one home**, updating or merging an existing entry before adding a new one:
   - a cross-project preference or rule of the user → `local/Laima/user.md`, in their words, with the date;
   - a fact about one project that its own files do not hold (shipping or workspace rules, tool or session limits) →
     `local/Laima/projects/<project>.md` rather than `user.md`, creating the note when missing and adding
     `[[<project>]]` to `local/Laima/index.md` § Projects;
   - a research note (`origin: external` or detailed evidence) that only one project uses → `local/Laima/knowledge/`,
     linked from `local/Laima/projects/<project>.md` § Relates to per `local/Laima/knowledge/AGENTS.md` (creating a
     `## Relates to`-only project note and adding `[[<project>]]` to `local/Laima/index.md` § Projects when missing);
   - a lesson or outside fact that crosses projects → `local/Laima/knowledge/`, with one line in
     `local/Laima/index.md` § Knowledge;
   - a way Laima herself should work differently → tell the user; the core changes only through `authoring`;
   - a review finding about a project's code that a record from an earlier task holds too, and that a linter, type
     checker or test could catch → propose a Build with the exact check. Since consolidation has no task, put the ask
     in an open follow-up for that project and link both reviews as sources. See "Ask and answer in the record" in
     [the task records guide](../../../local/work/AGENTS.md#localwork-task-records).
   Log `promoted` for the moves described in `local/Laima/log/AGENTS.md`, pointing at the source task.
4. **Repair what went stale.** For each tracked project listed in step 1, read its `registry.md` line and existing
   `local/Laima/projects/<project>.md` (if any): create a missing note when durable facts surfaced, and correct or
   delete lines that those tasks invalidated (removed tools or MCP servers, expired sessions, changed branches or
   deploys). Correct or delete any other note, registry line or setup row shown to be wrong, with the task as the
   reason; merge overlapping `local/Laima/knowledge/` notes on the same topic and delete superseded ones; update
   the pointers in `local/Laima/index.md` and any linking project note when their targets change.
5. **Fold old logs.** For a calendar month whose last day is more than 30 days past and whose daily files are still in
   `local/Laima/log/` (a month with its summary and no daily files left there is done), write
   `local/Laima/log/<YYYY-MM>-summary.md`
   (one line per task touched: id, project, workflow, outcome, link; then every `failed` and `dropped` line, and every
   `finished` line whose outcome is `failed`, in full; then counts per event), built from every daily file of that
   month, any already archived included. Then move that month's daily files to
   `local/Laima/log/archive/<YYYY-MM>/`. Nothing is deleted.

   Once per consolidation, check whether a read-only cold self-audit is due: skip if one is already open or deferred;
   otherwise measure from the latest self-audit task, decline or deferral in `local/work/` or `local/Laima/log/`
   (before the first, from the vault's earliest closed task). When you fold a month here, or when about 25–30 tasks
   have closed since that baseline, offer a cold self-audit using the `hygiene` skill (read-only proposal mode on a
   fresh context, capped at 3–5 evidence-backed proposals across instruction weight, repeat friction in git and logs,
   adapter or tool drift, vault health and promise gaps; it proposes only and edits nothing, leaving core changes to
   `authoring` on the user's word). If the user declines or defers, note it on today's `wrap-up` or `answered` log line
   so later runs wait for the deferral target, the next folded month or another 25–30 closed tasks.
6. **Prune what every session reads:** in `local/Laima/index.md`, `local/Laima/user.md`, `local/Laima/setup.md` and
   `local/Laima/persona.md`, delete lines that are no longer true or describe past history with no current role
   (history belongs in logs and task records; keep required state markers such as the latest `Set-up runs` entry in
   `local/Laima/setup.md`, which startup checks); move project-specific lines out of `user.md` and `setup.md` into
   `local/Laima/projects/<project>.md` (adding `[[<project>]]` to `index.md` § Projects if new); move detail only some
   tasks need into a knowledge note, linked from its line; and move single-project knowledge links out of `index.md`
   per `local/Laima/knowledge/AGENTS.md` (writing the project-note link and `index.md` § Projects entry before removing
   the old `index.md` line). When `index.md` § Knowledge grows past about 15–20 lines, group entries under short topic
   subheadings (such as tools, domains or personal) and audit dated `origin: external` notes to refresh, fold or delete
   stale evaluations.
7. Set `consolidated` in `local/Laima/index.md` to the date and time from the clock.

Done when steps 1 to 7 each have a result you can state, "nothing to do" included.

Verified: 2026-11-26, Codex 0.172.0 on Herdr (herdr-app 0.1.18, hc 0.1.22) and Claude Code 2.1.327/2.1.328 (earlier). Not yet run: the shortened follow-up route in a live session; step 1 Outcome/Timeline scan and touched-project list; step 3 project-note creation/indexing and single-project knowledge routing; step 4 per-project staleness repair and knowledge-note merging; step 5 periodic self-audit offer and cutoff; step 6 pruning and index.md grouping; folding logs on real files; a month skipped as done.
