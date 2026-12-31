---
name: launch
description: Use when a task needs a worker, Lead or reviewer session started, when a closed session must be resumed from its id, or when the user asks you to track a session they started (adopt).
---

# Launch

Create the task record first (`.agents/skills/wrap-up/scripts/task open`). A Lead launching children follows these steps with itself as
recipient and its staging or task folder as the record's place: `plan.md` holds each child's card, address, session id,
branch and state, `report-lead.md` summarizes them, and steps 4–7 skip `log-event` and `check-vault`, which only Primary
runs.

## Steps

1. **Read ground and pick route:** check the workflow (`core/workflows.md`), record Done when, Decisions and
   grants, pick the task's one session, worker or Lead (`core/delegation.md` § Roles), check project registry/note and
   instructions, and pick route by `docs/model-routing.md` § Decision order, headroom check included (settle review
   route and delivery authority for builds). Pause with choices where `core/delegation.md` § Preview before launching
   asks for it.
   Done when the task folder exists, role, route, workspace, skills and gates are settled, and any waiting preview is
   approved.
2. **Prepare workspace:**
   - **Task folder:** `local/work/<task-id>/` holds record, plans, briefs and reports.
   - **Staging folder:** `<staging>/<task-id>/` (`local/Laima/setup.md` § Workspaces) for `project: none` or a session
     whose harness cannot write to the task folder; copy arriving files into the task folder in step 7.
   - **Changes:** follow project rules/note § Workspaces (in place, branch or worktree); one task changes a folder at a
     time (cold-path copies: [`reference.md`](reference.md#recovery-and-workspaces)).
   Done when the task (and any staging) folder exists and the workspace location is settled.
3. **Write the brief** (`core/delegation.md` § Writing a brief) to `brief-<slug>.md` with a task-unique slug (`work`,
   `lead`, `fast`, `review`, suffixed on repeats), naming `report-<slug>.md`, and ending with § The report block.
   Done when it asks for one result and a cold reader can start and stop at the right boundary from it alone.
4. **Start the session, card first:** log the card and start in one command, so that nothing starts without a card and a
   failed start does not stay logged as running:

   ```sh
   set -o pipefail; L=.agents/skills/wrap-up/scripts/log-event
   $L <task-id> launched '<role> on <model effort>, not <other model>: <why>; <what it brings back and will ask>' \
     && { <start command> || { $L <task-id> failed 'start: <slug>'; false; }; }
   ```

   This launch card is the user's preview: Primary shows it in its next message, a Lead keeps its children's in
   `plan.md`. `<other model>` is the nearest eligible one, and `<why>` is what rules it out for this job. A Lead's card
   adds what it starts (`starts its own reviewer on <model>`, or `starts nobody: <why>`); a second session for the same
   task today adds `again: <why>`.

   The start command is multiplexer adapter § Start a task session with argv from harness adapter § Launch with a brief
   (unless the multiplexer adapter says it builds argv or supplies session ids directly). Name it `<task-slug>-<slug>`:
   the task id without its date, then the brief's slug; the adapter's section says which fields carry the two parts.
   Place it as that section says, so that the user sees it, and whose child it is, without searching. When the harness
   needs a folder-trust prompt or typed input before it can take a brief: [`reference.md`](reference.md#deferred-brief).
   Done when the session is started under its task name/tag and its card is shown, or in the Lead's `plan.md`.
5. **Record it:** add Timeline line `- <time> <slug> launched (<role>, <address>, <harness>, <model>, <effort>,
   <folder>, <report>)`, update `sessions` (use `id pending` if minted at first turn) and set `branch` or `worktree`
   when applicable. Run `.agents/skills/wrap-up/scripts/check-vault --record <record file>` and fix errors before moving
   on.
   Done when record and check pass.
6. **Verify startup:** where the multiplexer adapter calls its start receipt enough, check only that, in the start
   command itself, and leave `id pending` until the report arrives. Else read the worker's screen (multiplexer adapter
   § Read a session), surface dialogs per `AGENTS.md` § Authority, confirm directory/flags/brief receipt, resolve any
   `id pending` via the multiplexer adapter if it supplies session ids directly, else harness adapter § Session id
   (never a dispatch or terminal address), and re-run step 5's `check-vault`. Log a failed start as `failed`. Done when
   startup is verified.
7. **Go on and collect:** end your turn or work on other tasks (never poll). On wake, turn start or compaction, check
   task and staging folders for new or updated `report-*.md`, verify arriving reports against live evidence
   (`core/verification.md`), record handoffs on Timeline and today's log, and copy staged reports into the task folder
   (`local/work/AGENTS.md` § The task folder, staged copies). Recovery:
   [`reference.md`](reference.md#recovery-and-workspaces).
   Done when arrivals are verified and recorded.

## The report block

End the brief with these lines, using absolute paths:

1. The recipient multiplexer adapter's return line (§ How you learn a session finished), with `<report file>` filled in
   and stating that the report is written when done, blocked or needing a decision (if the adapter's line omits that).
   Add "On a follow-up, append a dated section to the report." When that adapter calls for a short report without giving
   its form, add "Send one message per handoff and end your turn." and:

```
[report <task-id> <slug>] done | blocked | question
<what you did or found, in at most five lines>
Evidence: <commands and results; change location; absolute report path>
Needs: <decision or input needed, or "nothing">
```

2. By the session's role:
   - **Every session:** "Helpers stay on this session's own route unless this brief gives them another, at high effort
     or lower, and never stand in for the independent review. An agent file can set a higher effort: pass yours in the
     call or, in Codex, where the file wins, take an agent that sets none. Say in the report how many ran, on which
     model and effort."
   - **Worker, fast worker, reviewer:** "Start no other agent sessions."
   - **Lead:** "Before you build, send your approach in at most ten lines: what you'll do, leave out or do differently
     from this brief, and which sessions you'll start on which model. Go on without waiting. Do the work yourself, start
     what has to be separate, such as the independent reviewer, and bring back one result. If you start nobody, say why
     in one line."
   - **Lead, and any other session that may pick routes:** the routes and limits it may use, quoted once, then "Read
     `<docs/model-routing.md>` and your candidates in `<its dated snapshot>` before choosing a route. Give children the
     same limits, never wider, pass this routing instruction and both paths (copied to staging if needed) to any child
     or helper allowed to pick routes, and release children and remove their workspaces before you report." Copy both
     files into staging for a session that cannot read core.

## Resume or adopt

See [`reference.md`](reference.md#resume-or-adopt) to resume a closed session from its id or adopt a user-started
session.
