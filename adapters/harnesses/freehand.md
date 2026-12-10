# FreeHand adapter

Version checked: FreeHand 0.1.5

Release notes: https://github.com/microsoft/FreeHand/releases

Tool guide: `freehand --help` and `freehand <command> --help`, `freehand doctor`, and `docs/` in the repository (`usage.md`, `config.md`, `security.md`, `acp.md`)

How a session runs on FreeHand (`freehand`), a minimal harness: one `bash` tool, a short `prompt.md` system prompt
(plus an interactive note), no plan, todo or subagent tools, and context the model edits itself. Its docs advise a
frontier model, since the model makes every decision. The multiplexer adapter covers the terminal. Launch, a
pre-trusted folder, reporting, resume and the session folder hold for an interactive worker in an Orca terminal
tab on an OpenAI-compatible Chat Completions provider; the rest is *(read, not run)* where marked.

## Launch with a brief

Orca lists no FreeHand agent id (`orca agent installed --json`) and offers no custom ACP agent, so a FreeHand worker
runs in a terminal tab (`adapters/multiplexers/orca.md` § Terminal tab (fallback)):

```sh
freehand --provider <provider> [--api-base <url> --api-key-env <VAR>] --model <id> --effort <level> \
  "Read <absolute brief path> by itself as your first lookup, then carry it out."
```

- The first word that is not a subcommand is the first prompt of an interactive session (`--help` does not show
  this). `-p "<task>"` runs headless instead and exits when the turn ends; add `--json` for one event per line on
  stdout, ending in a `result` event with `status`, `summary`, `session` and cumulative `usage`.
- `--provider <provider>` (values in `freehand --help`). With `--api-base`, always pass `--api-key-env`: without
  it, FreeHand sends the provider's default key (`OPENAI_API_KEY` for `openai-chat`/`openai-responses`,
  `ANTHROPIC_API_KEY` for `anthropic`) to that address; only the ChatGPT sign-in is kept to OpenAI's own address
  *(read, not run)*. `freehand check [--provider … --api-base … --api-key-env … --model …]` proves a provider with
  a tiny live run.
- `--effort <level>` (values in `freehand --help`). A new launch refuses an effort the model does not offer (exit
  2, before any call); otherwise FreeHand fits or transforms it per provider and host *(read, not run)*. Pass it
  every time.
- **No approvals, no sandbox.** Nothing asks before a command in the TUI; the same holds for `-p` and ACP
  *(read, not run)*; commands run as the user. A `pre_bash` hook in `~/.freehand/config.json` is the only gate
  (§ Gotchas). Brief limits are unenforced instructions.
- **Trust the folder first.** An interactive start in a folder with no decision opens "Do you trust the files in this
  folder?", which is a dialog (root `AGENTS.md` § Authority) *(read, not run)*. Headless runs never ask; in an
  untrusted folder they run without the folder's `AGENTS.md` and skills, with a stderr warning *(read, not run)*.
  The decision is stored in `~/.freehand/config.json` under `projects`, keyed by `git rev-parse --show-toplevel`
  of the resolved folder (the folder itself outside git), so each worktree needs its own entry. To pre-trust a
  folder you created, before launch and while no FreeHand process is writing the file:

  ```sh
  f=~/.freehand/config.json; k=$(git -C '<folder>' rev-parse --show-toplevel 2>/dev/null || (cd '<folder>' && pwd -P))
  jq --arg k "$k" '.projects[$k] = "trusted"' "$f" > "$f.tmp" && mv "$f.tmp" "$f"
  ```

- Under Orca the program is unrecognised: `agentIdentity` stays `null`, `worktree ps --agent-wait` has no row, `terminal
  wait --for tui-idle` times out, and `terminal send --wait-submit` stops at `input_accepted`. Read `--screen` to
  see the prompt, a running turn (`esc to interrupt`) and its end (`✓ Worked for …` above an empty `› Ask anything`).
- Right after launch, the screen header names `<VAR> in the environment` when `--api-key-env <VAR>` is passed;
  if it does not, the terminal lacks that variable and the first model call fails *(read, not run)*.

`freehand acp` speaks ACP v1 over stdio (`loadSession`, image and embedded-context prompts, HTTP MCP). It has no
permission requests and no model or mode selectors *(read, not run)*. Orca cannot run a custom ACP agent, so it is
unused there.

## Instruction files it loads

At session start, into the first user message:
- `~/.freehand/AGENTS.md` (or `$FREEHAND_HOME/AGENTS.md`) in every folder *(read, not run)*.
- In a trusted folder only: `AGENTS.md` (`CLAUDE.md` where a folder has none) from the git root down to the session
  folder (just the session folder outside git), outermost first. Each file is cut at 40,000 characters; `@`
  imports stay literal text *(read, not run)*.
- Skills, one line each (name, description, path; the body is read only when the model opens it), except one marked
  `disable-model-invocation`, which is not listed: `~/.freehand/skills/`, and in a trusted folder `.agents/skills/`
  and `.freehand/skills/` at the git root and the session folder *(read, not run)*.

It reads nothing from `~/.codex/`, `~/.claude/` or `~/.agents/`, and no user-level `.agents/skills` *(read, not
run)*: when the task needs the user's global rules, the brief names that file's path and asks the worker to read
it first. Nothing of Laima's loads unless the session folder is inside her clone and trusted.

## Session id

