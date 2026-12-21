---
name: launch
description: Use when an action needs a worker, Lead or reviewer session started, when a closed session must be resumed from its id, or when the user asks you to track a session they started (adopt).
---

# Launch

Create the task record first (`local/work/AGENTS.md`). A Lead launching children follows these steps with itself as
recipient and records them in its report instead of Primary's record.

## Steps

1. **Read ground and pick route:** check the workflow step (`core/workflows.md`), record Done when, Decisions and
   grants. Show a preview and wait if requested or required (`core/delegation.md` § Preview before launching). Choose
   solo worker or Lead (`core/delegation.md`), check project registry/note and project instructions, and select the
   harness, model and effort via § Model routing below (`docs/model-routing.md` + `local/Laima/setup.md`). Settle
   independent review route and delivery authority before launching a build.
   Done when the task folder exists and role, route, workspace, skills and gates are settled.
2. **Prepare workspace:**
   - **Task folder:** `local/work/<task-id>/` holds record, briefs, reports, messages and plans. Share its paths only
     with sessions cleared for vault data (`AGENTS.md` § Authority, wall 2) whose harness can write there.
   - **Staging folder:** `<staging>/<task-id>/` (`local/Laima/setup.md` § Workspaces) for `project: none` or sessions
     without vault clearance; copy arriving files into the task folder in step 7.
   - **Changes:** follow project rules/note § Workspaces (in place, branch or worktree); one task changes a folder at a
     time (cold-path copies: [`reference.md`](reference.md#recovery-workspaces-and-fallbacks)).
   Done when the task (and any staging) folder exists and the workspace location is settled.
3. **Write the brief** (`core/delegation.md` § Writing a brief) to `brief-<slug>.md` with a task-unique slug (`work`,
   `lead`, `fast`, `review`, suffixed on repeats), naming `report-<slug>.md` and `message-<slug>-r<n>.md`, and ending
   with § The report block (including the `docs/model-routing.md` paths and eligible routes).
   Done when a cold reader can start and stop at the right boundary from the brief alone.
4. **Start the session:** run multiplexer adapter § Start a task session with argv from harness adapter § Launch with a
   brief. Naming, grouping and deferred/typed first launches: [`reference.md`](reference.md#starting-and-verifying).
   Done when the session is started under its task name/tag.
5. **Record it:** add Timeline line `- <time> <slug> launched (<role>, <address>, <harness>, <model>, <effort>,
   <folder>, <report>, <messages>)`, update `sessions` (use `id pending` if minted at first turn), set `branch` or
   `worktree` when applicable, and log `launched` with model, effort and reason. Run
   `.agents/skills/wrap-up/scripts/check-vault --record <record file> --launched <slug>` and fix errors before moving on.
   Done when record, log and check pass.
6. **Verify startup:** read the worker's screen (multiplexer adapter § Read a session), surface dialogs per `AGENTS.md`
   § Authority, confirm directory/flags/brief receipt, resolve any `id pending` and re-run step 5's `check-vault`. Log a
   failed start as `failed`. Done when startup is verified.
7. **Go on and collect:** arm the adapter's background report wait if needed, then end your turn or work on other tasks
   (never poll). On wake, turn start or compaction, run `primary-address pending` (with `--staging`), verify arriving
   reports against live evidence (`core/verification.md`), record exact received message filenames on Timeline, and copy
   staged reports into the task folder. Rollover and recovery: [`reference.md`](reference.md#primary-rollover).
   Done when arrivals are verified and recorded.

## Model routing

Always apply `docs/model-routing.md` + `docs/model-routing-2026-12.md` alongside `local/Laima/setup.md` § Roles:

1. **Eligibility:** take the matching step row, else the role row (an empty/missing row holds and asks rather than
   borrowing another role). Filter candidates by `AGENTS.md` § Authority, project pins, required tools/modalities,
   review independence and budget/spend guards. Verify explicitly requested efforts are truly supported on that exact
   harness/host/model rather than silently clamped.
2. **Budget:** before paid-pool or `xhigh`/`max` launches, check live headroom (skip only where setup explicitly exempts
   that route).
3. **Select:** user pick, `Today's rule`, or project pin wins; else Raised if applicable, else Usual. When multiple
   eligible routes remain, compare them in `docs/model-routing-2026-12.md` at the actual effort to pick the best total
   cost through verification — not habit. Walk configured fallbacks if a pool is short; hold and ask when none qualify.
4. **Record:** log the chosen route and reason in the record and `launched` event.

## The report block

Fill with task id, slug, absolute task/staging folder, report path, message stem (`message-<slug>`), recipient delivery
from the recipient's multiplexer adapter § How you learn a session finished (for Primary reporting from the task folder,
use [`reference.md`](reference.md#report-to-primary)), and readable absolute paths for `<routing guide>`
(`docs/model-routing.md`) and `<comparison>` (`docs/model-routing-2026-12.md`; copy both whole into staging if the
recipient cannot read core).

```
When done, blocked, or needing a decision: write your full report to <report file> (add a new section
`## <message stem>-r<n>.md` per handoff). Use `<message stem>-r1.md`, `-r2.md`, ... as the handoff reference in both
the full report and short message.
<preparation and delivery instructions from recipient adapter, or Report to Primary>
The message:
    [report <task-id> <slug>] done | blocked | question
    <what you did or found, in at most five lines>
    Evidence: <handoff reference; commands and results; change location; absolute report path>
    Needs: <decision or input needed, or "nothing">
Send one complete message per handoff and end your turn. <Worker/fast-worker/reviewer: "Start no other agent sessions;
own-harness subagents for non-review work are allowed." Lead: quote child limits and eligible pools.>
Model routing (mandatory): before choosing a model or effort for any session, child or helper you start, pick only from
the routes this brief allows (or your own route if none are given), and read <routing guide> and your candidates' rows
in <comparison> first. Pass this routing paragraph, your allowed routes/limits (never wider), and both paths into every
child or helper brief you write (copy both files side by side if the recipient cannot read them).
```

## Resume or adopt

See [`reference.md`](reference.md#resume-or-adopt) to resume a closed session from its id or adopt a user-started
session.

Verified: 2026-12-21, OMP 19.7.0, Claude Code 2.1.349, Codex 0.178.0.
