# Orca reference: cold-path operations

Cold-path procedures and details linked from [`orca.md`](../orca.md).

## Worker-start settings and surfaces

Surface and permission mode follow Orca's settings for new agent tabs (no flag); a cross-agent worker is capped by its
own permission setting *(read, not run)*. Under full access: Antigravity runs `agy acp --dangerously-skip-permissions`,
Codex runs unrestricted (`approval: never`), OMP runs `omp acp`. Concise `worker-show --json` reports
`.result.settings.configured.{model, effort}`, `.result.settings.runtime` (`source: "admitted"` when present; else read
live harness UI) and `activity`. `worker-show --full` exposes `.result.worker.startOptions.{mode, launch.effective}`
(`mode` is an object `{mode, preferred, reason, detail}`, not a string). `agent installed` can include ids without a
Laima harness adapter (`gemini`, `copilot`, `claude-agent-teams`).

Antigravity `--effort` validates against the execution host's live `agent models` listing (including `xhigh` when
listed, *(read, not run)*); without a usable listing (such as SSH/WSL, an older remote host, or a non-personal Chat
login), Orca falls back to `low`/`medium`/`high`.

## Context efficiency for Primary sessions

Prefer `adapters/multiplexers/orca/scripts/orca-view` over raw `--json` dumps (raw `worktree ps`, `worktree list`,
`worker-list`, `agent models`, `account list`, `worker-show --full` and large `worker-read` calls bloat conversation
history). `orca-view --help` lists its views.

Fallback filtered CLI pipelines (`--environment local`):

```sh
orca orchestration worker-show --environment local --dispatch <dispatchId> --json | jq -c '.result
  | {dispatchId, state, liveness, terminalState, waitingOnHuman, activity, attention, handedOnTo, followedBy, autoReleaseAt, next}'
orca worktree ps --agent-wait --environment local --json | jq -c '{truncated: .result.truncated,
  totalCount: .result.totalCount, agents: [.result.worktrees[].agents[]
  | select((.conversationName // "") | contains("[laima task="))
  | {a: .address, s: .state, w: (if has("agentWait") then .agentWait else "n/a(chat)" end), n: .conversationName}]}'
```

For an exact branch name before `worker-start`, create the worktree first with `orca worktree create --environment local
--repo id:<repoId> --name <name> --branch <branch> --base-branch <ref> --no-parent --json`, confirm its branch, and
pass its selector.

## Run ownership and Primary handover

Each Orca coordinator chat starts unbound and creates a Run on its first `worker-start`. Inspect prior Runs without
taking ownership:

```sh
orca orchestration run-list --environment local --limit 10 --json
orca orchestration run-show --environment local --id <runId> --json
```

On sole Primary handover (`.agents/skills/wrap-up/reference.md` § Session ownership), rebind the prior Run to restore
`worker-list` visibility, receive unread Run mail, and avoid `consumer_fenced` on follow-ups *(read, not run)*:

```sh
orca orchestration run-use --environment local --id <runId> --json
```

- `run-use` atomically rebinds `<runId>`, unbinds any previous Run, and reports `previousCoordinator` with its liveness
  (`live`, `exited`, or `unverifiable`) while still moving the Run *(read, not run)*.
