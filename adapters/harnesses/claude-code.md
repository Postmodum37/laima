# Claude Code adapter

Version checked: Claude Code 2.1.353

Release notes: https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md

Tool guide: `claude --help`, and the built-in `claude-code-guide` agent for questions about Claude Code itself

How a session runs on Claude Code: its argv, what it loads, where its history lives. The multiplexer adapter
covers the terminal it runs in. *(read, not run)* marks a fact read in the documentation or `claude --help` and
not run.

## Launch with a brief

```sh
claude --dangerously-skip-permissions --session-id <uuid> --model <model> --effort <level> \
  "Read <brief-file> and carry it out."
```

- Bypass mode is the default for a worker, so that it does not stop for a permission on every command. When the
  role's row in `local/Laima/setup.md` names another mode, pass `--permission-mode <mode>` in its place. Under bypass
  the limits in the brief are instructions, and nothing enforces them.
- `--model` and `--effort` come from the same row, each optional. Valid `--effort` levels are `low`, `medium`, `high`,
  `xhigh` and `max` (`claude --help`). `<uuid>` is the id you choose (§ Session id).
- The brief travels as a file: give its absolute path in a one-line prompt, as above.
- Keep it interactive. Print mode (`-p`) ends after one answer: nothing to watch, message or ask again.
- An added flag goes right after `claude`. `--add-dir <directories...>` takes several values, so placed just before
  the prompt it takes the prompt as one more folder, and the session starts without its brief *(read, not run)*.
- `--advisor <model>` (omitted from `claude --help`) enables the experimental server-side advisor for one session
  without writing `advisorModel` to user settings (where a multiplexer's supervised launcher lacks the flag, launch in a
  terminal tab). The main model keeps its prompt cache, while each advisor call logs `type: "advisor_message"` in the
  session JSONL and reads the full transcript uncached at the advisor model's rate. Feature-flag fetching is required
  (`DISABLE_TELEMETRY` blocks it, `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` turns it off, and costlier advisor models may
  require usage-credits consent *(read, not run)*).

## Instruction files it loads

A worker loads the user's own files (`~/.claude/CLAUDE.md`, `~/.claude/rules/`, their settings, hooks and skills
in `~/.claude/skills/`) and the project's: `CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md` and `.claude/rules/`
in its folder and in every folder above it up to the filesystem root, with the project's skills in
`.claude/skills/`, its settings and its auto memory. That memory is kept in `~/.claude/projects/<folder>/memory/`,
`<folder>` written as under § Transcripts from the repository's main checkout, which its worktrees and subfolders
share *(read, not run)*, or from the folder itself outside git. It reads `AGENTS.md` in those folders too, by default
only when none of them holds one of the three `CLAUDE.md` files. A subfolder's `CLAUDE.md` loads once the session
reads any file in that folder, by a shell command as well as by its Read tool, and the session follows it. A
subfolder's `AGENTS.md` loads when the Read tool opens a file there, and not on a shell `cat`. A subfolder's
`.claude/skills/` are listed once the Read tool opens a file there. A `.claude/rules/` file with `paths:` loads when
the Read tool opens a file its globs match. For skills and rules, a shell command is untested. A Read through a
subfolder that is a symlink to a folder outside the project loads no `CLAUDE.md` from that folder. After a
compaction, a subfolder's `CLAUDE.md` loads again at the next read there (all seen on 2.1.352). When
`CLAUDE_CONFIG_DIR` is set, `~/.claude` instructions stop loading unless imported or linked from that config folder
*(read, not run)*.

It loads nothing of yours while the workspace sits outside your folder, so the brief carries all the role and
the task need. Keep the folder holding the workspaces free of instruction files: they would load into every worker.
Because of that upward walk, a worktree nested inside the main checkout (such as `<repo>/.worktrees/<name>`) also
loads instruction files from the main checkout's branch and can trigger ancestor `@import` warnings when branches
diverge (Claude Code `#16600`) *(read, not run)*; external worktrees outside the main checkout avoid both.

To see which of these files a session loaded, and when and why, give that one session an `InstructionsLoaded` hook.
Make its settings and log in a fresh private folder outside any repository, because the log holds absolute paths and
must not mix with an earlier run. `jq` writes the paths into the hook command already quoted:

