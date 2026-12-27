# Herdr adapter

Version checked: herdr-app 0.1.20, hc 0.1.23

Release notes: `CHANGELOG.md` in each repository, https://github.com/herdrdev/herdr-app/blob/master/CHANGELOG.md and https://github.com/herdrdev/herdr-core/blob/master/CHANGELOG.md

Tool guide: `hc --skill` for the terminals, `herdr-app --skill` and `herdr-app commands` for the window

`hc` (herdr-core) runs terminals and `herdr-app` displays them. Stable address: `$HC_TERMINAL_ID`. See § Gotchas for
pitfalls and `herdr/SKILL.md` for work outside Laima's task steps.

## Start a task session

Give each session its own background tab. Laima launches peers (`--no-parent`), including independent reviewers, so they
keep direct alerts and stay out of child waits. Include [Lead helpers](#lead-helpers) in a Lead's brief.

Set `laima.owner` to the verified immediate supervisor's address.

Pick the space from `local/Laima/setup.md` § Multiplexer (default: your own `labels."herdr.space"` from `hc get
"$HC_TERMINAL_ID" --json`). Look up the space fresh in `herdr-app ls` (by `folder` for a repo rule, using the main
checkout folder for worktrees; never reuse a recorded space id:
[space lifetime](herdr/gotchas.md#a-space-closes-with-its-last-tab-and-one-without-a-name-renames-itself)). If missing,
create it out of view and note its opening shell `terminal` (closed in step 4) plus existing tab IDs:

```sh
herdr-app do space.new --name <space-name> --folder <space-folder> --focus false
```

```sh
set -o pipefail
hc run --bg --json --no-parent --name <name> --cwd <session-folder> \
  --label laima=1 --label laima.task=<task-id> --label laima.owner=<owner-address> \
  --label herdr.space=<space-id> -- /usr/bin/env PATH="$PATH" <harness argv> | jq -c '{address, state, reason}'
```

Always pass `/usr/bin/env PATH="$PATH"` so the launched harness and its tools inherit your shell's PATH
([server PATH](herdr/gotchas.md#hc-run-finds-a-program-on-the-servers-path-not-yours); for preset collisions, see
[presets](herdr/gotchas.md#a-preset-named-like-a-program-starts-in-its-place)). `<name>` is `<task-slug>-<slug>`
(`launch` step 4), unique, 1–32 chars of `a-z 0-9 - _`. For statusless commands (OMP or pi `-p`, pollers), wrap with
`'<Laima>/adapters/multiplexers/herdr/scripts/report-working' <app> -- <argv>`
([headless runs](herdr/reference.md#a-headless-run-or-watcher-in-agents)).

1. Record `address` and expected owner immediately (Primary in task record; Lead appends to its report file).
2. Verify live address, labels, cwd and required launch flags (recheck up to 5s while foreground initializes):

   ```sh
   hc get "$address" --json | jq -c --argjson prefix "$expected_prefix" '
     (.foreground.argv // []) as $argv
     | {address, state, parent, task: .labels["laima.task"], owner: .labels["laima.owner"],
        space: .labels["herdr.space"], cwd: .foreground.cwd,
        flags_match: (($prefix | length) > 0 and $argv[:($prefix | length)] == $prefix)}'
   ```

   Find the new tab in `herdr-app ls` (retry briefly if not yet listed):

   ```sh
   herdr-app ls | jq -r --arg space "<space-id>" --arg address "<address>" '
     .spaces[] | select(.id == $space) | .tabs | to_entries[]
     | select(any(.value.terminals[]?; .terminal == $address)) | [.value.id, .key + 1] | @tsv'
   ```
3. Require one new single-terminal tab match, then rename: `herdr-app do tab.rename --id <tab-id> --name <name>`.
4. If you created the space, close its opening shell (`hc kill <t> && hc rm <t>`) only after step 2 finds the new tab
   (on failed launch, close it only if its screen shows a bare empty prompt).
5. Optional adjacency: to place a peer beside the session whose work it reviews in the same space without shifting
   focus, confirm both tabs in one `herdr-app ls`, skip if already adjacent, shared, settled or active, and run
   `herdr-app do tab.move --id <new-tab-id> --index <target>` once.

Splits, hidden-helper panes and adopting user tabs (`laima.adopted=1`):
[`herdr/reference.md`](herdr/reference.md#helper-panes-watching-worker-helpers-and-adoption).

### Lead helpers

As Lead (`core/delegation.md`), launch helpers by the steps above using your own verified address as `laima.owner` and
direct report routes to you. Independent reviewers stay peers (`--no-parent`). Use a child
(`--parent "$HC_TERMINAL_ID" --no-notify --outlive-parent`, verifying `.parent == $owner and .notify == false and
.die_with_parent == false`) only when your live tab is in the helper's space and an external supervisor covers lifecycle
if you stop ([lifecycle checks](herdr/reference.md#task-lifecycle-checks)); otherwise use peers. Surface unresolved
dialogs to Laima, apply `finish` step 4 hold rules, close eligible helpers deepest first, and prove all helper addresses
absent from `hc ls --all` before reporting completion.

## See all sessions

```sh
hc ls --all --json --label laima=1                # all tagged sessions, finished included
hc ls --all --json --label laima.task=<task-id>   # one task's sessions
```

The coordinating session carries the label `laima.role=primary`. When checking session ownership, look for it first:
`hc ls --json --label laima.role=primary`. If another live address holds it, stop and report the conflict. Only the
designated coordinator sets it, on its own terminal:

```sh
hc label "$HC_TERMINAL_ID" laima.role=primary --json | jq -e '.labels["laima.role"] == "primary"'
# On handoff:
hc label "$HC_TERMINAL_ID" laima.role= --json | jq -e '.labels | has("laima.role") | not'
```

Use plain `hc ls` for all live sessions including untagged ones. Lead disappearance recovery:
[`herdr/reference.md`](herdr/reference.md#task-lifecycle-checks).

| Listing shows | Means |
|-|-|
| `status: working` / `blocked` | Turn running / person needed |
| `status: done` / `idle` | Turn ended / waiting at prompt; verify outcome separately |
| `status: error` | Inspect status message (§ What you are not told) |
| Live without `status` | Read `--lines 0` for startup, prompt or returned shell |
| `state: finished` | Program ended (`exit_code`, `reason`); readable until `hc rm` |
| No record | Removed or lost at reboot |

`hc ls` gives `.status` as a string; `hc get --json` gives `.status.state`
([status shapes](herdr/gotchas.md#status-is-a-string-in-hc-ls-and-an-object-in-hc-get)).

## Waiting on the user

For `status: blocked`, inspect `status.kind` (`permission`, `question`, `auth`) and `status.msg` via `hc get <addr>
--json`, read the dialog, and apply `AGENTS.md` § Authority. To answer within authority: read selection, move via
`hc keys <addr> up`/`down`, re-read, then `hc keys <addr> enter` (free-text answers:
[`herdr/reference.md`](herdr/reference.md#free-text-dialog-answers)). While blocked, `hc send` exits 9; use `hc keys`
or `hc send --force` only within authority.

## How you learn a session finished

- **Local Codex recipient:** write `<report file>`, then [queue the short report](../harnesses/codex.md#how-a-worker-reports-back).
- **Claude Code, agy, OMP or pi recipient:** write `<report file>`, then send the short report via `hc send` to the
  recipient's `$HC_TERMINAL_ID`:

```sh
hc send '<recipient address>' '<short report>'
```

`hc send` natively tags `<hc from="t23 <name>">…</hc>`, refuses `blocked` (exit 9), and holds up to 60s during active
typing (`draft_wait`). On refusal or error, leave `<report file>` and stop. When a report arrives, check for any user
draft ahead of `<hc from=…>` and return it unchanged
([draft gotcha](herdr/gotchas.md#a-draft-left-in-the-input-goes-in-front-of-a-message)). Peers emit no child notes;
end your turn for reactive wake. Missing report or non-reporting wait:
[`herdr/reference.md`](herdr/reference.md#task-lifecycle-checks).

## What you are not told

Check recorded sessions with compact metadata and [lifecycle checks](herdr/reference.md#task-lifecycle-checks) for
blocks, errors, exits and unreported stops. Untagged terminals are the user's.

## Read a session

`hc read <address> --lines 0` reads the visible screen (`--lines 20` / `--lines 200` for scrollback). Never use
`terminal.show` for background reads
([gotcha](herdr/gotchas.md#terminalshow-can-switch-the-users-active-view)). Working, blocked and error states return
only the visible screen marked incomplete.

## Message a session

Prefer the recipient's report route. For a terminal prompt send: read the screen first to verify harness and a clear
main input (if a user draft, dialog, picker or Codex Side chat is present, stop and use the report file instead:
[pickers](herdr/gotchas.md#a-picker-that-is-not-a-dialog-takes-a-sends-enter),
[drafts](herdr/gotchas.md#a-draft-left-in-the-input-goes-in-front-of-a-message),
[Codex Side chat](../harnesses/codex.md#gotchas)).

Send with `hc send <address> '<text>'` (long text via file path). Exit 0 proves submission only—verify receipt in the
target screen/transcript or acknowledgement before retrying after an ambiguous send.

## Close a session

Close only when launch records and labels prove you launched it (leave unrecorded labelled tabs; close `laima.adopted`
only on request).

1. End the harness by harness adapter § End a session, sending its keys with `hc keys <address> ctrl+d` (name the key
   twice to press it twice), and confirm `"state":"finished"` in `hc get <address> --json` *(both read, not run)*. Use
   `hc kill <address>` only if it is stuck.
2. Read any final output, run `hc rm <address>`, and confirm absence in `hc ls --all`. Leave the shared core and window
   running.

## What the user is notified of without you

Herdr alerts on a peer's block, error or off-screen turn end. Children get no toast even in a tab
([timing](herdr/reference.md#window-attention-and-navigation-herdr-app)); `--no-notify` suppresses
[parent notes](herdr/reference.md#notes-and-delivery-settings). Exits, crashes and statusless prompts are silent
*(read, not run)*—tell the user when input is needed.

## After a reboot

Closing the window keeps the core running. After reboot/core loss, kept terminals restore via OSC 7577 if reported, else
as shells (Claude Code reports none; Codex only for plain local sessions *(read, not run)*). Recover via
[`herdr/reference.md`](herdr/reference.md#after-a-reboot).

## Gotchas

Check `herdr/gotchas.md` before starting, messaging or waiting on a session.
