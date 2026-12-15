# Orca adapter

Version checked: Orca 1.4.310

Release notes: https://github.com/stablyai/orca/releases

Tool guide: `orca --help`, `orca agent-context --json`, `orca skills get orca-cli` and `orca skills get orchestration`

Orca is an Electron agent workspace app backed by a local daemon and driven by `orca`. Laima runs in either surface:
- **Orca terminal** (`$TERM_PROGRAM` is `Orca`): address `$ORCA_TERMINAL_HANDLE` (`term_…`), workspace
  `$ORCA_WORKTREE_ID`.
- **Orca native chat** (`$ORCA_STRUCTURED_SESSION` is `1`): `$ORCA_TERMINAL_HANDLE`, `$ORCA_WORKTREE_ID` and
  `$TERM_PROGRAM` are unset; address `orca_session_id:$ORCA_AGENT_SESSION_ID`, `worktreeId` from `orca agent list
  --json` or `orca worktree ps --agent-wait --json`.

Start task workers as a **supervised worker** (`orca orchestration worker-start`) by default: Orca carries
readiness, mail, transcripts, follow-ups and teardown. Use a **terminal tab** (`terminal create`) only as § Start a
task session's fallback. `orchestration send` needs a live sender session
(`$ORCA_TERMINAL_HANDLE`, `$ORCA_AGENT_SESSION_ID` or `--from`). Most commands accept `--environment local` (this
machine); orchestration mutations, `worktree create` and `terminal send` accept `--retry-request <requestId>` to
replay a dropped receipt (`orca status --json` checks runtime readiness). `*(read, not run)*` marks unverified
guide/schema facts. Orca ships its own skills (`orca skills list`), so Laima ships none.

## Capabilities

| Capability | Kind | Detail |
|---|---|---|
| List sessions | native | `orca orchestration worker-list --terminal-state retained --json` (supervised), `orca terminal list --include-visual-layouts --json` (tagged terminals), `orca worktree ps --agent-wait --json` (joins handles and native chats) (§ See all sessions) |
| Read a session | native | Supervised `orca orchestration worker-read --dispatch <id> --json`; screen `orca terminal read --terminal <handle> --screen --json`; transcript `orca agent read <orcaSessionId> --json` (§ Read a session) |
| Send a message | native | Supervised/structured mail `orca orchestration send --to dispatch:<id>` or `--to <handle>` / `orca_session_id:<id>`, answer `ask` via `orca orchestration reply --id <message_id>`; direct `orca terminal send --terminal <handle> --enter --wait-submit 10` (§ Message a session) |
| Blocked detection | native | `orca worktree ps --agent-wait --json` (`state: waiting`, `programStatus.state: blocked`, `kind`/`message`) and `terminal show` `agentWait`; supervised `worker-show` `observation.agentWait` (proven wait; `null` vs absent differs); `terminal send` refuses `agent_prompt_blocked` (§ Waiting on the user) |
| Wait/notify | native | Supervised workers: `worker_done`/`ask` mail to the starter (Orca-terminal wake or native-chat inline delivery, already consumed there so a follow-up `check` is empty), read via `orca orchestration check --json` (§ How you learn a session finished); end your turn to receive a supervised worker's mail rather than starting a separate wait for a reporting worker; plain terminal workers report by mail to the lead's address, and a non-reporting session waits via background `orca terminal wait --for tui-idle` or `--for exit` (`orca/reference.md` § Non-reporting wait, history paging and session search), except a FreeHand terminal where `terminal wait --for tui-idle` times out and the rendered screen is the fallback (`adapters/harnesses/freehand.md` § Launch with a brief); timed checks only as the declared fallback with the budget stated in the record before the first timed check (`launch` step 7) |

## Start a task session

### Supervised worker (default)

```sh
# Task worktree you prepare (launch step 2): ~/orca/workspaces/<repo>/<name>, branch <prefix>/<name>
orca orchestration worker-start --environment local --worktree new-top-level --repo id:<repoId> --name <name> \
  [--base-branch <ref>] --agent <agent> --model <model> --effort <level> \
  --task-title "<name> [laima task=<task-id>]" --spec-file "<brief-file>" --keep-open --json
# Registered checkout, worktree or folder project (orca worktree list --json)
orca orchestration worker-start --environment local --worktree <id:<repoId>::<path>|folder:<id>> \
  --agent <agent> --model <model> --effort <level> \
  --task-title "<name> [laima task=<task-id>]" --spec-file "<brief-file>" --keep-open --json
```

