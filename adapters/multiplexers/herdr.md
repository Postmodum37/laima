# Herdr adapter

Version checked: herdr-app 0.1.20, hc 0.1.23

Release notes: `CHANGELOG.md` in each repository, https://github.com/herdrdev/herdr-app/blob/main/CHANGELOG.md and https://github.com/herdrdev/herdr-core/blob/main/CHANGELOG.md

Tool guide: `hc --skill` for the terminals, `herdr-app --skill` and `herdr-app commands` for the window

`hc` (herdr-core) runs the terminals and `herdr-app` shows them. Your stable terminal address is `$HC_TERMINAL_ID`.
See § Gotchas for shared Herdr pitfalls. Use `herdr/SKILL.md` for work outside Laima's task steps.

## Start a task session

Each task session is a peer in its own background tab. Its space comes from `local/Laima/setup.md` § Multiplexer; with
no rule there, use your own (`labels."herdr.space"` from `hc get "$HC_TERMINAL_ID" --json`). A repository rule uses the
repo's main checkout folder (for worktrees too; `set-up` step 2 gives the git command). Look up the space in `herdr-app
ls` on every launch (by `folder` for a repo rule, by name only if named — never by a recorded id:
[A space's life](herdr/gotchas.md#a-space-closes-with-its-last-tab-and-one-without-a-name-renames-itself)). If missing,
create it out of view with the space's folder, not the session's:

```sh
herdr-app do space.new --name <space-name> --folder <space-folder> --focus false
```

Record its printed `terminal` as the opening shell immediately (step 4 closes it).

```sh
hc run --bg --no-parent --name <name> --cwd <session-folder> \
  --label laima=1 --label laima.task=<task-id> --label herdr.space=<space-id> -- <harness argv>
