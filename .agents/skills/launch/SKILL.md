---
name: launch
description: Use when a workflow step needs a worker session started, when a closed session must be resumed from its id, or when the user asks you to track a session they started (adopt).
---

# Launch

Starts one session for one step of one task. The task record exists first (`local/work/AGENTS.md`). Tool actions live
in `adapters/multiplexers/<multiplexer>.md` and `adapters/harnesses/<harness>.md` (`local/Laima/setup.md`); their
section names are used below.

## Steps

1. **Read the ground:** read `roles/<role>.md` (`local/Laima/roles/<role>.md` for user roles), the project's row in
   `local/Laima/projects/registry.md` and its note (`project: none` has neither and starts in its task folder), and
   the session row (§ Which harness, model and effort). Check what the project and user already provide: project
   instructions/skills, user global instructions/skills for that harness (harness adapter § Instruction files it
   loads), ancestor files above the session folder or checkout, `local/Laima/user.md` § Their rules and
   `local/Laima/setup.md` § Tools found. Note every skill, command, gate and rule for making/shipping changes, tests,
   review, commits, PRs or issues, and confirm the project folder exists. Done when you can name the folder, harness,
   model and effort with reason, where and how changes happen, and which project/user rules the brief will name.
2. **Prepare the workspace.**
   - **Task folder:** `<task folders>/<task-id>/` (`local/Laima/setup.md` § Workspaces) holds briefs, reports with
     their messages, and plans — nothing else.
   - **Builder's place for the change:** follows project instructions, user global rules and project note's
     § Workspaces (in place, branch or worktree, and concurrency). The builder sets it up itself and reports what it
     made; prepare it yourself only when the project note puts that on you. One task changes a folder at a time
     until a rule gives tasks separate places. When none says, or no place is free, see
     [`reference.md`](reference.md#the-builders-place).
   - **Other roles change nothing in the project:** they work in the project folder or worktree under review and write
     notes/reports in the task folder. Work under review checked out nowhere gets a copy
     ([`reference.md`](reference.md#the-builders-place)).

   Done when the task folder exists, the brief says where changes happen (or that the builder sets it up), and any
   detached reviewer copy has its path and pin in the task record.
3. **Write the brief** to `<task folder>/brief-<role>.md` (§ The brief); number repeat briefs/reports
   (`brief-<role>-2.md`, `report-<role>-2.md`), a replacement or resumed assignment included. The stem after `brief-`
   (with a second session's suffix, e.g. `reviewer-codex`) names its message files too (item 8). Done when § The brief
   checks hold and `LC_ALL=C grep -n '[^ -~]' <brief-file> | LC_ALL=C cat -v` shows no unintended non-ASCII characters
   (Rex's `❯`/`›` glyphs are expected).
4. **Start the session:** keep one task's workers together across harnesses. Reuse its live task workspace
   for each new role or resume, in a separately addressable tab or pane. Where the multiplexer groups by
   project or worktree instead, keep that layout and use the task tag; do not move a worker out of its
   required checkout just to group it. Start each role when its workflow step is ready, not to reserve a tab.
   Run multiplexer adapter § Start a task session with argv from harness adapter § Launch with
   a brief plus step 1 launch flags written for this harness (e.g. adding a second folder, on resume too), placed where
   the harness adapter says (after the binary if unspecified). Keep § Which harness, model and effort's
   mode/model/effort. Name it `<subject>-<name word>` (task id without date + role's name word; second session adds
   harness when different, e.g. `-review-codex`, else `-2`; live collisions add `-2` or next free number; drop trailing
   `<subject>` words to fit adapter limits/prefixes; no date, stays as set, since the tag carries the task id). Tag
   with task id and start in the place for the change or project folder (task folder for `project: none`; primary
   folder with others listed in the brief for multi-repo). If harness adapter § Launch with a brief says an initial
   prompt would run behind an unanswered trust prompt, or the step starts with a typed-only command, follow
   [`.agents/skills/launch/reference.md`](reference.md#deferred-brief-and-typed-first-launches).
5. **Record it** as soon as the start command returns: add a Timeline line with role, address, harness, model, effort,
   mode, added flags, starting folder, report recipient (full assigned thread UUID for a Codex queue) and the full
   paths of its report and message files. Set `worktree` once a task-only place exists (now if you made it, from
   the builder's report if it did) and `branch` when
   applicable; log `launched` in today's log with model, effort and why that row. Add session id (harness adapter
   § Session id) to `sessions` and that Timeline line once known. Done when both record and log show the session.
6. **See it working:** read the worker's screen (multiplexer adapter § Read a session). Surface any actual question
   under `AGENTS.md` § Authority and harness adapter § Gotchas. Compare the worker's live startup directory with the
   checkout or other location selected for this task. Receiving the brief does not prove correct placement. If the
   directories differ, don't count project context as loaded. Verify placement and required flags (live argv or
   effective behavior), and look for the new brief or instruction in the conversation or an acknowledgement,
   including after a typed first command. Keep startup and dependent steps pending until you see it took the
   instruction, even if status is empty, `done` or `working`. Done when these checks pass. Record any
   unverified check and log a failed start as `failed` in the log and record.
7. **Go on.** The worker reports by message (multiplexer adapter § How you learn a session finished), sent to its
   recipient or published as a numbered file. End your turn or continue other work; never foreground-wait (a background
   wait only where that adapter gives your harness one). Collect published messages at turn start, on a wake and after
   compaction ([`reference.md`](reference.md#collect-published-reports)). For a missing report, check the task folder's
   report file and read the screen for unresolved details. Apply the same recipient check to queued copies.
   On arrival or recovery, verify the worker and compare report number, status and content with the record.
   Record new reports before advancing (a published one right after its
   action); if already applied from file/message, record receipt and stay at the current step. A later question or
   result from the same worker can be new work. Where a native completion is required, a recovered report alone
   does not settle it: check the original dispatch before releasing the worker.
   When correcting an active brief, deliver the change by the worker's
   [addressed route](reference.md#addressed-exchanges) and verify its reply or action on the reference. It may already
   have read the file. If delivery must wait, record the correction and next safe opportunity. Hold dependent work
   until receipt.

## Which harness, model and effort

`local/Laima/setup.md` § Roles defines each role's row and any rows for one of its steps, with usual and raised cells
(`Raise when`), fallback order and `Today's rule`.

1. **Row and precedence:** name the role, the step and whether `Raise when` applies; take the step's row when one
   matches, otherwise the role's plain row. First match wins: user pick for this launch, `Today's rule`, project note
   pin, raised cell (when `Raise when` applies; blank means usual), usual cell. A named model without an effort takes
   the step's usual or raised effort, capped at the model's max. A harness named alone takes its one eligible route
   for the step and tier; with several, ask for the whole choice rather than mixing cells. Every candidate meets
   `roles/<role>.md` § Suited to (capability, tools reaching the target, a reviewer's other family where possible),
   project constraints, the user's consent for a costly route, and any review independence the setup requires,
   judged against the actual author of the plan or change, even after a fallback. For a step row whose condition
   does not hold, or a pick that conflicts with a required condition, see
   [`reference.md`](reference.md#when-a-row-does-not-hold).
2. **Usage check:** reuse today's latest `usage` line for that pool. Take and log a fresh reading (multiplexer native
   account-usage command if available, else harness adapter § Remaining usage) only when none exists today, it is
   hours old, several concurrent high-effort sessions launched since, or a session hit a limit; read a fallback pool
   before moving there.
3. **Fallback:** when the selected pool actually runs short (spend limit included), follow
   [`reference.md`](reference.md#fallback-when-a-pool-runs-short).
4. **Visibility:** state the row and reason in plan approvals and the `launched` log line. Recommend a stronger or
   cheaper row when warranted; the user's pick wins.

## The brief

The worker loads project and global rules and nothing of Laima's; the brief adds the task and what it cannot load,
once. For extended examples (character-exact checks, requirement vs suggestion framing, multi-step grant scoping), see
[`.agents/skills/launch/reference.md`](reference.md#brief-writing-craft-and-verification-details).

1. **Header:** task id, role, one-line outcome wanted, and why.
2. **The ask:** user's words where short, work items first, each with its done condition. For code changes, lead with
   the caller that needs the change, the module that owns the invariant and the closest working precedent, plus what
   the caller still relies on. Separate settled requirements from suggested implementations, keep unverified
   investigation guesses out of settled implementation shapes, scope constraints to the operation they govern, and for
   rework brief the latest goal against the target branch rather than the last edit. Say what is out of scope: the
   worker reports what it finds outside its work items rather than changing it, and you decide whether it joins the
   task. For a session briefed to talk the user through items in its tab, say what it pauses for (their decisions and
   what they ask to discuss); have it give each item with nothing for them to decide a line and carry on, and keep
   talking after a handoff mid-conversation rather than end its turn. Waiting on the user to move it along spends
   their attention on items that need none.
3. **Ground:** working directory, VCS branch and starting commit; how changes are made/shipped if project docs omit
   it; known facts marked *checked* (ran or printed while writing this brief, copied from output) or *lead* (unverified
   report). Where layer choice matters, point to the entry point or working precedent and what to trace; leave
   unchecked answers open.
4. **Authority:** what the role may change. Quote any applicable recorded decision, rule or standing project grant
   with source (actor, action, effect, target/stage). Put unsettled caller-contract policy to its owner; for open
   gates, name owner, held step and release condition. For standing grants, include conditions, exceptions and
   report-back, carry across resumes/updates, and check newer decisions before releasing. Hold outward proposals
   beyond the grant, send privately to the lead via item 8, and continue independent work.
5. **Evidence:** what must be shown before reporting done. Name a command only for required project gates. Pick a
   check a plausible wrong solution fails (e.g. next request after a fix, existing caller for a feature). Tell a
   reviewer which behavior to compare with base without supplying the builder's verdict; for simple changes, the done
   condition suffices.
6. **Role extras:** the role file's "In the brief" list.
7. **Their own way:** the skills and required gates from step 1 that this task uses, by name, and any rule the worker
   will not load itself (project and global rules outrank this brief). For a harness that stops at the repo root or
   does not lazy-load nested files (harness adapter § Instruction files it loads), explicitly name any parent-directory
   instruction file above the repo, any local overlay (such as `CLAUDE.local.md`, especially in a worktree or detached
   copy that omits gitignored files), and any affected subfolder's `AGENTS.md`. A rule it loads anyway needs no copy
   here. Name a skill only if this harness can load it; else give its file path.
8. **Report:** the recipient is you, or the one the role's "In the brief" names. Give assigned correspondents their
   [addressed exchange](reference.md#addressed-exchanges), including the way back. Fill the block with the task id,
   role, absolute task folder, report path and message stem (`message-` plus the brief stem from step 3).
   Fill the delivery instructions below from the **recipient's** multiplexer adapter § How you learn a session
   finished, including its literal address and any terminal guard. For the Codex queue, put the receiving
   conversation's [assigned UUID and send command](../../../adapters/harnesses/codex.md#how-a-worker-reports-back)
   in the brief. Include the pane checks only for a recipient identified by terminal.
   Choose only the applicable preparation:

   - **Send** (e.g. Orca mail): write the short body directly to `<task folder>/<message stem>-r<n>.md`.
     Use that file in the adapter's send; keep it unchanged for retries. For a native question include the reference
     in the question text and reply by native id. Do not collect a body file as a receipt.
   - **Publish** (only where the adapter calls for it):
     Copy the [publication instructions](reference.md#publish-a-handoff); use the final path in any wake command.

```
When you are done, blocked, or need a decision: first write your full report to <report file> (add to it
when it exists). Use the numbered filename as the reference: <message stem>-r1.md, then -r2.md and so on.
Record that exact reference in the full report, the short message and any reply or recovery. Prepare the message with your file tool:
<preparation for this route>
<delivery instructions, including the adapter's recovery on refusal or uncertain submission>
The message:
    [report <task-id> <role>] done | blocked | question
    <what you did or found, in at most five lines>
    Evidence: <handoff reference; commands and results; change location; absolute report path>
    Needs: <the decision or input you need, or "nothing">
Send or publish one complete message per handoff and no progress updates. On uncertainty record the error in
your full report; don't repeat the send unless confirmed not sent or the adapter provides an idempotent retry.
End your turn. Start no other agent sessions; the subagents of your own harness, such as a review skill's, are not sessions.
```

## Resume a closed session

To resume a closed session from its recorded id, follow
[`.agents/skills/launch/reference.md`](reference.md#resume-a-closed-session).

## Adopt a session the user started

To track a session the user started themselves, follow
[`.agents/skills/launch/reference.md`](reference.md#adopt-a-session-the-user-started).

Verified: 2026-12-09, Codex 0.175.0 and Claude Code 2.1.340 on Rex 1.0.1 (shared task workspace, daemon return and active correction). Earlier: agy 1.5.25 on Rex, Claude Code lead and Codex worker on Herdr. Not yet run: unrun cases in cases.md.
