# cmux adapter

Version checked: cmux 0.65.2

Release notes: https://github.com/manaflow-ai/cmux/releases

Tool guide: `cmux --skill`, `cmux help <topic>` and `cmux <command> --help`

cmux is a macOS terminal app driven via `cmux`. A session runs in one terminal surface of a workspace (sidebar entry).
Shared pitfalls live in [`cmux/gotchas.md`](cmux/gotchas.md); companion non-Laima skill is `cmux/SKILL.md`.
`*(read, not run)*` marks facts from cmux docs at `v0.65.2` only. Run inside a cmux terminal (default cmux answers no
other process); your address is `$CMUX_SURFACE_ID` (UUID for this app run).

## Start a task session

Create a workspace for the task's first worker. For a later worker or resume, look up the recorded workspace UUID in
the live tree and verify its task description: if present and Laima-created, add a new surface (never reuse an occupied
surface); else create a new workspace.

```sh
cmux workspace create --name <name> --description "laima task=<task-id>" --cwd <folder> \
  --command '<harness argv>'
# Additional worker in an existing task workspace:
cmux new-split right --workspace <ws-ref> --surface <surface-ref> --command 'cd <quoted-folder> && <harness argv>'
```

- Pass `<harness argv>` inside single quotes with the brief as a file path (`cmux/gotchas.md` § A `--command` over
  1,023 bytes is cut and left unrun).
- **agy without cmux hooks** (per `local/Laima/setup.md` § Multiplexer): prefix every agy launch and command (usage
  reads included) with `CMUX_ANTIGRAVITY_HOOKS_DISABLED=1`; follow agy by screen and § Message a session.
- **Codex hook-trust review:** ask first where user/project relies on it (`cmux/gotchas.md` § cmux's `codex` wrapper
  skips Codex's hook-trust review).
- `<name>`: `<task-slug>-<slug>` (`launch` step 4) of the workspace's first worker, unique; serves as stable workspace
  title and message name. A later worker in the workspace is told apart by its recorded surface UUID. Tag via
  `--description` (cmux has no labels; `--env` is not listed).
- Record workspace UUID and each worker's own surface UUID from command output and live tree (if ambiguous, do not pick
  the first).
- Adopt user session: `cmux workspace-action --workspace <ref> --action set-description --description "laima
  task=<task-id> adopted"`.

## See all sessions

```sh
cmux tree --all --json --id-format both | jq -r '.windows[].workspaces[]
  | select((.description // "") | startswith("laima task=")) | [.ref, .id, .title, .description] | @tsv'
# One task: select((.description // "") | test("^laima task=<task-id>( |$)"))
cmux tree --workspace <ref> --json --id-format both | jq -r '.windows[].workspaces[] | .. | objects
  | select((.ref? // "") | startswith("surface:")) | select(.type == "terminal") | [.ref, .id] | @tsv'
cmux rpc surface.input_state '{"surface_id":"<surface-uuid>"}'
```

The coordinating workspace is titled `laima primary`. When checking session ownership, look for that title first (same
`tree --all`, `select(.title == "laima primary")`). If no live workspace has it and the vault is yours, take it with
`cmux workspace rename "$CMUX_WORKSPACE_ID" --title "laima primary"`; on handover, rename the old one *(read, not run)*.

Always pass `--id-format both` (otherwise `id` fields are `null`) and read worker surfaces from under their workspace
(not top-level `caller`/`active`). Per surface, `input_state` shows:

| Shows | Means |
|-|-|
| `lifecycle: running` | Turn running |
| `lifecycle: needsInput`, `state: dialog` | Waiting on a person |
| `lifecycle: idle` | Turn ended or waiting at prompt (not task completion) |
| `state: draft` | Someone is typing at the prompt |
| `agent: false`, `state: dialog` | Startup prompt (e.g. trust prompt) before hooks load |
| `agent: false`, `lifecycle: unknown`, no `state: dialog` | Exited to shell or never started; read screen |
| Workspace absent from tree | Closed |

With hooks, agy's trust prompt shows `agent: true, state: unknown`, and while working `state` alternates between
`dialog` (`blocks_typing: true`) and `unknown` with `waiting_on_human: false` — rely on `waiting_on_human` and screen.
`cmux sessions --all --json` lists saved rows under `.sessions` (read `agent_lifecycle`; rows outlive workspaces).

## Waiting on the user

`input_state` shows `needsInput`, `waiting_on_human: true`, `state: dialog`; `cmux events` publishes
`agent.hook.AskUserQuestion` / `PermissionRequest` / `ExitPlanMode` *(read, not run)*. `send`/`paste`/`send-key`
refuse with exit 1; `agent message` queues (exit 0). cmux notifies the user and shows the dialog in Feed.

Apply `AGENTS.md` § Authority. Trust prompts are unguarded (`agent: false`, no notification) — read screen and answer
with plain `cmux send-key`. Agent dialogs require `--force` on `send-key`/`send` (use only within authority): read
selected line, move with `cmux send-key [--force] --surface <uuid> down`, verify on screen, then `enter`. Free-text:
select `Type something.`, send `cmux send --force --surface <uuid> "<text>"` (no newline), verify, then `enter`.

