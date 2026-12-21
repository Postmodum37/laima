# Launch reference: cold-path procedures

## Starting and verifying

- **Naming and grouping:** name sessions `<task-slug>-<slug>` (`<task-slug>` without date prefix); tag per multiplexer
  adapter § Start a task session. Group a task's sessions in the same space/workspace where the multiplexer supports it.
- **Deferred brief / typed first launch:** when a harness needs a folder-trust prompt or typed input before taking a
  brief (e.g. a new folder or Codex interactive start), start without the brief, record `"brief pending"` on Timeline,
  answer trust per `AGENTS.md` § Authority, wait for idle prompt, send the brief prompt, and clear `"brief pending"`
  once startup readback confirms receipt.
- **Placement and receipt check:** verify the session is running in the intended directory with expected model/effort
  flags and actually received the brief (not sitting at a trust prompt or stuck on malformed input).
- **FreeHand terminal fallback:** FreeHand runs in a terminal tab, never as an Orca supervised worker; follow
  `adapters/harnesses/freehand.md`.

## Recovery, workspaces and fallbacks

- **Missing or corrected reports:** if a worker exited without reporting, read its screen/transcript/task folder and
  check for unfinished writes (`*.tmp`). For a mid-flight correction, message the live session with the exact change
  and verify receipt.
- **The builder's place:** when a project repo has no separate worktree rule and its checkout is busy, create a task
  worktree or ask the user. For standalone reviews of un-checked-out branches/PRs, create a detached worktree and record
  its path and pin.
- **Fallbacks:** if a setup row is empty/conflicting or a pool is short, walk only the row's configured fallback order
  across independent quota buckets; hold and ask when no eligible route qualifies.
- **Checkpoint restart:** when a worker hands off a checkpoint (`core/delegation.md` § Handoffs and checkpoints), verify
  the checkpoint payload on disk, stop the old session, and launch a fresh brief pointing to the checkpoint and
  remaining scope.

## Resume or adopt

- **Resume a closed session:** confirm the recorded session id and directory, check no live duplicate exists, run
  harness adapter § Resume from a session id via multiplexer adapter § Start a task session, record `<slug> resumed`
  on Timeline and verify startup.
- **Adopt a user-started session:** confirm with the user, tag it per multiplexer adapter if supported, create or link
  its task record with its live address and session id, and ask before messaging or closing it.
