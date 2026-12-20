# Orca adapter

Version checked: Orca 1.4.315

Release notes: https://github.com/stablyai/orca/releases

Tool guide: `orca --help`, `orca agent-context --json`, `orca skills get orca-cli` and `orca skills get orchestration`

Orca is an Electron agent workspace app backed by a local daemon. Resolve the CLI once per session: `$ORCA_CLI_COMMAND`
when set, else `orca-dev` when `$ORCA_DEV_REPO_ROOT` is set, else `orca-ide` on Linux outside Orca terminals (bare
`orca` launches GNOME Orca), else `orca` (examples below write `orca`). Surfaces:
- **Orca terminal** (`$TERM_PROGRAM=Orca`): address `$ORCA_TERMINAL_HANDLE` (`term_…`), workspace `$ORCA_WORKTREE_ID`.
- **Orca native chat** (`$ORCA_STRUCTURED_SESSION=1`): `$ORCA_WORKTREE_ID` and `$TERM_PROGRAM` are unset; address
  `orca_session_id:$ORCA_AGENT_SESSION_ID`, workspace from `orca-view current`. In a supervised worker chat
  `$ORCA_TERMINAL_HANDLE` is `structworker_…` (`--from` sender only, not a PTY).

Start workers as a **supervised worker** (`orca orchestration worker-start`) by default; use `terminal create` only
for § Start a task session's fallback. `orchestration send` needs a live sender (`$ORCA_TERMINAL_HANDLE`,
`$ORCA_AGENT_SESSION_ID` or `--from`). Pin `--environment local` on local commands so ambient `ORCA_ENVIRONMENT` /
`ORCA_PAIRING_CODE` cannot retarget them (`account list` rejects `--environment`). Split retry flags: `--retry-request
<id>` for orchestration mutations, `terminal send`, `agent send` and non-`--agent` `worktree create` (never on
`worker-release` `release_unknown`); `--retry-launch <operationId>` for `worktree create --agent` and `agent launch`;
`--retry-split <leafId>` for `terminal split`. `orca status --json` checks runtime readiness. For routine Primary
reads, use `adapters/multiplexers/orca/scripts/orca-view` (resolves CLI, pins `--environment local`, shrinks raw JSON
by >90%; [`orca/reference.md`](orca/reference.md#context-efficiency-for-primary-sessions)). `*(read, not run)*` marks
unverified guide/schema facts. Orca ships its own skills (`orca skills list`), so Laima ships none.

## Start a task session

### Supervised worker (default)

```sh
# New task worktree: ~/orca/workspaces/<repo>/<name>, branch <prefix>/<name>
orca orchestration worker-start --environment local --worktree new-top-level --repo id:<repoId> --name <name> \
  [--base-branch <ref>] --agent <agent> --model <model> --effort <level> \
  --task-title "<name> [laima task=<task-id>]" --spec-file "<brief-file>" --keep-open --json
# Registered checkout, worktree or folder-kind repo: its .address.worktree (orca-view current / worktree ps)
orca orchestration worker-start --environment local --worktree 'id:<repoId>::<path>' \
  --agent <agent> --model <model> --effort <level> \
  --task-title "<name> [laima task=<task-id>]" --spec-file "<brief-file>" --keep-open --json
```

- `--agent` (`orca agent installed --json`, usable only with a harness adapter), `--model` (`orca-view models
  [--agent <id>] --match <substr>`, nonblank filter required) and `--effort` (needs `--model`; check `.efforts` — for
  Antigravity `xhigh`, pass a leveled `--model` id without `--effort`) replace harness argv. Settings and surfaces:
  [`orca/reference.md`](orca/reference.md#worker-start-settings-and-surfaces).
- A folder-kind repo (`repo add --kind folder` -> `id:<repoId>::<path>`) starts at its root, so the brief names the
  task subfolder (`folder:<repoId>` is refused `selector_not_found`; native group folders use `folder:<folderId>`).
  Use `orca-view current` (`orca worktree current --environment local --json`) for the current folder's selector.
- `worker-start` pre-checks neither CLI nor model: missing CLI times out (`agent_readiness`), and a bad model can
  return `ready` then escalate a failed first turn. When a start fails with `failedStage`, do not rerun it; recover
  with `worker-start --environment local --retry-of <dispatchId> --task <taskId>` (repeat `--on` on paired servers;
  three failed starts in one chain trip `circuit_broken`, `worker_done --outcome failed` does not count). Without a
  `failedStage` (such as `runtime_unavailable`), follow only what the CLI prints, including a rerun it asks for.
  Record every failed `dispatchId`: an abandoned `--keep-open` start stays `retained` until `worker-stop` and
  `worker-release`.
- Creation flags are refused on existing selectors (for an exact branch, see
  [`orca/reference.md`](orca/reference.md#context-efficiency-for-primary-sessions)). `--keep-open` (or
  `worker-keep-open --environment local --dispatch <id>`) cancels ~2m auto-release (`autoReleaseAt` appears in
  `worker-show` only when non-null); `new-child`/`new-top-level` starts are already `keepOpenByDefault`
  *(read, not run)*.
- Ready (`launch` step 6) on exit `0` with `result.state: "ready"`. Concise exit `0` without it is unobserved
  (`--full` exits `1` for anything else): pending until `orca-view worker <id>` (`state`, `stage`, `waitingOnHuman`)
  shows acceptance or `worker-read` shows the brief (`liveness: "live"` alone is not enough). Record `runId`,
  `taskId`, `dispatchId`, `mode`, `terminal` and `workspace`.

### Terminal tab (fallback)

Fall back to `terminal create` only for: (1) an unregistered folder or conflicting workspace rules; (2) harness argv
`worker-start` lacks (`--add-dir`, `--resume`, MCP disables, custom permission/sandbox); (3) custom env vars; (4) a
split helper pane or typed-only first command; (5) a detached worktree absent from `worktree list`; (6) a worker
reporting to a session other than yours *(read, not run)*; (7) a harness absent from `agent installed`.

Open a background tab (no `--focus`) in a registered workspace
([registered workspace](orca/gotchas.md#every-terminal-belongs-to-a-registered-workspace)):

```sh
orca terminal create --environment local --worktree <workspace-selector> \
  --title "<name> [laima task=<task-id>]" --command 'cd <session-folder> && <harness argv>' --json
```

- Omit `exec` so exits leave `--screen` readable
  ([`exec` exit](orca/gotchas.md#exec-in---command-drops-the-tab-and-loses-non-zero-exit-codes)). Put `<name>` before
  `[laima task=<task-id>]`
  ([`paneTitle` loss](orca/gotchas.md#panetitle-can-be-lost-at-creation-or-cleared-by-an-agent-turn)). Record
  `result.terminal.{handle, tabId, paneKey, worktreeId, processId}` and check `--screen`.
- Cold-path details in `orca/reference.md`: [terminal tab details](orca/reference.md#terminal-tab-details),
  [split panes, sidebar cards and adoption](orca/reference.md#split-panes-sidebar-cards-and-adoption),
  [lead-launched children](orca/reference.md#lead-launched-children) (parallel starts, depth cap),
  [delivery, browser and utilities](orca/reference.md#delivery-files-browser-ladder-visuals-and-workspace-utilities).

## See all sessions

Use `orca-view` so Primary never ingests raw 5–50 KB JSON dumps (raw `jq` equivalents in
[`orca/reference.md`](orca/reference.md#context-efficiency-for-primary-sessions)):

```sh
# Combined turn scan (live tagged agents + optional Run workers + dispatches, ~200-600 B):
adapters/multiplexers/orca/scripts/orca-view sessions [--task <id>|--all] [--run <runId>] [--dispatch <id> ...]
# Concise worker-show (~210 B: waitingOnHuman, activity, attention, handedOnTo, autoReleaseAt, next):
adapters/multiplexers/orca/scripts/orca-view worker <dispatchId> [<dispatchId> ...]
```

- Use `sessions --all` for ownership, reboot or untagged sessions. Check `omittedAgents` and `truncated` before
  inferring absence. Follow `nextCursor` with `orca-view workers --run <runId> --cursor <cursor>` and the same filters.
- Concise `worker-show` also reports `progress`, `progressAge`, `lastError` and `settings`; `activity` surfaces
  `backgroundWait` and `modelWait` stalls *(read, not run)*.
- `worker-list --environment local` without `--run` covers only your bound Run (`run-current`; unbound sessions list
  all Runs). On sole Primary rollover, use `run-list`/`run-show` and `run-use`
  ([run ownership](orca/reference.md#run-ownership-and-primary-rollover)); otherwise query `orca-view worker` or
  `orca-view workers --run <runId> --terminal-state retained`.
- Run `orca-view terminals [--all]` only for tab titles or untagged tabs; `orca agent list --environment local
  --worktree <selector> --json` adds `orcaSessionId` and `lastAssistantMessage`.
- **Paging vs truncation:** only `worker-list`, `run-list`, `run-show`, `worker-read`, `terminal read`, `search`,
  `automations runs` and `bot item list` page with `nextCursor`/`--cursor`. `worktree ps`, `worktree list` and
  `terminal list` have no `--cursor` — check `truncated` and re-run with `--limit <totalCount>` (`orca-view` expands
  automatically). `agent list` has neither `--limit` nor `--cursor`; narrow with `--worktree` or `--state`.

| Listing shows | Means |
|-|-|
| `state: working` | Turn running |
| `state: waiting` or `programStatus.state: blocked` (with `agentWait`) | Waiting on a person; check `kind`, `message`, `toolInput`, then read screen |
| `state: done` or `idle` | Turn ended or waiting at prompt; check outcome separately |
| `worker-list` `succeeded` / `failed` | Settled via `worker_done`; check `liveness` and `terminalState` separately |
| `agentIdentity` absent or `null` on a live terminal | Plain shell or unrecognized program (`(.agentIdentity // null) == null`); read screen |
| `orphaned: true` | Async `--tab` teardown or detached PTY; recheck after a couple of seconds |
| Handle absent from `terminal list` | Closed, exited via `exec`, or sleeping (`agent list` may still list sleeping done agents *(read, not run)*) |

For launch headroom run `orca-view accounts --provider <name>`. On missing or non-ok status read
[`orca/reference.md`](orca/reference.md#account-usage-before-a-launch).

## Waiting on the user

For trust, permission or questions check `orca-view sessions --all` fields `s` and `programState` for `waiting` or
`blocked` and `w` for the wait reason. `orca-view worker <id>` projects terminal `observation.agentWait`
into `waitingOnHuman` with three states: omitted (checked and clear), `"<reason> (via <source>)"` (proven wait),
or `"unknown"` (unchecked — including all chat workers, where you
check `orca-view sessions` and `orca-view read`). A waiting worker is healthy, not failed. `terminal send --text …
--enter` refuses with `agent_prompt_blocked`, and `orchestration send` queues and holds its wake note. Apply root
`AGENTS.md` § Authority; answering dialogs in authority:
[`orca/reference.md`](orca/reference.md#answering-a-dialog-in-your-authority).

## How you learn a session finished

From the worker's report via Orca mail. Primary's route (`launch/reference.md` § Primary rollover) is
`codex:$CODEX_THREAD_ID` in Codex, else `orca:term:$ORCA_TERMINAL_HANDLE` or `orca:chat:$ORCA_AGENT_SESSION_ID`.
`primary-address` resolves `$ORCA_CLI_COMMAND` and pins `--environment local`. Supervised senders reporting to you get
`--native` set to that route (in Codex add `--native-term` with your terminal handle or `none` in chat); `worker_done`
and `ask` stay its delivery until another Primary takes the route (whose new Run they would miss unless rebound via
`run-use`).

- **Supervised workers (`worker-start`):** copy this block (in an Orca terminal, prepend
  [`orca/reference.md`](orca/reference.md#supervised-worker-reporting-to-an-orca-terminal)):

```
Write the message file first. Send it using the `worker_done` command from your Orca preamble with
`--body-file '<message file>'`, `--outcome succeeded` and `--json` (use `--outcome failed` only if you
could not finish; finished work with bugs or open questions is `succeeded`). If blocked mid-task on a
decision before finishing, use the `ask` command from your preamble with `--json` instead of
`worker_done`, with the decision and the message file's path in `--question`, then end your turn; Orca
wakes you with the answer. If Orca instead says the question went unanswered and to decide it yourself,
that grants nothing: decide only what this brief already leaves to you, saying what you chose, and send
a fresh non-blocking `ask` from your preamble with the remaining decision and message file path (never
`ask --resume <id>`, which blocks up to 10 minutes without re-waking the coordinator), then end your
turn. Confirm `"ok": true` in the JSON output; on a refusal, follow the recovery it prints. Then stop.
```

- **Plain terminal workers (`terminal create`):** copy the block for your surface from
  [`orca/reference.md`](orca/reference.md#report-blocks-for-plain-terminal-workers) with your literal address.

In an Orca terminal, Orca wakes you with `Run orca orchestration check --terminal <handle>.` Run `check --environment
local` and read both body and report file; return any user draft submitted ahead of the wake
([draft gotcha](orca/gotchas.md#an-orchestration-wake-submits-a-draft-at-a-terminal-prompt)). In native chat, mail
delivers inline (already consumed); `orca orchestration check --environment local --json` consumes unread mail anytime.
End the turn for reactive wake. No `sleep`, `wait` or status loops on reporting workers.
On a missing report, check `check --environment local --peek
--json`, the report file, and `orca-view read` or `--screen`. Non-reporting wait:
[`orca/reference.md`](orca/reference.md#non-reporting-wait-history-paging-and-session-search). Lost-track recovery:
`orca orchestration inbox --environment local --terminal run:<runId> --limit 50 --json` (concise uses `from`/`to`;
`--full` uses `from_handle`/`to_handle` and adds `workerSettings`).

## What you are not told

Plain terminal workers report only via mail (dialogs, exits, crashes, hangs and failed starts are silent). Supervised
workers escalate exits, failed turns and turns ended without a report; a silent chat worker escalates after 10 minutes
and two hours *(read, not run)*. Dialogs and stalls still need § See all sessions each turn. Untagged tabs are the
user's.

## Read a session

- **Supervised (bounded):** `adapters/multiplexers/orca/scripts/orca-view read <dispatchId> --limit 5` clips tool
  blocks (~1-2 KB vs ~15-20 KB raw). Raw: `orca orchestration worker-read --environment local --dispatch <id> --limit 5
  --json` (`--source transcript` for transcript only).
- **Screen:** `orca terminal read --environment local --terminal <handle> --screen --json` (confirm `source` is
  `"screen"`).
- **Transcript:** `orca agent read <orcaSessionId> --environment local --limit 20 --json` (`.result.entries[]` keyed
  by `kind`: [`orca/reference.md`](orca/reference.md#helper-bots)).

History paging (`--limit`/`--cursor`) and `orca search`:
[`orca/reference.md`](orca/reference.md#non-reporting-wait-history-paging-and-session-search).

## Message a session

- **Supervised worker (active, settled or closed follow-up):**
  ```sh
  orca orchestration send --environment local --to dispatch:<dispatchId> --subject '<topic>' \
    --body-file '<file>' --json
  ```
  On a settled or closed worker in your Run, this starts a `follow_up`, `reopened` or `started_fresh` turn (avoiding
  cold `worker-start`) and returns a new `result.dispatchId` that takes custody
  ([supervised release](orca/gotchas.md#native-chat-tabs-have-no-cli-close-command)). Use default `status`, `dispatch`
  or `handoff` (`--type question` is refused on finished workers; never pass `--on` on dispatch follow-ups)
  *(read, not run)*. From a coordinator chat that does not own the Run, `send` fails with `consumer_fenced` (rebind
  via `run-use` or start fresh). Answer `ask` with `orca orchestration reply --environment local --id <message_id>
  --body-file '<file>' --json` (ended worker refuses `dispatch_inactive` *(read, not run)*). Before ending a turn to
  ask the user, hold it:
  ```sh
  orca orchestration send --environment local --to dispatch:<dispatchId> --thread-id <message_id> \
    --subject "Asking the user" --body-file '<note>' --json
  ```
  Unheld, Orca tells the worker to decide alone when your turn ends (tool text, never a grant); re-hold after a
  session change or `run-use` ([held ask](orca/gotchas.md#a-workers-ask-held-for-its-coordinator)).
- **Direct prompt into a worker terminal:** check `--screen` first (expected harness, no dialog or user draft):
  ```sh
  orca terminal send --environment local --terminal <handle> --text '<text>' --enter --wait-submit 10 --json
  ```
  Refuses `agent_prompt_blocked`; `["input_accepted", "turn_started"]` proves turn start. Retries & `agy` trust prompt:
  [`orca/reference.md`](orca/reference.md#direct-prompt-sends).
- **Structured mail (peer terminal or native chat):** `orca orchestration send --environment local --to
  <handle|orca_session_id:id> --subject '<topic>' --body-file '<file>' --json`. Never mail an exited terminal
  ([held mail](orca/gotchas.md#held-orchestration-mail-flushes-into-the-shell-if-the-agent-exits)).
- Never send to a group (`@all`, `@idle`, `@<agent>`, `@worktree:<id>`). Delivery modes, `deny` and `approve`:
  [`orca/reference.md`](orca/reference.md#delivery-modes-and-dialog-commands). Helper bots:
  [`orca/reference.md`](orca/reference.md#helper-bots).

## Close a session

Close only when the task record (and for terminal tabs, `[laima task=<task-id>]` without `adopted`) proves you
launched it. Leave unrecorded tagged tabs and tell the user; close `adopted` only on request.

### Supervised worker (`worker-start`)

Run with the latest recorded `dispatchId` (including any `follow_up`/`reopened` id):
```sh
orca orchestration worker-release --environment local --dispatch <dispatchId> --json
```
Closes launched chats/terminals, startup tabs, finished setup terminals and worker-created terminals without
`--keep-open`, and archives the transcript. On `release_unknown` (exit `1`), inspect `orca-view worker <id>` and retry
`worker-release --environment local --dispatch <dispatchId> --json` **without** `--retry-request` (reusing it replays
the cached unknown) *(read, not run)*. Stop an unsettled worker with `worker-stop --environment local --dispatch
<dispatchId> --json` first (stays `retained` until released); on `stop_unknown` (exit `1`), inspect
`orca-view worker <id>` before touching any terminal *(read, not run)*.
`worker-abandon --environment local --dispatch <dispatchId> --json` is
for intentional abandonment only (fences without claiming stop). Never run `workspace cleanup run` unsupervised. An
external `--terminal` stays open (`processAction: none`); close it below. Task worktree removal at `finish` step 5:
[`orca/reference.md`](orca/reference.md#removing-a-task-worktree-at-finish).

### Terminal tab (`terminal create`)

1. Run any orderly exit required by the harness adapter (for Codex: `orca terminal send --environment local --terminal
   <handle> --text $'\x03' --json`, confirm shell prompt on `--screen` and `agentIdentity` absent or `null`).
2. Read any remaining output, then close synchronously without `--tab`: `orca terminal close --environment local
   --terminal <handle> --json` (`--tab` is async:
   [async `--tab` close](orca/gotchas.md#terminal-close---tab-tears-down-the-pty-asynchronously)).
3. Confirm absence in `orca-view terminals --all` (`orca terminal list --environment local --json`).

## What the user is notified of without you

Orca shows sidebar attention state, desktop alerts and mobile pushes when an agent needs input or finishes
*(read, not run)*. For silent events (exits to shell, unclassified prompts), mark unread with `orca worktree set
--environment local --worktree <selector> --unread --json` (`--read` clears) and tell the user directly.

## After a reboot

*(read, not run)* Orca's daemon keeps workspaces and resume state across restarts, while terminal handles (`term_…`)
go stale (`terminal_handle_stale`). Start a fresh lead session and follow
[`orca/reference.md`](orca/reference.md#after-a-reboot).

## Gotchas

Before starting, messaging or closing a session, check the matching heading in [`orca/gotchas.md`](orca/gotchas.md).
