# Orca adapter

Version checked: Orca 1.4.327

Release notes: https://github.com/stablyai/orca/releases

Tool guide: `orca --help`, `orca agent-context --json`, `orca skills get orca-cli` and `orca skills get orchestration`

Resolve the CLI once per session: `$ORCA_CLI_COMMAND`, else `orca-dev` when `$ORCA_DEV_REPO_ROOT` is set, else
`orca-ide` on Linux outside Orca terminals, else `orca` (written `orca` below). Surfaces:
- **Orca terminal** (`$TERM_PROGRAM=Orca`): address `$ORCA_TERMINAL_HANDLE` (`term_…`), workspace `$ORCA_WORKTREE_ID`.
- **Orca native chat** (`$ORCA_STRUCTURED_SESSION=1`): address `orca_session_id:$ORCA_AGENT_SESSION_ID`, workspace via
  `orca-view current` (`$ORCA_TERMINAL_HANDLE` in a supervised worker chat is `structworker_…`, `--from` only).

Default to **supervised workers** (`orca orchestration worker-start`); use `terminal create` only for § Terminal tab
(fallback). Pin `--environment local` on local commands (`account list` rejects it). Retry flags: `--retry-request
<id>` for orchestration/terminal/agent sends and non-`--agent` `worktree create` (never `worker-release`
`release_unknown`); `--retry-launch <opId>` for `worktree create --agent`/`agent launch`; `--retry-split <leafId>` for
`terminal split`. Use `adapters/multiplexers/orca/scripts/orca-view` for routine Primary reads (>90% smaller JSON;
[`orca/reference.md`](orca/reference.md#context-efficiency-for-primary-sessions)). `*(read, not run)*` marks unverified
facts.

## Start a task session

### One card per session

The sidebar shows a card per workspace and folds the names of the sessions inside it until the user clicks. So every
session, a Lead's reviewer included, gets its own workspace from Orca, on a branch (the user's view may hide a detached
HEAD), with a short card name that says in the user's words what it does; about 20 characters of a child's show.

- **Whose it is:** Primary's session is `new-top-level`. A Lead's child is `new-child`, which nests its card under the
  Lead's, also when `--repo` names another repository.
- **What it starts from:** the default branch, unless `--base-branch` names something else:
  - The Lead's work: commit it, then `<Lead's branch>`.
  - A PR to review: `git -C <repo> fetch origin pull/<n>/head`, then `<head sha>`. Once started, `orca worktree set
    --environment local --worktree <selector> --pr <n>` puts the PR on the card.
- **A checkout the project's own script made:** its selector, after naming its card as below. If it has no card, the
  project hides checkouts made outside Orca: ask the user before changing
  [that setting](orca/gotchas.md#every-terminal-belongs-to-a-registered-workspace).
- **No repository:** a card on the staging folder's project (`--name '<card name>' --no-parent`). It cannot nest, so a
  child's card name starts with its Lead's.

`<selector>` is `id:` plus the receipt's `workspace` (or `result.worktree.id`). An OMP overlay, a terminal tab, a
staging card and a branch named by the project's own rule need the workspace made before the session:

```sh
orca worktree create --environment local --repo id:<repoId> --name <name> [--base-branch <ref>] [--branch <branch>] \
  <--no-parent | --parent-worktree active (a Lead's child, run in the Lead's workspace)> --json
orca worktree set --environment local --worktree <selector> --display-name '<card name>' --json
```

Add a repository missing from `orca repo list` with `orca repo add --path <dir>` first (a plain folder: `--kind
folder`).

### Supervised worker (default)

```sh
# New workspace: ~/orca/workspaces/<repo>/<name>, branch <prefix>/<name>
orca orchestration worker-start --environment local --worktree <new-top-level|new-child> --repo id:<repoId> \
  --name <name> --display-name '<card name>' [--base-branch <ref>] --agent <agent> --model <model> --effort <level> \
  --task-title '<card name> [laima task=<task-id>]' --spec-file "<brief-file>" --keep-open --json
# Existing workspace (.address.worktree from orca-view current / worktree ps):
orca orchestration worker-start --environment local --worktree 'id:<repoId>::<path>' \
  --agent <agent> --model <model> --effort <level> \
  --task-title '<card name> [laima task=<task-id>]' --spec-file "<brief-file>" --keep-open --json
```

- `--agent` (`orca agent installed --json`), `--model` (`orca-view models [--agent <id>] --match <substr>`) and
  `--effort` (requires `--model`) replace harness argv; do not read the harness adapter for argv or session ids. Resolve
  a pending session id after turn 1 with `orca-view session-id <dispatchId>`. `<name>` is `<task-slug>-<slug>` (`launch`
  step 4). The user reads the title above your chat, where about 45 characters show, so the card's name comes first.
  Past 80 characters Orca cuts the tag off.
  Settings/surfaces: [`orca/reference.md`](orca/reference.md#worker-start-settings-and-surfaces).
- Folder-kind repos and their cards start at the folder's root; name the task subfolder in the brief (`folder:<repoId>`
  fails `selector_not_found`; native groups use `folder:<folderId>`). Creation flags fail on existing selectors.
- A missing program or a wrong effort is refused before anything starts; a wrong model name is not. On `failedStage`,
  fix the cause and add `--retry-of <dispatchId> --task <taskId>`. After three failures Orca closes that task
  (`task_not_startable`), so start again without those two. Record every failed `dispatchId` (`--keep-open` starts stay
  `retained` until stopped and released).
- `--keep-open` (or `worker-keep-open --environment local --dispatch <id>`) cancels ~2m auto-release. Ready on exit `0`
  with `result.state: "ready"` and the model, effort and workspace you asked for: the session has its brief. For a chat
  that is all of `launch` step 6, because Orca mails you if it stops at a dialog or fails later. Record `runId`,
  `taskId`, `dispatchId`, `mode`, `terminal` and `workspace`, and look up the session id when the report arrives (also
  possible after the release).

### Terminal tab (fallback)

Use `terminal create` only for: harness flags `worker-start` lacks (`--add-dir`, `--resume`, MCP disables, custom
sandbox/env; an OMP `--config` overlay seldom needs a tab: `adapters/harnesses/omp.md` § Launch with a brief); split
helper panes or typed-only first commands; workers reporting elsewhere *(read, not run)*; or harnesses absent from
`agent installed`. Orca does not track such a session: it reports by the mail block in its brief, and a crash stays
silent.

Make its workspace first (§ One card per session), then open a background tab there:

```sh
orca terminal create --environment local --worktree <selector> \
  --title '<card name> [laima task=<task-id>]' --command 'cd <session-folder> && <harness argv>' --json
```

Omit `exec` so exits leave a live shell and rendered `--screen`
([`exec` exit](orca/gotchas.md#exec-in---command-loses-the-live-shell-and-exit-codes)), put the card's name before
`[laima task=<task-id>]`
([`paneTitle` loss](orca/gotchas.md#panetitle-can-be-lost-at-creation-or-cleared-by-an-agent-turn)), record
`result.terminal.{handle, tabId, paneKey, worktreeId, processId}` and check `--screen`. Cold-path details:
[terminal tabs](orca/reference.md#terminal-tab-details),
[splits/adoption](orca/reference.md#split-panes-sidebar-cards-and-adoption),
[lead children](orca/reference.md#lead-launched-children),
[delivery/browser/utilities](orca/reference.md#delivery-files-browser-visuals-and-workspace-utilities).

## See all sessions

```sh
adapters/multiplexers/orca/scripts/orca-view sessions [--task <id>|--all] [--run <runId>] [--dispatch <id> ...]
adapters/multiplexers/orca/scripts/orca-view worker <dispatchId> [<dispatchId> ...]
```

- The coordinating chat or tab is named `laima primary`. When checking session ownership, look for that name first
  (`sessions --all`, then `terminals --all` for tab titles). If no live session has it and the vault is yours, take it:
  `orca chat rename --name "laima primary"` in a chat, `orca terminal rename --terminal <handle> --title "laima primary"`
  in a tab. On handover, rename the old one.
- Use `sessions --all` for ownership, reboot or untagged tabs; check `omittedAgents`/`truncated` and follow `nextCursor`
  via `orca-view workers --run <runId> --cursor <cursor>`.
- `worker-list` without `--run` covers only your bound Run (`run-current`). On Primary handover use `run-list`/`run-use`
  ([run ownership](orca/reference.md#run-ownership-and-primary-handover)). Run `orca-view terminals [--all]` only for
  tab titles/untagged tabs; `orca agent list --environment local --worktree <sel> --json` adds `orcaSessionId`.
- Only `worker-list`, `run-list`, `run-show`, `worker-read`, `terminal read`, `search`, `automations runs` and
  `bot item list` page with `--cursor`. `worktree ps`/`list` and `terminal list` use `--limit <totalCount>` on
  `truncated` (`orca-view` auto-expands).

| Listing shows | Means |
|-|-|
| `state: working` | Turn running |
| `state: waiting` or `programStatus.state: blocked` (`agentWait`) | Waiting on a person; inspect `kind`/`message`/`toolInput` and screen |
| `state: done` or `idle` | Turn ended or at prompt; verify outcome separately |
| `worker-list` `succeeded` / `failed` | Settled via `worker_done`; check `liveness` and `terminalState` separately |
| `agentIdentity` absent or `null` | Plain shell or unrecognized program; read screen |
| `orphaned: true` | Async `--tab` teardown or detached PTY; recheck shortly |
| Handle absent from `terminal list` | Closed, exited after receiving input, or sleeping *(sleeping read, not run)* |

**Launch headroom:** `orca-view accounts --provider <name>`, where `<name>` is `claude`, `codex`, `antigravity` (while
Orca's Antigravity usage toggle is on) or another that `--all` lists. Use harness adapter § Remaining usage only when
the provider is absent or its status is not `"ok"`.

## Waiting on the user

Orca mails you when a supervised session stops at a dialog or a question card, and the mail says where the user answers
it. Look at terminal tabs yourself (`orca-view sessions --all`: `s`, `w`). A waiting session is healthy. For a dialog in
a terminal within your authority (`AGENTS.md` § Authority):
[`orca/reference.md`](orca/reference.md#answering-a-dialog-in-your-authority).

## How you learn a session finished

Via Orca mail (native chat `orca_session_id:$ORCA_AGENT_SESSION_ID` or terminal `$ORCA_TERMINAL_HANDLE`).

- **Supervised workers (`worker-start`):** Orca adds its own instructions for asking, blocking and finishing, so copy only
  this (in an Orca terminal, prepend
  [`orca/reference.md`](orca/reference.md#supervised-worker-reporting-to-an-orca-terminal)):

```
When done, blocked or needing a decision, write your report to '<report file>' first, then use your Orca preamble's
`worker_done` (passing that path as `--report-path`) or `ask`/`escalation` (naming that path). If Orca says a question
went unanswered, silence is not approval: decide only what this brief leaves to you, and send a fresh `ask` for the
rest (never `ask --resume`).
```

- **Plain terminal workers (`terminal create`):** copy the block for your surface from
  [`orca/reference.md`](orca/reference.md#report-blocks-for-plain-terminal-workers).

In an Orca terminal, wake arrives as `Run orca orchestration check --terminal <handle>.` Run `check --environment local`
and read body + report file (return any user draft ahead of the wake:
[draft gotcha](orca/gotchas.md#an-orchestration-wake-submits-a-draft-at-a-terminal-prompt)). In native chat, mail
delivers inline (`check --environment local --json` consumes unread mail anytime). End the turn for reactive wake; never
poll. Missing report: `check --environment local --peek --json`, report file, and `orca-view read` / `--screen`
([non-reporting wait](orca/reference.md#non-reporting-wait-history-paging-and-session-search)). Lost-track recovery:
`orca orchestration inbox --environment local --terminal run:<runId> --limit 50 --json` (add `--pending-questions`
for unanswered worker questions even after `check` handled them).

## What you are not told

- **Supervised worker:** its progress. A Lead's approach and other notes to you wait as `progress` in `orca-view worker
  <dispatchId>`. Orca mails you the rest: dialogs, failed starts, errors, exits, a turn that ended without a report, and
  ten minutes without a sign from the model *(the ten minutes read, not run)*.
- **"Worker stopped without reporting"** also comes when a session ends its turn to wait for something Orca does not
  see, such as a reviewer in a terminal tab. Read its last lines once (§ Read a session); if they say what it waits for,
  leave it alone, because its report still comes.
- **Terminal tab:** everything except its own mail. Untagged tabs are the user's.

## Read a session

- **Supervised:** `adapters/multiplexers/orca/scripts/orca-view read <dispatchId> --limit 5` (raw:
  `orca orchestration worker-read --environment local --dispatch <id> --limit 5 --json`; default `--source auto`
  prefers transcript/chat history with terminal fallback; `--source transcript` returns `transcript_required` when
  unavailable and terminal output must be read before release *(read, not run)*).
- **Screen:** `orca terminal read --environment local --terminal <handle> --screen --json` (confirm `source: "screen"`).
- **Transcript:** `orca agent read <orcaSessionId> --environment local --limit 20 --json`.
  History paging and `orca search`:
  [`orca/reference.md`](orca/reference.md#non-reporting-wait-history-paging-and-session-search).

## Message a session

- **Supervised worker (active, settled or closed follow-up):**
  ```sh
  orca orchestration send --environment local --to dispatch:<dispatchId> --subject '<topic>' \
    --body-file '<file>' --json
  ```
  On a settled/closed worker in your Run, this starts a `follow_up`/`reopened`/`started_fresh` turn and returns a new
  `result.dispatchId` taking custody ([supervised release](orca/gotchas.md#native-chat-tabs-have-no-cli-close-command)).
  `consumer_fenced` means rebind via `run-use` or start fresh. Answer `ask` with `orca orchestration reply --environment
  local --id <message_id> --body-file '<file>' --json`. Before ending a turn to ask the user, hold the `ask` or Orca
  tells the worker to decide alone (re-hold after `run-use`;
  [held ask](orca/gotchas.md#a-workers-ask-held-for-its-coordinator)):
  ```sh
  orca orchestration send --environment local --to dispatch:<dispatchId> --thread-id <message_id> \
    --subject "Asking the user" --body-file '<note>' --json
  ```
  A Lead cannot hold a child's `ask`, because Orca ignores its note. It replies at once that the child finishes the rest
  and reports this point as open, and sends the answer when it has it.
- **Direct prompt into a terminal:** check `--screen` first (expected harness, no dialog or draft):
  ```sh
  orca terminal send --environment local --terminal <handle> --text '<text>' --enter --wait-submit 10 --json
  ```
  `["input_accepted", "turn_started"]` proves start ([retries/agy](orca/reference.md#direct-prompt-sends)).
- **Structured mail (peer/chat):** `orca orchestration send --environment local --to <handle|orca_session_id:id>
  --subject '<topic>' --body-file '<file>' --json`. Never mail an exited terminal
  ([held mail](orca/gotchas.md#held-orchestration-mail-flushes-into-the-shell-if-the-agent-exits)) or groups (`@all`,
  `@idle`, `@<agent>`, `@worktree:<id>`). Delivery modes/dialogs:
  [`orca/reference.md`](orca/reference.md#delivery-modes-and-dialog-commands); helper bots:
  [`orca/reference.md`](orca/reference.md#helper-bots).

## Close a session

Close only when the task record (and for terminal tabs, `[laima task=<task-id>]` without `adopted`) proves you launched
it. Leave unrecorded tagged tabs and tell the user; close `adopted` only on request.

### Supervised worker (`worker-start`)

Before closing a Lead or task, check `orca-view workers --run <id> --task <Laima task-id>` and account for every
`unreleased` and `unowned` row: only the session you are closing, recorded holds, and other tasks' or already
released rows may remain. Run with the latest `dispatchId` (including any `follow_up`/`reopened` id):
```sh
orca orchestration worker-release --environment local --dispatch <dispatchId> --json
```
Stop an unsettled worker first with `worker-stop --environment local --dispatch <dispatchId> --json`. On
`release_unknown`/`stop_unknown`, inspect `orca-view worker <id>` and retry `worker-release` without `--retry-request`
*(read, not run)*. Use `worker-abandon` only to detach without stopping the live process (`worker-stop` cannot stop an
abandoned worker) *(read, not run)*. Never run `workspace cleanup run` unsupervised. External `--terminal` stays open
(`processAction: none`); close it below.

### Terminal tab (`terminal create`)

1. End the harness by harness adapter § End a session. Send its keys with `orca terminal send --environment local
   --terminal <handle> --text $'\x04' --json` (Ctrl-D; Ctrl-C is `$'\x03'`, and `$'\x04\x04'` presses twice), then
   confirm the shell prompt on `--screen`. `agentIdentity` can still name the harness for a while.
2. Close synchronously without `--tab`: `orca terminal close --environment local --terminal <handle> --json`
   ([async `--tab` close](orca/gotchas.md#terminal-close---tab-tears-down-the-pty-asynchronously)).
3. Confirm absence in `orca-view terminals --all`.

### Its workspace (`finish` step 5)

A released session's card stays until its workspace is removed. A Lead takes a child's commits into its own branch and
removes the workspace once no further round will use it, because a follow-up needs it.

```sh
orca worktree rm --environment local --worktree <selector> --delete-branch --json   # staging card: no --delete-branch
```

Run it from outside the worktree, after its sessions are released: it refuses `current`/`active` and stops any session
still inside, even without `--force` *(read, not run)*. On a staging card only the card goes and the files stay.
`branchDeleted: false` means the branch holds commits Orca cannot find merged: run `git branch -D` once `finish` step 5
confirms they landed, or at once for a review copy, whose commits are the PR's.

## What the user is notified of without you

Orca shows sidebar working/attention state (under `Show: Workspaces`, on each card, with child cards unfolded under
their parent; under `Show: Threads`, running supervised workers have no row and bubble attention onto their coordinator
*(attention bubble read, not run)*, while closed ones can still be listed), plus desktop alerts and mobile pushes on
input/finish *(read, not run)*. For silent events, mark unread with `orca worktree set --environment local --worktree
<selector> --unread --json` (`--read` clears) and tell the user.

## After a reboot

Chats come back by themselves: Orca goes on with a turn that was cut off, and addresses, Runs and dispatch ids still
hold. So read `orca-view workers --run <runId>` and wait for their mail. An idle chat, an earlier Primary's included, can
be missing from `sessions --all` until it gets mail. A terminal tab comes back with its title, a new handle and an ended
program: [`orca/reference.md`](orca/reference.md#after-a-reboot).

## Gotchas

Check [`orca/gotchas.md`](orca/gotchas.md) before starting, messaging or closing a session.
