# Herdr gotchas

Shared pitfalls for Laima's adapter and the companion skill. For general use see `hc --skill` and `herdr-app --skill`.

## A subagent inside your harness acts as you

A subagent or teammate inside your own harness inherits `$HC_TERMINAL_ID`: its `hc` commands act as you, and what
it starts becomes your child.

## A draft left in the input goes in front of a message

A draft the user left unsent in a terminal's input is submitted in front of a message sent there, as
`draft<hc from=…>`. Text before the tag is theirs: give it back to them, and take the message from the tag.
hc holds a send while the input holds an unfinished draft, by default until 60 seconds after the person's last
key (`draft_wait` in `hc --skill`) *(read, not run)*, then submits the draft in front of it. Text typed with
`hc keys` gets no hold: the send goes in at once. So a sender that sees a draft sends nothing while it is there.

## A send to a session still starting can fail

`hc send` to a session still starting waits for it and delivers when it is ready within moments; otherwise it fails
with exit 5 and types nothing. Retry a refused send once the session has settled.

## A picker that is not a dialog takes a send's Enter

hc refuses to send to a `blocked` terminal, but a picker or menu that is not a dialog (Claude Code's `/model`, a
list of slash commands) reports no block, and the send's Enter chooses in it: a send into an open `/model` picker
saves a new default model in the user's settings. With an expanded Codex question, `hc send` can exit 0 and submit
the message as a free-text answer. Send only to a terminal you have seen at its prompt.

## Waiting for a turn to end

A turn counter can advance at a dialog or on Codex startup. Work can also be about to start when a wait says
`ended: true`. Even an old message to the caller can wake a new wait while the target still works. Claude Code
and agy can stay `working` until a background command ends, so a turn wait also waits for that command.

If the agent will report with `hc send`, end your turn and let the report start the next one. If you need to read
the result yourself, use [turn-wait](scripts/turn-wait) beside this file. With text it sends and waits for the
resulting turn. Without text it waits for current work, including work about to start after a dialog. Run a long
wait as a background command so the user and incoming reports can reach you. For JSON fields, timing and
harness-specific transitions, see [Waiting and wakeups](reference.md#waiting-and-wakeups).

## `status` is a string in `hc ls` and an object in `hc get`

`hc ls --json` gives a terminal's status as a string, `"status":"done"`, and no `status` when it reports none.
`hc get --json` and the `hc events` snapshot give an object, `"status":{"state":"done"}`, or `null`; read
`.status.state` there, and `.status.kind` and `.status.msg` for a dialog. A filter written for one shape fails on the
other: `select(.status == "done")` on `hc get` output matches nothing, and `.status.state` on `hc ls` output stops jq
with an error. The top-level `state` is the program's life in both, `live` or `finished`, and a finished terminal has
no status.

## A preset named like a program starts in its place

hc matches the first word of a launch's argv against the preset names (`hc templates`) before programs, so a preset
named `claude`, `codex` or `agy` starts instead of the harness and sends the flags after it as message text. The
launch output's `template` field shows a match. Whether a launch with `--` before the argv is matched as well is
*(read, not run)*. Give presets names no program uses.

## `hc run` finds a program on the server's PATH, not yours

`hc run -- <program>` looks the program up on the PATH the hc server started with, and not on the PATH of the shell
that runs `hc run`. A server started by the app or at login has the login shell's PATH (`.zprofile` on macOS),
without what an interactive profile such as `.zshrc` adds *(read, not run)*. A program your shell finds only through
a version manager's shims or a PATH set there fails with `spawn_failed`, `cannot start "<program>": No such file or
directory`, and nothing starts. Hand your PATH to it: `hc run ... -- /usr/bin/env PATH="$PATH" <program> <args>`.
A program in a folder the server's PATH holds starts as given. The PATH handed over at launch also becomes the
launched program's PATH for its own shell tools, so a trimmed PATH breaks the bare commands inside it (`hc`, `git`,
`jq`) even when `<program>` itself starts from an absolute path. Hand the launching shell's full PATH every time, not
only when the program needs finding.

## A space closes with its last tab, and one without a name renames itself

Closing a space's last tab closes the space, so a space made for some sessions is gone, id and all, once they end.
`herdr-app do space.new` without `--argv` opens the space with a shell tab in it. A space made without `--name` is
called after the folder of its first terminal and takes a new name when another terminal comes first, while its
`folder` stays: a space shown as one project's can hold another's tabs. Give every space you make a name.

## A running terminal moves to a new tab in another space only by parking it

`tab.move` reorders tabs within their space (its arguments are `id`, `index` and `by`), and `hc label <t>
herdr.space=<sp>` on a terminal that has a pane changes the label but leaves the tab where it is. To move a running
terminal, take its pane away, relabel it, and give it a pane again, as a new tab there:

```sh
herdr-app do terminal.park --terminal <t>
hc label <t> herdr.space=<target-space-id>
herdr-app do terminal.keep --terminal <t> --place tab
```

It keeps its address and stays live. `terminal.keep` shows the target space in the window and takes no focus
argument, so tell the user before you move one. `terminal.park` also turns off the terminal's `--keep`, and the
commands move one terminal: in a split tab the other panes stay where they were *(both read, not run)*. How a
harness's screen comes through the move is not known.

## `tab.new` makes a peer inside a shell

Pass an explicit `--space <sp>` from `herdr-app ls` when targeting your own space. By default the tab goes in the
space selected in the window. Use `--focus false` to keep the view where it is.

The terminal can have app placement labels (`herdr.space`, `herdr.tab`; see L2 in [evals](evals/cases.md)). The tab
name is separate from the hc terminal name, and Laima's tags need explicit handling. The agent runs inside a shell:
its exit can leave a live prompt (`agent: zsh`). The task is an argv argument, so `hc wait` can return `idle` while
the agent is still starting or working.

## `terminal.show` can switch the user's active view

`herdr-app do terminal.show` focuses the target terminal in the window and can switch the user's active view. To check
a background worker without moving focus, read it with `hc read <address> --lines 20` (or `--lines 0` for the visible
screen) instead.
