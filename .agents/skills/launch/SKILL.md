---
name: launch
description: Use when an action needs a worker, Lead or reviewer session started, when a closed session must be resumed from its id, or when the user asks you to track a session they started (adopt).
---

# Launch

For coordinator launches create the record first (`local/work/AGENTS.md`). A Lead launching its own children
follows these steps with itself as recipient and records them in its report, not in Primary's record. A bounded
observer uses only the delegated steps and recipient (root session entry); leave record and log updates to the
coordinator.

## Steps

1. **Read the ground:** check the active workflow step and its action (`actions/<action>.md`) against the record's Done
   when, Decisions and applicable grant. Before a task's first start, run `preview` when the user or
   `local/Laima/user.md` § Their rules asks for one and none of its skips applies; while the record holds an unanswered
   preview, start nothing for the task; once approved, launch what it shows. Choose solo worker or Lead by
   `guides/delegation.md` and record `Lead` or `solo` with the reason in Decisions before launch. Read `roles/<role>.md`
   and any layered file under `local/Laima/roles/`. Check `local/Laima/projects/registry.md` and the note (`project:
   none`: step 2), project and ancestor instructions, globals (adapter § Instruction files it loads),
   `local/Laima/user.md` § Their rules, `local/Laima/setup.md` § Tools found and § Which harness, model and effort
   below. For a change, settle its separate review route and delivery authority (including any merge grant) before
   launch. Done when the task folder exists and you know the route, reason, workspace, skills, commands and gates for
   edits, tests, review, commits, PRs and issues.
