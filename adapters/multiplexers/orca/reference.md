# Orca reference: cold-path operations

Cold-path procedures and details linked from [`orca.md`](../orca.md).

## Worker-start settings and surfaces

Surface and permission mode follow Orca's settings for new agent tabs (no flag), and a cross-agent worker is capped by
its own agent's permission setting *(read, not run)*; under full access, Antigravity runs `agy acp
--dangerously-skip-permissions`, Codex runs unrestricted, approval `never`, and OMP runs `omp acp`
(`adapters/harnesses/omp.md` § Launch with a brief). Concise `worker-show --json` reports
`.result.settings.configured.{model, effort}`, `.result.settings.runtime` (`source: "admitted"` for provider-admitted
model/effort when present; fall back to the live harness display where absent, such as terminal workers or providers
without admission evidence) and `activity`; `worker-show --full` instead prints the full record
(`.result.worker.startOptions.{mode, launch.effective}` for surface — where `mode` is an object
`{mode, preferred, reason, detail}`, not a scalar string — and launch-time agent, model and effort).
`agent installed` also lists ids such as `gemini`, `copilot` and `claude-agent-teams`; installed is not
Laima-usable without a harness adapter.

For Antigravity `xhigh` via `worker-start`, upstream `#45701` rejects `--model <family> --effort xhigh`
(`invalid_argument`: the static launch catalog only allows `low | medium | high`) even though `orca-view models` and
`orca agent models` list `xhigh` in `.efforts`. While `#45701` remains open, prefer a one-call structured start with
the leveled id and no `--effort` (e.g. `worker-start --agent antigravity --model gemini-4-neon-xhigh`) over
`terminal create` + `worker-start --terminal`; it sets configured `{model, effort}` and works from Lead seats too.
Caveats: follow-up turns that inherit launch preferences may drop the split effort *(read, not run)*, `--on` federated
starts validate on the caller *(read, not run)*, and provider-side effective effort is unverified (only configured
settings were observed).

## Context efficiency for Primary sessions

Every Orca tool output stays in Primary's conversation history and is re-sent on every later turn, so raw `--json`
dumps compound rapidly across a multi-turn session. Use `adapters/multiplexers/orca/scripts/orca-view`
for routine reads. Use filtered CLI output only for missing fields or unavailable views.

```sh
# Combined turn scan (worktree ps filtered + optional Run workers + cross-Run dispatches):
adapters/multiplexers/orca/scripts/orca-view sessions [--task <id>|--all] [--run <runId>] [--terminal-state retained] [--dispatch <id> ...]
# Single or batched concise worker-show (~210 B each vs ~6.3 KB --full):
adapters/multiplexers/orca/scripts/orca-view worker <dispatchId> [<dispatchId> ...]
# Scoped worker-list (~440 B for active Run vs ~30 KB unscoped):
adapters/multiplexers/orca/scripts/orca-view workers --run <runId> --terminal-state retained
# Bounded worker-read with clipped tool blocks (~1-2 KB vs ~15-20 KB raw --limit 10):
adapters/multiplexers/orca/scripts/orca-view read <dispatchId> --limit 5 --max-chars 240
# Filtered model catalog (~1 KB vs ~193 KB all-agent / ~13 KB single-agent raw):
adapters/multiplexers/orca/scripts/orca-view models [--agent <id>] --match <substr>
# Live rate limits across configured providers (~830 B vs ~17.5 KB raw account list):
adapters/multiplexers/orca/scripts/orca-view accounts [--provider <name>]
# Current workspace selector (~210 B vs ~2 KB raw / ~44 KB worktree ps):
adapters/multiplexers/orca/scripts/orca-view current
```

- Avoid unfiltered `worktree ps --json`, `worktree list --json`, `worker-list --json`, `agent models --json`,
  `account list --json`, `worker-show --full --json`, and large `worker-read` calls in Primary turns.
- When `orca-view` is unavailable, use equivalent filtered CLI pipelines with `--environment local`:
  ```sh
  orca orchestration worker-show --environment local --dispatch <dispatchId> --json | jq -c '.result
    | {dispatchId, state, liveness, terminalState, waitingOnHuman, activity, attention, handedOnTo, autoReleaseAt, next}'
  orca worktree ps --agent-wait --environment local --json | jq -c '{truncated: .result.truncated,
    totalCount: .result.totalCount, agents: [.result.worktrees[].agents[]
    | select((.conversationName // "") | contains("[laima task="))
    | {a: .address, s: .state, w: (if has("agentWait") then .agentWait else "n/a(chat)" end), n: .conversationName}]}'
  ```
