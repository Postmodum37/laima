# Orca gotchas

Facts about Orca that both Laima's task steps and a session working with Orca on its own have to know. Each has its
own heading, so that the Orca adapter can point to it where it applies. Orca's own guides (`orca skills get orca-cli`,
`orca skills get orchestration` and `orca agent-context --json`) hold the general use, and this file only what they
leave out or what behaves otherwise in practice. For working with Orca there is no companion skill in Laima, since it
bundles and installs its own skills (`orca skills list`); `laima/SKILL.md` is for the user's bots, to reach Laima.

## Every terminal belongs to a registered workspace

`orca terminal create --worktree path:<dir>` fails with `selector_not_found` for any folder that is not registered as
an Orca repository, worktree or folder workspace. Register a repository with `orca repo add --path <dir>` (or `--kind
folder` for a plain directory), enable `orca repo set --repo <selector> --external-worktree-visibility show` when
worktrees made outside Orca should appear as workspaces of their own, or create the terminal in an existing workspace
and `cd` into the target folder inside `--command`.

## `exec` in `--command` leaves no screen to read

When `--command` replaces the login shell with `exec <program>`, `orca terminal read --screen` falls back to
`source: "screen-unavailable"` once the program ends. The pane stays unwritable (`verdict: "exited"`) if it never got
input, and leaves `orca terminal list` if it did. Leave the shell alive (`cd <dir> && <program>`), and print the exit
status there when you need it (`; echo "exit $?"`): `orca terminal wait --for exit` reports `exitCode: null` for every
kind of ending on local macOS.

## Unsent text at a terminal prompt holds back mail and mixes with a typed prompt

Orca holds mail to a terminal agent while its prompt has text that somebody typed and has not sent (or while Claude
Code shows a menu or `!` shell mode, or Codex shows a side view *(read, not run)*), and delivers it once that clears.
Unsent-text holds ran with Claude Code *(Codex, OMP and Antigravity read, not run)*. `orca terminal read --screen
--json` shows the text in `draft` and omits it from `tail`. Your own `orca terminal send --text ... --enter` goes in
behind it as one prompt, so check `draft` and `--screen` first and leave the user's text alone. Lines starting with `❯`,
long Claude drafts, an editor opened from Claude or Codex (`Ctrl+G`, `/memory`), and drafts left before a clean Orca
restart also hold mail *(read, not run)*.

## Held orchestration mail flushes into the shell if the agent exits

While a terminal agent is blocked on a dialog, `orca orchestration send` queues the message and holds the wake note.
If the agent exits before the dialog is resolved (for example on `Ctrl+C`), the blocked state clears and Orca can
flush the queued wake line into the underlying login shell, where the shell tries to run it as a command. Close or
drain a terminal after ending its agent rather than leaving held mail on an idle shell. Orca 1.4.311 (#61898) stopped
the flush after a manually started agent's SIGTERM; whether `Ctrl+C` still flushes is unverified.

## Native chat tabs have no CLI close command

`orca agent launch --surface chat` opens a structured chat tab, which has no terminal handle and no `chat close` or
`agent close` CLI command, and accepts no arbitrary harness flags (such as `--add-dir`, `--resume` or per-launch
bypass overrides). Supervised chats close with `worker-release` (`adapters/multiplexers/orca.md` § Close a session).
Idle bot side chats close with `orca bot chats close <chat-id>... [--bot <name>]`, up to 100 at once and with their
history kept (Home Chat and active, item-linked or group chats stay open; of a Slack or chat-app chat only the tab
closes), and `orca bot chats open <chat-id>` reopens one *(read, not run)*.

## A subagent inside your harness acts as you

A subagent or teammate inside your own harness inherits `$ORCA_TERMINAL_HANDLE`, `$ORCA_PANE_KEY` and
`$ORCA_WORKTREE_ID` (or `$ORCA_AGENT_SESSION_ID` in a native chat): its `orca` commands act from your session and
mailbox *(read, not run)*.

## Managed agent status hooks

Opening Orca installs status hooks for detected harnesses (tracking 23 harnesses and managed SSH hosts, including
`~/.claude/settings.json`, `~/.codex/hooks.json`, `~/.gemini/settings.json` for Gemini CLI,
`~/.gemini/config/hooks.json` for Antigravity, `~/.copilot/hooks/orca.json`), and Orca's terminal shell integration
defines `codex` and `claude` shell functions that pass Orca's environment and hook plugin into those harnesses. Each
hook checks for `$ORCA_PANE_KEY` or `$ORCA_AGENT_PANE` and exits as a no-op outside Orca terminals. `orca agent hooks
status --json` lists those 23 harnesses; `orca agent hooks off` removes them and Orca's managed status plugin files for
Pi, OMP, Prime Agent, OpenCode and OpenCode 2 outside WSL (keeping user plugins; Pi/OMP terminals still preserve unsent
drafts via a private `--extension` reader), and `on` restores them *(plugin cleanup and drafts read, not run)*.

## Central MCP servers inject into native chats and reload their server

Enabling or importing an MCP server in Orca Settings injects its tools directly into Orca native chats (including
Antigravity chats without editing `~/.gemini/config/mcp_config.json`) and restarts the chat's harness server, which
stops in-chat subagents and background tasks while leaving separate Orca terminal tabs untouched. Importing a server
from Claude Code moves it out of `~/.claude.json` top-level `mcpServers`, so standalone `claude` terminal sessions no
longer load it unless configured separately. Orca bots keep `hostMcpServers: false` unless explicitly granted.
Verify the live set with `orca mcp list --json`; `enabledWorkspaceCount: 0` is normal for servers injected into
native chats rather than enabled per workspace.

## A worker's `ask` held for its coordinator

A worker's question waits as long as its coordinator's turn runs or a question card of its own is open — and also for
async cards or a Claude chat's recent background work (up to 30 minutes, unless the turn failed), or an Orca restart
*(read, not run)*. When the coordinator ends its turn without an answer, Orca tells the worker (waiting paired workers
included) its coordinator may be asking the user — and to end its turn if only the user can decide — when the last turn
succeeded and the mailbox stays live (Codex and Claude chats, local or paired), and otherwise (including Claude Code
and Codex terminals, whose hooks do not report turn success) mails "Decide it yourself and say what you chose when you
report" *(read, not run)*. Mail threaded to the question (`adapters/multiplexers/orca.md` § Message a session) prevents
that on local and paired workers *(paired read, not run)*, until a reply, a new coordinator or the question's own
timeout. A threaded `send` is never the answer, `reply` is.

A Lead can hold a child's question (addressed to `dispatch:<parent>`) only when the Lead sent a threaded hold and has
an open, untold upstream `ask` asked *after* the child's question *(read, not run)*. Without that newer open `ask`,
Orca still sends the unanswered notice (avoiding deadlock); a hold from anyone else does not count while the parent is
open. If the parent finishes or stops without replying after its upstream answer, Orca wakes the child once.

A worker told that its question went unanswered decides only what its brief leaves to it and sends a fresh `orchestration
ask --question '...' --json` for the rest, then ends its turn. `ask --resume <message_id>` instead blocks for up to 10
minutes and wakes nobody.

## Automatic workspace cleanup can remove clean worktrees

Orca can run host-wide automatic workspace cleanup rules (plus project-specific overrides); inspect active rules and
what would be removed without changing anything via `orca workspace cleanup rules` and `orca workspace cleanup
preview`. When the `unchanged` rule is enabled, clean worktrees with no local files are removed after its configured
threshold, so do not expect a clean, unused worktree to persist past that window.
