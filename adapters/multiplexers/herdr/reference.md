# Herdr reference: orchestration API and window behaviour

For the advanced cases linked from [the skill](SKILL.md) and `adapters/multiplexers/herdr.md`. For the companion-skill
API sections below (`Watching many terminals` through `From cmux`, except `Task lifecycle checks`), source pins are
herdr-core v0.1.21 (`1b0393f`) and herdr-app v0.1.16 (`034f8b8`) unless stated otherwise (*Source* = read in that code,
*live* = reproduced there). The skill's `Verified:` line covers newer installed versions. `Task lifecycle checks`
and the trailing adapter sections follow `adapters/multiplexers/herdr.md`'s `Version checked:` line.

## Watching many terminals: `hc events`

- Use the stream for a multi-terminal consumer, in the background. See `hc events --help` for filters.
- The first JSON line is a snapshot `{channel, seq, terminals:[full records]}` (live). Later lines are
  `{method:"event", params:{seq, type, terminal, data}}`, with `heartbeat` (about every 15 s) and `missed` (source).
  Keep a map by address. Replace it from the snapshot on reconnect or from the terminals supplied with `missed`.
- Event types are `created`, `restarted`, `lost`, `finished`, `removed`, `keep`, `status`, `turn`, `title`, `size`,
  `foreground`, `labels` and `doc` (source). Working agents emit many `title` events. Drop them when tracking status.
- There is no message, output text or launch-delivery receipt in the stream. Collect results from reports.
- `hc ls --json` has compact records. Use `hc get` or the snapshot for fields such as pid, labels and foreground (live).

## Task lifecycle checks