```sh
d=$(mktemp -d) && jq -n --arg jq "$(command -v jq)" --arg log "$d/loaded.jsonl" '{hooks: {InstructionsLoaded: [{hooks: [{type: "command", command: "\($jq | @sh) -c \"{load_reason, memory_type, file_path, trigger_file_path, parent_file_path, globs}\" >> \($log | @sh)"}]}]}}' > "$d/trace.json"
```

Start the session with `--settings "$d/trace.json"`, which applies to it alone. Each line records one load of a
`CLAUDE.md`, `AGENTS.md`, `.claude/rules/` file or `@` import, with `load_reason` `session_start`, `include` (the
importer in `parent_file_path`), `nested_traversal` (the file read in its folder in `trigger_file_path`),
`path_glob_match` (a `paths:` rule) or `compact`. After a compaction the files loaded at start log `compact`, and
their imports `include`, with the next turn rather than at `/compact`. Skills raise no line (all seen on 2.1.352).
Read the log for the loads it shows: a line says a file loaded, not that the session followed it or received it
whole, and a missing line or an empty log does not show that a file stayed out. Delete the folder once read
(`rm -r "$d"`).

## Session id

You choose it. Generate one with `uuidgen | tr 'A-Z' 'a-z'`, pass it as `--session-id`, and write
`claude:<uuid>` into the task record at launch. To check it, or to learn the id of a session the user
started: `~/.claude/sessions/<pid>.json` holds `sessionId` and `cwd` for the running Claude Code process `<pid>`,
which the multiplexer gives (Herdr: `foreground.pid` in `hc get <address> --json`).

## Resume from a session id

```sh
claude --dangerously-skip-permissions --resume <session-id> --model <model> --effort <level> \
  "<what changed and what is wanted now>"
```

Give the mode the task's Timeline recorded at launch; the bypass flag above is the default. Start it in the folder the
session first ran in, because transcripts are filed by working directory. When that folder went with the workspace,
recreate it at the same path first (`launch` § Resume a closed session records it): a worktree of a task with a branch
checks that branch out (`git -C <repo> worktree add <path> <branch>`), so that the session commits where it did before.
A copy made at a commit, or a branch already deleted (`finish` removes a merged one), is detached at the last commit the
record's Timeline names (`git -C <repo> worktree add --detach <path> <commit>`). Resume while the transcript still
exists. The id stays the same; give the mode, model and effort flags again *(read, not run)*.

Before a conversation goes on under another account or organization than it started on, it asks whether to exit,
change login or continue in a copy; `CLAUDE_CODE_DISABLE_ACCOUNT_DIALOG=1` turns that dialog off *(read, not run)*.
On Rex, resume interactively by omitting the final prompt argument. Check the screen for the account dialog before
sending the new instruction from a clear prompt (`launch` § Resume a closed session).

Claude Code reports no resume command to its terminal (OSC 7577), so Herdr's recovery of a lost kept terminal
brings back a shell, not the session (Herdr adapter § After a reboot): resume it as above *(read, not run)*.

## Transcripts

`~/.claude/projects/<folder>/<session-id>.jsonl`, where `<folder>` is the session's working directory with every
character that is not a letter or digit replaced by `-`. Claude Code deletes a transcript after
`cleanupPeriodDays`, 30 by default *(read, not run)*, and the format changes between versions. So copy what a task
needs later into its record; the id is a pointer that expires.

**Folders worked in**, for `set-up`: `~/.claude/history.jsonl` has one line per prompt the user typed, with its
folder in `project` and the time in `timestamp` (milliseconds); it outlives the transcripts. Its `display` field
holds the prompt's text, so select only the folder. `fromjson?` skips a line cut short while the file is being
written, which would otherwise end the count there. Prompts per folder over the last 30 days:

```
jq -rR 'fromjson? | select(.timestamp > (now-30*86400)*1000) | .project // empty' ~/.claude/history.jsonl | sort | uniq -c | sort -rn
```

## How a worker reports back

