# Delegation, roles and briefing

Read when choosing roles, routing models, previewing staffing, or writing a brief.

## Roles

- **Worker (`worker`, slug `work`):** owns one bounded result. Read-only for discovery, research and planning; writes
  in its assigned workspace for builds up to the stated delivery limit. Hands back result, checked evidence, changed
  paths/revision, open decisions and any held resources.
- **Fast worker (`fast-worker`, slug `fast`):** mechanical slices or objective checks (inventories, uniform edits,
  watchers). Returns coverage, observed result and exceptions; escalates ambiguity.
- **Task Lead (`lead`, slug `lead`):** owns multi-step execution, integration, or fan-out (use a Lead whenever you
  would launch two or more parallel workers). Reads core and brief-named `local/` pointers cleared for its provider;
  launches children on the eligible pools quoted in its brief, verifies each handoff, cleans up children, and returns
  the integrated result, child summary and open decisions to Primary.
- **Reviewer (`reviewer`, slug `review`):** independent judgment of a pinned plan or change (`core/verification.md`).
  Read-only except task reports and PR drafts; never repairs code. Only posts PR drafts the user explicitly approved
  for that head.

**Solo vs Lead:** default to one `worker` (or `fast-worker`) for single-track work; a later review gate alone does not
need a Lead. Use a `lead` for parallel fan-out, cross-boundary integration or co-design. For an external wait (CI,
deploy) that must wake you before the next orientation, run one `fast-worker` watcher per target instead of polling
(check listings and open records first so nothing watches twice).

## Preview before launching

Show a short one-screen preview and wait for approval before starting any session when the user asks how you would
split or staff a task, or when `local/Laima/user.md` asks for a preview. Skip it when the user says to start now,
names the staffing, or during an incident.

Include: outcome and boundary, user's key constraints, one row per session (role, harness/model/effort and why,
parallel/sequential order, brief summary), solo alternative if proposing parallel sessions, deliverables, and outward
steps with their grant or approval gate. Record the preview as an open question in the task record (`needs_user`, log
`asked`). On approval, launch what was approved; if route, split, scope or authority materially changes, ask again.

## Model routing (mandatory for Primary and every spawned session)

Before choosing any harness, model or effort — for a launch, a preview, or the children and helpers a Lead or worker
spawns — follow `docs/model-routing.md` § Decision order. Pass that guide and the dated snapshot linked from it by
readable path in **every brief**, with the eligible routes and limits quoted (`launch` § The report block), so spawned
sessions route the same way.

## Writing a brief

A recipient loads its project and global rules, not Laima's. Write for a cold start with only what changes the work:

- **Outcome:** task id, slug, role, wanted result, and observable Done when. Brief the result, not a prescribed step
  list or mechanism; mark your own guesses or prior findings as *lead* to verify, and directly verified outputs as
  *checked*.
- **Inherited limits:** when a limit or an earlier "that won't work" is what makes the work bigger, find where it is set
  and who owns it before briefing around it. If changing it there is simpler, brief that, or put the choice to the user
  when the owner must agree.
- **User's words:** quote decisive limits, exclusions or preferences verbatim (strip private data on uncleared routes).
- **Ground:** working directory, branch, base/pin, and shipping rules if project docs omit them. Point to earlier
  reports or commits by path rather than pasting transcripts.
- **Boundary and authority:** quote applicable grants and where authority stops. For builds, state that updating the
  project's `AGENTS.md` / instruction file for structure, commands, conventions or invariants the change alters is in
  scope; unrelated discoveries are reported, not fixed.
- **Proof and skills:** required checks, project skills/gates by name, and non-autoloaded rule files by path.
- **Routes and return:** eligible routes/limits + `docs/model-routing.md` paths, and `launch` § The report block.

## Handoffs and checkpoints

Keep `plan.md`, `brief-<slug>.md` and `report-<slug>.md` in the task folder `local/work/<id>/` (or staging folder
when the session lacks vault clearance). The short wake message carries outcome, evidence pointer and what is needed;
full detail lives in `report-<slug>.md`.

Bound work to a checkable slice. Before context fills or after a compaction when diagnosis and intended edit are no
longer crystal clear, save a checkpoint on disk in the task folder (exact paths, symbols, commit/dirty state, raw error
output, confirmed diagnosis, intended edit and verification check) and hand off for a fresh restart rather than looping
through chained compactions.