- `--agent` (e.g. `claude`, `codex`, `antigravity`, `omp`), `--model` and `--effort` (needs `--model`) replace harness
  argv; `agent installed` also lists ids such as `gemini`, `copilot` and `claude-agent-teams` — installed is not
  Laima-usable without a harness adapter. Surface and permission mode follow Orca's settings for new agent tabs (no
  flag), and a cross-agent worker is capped by its own agent's permission setting *(read, not run)*; under full
  access, Antigravity runs `agy acp --dangerously-skip-permissions`, Codex runs unrestricted, approval `never`, and
  OMP runs `omp acp` (`adapters/harnesses/omp.md` § Launch with a brief). Concise `worker-show --json` reports
  `.result.settings.configured.{model, effort}`, `.result.settings.runtime` (`source: "admitted"` for
  provider-admitted model/effort when present; fall back to the live harness display where absent, such as terminal
  workers or providers without admission evidence) and `activity`; `worker-show --full` instead prints the full
  record (`.result.worker.startOptions.{mode, launch.effective}` for surface and launch-time agent, model and
  effort).
- Before a start, `orca agent installed --json` lists the valid `--agent` ids. When a setup row changes
  the model, `orca agent models --agent <id> --json` lists the valid `--model` ids for that agent.
- `worker-start` does not pre-check CLI installation: a missing CLI fails as an `agent_readiness` timeout,
  not as a start error. Recover a failed start with
  `worker-start --retry-of <dispatchId> --task <taskId>` (same workspace unless `--worktree`/`--terminal` is set;
  agent/model/effort carry as a unit; repeat `--on` on a paired server) instead of a fresh start. Three failed
  starts in one `--retry-of` chain trip `circuit_broken` (`worker_done --outcome failed` does not count); report
  and stop rather than routing around it.
- Creation flags (`--name`, `--repo`, `--base-branch`, `--display-name`, `--comment`, `--setup`) are refused on an
  existing selector. For an exact branch name, run `orca worktree create --repo id:<repoId> --name <name> --branch
  <branch> --base-branch <ref> --no-parent --json` first, check the branch its receipt names, and pass its selector.
- `--keep-open` (or `worker-keep-open --dispatch <dispatchId>` afterwards) cancels Orca's ~2-minute auto-release
  (`autoReleaseAt` in `worker-show`) so the worker stays open until `finish` step 4.
- Ready (`launch` step 6) on exit `0` with `result.state: "ready"`. Concise exit `0` without it is an unobserved
  start (`--full` exits `1` for anything but `ready`): pending until `worker-show --dispatch <dispatchId> --json`
  (`state`, `stage`, `waitingOnHuman`) shows the turn accepted or `worker-read` shows the brief; `liveness: "live"`
  alone is not enough. Record `result.runId`, `taskId`, `dispatchId`, `mode`, `terminal` and `workspace`.

### Terminal tab (fallback)

Fall back to `terminal create` only for:
1. An unregistered folder, or a task folder where a registered workspace would load the wrong instructions.
2. Harness argv it lacks: a second folder, resume by session id, MCP disables, or another permission/sandbox mode.
3. Custom environment variables on the launch.
4. A split helper pane or a typed-only first command (`launch` step 4).
5. A detached worktree made outside Orca and absent from `orca worktree list --json`.
6. A worker whose report goes to a session other than yours (`launch` § The brief item 8): `worker_done` and
   `ask` reach only the starter. *(read, not run)*
7. A harness `orca agent installed --json` does not list.

