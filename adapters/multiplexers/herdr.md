# Herdr adapter

Version checked: herdr-app 0.1.20, hc 0.1.23

Release notes: `CHANGELOG.md` in each repository, https://github.com/herdrdev/herdr-app/blob/main/CHANGELOG.md and https://github.com/herdrdev/herdr-core/blob/main/CHANGELOG.md

Tool guide: `hc --skill` for the terminals, `herdr-app --skill` and `herdr-app commands` for the window

`hc` (herdr-core) runs the terminals and `herdr-app` shows them. Your stable terminal address is `$HC_TERMINAL_ID`.
See § Gotchas for shared Herdr pitfalls. Use `herdr/SKILL.md` for work outside Laima's task steps.

## Start a task session

Give each session its own background tab. Laima launches peers, including independent reviewers, so they keep
direct alerts and stay out of other workers' child waits. Include [Lead helpers](#lead-helpers) in a Lead's brief.

Set `laima.owner` to the verified immediate supervisor's address, including on peers. A sidebar that reads Laima
labels uses `laima.owner` and `laima.role=primary` to show the reporting tree. Follow `AGENTS.md` § At the start of a
session to establish who coordinates. Only the designated coordinator labels its own verified live terminal.
First check `hc ls --json --label laima.role=primary`. If it shows another live address, report the conflict and
leave the labels as found. When handing off, remove only your own marker and verify the removal.

```sh
hc label "$HC_TERMINAL_ID" laima.role=primary --json | jq -e '.labels["laima.role"] == "primary"'
```

On handoff:

```sh
hc label "$HC_TERMINAL_ID" laima.role= --json | jq -e '.labels | has("laima.role") | not'
```

Nesting and labels grant no authority. The brief and launch record govern supervision and report routing.
If owner verification fails, omit the
`laima.owner` label, use `--no-parent`, report the gap and still require a verified report route.

Laima takes the space from `local/Laima/setup.md` § Multiplexer. With no rule there, use your own
(`labels."herdr.space"` from `hc get "$HC_TERMINAL_ID" --json`). A repository rule uses the
repo's main checkout folder (for worktrees too; `set-up` step 2 gives the git command). Look up the space in `herdr-app
ls` on every launch (by `folder` for a repo rule, by name only if named — never by a recorded id:
[A space's life](herdr/gotchas.md#a-space-closes-with-its-last-tab-and-one-without-a-name-renames-itself)). If missing,
create it out of view with the space's folder, not the session's:

```sh
herdr-app do space.new --name <space-name> --folder <space-folder> --focus false
```

Record its printed `terminal` as the opening shell immediately (step 4 closes it).
Note the tab IDs in `herdr-app ls` before launch so only the new tab gets renamed or moved.

```sh
set -o pipefail
hc run --bg --json --no-parent --name <name> --cwd <session-folder> \
  --label laima=1 --label laima.task=<task-id> --label laima.owner=<owner-address> \
  --label herdr.space=<space-id> -- /usr/bin/env PATH="$PATH" <harness argv> | jq -c '{address, state, reason}'
