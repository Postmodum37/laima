# Orca adapter

Version checked: Orca 1.4.330

Release notes: https://github.com/stablyai/orca/releases

Tool guide: `orca skills get orchestration`, `orca skills get orca-cli` and `orca <command> --help`

`orca` below is `$ORCA_CLI_COMMAND`, else `orca-dev` when `$ORCA_DEV_REPO_ROOT` is set, else `orca-ide` on Linux outside
Orca terminals, else `orca`. Your own address:
- **Chat** (`$ORCA_STRUCTURED_SESSION=1`): `orca_session_id:$ORCA_AGENT_SESSION_ID`. Orca can link a bare `#123` in a
  chat to the repository the chat runs in, which for Primary is Laima's own. Give another repository's pull request or
  issue as a full link; the user can turn the linking off in Orca's Settings (`Link #123 to GitHub in chat`).
- **Terminal:** `$ORCA_TERMINAL_HANDLE` (`term_…`).

Put `--environment local` on every command that takes it. When a command fails, do what its error says: it names the
flag and the id for a retry. On `outcome_unknown` it also offers `worker-abandon`, after which the session runs on out of
reach: use that only when the user asks to give a session up. Read with `adapters/multiplexers/orca/scripts/orca-view`
(`--help` lists the views), whose output is over 90% smaller than Orca's own lists. `*(read, not run)*` marks unverified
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
orca orchestration worker-start --environment local --worktree <new-top-level|new-child> --repo id:<repoId> \
  --name <name> --display-name '<card name>' [--base-branch <ref>] --agent <agent> --model <model> --effort <level> \
  --task-title '<card name> [laima task=<task-id>]' --spec-file <brief-file> --keep-open --json
```

In a workspace that exists already, `--worktree 'id:<repoId>::<path>'` replaces the flags from `--worktree` to
`--base-branch`. A session on a folder project starts at its root, so name the subfolder in the brief.

- **Names:** `<name>` (`launch` step 4) becomes the folder and the branch. The user reads the title above your chat,
  where about 45 characters show, so the card's name comes first. Past 80 characters Orca cuts the tag off.
- **Route:** `orca agent installed --json` lists built-in, custom CLI and custom ACP agents, and `orca-view models
  [--agent <id>] --match <substr>` their models and efforts (custom ACP only with `--agent <id>` on the local host,
  omitted without it). A custom ACP ID (not display name) works with `worker-start` in an existing workspace without
  `--on`, `--model` or `--effort` (always a chat using its configured settings); a custom CLI agent still needs a
  terminal tab or `orca agent launch` *(custom-agent runs read, not run)*. Orca
  builds the harness command itself, so skip the harness adapter's argv and session id. A wrong effort is refused before
  anything starts; a wrong model name is not. When in doubt which model runs, see
  `runtime` in `orca-view worker <dispatchId>`, or the session itself when that is missing.
- **Receipt:** `state: "ready"` with the model, effort and workspace you asked for means that the session has its brief.
  For a chat that is all of `launch` step 6, because Orca mails you if it stops at a dialog or fails later. Record
  `dispatchId`, `runId` and `workspace`; `orca-view session-id <dispatchId>` has the session id from the first turn on,
  also after the release.
- **`failedStage`:** fix the cause, then run the same command with `--task <taskId> --retry-of <dispatchId>` in place of
  `--spec-file`. Leave out the flags from `--worktree` to `--base-branch`, so that Orca takes the same workspace, unless
  the workspace is what failed. After three failures in a row Orca refuses that task: tell the user and start no new one.
  If they want another try, reopen the same task by the steps "after the breaker" in `orca skills get orchestration
  --reference recovery-and-cleanup`.
- **`--keep-open`** keeps the session for follow-ups until you release it.

### Terminal tab (fallback)

For what `worker-start` cannot do: harness flags (`--add-dir`, `--resume`, custom sandbox or environment; an OMP overlay
seldom needs it: `adapters/harnesses/omp.md` § Launch with a brief), a first command typed by hand, a custom CLI agent,
or a harness missing from `agent installed`. Orca does not supervise it, so only the mail its brief asks for reaches
you.

Make its workspace first (§ One card per session), then open a background tab there:

```sh
orca terminal create --environment local --worktree <selector> \
  --title '<card name> [laima task=<task-id>]' --command 'cd <session-folder> && <harness argv>' --json
