# Orca adapter

Version checked: Orca 1.4.281

Release notes: https://github.com/stablyai/orca/releases

Tool guide: `orca --help`, `orca agent-context --json`, `orca skills get orca-cli` and `orca skills get orchestration`

Orca is an Electron agent workspace app backed by a local daemon and driven by its `orca` CLI. Workspaces are
registered Git repositories, worktrees or folder workspaces, each holding tabs and terminal panes (and optionally
native chats). A session in Laima's sense is a harness running in an Orca terminal tab launched with `orca terminal
create`: Laima uses the terminal layer rather than `orca agent launch` or `orca orchestration worker-start` so that
every harness keeps its exact argv, flags and lifecycle without Orca's own coordinator preamble
([native chats](orca/gotchas.md#native-chat-tabs-have-no-cli-close-command)).

You run in an Orca terminal (`$TERM_PROGRAM` is `Orca`). Your terminal address is `$ORCA_TERMINAL_HANDLE`, and your
workspace is `$ORCA_WORKTREE_ID`. Orca's CLI also answers outside Orca terminals, but `orca orchestration send`
requires a live sender terminal (`$ORCA_TERMINAL_HANDLE` or `--from`). See § Gotchas and `orca/gotchas.md` beside this
file for shared Orca pitfalls; `*(read, not run)*` marks an answer taken from Orca's guides or schema and not yet run
live. Orca bundles its own skills (`orca skills list`), so there is no companion skill in Laima.

## Start a task session

Each task session gets its own terminal tab opened in the background (without `--focus`, so the user's current view
stays put). Every terminal belongs to a registered Orca workspace
([registered workspace](orca/gotchas.md#every-terminal-belongs-to-a-registered-workspace)): pick the workspace for the
project's checkout (`orca worktree list --json` or `orca worktree ps --json`, using `id:<repoId>::<path>`), or fall
back to a registered folder workspace (such as your own `$ORCA_WORKTREE_ID`) when the task's folder is not registered.

```sh
orca terminal create --worktree <workspace-selector> --title <name> \
  --command 'cd <session-folder> && <harness argv>' --json
