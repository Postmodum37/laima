# Orca adapter

Version checked: Orca 1.4.287

Release notes: https://github.com/stablyai/orca/releases

Tool guide: `orca --help`, `orca agent-context --json`, `orca skills get orca-cli` and `orca skills get orchestration`

Orca is an Electron agent workspace app backed by a local daemon and driven by `orca`. Laima runs in either surface:
- **Orca terminal** (`$TERM_PROGRAM` is `Orca`): address `$ORCA_TERMINAL_HANDLE` (`term_…`), workspace
  `$ORCA_WORKTREE_ID`.
- **Orca native chat** (`$ORCA_STRUCTURED_SESSION` is `1`): `$ORCA_TERMINAL_HANDLE`, `$ORCA_WORKTREE_ID` and
  `$TERM_PROGRAM` are unset; address `orca_session_id:$ORCA_AGENT_SESSION_ID`, `worktreeId` from `orca agent list
  --json` or `orca worktree ps --agent-wait --json`.

Workers run as a **supervised worker** (`worker-start`: registered workspace, standard `--agent`/`--model`/`--effort`)
or a **terminal tab** (`terminal create`: unregistered folder, custom argv/resume, pane control). `orchestration send`
needs a live sender session (`$ORCA_TERMINAL_HANDLE`, `$ORCA_AGENT_SESSION_ID` or `--from`). `*(read, not run)*` marks
unverified guide/schema facts. Orca ships its own skills (`orca skills list`), so Laima ships none.

## Start a task session