## How you learn a session finished

- **Local Codex recipient:** write `<report file>`, then use [its queue](../harnesses/codex.md#how-a-worker-reports-back)
  *(read, not run on cmux)*, else § Message a session's guarded submit (inbox alone never wakes Codex).
- **No verified hook wake (hookless agy, OMP):** flag before launch; brief worker to write `<report file>` and stop;
  collect on return (`launch` step 7).
- **Hook-woken recipient** (verify agy wake before relying on it): give this send with your `$CMUX_SURFACE_ID`:

```
Write '<report file>' first, then send the short report:
    cmux agent message <Laima's surface UUID> '[report <task-id> <slug>] done | blocked | question
<short summary>
Evidence: <checks>; Report: <report file>
Needs: <decision or "nothing">'
It answers `Queued message ... for <a workspace title>` and can add `No agent activity seen on that surface
yet`: neither proves that the visible agent received it. Keep the message short; leave '<report file>' and stop.
```

In Claude Code, reports arrive as hook output (`[cmux agent message] from <workspace title>`) framed by `Stop`,
`SessionStart:startup` or `UserPromptSubmit` hook notes — that is normal delivery, not a hook error, and is the
worker's report (not user input). End your turn so reports can wake you; never foreground-wait. At turn start, scan
sessions and read any `idle` unreported screen. For non-reporting waits, run `cmux/gotchas.md` § Waiting on one
session's turn end in the background. Missing hook mail recovery:
`cmux agent inbox --surface "$CMUX_SURFACE_ID" --state queued --json`.

## What you are not told

Everything except reports: dialogs (notified to user only), trust prompts, exits to shell (`SessionEnd` only, no
alert), unreported turn ends, and unreceived Codex messages. Untagged workspaces are the user's.

## Read a session

`cmux read-screen --surface <surface-uuid> --lines 60` (without `--lines`, visible screen only). Always pass
`--surface`; read Codex without `--lines` (`cmux/gotchas.md` § Read a Codex screen without `--lines`).

## Message a session

Target exact surface UUID (never title/ref, which can hit the wrong split). Never stack another route after an
uncertain send.
- **Hook-woken recipient:** `cmux agent message <surface-uuid> '<text>'` (or `-` from stdin; safe over drafts; long
  bodies as file paths per 3.5 KB arg gotcha).
- **Local Codex:** queue (§ How you learn a session finished); if unavailable before sending, `cmux paste --surface
  <uuid> --submit '<text>'` at verified main prompt (respect draft/dialog refusal; no `--force`).
- **Hookless agy:** task-owned terminals only; run `read-screen` immediately before pasting, confirm idle empty main
  prompt with no draft/dialog/picker, paste once with `--submit`, stop on refusal/doubt (never `--force`).
- `cmux agent inbox --surface <target> --json` shows `queued`/`delivered`/`read`/`failed` (check before close — closed
  surfaces return `not_found`; `delivered` does not prove read). Use `--reply-to` only when hooks wake the sender.

## Close a session

Close only recorded surfaces in a tagged workspace without `adopted` (leave unknown tagged workspaces and tell the
user; close `adopted` only on request). List all workspace surfaces first:

```sh
cmux tree --workspace <ref> --json --id-format both | jq -r '.windows[].workspaces[] | .. | objects
  | select((.ref? // "") | startswith("surface:")) | [.ref, .id, .type] | @tsv'
```

End the harness first by harness adapter § End a session, sending each key with `cmux send-key --surface <surface-uuid>
ctrl+d` *(read, not run)*. Read the screen, and close only once it shows the harness has exited (or is stuck):

- Only surface in workspace: `cmux workspace close <ref> --force`.
- Shared workspace (any other surface, browser or sibling): `cmux close-surface --surface <surface-uuid> --force`
  (fails on the last surface — use `workspace close`).

Never run `close-window`, `workspace-action close-others` or quit.

## What the user is notified of without you

cmux notifies on hook-enabled agent turn ends, questions and permission dialogs *(read, not run)* via macOS banner
and sidebar mark. Trust prompts, exits and hookless tools do not notify — use `cmux notify --surface <surface-uuid>
--title "<short>" --body "<what>"`. (`cmux list-notifications` can return empty even after alerts.)

## After a reboot

*(read, not run)* On reopen, cmux rebuilds workspaces and (when **Resume Agent Sessions on Reopen** is on) re-runs
resume commands; refs/UUIDs are new and descriptions may not persist. Once Primary is opened in a cmux terminal: check
open records, locate needed workspaces by title, record new surface UUIDs, restore descriptions and send your new UUID;
for missing workspaces or bare shells, close leftovers and resume via `.agents/skills/launch/reference.md`
§ Resume or adopt in the original folder with recorded flags.

## Gotchas

Before starting, messaging, waiting on or closing a session, check [`cmux/gotchas.md`](cmux/gotchas.md) (especially:
missing target defaults to own surface; agy/Codex wrapper hook effects; `cmux agent claude|codex` launches cloud VMs;
`overloaded` vs `timeout` retries). A Claude Code started by cmux receives `--session-id` from the wrapper unless you
pass your own.