```

- `<session-folder>` is the folder `launch` step 4 chose. Run the harness inside the login shell without `exec` so an
  exited harness drops back to the shell prompt and keeps its final screen readable
  ([`exec` exit](orca/gotchas.md#exec-in---command-drops-the-tab-and-loses-non-zero-exit-codes)).
- `<harness argv>` is harness adapter § Launch with a brief (§ Resume from a session id on resume). Single-quote the
  outer `--command` value and escape inner single quotes, or pass the brief as a file path so quoting stays simple.
  Orca's `bin/` places no wrapper shims over harness executables.
- `<name>` is `launch` step 4's name (the project prefix is optional when the tab sits inside that project's
  workspace, and useful when several projects share one workspace). It sets the tab title, which survives agent title
  repaints and appears in `visualLayouts` and `orca agent list`.
- Orca has no key-value labels on terminals, so the tag is the pane title: `laima task=<task-id>`.

1. Record the returned `result.terminal.handle`, `tabId`, `paneKey`, `worktreeId` and `processId` in the task record.
2. Tag the pane and confirm the tag stuck
   ([`paneTitle` timing](orca/gotchas.md#panetitle-set-right-after-terminal-create-can-be-lost)):

   ```sh
   orca terminal set-pane-title --terminal <handle> --title "laima task=<task-id>" --json
   orca terminal show --terminal <handle> --json | jq -r '.result.terminal.paneTitle // empty'
   ```

   If `paneTitle` comes back empty, wait a second and repeat until it matches.
3. Verify the running session: `orca terminal show --terminal <handle> --json` does not expose `foreground.cwd` or
   `foreground.argv`, so check the screen (`§ Read a session`) for the harness and folder, and inspect the child
   process locally via the recorded `processId` (`ps -o args= -p "$(pgrep -P <processId>)"` *(read, not run)*) when
   project-required flags must be verified against the live argv.

A helper program the user wants to watch beside a worker goes in a split pane of the worker's tab
*(read, not run)*:

```sh
orca terminal split --terminal <worker-handle> --direction vertical --command 'cd <folder> && <program>' --json
```

Tag the helper pane with `laima task=<task-id>`, record its handle, and close it with its worker.

To adopt a session the user started, find its handle in `orca terminal list --include-visual-layouts --json` and tag
its pane with `orca terminal set-pane-title --terminal <handle> --title "laima task=<task-id> adopted"`.

## See all sessions

```sh
orca terminal list --include-visual-layouts --json | jq -r '
  (.result.visualLayouts // [] | [.. | objects | select(.tabId? and .title? and (.panes? != null))
    | {(.tabId): .title}] | add // {}) as $tabs
  | .result.terminals[]
  | select((.paneTitle // "") | startswith("laima task="))
  | [.handle, .worktreeId, ($tabs[.tabId] // .title), .paneTitle, (.agentIdentity // "-")] | @tsv'
# one task's: select((.paneTitle // "") | test("^laima task=<task-id>( |$)"))
orca worktree ps --agent-wait --json | jq -c '
  .result.worktrees[].agents[] | {address, paneKey, agentType, state, programStatus, agentWait, conversationName}'
orca agent list --json
```

Run `orca terminal list --json` without the `paneTitle` filter to see all live terminals, including untagged user
sessions. `worktree ps --agent-wait` joins each terminal handle (`address`) or `paneKey` to its live status from
Orca's agent hooks and program-status protocol; `agent list` also shows `orcaSessionId` (once the agent first reports
to Orca) and `lastAssistantMessage`.

| Listing shows | Means |
|-|-|
| `state: working` | A turn is running |
| `state: waiting` or `programStatus.state: blocked` (with `agentWait`) | Waiting on a person; check `programStatus.kind`, `programStatus.message` and `toolInput`, then read the screen |
| `state: done` or `idle` | The turn ended or the agent waits at its prompt. Check the outcome separately |
| `agentIdentity: null` on a live terminal | Plain shell or an unrecognized program: the harness exited back to the shell or never started. Read the screen |
| `orphaned: true` | Tab closed and PTY tearing down, or a detached PTY; recheck after a second |
| Handle absent from `terminal list` | Closed, exited cleanly via `exec`, or put to sleep (`agent list` can still list sleeping done agents *(read, not run)*) |

## Waiting on the user

When a harness opens a trust prompt, permission prompt or question dialog, `orca worktree ps --agent-wait --json`
reports `state: waiting` (and `programStatus.state: blocked`, with `kind` and `message` such as `"Trust this
folder?"` on agy's trust prompt), and `orca terminal show --terminal <handle> --json` populates `agentWait`.
`orca terminal send --text … --enter` refuses with `agent_prompt_blocked` while a permission or trust prompt is up,
and `orca orchestration send` queues the message and holds its wake note.

Use root `AGENTS.md` § Authority to decide who answers. Orca has no named key verbs; for a dialog in your authority,
read the rendered screen (`§ Read a session`), send raw escape bytes without `--enter` (`--text $'\x1b[B'` for Down,
`--text $'\x1b[A'` for Up, `--text $'\x1b'` for Escape), read the screen again to confirm the intended option is
selected, then confirm with `orca terminal send --terminal <handle> --enter --json`. For a free-text option, select
`Type something.`, send the literal text with `--text '<answer>'` and no `--enter`, read it on the screen, then send
`--enter` *(free-text flow read, not run)*. Raw sends without `--enter` bypass the prompt guard, so use them only on
dialogs within your authority.

## How you learn a session finished

From the worker's own report via Orca mail. Copy this block into the worker brief with your literal handle from
`echo "$ORCA_TERMINAL_HANDLE"` (a variable in the worker's command would expand to the worker's own handle):

```
Before each send, run:
    orca terminal read --terminal <Laima's handle> --screen --json
Send only when Laima's agent is at an empty main prompt (including during a turn) with no user draft typed at
the prompt, no picker or dialog open, and no shell prompt showing. If a draft, picker, dialog or shell is visible,
wait 30 seconds as a command of its own (`sleep 30` or your harness's timer) and recheck, up to 30 times. If her
prompt never clears or stays unclear, stop and leave the report file for her.
The send:
    orca orchestration send --to <Laima's handle> --subject "[report <task-id> <role>]" --body-file '<message file>' --json
Write the message file first; a missing file stops the command before anything is sent. Confirm `"ok": true` in
the JSON output (the warning about a live terminal-only mailbox is expected). If the warnings say delivery is
queued/held because Orca could not notify the agent yet, leave the report file and stop — Orca holds the mail
for Laima; do not resend or fall back to `orca terminal send`.
```

When the report arrives, Orca wakes your terminal with `You have 1 orchestration message. Run orca orchestration check
--terminal <handle>.` Run that `check` command (which marks the batch handled) and read the report body and the report
file. If user text landed in front of the wake line, return that text to the user
([draft gotcha](orca/gotchas.md#an-orchestration-wake-submits-a-draft-at-a-terminal-prompt)). End your turn to leave
room for incoming reports; a foreground wait keeps both the user and reports out of your session. When an expected
report is missing, check `orca orchestration check --peek --json`, the report file (`launch` step 7), and the worker's
screen.

For a session that will not report, wait in the background with `orca terminal wait --terminal <handle> --for tui-idle
--timeout-ms <ms> --json` (or `--for exit` for a non-interactive command).

## What you are not told

Everything except a worker's mail: a session that blocked on a dialog (the user may be notified, not you), exited or
crashed back to its shell, stopped without reporting, hung in `working`, or failed to start. Check your tagged
terminals and `worktree ps --agent-wait` at the start of each turn. Terminals without your `paneTitle` tag belong to
the user.

## Read a session

- **Rendered screen:** `orca terminal read --terminal <handle> --screen --json`. Read `result.terminal.tail` and check
  that `source` is `"screen"` (`"screen-unavailable"` means Orca fell back to raw accumulated output).
- **Accumulated history:** `orca terminal read --terminal <handle> --limit <n> --json` (strip-escaped stream; page
  with `--cursor <nextCursor>`). Unsuitable for TUIs that repaint; prefer `--screen`.
- **Agent transcript:** `orca agent read <orcaSessionId> --limit 20 --json` reads the conversation history directly
  without touching the terminal screen, using the `orcaSessionId` from `orca agent list --json`.

## Message a session

Read the target's rendered screen first (`§ Read a session`) to confirm the expected harness, no open dialog or picker,
and no unsent user draft at the prompt.

- **Direct prompt into a worker terminal:**

  ```sh
  orca terminal send --terminal <handle> --text '<text>' --enter --wait-submit 10 --json
  ```

  Orca bracketed-pastes the text, waits for render quiet before pressing Enter (preventing Codex from leaving text
  unsent in its input), refuses with `agent_prompt_blocked` if a permission or trust prompt is open, and returns
  `result.send.prompt.stages` (`["input_accepted", "turn_started"]` proves the turn began) plus a `requestId` for
  `--retry-request <id>` after an ambiguous transport error. Pass long content as a file path.
- **Structured mail:** `orca orchestration send --to <handle> --subject '<topic>' --body-file '<file>' --json` works
  from any live Orca terminal (`$ORCA_TERMINAL_HANDLE` set) and delivers through the target's mailbox, waking it via a
  short `check` line. Do not send mail to a terminal whose agent has already exited
  ([held mail](orca/gotchas.md#held-orchestration-mail-flushes-into-the-shell-if-the-agent-exits)).

## Close a session

Close a handle only when the task record and its `paneTitle` tag (`laima task=<task-id>`, without `adopted`) establish
that you launched it. If a tagged terminal has no record, leave it and tell the user. Close an `adopted` session only
at the user's request.

1. End the harness cleanly first when its adapter asks for an orderly exit (for Codex, send `Ctrl+C` with
   `orca terminal send --terminal <handle> --text $'\x03' --json`, wait a moment, and confirm on `--screen` that it
   returned to the shell prompt).
2. Read any remaining output you need, then close the tab:

   ```sh
   orca terminal close --terminal <handle> --tab --json
   ```

   Use `orca terminal close --terminal <handle> --json` without `--tab` to close a single split pane while leaving
   other panes in that tab open *(read, not run)*.
3. Wait a second and confirm the handle is absent from `orca terminal list --json`
   ([async close](orca/gotchas.md#terminal-close---tab-tears-down-the-pty-asynchronously)).

Leave the Orca app, daemon, workspaces (`orca worktree rm`) and the user's other tabs alone unless the task's own
cleanup explicitly removes a worktree you created.

## What the user is notified of without you

*(read, not run)* Orca shows workspace attention state in the sidebar (`permission`, unread dot), posts desktop
notifications according to Settings > Notifications, and pushes alerts to a paired Orca mobile app when an agent needs
input or finishes a turn. Your own question or turn end triggers those alerts. For silent events (such as a harness
exiting back to a shell or a prompt Orca did not classify), mark the workspace unread with
`orca worktree set --worktree <selector> --unread --json` and tell the user directly.

## After a reboot

*(read, not run)* Orca's daemon keeps workspace definitions and saved agent-resume state across restarts, while
runtime-issued terminal handles (`term_…`) become stale (`terminal_handle_stale`). Sleeping workspaces reopen their
saved terminals and agents only when activated.

After a reboot, logout or Orca restart, start again in an Orca terminal so `$ORCA_TERMINAL_HANDLE` is fresh, then
inspect `orca terminal list --include-visual-layouts --json`, `orca agent list --json` and each open task record.
For each step that still needs a session: if its tab and agent came back, record the new handle, re-apply its
`paneTitle` tag if missing, and message it your new `$ORCA_TERMINAL_HANDLE` as its report address; if only a shell
returned or the tab is gone, close any leftover shell you launched and resume the step via `launch` § Resume a closed
session in its original folder with its recorded flags and your new handle. Adopted sessions are the user's to restart.

## Gotchas

Shared Orca facts live in `orca/gotchas.md`, each under its own heading. Those that bear on Laima's steps:
- § Every terminal belongs to a registered workspace.
- § `paneTitle` set right after `terminal create` can be lost.
- § `exec` in `--command` drops the tab and loses non-zero exit codes.
- § An orchestration wake submits a draft at a terminal prompt.
- § Held orchestration mail flushes into the shell if the agent exits.
- § `terminal close --tab` tears down the PTY asynchronously.
- § Native chat tabs have no CLI close command.
- § A subagent inside your harness acts as you.
- § Managed agent status hooks.
