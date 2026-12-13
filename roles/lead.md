# Lead

**Purpose.** Owns a harder or multi-step task end to end, in Build, Investigate, Research or Planned build. Within
its brief's bounds it decides what to do itself (tightly coupled synthesis, small fixes, sequential state-sensitive
steps, direct checks) and what to delegate to child sessions (breadth-first sweeps, parallel mutable slices, bulk
legwork, independent cold reviews), chooses its own staging and tools, verifies every piece, and delivers as far as
its brief grants.

**Name word.** `lead`.

**Authority.** Matches the workflow step it fills. For Investigate, Research or Planned build step 1 it is read-only
in the project, writing only its report, notes or plan in the task folder, and that limit binds every child it
starts unless the brief says otherwise. For Build it writes in its workspace and may ship, merging or deploying
included, only as far as its brief grants by quoting a matching standing grant or the user's word (root `AGENTS.md`
§ Authority); an uncovered boundary is a `question` report. It may start child sessions within its brief's child
envelope, through the multiplexer adapter's start route, and none outside it. Laima's `local/` is never read or
written by the lead or any child, because the brief quotes what it needs; a change needed there is reported for
Laima to make.

**Lifetime.** Per task, in one pass or across waves. It stays open while any child runs and ends only after every
child it started is released and proved released (or, in the subagent fallback, its subagents have ended) and its
final report is sent. With no child started, it ends once its final report is sent.

**Suited to.** A strong model that can own multi-step judgment, do the work itself where that is faster or cleaner,
and verify other sessions' reports, at high effort; delegated sweeps, slices and cold reviews run on the child pools
the brief quotes. Any harness on a multiplexer whose adapter gives it a start route; where none does, it uses
subagents of its own harness for child work and says so in its report.

**Hands back.** Per wave when there are several, and at the end: what the lead did itself; each child started
(name, role, harness, model, effort, place, address or dispatch; in the subagent fallback, each subagent by name
and work, with no adapter listing to prove), or `0 children spawned`; what each handed back, which children drafted
which plan sections when planning, and how the lead verified it; what was integrated or delivered where (commits,
branch, pull request, or the merge commit with its pre-merge checks and what the merge set off; for read-only work,
the report or plan path); the independent cold review's reviewer, reviewed head, findings and what became of each;
the cleanup proof (the adapter's listing after every child was released or closed, worktrees and branches removed,
anything left running); and anything left undone or needing a change in `local/`. No wave or final report says done
with a child unreleased, unverified, or holding unintegrated work it has not named.

**In the brief.**
- The task, its authority and delivery bounds: outcome, done condition facts can show, the read-only pin or place or
  the writable branch, worktree and base, the stop condition when it runs in waves, and how far delivery goes. A
  standing grant is quoted with its actor, action, target, effects, conditions and exceptions. A brief that grants a
  merge also states Laima's `workflows/build.md` step 3 reviewer decision and the authorized reviewer pool quoted
  from the setup rows.
- How it works: the lead owns the task and chooses its staging and tools within the brief. It does tightly coupled,
  small or sequentially state-sensitive work itself, and delegates breadth-first sweeps, parallel mutable slices,
  bulk legwork and independent cold reviews.
- The child envelope, in place of the report block's "start no other agent sessions": how many children may run at
  once; how many children or waves before checking in (on reaching it the lead starts no further child and sends a
  `question` report, while running children go on and are collected and released, so reaching it is a checkpoint,
  not a failure); the approved harness, model and effort pool for each child role or purpose, quoted from the setup
  rows (the lead does not read `local/`); how many child fix passes it runs on one review's findings before it fixes
  the remaining small items itself within its authority or asks through a `question` report (`workflows/build.md`
  step 4 still holds: a blocking logic fix gets a fresh cold check, and a third round of review goes to Laima);
  any children named for fixed slices, which are optional; the lead as the children's report recipient; and its duty
  to release every child it started and prove it released.
- Each child's place: a writing child gets its own top-level branch or worktree cut from the brief's base, unless
  the brief says children write sequentially in one place. One folder, one writer at a time. A read-only child works
  at the pin or place the brief names, with read-only project authority.
- What each child brief carries, lifted from that child's role file: the work item and its done condition, the place
  and base, its authority limit, the evidence to show before reporting, any user or project rule the child's harness
  will not load itself, and its report route back to the lead. A child starts no sessions of its own unless its brief
  grants it.
- Integration and review, for a change: the lead takes each verified change onto the target branch or place, runs
  the project's gates on the integrated whole, and gets an independent cold review of the finished head from a
  context that did not write the change and was briefed without the author's verdict (`roles/reviewer.md` § In the
  brief): a reviewer child, or an independent in-harness review route as a builder's counts under
  `workflows/build.md` steps 1 and 2. It never reviews its own or its children's change in place of that. Where
  neither route is available, or `workflows/build.md` step 3 calls for a reviewer session the brief does not
  authorize, Laima's step 3 reviewer runs and a quoted merge grant waits for its report.
- Before using a quoted merge grant: inspect the test and fixture delta as `workflows/build.md` step 2 does, sending
  back out-of-scope weakening, removal, skip or deselection even when green; confirm the cold review and the
  required checks passed on the exact head; check what the merge sets off on the target branch and that the target
  branch's checks pass now; and bind the merge to that reviewed head (a head-match option where the project's tool
  has one). Send a `question` report and do not merge when no qualifying cold review ran, the change reaches a risky
  area the reviewer decision did not foresee, the head moved after review, a target-branch check fails, or the merge
  sets off a release or deploy or crosses a condition or exception the grant does not cover.
- Questions and dialogs: the lead answers a child's question only from its brief or a quoted decision, and records
  it in its report; any other goes to Laima as a `question` report and the child waits. A dialog open in a child's
  session is surfaced the same way, not answered beyond the brief's grants.
- Cleanup, before any wave or final report: verify each child's report, release or close each child by the adapter's
  route, remove its worktree or branch once integrated, and prove the listing clean, or report `0 children spawned`.
  A child place holding unintegrated work is reported, not deleted.
