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

For a plain terminal worker (`terminal create`), copy the block for Laima's surface into the brief with her literal
address.

### Laima in an Orca terminal

Her handle comes from `echo "$ORCA_TERMINAL_HANDLE"` in her own session:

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

### Laima in an Orca native chat

Her address is `orca_session_id:<value of $ORCA_AGENT_SESSION_ID>`:

```
Write the message file first; a missing file stops the command before anything is sent. Send:
    orca orchestration send --to orca_session_id:<Laima's session id> --subject "[report <task-id> <role>]" --body-file '<message file>' --json
Confirm `"ok": true` in the JSON output. If the send fails or warns delivery is held, leave the report file and
stop — do not resend or fall back to `orca terminal send`.
```

### Supervised worker reporting to an Orca terminal

When Laima runs in an Orca terminal, a supervised worker's `worker_done`, `ask` or `escalation` wakes her with the same
draft hazard (`escalation`'s wake of a terminal *(read, not run)*). Put this ahead of the supervised send block in
`orca.md` § How you learn a session finished, with her literal handle:

```
Before `worker_done`, `ask` or `escalation`, run:
    orca terminal read --terminal <Laima's handle> --screen --json
Send only when Laima's agent is at an empty main prompt (including during a turn) with no user draft typed at
the prompt, no picker or dialog open, and no shell prompt showing. If a draft, picker, dialog or shell is visible,
wait 30 seconds as a command of its own (`sleep 30` or your harness's timer) and recheck, up to 30 times. If her
prompt never clears or stays unclear, stop and leave the report file for her.
```

## Lead-launched children

A lead session starts its authorized children as supervised workers ([`orca.md`](../orca.md)
§ Start a task session) with itself as starter, so their `worker_done` and `ask` reach it; the
draft-guard block above applies with the lead's literal handle when it runs in an Orca terminal.
It releases each child by dispatch and proves the `worker-list` clean before reporting. Parallel
mutable slices start with `--worktree new-top-level` (with the creation flags in [`orca.md`](../orca.md)
§ Start a task session); supervision keeps their dispatches and mail grouped under the lead as starter.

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

## Account usage before a launch

For zero-token live usage before a launch (`launch` § Which harness, model and effort), read `.result.rateLimits`
from `orca account list --json`: `claude` and `codex` (5h, weekly) always, `antigravity` (`session`, `weekly`,
`buckets`) while Orca's "Antigravity usage" switch is on (on by default; Settings -> Appearance in Orca 1.4.292).
With it off, `antigravity.status` reads `unavailable`: use `adapters/harnesses/agy.md` § Remaining usage instead.

## Removing a task worktree at finish

In `finish` step 5, remove an Orca-created task worktree with
`orca worktree rm --worktree <selector> --delete-branch --json`; a branch Orca cannot prove merged
(e.g. squash-merged) stays, for `git branch -D` once step 5 proves it landed.
