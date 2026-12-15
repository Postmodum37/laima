# FreeHand adapter

Version checked: FreeHand 0.1.5

Release notes: https://github.com/microsoft/FreeHand/releases

Tool guide: `freehand --help` and `freehand <command> --help`, `freehand doctor`, and `docs/` in the repository (`usage.md`, `config.md`, `security.md`, `acp.md`)

How a session runs on FreeHand (`freehand`), a minimal harness: one `bash` tool, a short `prompt.md` system prompt
(plus an interactive note), no plan, todo or subagent tools, no built-in review command, and context the model edits
itself. Its docs advise a frontier model. Exclude FreeHand from standalone `roles/builder.md` builds unless the
coordinator assigns an independent `roles/reviewer.md` step before advancing past step 2 (`workflows/build.md`);
keep it eligible for independent reader, research, reviewer and lead roles. The multiplexer adapter covers the
terminal. Interactive launch and exact-id resume on the stock ChatGPT route, an already-trusted folder, file-backed
reporting, a FreeHand-led supervised child, and an idle-screen quit to the shell are observed in an Orca terminal.
Facts marked *(read, not run)* are not live-verified.

## Capabilities

| Capability | Kind | Detail |
|---|---|---|
| Lifecycle hooks | fallback | Only `pre_bash` documented, in global config `${FREEHAND_HOME:-~/.freehand}/config.json` (§ Launch with a brief, § Gotchas); no session start/resume/after-compaction or turn-stop hook documented — `pre_bash` is a command gate, not a lifecycle hook; core runs start/resume/after-compaction orientation, before-compaction capture at its checkpoints, and the turn-stop/end-of-turn unanswered-message check explicitly (§ Launch with a brief, § Resume from a session id) |
| Session log | native | `${FREEHAND_HOME:-~/.freehand}/sessions/<id>/log/journal.jsonl` (calls, tokens, tools, replies) (§ Transcripts); no cached-input field is documented for this log, so the cached share is unknown |
| Worker report-back | fallback | No native file tool, dispatch id or `worker_done` preamble: literal shell heredoc writes the report to the brief's absolute path, multiplexer send to the lead, lead collects the mail and rechecks the file (§ How a worker reports back) |
| Remaining usage | fallback | `freehand status` shows auth expiry only, no remaining plan windows; `freehand stats` token/estimate sums and `.state/meta.json`/`result.usage` per-session counters (§ Remaining usage); plan windows via `adapters/harnesses/codex.md` § Remaining usage as a proxy only after confirming the same account and pool *(read, not run)*; if that equality cannot be confirmed there is no plan-window figure — stop and ask the user rather than launching the run on a paid key (§ Remaining usage) |

## Launch with a brief

Orca lists no FreeHand agent id (`orca agent installed --json`) and offers no custom ACP agent, so a FreeHand worker
runs in a terminal tab (`adapters/multiplexers/orca.md` § Terminal tab (fallback)), never as a supervised worker:

```sh
freehand --provider openai-responses --model <id> --effort <level> \
  "Read <absolute brief path> by itself as your first lookup, then carry it out."
```

- The first word that is not a subcommand is the first prompt of an interactive session (`--help` does not show
  this). `-p "<task>"` runs headless instead and exits when the turn ends; add `--json` for one event per line on
  stdout, ending in a `result` event with `status`, `summary`, `session` and cumulative `usage`.
- **ChatGPT plan route.** `freehand login` once, confirm with `freehand status`, then launch as above omitting
  `--api-base`/`--api-key-env`. Preflight before launch, read-only: `status` shows ChatGPT plan sign-in and
  new-session provider `openai-responses`; if it does not, stop and ask — `auto` alone guarantees neither stock
  routing nor confinement (§ Gotchas). After the first call, confirm from the session's own files instead:
  `config.json` provider/base/`auth: auto` and `.state/meta.json` resolved `auth: chatgpt`. Never explicit
  `auth: chatgpt` beside a custom base *(read, not run)*.
- **Provider and custom base.** `--provider <provider>` (values in `freehand --help`). With `--api-base`, always
  pass `--api-key-env <VAR>` naming a dedicated key for that host: without it, FreeHand sends the provider's
  default key (`OPENAI_API_KEY` for `openai-chat`/`openai-responses`, `ANTHROPIC_API_KEY` for `anthropic`) to
  that address *(read, not run)*. Routes are distinct; never substitute silently. `freehand check [--provider …
  --api-base … --api-key-env … --model …]` runs a tiny provider check.