```

Leave out `exec`, so that an ended harness leaves a shell whose screen you can read. Record
`result.terminal.{handle, processId}` and check `--screen`. Cold-path details:
[terminal tabs](orca/reference.md#terminal-tab-details),
[panes and adoption](orca/reference.md#split-panes-sidebar-cards-and-adoption),
[a Lead's children](orca/reference.md#lead-launched-children),
[files, browser and visuals](orca/reference.md#delivery-files-browser-visuals-and-workspace-utilities).

## See all sessions

```sh
adapters/multiplexers/orca/scripts/orca-view sessions [--task <id>|--all]
adapters/multiplexers/orca/scripts/orca-view workers --run <runId> [--task <id>]
adapters/multiplexers/orca/scripts/orca-view worker <dispatchId> [<dispatchId> ...]
adapters/multiplexers/orca/scripts/orca-view terminals [--all]
```

- The coordinating chat or tab is named `laima primary`. When checking session ownership, look for that name first
  (`sessions --all`, then `terminals --all` for tab titles). If no live session has it and the vault is yours, take it:
  `orca chat rename --name "laima primary"` in a chat, `orca terminal rename --terminal <handle> --title "laima primary"`
  in a tab. On handover, rename the old one.
- Use `sessions --all` for ownership, a reboot or untagged tabs. `workers` without `--run` covers only your own Run; a
  new Primary takes over the old one's ([Runs](orca/reference.md#run-ownership-and-primary-handover)).

| Listing shows | Means |
|-|-|
| `state: waiting` or `programStatus.state: blocked` | Waiting on a person; `w` says for what |
| `state: done` or `idle` | Turn ended or at the prompt; check the result separately |
| `succeeded` / `failed` | Settled by `worker_done`; the session may still be open (`liveness`, `terminalState`) |
| `agentIdentity: null` | Plain shell or a program Orca does not know; read the screen |
| Handle absent from `terminals --all` | Closed, asleep *(read, not run)*, or its program ended after it got input |

**Launch headroom:** `orca-view accounts --provider <name>`, where `<name>` is `claude`, `codex`, `antigravity` (while
Orca's Antigravity usage toggle is on) or another that `--all` lists. Use harness adapter § Remaining usage only when
the provider is absent or its status is not `"ok"`.

## Waiting on the user

Orca mails you when a supervised session stops at a dialog or a question card, and says where the user answers it. This
ran with Claude Code only, so look yourself (`orca-view sessions --all`: `s`, `w`) when a Codex, Antigravity or OMP
session stays silent, and always at terminal tabs. A waiting session is healthy. For a dialog in a terminal within your
authority (`AGENTS.md` § Authority): [`orca/reference.md`](orca/reference.md#answering-a-dialog-in-your-authority).

## How you learn a session finished

By Orca mail, which wakes you: whole in a chat, and in a terminal as a line with the `check` command to run. So end
your turn instead of polling.

- **Supervised worker:** Orca adds its own instructions for asking, blocking and finishing, so copy only this into the
  brief:

```
When done, blocked or needing a decision, write your report to '<report file>' first, then use your Orca preamble's
`worker_done` (passing that path as `--report-path`) or `ask`/`escalation` (naming that path). If Orca says a question
went unanswered, silence is not approval: decide only what this brief leaves to you, and send a fresh `ask` for the
rest (never `ask --resume`).
```

- **Terminal tab:** copy the block from [`orca/reference.md`](orca/reference.md#report-block-for-a-terminal-tab).

Missing report: `orca orchestration check --environment local --peek --json`, the report file, then § Read a session.
Lost track: `orca orchestration inbox --environment local --terminal run:<runId> --limit 50 --json` (add
`--pending-questions` for questions nobody has answered).

## What you are not told

- **Supervised worker:** its progress. A Lead's approach and other notes to you wait as `progress` in `orca-view worker
  <dispatchId>`. Orca mails you the rest, from a failed start to ten minutes of silence *(the silence read, not run)*.
- **"Worker stopped without reporting"** also comes when a session ends its turn to wait for something Orca does not
  see, such as a reviewer in a terminal tab. Read its last lines once (§ Read a session); if they say what it waits for,
  leave it alone, because its report still comes.
- **Terminal tab:** everything except its own mail. Untagged tabs are the user's.

## Read a session

- **Supervised:** `orca-view read <dispatchId> --limit 5`.
- **Any other chat:** `orca agent read <orcaSessionId> --environment local --limit 20 --json`.
- **A terminal's screen:** `orca terminal read --environment local --terminal <handle> --screen --json` (confirm
  `source: "screen"`; `draft` is text that somebody typed and has not sent).
- **Older output and past sessions:**
  [`orca/reference.md`](orca/reference.md#non-reporting-wait-history-paging-and-session-search).

## Message a session

Write to one address, never to a group (`@…`).

- **A supervised worker,** running, finished or released:
  ```sh
  orca orchestration send --environment local --to dispatch:<dispatchId> --subject '<topic>' \
    --body-file '<file>' --json
  ```
  After its report, this starts a new round in the same conversation and returns a new `result.dispatchId`; from then
  on, release that one.
- **Its question:** `orca orchestration reply --environment local --id <message_id> --body-file '<file>' --json`. When
  the answer has to come from somebody else and you end your turn without one, Orca wakes the worker with an unanswered
  notice ([held questions](orca/gotchas.md#a-workers-ask-held-for-its-coordinator)). So before you ask:
  - **Primary** holds the question:
    ```sh
    orca orchestration send --environment local --to dispatch:<dispatchId> --thread-id <message_id> \
      --subject "Asking the user" --body-file '<note>' --json
    ```
  - **A Lead** holds a child's question only while an upstream `ask` it sent *after* the child's question stays open
    *(read, not run)*: send the same threaded hold to `dispatch:<child>`, pass the question up with `ask`, then end your
    turn. Without that newer open `ask`, Orca still sends the unanswered notice, so reply instead that the child finishes
    the rest and reports this point as open.
- **A session you don't supervise:** `orca orchestration send --environment local --to <handle|orca_session_id:id>
  --subject '<topic>' --body-file '<file>' --json`, but not to a terminal whose agent has ended
  ([its shell would run the mail](orca/gotchas.md#held-orchestration-mail-flushes-into-the-shell-if-the-agent-exits)).
- **A prompt into a terminal tab of yours:** check `--screen` first (the expected harness, no dialog, no `draft`):
  ```sh
  orca terminal send --environment local --terminal <handle> --text '<text>' --enter --wait-submit 10 --json
  ```
  `["input_accepted", "turn_started"]` proves the start ([retries](orca/reference.md#direct-prompt-sends)).

Rare cases: [delivery modes](orca/reference.md#delivery-modes-and-dialog-commands),
[bots](orca/reference.md#bots).

## Close a session

Close only when the task record (and for terminal tabs, `[laima task=<task-id>]` without `adopted`) proves you launched
it. Leave unrecorded tagged tabs and tell the user; close `adopted` only on request.

### Supervised worker (`worker-start`)

Before closing a Lead or task, check `orca-view workers --run <id> --task <Laima task-id>` and account for every
`unreleased` and `unowned` row: only the session you are closing, recorded holds, and other tasks' or already
released rows may remain. Then, with its latest `dispatchId`:

```sh
orca orchestration worker-release --environment local --dispatch <dispatchId> --json
```

It takes no `--from`. If the session has not reported, first read a terminal's output and run `worker-stop` with the same
flags, which closes the terminal. After `release_unknown` or `stop_unknown`, look at `orca-view worker <dispatchId>`
before you repeat the command, and repeat it without `--retry-request`, which only returns the old answer *(read, not
run)*. A tab you attached with `--terminal` stays open, so close it as below.

### Terminal tab (`terminal create`)

1. End the harness by harness adapter § End a session. Send its keys with `orca terminal send --environment local
   --terminal <handle> --text $'\x04' --json` (Ctrl-D; Ctrl-C is `$'\x03'`, and `$'\x04\x04'` presses twice), then
   confirm the shell prompt on `--screen`. `agentIdentity` can still name the harness for a while.
2. Run `orca terminal close --environment local --terminal <handle> --json` and confirm that `orca-view terminals
   --all` no longer lists it.

### Its workspace (`finish` step 5)

A released session's card stays until its workspace is removed. A Lead takes a child's commits into its own branch and
removes the workspace once no further round will use it, because a follow-up needs it.

```sh
orca worktree rm --environment local --worktree <selector> --delete-branch --json   # staging card: no --delete-branch
```

It stops any session still inside without asking, and refuses `current` and `active`. On a staging card only the card
goes and the files stay. `branchDeleted: false` means the branch holds commits Orca cannot find merged: run `git branch
-D` once `finish` step 5 confirms they landed, or at once for a review copy, whose commits are the PR's.

## What the user is notified of without you

Under `Show: Workspaces` each card shows whether its session works or waits, with child cards unfolded under their
parent. Under `Show: Threads` a running supervised worker has no row of its own. Orca can also alert on the desktop and
the phone *(read, not run)*. For anything else, mark the card with `orca worktree set --environment local --worktree
<selector> --unread --json` (`--read` clears it) and tell the user.

## After a reboot

Chats come back and go on by themselves, terminal tabs with an ended program. Follow
[`orca/reference.md`](orca/reference.md#after-a-reboot) before you start or resume anything.

## Gotchas

[`orca/gotchas.md`](orca/gotchas.md) has one heading per pitfall. Read a heading when a line above points to it, or
when Orca does something this file does not explain.
