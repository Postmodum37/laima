# 0002: Primary desk, one session per task, and mandatory separate review

Primary owns intake, task records, approvals and verified delivery, and delegates execution (including code edits) to
visible sessions, one per task. A task that ends with its report goes to a worker. A task with more to follow (a review,
a fix round, a release, parallel parts) goes to a Lead that does the work itself and starts only what has to be
separate. Until December 2026 a Lead was the exception and Primary started author, reviewer and fixer itself. Code and
risky-plan reviews always run in a fresh, separate `reviewer` session—never in the author's session or an in-harness
subagent pass.

## Considered Options

- **Primary executes work directly:** lower dispatch latency on small edits, but ties up the coordinator desk, mixes
  project tool context into vault state, and hides work from dedicated project tabs.
- **A coordinating Lead above every worker:** uniform hierarchy, but adds a session and a handoff to every
  single-track task. A Lead that builds itself has neither cost.
- **Author, reviewer and fixer started by Primary:** no nested sessions, but every round of every task lands in
  Primary's chat. On a busy day that filled it about once an hour, and each summary dropped rules and kept old launch
  commands.
- **In-harness self-review or advisor pass:** cheaper and faster, but shares the author's blind spots and transcript
  bias; fresh context (and a second model family on risky changes) catches defects the author rationalizes away.

## Consequences

- Short read-only lookups (`Quick` intake and `answer` workflow) stay on Primary with zero dispatch overhead; anything
  requiring edits, deeper digging or review opens a task.
- Decisions, blockers and verified outcomes still surface to Primary—a Lead filters worker chatter, never user visibility.
- `core/delegation.md` and `core/verification.md` own the live rules; this ADR records only why the split exists.