- `--effort <level>` (values in `freehand --help`). A new launch refuses an effort the model does not offer (exit
  2, before any call); otherwise FreeHand fits or transforms it per provider and host *(read, not run)*. Pass it
  every time, and save the original launch flags in the task record for resume.
- **The brief is not loaded for you.** Pass it by absolute path as the first prompt. When the task needs the user's
  global rules, name that file separately in the brief or first prompt (for Codex globals, `~/.codex/AGENTS.md`) and
  tell the worker to read it first: FreeHand loads none of it itself (§ Instruction files it loads).
- **No approvals, no sandbox.** Nothing asks before a command in the TUI; the same holds for `-p` and ACP
  *(read, not run)*; commands run as the user. A `pre_bash` hook in the global config
  (`${FREEHAND_HOME:-~/.freehand}/config.json`) is the only gate (§ Gotchas). Brief limits are unenforced.
- **Trust the folder first, with authority.** A start with no decision opens a trust dialog (root `AGENTS.md`
  § Authority): stop and never send the brief into it *(read, not run)*. Headless runs never ask and skip an
  untrusted folder's `AGENTS.md` and skills with a stderr warning *(read, not run)*. Pre-trust only a resolved
  owned folder (created by you, a registered project, or named by the user), before launch, while no FreeHand
  process writes the file. Keyed by git top level (the folder itself outside git) in the global config's
  `projects` (`${FREEHAND_HOME:-~/.freehand}/config.json`); each worktree needs its own entry, and a key that is
  not your intended folder stops the launch:

  ```sh
  f=${FREEHAND_HOME:-"$HOME/.freehand"}/config.json
  k=$(git -C '<folder>' rev-parse --show-toplevel 2>/dev/null || (cd '<folder>' && pwd -P))
  jq --arg k "$k" '.projects[$k] = "trusted"' "$f" > "$f.tmp" && mv "$f.tmp" "$f"
  ```

- **Two folders, two checks.** The Orca terminal is created in a registered workspace and its command `cd`s to the
  session folder (multiplexer adapter § Terminal tab (fallback)), so the Orca worktree and FreeHand's actual cwd
  differ by design. Verify both: the terminal's `worktreeId` and the session folder in `session.json` (§ Session
  id). On resume the screen header can show the launch folder while the shell works in the stored folder — the
  shell's `pwd` (and `session.json`'s `cwd`), not the header, proves the effective cwd. Omit `exec` from the
  terminal command so an exit leaves the shell and its screen readable.
- Under Orca the program is unrecognised: `agentIdentity` stays `null`, `worktree ps --agent-wait` has no row,
  `terminal wait --for tui-idle` times out, and `terminal send --wait-submit` stops at `input_accepted`. Read
  `--screen` instead: a running turn shows `esc to interrupt`; an idle one shows `✓ Worked for …` above an empty
  `› Ask anything`. Confirm that idle screen, with no dialog or drafted text, before sending a follow-up or closing
  (§ Gotchas, Quitting).
- After launch the header names `<VAR> in the environment` when `--api-key-env <VAR>` is passed; if not, the
  terminal lacks that variable and the first call fails *(read, not run)*.

`freehand acp` speaks ACP v1 over stdio with no permission requests and no model or mode selectors *(read, not
run)*. Orca cannot run a custom ACP agent, so it is unused there; ACP alone supplies none of the contracts in
§ How a worker reports back.

## Instruction files it loads

At session start, into the first user message:
- `~/.freehand/AGENTS.md` (or `$FREEHAND_HOME/AGENTS.md`) in every folder *(read, not run)*.
- In a trusted folder only: `AGENTS.md` (`CLAUDE.md` where a folder has none) from the git root down to the session
  folder (just the session folder outside git), outermost first. Each file is cut at 40,000 characters; `@`
  imports stay literal text *(read, not run)*.
