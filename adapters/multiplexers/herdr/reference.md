# Herdr reference: orchestration API and window behaviour

Cold-path procedures linked from [the skill](SKILL.md) and `adapters/multiplexers/herdr.md`. Companion-skill API notes
below were checked against herdr-core v0.1.21 (`1b0393f`) and herdr-app v0.1.16 (`034f8b8`) unless noted (*source* /
*live*); `Task lifecycle checks` and trailing sections follow `herdr.md`'s `Version checked:`.

## Watching many terminals: `hc events`

- Run in the background for multi-terminal consumers (`hc events --help` for filters).
- First JSON line is a snapshot `{channel, seq, terminals:[full records]}` (live); later lines are
  `{method:"event", params:{seq, type, terminal, data}}` plus `heartbeat` (~15 s) and `missed` (source). Replace your
  address map from snapshots or `missed` payloads.
- Event types: `created`, `restarted`, `lost`, `finished`, `removed`, `keep`, `status`, `turn`, `title`, `size`,
  `foreground`, `labels`, `doc` (source). Drop noisy `title` events when tracking status.
- Events carry no message/output text or delivery receipts; read results from reports. `hc ls --json` is compact; use
  `hc get` or the snapshot for `pid`, `labels` and `foreground` (live).

## Task lifecycle checks

At turn start and wake, match `hc ls` to recorded addresses and collect reports (`launch` step 7). Use background waits
only for non-reporting sessions where the receiving harness wakes on completion (Claude Code, agy, OMP); in Codex use
`codex queue` and session checks, and in pi a worker's `hc send` report and session checks.

- **Single non-reporting agent (e.g. test session):** run `turn-wait` in the background (for headless runs that exit,
  use `hc wait` instead — `turn-wait` treats exit as error):
  ```sh
  set -o pipefail
  '<Laima folder>/adapters/multiplexers/herdr/scripts/turn-wait' "$address" |
    jq -c '{address, state, status: .status.state, turn, exit_code, reason}'
  ```
- **Multiple targets in one task:** run `events-once` in the background with task label, timeout seconds, and JSON map
  of pending addresses to last-seen `hc get` turn counts:
  ```sh
  '<Laima folder>/adapters/multiplexers/herdr/scripts/events-once' "$task" 900 '{"t12": 4, "t13": 0}'
  ```
  On completion, reconcile recorded targets and rearm only for active/starting work with fresh turn counts.
- **Blocks, errors and lost Leads:** escalate blocks under `AGENTS.md` § Authority; read errors via
  `hc get "$address" --json | jq -r '.status.msg // empty'`; check `report-*.md` files first on stop/exit, and read screens
  only for missing reports, dialogs, unclear errors or statusless live terminals. If a Lead exits, reconcile its launch
  log against `hc ls --all` (including `parent: null` peers) and task reports, preserving held sessions.

## Waiting and wakeups

See [Gotchas](gotchas.md) § Waiting for a turn to end for wait selection.

- `hc send --wait --json` puts pre-send `started`/`status`/`turn` at top level and wait output under `wait`. A send to
  a working agent joins its turn. `hc send --if idle` refuses Claude Code at `done` (exit 10 `status_mismatch`).
- Claude Code rests at `done`. Codex settles at `idle` after start (`turn: 1`), then `done` after a message until input
  or history read returns it to `idle` (screen-only read leaves `done`).
- Sending to a working agent registers a coalescing wakeup; `--children` waits can return child results and `from`
  together (source). `hc get`/`hc read` of your own child marks news seen; `hc events` does not (source).

## Notes and delivery settings

`hc` types automatic notes into a status-reporting parent when a child blocks, errors or exits with unseen news (none
for `done`, during waits or after news is seen; source). `--no-notify` suppresses automatic notes while keeping `<hc>`
tags. In `~/.config/herdr-core/config.toml`, `notes_quiet` defaults to 3 s; `notes = false` strips `<hc>` tags and
sender provenance.

## Presets (templates)

- Frontmatter honours `command` (via `sh -c`), `ready`, `submit`, `stop`, `paste_gap_ms`, `description`; filename sets
  the preset name. `name`, `model`, `cwd`, `env` and `labels` are ignored — pass them on `command` / `hc run` (source).
- `ready: quiet` can type into a startup dialog without status (source). After a failed first send, resolve the prompt,
  wait for readiness, and resend trimmed body + blank line + task args (source/live).

## Status

