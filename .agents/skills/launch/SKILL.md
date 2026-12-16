---
name: launch
description: Use when a workflow step needs a worker session started, when a closed session must be resumed from its id, or when the user asks you to track a session they started (adopt).
---

# Launch

For coordinator launches create the record first (`local/work/AGENTS.md`). A bounded observer uses only the
delegated steps and recipient (root session entry); leave record and log updates to the coordinator.

## Steps

1. **Read the ground:** check the active step in `workflows/<workflow>.md` against the record's Done when, Decisions and
   applicable grant. Where the workflow allows a Lead, this is where Lead or solo is decided: a direct role for
   single-track work one session carries to a verified result (a bounded fix, one investigation, a serialized
   single-operator release); a phase Lead when the step needs integration of several pieces, fan-out (including
   whenever you are about to launch two or more parallel workers for it yourself) or co-design across sessions. A mixed
   release's independent read-only checks count as a piece; production actions and approvals stay with the sole
   authorized actor. Record `Lead` or `solo` and the reason in the record's Decisions before launch. Read
   `roles/<role>.md` (user files under `local/Laima/`); for a Lead use
   [Lead briefs](reference.md#lead-briefs-and-their-children). Check `local/Laima/projects/registry.md` and the note
   (`project: none`: step 2), project and ancestor instructions, globals (adapter § Instruction files it loads),
   `local/Laima/user.md` § Their rules, `local/Laima/setup.md` § Tools found and § Which harness, model and effort
   below. Done when the folder exists and you know the route, reason, workspace, skills, commands and gates for edits,
   tests, review, commits, PRs and issues. For a builder or Build Lead, settle Build step 3's review route and delivery
   authority (including any merge grant) before launch.
2. **Prepare the workspace.**
   - **Task folder:** `<task folders>/<task-id>/` (`local/Laima/setup.md` § Workspaces) holds briefs, reports/
     messages and plans only. `project: none` starts on the adapter's supervised route in the workspace § Workspaces
     registers over the task folders, its brief naming the task folder; with none registered, in the task folder.
   - **Builder or Build Lead:** follow project instructions, user rules and project note § Workspaces (in place,
     branch or worktree, concurrency). The worker sets it up and reports it unless the note puts that
     on you. One task changes a folder at a time; when no rule gives separate places or none is free, see
     [`reference.md`](reference.md#the-builders-place).
   - **Read-only steps:** use the project folder or review checkout; put notes, plans and reports in the task
     folder. Work under review checked out nowhere gets a copy
     ([`reference.md`](reference.md#the-builders-place)).

   Done when the task folder exists, the brief says where changes happen (or the worker sets it up), and any
   detached reviewer copy has its path and pin in the record.
3. **Write the brief** to `<task folder>/brief-<role>.md` (§ The brief); number repeats including
   replacement/resume. Stem after `brief-` names message files (item 8). Done when § The brief checks hold and
   `LC_ALL=C grep -n '[^ -~]' <brief-file> | LC_ALL=C cat -v` shows no unintended non-ASCII (Rex `❯`/`›` expected).
4. **Start the session:** run multiplexer adapter § Start a task session with argv from harness adapter § Launch
   with a brief plus step 1 launch flags for this harness (e.g. a second folder, on resume too), placed where
   that adapter says (after the binary if unspecified). Use configured access unless overridden or restricted.
   Read-only authority limits actions, not sandbox settings; planning never grants implementation.
   Naming/collisions/grouping/tagging/folder: [`reference.md`](reference.md#starting-a-session-naming-and-grouping);
   trust-prompt/typed-only first command: [`reference.md`](reference.md#deferred-brief-and-typed-first-launches).
   Done when the session is started under its task name/tag where intended; step 6 verifies placement/flags.
5. **Record it** on return: Timeline line with role, address, harness, model, effort, mode, flags, folder, report
   recipient (Codex queue: its UUID), report/message paths, a terminal-tab start's fallback reason and a Lead's live
   headroom reading (or its exemption). Set `worktree` once a task-only place exists and `branch`
   when applicable; log `launched` with model, effort and why that row. Add session id (adapter § Session id) to
   `sessions` and Timeline once known (`id pending` until step 6 if minted at first turn), then run
   `.agents/skills/wrap-up/scripts/check-vault --record <record file>` and fix errors before advancing. Done when
   record, log and check pass.
6. **See it working:** read the worker's screen (multiplexer adapter § Read a session); surface questions per
   `AGENTS.md` § Authority and harness adapter § Gotchas. Verify directory, flags and brief receipt per
   [`reference.md`](reference.md#verifying-placement-and-receipt-at-startup). Done when checks pass and any
   `id pending` is resolved, recorded and re-checked with `check-vault` (closed records reject leftover `id pending`).
   Record unverified checks; log a failed start as `failed` in log and record.
7. **Go on.** The worker reports by message (multiplexer adapter § How you learn a session finished), sent to its
   recipient or published as a numbered file. End your turn or continue other work; never foreground-wait (a
   background wait only where that adapter gives your harness one). Collect published messages at turn start, on
   a wake and after compaction ([`reference.md`](reference.md#collect-published-reports)); missing/recovered/
   corrected reports follow [`reference.md`](reference.md#collecting-recovering-and-correcting-reports).
   At routine session checks, request a checkpoint if the worker has reached its bound. For a `blocked`
   report at that bound, follow [Checkpoint restart](reference.md#checkpoint-restart) instead of resume. Done when
   the report is verified against the record and recorded before advancing, or the correction's receipt is verified.

## Which harness, model and effort

`local/Laima/setup.md` § Roles defines each role/step row, usual/raised cells (`Raise when`), fallback order and
`Today's rule`.

1. **Eligibility first:** take the matching step row, else the role row. Check every candidate (children and
   fallbacks too) against `AGENTS.md` § Authority, project rules, `roles/<role>.md` § Suited to, independence from
   actual authors, provider limits and item 2's budget. For an explicitly requested effort, verify before selection
   that the exact harness, host and model deliver it as an effective effort — not just an accepted flag, lower-bucket
   alias or echoed label; hold and ask if unsupported, mapped lower or unverified. Apply setup § Roles'
   `Costliest models / efforts` guard. Costly routes need user consent for this use. Honor matching grants and
   user-confirmed cells within that guard; inference, listing, rank, effort or headroom alone grants none. For
   conflicts or no route: [When a row does not hold](reference.md#when-a-row-does-not-hold).
2. **Budget:** before paid-pool or `xhigh`/`max` launches check live headroom (native usage, else harness
   § Remaining usage), including before switching pools. Skip the manual spend check only for a route the
   user explicitly exempts in setup § Roles. The exemption does not authorize another route or override a provider
   limit. Never commit scarce capacity on missing or stale data.
3. **Rank eligible routes:** user's pick, unexpired `Today's rule`, project pin, raised cell if applicable and
   filled, usual cell. Prefer free capacity within a choice. A model alone takes the tier-derived effort capped at
   its max; a harness alone takes its one eligible route for the tier; an effort alone applies to the tier's route
   only when item 1 verifies effective support on that exact route (else hold and ask — never cap an explicit pick
   like a tier-derived effort). If several fit, ask for the full choice. For a short pool use
   [fallback](reference.md#fallback-when-a-pool-runs-short).
4. **Visibility:** give row and reason at plan approval and in `launched`; recommend better value when warranted.
   When comparing providers or modalities, translating effort levels across harnesses, or checking whether a
   better-value route or fallback fits a role, read `docs/model-routing.md`.

## The brief

The worker loads project/global rules and nothing of Laima's; the brief adds the task and what it cannot load, once
(extended examples: [`reference.md`](reference.md#brief-writing-craft-and-verification-details)).

1. **Outcome:** task id, role, the result wanted and why, and a done condition facts can show. Brief the result, not
   your route to it: your own diagnosis, fix or expected figures go in item 3 as *lead* for the worker to test.
2. **The ask:** user's words where short, then work items as outcomes, each with its done condition. For code changes,
   name the caller that needs the change and what it still relies on. Only the user's words or a recorded decision
   settle a requirement; behavior an earlier brief or code written to it chose is a suggestion the worker may change,
   and an open choice among such behaviors that the user owns goes in item 4. Separate settled requirements from
   suggestions, scope each constraint to its operation, brief rework against the target branch's latest goal, and keep
   unverified guesses out of settled shapes. Say what is out of scope: the worker reports what it finds outside its work
   items rather than changing it, and you decide whether it joins the task. Do not turn unrelated discoveries into
   fixes, approval gates or extra review rounds; report them. Still run required checks and investigate evidence the
   requested result is wrong. For a conversational session, see
   [`reference.md`](reference.md#brief-writing-craft-and-verification-details).
3. **Ground:** working directory, VCS branch, starting commit; how changes are made/shipped if project docs omit it;
   known facts marked *checked* (ran/printed for this brief) or *lead* (unverified report or inference). Check what the
   brief rests on, not the answer the worker is there to find. A mechanism, flag or cap set as a requirement is
   *checked* against the file or help; else brief the outcome and mark the mechanism *lead*. The brief stands alone:
   state what is decided, done and verified and what is open, so no earlier brief, transcript or report is needed to
   know the task or its authority. Point to those as evidence by path or commit, never for a decision or grant, and
   name the ones superseded. An answer whose question cannot be recovered (a bare "Yes") settles nothing. Where
   layer choice matters, point to entry point/precedent and what to trace; leave unchecked answers open. Where a
   schedule time, live precondition or status/exit-code rule is in play, ground the host timezone (`date` on that host),
   live precondition state, and every named status/exit state.
4. **Decisions and authority:** the worker decides its method, order, tools, checks and the implementation choices
   within the outcome, tests the assumptions they rest on and reports what it chose, without asking first; never brief
   it to ask before each step. Name each choice the record leaves to the user (visible behavior, public names, outside
   commitments) that the work may meet, and whether the worker stops on it or works around it and reports; one that
   blocks the start goes to the user before launch. Then the real boundaries: what the role may change. A silent
   recipient or a tool's timeout releases none. Quote any applicable recorded decision, rule or standing grant with
   source (actor, action, effect, target/stage); conditions, carry-over and outward proposals per
   [`reference.md`](reference.md#brief-writing-craft-and-verification-details). Unsettled caller-contract policy
   to its owner. Carry only this step's stops: where to wait, who can release it, on what condition and who acts next.
   Give each worker a bound: prepare a checkpoint near 80 model turns; stop by 100 or before 250k context tokens,
   whichever comes first (earlier for a tighter brief or window). Use available counters. Without them, name a
   checkable slice: stop at its end or on a repeated failure without new evidence. If unfinished at the bound,
   report `blocked` with the reason and [checkpoint evidence](reference.md#checkpoint-restart), then stop.
5. **Evidence:** the proof this step owes before handoff. Name commands only for required gates; pick a check a
   plausible wrong solution fails (next request after a fix, existing caller for a feature). For review name the
   behavior to compare with base; for simple changes the done condition suffices.
6. **Role extras:** carry the applicable "In the brief" and "Hands back" into these sections.
7. **Their own way:** skills/gates from step 1 this task uses, by name, and any rule the worker will not load
   itself, per [`reference.md`](reference.md#brief-writing-craft-and-verification-details) (project/global rules
   outrank this brief). Name a skill only if this harness can load it; else its file path.
8. **Report:** recipient is you, or the one the role's "In the brief" names. On a question-dialog route, a stop
   waiting on the user more than a few minutes defaults to done-and-stop (report + end turn), not a parked
   dialog; an adapter `ask` for a mid-task decision stays as that adapter gives it. Give assigned correspondents their
   [addressed exchange](reference.md#addressed-exchanges), including the way back. Fill block with task id, role,
   absolute task folder, report path, message stem (`message-` plus brief stem, step 3). Fill delivery from the
   **recipient's** multiplexer adapter § How you learn a session finished (literal address, terminal guard; for a
   Codex queue its UUID/send command, [codex.md](../../../adapters/harnesses/codex.md#how-a-worker-reports-back)).
   Pane checks only for a terminal-identified recipient. Choose only the applicable preparation:

   - **Send** (e.g. Orca mail): write the short body directly to `<task folder>/<message stem>-r<n>.md` and use
     that file unchanged in the adapter's send. Native question: include the reference in the question text and
     reply by native id. A body file is not a receipt.
   - **Publish** (only where the adapter calls for it): copy the
     [publication instructions](reference.md#publish-a-handoff); use the final path in any wake command.

```
When done, blocked, or needing a decision: first write your full report to <report file> (add to it when it
exists). Use the numbered filename as the reference: <message stem>-r1.md, then -r2.md and so on. Record that
reference in the full report, short message and any reply or recovery. Keep the numbered short message as the head.
In <report file>, give each handoff its own section titled `## <message stem>-r<n>.md`, linking its basis sections
and any child dispositions, so recipients jump straight to it and verify primary evidence without rereading earlier
handoffs. Prepare the message with your file tool (or a literal, non-interpolated write on a bash-only harness):
<preparation for this route>
<delivery instructions, including the adapter's recovery on refusal or uncertain submission>
The message:
    [report <task-id> <role>] done | blocked | question
    <what you did or found, in at most five lines>
    Evidence: <handoff reference; commands and results; change location; absolute report path>
    Needs: <the decision or input you need, or "nothing">
Send or publish one complete message per handoff and no progress updates. On uncertainty record the error in
your full report; don't repeat the send unless confirmed not sent or the adapter provides an idempotent retry.
End your turn. <Single worker: "Start no other agent sessions; the subagents of your own harness, such as a
review skill's, are not sessions." Lead: replace with the child envelope of `roles/lead.md` § In the brief, or the
named constraint withholding children.>
```

## Resume a closed session

To resume a closed session from its recorded id, follow
[`.agents/skills/launch/reference.md`](reference.md#resume-a-closed-session).

## Adopt a session the user started

To track a session the user started themselves, follow
[`.agents/skills/launch/reference.md`](reference.md#adopt-a-session-the-user-started).

Verified: 2026-12-17, OMP 19.7.0 (meta/muse-ember-1.1) on Orca 1.4.311: steps 1 and 3 replayed before/after on a bounded fix, a conflicting-evidence investigation and a checkpoint replacement; Claude Code 2.1.349 (folder-workspace start, held `ask`); Codex 0.178.0 on Herdr hc 0.1.23. Not yet run: unrun cases in cases.md.
