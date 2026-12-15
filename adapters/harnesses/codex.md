# Codex adapter

Version checked: Codex CLI 0.177.4

Release notes: https://github.com/openai/codex/releases

Tool guide: `codex --help` and `codex <command> --help`, and the built-in system skill `openai-docs` for questions about Codex itself

How a session runs on Codex: argv, instruction loading and history. The multiplexer adapter covers the terminal.
*(read, not run)* marks facts read in docs, `codex --help` or source and not run.

## Capabilities

| Capability | Kind | Detail |
|---|---|---|
| Lifecycle hooks | native | Verified in a disposable fixture: SessionStart (`startup`/`resume`) adds its `additionalContext` to the model, SessionStart on `compact` is documented *(read, not run)*, and Stop blocks once with a reason and allows the stop when the next invocation reports `stop_hook_active: true`. Example configs below; no hook is installed by core — a hooks-file change is the user's (§ Gotchas). Core runs start/resume/after-compaction orientation, before-compaction capture at its checkpoints (no before-compaction hook documented here), and the turn-stop/end-of-turn unanswered-message check explicitly whether or not a hook is installed (AGENTS.md § At the start of a session, § Look before you speak) |
| Session log | native | `~/.codex/sessions/<year>/<month>/<day>/rollout-<start time>-<session-id>.jsonl`; no scheduled deletion documented *(read, not run)*, old sessions stay, but copy task essentials into the record (§ Transcripts); cached input is recorded as `usage.cached_input_tokens`, a subset of `usage.input_tokens`, on `token_usage_record` entries, so the cached share is that field over `input_tokens` where the log carries it |
| Worker report-back | native | `codex queue --thread '<recipient UUID>' --message="$m"` where the multiplexer adapter calls for the Codex queue, recipient thread/assignment verified before enqueue (§ How a worker reports back); alongside Orca supervised `worker_done`/`ask` route where that adapter applies |
| Remaining usage | native | `codex app-server` JSON-RPC `account/rateLimits/read` (§ Remaining usage): `individualLimit` (`remainingPercent`, `resetsAt`) or `primary`/`secondary`; experimental — if empty, ask the user |

### Lifecycle hook examples

In `~/.codex/hooks.json` (core installs none of it; § Gotchas). `orient.py` reads the hook JSON on stdin and prints `{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "<orientation>"}}`; `unanswered.sh` blocks the stop only while a message received this turn is unanswered and always allows a stop already continued by a Stop hook:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume|compact",
        "hooks": [
          { "type": "command", "command": "python3 ~/.codex/hooks/orient.py", "timeout": 10 }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          { "type": "command", "command": "/bin/sh ~/.codex/hooks/unanswered.sh", "timeout": 10 }
        ]
      }
    ]
  }
}
```

`~/.codex/hooks/unanswered.sh`:

```sh
#!/bin/sh
case "$(cat | tr -d '[:space:]')" in
  *'"stop_hook_active":true'*) exit 0 ;;
esac
# exit 0 silently when no message received this turn is unanswered; otherwise:
printf '%s' '{"decision":"block","reason":"Answer or name the message received during this turn, then finish."}'
```

## Launch with a brief

```sh
codex --no-daemon --dangerously-bypass-approvals-and-sandbox -m <model> -c model_reasoning_effort=<level> \
  "Read <brief-file> by itself as your first lookup, then carry it out."