The id is `<YYYYMMDD-HHMMSS>-<6 hex>`, minted when the process starts (before the first prompt), as the folder
`~/.freehand/sessions/<id>/`; a caller cannot choose it. `session.json` there holds `id`, `cwd`, `created`,
`interactive` (plus `project`, and `title` once named). After launch, find it by folder and time:

```sh
for f in ~/.freehand/sessions/*/session.json; do [ "$f" -nt '<brief-file>' ] && cat "$f"; done \
  | jq -r --arg d '<folder, as pwd -P prints it>' 'select(.cwd == $d) | [.id, .created] | @tsv'
```

One id -> record `freehand:<id>`. With several, match `created` to the launch time. Two more sources agree with it:
the worker's `$FREEHAND_SESSION` is that session folder's path (a brief can ask for `basename "$FREEHAND_SESSION"`
in the report), and quitting prints `--resume <id>`. A start that never got a prompt still leaves a folder;
`freehand sessions` (`--all` for every folder) hides it.

## Resume from a session id

```sh
freehand --resume <session-id> "<what changed and what is wanted now>"
freehand --resume <session-id> -p "<what is wanted now>" --json
```

The session keeps its own provider, model, effort, endpoint and limits from `~/.freehand/sessions/<id>/config.json`,
so the provider flags are not needed; `--model` and `--effort` apply to this run only, and provider flags are ignored
with a warning *(read, not run)*. Resume by id works from any folder; the work runs in the stored folder. A unique
id prefix works. `--fork` copies the session on an interactive resume; headless `-p --resume` ignores it and
writes to the original *(read, not run)*. Never `-c` (it continues whichever session last ran in this folder). A
session is locked only during a turn, so a second process can open it *(read, not run)*: never write to one
conversation from two processes.

## Transcripts

`~/.freehand/sessions/<id>/`: `log/journal.jsonl` (every model call with tokens and latency, tool call, result and
reply), `messages.json` (the user's messages), `transcript.json` (the context as the model last left it: the model
may shorten or remove items, so it is not a full record), `config.json`, `prompt.md`, `.state/meta.json` (usage
counters) and `log/outputs/` (spilled tool output). Raw requests sit under `~/.freehand/trace/<id>/` *(read, not run)*.
`freehand sessions export <id>` writes Markdown (`--html` for a page) *(read, not run)*. Nothing is deleted on a
schedule: `freehand gc` (default `--days 30`) removes, among others, old trash, orphan traces and old sessions'
`log/outputs/`, only when run *(read, not run)*. Copy what a task needs into its record.

For **Folders worked in** (for `set-up`): `jq -r .cwd ~/.freehand/sessions/*/session.json | sort -u`.

## How a worker reports back

Through the multiplexer: in an Orca terminal tab, the plain-terminal report block
(`adapters/multiplexers/orca.md` § How you learn a session finished). FreeHand runs the send without asking, and the
send works with the secret-scrubbing environment policy in § Gotchas.

## Remaining usage

FreeHand reads no plan or rate-limit window. `freehand stats [--days 7] [--by-model]` sums its own sessions' tokens and
an estimate at API list prices, beside Codex and Claude Code from their local logs. Per session, `.state/meta.json`
and the headless `result.usage` carry calls and tokens; `cost_usd` is `0` with `cost_known: false` for a model
missing from its price table *(read, not run)*. On a ChatGPT sign-in, read the plan's window as
`adapters/harnesses/codex.md` § Remaining usage does for the same account *(read, not run)*.

## Gotchas

- **Environment.** Commands inherit the whole environment, API keys included, unless `~/.freehand/config.json` sets
  `"shell_environment_policy": {"ignore_default_excludes": false}`, which drops every variable matching `*KEY*`,
  `*SECRET*` or `*TOKEN*` (case-insensitive). No setting re-includes one of those by name, and `set` adds fixed
  values *(read, not run)*. `orca orchestration send` still works from an Orca terminal with the scrub on.
- **Hooks are global and see raw text.** `hooks.pre_bash` (user config only; a repository cannot add one) gets
  `{"event", "session", "cwd", "command"}` as JSON on stdin *(read, not run)*; a non-zero exit refuses the
  command and its stderr (stdout if none) reaches the model as `blocked by hook: …`. The command text includes
  heredoc bodies, so a text-matching hook also refuses a report that quotes a refused command: strip heredoc
  bodies before matching. It is a tripwire, not a boundary.
- **Limits are per session.** `max_turns` and `max_cost_usd` in `~/.freehand/config.json` do not reach new sessions;
  interactive sessions start uncapped and headless ones at 1,000 turns per run. Edit a session's `config.json` while
  it is idle to cap it *(read, not run)*. By default a lost network is retried without end
  (`unbounded_connection_retries: true`); `false` plus `retry_budget_s` bounds it for unattended runs *(read, not
  run)*.
- **Quitting.** Ctrl-D at an empty idle prompt (or `/quit`) exits and prints the resume line; while a turn runs, Esc
  or Ctrl-C stops the turn, and Ctrl-D needs a second press *(read, not run)*. Under Orca: `orca terminal send
  --terminal <handle> --text $'\x04' --json`, then confirm a shell prompt on `--screen` before closing.
- **Every new session titles itself** after its first exchange, with one small extra call to its model, unless
  `"session_titles": "off"` *(read, not run)*.
- In a terminal-launched session, MCP servers come only from `freehand mcp add` (global); the model reaches them
  through `freehand mcp tools` and `freehand mcp call` in bash, with no tool schemas in context until it asks
  *(read, not run)*.
