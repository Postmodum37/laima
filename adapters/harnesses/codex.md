# Codex adapter

Version checked: Codex CLI 0.180.0

Release notes: https://github.com/openai/codex/releases

Tool guide: `codex --help` and `codex <command> --help`, and the built-in system skill `openai-docs` for questions about Codex itself

Argv, instruction loading, history and gotchas for Codex. The multiplexer adapter covers the terminal.
*(read, not run)* marks doc/`--help`/source facts not live-verified.

## Launch with a brief

```sh
codex --no-daemon --dangerously-bypass-approvals-and-sandbox -m <model> -c model_reasoning_effort=<level> \
  "Read <brief-file> by itself as your first lookup, then carry it out."
```

- Pass `--no-daemon` on every launch and resume (Herdr requires it so commands keep their own terminal identity).
- Bypass is the worker default; otherwise pass `-s <sandbox> -a <approval>`. Brief limits are unenforced under bypass.
  Check model effort support (`low`–`persistent`) in `~/.codex/models_cache.json` (`supported_reasoning_levels`).
  Interactive `codex`, `resume` and `fork` refuse `--effort`, so pass `-c model_reasoning_effort=<level>` although
  `--help` calls `-c` deprecated; `codex exec`, `codex exec resume` and `codex review` take `--effort <level>`.
- Pass the brief's absolute path in a one-line prompt (`@file` is not expanded); keep it interactive (`codex exec`
  exits after one answer).
- Add `-c mcp_servers.<name>.enabled=false` for each unused stdio MCP server in `local/Laima/setup.md` so unclean
  exits do not orphan server processes (§ End a session).

## Instruction files it loads

At start only: `~/.codex/AGENTS.md` plus every `AGENTS.md` from git root down to session folder (32 KiB cap, overridable
via `project_doc_max_bytes` in `.codex/config.toml`; untrusted repos load none; subfolder `AGENTS.md` files do not
lazy-load). Skills load from `.agents/skills/` and `~/.agents/skills/` as names/paths only (no descriptions, so name
needed skills in the brief); memories live in `~/.codex/memories/`. Loads no `CLAUDE.md` / `CLAUDE.local.md` and
nothing above git root—name any parent rules, local overlays or subfolder `AGENTS.md` files in the brief.

## Session id

Under Orca supervised launch, run `adapters/multiplexers/orca/scripts/orca-view session-id <dispatchId>` after turn 1.
Elsewhere, note UTC time before launch (`date -u +%Y-%m-%dT%H:%M:%S`), then after turn 1 find non-subagent rollouts
newer than the brief matching `pwd -P` and timestamp:

```sh
find ~/.codex/sessions -name 'rollout-*.jsonl' -newer <brief-file> -exec sh -c 'for f; do head -n1 "$f"; done' sh {} + \
  | jq -rR --arg d "<folder, as pwd -P prints it>" --arg t "<launch time>" 'fromjson?
      | select(.payload.cwd == $d and .payload.timestamp >= $t and (.payload.source | type) != "object") | .payload.id'
```

