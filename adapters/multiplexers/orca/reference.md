# Orca reference: cold-path operations

Cold-path procedures and details linked from [`orca.md`](../orca.md).

## Terminal tab details

### Shell-integration wrappers

Orca's `bin/` holds no harness wrapper binaries, though its terminal shell integration defines `codex` and `claude`
shell functions (`codex` prepends `-c shell_environment_policy.set.ORCA_*` and `--no-daemon`; `claude` wires Orca's
hook plugin before `exec claude`). Single-quote the outer `--command` value in `orca terminal create` and escape inner
single quotes, or pass the brief as a file path so quoting stays simple.

### Verifying live process argv via `processId`

`orca terminal show --terminal <handle> --json` does not expose `foreground.cwd`, `foreground.argv`, `processId` or
`paneKey`, so record the last two from `orca terminal create`. When
project-required flags must be verified against the live argv, walk the descendants of the `processId` recorded from
`orca terminal create` (on macOS `processId` is `/usr/bin/login`, whose child is the login shell and grandchild is the
harness):

```sh
ps -eo pid=,ppid=,args= | awk -v r=<processId> '{p[$1]=$2;a[$1]=$0} END{s[r]=1;c=1;while(c){c=0;for(i in p)if(!s[i]&&s[p[i]]){s[i]=1;print a[i];c=1}}}'
```

### Attaching supervision to a custom-argv terminal

To add Orca orchestration supervision (`worker_done`, `worker-read`, `dispatch:<id>`) to a custom-argv terminal:

1. Start the harness in the terminal without an initial prompt.
2. Wait for the harness prompt with:
   ```sh
   orca terminal wait --terminal <handle> --for tui-idle --timeout-ms 20000 --json
   ```
3. Attach the task:
   ```sh
   orca orchestration worker-start --environment local --terminal <handle> \
     --task-title "<name>" --spec-file "<brief-file>" --keep-open --json
   ```

Note that `worker-release` leaves externally attached `--terminal` tabs open (`state: "retained", reason:
"user_requested"`), so close the terminal tab afterwards per `orca.md` § Close a session.

### Direct prompt sends

`orca terminal send --text '<text>' --enter --wait-submit <s>` bracketed-pastes the text, waits for render quiet
before Enter, refuses on `agent_prompt_blocked`, and returns `result.send.prompt.stages` plus a `requestId`. After an
ambiguous transport error, retry with `--retry-request <requestId>` rather than a fresh send. Right after confirming an
`agy` trust prompt, `--wait-submit` can still report `observation: "permission"` even though the turn started: check
`--screen` before retrying. Pass long content as a file path.

## Report blocks for plain terminal workers

For a native chat, copy this send with the recipient's literal session id (from its own `$ORCA_AGENT_SESSION_ID`):

```
orca orchestration send --to orca_session_id:<id> --subject "[report <task-id> <role>]" --body-file '<message file>' --json
```