2. **Prepare the workspace.**
   - **Task folder:** `local/work/<task-id>/` holds the record, briefs, reports, messages and plans
     (`local/work/AGENTS.md` § The task folder). Name its paths only to a session whose provider, model and account
     you cleared for vault data (`AGENTS.md` § Authority, wall 2) and whose harness can write there.
   - **Staging folder:** `<staging folders>/<task-id>/` (`local/Laima/setup.md` § Workspaces), outside Laima, is
     where `project: none` starts, on the adapter's supervised route in the workspace § Workspaces registers over
     the staging folders (with none registered, in the staging folder). It also takes the brief, report and messages
     of a session not cleared for the task folder; copy each into the task folder when it arrives (step 7). An older
     flat record keeps all its briefs and reports there.
   - **A change (worker or Lead):** follow project instructions, user rules and project note § Workspaces (in place,
     branch or worktree, concurrency). The worker sets it up and reports it unless the note puts that on you. One
     task changes a folder at a time; when no rule gives separate places or none is free, see
     [`reference.md`](reference.md#the-builders-place).
   - **Read-only work:** use the project folder or review checkout; put notes, plans and reports in the task or
     staging folder. Work under review checked out nowhere gets a copy
     ([`reference.md`](reference.md#the-builders-place)).

   Done when the task and any staging folder exist, the brief says where changes happen (or the worker sets it up),
   and any detached reviewer copy has its path and pin in the record.
3. **Write the brief** by `guides/briefing.md` to `brief-<slug>.md` in the folder step 2 chose. The slug is unique
   within the task: the role's name word, plus a purpose or number for repeats, replacements and resumes (`work-api`,
   `review-2`). It names the report (`report-<slug>.md`) and messages (`message-<slug>-r<n>.md`). End the brief with
   § The report block. Done when a cold reader could start from the brief alone and
   `LC_ALL=C grep -n '[^ -~]' <brief-file> | LC_ALL=C cat -v` shows no unintended non-ASCII (Rex `❯`/`›` expected).
4. **Start the session:** run multiplexer adapter § Start a task session with argv from harness adapter § Launch
   with a brief plus step 1 launch flags for this harness (e.g. a second folder, on resume too), placed where
   that adapter says (after the binary if unspecified). Use configured access unless overridden or restricted.
   Read-only authority limits actions, not sandbox settings; planning never grants implementation.
   Pass model and effort explicitly every launch. Before dispatch write this
   start's single `Route` block in the record (preview block when previewed):
   literal `chosen` tokens, `Weighed` exact rows or `no-aa-row@<effort>` +
   `pilot=`/`nearest-aa=`, a `Dropped` constraint, or a carve-out. Installed
   `check-launch-route` denies missing/mismatched blocks pre-dispatch;
   `LAIMA_SKIP_ROUTE_CHECK="<reason>"` prefix breaks glass once.
   Naming/collisions/grouping/tagging/folder: [`reference.md`](reference.md#starting-a-session-naming-and-grouping);
   trust-prompt/typed-only first command: [`reference.md`](reference.md#deferred-brief-and-typed-first-launches).
   Done when the session is started under its task name/tag where intended; step 6 verifies placement/flags.
5. **Record it** on return: Timeline line `- <time> <slug> launched (<details>)` with role, address, harness,
   model, effort, mode, flags, folder, report recipient (Codex queue: its UUID; `primary-address` for
   [Report to Primary](reference.md#report-to-primary)), report path, message paths as
   `<folder>/message-<slug>-r<n>.md`, a terminal-tab start's fallback reason and a Lead's live headroom reading (or
   its exemption). Set `worktree` once a task-only place exists and `branch` when
   applicable; log `launched` with model, effort and why that row. Add session id (adapter § Session id) to
   `sessions` and Timeline once known (`id pending` until step 6 if minted at first turn), then run
   `.agents/skills/wrap-up/scripts/check-vault --record <record file> --launched <slug>` and fix errors before
   advancing: `undeclared-launch` means `pending` cannot read that line as this launch. Done when record, log and
   check pass.
6. **See it working:** read the worker's screen (multiplexer adapter § Read a session); surface questions per
   `AGENTS.md` § Authority and harness adapter § Gotchas. Verify directory, flags and brief receipt per
   [`reference.md`](reference.md#verifying-placement-and-receipt-at-startup). Done when checks pass and any
   `id pending` is resolved, recorded and re-checked with step 5's `check-vault` (closed records reject leftover
   `id pending`).
   Record unverified checks; log a failed start as `failed` in log and record.
7. **Go on.** The worker reports by message (multiplexer adapter § How you learn a session finished), sent to its
   recipient or published as a numbered file, and its wake starts your next turn. Arm the one background report wait
   that adapter gives your harness, if any, then end your turn or continue other work. Within a turn, a repeated status,
   screen or file check, a `sleep` loop or a turn wait on a session that will report is polling: it holds the user
   for news the wake brings anyway. "Tell me when it's done" is answered by that wake. An external wait that must be
   acted on sooner than your next orientation gets one watcher session (`guides/delegation.md`). As Primary, hold
   your report route and reconcile
   heads published while it changed ([Primary rollover](reference.md#primary-rollover)). Collect published messages
   at turn start, on a wake and after compaction ([`reference.md`](reference.md#collect-published-reports));
   missing/recovered/corrected reports follow
   [`reference.md`](reference.md#collecting-recovering-and-correcting-reports). At routine session checks, request a
   checkpoint if the worker has reached its bound. For a `blocked`
   report at that bound, follow [Checkpoint restart](reference.md#checkpoint-restart) instead of resume. Done when
   the report is verified against the record (`guides/verification.md`) and recorded, a staged report and message
   copied into the task folder (`local/work/AGENTS.md` § The task folder, staged copies), before advancing, or the
   correction's receipt is verified.

## Which harness, model and effort

`local/Laima/setup.md` § Roles defines each role/step row, usual/raised cells (`Raise when`), fallback order and
`Today's rule`. A cell holds one route or a pool of several. A Lead takes the pools its brief quotes as its rows,
and a session choosing a helper takes the pool its brief gives, or its own route where the brief gives none.

1. **Eligibility first:** take the matching step row, else the role row. Only a filled row is a route: an empty or
   missing row (a `lead` row included) leaves no candidate, so hold and ask rather than borrowing another role's row.
   Every route the row admits is a candidate. Check each (children and fallbacks too) against `AGENTS.md`
   § Authority, project rules, `roles/<role>.md` § Suited to, independence from actual authors, provider limits and
   item 2's budget, and drop one only for a constraint you can name: an unexplained shorter list is a preference,
   and it hides those routes from every session you brief. For an explicitly requested effort, verify before
   selection that the exact harness, host and model deliver it as an effective effort — not just an accepted flag,
   lower-bucket alias or echoed label; hold and ask if unsupported, mapped lower or unverified. Apply setup § Roles'
   `Costliest models / efforts` guard. Costly routes need user consent for this use. Honor matching grants and
   user-confirmed cells within that guard; inference, listing, rank, effort or headroom alone grants none. For
   conflicts or no route: [When a row does not hold](reference.md#when-a-row-does-not-hold).
2. **Budget:** before paid-pool or `xhigh`/`max` launches check live headroom (native usage, else harness
   § Remaining usage), including before switching pools. Skip the manual spend check only for a route the
   user explicitly exempts in setup § Roles. The exemption does not authorize another route or override a provider
   limit. Never commit scarce capacity on missing or stale data.
3. **Choose among eligible routes:** the user's pick, an unexpired `Today's rule` or a project pin decides, in that
   order; otherwise the raised cell if applicable and filled, else the usual cell. Where that still leaves several
   routes, choose for this step rather than from habit or the last launch: before choosing, read
   [Choosing among eligible routes](../../../docs/model-routing.md#choosing-among-eligible-routes) and the comparison
   rows it names for those routes, then take the model and effort that meet the step's difficulty, tools and
   latency at the lowest total cost through verification. No eligible route outranks another unless the user or
   setup says so, and spare capacity never picks between routes. A model alone takes the tier-derived effort capped
   at its max; a harness alone takes its one eligible route for the tier; an effort alone applies to the tier's route
   only when item 1 verifies effective support on that exact route (else hold and ask — never cap an explicit pick
   like a tier-derived effort). Where the user picked only part of a route, fill the rest from that role's eligible
   row, and ask for the full choice if several routes fit that pick. For a short pool use
   [fallback](reference.md#fallback-when-a-pool-runs-short).
4. **Visibility:** give the row, the routes weighed, each with the comparison row you read for it (score and cost
   at that effort), the choice with its reason and each route dropped with its constraint, at plan approval and in
   `launched`; recommend better value when warranted. When translating effort
   levels across harnesses or proposing a change to a row, read `docs/model-routing.md`.

## The report block

The recipient is you, or the one the role's "In the brief" names (a Lead's children report to the Lead). On a
question-dialog route, a stop waiting on the user more than a few minutes defaults to done-and-stop (report + end
turn), not a parked dialog; an adapter `ask` for a mid-task decision stays as that adapter gives it. Give assigned
correspondents their [addressed exchange](reference.md#addressed-exchanges), including the way back. Fill the block
with task id, slug, absolute task or staging folder, report path and message stem (`message-<slug>`). Fill delivery
from the **recipient's** multiplexer adapter § How you learn a session finished (literal address, terminal guard;
for a Codex queue its UUID/send command, [codex.md](../../../adapters/harnesses/codex.md#how-a-worker-reports-back)).
Pane checks only for a terminal-identified recipient. Fill `<routing guide>` and `<comparison>` with absolute paths
this recipient can read: core's `docs/model-routing.md` and the dated comparison it links, or, when it cannot reach
core, copies of both files side by side in a folder it can read (its staging folder, else its task folder). Copy the
files whole, never comparison rows alone: the guide holds how to choose. Every brief carries them, since any
session may start a helper. The block's last paragraph is the whole rule a recipient needs and hands down: it
reads no `launch`, so the routes it may choose from and their limits must stand in its brief (`guides/briefing.md`,
Routes), and the paragraph itself grants no start.
Choose only the applicable preparation:

- **Send** (e.g. Orca mail): write the short body directly to `<task folder>/<message stem>-r<n>.md` and use
  that file unchanged in the adapter's send. Native question: include the reference in the question text and
  reply by native id. A body file is not a receipt.
- **Publish** (only where the adapter calls for it): copy the
  [publication instructions](reference.md#publish-a-handoff); use the final path in any wake command.
- **Report to Primary** (a sender reporting to you as Primary from the task folder): publish, then the route lookup
  in [`reference.md`](reference.md#report-to-primary) in place of the adapter's delivery.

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
    [report <task-id> <slug>] done | blocked | question
    <what you did or found, in at most five lines>
    Evidence: <handoff reference; commands and results; change location; absolute report path>
    Needs: <the decision or input you need, or "nothing">
Send or publish one complete message per handoff and no progress updates. On uncertainty record the error in
your full report; don't repeat the send unless confirmed not sent or the adapter provides an idempotent retry.
End your turn. <Worker, fast-worker, reviewer, advisor: "Start no other agent sessions; subagents of your own
harness for non-review work are not sessions." Lead: the child limits of `roles/lead.md` § In the brief, or
the named constraint withholding children.>
Before you choose a model or effort for any session, helper or subagent you start: choose only among the routes
this brief gives you for it, within every limit it states, or your own route where it gives none; and first read
<routing guide> § Choosing among eligible routes and your candidates' rows in <comparison>. This paragraph allows
no start that the lines above do not. Give whatever you start this whole paragraph, with its routes and limits
(never wider than yours) and both paths; where it cannot read those files, copy both whole, side by side, into a
folder it can read and give those paths instead.
```

## Resume a closed session

To resume a closed session from its recorded id, follow
[`.agents/skills/launch/reference.md`](reference.md#resume-a-closed-session).

## Adopt a session the user started

To track a session the user started themselves, follow
[`.agents/skills/launch/reference.md`](reference.md#adopt-a-session-the-user-started).

Verified: 2026-12-21, `check-launch-route` synthetic hook cases (Python 3.10; no live launch); 2026-12-17, OMP 19.7.0 (meta/muse-ember-1.1) on Orca 1.4.311: steps 1 and 3 replayed before/after on a bounded fix, a conflicting-evidence investigation and a checkpoint replacement; Claude Code 2.1.349 (folder-workspace start, held `ask`); Codex 0.178.0 on Herdr hc 0.1.23. Not yet run: a live installed-hook launch, action-first steps 1 and 3, the report block's slug stems and Report to Primary on a live launch; unrun cases in cases.md.