```

- Pass `--no-daemon` on every launch and resume (Herdr's manual requires it so commands do not inherit another
  terminal's identity via Codex's shared daemon; behavior when launching the daemon itself is unverified).
- Bypass mode is the worker default; if `local/Laima/setup.md` names another mode, pass `-s <sandbox> -a <approval>`
  instead. Under bypass, brief limits are unenforced instructions. Model and effort come from the same row (optional;
  current Codex models accept `low`, `medium`, `high`, `xhigh`, `max`, `ultra`, `persistent` where supported per
  `~/.codex/models_cache.json` `supported_reasoning_levels`).
- Pass the brief's absolute path in a one-line prompt (`@file` is not expanded). Keep it interactive (`codex exec`
  exits after one answer).
- Add `-c mcp_servers.<name>.enabled=false` on launch and resume for every stdio MCP server listed in
  `local/Laima/setup.md` as unused by workers (enabled stdio servers start at launch *(read, not run)* and unclean
  exits can leave them orphaned; see § End a session).
- `-c, --config` is deprecated in `codex --help` ("Override a legacy configuration key"; prefer a dedicated flag or
  `config.toml`) though still accepted, with no dedicated effort flag yet: keep `-c model_reasoning_effort=<level>` on
  launch and resume, recheck Codex release notes on upgrades. Under Orca supervised workers `--effort` replaces harness
  argv; in terminals `config.toml`/profiles are the fallback.

## Instruction files it loads

At start only, loads `~/.codex/AGENTS.md` and every `AGENTS.md` from the git root down to the session folder (default
32 KiB project-doc cap, overridable per repository via `project_doc_max_bytes` in `.codex/config.toml`; untrusted
projects load none, and deeper subfolder `AGENTS.md` files are not lazy-loaded on read). Skills load from
`.agents/skills/` and `~/.agents/skills/` as names and paths only (descriptions are omitted by default, so name any
skill a worker needs in the brief); memories live in `~/.codex/memories/` (shared across folders). Under Herdr, a
globally linked `herdr` skill (README § Making her yours) can let a Codex worker read its lead's screen unasked.
Loads nothing of Laima's, nothing above the git root and no `CLAUDE.md` or `CLAUDE.local.md`, so name
parent-directory rules, local overlays and affected subfolder `AGENTS.md` files in the brief when they apply.

## Session id

Codex picks the id. Note UTC time before launch (`date -u +%Y-%m-%dT%H:%M:%S`), then after the first turn starts read
first lines of rollouts newer than the brief (matching `pwd -P`, timestamp, non-subagent source):

```sh
find ~/.codex/sessions -name 'rollout-*.jsonl' -newer <brief-file> -exec sh -c 'for f; do head -n1 "$f"; done' sh {} + \
  | jq -rR --arg d "<folder, as pwd -P prints it>" --arg t "<launch time>" 'fromjson?
      | select(.payload.cwd == $d and .payload.timestamp >= $t and (.payload.source | type) != "object") | .payload.id'
```

One id -> record `codex:<id>`. None -> startup prompt or turn not yet started; recheck later. Multiple, or a
user-started session -> leave the id pending in the record and run `lsof -p <pid> | grep -o 'rollout-.*\.jsonl'` (Rex
§ Start a task session; Herdr `foreground.pid` from `hc get <address> --json`), recording its UUID if unique. If
`lsof` lists several rollouts, read [`codex/reference.md`](codex/reference.md#disambiguating-multiple-rollouts).

## Resume from a session id

```sh
codex resume --no-daemon --dangerously-bypass-approvals-and-sandbox -m <model> -c model_reasoning_effort=<level> \
  <session-id> "<what is wanted now>"
