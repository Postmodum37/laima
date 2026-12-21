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

Before choosing any harness, model or effort — whether launching a worker, proposing a preview, or letting a Lead or
worker spawn children/helpers:
1. Check `local/Laima/setup.md` § Roles (step row, else role row) and filter candidates by `AGENTS.md` § Authority,
   project pins, required tools/modalities, review independence and budget.
2. Read `docs/model-routing.md` and the dated snapshot it links (`docs/model-routing-2026-12.md`) for the remaining
   candidates at the actual effort they will run, then pick the route that fits difficulty, tools and latency at the
   lowest total cost through verification — not habit or last launch.
3. Pass `docs/model-routing.md` and its dated snapshot by readable path (and quote the eligible routes and limits) in
   **every brief** (`launch` § The report block) so Leads and workers apply the same routing guidelines when spawning
   children or helpers.

## Writing a brief

A recipient loads its project and global rules, not Laima's. Write for a cold start with only what changes the work:

- **Outcome:** task id, slug, role, wanted result, and observable Done when. Brief the result, not a prescribed step
  list; mark your own guesses or prior findings as *lead* to verify, and directly verified outputs as *checked*.
- **User's words:** quote decisive limits, exclusions or preferences verbatim (strip private data on uncleared routes).
- **Ground:** working directory, branch, base/pin, and shipping rules if project docs omit them. Point to earlier
  reports or commits by path rather than pasting transcripts.
- **Boundary and authority:** quote applicable grants and where authority stops. For builds, state that updating the
  project's `AGENTS.md` / instruction file for structure, commands, conventions or invariants the change alters is in
  scope; unrelated discoveries are reported, not fixed.
- **Proof and skills:** required checks, project skills/gates by name, and non-autoloaded rule files by path.
- **Routes and return:** eligible routes/limits + `docs/model-routing.md` paths, and `launch` § The report block.

## Handoffs and checkpoints

Keep briefs, plans, reports and numbered messages (`message-<slug>-r<n>.md`) in the task folder `local/work/<id>/` (or
staging folder when the session lacks vault clearance). Short message holds outcome, evidence pointer and what is
needed; detail lives in `report-<slug>.md`.

Bound work to a checkable slice. Before context fills or after a compaction when diagnosis and intended edit are no
longer crystal clear, save a checkpoint on disk in the task folder (exact paths, symbols, commit/dirty state, raw error
output, confirmed diagnosis, intended edit and verification check) and hand off for a fresh restart rather than looping
through chained compactions.