One hit -> `codex:<id>`. Multiple or user-started -> inspect `lsof -p <pid> | grep -o 'rollout-.*\.jsonl'`
([multiple rollouts](codex/reference.md#disambiguating-multiple-rollouts)).

## Resume from a session id

```sh
codex resume --no-daemon --dangerously-bypass-approvals-and-sandbox -m <model> -c model_reasoning_effort=<level> \
  <session-id> "<what is wanted now>"
```

Pass the original mode/model/effort from Timeline, start in the original folder (recreate deleted worktrees first per
`adapters/harnesses/claude-code.md` § Resume from a session id), and never pass `--last`. Codex emits OSC 7577 resume
only for plain local sessions without override flags, so worker launches restore as shells on Herdr reboot *(read, not
run)*.

## End a session

End Codex before closing its terminal: a closed terminal, SIGTERM or SIGKILL stops no stdio MCP server, so any that
does not quit by itself when its input closes keeps running. At an idle, empty prompt press Ctrl-C once; mid-turn press
it to interrupt, wait for idle and press again *(mid-turn: read, not run)*. It prints the session id and exits 0. Force the
terminal closed only if Codex is stuck. Never send `/quit` as a message.

## Transcripts

`~/.codex/sessions/<year>/<month>/<day>/rollout-<start time>-<session-id>.jsonl` (no scheduled deletion *(read, not
run)*). **Folders worked in** (`set-up`): [`codex/reference.md`](codex/reference.md#folders-worked-in-for-set-up).

## How a worker reports back

Under Orca supervised workers, use the preamble's `worker_done`/`ask` route. When a multiplexer calls for the Codex
queue, pass the recipient's verified thread UUID (`$CODEX_THREAD_ID` for your own thread):

```sh
codex queue --thread '<recipient UUID>' --message='<short report>'
```

- The queue command takes neither `--no-daemon` nor `--resume`, works while the target thread is busy without
  submitting drafts or dialogs, and accepts items for unloaded threads.
- If a recipient is known only by terminal, verify its foreground PID and open rollout (`lsof -a -p <pid> -Fn | grep
  '^n.*/rollout-.*\.jsonl$' | sort -u`) matches the pinned UUID before enqueueing (never select by recency or type
  `/status` into a shared prompt; see [multiple rollouts](codex/reference.md#disambiguating-multiple-rollouts)).
- Bypass senders run `codex queue` unasked; sandboxed senders may prompt for approval *(read, not run)*.

## Remaining usage

```sh
{ printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"clientInfo":{"name":"usage","version":"0"}}}' \
    '{"jsonrpc":"2.0","method":"initialized"}' '{"jsonrpc":"2.0","id":2,"method":"account/rateLimits/read"}'
  sleep 5; } | codex app-server 2>/dev/null | jq -c 'select(.id==2).result.rateLimits'
```

Prints `individualLimit` (usage-billed) or `primary`/`secondary` (window-billed) in ~5s; `codex app-server` is
experimental—if empty, ask the user.

## Gotchas

Codex reports status only inside a turn; read the screen once after launch and on `done`/`idle` with no report.

- **Compaction:** default local and remote-v2 compaction skip rereading `AGENTS.md` (override via `compact_prompt` /
  `experimental_compact_prompt_file`). Keep images in workers to avoid compaction loops *(read, not run)*.
- **Result delivery:** commentary can fold; include outstanding results in your final answer even if the topic shifts.
- **Question picker:** the async picker drops unanswered questions on turn end or incoming messages. Record the ask,
  open the picker, then run independent work in the same turn with commentary updates (bounded wait/internals:
  [`codex/reference.md`](codex/reference.md#question-picker)); if closed unanswered, repeat the question in your final
  reply. Under Herdr an expanded picker can report `status: working`.
- **Side chat (Herdr):** `Side chat` can catch sends meant for `Main [default]`. On an owned empty prompt, `hc keys
  <addr> ctrl+/` returns to Main; recheck screen.
- **Trust prompt:** untrusted git repos prompt even in bypass (`1. Trust and continue` selected first, saved in
  `~/.codex/config.toml`; `ctrl+c` quits from 0.174.0 *(read, not run)*). Apply `AGENTS.md` § Authority.
- **Headless `codex exec`/`review`:** untrusted dirs disable `.codex/config.toml` and MCP unless `--trust` was passed
  once (never `--trust` untrusted forks). `codex exec --cloud` uploads to a remote VM (7-day retention *(read, not
  run)*)—keep private/local repos off `--cloud`.
- **Waiting for messages:** Codex can keep an unbroken `working` timer while accepting messages; act on its report.
- **As Laima's own session:** [`.codex/config.toml`](../../.codex/config.toml) sets `personality = "none"` and
  bootstraps `AGENTS.md`/`persona.md` (verify via `codex debug prompt-input x`; background in
  [`codex/reference.md`](codex/reference.md#as-laimas-own-session-background)). Profiles apply only via `-p <name>`;
  window check: [`codex/reference.md`](codex/reference.md#own-sessions-window).
- **Rex paste timing:** [`codex/reference.md`](codex/reference.md#rex-input-paste-timing).
- **Hooks / plan dialogs:** *Hooks need review* is the user's (no status). *Implement this plan?* shows `done` *(read,
  not run)*. Switching Plan/Default can reset reasoning effort—verify active mode and effort in the UI.