- Skills in that first user message, one line each (name, description, path; the body is read only when the model
  opens it), except one marked `disable-model-invocation`, which that message does not list *(read, not run)*:
  `~/.freehand/skills/`, and in a trusted folder `.agents/skills/` and `.freehand/skills/` at the git root and
  the session folder. The `freehand skills` command is a different surface: it lists such a skill.

It reads nothing from `~/.codex/`, `~/.claude/` or `~/.agents/`, and no user-level `.agents/skills` *(read, not
run)*: when the task needs the user's global rules, the brief names that file's path and asks the worker to read
it first. Nothing of Laima's loads unless the session folder is inside her clone and trusted.

## Session id

The id is `<YYYYMMDD-HHMMSS>-<6 hex>`, minted when the process starts (before the first prompt), as the folder
`${FREEHAND_HOME:-~/.freehand}/sessions/<id>/`; a caller cannot choose it. `session.json` there holds `id`, `cwd`,
`created`, `interactive` (plus `project`, and `title` once named). After launch, find it by folder and time:

```sh
home=${FREEHAND_HOME:-"$HOME/.freehand"}
find "$home/sessions" -maxdepth 2 -name session.json -type f -newer '<brief-file>' \
  -exec cat {} + 2>/dev/null \
  | jq -r --arg d '<folder, as pwd -P prints it>' 'select(.cwd == $d) | [.id, .created] | @tsv'
```