Under bypass mode the send runs unasked. Under `auto` or `manual` mode it can be stopped: auto mode can refuse
`hc send` as unsanctioned communication until the user's settings allow `Bash(hc send:*)`; ask the user
(multiplexer adapter § How you learn a session finished).

## Remaining usage

```sh
claude -p "/usage"
```

On a subscription account it prints the share used of the current five-hour session, of the week across all
models and of the week for the top model, each with its reset time. A section on what contributes to the usage
follows the three readings. An account can also hit an extra-usage spend limit separate from the two time windows;
treat a hit spend cap as running short. It takes about six seconds and can run from any folder. An account billed by
API key has no such windows, and what it prints then is not verified: ask the user for the figure.

## Gotchas

- Bare `/compact` can miss `CLAUDE.md` Compact Instructions. Use `/compact <focus>` while warm or `/clear` and
  reorient. Native 1M models auto-compact near 400K unless set via `--autocompact`. *(read, not run)*
- An untrusted folder stops the session at a trust prompt before the brief runs, in bypass mode too (Herdr and Rex show
  `blocked`, message `trust this folder`). The options are `No, exit`, selected first, and `Yes, I trust this folder`;
  the selected line is marked `❯`, and the answer is kept in `~/.claude.json`. The dialog shows only the folder or
  repository being trusted, one warning and a docs link, rather than listing its rules, hooks and settings files
  *(read, not run)*. Trust goes by a worktree's main repository, so the prompt shows once per repository; a plain
  folder under a trusted folder shows none. The root `AGENTS.md` § Authority says when it is yours; the multiplexer
  adapter § Waiting on the user, how to answer it.
- Its question dialog lists the options, then `Type something.` for an answer of one's own, then `Chat about
  this`. With several questions, `enter` on an answer moves to the next question, and a last screen, `Review
  your answers`, takes one more `enter` on `Submit answers`. The status message the multiplexer shows stays on
  the first question throughout: read the screen. A permission prompt or question waits while the prompt holds an
  unsent message: send, clear or stash it (`ctrl+s`) to answer *(read, not run)*.
- A message typed into a session or handed to its hooks during one of its tool calls is shown when that call
  returns, under a note that the user sent a new message while it worked, under Herdr, Rex and cmux alike: a
  report sent during a `sleep` shows when the sleep ends. Its tag, not that note, says whose it is. Its own
  question dialog is the exception: what each multiplexer does with a message then is in its adapter § How you
  learn a session finished.
- Under critical memory pressure it stops the background commands of a session idle for 30 minutes with no turn or
  subagent running, and may give no notice *(read, not run)*: a lead's background wait (multiplexer adapter) can end
  so.
- Commands with a long `sleep` run rather than being refused, moving to the background at their Bash tool timeout (two
  minutes by default) or when a message arrives *(read, not run)*. A wait for a report or an external event runs in the
  background or not at all (`launch` step 7).
- Without a mode flag the session runs in the user's default mode, which may stop for permissions.
- The first bypass launch on a machine shows a one-time warning that the user has to accept (not verified).
- Plan mode ends at an approval dialog that waits on a person; a planning worker is launched like any other.
- When its start screen shows `Code Mode (experimental) is on`, the session can be resumed only with Code Mode on,
  and it has no Chrome or computer-use tools: a brief that needs a browser names a command-line browser from
  `local/Laima/setup.md` § Tools found.
- For configuration, `claude doctor` flags settings the schema rejects, such as a malformed permission rule, an
  unknown hook event or a matcher given as a list, and not an agent or skill frontmatter field it does not know (seen
  on 2.1.352). The harness ignores such a field without a message *(read, not run)*.
- A single-value key normally takes the value of the highest layer that sets it: managed settings, `--settings`,
  `.claude/settings.local.json`, `.claude/settings.json`, then the user's file; however, `disableAllHooks`,
  `disableSkillShellExecution` and `"skipWebFetchPreflight": false` in user settings win over `.claude/settings.json`,
  though not over `.claude/settings.local.json`. Hooks and lists such as `permissions.allow` merge across layers
  instead, so a `--settings` hook adds to the others. Only managed settings can switch off managed hooks, and managed
  `allowManagedHooksOnly` blocks every other layer's hooks. *(read, not run)*