- For an exact branch name before `worker-start`, create the worktree first with `orca worktree create --environment
  local --repo id:<repoId> --name <name> --branch <branch> --base-branch <ref> --no-parent --json`, confirm its
  branch, and pass its selector (creation flags are refused on existing selectors).
- Use `orca-view workers --run <runId>` for workers sharing a Run and
  rebind the prior Primary's Run with `run-use` on rollover instead of polling each old dispatch separately.
- Reuse a settled or closed worker in your Run via `orchestration send --to dispatch:<id>` instead of starting a
  fresh checkout when continuing the same task.
- Read only `message-<slug>-r<n>.md` when a summary suffices, opening `report-<slug>.md` only for claims or details
  the message omits.

## Run ownership and Primary rollover

Each Orca coordinator chat starts unbound and creates a new Run on its first `worker-start`. Inspect prior Runs
without taking ownership:

```sh
orca orchestration run-list --environment local --limit 10 --json
orca orchestration run-show --environment local --id <runId> --json
```

When a new Primary takes over as sole coordinator (`launch/reference.md` § Primary rollover), rebinding the prior
Run restores default `worker-list` visibility, routes unread Run mail to the new Primary, and prevents
`consumer_fenced` on follow-ups to previous-session dispatches *(read, not run)*:

```sh
orca orchestration run-use --environment local --id <runId> --json
```

- `run-use` atomically rebinds `<runId>` to the current coordinator session and unbinds any other Run the session
  held *(read, not run)*.
- Changing the coordinator session ends active `ask` holds; re-hold any relayed `ask` immediately after `run-use`
  (`orca.md` § Message a session).
- A supervised worker cannot run `run-use` on its own or an ancestor Run (`--takeover-legacy` is refused)
  *(read, not run)*.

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