```

Pass the launch Timeline's mode, model and effort (or Codex uses defaults). Start in the original folder (unverified;
recreate first if deleted per Claude Code adapter § Resume from a session id). Always pass `<session-id>`, never
`--last`. Codex emits an authenticated OSC 7577 resume command (`resume <id>`, keeping `--no-daemon`) only for plain
saved local sessions without launch overrides (`--dangerously-bypass-approvals-and-sandbox`, `-s`/`-a`, `-p`, `-c`,
`--add-dir`) or full-disk write access, so worker launches with those flags still return a shell on Herdr reboot
recovery (Herdr adapter § After a reboot) *(read, not run)*.

## End a session

Before multiplexer adapter § Close a session, end Codex cleanly so it shuts down its stdio MCP servers: send
`hc keys <address> ctrl+c` (at an idle prompt one press quits; in a turn, interrupt once, wait until idle, then press
again) and confirm `"state":"finished"` in `hc get <address> --json`. Use `hc kill` only if still alive (SIGHUP skips
MCP shutdown). Do not send `/quit` via `hc send` (it arrives inside `<hc from=…>` as model text).

## Transcripts

`~/.codex/sessions/<year>/<month>/<day>/rollout-<start time>-<session-id>.jsonl`. No scheduled deletion is documented
and old sessions stay; still copy task essentials into the record *(read, not run)*.

For **Folders worked in** (for `set-up`), read [`codex/reference.md`](codex/reference.md#folders-worked-in-for-set-up).

## How a worker reports back

Under Orca supervised workers, the preamble's `worker_done`/`ask` route applies (multiplexer adapter § How you
learn a session finished). Alongside that route, the Codex queue below applies where that adapter calls for it.

**When the multiplexer adapter calls for the Codex queue**, give the sender the full thread UUID and queue command.
For a report to your own conversation, read your own `$CODEX_THREAD_ID` and assign it explicitly in the brief.
For another conversation, use its confirmed assignment address. Before each enqueue, check that the handoff belongs
to the current assignment and use its literal UUID on the assigned queue. The original owns the task until the user
explicitly transfers it and the new address reaches the sender. Scrolling, switching conversations and forking leave
that address intact. Hold on revocation or an unconfirmed replacement.

**If the recipient is identified only by a terminal**, establish which conversation holds the assignment there.
If the assignment requires delivery to the terminal's current conversation, repeat these checks before each enqueue:

1. Inspect the assigned terminal and its **current foreground Codex PID** (Rex: `rex block call -s <S> -b <B>
   process` → `.foreground.pid`; Herdr: `hc get <address> --json` → `.foreground.pid`). Check the
   main assignment, not a side chat, helper or a similarly named tab.
2. Run `lsof -a -p <pid> -Fn | grep '^n.*/rollout-.*\.jsonl$' | sort -u`. At an identified main assignment,
   one rollout ending in the exact pinned UUID plus `.jsonl` corroborates it. A blank new conversation can still
   hold the old rollout; after its first turn the same PID can hold both. Do not select by recency or enqueue to
   the old pin. Some daemon clients hold none. For multiple or no files, verify the runtime UUID in the current
   main view, or match new lead output appearing there to the pinned turn.
   For an idle daemon client, match the latest distinctive lead-authored reply to the pinned thread after binding.
   A fork can display that same reply. Give the worker the verified endpoint and the
   [idle lookup](codex/reference.md#idle-daemon-client) to exclude inheritance. On a switch or incomplete proof, hold
   for a fresh binding. [An owned terminal's status](codex/reference.md#disambiguating-multiple-rollouts) can
   identify the UUID.
   Never type `/status` into a shared prompt.

With the same local Codex state and access to its queue, give the sender this command with the actual message file:

```sh
m=$(cat '<message file>') && [ -n "$m" ] && codex queue --thread '<recipient UUID>' --message="$m"
```

The recipient keeps its launch flags, including `--no-daemon`; the **queue command** takes neither that flag nor
`--resume`. A busy thread takes the message in a later turn without submitting a draft or choosing a dialog option.
An unloaded thread can accept an item for a future resume. Record delivery as pending until the recipient replies
or acts on the reference. A loaded thread can act under its existing authority while the user is elsewhere. If the
host, state or sandbox differs, establish reachability before relying on it; never start a second copy to force receipt.

A Codex sender under bypass mode runs the send unasked; under a sandboxed mode it reaches outside the workspace
and is expected to stop for approval (not verified) (multiplexer adapter § How you learn a session finished).

## Remaining usage

```sh
{ printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"clientInfo":{"name":"usage","version":"0"}}}' \
    '{"jsonrpc":"2.0","method":"initialized"}' '{"jsonrpc":"2.0","id":2,"method":"account/rateLimits/read"}'
  sleep 5; } | codex app-server 2>/dev/null | jq -c 'select(.id==2).result.rateLimits'
