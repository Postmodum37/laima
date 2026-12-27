---
name: launch
description: Use when a task needs a worker, Lead or reviewer session started, when a closed session must be resumed from its id, or when the user asks you to track a session they started (adopt).
---

# Launch

Create the task record first (`local/work/AGENTS.md`). A Lead launching children follows these steps with itself as
recipient and its staging or task folder as the record's place: `plan.md` holds each child's address, session id,
branch and state, `report-lead.md` summarizes them, and steps 5–7 skip `log-event` and `check-vault`, which only Primary
runs.

## Steps

1. **Read ground, pick route and preview:** check the workflow (`core/workflows.md`), record Done when, Decisions and
   grants, pick solo worker or Lead (`core/delegation.md`), check project registry/note and instructions, and pick
   route via § Model routing below (settle review route and delivery authority for builds). Show the preview — pausing
   with choices when required (`core/delegation.md` § Preview before launching).
   Done when the task folder exists, role, route, workspace, skills and gates are settled, and any waiting preview is
   approved.
2. **Prepare workspace:**
   - **Task folder:** `local/work/<task-id>/` holds record, plans, briefs and reports. Share its paths only with
     sessions cleared for vault data (`AGENTS.md` § Authority, wall 2) whose harness can write there.
   - **Staging folder:** `<staging>/<task-id>/` (`local/Laima/setup.md` § Workspaces) for `project: none` or sessions
     without vault clearance; copy arriving files into the task folder in step 7.
   - **Changes:** follow project rules/note § Workspaces (in place, branch or worktree); one task changes a folder at a
     time (cold-path copies: [`reference.md`](reference.md#recovery-and-workspaces)).
   Done when the task (and any staging) folder exists and the workspace location is settled.
3. **Write the brief** (`core/delegation.md` § Writing a brief) to `brief-<slug>.md` with a task-unique slug (`work`,
   `lead`, `fast`, `review`, suffixed on repeats), naming `report-<slug>.md`, and ending with § The report block.
   Done when a cold reader can start and stop at the right boundary from the brief alone.
4. **Start the session:** run multiplexer adapter § Start a task session with argv from harness adapter § Launch with a
   brief. Name it `<task-slug>-<slug>`: the task id without its date, then the brief's slug; the adapter's section says
   which fields carry the two parts. Group a task's sessions in the same space or workspace where the multiplexer
   supports it. When the harness needs a folder-trust prompt or typed input before it can take a brief:
   [`reference.md`](reference.md#deferred-brief).
   Done when the session is started under its task name/tag.
5. **Record it:** add Timeline line `- <time> <slug> launched (<role>, <address>, <harness>, <model>, <effort>,
   <folder>, <report>)`, update `sessions` (use `id pending` if minted at first turn), set `branch` or `worktree` when
   applicable, and log `launched` with model, effort and reason. Run
   `.agents/skills/wrap-up/scripts/check-vault --record <record file>` and fix errors before moving on.
   Done when record, log and check pass.
6. **Verify startup:** read the worker's screen (multiplexer adapter § Read a session), surface dialogs per `AGENTS.md`
   § Authority, confirm directory/flags/brief receipt, resolve any `id pending` via harness adapter § Session id (never
   a dispatch or terminal address) and re-run step 5's `check-vault`. Log a failed start as `failed`. Done when startup
   is verified.
7. **Go on and collect:** end your turn or work on other tasks (never poll). On wake, turn start or compaction, check
   task and staging folders for new or updated `report-*.md`, verify arriving reports against live evidence
   (`core/verification.md`), record handoffs on Timeline and today's log, and copy staged reports into the task folder
   (`local/work/AGENTS.md` § The task folder, staged copies). Recovery:
   [`reference.md`](reference.md#recovery-and-workspaces).
   Done when arrivals are verified and recorded.

## Model routing

Follow `docs/model-routing.md` § Decision order. Two steps belong to the launch itself:

- **Headroom:** before paid-pool or `xhigh`/`max` launches, check live headroom (skip only where setup explicitly
  exempts that route).
- **Record:** log the chosen route and reason in the record and `launched` event.

## The report block

Fill with task id, slug, absolute report path (`<report file>`), native recipient delivery from the recipient's
multiplexer adapter § How you learn a session finished, and — for sessions allowed to spawn children or other-route
helpers — readable absolute paths for `<routing guide>` (`docs/model-routing.md`) and `<comparison>` (the dated
snapshot linked from `docs/model-routing.md`; copy both whole into staging if the session cannot read core).

```
When done, blocked, or needing a decision: write your full report to <report file> (append a new dated section
for any follow-up handoff).
<delivery instructions from recipient multiplexer adapter § How you learn a session finished>
Short report format:
    [report <task-id> <slug>] done | blocked | question
    <what you did or found, in at most five lines>
    Evidence: <commands and results; change location; absolute report path>
    Needs: <decision or input needed, or "nothing">
Send one complete message per handoff and end your turn. <Worker/fast-worker/reviewer: "Start no other agent sessions;
own-harness subagents for non-review work are allowed." Lead: quote child limits and eligible pools.>
<Leaf sessions: use this line only and omit the routing paragraph below: "Helpers use this session's own route."
Sessions allowed to spawn children or other-route helpers:>
Model routing (mandatory): before choosing a model or effort for any session, child or helper you start, pick only from
the routes this brief allows (or your own route if none are given), and read <routing guide> and your candidates' rows
in <comparison> first. Pass this routing paragraph, your allowed routes/limits (never wider), and both paths into every
brief that may spawn children or other-route helpers (copy both files side by side if the recipient cannot read them);
give leaf briefs only "Helpers use this session's own route."
```

## Resume or adopt

See [`reference.md`](reference.md#resume-or-adopt) to resume a closed session from its id or adopt a user-started
session.