Only a coordinator seat can attach: from a supervised worker (a Lead), `worker-start --terminal` is refused
(`invalid_argument`: a worker starts helpers in a new agent on this host; no effects). `--model` and `--effort` cannot
combine with `--terminal`, so the effort rides in the terminal's harness argv. `--terminal` also accepts a copied
chat-tab ID (resolved to `orca_session_id:<id>`) or a terminal tab UUID (resolved to its handle); split tabs fail
before any RPC and list handle choices *(read, not run)*.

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
address. Both terminal checks pair Claude Code's wait with a read because it refuses a standalone sleep
([Claude Code § Gotchas](../../harnesses/claude-code.md#gotchas), pairing unverified on Orca).

### Laima in an Orca terminal

Her handle comes from `echo "$ORCA_TERMINAL_HANDLE"` in her own session:

```
Before each send, run:
    orca terminal read --terminal <Laima's handle> --screen --json
Send only when Laima's agent is at an empty main prompt (including during a turn) with no user draft typed at
the prompt, no picker or dialog open, and no shell prompt showing. Otherwise wait 30 full seconds before each
fresh screen read, up to 30 rechecks. In Claude Code allow over 30 seconds for this single Bash call per recheck:
    test -s '<message file>' && sleep 30 && orca terminal read --terminal <Laima's handle> --screen --json
In other harnesses use a supported wait, then repeat the initial read. Inspect the rendered prompt after each read.
On failure or if the prompt stays occupied or unclear, stop and leave the report file for her.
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
For `worker_done`, `ask` or `escalation`, write a nonempty message to '<message file>' before the first screen check.
Then run:
    orca terminal read --terminal <Laima's handle> --screen --json
Send only when Laima's agent is at an empty main prompt (including during a turn) with no user draft typed at
the prompt, no picker or dialog open, and no shell prompt showing. Otherwise wait 30 full seconds before each
fresh screen read, up to 30 rechecks. In Claude Code allow over 30 seconds for this single Bash call per recheck:
    test -s '<message file>' && sleep 30 && orca terminal read --terminal <Laima's handle> --screen --json
In other harnesses use a supported wait, then repeat the initial read. Inspect the rendered prompt after each read.
On failure or if the prompt stays occupied or unclear, stop and leave the report file for her.
```

## Lead-launched children

A Lead starts each authorized child as a supervised worker with itself as starter, so the child's `ask`,
`worker_done` and escalations reach the Lead. Lead briefs point here rather than carrying their own launch script.

```sh
# Read-only child: at the pin, in the Lead's workspace or a registered folder workspace (orca.md § Start a task session)
orca orchestration worker-start --environment local --worktree '<id:<repoId>::<path>>' \
  --agent <agent> --model <model> --effort <level> \
  --task-title "<child> [laima task=<task-id>]" --spec-file '<child brief>' --keep-open --json
# Writing child: its own worktree cut from the Lead's base
orca orchestration worker-start --environment local --worktree new-top-level --repo id:<repoId> --name <child> \
  --base-branch <base> --agent <agent> --model <model> --effort <level> \
  --task-title "<child> [laima task=<task-id>]" --spec-file '<child brief>' --keep-open --json
# Lineage proof: the child's creator is the Lead's own dispatch, depth one deeper
orca orchestration worker-show --dispatch <child> --full --json | jq -c '.result.dispatch | {creatorDispatchId, depth}'
# What the child was told (effective preamble and brief)
orca orchestration brief --dispatch <child> --json
# Release, then prove it
orca orchestration worker-release --dispatch <child> --json
adapters/multiplexers/orca/scripts/orca-view worker <child>
```

- Record every child dispatch, failed starts included (`orca.md` § Start a task session), and answer a child's `ask`
  as `orca.md` § Message a session says, holding it first when the question goes up to Laima.
- `worker-release` must show `terminalState: "released"`. `worker-stop` on a child also stops every helper it
  started; a `--keep-open` child stays `retained` after a stop until released.
- From a worker seat `worker-start --terminal` is refused ([attach](#attaching-supervision-to-a-custom-argv-terminal)):
  a child needing argv `worker-start` lacks is a terminal-tab fallback (`orca.md` § Terminal tab (fallback)), its
  reason recorded, its tab closed at cleanup, or a `question` report to Laima.
- A child may post passive progress with `orca orchestration task-update --note '<status>'` (500 characters, active
  workers, no `--id`); it wakes no one and shows in `worker-show --full` `.result.dispatch.progressNote`.
- For an Orca chat the Lead does not supervise, `orca agent send <id> '<text>'` then `orca agent wait <request-id>
  --timeout 600` (exit 0 done, 2 timed out) waits for that turn without polling.
- A Lead may send `--to @worktree:<id>` only for a workspace it created for its own children; never `@all`/`@idle`.
- **Parallel starts and nesting depth:** up to ~4 independent `worker-start --spec-file` calls can launch in parallel
  inside one shell command with per-worker stdout/stderr/exit capture (recipe:
  `orca skills get orchestration --reference references/parallel-start.md`). Orca caps nesting at
  `nestedWorkerMaxDepth` (default `4` in Settings -> Orchestration; depth `1` is Primary's Lead, depth `2` is a
  Lead's child), and a chat Lead's children inherit chat surface (`chatLineage`) *(read, not run)*.
- For `>=2` dependent slices, a Lead may track readiness inside its Run with `orca orchestration task-create --deps
  '["<taskId>",...]'` and `orca orchestration task-list --ready --json`; skip it for single-worker tasks (the task
  record stays the ledger).
- In an Orca terminal, the Lead puts the draft-guard block above into child briefs with its literal handle.

## Delivery modes and dialog commands

Queued delivery is the default. `--delivery immediate` refuses busy, held or settled local workers instead of
queueing, and `--interrupt` stops a busy worker's turn so the message is its next input. Group addresses
(`@all`, `@idle`, `@<agent>`) reach every live dispatch of your Run and `@worktree:<id>` every agent and coordinator in
that workspace, so Laima, whose Run and workspace span many tasks, never uses them. `orchestration deny` (listed)
refuses a permission prompt once; `orchestration approve` (hidden from the command list, Settings-gated) stays unused
unless the user changes root `AGENTS.md` § Authority.

## Split panes, sidebar cards and adoption

### Split helper panes

A helper program the user wants to watch beside a worker goes in a split pane of the worker's tab:

```sh
orca terminal split --terminal <worker-handle> --direction vertical --command 'cd <folder> && <program>' --json
```

`terminal split --json` returns `.result.split.{handle, tabId, paneRuntimeId, leafId}` (without `processId`). The
split pane shares the worker's tagged `tabId`, so it appears under the task's tab in `orca.md` § See all sessions;
record its handle and close it with its worker. On a timed-out split, re-run the same command with
`--retry-split <leafId>` from the error instead of splitting again; a worker-spawned split closes with its worker
unless started with `--keep-open`.

### Sidebar status cards and PR/issue references

Where a task runs in its own Orca workspace, mirror short checkpoints onto the sidebar card and link its PR or issue:

```sh
orca worktree set --worktree <selector> --comment "<short status>" --workspace-status in-progress|in-review|completed --json
orca worktree set --worktree <selector> --pr <n> [--issue <n>] --json
orca worktree create --repo <selector> --name <name> [--pr <n> | --reference <url-or-jira-key>] --json
orca reference add <pr-or-issue-url> --worktree <selector> --json
orca reference list --worktree <selector> --json
orca reference find <url-or-issue-key> --json   # reverse lookup: which workspace owns this PR/issue
orca reference remove <url> --worktree <selector> --json
```

`worktree create --reference` cannot combine with the legacy link flags (`--pr`, `--issue` and the like).
`worktree set --pr` links a GitHub PR to an existing workspace. `reference add` accepts PR, MR and issue URLs (bare
repository URLs are rejected); `reference list` shows a workspace's refs before adding, `reference find` is the
wrap-up lookup for PR ownership, and `remove` detaches.

**PR-open ritual:** link the PR and set the card (`orca worktree set --worktree <selector> --pr <n>
--workspace-status in-review --comment "<summary>" --json`), check `orca bot item list --bot "<bot>" --link <pr-url>
--json` for an existing item, then arm a watch on the bot that owns CI watches (per `local/Laima/setup.md`):
`orca automations watch-pr <owner/repo#n> --bot "<bot>" --json`. It is a one-shot wait (fires once on the first of
CI finished/failed, conflict, merge/close, review or comment, or at its deadline — default 2h; re-arm to keep
watching). Before promising any custom event watch, check
`orca automations trigger-options [--bot "<bot>"] --source github --json` for the live triggers and filters.

### Adopting a user-started session

Find the session's handle and current tab title in `orca-view terminals --all` and tag the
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
  `enabled: true` — there is no CLI way to turn it on; if `false`, say so and stop), quote multi-word queries and
  search for a distinctive phrase or identifier:
  ```sh
  orca search "<phrase>" [--scope conversation|all] [--agent <agent-id>] [--path <dir>] [--since <iso>] [--sort relevance|newest] [--fresh] [--cursor <cursor>] --json
  ```
  It searches one host's indexed session titles/names (ranked first) and user/assistant turns (both `--scope all` and
  `--scope conversation` exclude tool output; `--path` is a literal host path) and returns each hit's snippet and
  `resumeCommand`. Results can be
  incomplete while `phase: indexing` (`--fresh` waits up to 5s for catch-up, then searches anyway), and
  `truncated.candidates: true` means narrow the query. Use it first in `investigate`/`answer` work before scanning
  raw transcripts.

## Delivery files, browser ladder, visuals and workspace utilities

- **Delivery files:** at delivery/review, open the diffs natively instead of pasting paths:
  ```sh
  orca file open-changed --worktree <selector> --mode diff --json
  orca file diff <path> [--staged] [--worktree <selector>] --json
  orca file open <path> --line <n> [--worktree <selector>] --json
  ```
  View-preserving by default; omit `--focus` unless the user asked to view them.
- **Browser cheap ladder:** pin `--page <browserPageId>` on every command that acts on a page, then go cheap first:
  `orca snapshot --page <id> --interactive` -> `orca snapshot --page <id> --interactive --delta` for a second look,
  rely on an action's `result.effects` before re-snapshotting (snapshot again only when truncated, after a `wait` or
  tab switch, on `browser_stale_ref`, or when a result has no `effects`), `orca screenshot --page <id> --annotate`,
  `orca console --page <id> --limit 50`, `orca network --page <id> --limit 50`, then `orca pdf`/`orca full-screenshot`
  only when needed. Check `orca tab annotations [--page <id>] --json` when the user has a preview tab open (their
  unsent notes). For authenticated sites already signed into another browser, `orca cookie sources|import|refresh`
  brings over or refreshes a single site's cookies into Orca's browser profile. Full rules:
  `orca skills get orca-cli --reference references/browser.md`.
- **Inline chat visuals (native chat only):** when `$ORCA_CHAT_SCRATCH_DIR` is set, a compact chart or comparison
  table can beat prose via `::orca-visual{file="<name>.html"}` (bare filename saved in that folder) — self-contained
  HTML `<512 KB`, `<=8/reply`, allowlisted CDNs only with no runtime network requests, and no CDN libraries or scripts
  on pages that reference local images. Use narrowly, never as default prose.
- **Utilities:** `orca-view current` (exact `address.worktree`
  for the current directory without scanning `worktree ps`); `orca ports [--worktree <selector>] [--all] --json`
  (dev-server discovery without `lsof`; works directly on folder-kind repos `id:<repoId>::<path>`, while native group
  folders `folder:<folderId>` need `--all`); `orca chat rename [--session <id>] --name "<title>" --json` (native-chat
  tabs); `orca workspace cleanup preview|report --json` (Settings-rule evaluations and run history; never `cleanup
  run` unsupervised); `orca host list [--include-wsl] --json` (verify live connectivity before promising remote
  execution or `--on` workers — never assume a paired server exists); `orca terminal-daemon status --json` (diagnose
  a severed terminal daemon or process ceiling before blaming `terminal create`); `orca orchestration request-show
  --environment local --request <requestId> --json` (check whether a dropped mutation receipt took effect;
  `--retry-request` replays orchestration mutations, `terminal send`, `agent send` and non-`--agent` `worktree create`,
  while `worktree create --agent` and `agent launch` use `--retry-launch <operationId>`, `terminal split` uses
  `--retry-split <leafId>`, and `worker-release` `release_unknown` retries without `--retry-request`; `absent` is not
  proof nothing happened).

## Helper bots

Orca bots are helpers the user runs on schedules or events. Leave their schedules, memory and items to the user
unless asked, and do not poll them. Read first: these commands cost no tokens and wake no bot.

```sh
orca bot list --json                    # .result.bots[]: id, name, agent, paused, linked, specialty, chats
orca bot chats --bot "<bot>" --json     # .result.chats[]: id, title, lastActivityAt, lastAsked, lastSaid, home, closed
orca automations list --json            # .result.automations[]: id, name, bot.{botId, runsIn, resultsTo}
orca automations runs --id <automation-id> --limit 5 --json
                                        # .result.runs[]: status, trigger, chatSessionId, outputSnapshot.content
orca agent read <chat-id> --environment local --limit 2 --json
                                        # .result.entries[] union on kind: message (role, text, tools),
                                        # tool (name, state), approval|question (text, pending), error (text)
orca bot item list --bot "<bot>" [--link <pr-url>] [--all] --json
                                        # .result.items[]: number, title, status, doneMeans, question, links
orca bot item show <n> [--after <eventId>] --json
                                        # delta events/comments on one item without polling (hidden)
orca bot work list [--bot "<bot>"] --json
                                        # workers started by a bot with state, PR link and age (hidden)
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

To re-route an existing bot headlessly (`bot create` remains `--offer`-only):

```sh
orca bot set --bot <name> [--agent <agent>] [--model <id|default>] [--effort <level|default>] --json
```

Switching `--agent` clears the old agent's model and options; `--model` clears an incompatible saved effort, and
`default` resets that field. The host validates before saving; changes apply to future chats and automations, and to
synced open chats on their next turn *(read, not run)*.

## After a reboot

*(read, not run)* Orca's daemon keeps workspace definitions and saved agent-resume state across restarts, while
runtime-issued terminal handles (`term_…`) become stale (`terminal_handle_stale`). Sleeping workspaces reopen their
saved terminals and agents only when activated.

After a reboot, logout or Orca restart:
1. Start again in an Orca terminal or native chat so your address is fresh.
2. Match `orca-view sessions --all`, `orca-view terminals --all` and `orca-view workers --run <runId>` against
   `open-tasks --summary` and pending reports. Resolve gaps from the affected records before relaunching.
3. For each step that still needs a session:
   - If its tab and agent came back, record the new handle, re-apply its tab-title tag if missing, and message it your
     new report address.
   - If only a shell returned or the tab is gone, close any leftover shell you launched and resume the step via
     `launch` § Resume a closed session in its original folder with its recorded flags and your new address.
4. Adopted sessions are the user's to restart.

## Account usage before a launch

For live quota before a launch (`launch` § Which harness, model and effort), run
`adapters/multiplexers/orca/scripts/orca-view accounts --provider <name>` (alias `usage`). For all statuses use
`accounts --all`. Only if unavailable filter `.result.rateLimits` from `orca account list --json`.
Omit `--environment` on `account list` (`invalid_argument`).
`.result.rateLimits` covers `claude`, `codex`, `antigravity` (while Orca's "Antigravity usage"
switch is on; Settings -> Appearance), `copilot`, `opencodeGo`, `deepseek`, `gemini`, `grok`, `kimi`, `minimax`,
`muse`, `cursor` and `zcode`. Check `.providers.<name>` first and fall back to a harness adapter
(`adapters/harnesses/agy.md` or `adapters/harnesses/omp.md` § Remaining usage) only when the provider is absent or
its `status` is not `"ok"`.

## Removing a task worktree at finish

In `finish` step 5, remove an Orca-created task worktree from outside it with
`orca worktree rm --environment local --worktree <selector> --delete-branch --json`. `worktree rm` refuses
`current`/`active`, stops terminals and agent sessions in the target workspace even without `--force`, and when run
from inside the workspace returns `removing: true, stopsCaller: true` before terminating the caller
*(read, not run)*. Check `result.branchDeleted` / `branchDeleteOutcome`: a branch Orca cannot prove merged (e.g.
squash-merged) stays, for `git branch -D` once step 5 proves it landed.