One id -> record `freehand:<id>`, distinct from the Orca terminal handle (`term_…`). With several, match
`created` to launch time. `$FREEHAND_SESSION` is that session folder's path, and quitting prints `--resume
<id>`. A start with no prompt still leaves a folder; `freehand sessions` hides it.

## Resume from a session id

```sh
freehand --resume <session-id> "<what changed and what is wanted now>"
freehand --resume <session-id> -p "<what is wanted now>" --json
```

Exact-id resume works from any launch folder and the work runs in the stored folder (shell `pwd` proves it,
§ Launch with a brief). The session keeps its provider, endpoint and limits from its `config.json`, so provider
flags are not needed; `--model`/`--effort` apply to this run only, and provider flags are ignored with a warning
*(read, not run)*. A unique id prefix works. `--fork` copies on interactive resume; headless `-p --resume`
ignores it *(read, not run)*. Never `-c`. A session is locked only during a turn, so a second process can open
it *(read, not run)*: never write to one conversation from two processes. Save the original flags beside the
id; a trust dialog on the screen stops the resume like at launch.

## Transcripts

`${FREEHAND_HOME:-~/.freehand}/sessions/<id>/`: `log/journal.jsonl` (calls, tokens, tools, replies),
`messages.json`, `transcript.json` (context as last left, not a full record), `config.json`, `prompt.md`,
`.state/meta.json` (usage counters), `log/outputs/` (spilled output); raw requests under
`${FREEHAND_HOME:-~/.freehand}/trace/<id>/` (beside `sessions/`, not inside the session folder) *(read,
not run)*. `freehand sessions export <id>` writes Markdown *(read, not run)*. `freehand gc` (default 30 days)
removes old trash/traces/outputs only when run *(read, not run)*. Copy what a task needs into its record.

For **Folders worked in** (for `set-up`): read only each `session.json`'s `cwd`, never a transcript, and print
nothing when there are no session files:

```sh
home=${FREEHAND_HOME:-"$HOME/.freehand"}
find "$home/sessions" -maxdepth 2 -name session.json -type f -exec jq -r .cwd {} + 2>/dev/null | sort -u
```

## How a worker reports back
**As a worker,** through the multiplexer: in an Orca terminal tab, the plain-terminal report block
(`adapters/multiplexers/orca.md` § How you learn a session finished). FreeHand has no dispatch id, no `worker_done`
preamble and no native file tool: in its brief, replace "file tool" with a literal, non-interpolated shell write
(such as `cat <<'EOF' > '<path>'`) so shell expansion never alters report or message text. It writes the full report
to the absolute path in its brief first, then sends the numbered message file unchanged to the lead's literal
address with the multiplexer adapter's send command and confirms `"ok": true` in FreeHand's own receipt; the lead
then collects the mail (delivery, not the sender's receipt) and rechecks the report file. FreeHand runs the send
without asking, and the send works with the secret-scrubbing environment policy in § Gotchas.

**As a lead over supervised children,** a FreeHand terminal can start one without being supervised itself
(multiplexer adapter § Supervised worker); the child's mail is addressed to the starter. Check the bound Run
first (`run-current`): an unbound caller binds a new Run at start. Record child Run/task/dispatch ids beside,
never instead of, its terminal handle and `freehand:<id>`. `--worktree current` selects the Orca workspace, not
FreeHand's cwd. End the turn; collect manually next turn with `check` (`--peek` first), reconcile `worker-show`,
then `worker-release` and verify. Mailbox receipt is not a wake: no auto-wake here is established.

## Remaining usage

`freehand status` identifies the ChatGPT sign-in and a token validity in minutes with auto-refresh: auth expiry,
not a model quota window, and no reset time reported elsewhere is a FreeHand quota reading. It shows no remaining
plan windows. `freehand stats [--days 7] [--by-model]` sums its own sessions' tokens and an API-price estimate.
Per session, `.state/meta.json` and headless `result.usage` carry calls and tokens; `cost_usd` is `0` with
`cost_known: false` when the model is missing from its price table *(read, not run)*. Use
`adapters/harnesses/codex.md` § Remaining usage as a plan-window proxy only after confirming the same account and
pool *(read, not run)*; when a window runs short, stop and ask rather than launching the plan run on a paid key.

## Gotchas

- **ChatGPT credential routing.** Explicit `auth: chatgpt` returns the plan credential before the 0.1.5
  official-base check, which attaches it to the configured Responses base: never pair it with a custom
  `--api-base` *(read, not run)*. No token was sent to a custom endpoint to prove this; the stock route needs
  none. `auth: auto` is not a guarantee either — the preflight in § Launch with a brief is the operator's check.
- **Environment.** Unless the global config (`${FREEHAND_HOME:-~/.freehand}/config.json`) sets
  `"shell_environment_policy": {"ignore_default_excludes": false}`, commands inherit everything, keys included.
  The scrub drops bash variables matching `*KEY*`/`*SECRET*`/`*TOKEN*` (case-insensitive), leaving e.g.
  `ORCA_TERMINAL_HANDLE`; a configured shell-policy `exclude` list adds its patterns to that default scrub
  (with `ignore_default_excludes: false`); `set` adds fixed values, nothing re-includes by name. Hook
  subprocesses skip that filter *(read, not run)*. Dropping names is not isolation: files, login-shell startup
  and local services can
  still reach credentials. Orchestration mail works with the scrub on.
- **Hooks are global and see raw text.** `hooks.pre_bash` (user config only) gets `{"event", "session", "cwd",
  "command"}` on stdin *(read, not run)*; non-zero refuses and stderr reaches the model as `blocked by hook: …`.
  Heredoc bodies are in that text, so a hook can refuse a report quoting a refused command. Skip only verified
  literal data; expandable heredocs execute substitutions and stay visible. A tripwire, not a boundary: enforce
  scope with filesystem and server-side controls.
- **Limits are per session.** `max_turns`/`max_cost_usd` in global config do not reach new sessions; interactive
  sessions start uncapped, headless at 1,000 turns. Edit a session's `config.json` while idle to cap it *(read, not
  run)*; `max_cost_usd` is an estimate gate, ineffective at an unknown price. Retries are unbounded by default;
  `false` plus `retry_budget_s` bounds waits **per model call**, not wall time, so unattended runs need a separate
  task deadline *(read, not run)*.
- **Quitting.** Ctrl-D at an empty idle prompt (or `/quit`) exits and prints the resume line. While a turn runs,
  Esc/Ctrl-C stops it and Ctrl-D needs a second press *(read, not run)*. At finish: report filed and collected,
  idle screen seen (§ Launch with a brief), then `orca terminal send --terminal <handle> --text $'\x04' --json`,
  confirm a shell prompt, and only then close the owned tab (multiplexer adapter § Close a session). A quiet tab
  alone never proves success.
- **Every new session titles itself** after its first exchange, with one small extra call to its model, unless
  `"session_titles": "off"` *(read, not run)*.
- In a terminal-launched session, MCP servers come only from `freehand mcp add` (global); the model reaches them
  through `freehand mcp tools` and `freehand mcp call` in bash, with no tool schemas in context until it asks
  *(read, not run)*.