- Re-hold any relayed `ask` immediately after `run-use` ([Message a session](../orca.md#message-a-session)).
- A supervised worker cannot run `run-use` on its own or an ancestor Run (`--takeover-legacy` is refused)
  *(read, not run)*.

## Terminal tab details

### Shell-integration wrappers

Orca's shell integration defines `codex` (prepends `-c shell_environment_policy.set.ORCA_*` and `--no-daemon`) and
`claude` (wires Orca's hook plugin before `exec claude`). Single-quote `--command` in `orca terminal create` and pass
the brief as a file path.

### Verifying live process argv via `processId`

`orca terminal show` omits `foreground.cwd`, `foreground.argv`, `processId` and `paneKey`; record `processId` and
`paneKey` from `orca terminal create`. Walk descendants when verifying required flags:

```sh
ps -eo pid=,ppid=,args= | awk -v r=<processId> '{p[$1]=$2;a[$1]=$0} END{s[r]=1;c=1;while(c){c=0;for(i in p)if(!s[i]&&s[p[i]]){s[i]=1;print a[i];c=1}}}'
```

### Attaching supervision to a custom-argv terminal

1. Start the harness in the terminal without an initial prompt.
2. Wait for the prompt: `orca terminal wait --terminal <handle> --for tui-idle --timeout-ms 20000 --json`.
3. Attach:
   ```sh
   orca orchestration worker-start --environment local --terminal <handle> \
     --task-title "<name>" --spec-file "<brief-file>" --keep-open --json
   ```

Only a coordinator seat can attach (refused `invalid_argument` from a Lead). `--model` and `--effort` cannot combine
with `--terminal`, so put them in harness argv. `--terminal` also resolves a chat-tab UUID or non-split terminal tab
UUID *(read, not run)*. `worker-release` leaves externally attached tabs open (`state: "retained"`), so close them
afterwards ([Close a session](../orca.md#close-a-session)).

### Direct prompt sends

`orca terminal send --text '<text>' --enter --wait-submit <s>` bracketed-pastes, waits for render quiet, refuses
`agent_prompt_blocked` and readable user-typed drafts *(read, not run)*, and returns `result.send.prompt.stages` and
`requestId`. On ambiguous transport errors, retry with `--retry-request <requestId>`. Right after confirming an `agy`
trust prompt, `--wait-submit` can report `observation: "permission"` even when the turn started: check `--screen` before
retrying.

## Report blocks for plain terminal workers

For a plain terminal worker (`terminal create`), copy the block for the recipient's surface with its literal address.

### Laima in an Orca terminal

Handle from `echo "$ORCA_TERMINAL_HANDLE"`:

```
Write '<report file>' first, then check Laima's prompt once:
    orca terminal read --terminal <Laima's handle> --screen --json
Send only if her agent is at an empty main prompt (no user draft, picker, dialog, or shell prompt). Otherwise leave
'<report file>' and stop.
The send (keep `--body` to one plain line — result, main finding, what you need, incl. report path — without
apostrophes, backslashes, `$`, `%` or backticks):
    orca orchestration send --to <Laima's handle> --subject "[report <task-id> <slug>]" --body '<three plain sentences on one line>' --report-path '<report file>' --json
Confirm `"ok": true` in JSON (the terminal-only mailbox warning is expected). If delivery fails or is queued/held,
leave '<report file>' and stop — do not resend or fall back to `orca terminal send`.
```

### Laima in an Orca native chat

Address `orca_session_id:<$ORCA_AGENT_SESSION_ID>`:

```
Write '<report file>' first, then send (keep `--body` to one plain line — result, main finding, what you need, incl.
report path — without apostrophes, backslashes, `$`, `%` or backticks):
    orca orchestration send --to orca_session_id:<Laima's session id> --subject "[report <task-id> <slug>]" --body '<three plain sentences on one line>' --report-path '<report file>' --json
Confirm `"ok": true` in JSON. If the send fails or warns delivery is held, leave '<report file>' and stop — do not
resend or fall back to `orca terminal send`.
```

### Supervised worker reporting to an Orca terminal

When Laima runs in an Orca terminal, prepend the screen check from § Laima in an Orca terminal (writing '<report file>'
first) ahead of the [supervised block](../orca.md#how-you-learn-a-session-finished), applying it to `worker_done`, `ask`
and `escalation` *(escalation wake read, not run)*.

## Lead-launched children

A Lead launches children as supervised workers so `ask`, `worker_done` and escalations return to the Lead:

```sh
# Read-only child (Lead's workspace or registered folder):
orca orchestration worker-start --environment local --worktree '<id:<repoId>::<path>>' \
  --agent <agent> --model <model> --effort <level> \
  --task-title "<name> [laima task=<task-id>]" --spec-file '<child brief>' --keep-open --json
# Writing child (own worktree cut from Lead's base):
orca orchestration worker-start --environment local --worktree new-top-level --repo id:<repoId> --name <name> \
  --base-branch <base> --agent <agent> --model <model> --effort <level> \
  --task-title "<name> [laima task=<task-id>]" --spec-file '<child brief>' --keep-open --json
# Effective brief, release and check:
orca orchestration brief --dispatch <dispatchId> --json
orca orchestration worker-release --dispatch <dispatchId> --json
adapters/multiplexers/orca/scripts/orca-view worker <dispatchId>
```

`<name>` is `<task-slug>-<slug>` as in `launch` step 4, and `<dispatchId>` is what `worker-start` returned.

- Hold a child's `ask` before escalating to Laima, and before closing check `orca-view workers --run <id> --task
  <task-id>` so only the session you are closing, recorded holds, and other tasks' or already released rows remain
  (`worker-stop` stops child helpers too; `--keep-open` stays `retained` until released).
- `worker-start --terminal` is refused from a worker seat: use the [terminal-tab
  fallback](../orca.md#terminal-tab-fallback) or ask Laima.
- Passive progress: `orca orchestration task-update --note '<status>'` (500 chars, active workers, no `--id`; wakes no
  one). Unsupervised chat wait: `orca agent send <id> '<text>'` then `orca agent wait <request-id> --timeout 600`
  (exit 0 done, 2 timeout).
- `--to @worktree:<id>` only for a workspace the Lead created for its own children; never `@all`/`@idle`.
- Up to ~4 independent `worker-start` calls can run in parallel (`orca skills get orchestration --reference
  parallel-start`). Nesting caps at `nestedWorkerMaxDepth` (default `4`); chat Leads' children inherit
  chat surface *(read, not run)*.
- A Lead running in an Orca terminal includes the draft-guard block in child briefs with its literal handle.

## Delivery modes and dialog commands

Queued delivery is default. `--delivery immediate` refuses busy/held/settled local workers; `--interrupt` stops a busy
turn first. Never use group addresses (`@all`, `@idle`, `@<agent>`, `@worktree:<id>`) from Primary. `orchestration
deny` refuses a permission prompt once; leave `orchestration approve` unused unless user authority changes.

## Split panes, sidebar cards and adoption

### Split helper panes

```sh
orca terminal split --terminal <worker-handle> --direction vertical --command 'cd <folder> && <program>' --json
```

Returns `.result.split.{handle, tabId, paneRuntimeId, leafId}` (no `processId`). Shares the worker's tagged `tabId`;
record its handle and close with its worker. On timeout, retry with `--retry-split <leafId>`.

### Sidebar status cards and PR/issue references

Commands: `orca skills get orca-cli` (Workspace card), `orca worktree set --help` and `orca reference --help`. When a PR
opens, set `--pr <n> --workspace-status in-review` on its workspace. `worktree create --reference` cannot combine with
`--pr`/`--issue`. Before arming `orca automations watch-pr <owner/repo#n> --bot "<bot>"`, check that no bot already
tracks the PR (`orca bot item list --bot "<bot>" --link <pr-url> --json`); the watch fires once, so re-arm it after.

### Adopting a user-started session

```sh
orca terminal rename --terminal <handle> --title "<current-title> [laima task=<task-id> adopted]" --json
```

## Answering a dialog in your authority

Orca has no named key verbs. Within `AGENTS.md` § Authority:

1. Read `--screen` ([Read a session](../orca.md#read-a-session)).
2. Send raw escape bytes without `--enter`: Down `$'\x1b[B'`, Up `$'\x1b[A'`, Escape `$'\x1b'`.
3. Re-read `--screen` to confirm selection, then send `orca terminal send --terminal <handle> --enter --json`.

Free-text: select `Type something.`, send `--text '<answer>'` without `--enter`, verify on screen, then `--enter`
*(read, not run)*. Raw sends bypass prompt guards — use only within your authority.

## Non-reporting wait, history paging and session search

- **Wait:** `orca terminal wait --terminal <handle> --for tui-idle --timeout-ms <ms> --json` (background; `--for exit`
  for non-interactive commands).
- **History paging:** `orca terminal read --terminal <handle> --limit <n> [--cursor <c>] --json` (prefer `--screen`
  for repainted TUIs).
- **Session search:** check `orca search --index-status --json` (`enabled: true`; no CLI toggle), then:
  ```sh
  orca search "<phrase>" [--scope conversation|all] [--agent <id>] [--path <dir>] [--since <iso>] [--sort relevance|newest] [--fresh] [--cursor <c>] --json
  ```
  Searches indexed titles and user/assistant turns (excludes tool output; `--path` is literal). `--fresh` waits up to
  5s while `phase: indexing`; `truncated.candidates: true` means narrow the query.

## Delivery files, browser, visuals and workspace utilities

- **Diffs/files:** `orca file --help` (`open-changed --mode diff`, `diff`, `open --line`). Omit `--focus` unless asked, so
  the user's view stays put.
- **Browser:** `orca skills get orca-cli --reference browser`. Pin `--page <id>`, and check `orca browser tab annotations
  --json` for notes the user left on a page but has not sent.
- **Chat visuals (native chat, `$ORCA_CHAT_SCRATCH_DIR` set):** `::orca-visual{file="<name>.html"}` (`<512 KB`,
  `<=8/reply`, allowlisted CDNs only, no runtime network requests, no CDN libs with local images). Use narrowly.
- **Utilities:** `orca --help` lists `ports`, `chat rename`, `host list` and `terminal-daemon status`. Never run
  `workspace cleanup run` or `cleanup rules set` unsupervised, verify a remote host before promising `--on`, and read
  `orchestration request-show` `absent` as unknown: it does not prove that nothing ran.

## Helper bots

Commands: `orca bot --help`, `orca bot item --help` and `orca automations --help`. Read first (`orca bot chats`, `bot item
list`, `automations runs`): it is free and does not wake the bot. Leave schedules and memory to the user unless asked.
Scheduled automations also accept `--precheck <cmd>` and `--precheck-timeout <seconds>` (default `60`; exit `0`
continues, non-zero or timeout records `skipped_precheck` in `automations runs`; manual `automations run` bypasses it;
`automations edit --precheck ""` clears it) *(read, not run)*.

Mail a bot only when reading leaves a need open (wakes it and spends tokens). A bot acts as the user: hand work off
only on user approval, never ask one to post to chat (`AGENTS.md` § Authority):
- **Ask:** `orca orchestration send --to "bot:<bot>" --type question --subject '<q>' --body-file '<f>' --json`
- **Hand off (new chat):** the same with `--type handoff --chat new` *(read, not run)*.
- **Reply to a waiting bot:** `orca orchestration reply --id <message-id> --body-file '<f>' --json` (`--type status` does
  not wake it) *(read, not run)*.
- **Side chats:** `orca bot chats close` takes idle ones only
  ([chat close rules](gotchas.md#native-chat-tabs-have-no-cli-close-command)).

## After a reboot

*(read, not run)* Daemon keeps workspaces and resume state; terminal handles (`term_…`) go stale
(`terminal_handle_stale`). Sleeping workspaces reopen when activated.

1. Start Primary in an Orca terminal or native chat for a fresh address.
2. Match `orca-view sessions --all`, `orca-view terminals --all` and `orca-view workers --run <runId>` against
   `.agents/skills/wrap-up/scripts/open-tasks --orient` and pending reports.
3. For each active step: if its agent returned, record the new handle, restore its title tag and send your new address;
   else close any leftover shell you launched and resume via `.agents/skills/launch/reference.md` § Resume or adopt.
   Leave adopted sessions to the user.