```

`<session-folder>` is from `launch` step 4; `<harness argv>` from harness adapter § Launch with a brief (§ Resume from
a session id on resume). On `spawn_failed`, see
[Server PATH](herdr/gotchas.md#hc-run-finds-a-program-on-the-servers-path-not-yours); for preset collisions, see
[Preset name collisions](herdr/gotchas.md#a-preset-named-like-a-program-starts-in-its-place). `<name>` (`launch`
step 4) is unique among live sessions, 1–32 chars from `a-z 0-9 - _`, with no project prefix (spaces group sessions).

1. Record the returned JSON `address` in the task record.
2. Check `foreground.cwd` and `foreground.argv` via `hc get <address> --json` once running and match project-required
   flags. Find the tab by exact address in the chosen space (retry for a few seconds if empty; check space ID if it
   stays empty):

   ```sh
   herdr-app ls | jq -r --arg space "<space-id>" --arg address "<address>" '
     .spaces[] | select(.id == $space) | .tabs[]
     | select(any(.terminals[]?; .terminal == $address)) | .id'
   ```
3. Rename that tab: `herdr-app do tab.rename --id <tab-id> --name <name>`.
4. If you created the space, close its opening shell (`hc kill <terminal>`, then `hc rm <terminal>`) only after step 2
   finds the task tab
   ([gotcha](herdr/gotchas.md#a-space-closes-with-its-last-tab-and-one-without-a-name-renames-itself)). If launch
   failed, close that shell only if its screen shows a bare prompt with nothing typed; else leave it and tell the user
   (untagged shells look like the user's — keep its address in the record if it will not close).

A helper program to watch beside a session (`pane.split`), a pane for a worker's hidden helper (`terminal.keep`), or
tagging a user-started session (`laima.adopted=1`) is in
[`herdr/reference.md`](herdr/reference.md#helper-panes-watching-worker-helpers-and-adoption).

## See all sessions

```sh
hc ls --all --json --label laima=1                # all you tagged, finished included; labels match exactly
hc ls --all --json --label laima.task=<task-id>   # one task's sessions
```

Use plain `hc ls` to see all live sessions, including untagged ones.

| Listing shows | Means |
|-|-|
| `status: working` / `blocked` | A turn is running / a person is needed |
| `status: done` / `idle` | The turn ended / the session waits for input. Check the outcome separately. |
| `status: error` | Read `status.msg` in `hc get <address> --json` |
| Live without `status` | Read the screen for startup, an unreported prompt or a shell |
| `state: finished` | The program ended (`exit_code`, `reason`). The record is readable until `hc rm`. |
| No record | Unknown, including removal or loss at reboot |

The table reads `hc ls` fields. A check on `hc get --json` reads `.status.state`
([status shapes](herdr/gotchas.md#status-is-a-string-in-hc-ls-and-an-object-in-hc-get)).

## Waiting on the user

For `status: blocked`, check `status.kind` (`permission`, `question`, `auth`) and `status.msg` in
`hc get <address> --json`, then read the dialog. Use root `AGENTS.md` § Authority to decide who answers.

To answer a dialog in your authority, read the selection, move with `hc keys <address> up` or `down`, read again,
then send `hc keys <address> enter` when the intended choice is selected. For a free-text `Type something.` answer,
read [`herdr/reference.md`](herdr/reference.md#free-text-dialog-answers); for Claude Code's multi-question flow, see
its adapter § Gotchas. While blocked, `hc send` exits 9 without typing. Both `hc keys` and `hc send --force` can
answer the dialog, so use them only within your authority.

## How you learn a session finished

For a live local Codex recipient use [Codex's queue](../harnesses/codex.md#how-a-worker-reports-back) as the send
instead; keep Herdr's per-terminal launch mode.
For other recipients copy this block with the recipient's literal address (your own is `$HC_TERMINAL_ID`).
A variable in the worker's command expands to the worker's address.

```
Use this terminal send only if nobody can be typing there concurrently; a screen check alone cannot establish
that. If the target is shared or uncertain, record the wake as unavailable without typing.
Before each send, run hc read <Laima's address> --lines 0. Send at the intended agent's empty main
prompt, including during a turn. An expanded Codex picker can still show "working". If the user is
engaged there, a draft, picker, dialog or Side chat is visible, or the prompt is unclear, send nothing and
leave the input and focus as they are. Wait 30 seconds as a command of its own (`sleep 30` or your
harness's timer), then read again, up to 30 times. These reads and the rechecks after exit 9 share one count
of 30. If the prompt is still not clear after the last read, record undelivered and why in the report file.
The send:
    m=$(cat '<message file>') && [ -n "$m" ] && hc send <Laima's address> "$m"
A missing or empty message file stops the command before it sends. Write the file first.
Exit 0 describes submission. Run hc read <Laima's address> --lines 0 again to look for a reply or
action on the tagged report in the main conversation. If a submission is uncertain, record it as such
in the report file; retry only a confirmed non-send, not a delayed or unobserved reply.
Exit 5 means Laima is starting and nothing was typed. Try again after a few seconds.
Exit 9 means a blocked dialog refused the send and nothing was typed. Wait 30 seconds as a command of its
own (`sleep 30` or your harness's timer), then recheck, up to 30 times. Send when the prompt is clear.
If she stays blocked or you cannot confirm a clear prompt, record undelivered in the report and stop.
```

The text inside `<hc from="t23 <name>">…</hc>` is the worker's report; if user text preceded it, see the
[draft gotcha](herdr/gotchas.md#a-draft-left-in-the-input-goes-in-front-of-a-message). Peers emit no automatic child
note; end your turn to receive reports. On a missing report (including after a dialog closes or draft submits), check
sessions and use `launch` step 7; treat tagged text inside a question reply as the report and look separately for a
genuine user answer. For non-reporting sessions, see
[Waiting for a turn to end](herdr/gotchas.md#waiting-for-a-turn-to-end) and run
`adapters/multiplexers/herdr/scripts/turn-wait <address>` in the background.

## What you are not told

Check tagged sessions for blocked, errored, exited, crashed, silently stopped, hung `working` or statusless peers.
Untagged terminals are the user's.

## Read a session

`hc read <address> --lines 0` reads the screen; `--lines 20` for a background check, `--lines 200` for history. Skip
`terminal.show` for background checks
([`terminal.show` gotcha](herdr/gotchas.md#terminalshow-can-switch-the-users-active-view)). Working, blocked and error
states return only the screen marked incomplete.

## Message a session

Use the same recipient-specific route as for a report, including for assigned peers. For a terminal send:

Read the target prompt first (§ Read a session) to verify harness and a clear main input (clear prompts accept
messages mid-turn). If the user is engaged or a draft/dialog is present, leave keys, text, selection and focus alone
and use the report file or keep the brief pending; see
[pickers](herdr/gotchas.md#a-picker-that-is-not-a-dialog-takes-a-sends-enter),
[drafts](herdr/gotchas.md#a-draft-left-in-the-input-goes-in-front-of-a-message) and
[Codex Side chat](../harnesses/codex.md#gotchas).

Use `hc send <address> '<text>'` (long content as a file path). Exit 0, `started` and turn count prove submission
only: for briefs, reports or redirects, verify the exact message in the target conversation (screen/transcript) or
acknowledgement, and record receipt (missing report: `launch` step 7). After an ambiguous result, read the target
before retrying, and retry only if confirmed missed on a clear prompt; otherwise keep the brief pending or use the
report file.

## Close a session

Close only when task record and labels prove you launched it; leave unrecorded labelled sessions and tell the user;
close `laima.adopted` only on request. Run any harness adapter § End a session first, then `hc kill <address>` to end
a program still live or close its tab, read needed output, run `hc rm <address>` on the finished record, and confirm
absence in `hc ls --all`. Leave the shared core and window running; use `herdr-app` via `ls`, `status` and `do`.

## What the user is notified of without you

Herdr alerts on block, error or off-screen turn end (your own question or turn end is the alert; see
[sound and toast timing](herdr/reference.md#window-attention-and-navigation-herdr-app)). Exits, crashes and statusless
prompts are silent *(read, not run)*: check listing/screen and tell the user when input is needed.

## After a reboot

A closed window leaves the core running; after reboot or core loss, kept terminals return as their program when it
reported OSC 7577 and as shells otherwise — Claude Code and Codex report none *(read, not run)*. Follow
[`herdr/reference.md`](herdr/reference.md#after-a-reboot) to recover open tasks.

## Gotchas

Before starting, messaging or waiting on a session, check the matching heading in `herdr/gotchas.md`.