```

Prints one JSON line in ~5 s: `individualLimit` (cap, used, `remainingPercent`, `resetsAt` Unix seconds) on
usage-billed accounts; `primary`/`secondary` on window-billed accounts (can be empty on usage-billed). `codex
app-server` is experimental: if empty, ask the user.

## Gotchas

Codex reports status only inside a turn, so read the screen once after launch and whenever `done`/`idle` has no report.

- Default local and remote-v2 compaction skip an `AGENTS.md` reread. For local overrides use `compact_prompt` or
  `experimental_compact_prompt_file`. Keep images in workers to avoid compaction loops. *(read, not run)*
- **Result delivery.** Commentary can fold. Include outstanding results in your final answer even if the topic
  changes. For `finish` step 4, match each to a final answer you sent, not a progress update, worker message or
  queued copy. If interrupted, carry missing results into the next final answer. Follow Question picker for open asks.
- **Question picker.** The async picker lives only for the current turn and drops unanswered questions on turn end or
  incoming messages. Reverse `persona.md`'s order: write the ask to the record, open the picker, then run independent
  work in the same turn with commentary updates (not a final answer). When independent work runs out (or there is none)
  and the question stays unanswered, you may choose a bounded wait (`clock.sleep` ends early on input) or follow
  [`codex/reference.md`](codex/reference.md#question-picker); end sooner only when the user asks you to stop. When
  closed unanswered, carry the question in your reply per `persona.md` § How you speak to the user ("Ask in a dialog
  when the answers can be named"). Under Herdr an expanded picker can show `status: working`
  ([Herdr § Message a session](../multiplexers/herdr.md#message-a-session)). For `request_user_input_async`, countdown
  and synchronous-tool internals, read [`codex/reference.md`](codex/reference.md#question-picker).
- **Side chat on Codex CLI 0.173.0 under Herdr.** A pane on `Side chat` can catch sends meant for `Main [default]`. On
  a task-owned worker with empty input and no dialog or user engagement, `hc keys <address> ctrl+/` returns to Main;
  recheck screen for Main and a clear prompt. Preserve held/unclear input and use pending brief or report file.
- **Trust this folder?** opens in untrusted git repos even in bypass mode (non-git folders show none; worktrees follow
  main repo). From 0.174.0 a pending startup dialog is reported through the terminal's program status, and `ctrl+c`
  quits the trust prompt *(read, not run)*: until a run shows the status, read the screen. `1. Trust and continue` (`›`)
  is selected first and saved in `~/.codex/config.toml`. Apply `AGENTS.md` § Authority and multiplexer adapter § Waiting
  on the user.
- **Headless `codex exec`/`codex review`** in an untrusted dir runs with project `.codex/config.toml` and MCP
  disabled (warning only), even with `--sandbox workspace-write` (Codex 0.169.0+): pass `--trust` once before a
  headless run in a new repo (it persists in `~/.codex/config.toml`, even with `--ephemeral`); never `--trust` a
  fork or untrusted checkout. Treat `codex exec --cloud` as sending the checkout to a remote VM
  (GitHub-origin only, seven-day retention) *(read, not run)*. Keep private and local-only repos off that route. This is
  distinct from using a hosted model on a local checkout.
- **Told to wait for messages,** Codex can stay `working` with an unbroken timer while accepting messages; take its
  report instead of waiting for turn end.
- **As Laima's own session:** [`.codex/config.toml`](../../.codex/config.toml) sets `personality = "none"` and a
  developer bootstrap pointing to `AGENTS.md`, `persona.md` and the vault. Once the clone is trusted, plain `codex`
  (add `--no-daemon` under Herdr) loads it automatically; verify with `codex debug prompt-input x`. Vault-first lookup
  with memories on remains unverified. For why project config is needed (developer-vs-user precedence), read
  [`codex/reference.md`](codex/reference.md#as-laimas-own-session-background).
- **Own session's window.** Profiles apply only via `-p <name>` (`profile = "<name>"` is rejected *(read, not run)*).
  When `local/Laima/setup.md` names a launch or window for your model, compare your window against it on turn 1 and
  follow `setup.md` on a mismatch; for the `CODEX_THREAD_ID` check command, read
  [`codex/reference.md`](codex/reference.md#own-sessions-window).
- **Rex input paste timing:** under Rex, `rex send` then `send-key enter` can stay unsent; read
  [`codex/reference.md`](codex/reference.md#rex-input-paste-timing).
- **Hooks need review** opens after hooks file changes with no status; it is the user's.
- **Implement this plan?** and plain-prose questions show as `done` *(read, not run)*.
  After switching Plan/Default, check the active mode and reasoning effort in the session UI; the switch can
  reset effort. A launch flag does not verify the new setting.