Where a project uses a new git worktree, Orca creates external managed worktrees under
`~/orca/workspaces/<repo>/<name>` registered as their own workspaces: run
`orca worktree create --repo <selector> --name <name> --branch <branch> --base-branch <ref> --no-parent --json`
before opening a tab (omitting `--activate` keeps the user's view put), or pass `--worktree new-top-level` to
`worker-start` *(inline creation read, not run)*.

### Supervised worker (registered workspace, standard model/effort)

```sh
orca orchestration worker-start --environment local --worktree <workspace-selector> \
  --agent <agent> --model <model> --effort <level> \
  --task-title "<name>" --spec-file "<brief-file>" --keep-open --json
```

- `--environment local` pins locally (`--on <server>` for paired server *(read, not run)*). `--agent` is `claude`,
  `codex` or `antigravity` (`--effort` needs `--model`; Codex structured workers run unrestricted, approval `never`).
- `--worktree`: `current`, `id:<repoId>::<path>`, `path:<dir>`, `new-child` or `new-top-level` (`--name`/`--repo`).
  `--keep-open` prevents Orca's 2-minute auto-close before `finish` step 4.
- Record `result.runId`, `taskId`, `dispatchId`, `mode` (`structured`|`terminal`) and `terminal`.

### Terminal tab (custom folder, resume or extra harness flags)

Open a background tab (no `--focus`) in a registered workspace
([registered workspace](orca/gotchas.md#every-terminal-belongs-to-a-registered-workspace)): project checkout
(`orca worktree list --json` / `worktree ps --json`, `id:<repoId>::<path>`), else a registered folder workspace (e.g.
your own).

```sh
orca terminal create --worktree <workspace-selector> --title "<name> [laima task=<task-id>]" \
  --command 'cd <session-folder> && <harness argv>' --json
```

- `<session-folder>` from `launch` step 4; `<harness argv>` from harness adapter § Launch with a brief (§ Resume from
  a session id on resume). Omit `exec` so exits leave the screen readable
  ([`exec` exit](orca/gotchas.md#exec-in---command-drops-the-tab-and-loses-non-zero-exit-codes)). Pass the brief path.
- Put `<name>` (`launch` step 4) before `[laima task=<task-id>]` on the tab title
  ([`paneTitle` loss](orca/gotchas.md#panetitle-can-be-lost-at-creation-or-cleared-by-an-agent-turn)).
- Record `result.terminal.{handle, tabId, paneKey, worktreeId, processId}` (`terminal show` omits `processId` and
  `paneKey`). Check `--screen` (§ Read a session) to verify harness and folder.

For live `processId` argv checks, `worker-start --terminal` attachment or shell wrappers, read
[`orca/reference.md`](orca/reference.md#terminal-tab-details). For split helper panes, sidebar cards/PR links or
adoption, read [`orca/reference.md`](orca/reference.md#split-panes-sidebar-cards-and-adoption).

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

Run `orca terminal list --json` unfiltered to see untagged user terminals. `worker-list` lists supervised dispatches;
`worktree ps --agent-wait` joins terminal handles and native chats (`orca_session_id:<id>`) to live hook status;
`agent list` adds `orcaSessionId` and `lastAssistantMessage`.

| Listing shows | Means |
|-|-|
| `state: working` | Turn running |
| `state: waiting` or `programStatus.state: blocked` (with `agentWait`) | Waiting on a person; check `kind`, `message`, `toolInput`, then read screen |
| `state: done` or `idle` | Turn ended or waiting at prompt; check outcome separately |
| `worker-list` `succeeded` / `failed` | Settled via `worker_done`; check `liveness` and `terminalState` (`retained` until released) |
| `agentIdentity: null` on a live terminal | Plain shell or unrecognized program (exited or never started); read screen |
| `orphaned: true` | Async `--tab` teardown or detached PTY; recheck after a couple of seconds |
| Handle absent from `terminal list` | Closed, exited via `exec`, or sleeping (`agent list` may still list sleeping done agents *(read, not run)*) |

For zero-token live usage before a launch (`launch` § Which harness, model and effort), run `orca account list --json`:
`.result.rateLimits.claude` (5h, weekly, `extraUsage`) and `.result.rateLimits.codex` (5h, weekly,
`rateLimitResetCredits`) return immediately; `.result.rateLimits.antigravity` (`session`, `weekly` and per-group
`buckets`) returns when Orca's opt-in Antigravity meter is enabled (Settings -> Accounts -> Antigravity), else read
`adapters/harnesses/agy.md` § Remaining usage.

## Waiting on the user

On a trust, permission or question prompt, `orca worktree ps --agent-wait --json` reports `state: waiting`
(`programStatus.state: blocked`, with `kind` and `message`), and `terminal show` populates `agentWait`.
`terminal send --text … --enter` refuses with `agent_prompt_blocked`, and `orchestration send` queues and holds its
wake note. Apply root `AGENTS.md` § Authority; to answer a dialog in your authority with raw escape bytes or free
text, read [`orca/reference.md`](orca/reference.md#answering-a-dialog-in-your-authority).

## How you learn a session finished

From the worker's report via Orca mail.

- **Supervised workers (`worker-start`):** Orca injects `ask` and `worker_done`; tell the worker to write its report
  file and finish with `worker_done` (`--outcome succeeded|failed`). Consume via `orca orchestration check --json` (or
  act on the inline wake in a native chat *(idle push wake read, not run)*).
- **Plain terminal workers (`terminal create`):** copy the block for your surface with your literal address (a shell
  variable would expand to the worker's own session).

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

In an Orca terminal, Orca wakes you with `You have 1 orchestration message. Run orca orchestration check --terminal
<handle>.` Run `check` (marks batch handled) and read both body and report file; return any user draft submitted ahead
of the wake ([draft gotcha](orca/gotchas.md#an-orchestration-wake-submits-a-draft-at-a-terminal-prompt)). In a native
chat, idle mail delivers inline (already consumed, so a follow-up `check` is empty), and `orca orchestration check
--json` consumes unread mail anytime. End your turn to receive reports; never foreground-wait. On a missing report,
check `orca orchestration check --peek --json`, the report file (`launch` step 7), and `worker-read` or `--screen`.
For a session that will not report (`orca terminal wait`), read
[`orca/reference.md`](orca/reference.md#non-reporting-wait-history-paging-and-session-search).

## What you are not told

For plain terminal workers, everything except mail: dialogs (user may be notified, not you), exits/crashes to shell,
silent stops, `working` hangs or failed starts. Supervised workers escalate unexpected exits to the Run inbox *(read,
not run)*; dialogs and stalls still need inspection. Check `worker-list`, tagged terminals and `worktree ps
--agent-wait` each turn. Untagged tabs are the user's.

## Read a session

- **Supervised:** `orca orchestration worker-read --dispatch <dispatchId> --json` (transcript and lifecycle).
- **Screen:** `orca terminal read --terminal <handle> --screen --json` (`jq -r '.result.terminal.tail[]'`; confirm
  `result.terminal.source` is `"screen"`, not `"screen-unavailable"`).
- **Transcript:** `orca agent read <orcaSessionId> --limit 20 --json` (`orcaSessionId` from `agent list`).

For history paging (`--limit`/`--cursor`) or cross-harness `orca search`, read
[`orca/reference.md`](orca/reference.md#non-reporting-wait-history-paging-and-session-search).

## Message a session

- **Supervised worker (active or settled follow-up):**
  ```sh
  orca orchestration send --to dispatch:<dispatchId> --subject '<topic>' --body-file '<file>' --json
  ```
  On a settled worker, this starts a `follow_up` and returns a new `result.dispatchId`; record it because custody moves
  to it ([supervised release](orca/gotchas.md#native-chat-tabs-have-no-cli-close-command)).
- **Direct prompt into a worker terminal:** check `--screen` first (expected harness, no dialog/picker or user draft):
  ```sh
  orca terminal send --terminal <handle> --text '<text>' --enter --wait-submit 10 --json
  ```
  Bracketed-pastes, waits for render quiet before Enter, refuses on `agent_prompt_blocked`, and returns
  `result.send.prompt.stages` (`["input_accepted", "turn_started"]` proves the turn began, not that the intended result
  landed) plus `requestId` for `--retry-request <id>` after an ambiguous transport error. Right after confirming an
  `agy` trust prompt, `--wait-submit` can still report `observation: "permission"` even though the turn started: check
  `--screen` before retrying. Pass long content as a file path.
- **Structured mail (peer terminal, native chat, or Orca bot):**
  ```sh
  orca orchestration send --to <handle|orca_session_id:id|bot:name> --subject '<topic>' --body-file '<file>' --json
  ```
  Never mail a terminal whose agent has exited
  ([held mail](orca/gotchas.md#held-orchestration-mail-flushes-into-the-shell-if-the-agent-exits)).

## Close a session

Close only when the task record (and for terminal tabs, `[laima task=<task-id>]` without `adopted`) proves you
launched it. Leave unrecorded tagged tabs and tell the user; close `adopted` only on request.

### Supervised worker (`worker-start`)

Run with the latest recorded `dispatchId` (including any `follow_up`):
```sh
orca orchestration worker-release --dispatch <dispatchId> --json
```
Closes directly launched chats/terminals and archives transcript (`worker-stop --dispatch <dispatchId> --json` stops an
unsettled worker *(read, not run)*). If attached to an external `--terminal`, `worker-release` leaves it `retained`;
close it below.

### Terminal tab (`terminal create`)

1. Run any orderly exit required by the harness adapter (for Codex: `orca terminal send --terminal <handle> --text
   $'\x03' --json`, confirm shell prompt on `--screen` and `agentIdentity: null`).
2. Read any remaining output, then close synchronously without `--tab`:
   ```sh
   orca terminal close --terminal <handle> --json
   ```
   Pass `--tab` only for a whole multi-pane tab and wait before checking absence
   ([async `--tab` close](orca/gotchas.md#terminal-close---tab-tears-down-the-pty-asynchronously)).
3. Confirm absence in `orca terminal list --json`. Leave the Orca app, daemon, workspaces and user tabs alone unless
   task cleanup removes a task worktree.

## What the user is notified of without you

Orca shows sidebar attention state (`permission`, unread dot), desktop alerts (Settings > Notifications) and mobile
pushes when an agent needs input or finishes *(read, not run)*. For silent events (exits back to shell, unclassified
prompts), mark unread with `orca worktree set --worktree <selector> --unread --json` (`--read` clears) and tell the
user directly.

## After a reboot

*(read, not run)* Orca's daemon keeps workspace definitions and resume state across restarts, while runtime terminal
handles (`term_…`) go stale (`terminal_handle_stale`). Start a fresh lead session and follow
[`orca/reference.md`](orca/reference.md#after-a-reboot).

## Gotchas

Before starting, messaging or closing a session, check the matching heading in [`orca/gotchas.md`](orca/gotchas.md).
