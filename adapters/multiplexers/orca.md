# Orca adapter

Version checked: Orca 1.4.287

Release notes: https://github.com/stablyai/orca/releases

Tool guide: `orca --help`, `orca agent-context --json`, `orca skills get orca-cli` and `orca skills get orchestration`

Orca is an Electron agent workspace app backed by a local daemon and driven by its `orca` CLI. Workspaces are
registered Git repositories, worktrees or folder workspaces, each holding tabs, terminal panes and native chats.

Laima itself can run in either Orca surface:
- **Orca terminal** (`$TERM_PROGRAM` is `Orca`): your address is `$ORCA_TERMINAL_HANDLE` (`term_…`) and your workspace
  is `$ORCA_WORKTREE_ID`.
- **Orca native chat** (`$ORCA_STRUCTURED_SESSION` is `1`): `$ORCA_TERMINAL_HANDLE`, `$ORCA_WORKTREE_ID` and
  `$TERM_PROGRAM` are unset. Your address is `orca_session_id:$ORCA_AGENT_SESSION_ID`, and `orca agent list --json`
  (or `orca worktree ps --agent-wait --json`) gives your `worktreeId`.

A worker session can run on either of two Orca paths:
- **Supervised worker (`orca orchestration worker-start`)**: Orca launches the worker in a registered workspace (or
  new worktree / paired server) as a structured chat or terminal, injects `ask` / `worker_done` commands, tracks
  liveness and transcript via `worker-list` / `worker-read`, supports `dispatch:<id>` follow-ups, and closes the
  worker cleanly via `worker-release`. Use this when the task runs in a registered workspace and needs only `--agent`,
  `--model` and `--effort` (for Codex, structured workers run unrestricted with approval policy `never`).
- **Terminal tab (`orca terminal create`)**: use when a step needs an unregistered folder, custom harness argv
  (`--add-dir`, `--resume`, non-default sandbox/approval flags) or explicit pane/tab control. Optionally attach Orca
  supervision to that tab with `orca orchestration worker-start --terminal <handle>` after `tui-idle`.

Orca's CLI also answers outside Orca sessions, but `orca orchestration send` requires a live sender session
(`$ORCA_TERMINAL_HANDLE`, `$ORCA_AGENT_SESSION_ID` or `--from`). See § Gotchas and `orca/gotchas.md` beside this
file for shared Orca pitfalls; `*(read, not run)*` marks an answer taken from Orca's guides or schema and not yet run
live. Orca bundles its own skills (`orca skills list`), so there is no companion skill in Laima.

## Start a task session

