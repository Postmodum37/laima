# Codex adapter

Version checked: Codex CLI 0.173.0

Release notes: https://github.com/openai/codex/releases

Tool guide: `codex --help` and `codex <command> --help`, and the built-in system skill `openai-docs` for questions about Codex itself

How a session runs on Codex: its argv, what it loads, where its history lives. The multiplexer adapter covers
the terminal it runs in. *(read, not run)* marks a fact read in documentation, `codex --help` or source and not
run.

## Launch with a brief

```sh
codex --no-daemon --dangerously-bypass-approvals-and-sandbox -m <model> -c model_reasoning_effort=<level> \
  "Read <brief-file> by itself as your first lookup, then carry it out."
```

- `--no-daemon` on every launch and resume, because Herdr's manual asks for it: a session served by Codex's shared
  daemon would run its commands under another terminal's identity. With a daemon already running, a launch
  without the flag behaves the same as one with it: its command runs as its own child, with its own terminal's
  `HC_TERMINAL_ID`. What a launch that starts the daemon itself does is not verified.
- Bypass mode is the default, so that a worker does not stop for an approval on every command; when the role's
  row in `local/Laima/setup.md` names another mode, pass `-s <sandbox> -a <approval>` instead. Under bypass the brief's
  limits are instructions that nothing enforces. Model and effort come from the same row, each optional; current Codex
  models accept `low`, `medium`, `high`, `xhigh`, `max` and `ultra` for `model_reasoning_effort` (check
  `~/.codex/models_cache.json` for a specific model's `supported_reasoning_levels`).
- The brief travels as a file: give its absolute path in a one-line prompt, as above. `@file` is not expanded.
- Keep it interactive. `codex exec` ends after one answer: nothing to watch, message or ask again.
- Add `-c mcp_servers.<name>.enabled=false` for each stdio MCP server that `local/Laima/setup.md` lists as unused
  by workers, on launch and resume. An enabled stdio server starts at launch as a child of the Codex process,
  also an optional one whose tools an earlier session listed. Codex defers one to its first tool call only when
  it rebuilds its servers within a running session, never at launch, and required servers connect at startup
  *(read, not run)*. A session that exits uncleanly can leave the servers it started running (§ End a session).

## Instruction files it loads

At start, and only then, a worker loads the user's `~/.codex/AGENTS.md` and each `AGENTS.md` from the project
root (the nearest folder above it holding `.git`) down to its own folder. Project files share 32 KiB and the
rest is cut silently; a project the user's config marks untrusted loads none. Skills come from the project's
`.agents/skills/` *(read, not run)* and the user's `~/.agents/skills/`. Its memories, where the user keeps them, sit
in `~/.codex/memories/`, one store for every folder. Under Herdr a Codex worker can load the user's
`herdr` skill, when they linked it globally (README § Making her yours), and read its lead's screen without being
asked. It loads nothing of yours and no `CLAUDE.md`, so the
brief carries all the role and the task need, and names a project's `CLAUDE.md` to read when its rules live
there.

## Session id

Codex chooses it; no launch flag sets it. Note the time just before the launch, in UTC:
`date -u +%Y-%m-%dT%H:%M:%S`. Once the first turn has started (a session writes its file then), read the first line
of each session file written since the brief: it holds the session's folder (resolved, as `pwd -P` prints it), its
start time in UTC and its source, an object for a subagent's session.

```sh
find ~/.codex/sessions -name 'rollout-*.jsonl' -newer <brief-file> -exec sh -c 'for f; do head -n1 "$f"; done' sh {} + \
  | jq -rR --arg d "<folder, as pwd -P prints it>" --arg t "<launch time>" 'fromjson?
      | select(.payload.cwd == $d and .payload.timestamp >= $t and (.payload.source | type) != "object") | .payload.id'
```

One id: record `codex:<id>`. None: a startup prompt is still up, or the first turn has not started; look again
after it. More than one, as when the user started Codex in the same folder since: leave the id pending in the
record and check the running session, as for a session the user started. Run
`lsof -p <pid> | grep -o 'rollout-.*\.jsonl'` with `<pid>` from the multiplexer. For Rex, see its adapter
§ Start a task session. For Herdr, use `foreground.pid` from `hc get <address> --json`.

If it lists one distinct rollout, record `codex:<id>` using the UUID at the end of its name. If it lists several,
the PID alone cannot identify the main session. In that case, for a Herdr terminal you own, read the screen
(Herdr adapter § Read a session). Enter `/status` as a slash command only when you can confirm the main Codex view
is at an idle prompt with empty input and no dialog (Herdr companion skill § Agent launch: permissions and plan).
Record `codex:<id>` from the `Session` UUID in the resulting panel. If you cannot establish the id, leave it
pending and check later.

## Resume from a session id

```sh
codex resume --no-daemon --dangerously-bypass-approvals-and-sandbox -m <model> -c model_reasoning_effort=<level> \
  <session-id> "<what is wanted now>"
```

Give the mode, model and effort the task's Timeline recorded at launch, or the session falls back to the user's
defaults; the bypass flag above is the default mode. Start it in the folder the session first ran in, since it works in
the folder it is started in (not verified), recreated first when it went with the workspace (Claude Code adapter §
Resume from a session id says how). When two sessions ran in one folder, pick the id from the task record and never
`--last`.

Codex reports no resume command to its terminal (OSC 7577), so Herdr's recovery of a lost kept terminal brings back
a shell, not the session (Herdr adapter § After a reboot): resume it as above *(read, not run)*.

## End a session

Before the multiplexer adapter's § Close a session, end Codex itself: `hc keys <address> ctrl+c`, then check that
the program exited (`hc get <address> --json` shows `"state":"finished"`). At an idle prompt one press quits; in a
turn the first press interrupts it, so press again once it is idle. Use `hc kill` only when it is still alive
after that. Typing `/quit` with `hc send` does nothing, because the text arrives inside an `<hc from=…>` tag as a
message to the model. The reason: Codex shuts its stdio MCP servers down only on an orderly exit, and `hc kill`
sends a hangup, which skips that, so a server that does not exit when its input closes is left running with
parent 1.

## Transcripts

`~/.codex/sessions/<year>/<month>/<day>/rollout-<start time>-<session-id>.jsonl`. Nothing deletes them on a
schedule: no retention setting is documented, and sessions months old stay. Copy what a task needs later into
its record all the same: the user can delete sessions, and a file can be renamed *(read, not run)*.

**Folders worked in**, for `set-up`: the first line of each session file is its `session_meta`, with the folder
in `payload.cwd`; the lines after it hold the conversation and stay unread. A session a subagent started has
an object with a `subagent` key in `payload.source` and is left out (its `thread_source` is `subagent` or
`guardian_review`). Sessions per folder over the last 30 days:

```
[ -d ~/.codex/sessions ] && find ~/.codex/sessions -name '*.jsonl' -mtime -30 -exec sh -c 'for f; do head -n1 "$f"; done' sh {} + \
  | jq -rR 'fromjson? | select((.payload.source|type) != "object" or .payload.source.subagent == null)
      | .payload.cwd // empty' | sort | uniq -c | sort -rn
```

## How a worker reports back

It runs the send its brief gives, in its shell (multiplexer adapter § How you learn a session finished). Under bypass
mode it runs unasked. Under a sandboxed mode it reaches outside the workspace and is expected to stop for approval (not
verified).

## Remaining usage

```sh
{ printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"clientInfo":{"name":"usage","version":"0"}}}' \
    '{"jsonrpc":"2.0","method":"initialized"}' '{"jsonrpc":"2.0","id":2,"method":"account/rateLimits/read"}'
  sleep 5; } | codex app-server 2>/dev/null | jq -c 'select(.id==2).result.rateLimits'
```

It prints one JSON line in about five seconds. On an account billed by use, `individualLimit` holds the spending
cap, the amount used, `remainingPercent` and `resetsAt` (Unix seconds). `primary` and `secondary` are for an
account with usage windows, and can be empty, as on an account billed by use. `codex app-server` is marked experimental:
when the line comes back empty, ask the user for the figure.

## Gotchas

Codex reports status only from inside a turn, so some of its screens never show in a listing. Read the screen
once after every launch, and whenever a Codex session is `done` or `idle` without a report.

- **Question picker.** `request_user_input_async` returns `{"accepted":true}` at once, a receipt and not an
  answer. Collapsed, its picker shows `? 1 question` and `⇧← to answer` above the main prompt; the countdown
  beside it (`· 16s`) runs out without removing the question. Codex CLI 0.173.0 drops every unanswered question
  when the turn ends, completed or interrupted, and when a message is submitted at the main prompt, a
  multiplexer's report included. It leaves a static copy in the transcript and moves only a typed, unsent
  answer into the input (`tui/src/bottom_pane/async_questions/state.rs`,
  `tui/src/chatwidget/input_submission.rs`). An answer given in the picker arrives as
  `<send_user_message_question_reply>` with the question and the choice.
  The picker lasts only as long as the turn it opens in, so give the user that time to use it. Here the order
  in `persona.md` § How you speak to the user ("Ask in a dialog when the answers can be named") turns around:
  write the ask into the record, open the picker, then do the work that does not depend on the answer in the
  same turn. Give that work's progress and any other result as commentary: a final answer sent only to deliver
  another result closes the picker before the user could use it. A wait for the answer is yours to choose and
  to bound, and `clock.sleep` ends early on new input.
  End the turn with a question open once that work is done, or sooner only when the user asks you to stop.
  Then the final answer carries each open question in words, with its options, so the user can answer there.
  So does your reply when a message closed the picker. Open the picker once per decision; once it has closed,
  keep the question in words, since a new picker for the same decision reads as a second question. The synchronous
  `request_user_input` resolves itself with no answer after a countdown in Default mode *(read, not run)*, so
  it holds a decision no better.
  Under Herdr, an expanded question can show `status: working`. For delivery and how choices can be
  affected, see [Herdr § Message a session](../multiplexers/herdr.md#message-a-session).
- **Side chat on Codex CLI 0.173.0 under Herdr.** The pane can show `Side chat` and receive a send meant for
  `Main [default]`. In a task-owned worker, when input is empty with no dialog or user engagement,
  `hc keys <address> ctrl+/` can return to Main. Read the screen again to confirm Main and a clear prompt.
  For a held or unclear input, preserve it and use the pending brief or report file.
- **Trust this folder?** opens at start in a folder inside a git repository Codex has not trusted, in bypass mode too,
  and reports no status; the brief runs once it is answered. A plain folder outside git shows none, so a launch there
  runs at once. `1. Trust and continue` is selected first; the selected line is marked `›`, and the answer is kept in
  `~/.codex/config.toml`. A worktree goes by its main repository. The root `AGENTS.md` § Authority says when it is
  yours; the multiplexer adapter § Waiting on the user, how to answer it.
- **Told to wait for messages,** a Codex can stay in its turn: its status reads `working` and its screen shows an
  unbroken `Working` timer for minutes, with no command running, while messages still come in. Under the same
  brief wording a Codex can also end its turn, so the wording alone does not cause it. A wait for its turn to
  end then does not end; take its report.
- **As Laima's own session, it follows its own instructions before hers.** Codex's built-in instructions are developer
  messages; the root `AGENTS.md` reaches it as a user message and `persona.md` as a file it reads, so on a conflict
  Codex's own text wins. That text asks for a plain professional tone, no unsolicited recommendation, no contrasts and
  a final answer complete in itself, and pushes it to carry a task through without stopping. Started without project
  config, its replies come as dense lists with a link on each item and no recommendation, and it finishes a task and
  closes its worker as soon as the report arrives, before the user has seen the result. It also launches a worker and
  then runs its own reads and tests of the same question, waiting in its turn until the report comes. Where the user
  keeps Codex memories, it searches that store before the vault and quotes it in its replies. The repository ships
  [`.codex/config.toml`](../../.codex/config.toml) with `personality = "none"` and a short `developer_instructions`
  bootstrap pointing to `AGENTS.md`, `persona.md` and the vault. Once the clone is trusted, plain `codex` (in a
  terminal, Orca Chat or an Orca automation; add `--no-daemon` under Herdr) loads it automatically with no extra flags.
  Inspect the input without a turn with `codex debug prompt-input x`: it omits the `# Personality` heading and places
  the Laima bootstrap in the developer prompt. Vault-first lookup with memories on remains unverified. Codex can still
  use bold-led lists or ask a decision in prose; use the native picker when available and prose when it is unavailable.
- **Own session's window.** A profile applies only when the session starts with `-p <name>`: Codex CLI 0.173.0
  has no setting that selects one by default and refuses the old `profile = "<name>"` key
  (`core/src/config/mod.rs`) *(read, not run)*. A plain `codex` in a shell therefore runs on the base config and
  the model's default window, even when its model is the one the profile sets. A command in the session finds its
  own transcript by `CODEX_THREAD_ID`, and each turn's `task_started` event there holds the usable window it got:
  `find ~/.codex/sessions -name "rollout-*-$CODEX_THREAD_ID.jsonl" -exec jq -r 'select(.payload.type == "task_started") | .payload.model_context_window' {} + | tail -n1`.
  When `local/Laima/setup.md` names a launch or window for your model, compare the two at your first turn and
  follow setup.md on a mismatch.
- **A text typed and submitted at once can stay in the input.** Under Rex, `rex send` with `send-key enter` right after
  it leaves a text over about 80 characters in a Codex lead's input, unsent, at its prompt and in a turn; a short one
  goes in. Each line of the text shows as typed, or, from about 1,000 characters, as `[Pasted Content <n> chars]` with
  that line's length; typed text taller than the input box shows its last lines under a `↑`. One more Enter, five
  seconds or more later, sends it, once and with no added line break; a one-second pause before the first Enter can send
  it too. Rex's report block carries that Enter (Rex adapter § How you learn a session finished). To a working Codex
  worker, a send can stay above `tab to queue message`, and one more Enter sends it.
- **Hooks need review** opens at start after the user's hooks file changed and reports no status. It is theirs.
- **Implement this plan?** and a question asked in plain prose both show as `done` *(read, not run)*.
  Plan mode is not used.
