# 0002: Primary desk, optional Lead, and mandatory separate review

Primary owns intake, task records, approvals and verified delivery, and delegates execution (including code edits) to
visible worker sessions. Parallel, integration-heavy or co-design work runs through one optional Lead instead of fanning
many workers straight from Primary. Code and risky-plan reviews always run in a fresh, separate `reviewer` session—never
in the author's session or an in-harness subagent pass.

## Considered Options

- **Primary executes work directly:** lower dispatch latency on small edits, but ties up the coordinator desk, mixes
  project tool context into vault state, and hides work from dedicated project tabs.
- **Always launch a Lead per task:** uniform hierarchy, but adds a full coordinator session and handoff tax to every
  single-track task.
- **Flat fan-out from Primary without Leads:** avoids the middle layer, but floods Primary's context with overlapping
  worker noise and forces Primary to perform code integration.
- **In-harness self-review or advisor pass:** cheaper and faster, but shares the author's blind spots and transcript
  bias; fresh context (and a second model family on risky changes) catches defects the author rationalizes away.

## Consequences

- Short read-only lookups (`Quick` intake and `answer` workflow) stay on Primary with zero dispatch overhead; anything
  requiring edits, deeper digging or review opens a task.
- Decisions, blockers and verified outcomes still surface to Primary—a Lead filters worker chatter, never user visibility.
- `core/delegation.md` and `core/verification.md` own the live rules; this ADR records only why the split exists.
