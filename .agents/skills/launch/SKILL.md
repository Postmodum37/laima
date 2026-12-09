---
name: launch
description: Use when a workflow step needs a worker session started, when a closed session must be resumed from its id, or when the user asks you to track a session they started (adopt).
---

# Launch

One session, one step, one task. Task record exists first (`local/work/AGENTS.md`). Tool actions in
multiplexer/harness adapters (`local/Laima/setup.md`); section names below are theirs.

## Steps

1. **Read the ground:** read `roles/<role>.md` (`local/Laima/roles/<role>.md` for user roles), the project's row in
   `local/Laima/projects/registry.md` and its note (`project: none` has neither and starts in its task folder), and
   the session row (§ Which harness, model and effort). Check project/user provision: project instructions/skills,
   harness globals (adapter § Instruction files it loads), ancestor files, `local/Laima/user.md` § Their rules,
   `local/Laima/setup.md` § Tools found; note skills/commands/gates/rules for changes, tests, review, commits,
   PRs, issues; confirm the project folder exists. Done when folder, harness, model and effort are named with reason,
   where/how changes happen, and which project/user rules the brief will name.
2. **Prepare the workspace.**
   - **Task folder:** `<task folders>/<task-id>/` (`local/Laima/setup.md` § Workspaces) holds briefs, reports/
     messages and plans only.
   - **Builder's place:** follows project instructions, user rules and project note § Workspaces (in place, branch
     or worktree, concurrency). Builder sets it up and reports it; prepare it yourself only when the note puts that
     on you. One task changes a folder at a time until a rule gives separate places; when none says or no place is
     free, see [`reference.md`](reference.md#the-builders-place).
   - **Other roles change nothing in the project:** they work in the project folder or worktree under review and write
     notes/reports in the task folder. Work under review checked out nowhere gets a copy
     ([`reference.md`](reference.md#the-builders-place)).

   Done when the task folder exists, the brief says where changes happen (or that the builder sets it up), and any
   detached reviewer copy has its path and pin in the task record.
3. **Write the brief** to `<task folder>/brief-<role>.md` (§ The brief); number repeats (`brief-<role>-2.md`,
   `report-<role>-2.md`), replacement/resume included. Stem after `brief-` (second session suffix included)
   names message files (item 8). Done when § The brief checks hold and
   `LC_ALL=C grep -n '[^ -~]' <brief-file> | LC_ALL=C cat -v` shows no unintended non-ASCII (Rex `❯`/`›` expected).
4. **Start the session:** run multiplexer adapter § Start a task session with argv from harness adapter § Launch
   with a brief plus step 1 launch flags written for this harness (e.g. adding a second folder, on resume too),
   placed where that adapter says (after the binary if unspecified). Keep § Which harness, model and effort's
   mode/model/effort. For naming, collisions, grouping, tagging and starting folder, follow
   [`reference.md`](reference.md#starting-a-session-naming-and-grouping); for a trust-prompt or typed-only first
   command, [`reference.md`](reference.md#deferred-brief-and-typed-first-launches). Done when the session is
   started under its task name/tag in the intended place; step 6 verifies placement and flags.
5. **Record it** as soon as the start returns: Timeline line with role, address, harness, model, effort, mode,
   added flags, starting folder, report recipient (full assigned thread UUID for a Codex queue), report/message
   paths. Set `worktree` once a task-only place exists (now, or from builder's report) and `branch` when applicable;
   log `launched` with model, effort and why that row. Add session id (adapter § Session id) to `sessions` and
   the Timeline line once known. Done when record and log show the session.
6. **See it working:** read the worker's screen (multiplexer adapter § Read a session); surface any actual question
   under `AGENTS.md` § Authority and harness adapter § Gotchas. Verify startup directory, required flags, and
   that the worker took the brief/instruction per
   [`reference.md`](reference.md#verifying-placement-and-receipt-at-startup). Done when these checks pass.
   Record any unverified check; log a failed start as `failed` in log and record.
7. **Go on.** The worker reports by message (multiplexer adapter § How you learn a session finished), sent to its
   recipient or published as a numbered file. End your turn or continue other work; never foreground-wait (a
   background wait only where that adapter gives your harness one). Collect published messages at turn start, on
   a wake and after compaction ([`reference.md`](reference.md#collect-published-reports)). For missing, recovered
   or corrected reports, follow
   [`reference.md`](reference.md#collecting-recovering-and-correcting-reports). Done when the report is verified
   against the record and recorded before advancing, or the correction's receipt is verified.

## Which harness, model and effort

`local/Laima/setup.md` § Roles defines each role's row and any rows for one of its steps, with usual and raised cells
(`Raise when`), fallback order and `Today's rule`.

1. **Row and precedence:** name role, step and whether `Raise when` applies; take the step's row when one matches,
   otherwise the role's plain row. First match wins: user pick for this launch, `Today's rule`, project note pin,
   raised cell (when `Raise when` applies; blank means usual), usual cell. A named model without an effort takes
   the step's usual or raised effort, capped at the model's max. A harness named alone takes its one eligible
   route for the step and tier; with several, ask for the whole choice rather than mixing cells. Candidate
   conditions, a step row not holding, and conflicting required conditions:
   [`reference.md`](reference.md#when-a-row-does-not-hold).
2. **Usage check:** reuse today's latest `usage` line for that pool; take/log a fresh reading (multiplexer native
   account-usage if available, else adapter § Remaining usage) only when none today, hours old, several concurrent
   high-effort launches since, or a limit hit. Read a fallback pool before moving there.
3. **Fallback:** when the selected pool actually runs short (spend limit included), follow
   [`reference.md`](reference.md#fallback-when-a-pool-runs-short).
4. **Visibility:** state the row and reason in plan approvals and the `launched` log line. Recommend a stronger or
   cheaper row when warranted; the user's pick wins.

## The brief

The worker loads project/global rules and nothing of Laima's; the brief adds the task and what it cannot load, once.
Extended examples: [`reference.md`](reference.md#brief-writing-craft-and-verification-details).

1. **Header:** task id, role, one-line outcome wanted, and why.
2. **The ask:** user's words where short, work items first, each with its done condition. For code changes, lead with
   the caller that needs the change, the module that owns the invariant and the closest working precedent, plus what
   the caller still relies on. Separate settled requirements from suggested implementations, keep unverified
   investigation guesses out of settled implementation shapes, scope constraints to the operation they govern, and for
   rework brief the latest goal against the target branch rather than the last edit. Say what is out of scope: the
   worker reports what it finds outside its work items rather than changing it, and you decide whether it joins the
   task. For a conversational session, see [`reference.md`](reference.md#brief-writing-craft-and-verification-details).
3. **Ground:** working directory, VCS branch, starting commit; how changes are made/shipped if project docs omit it;
   known facts marked *checked* (ran/printed for this brief) or *lead* (unverified report). Where layer choice
   matters, point to entry point/precedent and what to trace; leave unchecked answers open.
4. **Authority:** what the role may change. Quote any applicable recorded decision, rule or standing grant with
   source (actor, action, effect, target/stage); standing-grant conditions, carry-over and outward proposals per
   [`reference.md`](reference.md#brief-writing-craft-and-verification-details). Put unsettled caller-contract
   policy to its owner; for open gates name owner, held step and release condition.
5. **Evidence:** what must be shown before reporting done. Name a command only for required project gates; pick a
   check a plausible wrong solution fails (e.g. next request after a fix, existing caller for a feature). Tell a
   reviewer which behavior to compare with base, without supplying the builder's verdict; for simple changes,
   the done condition suffices.
6. **Role extras:** the role file's "In the brief" list.
7. **Their own way:** the skills and required gates from step 1 that this task uses, by name, and any rule the worker
   will not load itself, per [`reference.md`](reference.md#brief-writing-craft-and-verification-details) (project
   and global rules outrank this brief). Name a skill only if this harness can load it; else give its file path.
8. **Report:** recipient is you, or the one the role's "In the brief" names. Give assigned correspondents their
   [addressed exchange](reference.md#addressed-exchanges), including the way back. Fill block with task id, role,
   absolute task folder, report path, message stem (`message-` plus brief stem, step 3). Fill delivery instructions
   from the **recipient's** multiplexer adapter § How you learn a session finished (literal address, terminal
   guard); for Codex queue put the assigned UUID/send command from
   [codex.md](../../../adapters/harnesses/codex.md#how-a-worker-reports-back) in brief. Pane checks only for a
   terminal-identified recipient. Choose only the applicable preparation:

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

Verified: 2026-12-09, Codex 0.175.0 and Claude Code 2.1.340 on Rex 1.0.1; earlier agy 1.5.25 on Rex. Not yet run: unrun cases in cases.md.