Open a background tab (no `--focus`) in a registered workspace
([registered workspace](orca/gotchas.md#every-terminal-belongs-to-a-registered-workspace)), e.g. your own.

```sh
orca terminal create --worktree <workspace-selector> --title "<name> [laima task=<task-id>]" \
  --command 'cd <session-folder> && <harness argv>' --json
```

- `<session-folder>` from `launch` step 4; `<harness argv>` from harness adapter § Launch with a brief (§ Resume from
  a session id on resume). Omit `exec` so exits leave the screen readable
  ([`exec` exit](orca/gotchas.md#exec-in---command-drops-the-tab-and-loses-non-zero-exit-codes)). Pass the brief path.
- Put `<name>` (`launch` step 4) before `[laima task=<task-id>]` on the tab title
  ([`paneTitle` loss](orca/gotchas.md#panetitle-can-be-lost-at-creation-or-cleared-by-an-agent-turn)).
- Record `result.terminal.{handle, tabId, paneKey, worktreeId, processId}`. Check `--screen` (§ Read a session).

For `processId` argv checks, `worker-start --terminal` or shell wrappers, read
[`orca/reference.md`](orca/reference.md#terminal-tab-details); for split panes, sidebar cards/PR links or adoption,
[`orca/reference.md`](orca/reference.md#split-panes-sidebar-cards-and-adoption); for lead-launched children,
[`orca/reference.md`](orca/reference.md#lead-launched-children); for delivery files
(`orca file open/diff/open-changed`), browser tabs, native-chat inline visuals or workspace utilities
(`ports`, `chat rename`, `host list`, `request-show`),
[`orca/reference.md`](orca/reference.md#delivery-files-browser-ladder-visuals-and-workspace-utilities).

## See all sessions

```sh
orca orchestration worker-list --environment local --terminal-state retained --json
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
# For session ids or last messages in one workspace:
orca agent list --worktree <selector> --json
```

`retained` skips released history but misses other states, including `active`. Cross-check records and live sessions.
For a missing dispatch or release proof (`finish` step 4), run `orca orchestration worker-show --dispatch <id> --json`;
if the id is unknown, omit `--terminal-state`. Follow `nextCursor` with `--cursor` when paging.

`worktree ps --agent-wait` joins terminal handles and native chats (`orca_session_id:<id>`) to live hook status.
`agent list` adds `orcaSessionId` and `lastAssistantMessage`; omit `--worktree` for all workspaces. If filtering by
`--state` for human waits, check both `blocked` and `waiting`. Run `orca terminal list --json` for untagged terminals.

| Listing shows | Means |
|-|-|
| `state: working` | Turn running |
| `state: waiting` or `programStatus.state: blocked` (with `agentWait`) | Waiting on a person; check `kind`, `message`, `toolInput`, then read screen |
| `state: done` or `idle` | Turn ended or waiting at prompt; check outcome separately |
| `worker-list` `succeeded` / `failed` | Settled via `worker_done`; check `liveness` and `terminalState` separately |
| `agentIdentity: null` on a live terminal | Plain shell or unrecognized program (exited or never started); read screen |
| `orphaned: true` | Async `--tab` teardown or detached PTY; recheck after a couple of seconds |
| Handle absent from `terminal list` | Closed, exited via `exec`, or sleeping (`agent list` may still list sleeping done agents *(read, not run)*) |

For zero-token live usage before a launch, read [`orca/reference.md`](orca/reference.md#account-usage-before-a-launch).

## Waiting on the user

On a trust, permission or question prompt, `orca worktree ps --agent-wait --json` reports `state: waiting`
(`programStatus.state: blocked`, with `kind` and `message`), and `terminal show` populates `agentWait`.
For supervised workers, `worker-show` `observation.agentWait` names a proven human wait (with its evidence; a waiting
worker is healthy, not failed); `null` means Orca looked and found none, while an absent field means it did not look
— check screen/transcript before declaring a hang.
`terminal send --text … --enter` refuses with `agent_prompt_blocked`, and `orchestration send` queues and holds its
wake note. Apply root `AGENTS.md` § Authority; to answer a dialog in your authority with raw escape bytes or free
text, read [`orca/reference.md`](orca/reference.md#answering-a-dialog-in-your-authority).

## How you learn a session finished

From the worker's report via Orca mail.

- **Supervised workers (`worker-start`):** the preamble's `ask` and `worker_done` are already addressed to you. Copy
  this block; in an Orca terminal, prepend the check in
  [`orca/reference.md`](orca/reference.md#supervised-worker-reporting-to-an-orca-terminal):

```
Write the message file first. Send it using the `worker_done` command from your Orca preamble with
`--body-file '<message file>'`, `--outcome succeeded` and `--json` (use `--outcome failed` only if you
could not finish; finished work with bugs or open questions is `succeeded`). If blocked mid-task on a
decision before finishing, use the `ask` command from your preamble with `--json` instead of
`worker_done`, with the decision and the message file's path in `--question`, then end your turn; Orca
wakes you with the answer. Confirm `"ok": true` in the JSON output; on a refusal, follow the recovery
it prints. Then stop.
```

- **Plain terminal workers (`terminal create`):** copy the block for your surface from
  [`orca/reference.md`](orca/reference.md#report-blocks-for-plain-terminal-workers) with your literal address (a
  shell variable would expand to the worker's own session).

In an Orca terminal, Orca wakes you with `You have 1 orchestration message. Run orca orchestration check --terminal
<handle>.` Run `check` (marks batch handled) and read both body and report file; return any user draft submitted ahead
of the wake ([draft gotcha](orca/gotchas.md#an-orchestration-wake-submits-a-draft-at-a-terminal-prompt)). In a native
chat, mail delivers inline, idle (Antigravity lead) or mid-turn (Claude Code lead), already consumed so a follow-up
`check` is empty; `orca orchestration check --json` consumes unread mail anytime.
End your turn to receive reports; never foreground-wait. On a missing report, check `orca orchestration check --peek
--json`, the report file (`launch` step 7), and `worker-read` or `--screen`. For a session that will not report
(`orca terminal wait`), read
[`orca/reference.md`](orca/reference.md#non-reporting-wait-history-paging-and-session-search).
Lost-track recovery: `orca orchestration inbox --terminal run:<runId> --limit 50` shows mail `check` handled (add
`--full` for `worker_done` `workerSettings`, with `configured` and provider-admitted `runtime` model/effort when
present).

## What you are not told

For plain terminal workers, everything except mail: dialogs (user may be notified, not you), exits/crashes to shell,
silent stops, `working` hangs or failed starts. Supervised workers escalate unexpected exits to the Run inbox, and a
supervised chat worker staying silent mid-turn escalates to you after 10 minutes and once more after two hours
without waking the worker *(read, not run)*; dialogs and stalls still need inspection. Check `worker-list`, tagged
terminals and `worktree ps --agent-wait` each turn. Untagged tabs are the user's.

## Read a session

- **Supervised:** `orca orchestration worker-read --dispatch <dispatchId> --limit 10 --json`. Rows can be large;
  pipe to `jq '.result | {source,status,warnings}'` for lifecycle alone. Use `--source transcript` for transcript only.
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
  to it ([supervised release](orca/gotchas.md#native-chat-tabs-have-no-cli-close-command)). Answer a worker's `ask`
  with `orca orchestration reply --id <message_id> --body-file '<file>' --json` *(read, not run)*.
- **Direct prompt into a worker terminal:** check `--screen` first (expected harness, no dialog/picker or user draft):
  ```sh
  orca terminal send --terminal <handle> --text '<text>' --enter --wait-submit 10 --json
  ```
  It refuses on `agent_prompt_blocked`; `result.send.prompt.stages` of `["input_accepted", "turn_started"]` proves
  the turn began, not that the result landed. For retries and the `agy` trust-prompt case, read
  [`orca/reference.md`](orca/reference.md#direct-prompt-sends).
- **Structured mail (peer terminal or native chat):**
  ```sh
  orca orchestration send --to <handle|orca_session_id:id> --subject '<topic>' --body-file '<file>' --json
  ```
  Never mail a terminal whose agent has exited
  ([held mail](orca/gotchas.md#held-orchestration-mail-flushes-into-the-shell-if-the-agent-exits)).
- Queued delivery is the default. `--delivery immediate` refuses busy, held or settled local workers instead of
  queueing, `--interrupt` stops a busy worker's turn so the message is its next input, and `--to @<group>`
  reaches live dispatches in your own Run. `orchestration deny` (listed) refuses a permission prompt once;
  `orchestration approve` (hidden from the command list, Settings-gated) stays unused unless the user changes
  root `AGENTS.md` § Authority.
- **Orca bot (a helper the user runs):** read its chats, automation runs and items first (no tokens, wakes nothing);
  mail it (`--type question` or `--type handoff`) only when that leaves the need open.
  Commands: [`orca/reference.md`](orca/reference.md#helper-bots).

## Close a session

Close only when the task record (and for terminal tabs, `[laima task=<task-id>]` without `adopted`) proves you
launched it. Leave unrecorded tagged tabs and tell the user; close `adopted` only on request.

### Supervised worker (`worker-start`)

Run with the latest recorded `dispatchId` (including any `follow_up`):
```sh
orca orchestration worker-release --dispatch <dispatchId> --json
```
Closes launched chats/terminals and archives the transcript (`worker-read` still works). Stop an unsettled worker
with `worker-stop --dispatch <dispatchId> --json` first; it stays `terminalState: "retained"` until released.
For explicit intentional abandonment only (never silently in place of a confirmed stop),
`worker-abandon --dispatch <dispatchId> --json` fences the dispatch without claiming the process stopped (it retains
possibly-live resources and takes no process or filesystem action). Orca's `workspace cleanup` evaluates
Settings-defined pruning rules (`preview`/`report` in
[`orca/reference.md`](orca/reference.md#delivery-files-browser-ladder-visuals-and-workspace-utilities)); never
duplicate its pruning or run `cleanup run` unsupervised. An external `--terminal` stays open after release; close
it below. In `finish` step 5, remove an Orca-created task worktree per
[`orca/reference.md`](orca/reference.md#removing-a-task-worktree-at-finish).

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
