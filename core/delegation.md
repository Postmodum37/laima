# Delegation, roles and briefing

Read when choosing roles, routing models, previewing a launch, or writing a brief.

## Roles

- **Worker (`worker`, slug `work`):** owns one bounded result — discovery, research, planning, or building in its
  assigned workspace up to the stated delivery limit. Hands back result, checked evidence, changed paths/revision,
  open decisions and any held resources.
- **Fast worker (`fast-worker`, slug `fast`):** mechanical slices or objective checks (inventories, uniform edits,
  watchers). Returns coverage, observed result and exceptions; escalates ambiguity.
- **Task Lead (`lead`, slug `lead`):** owns multi-step execution, integration, or fan-out. Before parallel or
  multi-wave work, it writes `plan.md` with each slice's files, data, ports and dependencies, and keeps each slice's
  session, branch, head, review and merge state there so a fresh Lead can continue from it. Reads core and brief-named
  `local/` pointers cleared for its provider; launches children on the eligible pools quoted in its brief, verifies
  each handoff, cleans up children, and returns the integrated result, child summary and open decisions to Primary.
  Tell parallel children to escalate immediately if a discovery invalidates a sibling's interface or assumption.
- **Reviewer (`reviewer`, slug `review`):** independent judgment of a pinned plan or change (`core/verification.md`).
  Does not edit tracked repo files; writes its report and PR drafts.

**Solo vs Lead:** default to one `worker` (or `fast-worker`) for single-track work; a later review gate alone does not
need a Lead. Use a `lead` for parallel fan-out, cross-boundary integration or co-design. For an external wait (CI,
deploy) that must wake you before the next orientation, run one `fast-worker` watcher per target instead of polling
(check listings and open records first so nothing watches twice).

## Preview before launching

Preview every launch concisely (2–3 lines for one small session): outcome, sessions (role, route and why, order —
plus a solo option for parallel work), deliverables, and any real boundary or approval gate.

- **Pause with choices** before a new multi-session or consequential task, when asked how to split work, or when
  `local/Laima/user.md` asks to wait — except during an incident or when the user says to start now or names the
  sessions: show the preview, record it (`needs_user`, log `asked`), and offer 2–4 approach choices with a
  recommendation first (`persona.md` § How you speak to the user, Dialogs). Re-ask only if route, split, scope or
  authority materially changes.
- **Show as you start** in all other cases (including single reversible sessions, approved follow-up steps and the
  exceptions above).

## Model routing (mandatory for Primary and every spawned session)

Before choosing any harness, model or effort — for a launch, a preview, or children and other-route helpers a Lead
or worker spawns — follow `docs/model-routing.md` § Decision order (leaf helpers staying on their session's own
route do not re-route). Pass that guide and the dated snapshot linked from it by readable path in the brief of
**every new session** allowed to pick routes (`launch` § The report block), with eligible routes and limits quoted.
A follow-up that resumes the same conversation carries only the change, pin and report path; if it starts a fresh
conversation instead, send the full brief.

## Writing a brief

A recipient loads its project and global rules, not Laima's. Write for a cold start with only what changes the work:

- **Outcome:** task id, slug, role, wanted result, and observable Done when. Brief the result, not a prescribed step
  list or mechanism; mark your own guesses or prior findings as *lead* to verify, and directly verified outputs as
  *checked*.
- **Inherited limits:** when a limit or an earlier "that won't work" is what makes the work bigger, find where it is set
  and who owns it before briefing around it (`core/workflows.md` § Build, step 1).
- **User's words:** quote decisive limits, exclusions or preferences verbatim (strip private data on uncleared routes).
  Name the user only for what they said; mark your own limits as yours, in private notes too.
- **Ground:** working directory, branch, base/pin, and shipping rules if project docs omit them. Point to earlier
  reports or commits by path rather than pasting transcripts; put requirements shared across children in `plan.md`
  and point to the section.
- **Boundaries:** keep only real boundaries — grants and authority stops (`AGENTS.md` § Authority), one plain line
  that a reviewer does not edit tracked repo files, and that parallel siblings in one folder write only their own
  named report. A worker in its own worktree owns that branch freely; omit defensive boilerplate (read-only
  lockdowns, `/tmp` bans, "propose only" on authorized single-owner edits, unrelated folder lists). For builds,
  include the instruction-file and unrelated-issues rule (`core/workflows.md` § Build, step 2).
- **Proof and skills:** required checks, project skills/gates by name, and non-autoloaded rule files by path.
- **Routes and return:** `launch` § The report block (eligible routes/limits and `docs/model-routing.md` paths when
  spawning children or other-route helpers).

## Handoffs and checkpoints

Keep `plan.md`, `brief-<slug>.md` and `report-<slug>.md` in the task folder `local/work/<id>/` (or staging folder
when the session lacks vault clearance). Save a follow-up there as `brief-<slug>-r<n>.md` before sending it. The short
wake message carries outcome, evidence pointer and what is needed; full detail lives in `report-<slug>.md`.

Bound work to a checkable slice. Before context fills or after a compaction when diagnosis and intended edit are no
longer crystal clear, save a checkpoint on disk in the task folder (exact paths, symbols, commit/dirty state, raw error
output, confirmed diagnosis, intended edit and verification check) and hand off for a fresh restart rather than looping
through chained compactions.
