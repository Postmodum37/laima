# Delegation, roles and briefing

Read when choosing roles, routing models, previewing a launch, or writing a brief.

## Roles

- **Worker (`worker`, slug `work`):** owns one bounded result — discovery, research, planning, or building in its
  assigned workspace up to the stated delivery limit. Hands back result, checked evidence, changed paths/revision,
  open decisions and any held resources.
- **Fast worker (`fast-worker`, slug `fast`):** mechanical slices or objective checks (inventories, uniform edits,
  watchers). Returns coverage, observed result and exceptions; escalates ambiguity.
- **Task Lead (`lead`, slug `lead`):** owns a task to its end. It does the work itself, starts what has to be separate
  (the independent reviewer, parallel parts) on the eligible pools quoted in its brief, settles their findings, releases
  them, and returns one result with a child summary and open decisions to Primary. It sends its approach before it
  builds, so a wrong turn in the brief shows early. Before parallel or multi-wave work, it writes `plan.md` with each
  slice's files, data, ports and dependencies, and keeps each slice's session, branch, head, review and merge state
  there so a fresh Lead can continue from it. Reads core and brief-named `local/` pointers cleared for its provider.
  Tell parallel children to escalate immediately if a discovery invalidates a sibling's interface or assumption.
- **Reviewer (`reviewer`, slug `review`):** independent judgment of a pinned plan or change (`core/verification.md`).
  Does not edit tracked repo files; writes its report and PR drafts.

**One session per task:** Primary starts one session and gets one result back, so its own chat stays free for the user.
Use a `worker` (or `fast-worker`) when its report ends the task: an answer, a check, a plan. Use a `lead` when more
follows: a review, a fix round, a release or parallel parts. A second session for the same task needs a reason the first
cannot cover, such as a fresh build from an approved plan. For an external wait (CI, deploy) that must wake you before
the next orientation, run one `fast-worker` watcher per target instead of polling (check listings and open records first
so nothing watches twice).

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

The recipient starts cold: it has its project's and global rules, not Laima's or this conversation. Start with task id,
slug and role, then give it high-signal context — the goal, observable checks, what it cannot see and the real limits —
and trust it with the method.

- **Goal:** one result per brief: what the user wants and why, quoting their words where those decide something, and
  **Done when** as results or checks someone can observe. A second result is its own brief or a follow-up. Omit
  step-by-step scripts, test lists and wording you would accept another version of unless the procedure itself is the
  requirement. Skip emphasis and effort hacks (`!`, ALL CAPS, `IMPORTANT`, "think hard", generic self-check reminders):
  route/effort settings and concrete checks do that job. Keep scope tight without broad ownership framing that invites
  unrequested refactors; when you catch yourself working out the answer, stop and hand over the question (planning is a
  Lead's job).
- **What it can't see:** decisions already made, where the work is (folder, branch, base or pin), what was ruled out,
  and which non-obvious documents, required checks and project skills matter — calibrated so a cold or weaker recipient
  is not left guessing. Point to files and docs instead of copying repo overviews or transcripts; put requirements
  shared across children in `plan.md`. Give reviewers clean context — pin, author families, requirements, standards and
  checks without author reasoning (`core/verification.md` § Independent review). Mark outputs you ran as *checked* and
  everything else as *lead*, your own diagnosis included; when the work builds on an existing path, ask for one run
  that proves the path before anything is built on it. When a limit or an earlier "that won't work" makes the work
  bigger, find who set it first (`core/workflows.md` § Build, step 1).
- **Limits:** only real boundaries this task could run into, each with its reason: approvals (`AGENTS.md` § Authority),
  secrets or private data within reach, things shared with others (test sites, forms, data, checkouts) and what breaks
  for them, where delivery stops. State each once in plain words; prefer scoped gates ("ask before deleting X") over
  stacked `never` bans, and name what needs no approval so literal models do not pile up caution (a worker in its own
  worktree works freely on that branch; a reviewer leaves tracked files unchanged; siblings sharing a folder write only
  their own report). Name the user only for limits they set, and strip private data on uncleared routes. For builds
  (unless project docs cover it), include the scope rule (`core/workflows.md` § Build, step 2): update instruction
  files the change makes wrong, allow a small fix the change needs to work or keep existing checks passing (say so in
  the report; never loosen a test or cross a limit in the brief), and report unrelated problems instead of fixing them.
- **Return:** `launch` § The report block.

Before sending, trim noise, repeated rules and steps the recipient can work out from the repo — never useful context,
a real limit, a required check or a fact a cold recipient would miss.

### Example

```
# Stop duplicate invoices when a payment event is retried

Task `2026-03-14-dup-invoices`, slug `lead`, role `lead`.

The shop's owner says some customers got two invoices for one order: "it's embarrassing, please make sure nobody is
billed twice". Find the cause in the billing service and fix it.

**Done when** replaying any payment event leaves exactly one invoice, the project's checks pass on your branch, and your
reviewer's findings are settled.

**What you can't see from here**
- You have your own worktree cut from `main` at `4e1c2ab`; commit and run checks freely on that branch.
- *Checked:* 14 orders have two invoices, all since the provider began retrying on 2 March (`report-invest.md` beside
  this file has the query).
- *Lead:* the handler may record the event id only after it writes the invoice.

**Limits**
- Ask before modifying existing invoices: they are legal records and the owner decides about them.
- Stop at the local branch, because merging deploys to production.
- If the change makes `AGENTS.md` wrong, update it too. A small fix your change needs to work or keep existing checks
  passing is in scope (say so in the report; never loosen a test or cross a limit above); report unrelated problems
  instead of fixing them.

<the report block>
```

## Handoffs and checkpoints

Keep `plan.md`, `brief-<slug>.md` and `report-<slug>.md` in the task folder `local/work/<id>/` (or staging folder
when the session lacks vault clearance). Save a follow-up there as `brief-<slug>-r<n>.md` before sending it. The short
wake message carries outcome, evidence pointer and what is needed; full detail lives in `report-<slug>.md`.

Bound work to a checkable slice. Before context fills or after a compaction when diagnosis and intended edit are no
longer crystal clear, save a checkpoint on disk in the task folder (exact paths, symbols, commit/dirty state, raw error
output, confirmed diagnosis, intended edit and verification check) and hand off for a fresh restart rather than looping
through chained compactions.