```

`<session-folder>` is from `launch` step 4; `<harness argv>` from harness adapter § Launch with a brief (§ Resume from
a session id on resume). The command passes the launching shell's full `PATH` with `/usr/bin/env` every time, even
when `<harness argv>` uses an absolute path: the server's PATH finds the program, and the passed PATH is what its own
shell tools inherit ([Server PATH](herdr/gotchas.md#hc-run-finds-a-program-on-the-servers-path-not-yours)). On
`spawn_failed`, see the same heading; for preset collisions, see
[Preset name collisions](herdr/gotchas.md#a-preset-named-like-a-program-starts-in-its-place). `<name>` (`launch`
step 4) is unique among live sessions, 1–32 chars from `a-z 0-9 - _`, with no project prefix (spaces group sessions).
A program reporting no status (OMP `-p`, a poller) starts as
`'<Laima folder>/adapters/multiplexers/herdr/scripts/report-working' <app> -- <harness argv>` to show in Agents;
step 2 then sees the program ([headless runs](herdr/reference.md#a-headless-run-or-watcher-in-agents)).

1. Record the returned JSON `address` and expected owner immediately. Laima uses the task record. A Lead appends
   these and the helper name to its own report file at launch, including peers, so Laima can recover a partial wave.
2. Verify the live address, task, owner, space, `parent` (null for peers), working directory, harness and required
   flags for `launch` step 6. Set `expected_prefix` to the JSON array of the expected foreground executable
   and launch arguments through the required flags, stopping before prompt text. Require `flags_match: true`;
   for the first second the foreground can be null (`cwd: null`) or `report-working`, so recheck once a second for up
   to 5 seconds. If the harness rewrites argv, verify the effective mode and flags before relying on startup.

   ```sh
   hc get "$address" --json | jq -c --argjson prefix "$expected_prefix" '
     (.foreground.argv // []) as $argv
     | {address, state, parent, task: .labels["laima.task"], owner: .labels["laima.owner"],
        space: .labels["herdr.space"], cwd: .foreground.cwd,
        flags_match: (($prefix | length) > 0 and $argv[:($prefix | length)] == $prefix)}'
   ```

   Reconcile mismatches before dependent work or replacement. Find the tab by exact address in the chosen space
   (retry for a few seconds if empty; check space ID if it stays empty):

   ```sh
   herdr-app ls | jq -r --arg space "<space-id>" --arg address "<address>" '
     .spaces[] | select(.id == $space) | .tabs | to_entries[]
     | select(any(.value.terminals[]?; .terminal == $address)) | [.value.id, .key + 1] | @tsv'
   ```
3. Require one match (tab ID and one-based position), a new ID and only this terminal in the tab. Otherwise leave
   the tabs alone and report the placement gap. Rename with `herdr-app do tab.rename --id <tab-id> --name <name>`.
4. If you created the space, close its opening shell (`hc kill <terminal>`, then `hc rm <terminal>`) only after step 2
   finds the task tab
   ([gotcha](herdr/gotchas.md#a-space-closes-with-its-last-tab-and-one-without-a-name-renames-itself)). If launch
   failed, close that shell only if its screen shows a bare prompt with nothing typed; else leave it and tell the user
   (untagged shells look like the user's — keep its address in the record if it will not close).
5. Place a new peer beside the current phase's primary (e.g. the plan's author during plan review) only when the
   workflow and launch records identify exactly one. Verify both live sessions by address, harness and matching
   task label with `hc get <address> --json`. In one fresh `herdr-app ls`, require one tab per address in the
   chosen space and confirm the new tab ID from step 3. Skip if already adjacent, either tab is shared or
   settled, the new tab is active or the layout has shifted.

   On herdr-app 0.1.21, moving a background tab left by ID while another space is shown preserves focus.
   For other versions or placements, skip unless a disposable move verified unchanged space, tab and focused
   pane in `herdr-app status` and the expected order in `herdr-app ls`. Count all tabs from one. Target the
   primary's position plus one, or its current position if the new tab precedes it (removing it shifts the
   primary left). Run `herdr-app do tab.move --id <new-tab-id> --index <target>` once. Compare `herdr-app ls`
   and `herdr-app status` before and after for adjacency, unchanged order of existing tabs and unchanged focus.
   Report a mismatch without refocusing or rearranging other tabs. Agents list order is separate.

A program to watch beside a session (`pane.split`), a pane for a worker's hidden helper (`terminal.keep`), or
tagging a user-started session (`laima.adopted=1`) is in
[`herdr/reference.md`](herdr/reference.md#helper-panes-watching-worker-helpers-and-adoption).

### Lead helpers

As Lead (`core/delegation.md`), match your live address, task and harness to your assignment, then launch by the steps
above. Pass them to helpers authorized to delegate. Each level keeps the task and uses its own verified address as
owner. Give helpers a numbered report route directly to you (§ How you learn a session finished). Independent
reviewers stay peers.

For other helpers use a peer unless both checks pass before launch.

- The verified supervisor's live tab is in the helper's task space. Confirm the report route works and prior
  `hc get` output on this core shows both flags explicitly false for this launch form.
- A named supervisor outside your session confirms active coverage from launch through release, including if you
  stop. Use the [lifecycle checks](herdr/reference.md#task-lifecycle-checks). Verify that a block before publication
  reaches that supervisor even between turns. Use peers while coverage is unproven.

Only then replace `--no-parent` with `--parent "$HC_TERMINAL_ID" --no-notify --outlive-parent`. Keep the separate
tab. Also verify the actual parent and both flags with `hc get "$address" --json | jq -e --arg owner "$HC_TERMINAL_ID"
'.parent == $owner and .notify == false and .die_with_parent == false'`. On missing proof, mismatch or lost coverage,
alert Laima immediately, reconcile the live helper before replacement and use peers until resolved. Surface
unresolved dialogs to Laima by `question` report.

Match recorded launches to the full listing and verify labels for the affected addresses. Apply the hold
conditions of `finish` step 4, including live input, pending
handoffs and held descendants' parent chains. Report holds and releases to Laima for her to record.
Close eligible helpers deepest first (§ Close a session). Before wave or final success prove all your helper
addresses absent from the full listing. Leave others alone and report unknowns. Send questions and checkpoints
even while helpers run.

## See all sessions

```sh
hc ls --all --json --label laima=1                # all you tagged, finished included; labels match exactly
hc ls --all --json --label laima.task=<task-id>   # one task's sessions
```

Use plain `hc ls` to see all live sessions, including untagged ones.

If a Lead exits or disappears, reconcile its recorded addresses and published reports as described in
[lifecycle recovery](herdr/reference.md#task-lifecycle-checks).

| Listing shows | Means |
|-|-|
| `status: working` / `blocked` | A turn is running / a person is needed |
| `status: done` / `idle` | The turn ended / the session waits for input. Check the outcome separately. |
| `status: error` | Read the target's status message (§ What you are not told) |
| Live without `status` | Read `--lines 0` at required session checks for startup, a prompt or a returned shell |
| `state: finished` | The program ended (`exit_code`, `reason`). The record is readable until `hc rm`. |
| No record | Unknown, including removal or loss at reboot |

The table reads `hc ls` fields. A check on `hc get --json` reads `.status.state`
([status shapes](herdr/gotchas.md#status-is-a-string-in-hc-ls-and-an-object-in-hc-get)).

## Waiting on the user

For `status: blocked`, check `status.kind` (`permission`, `question`, `auth`) and `status.msg` in
`hc get <address> --json`, then read the dialog. Use root `AGENTS.md` § Authority to decide who answers.

To answer a dialog in your authority, read the selection, move with `hc keys <address> up` or `down`, read again,
then send `hc keys <address> enter` when the intended choice is selected. For a free-text `Type something.` answer,
read [`herdr/reference.md`](herdr/reference.md#free-text-dialog-answers); for Claude Code's multi-question flow, see
its adapter § Gotchas. While blocked, `hc send` exits 9 without typing. Both `hc keys` and `hc send --force` can
answer the dialog, so use them only within your authority.

## How you learn a session finished

Choose `launch` § The report block's preparation and delivery for the receiving harness. As Primary, your route
(`launch/reference.md` § Primary rollover) is `codex:$CODEX_THREAD_ID` in Codex, else `wait:herdr:$HC_TERMINAL_ID`.

- Local Codex: publish, then [queue the numbered message](../harnesses/codex.md#how-a-worker-reports-back); keep Herdr's
  per-terminal launch mode.
- Claude Code, agy or OMP: publish;
  [arm the recipient's wait](../../.agents/skills/launch/reference.md#publish-a-handoff-and-wake) for reports,
  peer questions and replies (OMP wake *(read, not run)*). The sender publishes the numbered file only; no `hc send`
  or child note.
- For another harness in a task-owned terminal with no concurrent human input, use § Message a session with the
  final file's contents. If neither a waking route nor an exclusive input is available, surface that before launch.

The text inside `<hc from="t23 <name>">…</hc>` is the worker's report; if user text preceded it, see the
[draft gotcha](herdr/gotchas.md#a-draft-left-in-the-input-goes-in-front-of-a-message). Peers emit no automatic child
note; end your turn with the receiving route armed. On a missing report, including after a dialog closes,
check sessions and use `launch` step 7; treat tagged text inside a question reply as the report and look separately
for a genuine user answer. For a non-reporting session or a specific turn whose result you need, use
[lifecycle checks](herdr/reference.md#task-lifecycle-checks).

## What you are not told

Check recorded sessions with compact metadata first. Use [lifecycle checks](herdr/reference.md#task-lifecycle-checks)
for blocks, errors, exits, lost sessions and stops without a report. Untagged terminals are the user's.

## Read a session

`hc read <address> --lines 0` reads the screen for a specific prompt, dialog or missing result. Add history only
when needed (`--lines 20` for recent output, `--lines 200` for older evidence). Skip
`terminal.show` for background checks
([`terminal.show` gotcha](herdr/gotchas.md#terminalshow-can-switch-the-users-active-view)). Working, blocked and error
states return only the screen marked incomplete.

## Message a session

Use the same recipient-specific route as for a report, including for assigned peers. For an initial brief or other send
into an exclusively task-owned prompt:

Read the target prompt first (§ Read a session) to verify harness and a clear main input (clear prompts accept
messages mid-turn). If the user is engaged or a draft/dialog is present, leave keys, text, selection and focus alone
and use the report file or keep the brief pending; see
[pickers](herdr/gotchas.md#a-picker-that-is-not-a-dialog-takes-a-sends-enter),
[drafts](herdr/gotchas.md#a-draft-left-in-the-input-goes-in-front-of-a-message) and
[Codex Side chat](../harnesses/codex.md#gotchas).

Use `hc send <address> '<text>'` (long content as a file path). Exit 0, `started` and turn count prove submission
only: for briefs, reports or redirects, verify the exact message in the target conversation (screen/transcript) or
acknowledgement, and record receipt (missing report: `launch` step 7). After an ambiguous result, read the target
before retrying, and retry only if confirmed missed on a clear prompt; otherwise keep the brief pending or use the
report file.

## Close a session

Close only when your launch record (task record or Lead report) and labels prove you launched it.
Leave unrecorded labelled sessions and tell the user. Close `laima.adopted` only on request.
Run any harness adapter § End a session first, then `hc kill <address>` to end
a program still live or close its tab, read needed output, run `hc rm <address>` on the finished record, and confirm
absence in `hc ls --all`. Leave the shared core and window running; use `herdr-app` via `ls`, `status` and `do`.

## What the user is notified of without you

Herdr alerts on a peer's block, error or off-screen turn end (your own question or turn end is the alert).
A child gets no toast even with its own tab ([timing](herdr/reference.md#window-attention-and-navigation-herdr-app)).
`--no-notify` also suppresses [parent notes](herdr/reference.md#notes-and-delivery-settings). Exits, crashes and
statusless prompts are silent *(read, not run)*. Use § What you are not told and tell the user when input is needed.

## After a reboot

A closed window leaves the core running; after reboot or core loss, kept terminals return as their program when it
reported OSC 7577 and as shells otherwise — Claude Code reports none, and Codex reports one only for plain local
sessions (Codex adapter § Resume from a session id) *(read, not run)*. Follow
[`herdr/reference.md`](herdr/reference.md#after-a-reboot) to recover open tasks.

## Gotchas

Before starting, messaging or waiting on a session, check the matching heading in `herdr/gotchas.md`.