Programs report status via OSC 7501 (`https://www.superlogical.com/rex/docs/build/program-status`) written to `/dev/tty`
(redirected stdout sets nothing; hc 0.1.23): `ESC ] 7501 ; state=<idle|working|done|blocked|error|clear>:app=<app> ESC \`.
- `state` is required and each report replaces the record whole (repeat `app`/`title`). Invalid control chars or
  oversized fields (`app` >32 B, `title` >192 B, `msg` >2048 B, sequence >4096 B) drop the whole report silently.
- `id=a/b` sub-records appear in `hc get` `.records` only, not `hc ls` or Agents (app: *read, not run*).
- Exit and `hc kill` clear all status records (`status: null` beside `exit_code`). Leaving `working` increments `turn`.
- Once a program reports any status, `hc interrupt` sends Esc instead of Ctrl+C; use `hc keys <t> ctrl+c` or `hc kill`
  for non-agents.

## Lifetime and recovery

A child outliving its parent keeps its `parent` field; with a pane it gets a top-level row, without one it stays
reachable only via `hc` (live). Closing a pane/tab/space kills terminals inside unless `--outlive-parent` is outside.
`herdr-app do terminal.kill` also kills hidden paned-less descendants without `herdr.space`, even outliving ones (live,
herdr-app 0.1.20).

## Identity and environment

- Sends outside Herdr without `HC_*` arrive without `<hc from=…>`; identify sender in text (live).
- Launch env vars: prefix argv in `hc run` with `env K=V` (`terminal.run` API accepts `env` directly).
- `doc.get` / `doc.set` manage versioned JSON documents.

## Window: attention and navigation (herdr-app)

- Paned parentless agents sound on block/error (even on screen) and off-screen turn end; toasts appear off-screen
  only. Children never trigger toasts (herdr-app 0.1.20).
- In Agents list: blocked paned/hidden helpers surface under "Needs you" (grouped by space or priority sort), while
  space-header counts and tab pills track paned agents only (live/source, 0.1.20).
- Viewing a `done` agent can flip it to `idle` in `herdr-app ls` while `hc get` stays `done`.
- Keep whole-window screenshots local; do not change user scroll/selection/clipboard unasked.

## Window: mods

Read each collection (`terminals()`, `agents()`) once per render (renders follow data changes — no polling). Guard side
effects with `checking()`. Cloned layouts stop following upstream `main`.

## Worktrees

Create worktrees on a non-HEAD base with `git` first, then open with `herdr-app do space.new`. Remove-worktree refuses
main/locked worktrees, closes the space, waits up to 10 s for terminals, then runs git (a late git refusal leaves the
space closed and checkout intact; source, 0.1.18).

## From cmux

- `agent inbox` -> `hc send` pastes into live input (reply to `reach=`).
- `rpc terminal.replay` -> `hc read` returns text.
- `notify` -> [the skill](SKILL.md) § Reaching the user (notification calls are mods-only).

## Helper panes, watching worker helpers and adoption

### Split helper pane beside a session

```sh
herdr-app do pane.split '{"direction":"right","pane":"<session-pane-id>","argv":["/bin/sh","-c","cd <folder> && exec <program>"]}'
```

`pane.split` takes no folder (`cd` in argv) and preserves user view in off-screen tabs. Tag the returned `terminal`
with `hc label <terminal> laima=1 laima.task=<task-id>`, rename with `herdr-app do pane.rename`, record its address,
and close it with its session. Keep task sessions in their own tabs.

### A headless run or watcher in Agents

Programs reporting no status (`omp -p`, pollers) get no Agents row. Start them via
[report-working](scripts/report-working) (under `sh -c`, use `exec` so the wrapper is the terminal's program):
- Name `app` for the program (`omp` shows as oh-my-pi). Wrap only statusless programs.
- `working` is not proof of progress or success; check output, report file or `exit_code`.
- Interrupt with `hc keys <t> ctrl+c` (`hc interrupt` sends Esc once status is reported).
- Labels alone never make a terminal an agent.

### Watching a worker's hidden helper

Only when the user asks: `herdr-app do pane.focus '{"pane":"<pane>"}'` then
`herdr-app do terminal.keep --terminal <helper> --place right` (moves user view). Close the helper yourself when the
worker finishes *(read, not run)*.

### Adopting a user-started session

```sh
hc label <address> laima=1 laima.task=<task-id> laima.adopted=1
```

## Free-text dialog answers

Select `Type something.`, send one key name per character (`hc keys <address> shift+z e t a space t w o` -> `Zeta two`),
verify on screen, then `hc keys <address> enter`.

## After a reboot

A closed window leaves the core running. After reboot or core loss, kept terminals return as their program only if it
emitted OSC 7577 (Claude Code emits none; Codex emits one only for plain local sessions without overrides)
*(read, not run)*.

1. Check `hc ls --all --json --label laima=1` and open task records.
2. Close any leftover shell you launched for active steps whose agent is gone, then resume via
   `.agents/skills/launch/reference.md` § Resume or adopt in its original folder with recorded flags, space and new
   reply address (fresh brief if resume fails).
3. Leave adopted sessions to the user.