For an **exclusively task-owned terminal** using native mail, substitute its literal live handle for
`orca_session_id:<id>`. Before sending, check `orca terminal read --terminal <handle> --screen --json` for the
assigned harness with empty main input and no dialog. On a draft, picker or unclear screen, wait 30 seconds and
recheck up to 30 times, then report undelivered. Never send to an exited agent: held mail can land in its shell.
A stored or held message is not receipt; look for the recipient's action. Do not retry an uncertain send or paste
into a terminal. For a shared terminal use [the harness route](../orca.md#how-you-learn-a-session-finished).

## Native dispatch ownership

Orca routes a supervised report to its live creator Dispatch, otherwise to its Run inbox, even with an explicit
`--to`. A terminal consumer can receive a typed pointer plus Enter. An unfiltered `check --wait` on that inbox
preempts pointers while registered, not before registration or between batches/timeouts. Neither a screen check
nor a numbered file provides a persistent guard. *(Orca 1.4.290 source; not run.)*

- **Choose before dispatch.** Use a plain terminal worker for ordinary work from a shared terminal. If the task
  needs Orca supervision, start it **from** a task-owned native chat. When one must be opened, use
  `orca agent launch --agent <agent> --worktree <selector> --model <model> --effort <level> --surface chat --json`.
  Verify `result.outcome.kind` is `structured`, not a terminal fallback, before assigning it. Record the chat's
  session id, workspace and lifecycle responsibility. It owns `worker-start --keep-open` and native settlement.
  If the workflow lead is elsewhere, the worker addresses its **one numbered handoff** to that lead using its
  file wait or Codex queue; it still sends the same reference in native `ask` or `worker_done`. Only the lead
  takes the workflow action. For a decision, the lead returns the authorized answer with that reference to the chat,
  which matches the open question and replies by native message id. The worker receiving the reply must be a
  chat or exclusively task-owned terminal. Release settled children first. A directly launched chat has
  [no CLI close](gotchas.md#native-chat-tabs-have-no-cli-close-command); record the UI-close hold and its owner.
- **Already dispatched to a shared terminal:** arm the shared lead's file wait (Codex: queue) for the worker's
  numbered handoff. Keep the worker open. For a task-owned top-level Run, have a clean, authorized native chat
  with no other bound Run call `orca orchestration run-use --id <runId> --json` in its **own** session; verify
  `run-current --json` there and the original Task and Dispatch via `worker-show --dispatch <id> --json`.
  Only then have the original worker send its preamble's native completion or question. The lead handles the
  numbered handoff once; native confirmation updates settlement only. A Run rebind does **not** retarget a
  live creator Dispatch. If another task owns the Run, a nested creator still owns the inbox, or Orca refuses
  the rebind, surface the actual ownership conflict via the safe handoff. Do not take over another Run or release
  an unsettled worker. Use an exclusive native owner before allowing the outstanding pointer.
- **Before release**, confirm the original Dispatch and Task have the expected outcome, not just stored mail or
  a report file. For an ambiguous native result inspect the lifecycle and follow the original mutation's
  `--retry-request` recovery. Never send a new completion or repeat an action already applied from the file.

## Split panes, sidebar cards and adoption

### Split helper panes

A helper program the user wants to watch beside a worker goes in a split pane of the worker's tab:

```sh
orca terminal split --terminal <worker-handle> --direction vertical --command 'cd <folder> && <program>' --json
```

`terminal split --json` returns `.result.split.{handle, tabId, paneRuntimeId, leafId}` (without `processId`). The
split pane shares the worker's tagged `tabId`, so it appears under the task's tab in `orca.md` § See all sessions;
record its handle and close it with its worker.

### Sidebar status cards and PR/issue references

Where a task runs in its own Orca workspace, mirror short checkpoints onto the sidebar card and link its PR or issue:

```sh
orca worktree set --worktree <selector> --comment "<short status>" --workspace-status in-progress|in-review|completed --json
orca reference add <pr-or-issue-url> --worktree <selector> --json
```

`reference add` accepts PR, MR and issue URLs (bare repository URLs are rejected).

### Adopting a user-started session

Find the session's handle and current tab title in `orca terminal list --include-visual-layouts --json` and tag the
tab with:

```sh
orca terminal rename --terminal <handle> --title "<current-title> [laima task=<task-id> adopted]" --json
```

## Answering a dialog in your authority

Orca has no named key verbs. For a dialog within your authority (`AGENTS.md` § Authority):

1. Read the rendered screen (`orca.md` § Read a session).
2. Send raw escape bytes without `--enter`:
   - Down: `--text $'\x1b[B'`
   - Up: `--text $'\x1b[A'`
   - Escape: `--text $'\x1b'`
3. Read the screen again to confirm the intended option is selected.
4. Confirm with `orca terminal send --terminal <handle> --enter --json`.

For a free-text option, select `Type something.`, send the literal text with `--text '<answer>'` and no `--enter`,
read it on the screen, then send `--enter` *(free-text flow read, not run)*. Raw sends without `--enter` bypass the
prompt guard, so use them only on dialogs within your authority.

## Non-reporting wait, history paging and session search

- **Non-reporting session wait:** run in the background:
  ```sh
  orca terminal wait --terminal <handle> --for tui-idle --timeout-ms <ms> --json
  ```
  Use `--for exit` for a non-interactive command.
- **Accumulated history paging:** `orca terminal read --terminal <handle> --limit <n> --json` returns a strip-escaped
  stream (page with `--cursor <nextCursor>`). Unsuitable for TUIs that repaint; prefer `--screen`.
- **Cross-harness session search:** when Agent Session Search is enabled (`orca search --index-status --json` shows
  `enabled: true`), `orca search "<phrase>" --path <dir> --json` searches past conversations across indexed harnesses
  and returns each hit's `resumeCommand`.

## Helper bots

Orca bots are helpers the user runs on schedules or events. Leave their schedules, memory and items to the user
unless asked, and do not poll them. Read first: these commands cost no tokens and wake no bot.

```sh
orca bot list --json                    # .result.bots[]: id, name, agent, paused, linked, specialty, chats
orca bot chats --bot "<bot>" --json     # .result.chats[]: id, title, lastActivityAt, lastAsked, lastSaid, home, closed
orca automations list --json            # .result.automations[]: id, name, bot.{botId, runsIn, resultsTo}
orca automations runs --id <automation-id> --limit 5 --json
                                        # .result.runs[]: status, trigger, chatSessionId, outputSnapshot.content
orca agent read <chat-id> --limit 2 --json    # .result.entries[]: role, text
orca bot item list --bot "<bot>" [--link <pr-url>] [--all] --json
                                        # .result.items[]: number, title, status, doneMeans, question, links
```

A run's `chatSessionId` is the chat to `agent read`. Mail a bot only when what you read leaves the need open, because
mail wakes it and spends its tokens. A bot acts as the user, so hand work off only on the user's word, and never ask
one to post to a chat service (root `AGENTS.md` § Authority):

- **Ask** (each reply, which can be an acceptance before the answer, comes back as mail and wakes you):
  ```sh
  orca orchestration send --to "bot:<bot>" --type question --subject '<question>' --body-file '<file>' --json
  ```
- **Hand off** independent work the bot takes over, in a new chat so its Home Chat stays clean *(read, not run)*:
  ```sh
  orca orchestration send --to "bot:<bot>" --type handoff --chat new --subject '<task>' --body-file '<file>' --json
  ```
- **Answer a bot waiting on you** once, only what it asks *(read, not run)*:
  ```sh
  orca orchestration reply --id <message-id> --body-file '<file>' --json
  ```
  Answer this way rather than with `--type status`, which never wakes a bot.

## After a reboot

*(read, not run)* Orca's daemon keeps workspace definitions and saved agent-resume state across restarts, while
runtime-issued terminal handles (`term_…`) become stale (`terminal_handle_stale`). Sleeping workspaces reopen their
saved terminals and agents only when activated.

After a reboot, logout or Orca restart:
1. Start again in an Orca terminal or native chat so your address is fresh.
2. Inspect `orca orchestration worker-list --environment local --json`, `orca terminal list --include-visual-layouts
   --json`, `orca agent list --json` and each open task record.
3. For each step that still needs a session:
   - If its tab and agent came back, record the new handle, re-apply its tab-title tag if missing, and message it your
     new report address.
   - If only a shell returned or the tab is gone, close any leftover shell you launched and resume the step via
     `launch` § Resume a closed session in its original folder with its recorded flags and your new address.
4. Adopted sessions are the user's to restart.