At turn start and on a wake, match the compact listing to recorded addresses and collect published reports
(`launch` step 7). Use a wait only where the receiving harness wakes on background command completion
([Claude Code, agy and OMP](../../../.agents/skills/launch/reference.md#wake-on-a-published-message)). In Codex, use the
numbered queue, peer alerts and required session checks. Keep the assigned publish and wake route armed separately.

For one recorded agent that will not report (a test session) and is already working or just sent input, use the
[turn-aware wait](gotchas.md#waiting-for-a-turn-to-end) as a background command. It handles startup settling and
unrelated wakes from `hc wait`. A headless run ends by exiting, which `turn-wait` treats as an error: wait for its
exit with `hc wait` in the background ([Status](#status)). A target that will report gets its report wake
(`launch` step 7).

```sh
set -o pipefail
'<Laima folder>/adapters/multiplexers/herdr/scripts/turn-wait' "$address" |
  jq -c '{address, state, status: .status.state, turn, exit_code, reason}'
```

For several targets in one task, run [events-once](scripts/events-once) in the receiving harness's background tool.
Pass the task label, seconds until the next required check, and a JSON map of pending addresses to their last checked
`hc get` turn counts. The command completes on the first actionable check or the deadline and stops its subscription.

```sh
'<Laima folder>/adapters/multiplexers/herdr/scripts/events-once' "$task" 900 '{"t12": 4, "t13": 0}'
```

On completion, reconcile the recorded targets. Rearm only for work still running or starting, with fresh turn
counts. Leave reconciled stops, label changes and user waits settled until work resumes. After a deadline,
unreadable stream or disconnect, recheck coverage before depending on another wait.

Check a blocked target's dialog and escalate under `AGENTS.md` § Authority. For errors, start with
`hc get "$address" --json | jq -r '.status.msg // empty'`. On stop or exit, check the numbered files first. Read only
the affected screen for a missing report, unresolved dialog or unclear error. At required session checks, also read
the screen of a recorded live terminal with no status, including startup and a recovered shell. Verify receipt by the
assigned numbered publish and wake route, independently of lifecycle checks.

On a missed event, disconnect or unexpected address/label change, reconcile exact recorded addresses, their reports
and fresh lifecycle state before rearming. If a Lead exits, reconcile its launch log against the full listing and
the task's reports, including peer survivors with `parent: null`. Use parent and owner labels as leads for unrecorded
survivors, surface unknowns and preserve held sessions. For each recorded survivor, check status and route, and read
the screen only as above. Treat a missing address as unknown and follow `launch` step 7. A background stream counts
as active coverage for native helpers only if it surfaces exceptions to the named supervisor even when idle.

## Waiting and wakeups

For choosing when to wait, see [Gotchas](gotchas.md) § Waiting for a turn to end.

- `hc send --wait --json` puts pre-send `started`, `status` and `turn` at the top level and the wait result under
  `wait`. For a plain shell `started` is null and status is absent. A send to a working agent joins its current turn.
- `hc send --if idle` refuses a Claude Code session at `done` with exit 10 (`status_mismatch`).
- Work can take half a second to show after a dialog. `turn-wait` without text allows 3 s for it to show.
- Claude Code rests at `done`. Codex starts with its own turn (`turn: 1`) and settles at `idle`. After a message
  it settles at `done`, then input or a history read moves it to `idle` with the same turn count. A screen-only read
  leaves it at `done`.
- Sending to a working agent registers a wakeup regardless of the sender's state. Several wakeups coalesce. A
  `--children` wait can return child results and a sender in `from` together. Read both (source).
- An unreachable machine's children can drop out of the result (source). `hc get` or `hc read` of your own child
  marks its news seen. An events subscription leaves it unseen (source).

## Notes and delivery settings

hc types automatic notes into a parent when a child blocks, errors or exits with unseen news. The parent must
report status. There is no note for `done`, while the parent waits on the child, or once the parent has seen the news
(source). `--no-notify` suppresses the child's notes and keeps explicit send tags.

In `~/.config/herdr-core/config.toml`, `notes_quiet` defaults to 3 s of keyboard quiet before an automatic note.
`notes = false` suppresses automatic notes and strips `<hc>` tags from sends and preset messages, losing sender
provenance. See `hc --skill` for other delivery settings.

## Presets (templates)

- Use `hc --skill` for launch, readiness timing and `first_message.sent`. In frontmatter, `command` runs with
  `sh -c` and the filename supplies the name. `ready`, `submit`, `stop`, `paste_gap_ms` and `description` are honoured.
  `name`, `model`, `cwd`, `env` and `labels` are ignored. Pass model and env in `command`, cwd and labels on
  `hc run` (source, `templates.rs:60`).
- `ready: quiet` waits for output then silence and can type into a startup dialog without a status (source).
  `hc run --bg` with a preset returns after the first-message attempt. The preset message gets a `reach=` tag when
  both ends report status (source and live).
- After a failed first send, resolve the prompt and wait for readiness. Send the trimmed preset body, a blank line
  and the original task arguments joined by spaces. `hc get` only stores the failure reason (source and live).

## Status

A program reports its own status by writing OSC 7501 to its own terminal. The core has no status-setting RPC, and a
label sets none. Spec: https://www.superlogical.com/rex/docs/build/program-status; hc parses it with Ghostty's
`program_status.zig`. Read in source and run on an isolated core (hc 0.1.23), and for the app in source and
`herdr-app ls` (herdr-app 0.1.21), unless marked.

- A report is `ESC ] 7501 ; state=working:app=<app> ESC \`, or ended by BEL. Pairs are separated by `:` alone, and
  values need no escaping because they allow only `A-Za-z0-9_.,+/=-`. `state` is required: `app=x;state=working`
  reads as one pair with no state, so hc drops the whole report.
- `state` is `idle`, `working`, `done`, `blocked`, `error`, or `clear` to remove the record. An unknown state is
  ignored and the old status stays.
- `app` is 1–32 of `A-Za-z0-9_.+-` and becomes the `hc ls` `agent` and the app's `app`. `progress` is 0–100 and
  counts only with `working` or `blocked`, `kind` (`permission`, `question`, `auth`) only with `blocked`. `msg` and
  `title` are base64 of one line of UTF-8, padding optional, decoded in `hc get` `.status`.
- Each report replaces the record whole, so repeat `app` and `title` every time.
- hc drops the whole report, silently, for a decoded newline or other control character, an `app` over 32 bytes, a
  `msg` over 2048 decoded bytes, a `title` over 192, or a sequence over 4096. A bad `progress` or a bad character in
  `app` drops only that field.
- `id=a/b` adds a record shown under `records` in `hc get`. `hc ls` and the app read only the root record (no
  `id`), so a record with an `id` adds no Agents row (app: *read, not run*). `state=clear:id=a` removes `a` and the
  records beneath it.
- A program asking `ESC ] 7501 ; ? ESC \` gets the reply on its own stdin, framed the same way:
  `ESC ] 7501 ; ?:states=idle,working,done,blocked,error:kinds=permission,question,auth ESC \`. A program that asks
  reads it, or it lands in the program's input.
- Exit and `hc kill` clear every record, `done` and `error` included, which the spec keeps: a finished terminal
  shows `status: null` beside its `exit_code`. Under an interactive shell, see `hc --skill` § Status, recovery, and
  cleanup: a report from a `&` job or from the shell itself clears at once.
- Leaving `working` for another state, `clear` or exit adds one to `turn`. `hc wait` returns `reason: status` on a
  status change and `reason: exit` with `exit_code` when the program ends, with or without status. On a live program
  with no status it runs to its timeout.
- Once a program reports any status, `hc interrupt` presses Esc, an agent's stop key, instead of Ctrl+C. Interrupt a
  program that is not an agent with `hc keys <t> ctrl+c`, or end it with `hc kill`.
- A report written to a redirected stdout lands in that file or pipe and sets nothing. Write to `/dev/tty`. The
  sequence never shows in `hc read`.

## Lifetime and recovery

A child that outlives its parent retains its `parent` field. With a pane it gains a top-level row. Without a pane
it disappears from the window and stays reachable through hc (isolated live test). Closing a pane, tab or space
ends the terminals inside it; a child with `--outlive-parent` outside it survives. `herdr-app do terminal.kill`
also ends the terminal's hidden descendants that have no pane and no `herdr.space` label, outliving ones included
(live test, herdr-app 0.1.20). See § Window: attention and navigation (herdr-app) for alerts and `hc --skill`
for kept terminals and saved screens.

## Identity and environment

- A send from outside Herdr without `HC_*` variables arrives without an `<hc from=…>` tag. Have that sender
  identify itself in the text (live).
- For launch environment variables, prefix the program argv in `hc run` with `env K=V`. The API's
  `terminal.run` accepts `env` directly.
- `doc.get` and `doc.set` are API methods for versioned JSON documents.

## Window: attention and navigation (herdr-app)

- An agent with a pane and no parent sounds when it blocks or reports an error, even on screen. A turn ending
  sounds only off screen. Toasts for those events appear only off screen. A child gets no toast, even with a
  pane or after its parent ends. Silence for the child's sound is inferred and awaits a live check.
- Where the user sees a blocked agent depends on the Agents list's sort, its button beside the heading. A blocked
  helper without a pane is marked on its own row under its parent ("Needs you" grouped by space, "!" sorted by
  priority), and that row shows even when the user folded the parent's helpers (source). In both sorts the parent
  row keeps its own mark (live grouped, source). Sorted by priority, an unpinned parent moves to the "Needs you"
  section; a pinned one stays under "Pinned" (source). Grouped by space, the heading's "N need you" count and the tab
  pill reflect only agents with a pane (live and source), and a folded space group's mark ignores helpers (source).
  A blocked or done agent with a pane, a kept child included, marks its tab pill with a dot, hidden when a narrow
  window squeezes the active tab (source). Read and run on herdr-app 0.1.20.
- Looking at a `done` agent can make it `idle` in `herdr-app ls` while `hc get` still reports `done`.
- Keep whole-window screenshots local. They include every visible terminal. Change the user's scroll position,
  selection or clipboard only when asked.

## Window: mods

Use the installed app guide and adjacent declarations for APIs and settings. Read each collection
(`terminals()`, `agents()`) once per render. Renders follow data changes, so polling adds work. Guard process
and file side effects with `checking()` as the guide describes. Cloned layouts stop following upstream `main`.

## Worktrees

For a different base ref, create the checkout with git first, then open that folder with `herdr-app do space.new`
if the user wants it visible. New worktree branches from the current checkout's HEAD.

Remove worktree refuses the main checkout and a locked worktree, and forces a dirty one after a warning. It then
closes the worktree's space, waits up to 10 seconds for its terminals to stop, and runs git, so a late git refusal
leaves the space closed and the checkout in place. *Source*, herdr-app v0.1.18.

## From cmux

- `agent inbox` queues a message for reading. Here `hc send` pastes into the live input. Reply to the `reach=` address.
- `rpc terminal.replay` returns cursor and style data. Here `hc read` returns text.
- For `notify`, see [the skill](SKILL.md) § Reaching the user. The app exposes notification calls only to mods.

## Helper panes, watching worker helpers and adoption

### Split helper pane beside a session

A program that a step runs for the user to watch beside its session, such as a dev server, a demo's terminal UI or a
log, goes in a pane of that session's tab so the two are seen together:

```sh
herdr-app do pane.split '{"direction":"right","pane":"<session-pane-id>","argv":["/bin/sh","-c","cd <folder> && exec <program>"]}'
```

The session's pane id is listed beside its terminal in `herdr-app ls`. `pane.split` takes no folder, so the argv
changes into it, and a split in a tab out of view leaves the user's view where it is. It prints the new `pane` and
`terminal`. The terminal carries no tag of yours, so tag it with `hc label <terminal> laima=1 laima.task=<task-id>`,
name the pane with `herdr-app do pane.rename '{"pane":"<pane>","name":"<name>"}'`, record its address, and close it
with its session. A task session keeps a tab of its own: a pane narrows its screen, and closing a tab ends every
terminal in it.

### A headless run or watcher in Agents

A program that reports no status of its own, such as a headless `-p` run, a poller or a manual test loop, gets a tab
but no row in the Agents list, and `hc ls` gives it no `status`. The list holds terminals whose program reports one.
Start it through [report-working](scripts/report-working) as adapter § Start a task session shows: it reports
`working` with the `app` you name, then execs the program, which keeps its PID, argv, streams, signals and exit code.
Its header lists where it reports nothing and runs the program the same way.

- Status is the program's claim to be running, not evidence of a result. A hung program still shows `working` and
  exit clears it, so take the outcome from its output, report file or `exit_code`.
- Name the `app` for what runs, as herdr-app's program table does: `omp` shows as oh-my-pi with its icon.
- Wrap only a program that reports no status. One that reports its own replaces the wrapper's report with its first.
- Under `sh -c`, as for redirected output, start it with `exec`: under a shell that stays, the wrapper is not the
  terminal's program and reports nothing.
- To interrupt it, `hc keys <t> ctrl+c`; `hc interrupt` presses Esc once status is reported ([Status](#status)).
- A program writing its own reports follows [Status](#status): from the terminal's own program to `/dev/tty`, with
  the redirection's error silenced and ignored, since a run without a terminal fails to open it. `blocked`, `error`
  and a turn end (`working` to `idle` or `done`) alert as an agent's do
  ([Window attention](#window-attention-and-navigation-herdr-app)); exit, `hc kill` and `state=clear` do not *(read,
  not run; herdr-app 0.1.21)*.
- Labels, Laima's included, do not make a terminal an agent.

### Watching a worker's hidden helper

When the user asks to watch a helper that a worker runs without a pane (`hc ls --json` shows the worker as its
`parent`), focus the worker's pane with `herdr-app do pane.focus '{"pane":"<pane>"}'`, then give the helper a pane
beside it with `herdr-app do terminal.keep --terminal <helper> --place right`. Both move the user's view, which is
what they asked for. Close the helper yourself once the worker is done, because a terminal with a pane can be spared
when its parent ends *(read, not run)*.

### Adopting a user-started session

To adopt a session the user started, find it in plain `hc ls` and tag it with:

```sh
hc label <address> laima=1 laima.task=<task-id> laima.adopted=1
```

## Free-text dialog answers

For a free-text option inside a dialog within your authority, select `Type something.` and send one key name per
character:

```sh
hc keys <address> shift+z e t a space t w o
```

That types `Zeta two`. Read the screen to verify the text, then press `hc keys <address> enter`.

## After a reboot

A closed window leaves the core running. A kept terminal returns at the same address after loss, running its program
again when that program reported a resume command (OSC 7577), and as a shell otherwise *(read, not run)*. Under
§ Resume from a session id, Claude Code reports none and Codex reports one only for plain local sessions (worker
launches with overrides still return as shells). Details live in `hc --skill` § Status, recovery, and cleanup.

After a reboot, logout or core crash:
1. Check `hc ls --all --json --label laima=1` and each open task's record.
2. Restart only steps that still need a session and whose agent is gone.
3. Close any leftover shell you launched, then resume the step via `launch` § Resume a closed session in the folder
   it first ran in, with its recorded flags, the space a launch would take, and your current reply address in the
   brief. Use a fresh brief from the record if resume fails, and record the new address.
4. Adopted sessions are the user's to restart.
