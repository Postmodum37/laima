# Rex adapter reference: cold paths

Procedures that only some turns need, linked from [`rex.md`](../rex.md) at the step where each applies. The Rex
facts a session outside Laima needs as well stay in [`gotchas.md`](gotchas.md).

## Wait on a session that will not report

For a test session, or a worker you messaged without a report block: note the `updated_at` of the agent's own record
before you message it (empty for a session just launched), and run this in the background. It ends when that record
has changed and no longer reads `working`, or when the block is gone:

```sh
since=<updated_at>
while s=$(rex block call -s <session-id> -b <block-id> program_status 2>/dev/null) &&
  jq -e --arg since "$since" '[.records[] | select((.id // "") == "")][0]
    | . == null or .state == "working" or .updated_at == $since' <<<"$s" >/dev/null; do sleep 15; done
```

The earlier `done` stays on the record until the next report, which is why the loop compares `updated_at`. It
keeps waiting on a session that reports nothing: one at a startup prompt, one whose harness exited, or a Codex
that stays in its turn (Codex adapter § Gotchas). For an exit, `rex wait -s <session-id> <block-id>` returns when
the program ends, with the program's exit status as its own; with `--for <duration>` a timeout exits 1 like a
failure, and a block already gone when it starts exits 3 (`not found`).

## Notify the user yourself

For a prompt that reports no status, or an exit, which the app does not show (`rex.md` § What the user is notified of
without you), have a short-lived block print a notification, since Rex has no notify command:

```sh
rex run -s "$REX_BLOCK" --focus=false -- printf '\033]777;notify;<title>;<body>\007'
```

Rex turns that into a notification event. Whether macOS shows it is the app's setting under
Settings > Notifications > System Notifications *(read, not run)*.

## After a reboot

Stopping the server (`rex server stop`) ends every program in it, you included. When it runs again, every Rex
session, tab and block is back with the same ids, labels and layout, so the ids in the task records still name
the right blocks. The earlier screen and scrollback are gone. What runs in each block depends on its program. A
Claude Code session comes back in the same block and the same conversation, started again by Rex from the command
its hook reported; that needs `rex skill status` to show the Claude Code hook `current`. Its environment is that
of a new terminal, and its background commands, including the receipt wait, are gone.
Every other harness, Codex included, comes back as a shell in the folder it was in *(read, not run)*.
`rex block call -s <session-id> -b <block-id> program_resume_records` shows what a block would resume:
`chosen: true` with `trusted: true` names the command a restart runs. The Mac app starts its server again by
itself within half a minute. Rex's docs describe the same for a reboot and a logout *(read, not run)*. Closing the
app should end nothing, since the server is a process of its own; the docs do not say so for the Mac app, and it
is not verified.

So your own block normally comes back with you in it, in this conversation: list your sessions, collect published
reports (`launch` step 7), arm the wait again where your harness keeps one, and carry on. Only when your block holds
a shell do you run again by being resumed from your session id. A block that did not resume looks like a session
whose harness left: `process` shows a shell as its program and `program_status` has no record.

Per open task, work out from its record which step it is at. A Claude Code worker that came back needs no relaunch;
message it to carry on if its turn was cut. Only for a block that came back as a shell, and only where that step still
needs its session, close what is left of a session you launched (`rex.md` § Close a session) and start a task session
again by `launch` § Resume a closed session, in the folder it first ran in, with its recorded flags, giving it the
report block of its next brief number in the first message. Record the new ids. An adopted session is the user's to
restart. When an id cannot be resumed, launch a fresh session of that role with a brief built from the record.
