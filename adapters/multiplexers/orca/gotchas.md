# Orca gotchas

Facts about Orca that both Laima's task steps and a session working with Orca on its own have to know. Each has its
own heading, so that the Orca adapter can point to it where it applies. Orca's own guides (`orca skills get orca-cli`,
`orca skills get orchestration` and `orca agent-context --json`) hold the general use, and this file only what they
leave out or what behaves otherwise in practice. Orca has no companion skill in Laima, since it bundles and installs
its own skills (`orca skills list`).

## Every terminal belongs to a registered workspace

`orca terminal create --worktree path:<dir>` fails with `selector_not_found` for any folder that is not registered as
an Orca repository, worktree or folder workspace. Register a repository with `orca repo add --path <dir>` (or `--kind
folder` for a plain directory), enable `orca repo set --repo <selector> --external-worktree-visibility show` when
worktrees made outside Orca should appear as workspaces of their own, or create the terminal in an existing workspace
and `cd` into the target folder inside `--command`.

## `paneTitle` can be lost at creation or cleared by an agent turn

`orca terminal set-pane-title` returns `ok: true` even when called before the desktop renderer has finished mounting
the new pane, and the title does not stick: `orca terminal show` then omits `paneTitle`. In addition, on Codex
(0.172.0), a `paneTitle` that stuck while idle is cleared back to `null` as soon as a turn finishes. Use the tab title
(`orca terminal create --title` or `orca terminal rename`, read via `visualLayouts`) for durable labels rather than
`paneTitle`. `terminal set-pane-title` also requires the desktop app to be running; headless pane title changes are
unsupported *(read, not run)*.

## `exec` in `--command` loses the live shell and exit codes

When `--command` replaces the login shell with `exec <program>`, exiting without having received input leaves a
retained pane unwritable (`verdict: "exited"` in `orca terminal list`), while a pane that was typed or sent into
leaves `orca terminal list` on exit. In both cases `orca terminal read --screen` falls back to
`source: "screen-unavailable"` (stream tail instead of a rendered screen), and `orca terminal wait --for exit`
reports `exitCode: null` with `exitCause.reason: "host_status_unavailable"` on local macOS (observed for `exit 0`,
`exit 3`, `SIGTERM`, and `exec cat` driven with `terminal send`). Signaled and closed waits also report
`exitCode: null` *(read, not run)*. Leave the login shell alive (`cd <dir> && <program>`) so an exited program drops
back to a live shell prompt where `--screen` stays rendered and exit status remains inspectable.

## An orchestration wake submits a draft at a terminal prompt

