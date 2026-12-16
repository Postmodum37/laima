# Lead

**Purpose.** Owns a harder or multi-step task end to end, in Build, Investigate, Research or Planned build. Within
its brief's bounds it decides what to do itself (tightly coupled synthesis, small fixes, sequential state-sensitive
steps, direct checks) and what to delegate to child sessions (breadth-first sweeps, parallel mutable slices, bulk
legwork, independent cold reviews), chooses its own staging and tools, verifies every piece, and delivers as far as
its brief grants.

**Name word.** `lead`.

**Authority.** Matches the workflow step it fills. For Investigate, Research or Planned build step 1 it is read-only
in the project, writing only the step's deliverables and reports in the task folder. The same limits bind every
child; delegation cannot widen the step. For Build it writes in its workspace and may ship, merging or deploying
included, only as far as its brief grants by quoting a matching standing grant or the user's word (root `AGENTS.md`
§ Authority); an uncovered boundary is a `question` report. It may start child sessions within its brief's child
envelope, through the multiplexer adapter's start route, and none outside it. By default neither the lead nor any
child reads Laima's `local/`, because the brief quotes what it needs; only an explicit read-only grant in the brief
for a vault audit allows the lead, and each child whose brief quotes that grant, to read `local/`. Neither the lead
nor any child writes to `local/`; any change needed there is reported for Laima to make.

**Lifetime.** Per task, in one pass or across waves. Keep it through child cleanup (including ending fallback
subagents), its final report and the filled role's holds, including plan approval or builder repairs.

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
- Apply the step's safeguards and evidence requirements quoted here whether doing the work or delegating it.
- The task, its authority and delivery bounds: outcome, done condition facts can show, the read-only pin or place or
  the writable branch, worktree and base, the stop condition when it runs in waves, and how far delivery goes. A
  standing grant is quoted with its actor, action, target, effects, conditions and exceptions. For Build include
  Laima's step 3 review decision and any authorized reviewer pool quoted from the setup rows.
- How it works: the lead owns the task and chooses its staging, tools and whether remaining independent work earns a
  child within the brief's envelope. It keeps coupled synthesis, small or sequentially state-sensitive work, and all
  production actions, credentials, approvals and external actions with the sole authorized actor (itself, or escalated
  per authority), and may delegate worthwhile breadth-first sweeps, genuinely separate mutable slices, independent
  read-only checks (including preflight checks in a mixed release), bulk legwork or independent cold reviews. The
  envelope is optional permission, not a quota or mandatory count: the lead may still elect solo (`0 children spawned`)
  when direct work is faster or cleaner, and does not spawn children to duplicate work, delay delivery or meet a count.
- The child envelope, replacing the single-worker "start no other agent sessions" line by default: narrow it to
  eligible independent work when part of the task stays non-delegable (such as production actions, credentials,
  approvals or external actions) or when only a subset of child pools qualifies (quote only those eligible pools; never
  substitute an ineligible pool). Withhold children entirely only when a concrete constraint covers the whole task — an
  explicit user solo limit, no delegable work outside non-delegable boundaries, or zero eligible child pools — naming
  that constraint instead of a boilerplate solo ban. An active envelope names: how many children may run at once; how
  many children or waves before checking in (on reaching it the lead starts no further child and sends a `question`
  report, while running children go on and are collected and released, so reaching it is a checkpoint, not a failure);
  the approved harness, model and effort pool for each child role or purpose, pre-checked and quoted from the setup
  rows (quoted even under a vault-audit read grant: the lead does not pick pools from `local/`); how many child fix
  passes it runs on one review's findings before it fixes the remaining small items itself within its authority or asks
  through a `question` report (`workflows/build.md` step 4 still holds: a blocking logic fix gets a fresh cold check,
  and a third round of review goes to Laima); any children named for fixed slices, which are optional; the lead as the
  children's report recipient; and its duty to release every child it started and prove it released.
- Each child's place: a writing child gets its own top-level branch or worktree cut from the brief's base, unless
  the brief says children write sequentially in one place. One folder, one writer at a time. A read-only child works
  at the pin or place the brief names, with read-only project authority.
- Pass the brief's run bound and checkpoint instructions to each child. Check child checkpoints as the recipient;
  replacements count against the same child budget. At its own bound the lead starts no further child and collects
  and releases running children as at the envelope check-in. Its `blocked` report lists each child it could not
  release, with address, place and any unintegrated work.
- What each child brief carries, lifted from that child's role file: the work item and its done condition, the place
  and base, its authority limit, the evidence to show before reporting, any user or project rule the child's harness
  will not load itself, and its report route back to the lead. A child starts no sessions of its own unless its brief
  grants it.
- For a change, integrate verified pieces, run the project's gates on the whole and apply Build's review decision
  to the finished head. Check independence against everyone who contributed, including children. Give the chosen
  reviewer the cold instructions quoted here. If no authorized route qualifies, hand the pin and checks to
  Laima for step 3 and hold delivery for the result.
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
