# Claude Code adapter

Version checked: Claude Code 2.1.358

Release notes: https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md

Tool guide: `claude --help`, and the built-in `claude-code-guide` agent for questions about Claude Code itself

Argv, instruction loading, history and gotchas for Claude Code. The multiplexer adapter covers the terminal.
*(read, not run)* marks doc/`--help` facts not live-verified.

## Launch with a brief

```sh
claude --dangerously-skip-permissions --session-id <uuid> --model <model> --effort <level> \
  "Read <brief-file> and carry it out."
```

- Bypass (`--dangerously-skip-permissions`) is the worker default; use `--permission-mode <mode>` if
  `local/Laima/setup.md` names another. Brief limits are unenforced under bypass.
- `--model` and `--effort` (`low`, `medium`, `high`, `xhigh`, `max`) come from `setup.md`; `<uuid>` is your fresh id.
- Keep it interactive (`-p` exits after one turn). Pass extra flags right after `claude`—`--add-dir <dirs...>` consumes
  trailing args and swallows the prompt if placed last *(read, not run)*.
- **Helper models:** a subagent with no model in its call or its definition runs on the session's model, so a costly
  session gets costly helpers. `CLAUDE_CODE_SUBAGENT_MODEL=<model>` at launch changes that default, except for the
  built-in Explore and Plan agents *(read, not run)*.
- `--advisor <model>` (undocumented in `--help`) enables the experimental server-side advisor per session without
  writing user settings; each advisor call reads the transcript uncached at the advisor's rate (`DISABLE_TELEMETRY`
  blocks it; `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` disables it *(read, not run)*).

## Instruction files it loads

Loads user files (`~/.claude/CLAUDE.md`, `~/.claude/rules/`, settings, hooks, `~/.claude/skills/`) plus project files
walking **up to `/`**: `CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md`, `.claude/rules/`, `.claude/skills/`,
settings and auto memory (`~/.claude/projects/<folder>/memory/`, keyed by main checkout). Reads `AGENTS.md` only when
none of the three `CLAUDE.md` names exists in that folder or an ancestor. Subfolder `CLAUDE.md` loads on Read or shell
access (and reloads after compaction); subfolder `AGENTS.md`, `.claude/skills/` and `paths:` rules load when Read opens
a file there. `CLAUDE_CONFIG_DIR` overrides `~/.claude` *(read, not run)*.

Keep workspace parent folders free of instruction files, and use external worktrees rather than nested
`<repo>/.worktrees/` (which inherit the main checkout's branch instructions *(read, not run)*).

## Session id

Generate with `uuidgen | tr 'A-Z' 'a-z'`, pass `--session-id`, and record `claude:<uuid>`. For running/user sessions,
read `sessionId` and `cwd` from `~/.claude/sessions/<pid>.json` (`<pid>` from the multiplexer, e.g. Herdr
`foreground.pid`). Under Orca supervised launch, run `adapters/multiplexers/orca/scripts/orca-view session-id
<dispatchId>` after turn 1.

## Resume from a session id

```sh
claude --dangerously-skip-permissions --resume <session-id> --model <model> --effort <level> \
  "<what changed and what is wanted now>"
```

Run from the original folder with the original mode/model/effort (if deleted, recreate the worktree on its branch or
`--detach` at the last recorded commit). Switching account/org shows an account dialog
(`CLAUDE_CODE_DISABLE_ACCOUNT_DIALOG=1` disables it *(read, not run)*; on Rex omit the prompt arg and clear the dialog
first). Claude Code emits no OSC 7577 resume command, so Herdr reboot recovery returns a shell—resume as above
*(read, not run)*.

## End a session

At an idle, empty prompt press Ctrl-D twice in one send (about a second apart is too slow and only repeats `ctrl+d
again to exit`), or enter `/exit`. A closed terminal or SIGTERM also ends it cleanly: each way stops its stdio MCP
servers, but not always a process such a server started itself.

## Transcripts

`~/.claude/projects/<folder>/<session-id>.jsonl` (`<folder>` replaces non-alphanumerics with `-`; deleted after
`cleanupPeriodDays`, default 30 *(read, not run)*). Copy durable facts into the task record.

**Folders worked in** (`set-up`), last 30 days from `~/.claude/history.jsonl`:

```sh
jq -rR 'fromjson? | select(.timestamp > (now-30*86400)*1000) | .project // empty' ~/.claude/history.jsonl | sort | uniq -c | sort -rn
```

## How a worker reports back

Runs unasked under bypass. In `auto` mode, `hc send` may be blocked as unsanctioned communication until user settings
allow `Bash(hc send:*)`—ask the user.

## Remaining usage

```sh
claude -p "/usage"
```

Takes ~6s from any folder on subscription accounts (prints 5-hour, weekly all-model, weekly top-model windows and
resets; a hit extra-usage spend cap counts as running short). For API-key accounts, ask the user.

## Gotchas

- **Compaction:** bare `/compact` can skip `CLAUDE.md` Compact Instructions; use `/compact <focus>` or `/clear` and
  reorient. Native 1M models auto-compact near 400K unless `--autocompact` is set *(read, not run)*.
- **Trust prompt:** untrusted repos block before the brief even in bypass (`blocked`, `trust this folder`; `No, exit`
  selected first, `Yes, I trust this folder` below, saved in `~/.claude.json`, shared across worktrees of the repo).
  Apply `AGENTS.md` § Authority.
- **Question dialogs:** options, then `Type something.`, then `Chat about this`. Multi-question flows advance on
  `enter` to a final `Review your answers` -> `Submit answers` screen while multiplexer status stays on question 1—read
  the screen. Clear/stash (`ctrl+s`) any unsent prompt text before answering *(read, not run)*.
- **Mid-turn messages:** messages arriving during a tool call appear when it returns labeled as user input; trust the
  sender tag (`<hc from=…>`), not the harness label.
- **Background waits & sleep:** critical memory pressure can silently kill background commands of a 30m-idle session
  *(read, not run)*. Long `sleep` moves to background at the 2m Bash timeout—run waits in background or not at all.
- **Modes & Code Mode:** omitting a mode flag uses default permissions. The first bypass launch on a machine stops at
  a warning only the user may accept. Plan mode blocks at an approval dialog—launch planners normally. Sessions started
  with `Code Mode (experimental)` must resume with it and lack Chrome/computer-use tools.
- **Settings precedence:** `claude doctor` validates schema (ignores unknown frontmatter fields silently). Single-value
  keys take highest layer (managed > `--settings` > `settings.local.json` > `settings.json` > user), except user
  `disableAllHooks`, `disableSkillShellExecution` and `"skipWebFetchPreflight": false` beat project `settings.json`.
  Hooks and `permissions.allow` merge across layers; managed `allowManagedHooksOnly` blocks others *(read, not run)*.