When `orca orchestration send` wakes a terminal agent, Orca pastes a wake line (`You have 1 orchestration message. Run
orca orchestration check --terminal <handle>.`) into the PTY and presses Enter. Any unsent text sitting at the agent's
prompt is submitted in front of that wake line as one turn, and `orca terminal read --screen --json` still reports
`draft: null` for TUI prompt text (the `draft` field tracks Orca's own UI composer only). Orca checks OMP's and Pi's
terminal composers and holds user-typed drafts in readable input boxes without a timeout *(read, not run)*, while a
harness whose composer Orca cannot read still carries this risk. Read the target's rendered screen first and send only
when its prompt is empty; if user text still lands ahead of a wake line, return that text to the user.

## Held orchestration mail flushes into the shell if the agent exits

While a terminal agent is blocked on a dialog, `orca orchestration send` queues the message and holds the wake note.
If the agent exits before the dialog is resolved (for example on `Ctrl+C`), the blocked state clears and Orca can
flush the queued wake line into the underlying login shell, where the shell tries to run it as a command. Close or
drain a terminal after ending its agent rather than leaving held mail on an idle shell. Orca 1.4.311 (#61898) stopped
the flush after a manually started agent's SIGTERM; whether `Ctrl+C` still flushes is unverified.

## `terminal close --tab` tears down the PTY asynchronously

`orca terminal close --terminal <handle> --tab` closes the tab in the UI and returns `ptyKilled: false`; the
underlying PTY exits asynchronously and can still appear in `orca terminal list --json` with `orphaned: true` for a
second or two before disappearing. Closing a single pane without `--tab` (`orca terminal close --terminal <handle>`)
kills the PTY synchronously (`ptyKilled: true`) and removes a single-pane tab immediately with no orphan window.

## Native chat tabs have no CLI close command

`orca agent launch --surface chat` opens a structured chat tab, which has no terminal handle and no `chat close` or
`agent close` CLI command, and accepts no arbitrary harness flags (such as `--add-dir`, `--resume` or per-launch
bypass overrides). Supervised chats started through `orca orchestration worker-start` do close via `orca orchestration
worker-release --environment local --dispatch <dispatchId>`, with two custody rules: sending a follow-up to
`dispatch:<old>` (live, settled, or even already closed, which reopens it as `reopened`/`started_fresh` in your Run)
creates a new `dispatchId` that takes ownership (releasing the old id returns `ownership_transferred`), and
`worker-release` on an externally created `--terminal` leaves that terminal open (`retained`, `reason:
"user_requested"`). Idle non-Home bot side chats are the other exception: `orca bot chats close <chat-id>... [--bot
<name>]` closes up to 100 with history kept (leaving Home Chat and active, item-linked or group chats open, and closing
only the tab of Slack/chat-app chats as `tab-closed`), and `orca bot chats open <chat-id>` reopens one *(read, not
run)*. Use `orca terminal create` whenever you need custom harness arguments, an unregistered folder or direct tab/pane
close.

## A subagent inside your harness acts as you

A subagent or teammate inside your own harness inherits `$ORCA_TERMINAL_HANDLE`, `$ORCA_PANE_KEY` and
`$ORCA_WORKTREE_ID` (or `$ORCA_AGENT_SESSION_ID` in a native chat): its `orca` commands act from your session and
mailbox *(read, not run)*.

## Managed agent status hooks

Opening Orca installs status hooks for detected harnesses (tracking 23 harnesses and managed SSH hosts, including
`~/.claude/settings.json`, `~/.codex/hooks.json`, `~/.gemini/settings.json` for Gemini CLI,
`~/.gemini/config/hooks.json` for Antigravity, `~/.copilot/hooks/orca.json`), and Orca's terminal shell integration
defines `codex` and `claude` shell functions that pass Orca's environment and hook plugin into those harnesses. Each
hook checks for `$ORCA_PANE_KEY` or `$ORCA_AGENT_PANE` and exits as a no-op outside Orca terminals. Inspect hooks
with `orca agent hooks status --json` and remove them with `orca agent hooks off` *(removal read, not run)*.

## Bot automations with `--runs-in new` do not post into Home Chat

A scheduled bot automation configured with `--runs-in new` and `--results-to chat` starts a separate conversation per
run under Orca's Automations view and does not copy the output into the bot's Home Chat, leaving the Bots sidebar
showing the older Home Chat preview. Switch the automation to `--runs-in chat --agent bot` when scheduled output
should land directly in Home Chat (`--runs-in chat` inherits that chat's agent and model, so any per-automation
`--agent`/`--model`/`--effort` override must be cleared with `--agent bot`).

## Central MCP servers inject into native chats and reload their server

Enabling or importing an MCP server in Orca Settings injects its tools directly into Orca native chats (including
Antigravity chats without editing `~/.gemini/config/mcp_config.json`) and restarts the chat's harness server, which
stops in-chat subagents and background tasks while leaving separate Orca terminal tabs untouched. Importing a server
from Claude Code moves it out of `~/.claude.json` top-level `mcpServers`, so standalone `claude` terminal sessions no
longer load it unless configured separately. Orca bots keep `hostMcpServers: false` unless explicitly granted.
Verify the live set with `orca mcp list --json`; `enabledWorkspaceCount: 0` is normal for servers injected into
native chats rather than enabled per workspace.

## A supervised chat worker's terminal handle is not a terminal

Inside a supervised worker running as a chat, `$ORCA_TERMINAL_HANDLE` is `structworker_<uuid>`. It is a valid `--from`
sender for `orca orchestration` commands, but `orca terminal read`, `send` and `close` have no PTY behind it. Read
such a worker with `orca orchestration worker-read --dispatch <id>` and close it with `worker-release`.

## A worker's `ask` held for its coordinator

Orca holds a worker's `ask` while its coordinator waits on an open user prompt *(read, not run)*; when the coordinator
asks in plain text and ends its turn instead, the `ask` stays `held` only if the coordinator sent that dispatch mail
threaded to the question (`adapters/multiplexers/orca.md` § Message a session), else Orca mails the worker "Decide it
yourself and say what you chose when you report" (the same for a withdrawn question or a Run with no coordinator). A
threaded hold ends on a reply, a coordinator change or the ask's own timeout; an open-prompt hold also ends if the
coordinator finishes without answering or its terminal exits *(read, not run)*. Threaded hold mail from the current
coordinator no longer triggers a "stopped without reporting" escalation when the worker waits again *(read, not run)*.
Answer with `reply`: a threaded `send` counts as a hold, so Orca stays silent if the worker then stops without
reporting *(read, not run)*. A worker told its question went unanswered decides only what its brief leaves to it and
sends a fresh non-blocking `orchestration ask --question '...' --json` for the rest, then ends its turn: silence
grants no permission. Never use `orchestration ask --resume <message_id>` to re-ask — `--resume` forces synchronous
`--wait` and blocks up to 10 minutes without re-waking the coordinator (it only resumes a timed-out `--wait` wait).

## Automatic workspace cleanup can remove clean worktrees

Orca can run host-wide automatic workspace cleanup rules (plus project-specific overrides); inspect active rules and
what would be removed without changing anything via `orca workspace cleanup rules` and `orca workspace cleanup
preview`. When the `unchanged` rule is enabled, clean worktrees with no local files are removed after its configured
threshold, so do not expect a clean, unused worktree to persist past that window.