Where a project works in a new git worktree, Orca creates external managed worktrees under
`~/orca/workspaces/<repo>/<name>`, outside the main checkout and registered as their own Orca workspaces: run
`orca worktree create --repo <selector> --name <name> --branch <branch> --base-branch <ref> --no-parent --json`
before opening a terminal tab (omitting `--activate` keeps the user's view put), or pass `--worktree new-top-level`
to `worker-start` below *(inline creation read, not run)*.

### Supervised worker (registered workspace, standard model/effort)

```sh
orca orchestration worker-start --environment local --worktree <workspace-selector> \
  --agent <agent> --model <model> --effort <level> \
  --task-title "<name>" --spec-file "<brief-file>" --keep-open --json
```

- `--environment local` pins the start to this machine; use `--on <server>` for a paired server *(read, not run)*.
- `--agent` takes Orca's agent ID (`claude` for Claude Code, `codex` for Codex, `antigravity` for Antigravity CLI).
  `--effort` requires `--model`.
- `--worktree` accepts `current`, an existing selector (`id:<repoId>::<path>`, `path:<dir>`), `new-child` or
  `new-top-level` (with `--name` / `--repo`).
- `--keep-open` prevents Orca's 2-minute auto-close from closing the worker before Laima verifies its outcome and
  releases it (`finish` step 4).
- Record `result.runId`, `result.taskId`, `result.dispatchId`, `result.mode` (`structured` or `terminal`) and
  `result.terminal` in the task record.

### Terminal tab (custom folder, resume or extra harness flags)

Each terminal worker gets its own tab opened in the background (without `--focus`, so the user's current view stays
put). Every terminal belongs to a registered Orca workspace
([registered workspace](orca/gotchas.md#every-terminal-belongs-to-a-registered-workspace)): pick the workspace for the
project's checkout (`orca worktree list --json` or `orca worktree ps --json`, using `id:<repoId>::<path>`), or fall
back to a registered folder workspace (such as your own workspace) when the task's folder is not registered.

```sh
orca terminal create --worktree <workspace-selector> --title "<name> [laima task=<task-id>]" \
  --command 'cd <session-folder> && <harness argv>' --json
```

- `<session-folder>` is the folder `launch` step 4 chose. Run the harness inside the login shell without `exec` so an
  exited harness drops back to the shell prompt and keeps its final screen readable
  ([`exec` exit](orca/gotchas.md#exec-in---command-drops-the-tab-and-loses-non-zero-exit-codes)).
- `<harness argv>` is harness adapter § Launch with a brief (§ Resume from a session id on resume). Single-quote the
  outer `--command` value and escape inner single quotes, or pass the brief as a file path so quoting stays simple.
  Orca's `bin/` holds no harness wrapper binaries, though its terminal shell integration defines `codex` and `claude`
  shell functions (`codex` prepends `-c shell_environment_policy.set.ORCA_*` and `--no-daemon`; `claude` wires Orca's
  hook plugin before `exec claude`).
- `<name>` is `launch` step 4's name (the project prefix is optional when the tab sits inside that project's
  workspace, and useful when several projects share one workspace). Put `<name>` first so narrow tab headers stay
  readable, followed by the tag `[laima task=<task-id>]`.
- Orca has no key-value labels on terminals, and `paneTitle` is not durable across turns
  ([`paneTitle` loss](orca/gotchas.md#panetitle-can-be-lost-at-creation-or-cleared-by-an-agent-turn)), so the tab
  title carries the tag. Tab titles survive agent title repaints (`terminals[].title`) and appear in `visualLayouts`,
  `worktree ps --agent-wait` (`conversationName`) and `agent list` (`title`).

1. Record the returned `result.terminal.handle`, `tabId`, `paneKey`, `worktreeId` and `processId` in the task record
   (`orca terminal show` omits `processId` and `paneKey`, so capture them from `create`).
2. Verify the running session: `orca terminal show --terminal <handle> --json` does not expose `foreground.cwd` or
   `foreground.argv`, so check the screen (`§ Read a session`) for the harness and folder. When project-required flags
   must be verified against the live argv, walk the descendants of the recorded `processId` (on macOS `processId` is
   `/usr/bin/login`, whose child is the login shell and grandchild is the harness):

   ```sh
   ps -eo pid=,ppid=,args= | awk -v r=<processId> '{p[$1]=$2;a[$1]=$0} END{s[r]=1;c=1;while(c){c=0;for(i in p)if(!s[i]&&s[p[i]]){s[i]=1;print a[i];c=1}}}'
   ```

3. To add Orca orchestration supervision (`worker_done`, `worker-read`, `dispatch:<id>`) to a custom-argv terminal,
   start the harness without an initial prompt, wait with `orca terminal wait --terminal <handle> --for tui-idle
   --timeout-ms 20000 --json`, and attach a task:

   ```sh
   orca orchestration worker-start --environment local --terminal <handle> \
     --task-title "<name>" --spec-file "<brief-file>" --keep-open --json
   ```

### Split helper panes, sidebar cards and adoption

A helper program the user wants to watch beside a worker goes in a split pane of the worker's tab:

```sh
orca terminal split --terminal <worker-handle> --direction vertical --command 'cd <folder> && <program>' --json
```

`terminal split --json` returns `.result.split.{handle, tabId, paneRuntimeId, leafId}` (without `processId`). The
split pane shares the worker's tagged `tabId`, so it appears under the task's tab in `§ See all sessions`; record its
handle and close it with its worker.

Where a task runs in its own Orca workspace, mirror short checkpoints onto the sidebar card and link its PR or issue:

```sh
orca worktree set --worktree <selector> --comment "<short status>" --workspace-status in-progress|in-review|completed --json
orca reference add <pr-or-issue-url> --worktree <selector> --json
```

`reference add` accepts PR, MR and issue URLs (bare repository URLs are rejected).

To adopt a session the user started, find its handle and current tab title in
`orca terminal list --include-visual-layouts --json` and tag the tab with:

```sh
orca terminal rename --terminal <handle> --title "<current-title> [laima task=<task-id> adopted]" --json
```

## See all sessions

```sh
orca orchestration worker-list --environment local --json
orca terminal list --include-visual-layouts --json | jq -r '
  (.result.visualLayouts // [] | [.. | objects | select(.tabId? and .title? and (.panes? != null))
    | {(.tabId): .title}] | add // {}) as $tabs
  | .result.terminals[]
  | ($tabs[.tabId] // "") as $tab
  | select($tab | contains("[laima task="))
  | [.handle, .worktreeId, $tab, (.agentIdentity // "-")] | @tsv'
# one task's: select($tab | test("\\[laima task=<task-id>( |\\])"))
orca worktree ps --agent-wait --json | jq -c '
  .result.worktrees[].agents[] | {address, paneKey, agentType, state, programStatus, agentWait, conversationName}'
orca agent list --json
```

Run `orca terminal list --json` without the tab-title filter to see all live terminals, including untagged user
sessions. `worker-list` lists supervised dispatches (`dispatchId`, `taskId`, `state`, `liveness`, `terminalState`);
`worktree ps --agent-wait` joins each terminal handle (`address`) or `paneKey` to its live status from Orca's agent
hooks and program-status protocol (and lists native chats by `orca_session_id:<id>`); `agent list` also shows
`orcaSessionId` (once the agent first reports to Orca) and `lastAssistantMessage`.

| Listing shows | Means |
|-|-|
| `state: working` | A turn is running |
| `state: waiting` or `programStatus.state: blocked` (with `agentWait`) | Waiting on a person; check `programStatus.kind`, `programStatus.message` and `toolInput`, then read the screen |
| `state: done` or `idle` | The turn ended or the agent waits at its prompt. Check the outcome separately |
| `worker-list` `state: succeeded` / `failed` | Supervised worker settled via `worker_done`; check `liveness` and `terminalState` (`retained` until released) |
| `agentIdentity: null` on a live terminal | Plain shell or an unrecognized program: the harness exited back to the shell or never started. Read the screen |
| `orphaned: true` | Tab closed via `--tab` and PTY tearing down, or a detached PTY; recheck after a second or two |
| Handle absent from `terminal list` | Closed, exited cleanly via `exec`, or put to sleep (`agent list` can still list sleeping done agents *(read, not run)*) |

For a zero-token live usage check across connected accounts before a launch (`launch` § Which harness, model and
effort), run `orca account list --json`: `.result.rateLimits.claude` (5-hour, weekly and `extraUsage` spend cap) and
`.result.rateLimits.codex` (5-hour, weekly and `rateLimitResetCredits`) return immediately without spawning a harness.
When the user enables Orca's opt-in Antigravity usage meter (Settings -> Accounts -> Antigravity, off by default),
`.result.rateLimits.antigravity` also returns `session`, `weekly` and per-group `buckets`; when off or absent, read
Antigravity CLI usage from its own adapter (`adapters/harnesses/agy.md` § Remaining usage).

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

From the worker's own report via Orca mail.

- **Supervised workers (`worker-start`)**: Orca injects the worker's `ask` and `worker_done` commands automatically; no
  report block is needed in the brief beyond telling the worker to write its report file and finish with `worker_done`
  (`--outcome succeeded` or `failed`). When `worker_done` arrives, consume it with `orca orchestration check --json`
  (or act on the inline wake message in a native chat *(idle push wake read, not run)*).
- **Plain terminal workers (`terminal create`)**: copy the block that matches your own Orca surface, substituting your
  literal address (a variable in the worker's command would expand to the worker's own session).

When Laima runs in an **Orca terminal** (literal handle from `echo "$ORCA_TERMINAL_HANDLE"`):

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

When Laima runs in an **Orca native chat** (literal address `orca_session_id:<value of $ORCA_AGENT_SESSION_ID>`):

```
Write the message file first; a missing file stops the command before anything is sent. Send:
    orca orchestration send --to orca_session_id:<Laima's session id> --subject "[report <task-id> <role>]" --body-file '<message file>' --json
Confirm `"ok": true` in the JSON output. If the send fails or warns delivery is held, leave the report file and
stop — do not resend or fall back to `orca terminal send`.
```

When a report arrives in an Orca terminal, Orca wakes it with `You have 1 orchestration message. Run orca orchestration
check --terminal <handle>.` Run that `check` command (which marks the batch handled) and read the report body and the
report file. If user text landed in front of the wake line, return that text to the user
([draft gotcha](orca/gotchas.md#an-orchestration-wake-submits-a-draft-at-a-terminal-prompt)). In a native chat, mail
lands in the chat's durable mailbox without a terminal-only warning; when the chat is idle, Orca delivers an incoming
message whole inline (and marks it consumed, so a follow-up `orca orchestration check --json` returns empty), and
`orca orchestration check --json` consumes any unread mail at any time. End your turn to leave room for incoming
reports; a foreground wait keeps both the user and reports out of your session. When an expected report is missing,
check `orca orchestration check --peek --json`, the report file (`launch` step 7), and `worker-read` or the worker's
screen.

For a session that will not report, wait in the background with `orca terminal wait --terminal <handle> --for tui-idle
--timeout-ms <ms> --json` (or `--for exit` for a non-interactive command).

## What you are not told

For plain terminal workers, everything except a worker's mail: a session that blocked on a dialog (the user may be
notified, not you), exited or crashed back to its shell, stopped without reporting, hung in `working`, or failed to
start. Supervised `worker-start` workers escalate unexpected process exits to the Run inbox *(exit escalation read,
not run)*, while dialogs and stalls still need inspection. Check `worker-list`, your tagged terminals and
`worktree ps --agent-wait` at the start of each turn. Tabs without your `[laima task=…]` tag belong to the user.

## Read a session

- **Supervised worker:** `orca orchestration worker-read --dispatch <dispatchId> --json` reads transcript and lifecycle
  state for both structured chats and terminal workers.
- **Rendered screen:** `orca terminal read --terminal <handle> --screen --json`. `result.terminal.tail` is a JSON array
  of lines (`jq -r '.result.terminal.tail[]'`); check that `result.terminal.source` is `"screen"`
  (`"screen-unavailable"` means Orca fell back to raw accumulated output).
- **Accumulated history:** `orca terminal read --terminal <handle> --limit <n> --json` (strip-escaped stream; page
  with `--cursor <nextCursor>`). Unsuitable for TUIs that repaint; prefer `--screen`.
- **Agent transcript:** `orca agent read <orcaSessionId> --limit 20 --json` reads the conversation history directly
  without touching the terminal screen (both terminal transcripts and native chats), using the `orcaSessionId` from
  `orca agent list --json`.
- **Cross-harness session search:** when Agent Session Search is enabled (`orca search --index-status --json` shows
  `enabled: true`), `orca search "<phrase>" --path <dir> --json` searches past conversations across indexed harnesses
  and returns each hit's `resumeCommand`.

## Message a session

- **Supervised worker (active or follow-up after settlement):**

  ```sh
  orca orchestration send --to dispatch:<dispatchId> --subject '<topic>' --body-file '<file>' --json
  ```

  On a settled worker, this starts a follow-up task and returns a new `result.dispatchId` (`delivery: "follow_up"`,
  `followUpOf: <old>`). Record the new `dispatchId` in the task record: custody moves to it
  ([supervised release](orca/gotchas.md#native-chat-tabs-have-no-cli-close-command)).
- **Direct prompt into a worker terminal:** read the target's rendered screen first (`§ Read a session`) to confirm the
  expected harness, no open dialog or picker, and no unsent user draft at the prompt.

  ```sh
  orca terminal send --terminal <handle> --text '<text>' --enter --wait-submit 10 --json
  ```

  Orca bracketed-pastes the text, waits for render quiet before pressing Enter (preventing Codex from leaving text
  unsent in its input), refuses with `agent_prompt_blocked` if a permission or trust prompt is open, and returns
  `result.send.prompt.stages` (`["input_accepted", "turn_started"]` proves the turn began) plus a `requestId` for
  `--retry-request <id>` after an ambiguous transport error. Immediately after confirming a trust prompt on `agy`,
  `--wait-submit` can still report `observation: "permission"` while the prompt state clears even though the turn has
  started: read `--screen` before reissuing with `--retry-request`. Pass long content as a file path.
- **Structured mail (peer terminal, native chat, or Orca bot):** works from any live Orca terminal or native chat and
  delivers through the target's mailbox:

  ```sh
  orca orchestration send --to <handle|orca_session_id:id|bot:name> --subject '<topic>' --body-file '<file>' --json
  ```

  Do not send mail to a terminal whose agent has already exited
  ([held mail](orca/gotchas.md#held-orchestration-mail-flushes-into-the-shell-if-the-agent-exits)).

## Close a session

Close a session only when the task record (and, for terminal tabs, its `[laima task=<task-id>]` tag without `adopted`)
establishes that you launched it. If a tagged tab has no record, leave it and tell the user. Close an `adopted` session
only at the user's request.

### Supervised worker (`worker-start`)

Use the latest `dispatchId` recorded for the worker (after any `follow_up`, use the follow-up's `dispatchId`):

```sh
orca orchestration worker-release --dispatch <dispatchId> --json
```

For a worker started directly by `worker-start`, this closes its chat or terminal (`state: "released"`,
`processAction: "closed_agent_terminal"`) and archives its transcript. Use `orca orchestration worker-stop --dispatch
<dispatchId> --json` to stop an unsettled worker *(read, not run)*. If the worker was attached to an externally created
`--terminal`, `worker-release` leaves the terminal open (`state: "retained", reason: "user_requested"`), so close that
terminal with the steps below.

### Terminal tab (`terminal create`)

1. End the harness cleanly first when its adapter asks for an orderly exit (for Codex, send `Ctrl+C` with
   `orca terminal send --terminal <handle> --text $'\x03' --json`, wait a moment, and confirm on `--screen` that it
   returned to the shell prompt and `agentIdentity` is `null`).
2. Read any remaining output you need, then close the pane:

   ```sh
   orca terminal close --terminal <handle> --json
   ```

   Without `--tab`, this kills that pane's PTY synchronously (`ptyKilled: true`): on a split tab it leaves sibling
   panes open, and on a single-pane tab it removes the tab immediately with no orphan window. Pass `--tab` only when
   closing a whole multi-pane tab at once, and wait a couple of seconds before confirming absence
   ([async `--tab` close](orca/gotchas.md#terminal-close---tab-tears-down-the-pty-asynchronously)).
3. Confirm the handle is absent from `orca terminal list --json`.

Leave the Orca app, daemon, workspaces (`orca worktree rm`) and the user's other tabs alone unless the task's own
cleanup explicitly removes a worktree you created.

## What the user is notified of without you

Orca shows workspace attention state in the sidebar (`permission`, unread dot), posts desktop notifications according
to Settings > Notifications, and pushes alerts to a paired Orca mobile app when an agent needs input or finishes a
turn *(desktop and mobile notification triggers read, not run)*. For silent events (such as a harness exiting back to
a shell or a prompt Orca did not classify), mark the workspace unread with
`orca worktree set --worktree <selector> --unread --json` (and clear with `--read`), and tell the user directly.

## After a reboot

*(read, not run)* Orca's daemon keeps workspace definitions and saved agent-resume state across restarts, while
runtime-issued terminal handles (`term_…`) become stale (`terminal_handle_stale`). Sleeping workspaces reopen their
saved terminals and agents only when activated.

After a reboot, logout or Orca restart, start again in an Orca terminal or native chat so your address is fresh, then
inspect `orca orchestration worker-list --environment local --json`, `orca terminal list --include-visual-layouts
--json`, `orca agent list --json` and each open task record. For each step that still needs a session: if its tab and
agent came back, record the new handle, re-apply its tab-title tag if missing, and message it your new report address;
if only a shell returned or the tab is gone, close any leftover shell you launched and resume the step via `launch`
§ Resume a closed session in its original folder with its recorded flags and your new address. Adopted sessions are the
user's to restart.

## Gotchas

Shared Orca facts live in `orca/gotchas.md`, each under its own heading. Those that bear on Laima's steps:
- § Every terminal belongs to a registered workspace.
- § `paneTitle` can be lost at creation or cleared by an agent turn.
- § `exec` in `--command` drops the tab and loses non-zero exit codes.
- § An orchestration wake submits a draft at a terminal prompt.
- § Held orchestration mail flushes into the shell if the agent exits.
- § `terminal close --tab` tears down the PTY asynchronously.
- § Native chat tabs have no CLI close command.
- § A subagent inside your harness acts as you.
- § Managed agent status hooks.
- § Central MCP servers inject into native chats and reload their server.
