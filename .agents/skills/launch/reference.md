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

## Publish a handoff and wake

Where an adapter uses file publication, write the short message to `<message file>.tmp` and atomically `mv` it to
`<message file>` (never write partial content to the final filename).

Before launching senders on a wait route (Rex `$REX_BLOCK` or Herdr `herdr:$HC_TERMINAL_ID`), arm one background wait
in the recipient covering the `next` paths from `primary-address pending`:

```sh
'<Laima folder>/adapters/multiplexers/rex/scripts/worker-wait' '<recipient label>' 'receipt=<path>' ...
```

Check `ps -axww -o pid=,command=` to keep at most one wait per recipient label (terminate old verified waits before
replacing; retire when no targets remain). Run in background (Claude Bash `run_in_background`, OMP `cmd &`, agy async)
and end the turn for reactive wake.

## Report to Primary

For a sender cleared to write in `local/work/<id>/` reporting to Primary, look up Primary's live route after
publication so rollovers still deliver cleanly. Hold your route first (§ Primary rollover). For an Orca supervised
sender add `--native '<your route>'` (Codex also `--native-term '<$ORCA_TERMINAL_HANDLE or none>'`) and include the
Exit 8 block below; otherwise omit `<exit 8>`.

```
After publication, run once per handoff:
    '<Laima folder>/.agents/skills/launch/scripts/primary-address' wake --vault '<Laima folder>/local' '<message file>'
It reads Laima's route only now, then sends by it or leaves the file for her. Exit 0: done. Exit 7: it prints her
terminal's handle after --screen-checked. Check that handle's screen by the screen-check loop of
'<Laima folder>/adapters/multiplexers/orca/reference.md' § Laima in an Orca terminal (the check only, never its
send), then rerun it with --screen-checked '<that handle>'; if it prints exit 7 for another handle, her terminal
changed: check that one the same way. If her prompt stays occupied, stop and leave the file. <exit 8>
Any other exit: copy its output into your report, send nothing else and stop; she collects the published file.
```

```
Exit 8 (an Orca supervised sender): send this file by your preamble's worker_done (or ask) as the supervised
block below says.
```

## Primary rollover

Your route comes from your harness/multiplexer (`codex:$CODEX_THREAD_ID`, `wait:herdr:<id>`, `wait:block:<id>`,
`cmux:<surface>`, `collect:cmux:<surface>`, `orca:chat:<id>`, or `orca:term:<handle>`). Run
`.agents/skills/launch/scripts/primary-address <cmd> --vault local`:

1. **Hold the route** at startup, after compaction and before issuing a Report to Primary brief: `show`. If none
   (exit 3), `set '<route>' --expect none`. If another route holds it, replace only once the multiplexer listing proves
   that session stopped (`set '<route>' --expect '<old>'`); otherwise observe and tell the user.
2. **Stay owner:** before acting on reports, `check '<route>'` (exit 5 means another Primary owns the vault — stop).
3. **Reconcile:** run `pending` (with `--staging <folder>` for staging folders). Process `new` and `late` lines in
   order, record each received filename on Timeline so scans skip it, inspect `unpublished` (`*.tmp`) after a session
   exits, and check `uncertain` heads against briefs/Lead reports. On Orca, after confirming sole ownership, rebind the
   Run with `orca orchestration run-use --environment local --id <runId> --json` (check other Runs via
   `adapters/multiplexers/orca/scripts/orca-view worker <id>`).
4. **Rearm and re-point:** rearm background waits for live `next` targets, and send live literal-route senders a
   corrected report block pointing at your route.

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
  the checkpoint payload on disk, stop the old session, and launch a fresh numbered brief pointing to the checkpoint and
  remaining scope.

## Resume or adopt

- **Resume a closed session:** confirm the recorded session id and directory, check no live duplicate exists, run
  harness adapter § Resume from a session id via multiplexer adapter § Start a task session, record `<slug> resumed`
  on Timeline and verify startup.
- **Adopt a user-started session:** confirm with the user, tag it per multiplexer adapter if supported, create or link
  its task record with its live address and session id, and ask before messaging or closing it.
