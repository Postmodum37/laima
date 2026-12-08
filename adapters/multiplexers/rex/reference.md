# Rex adapter reference: cold paths

Procedures that only some turns need, linked from [`rex.md`](../rex.md) at the step where each applies. The Rex
facts a session outside Laima needs as well stay in [`gotchas.md`](gotchas.md).

## The wait on a Claude Code lead

For a lead on Claude Code, while an open task expects a published report (`rex.md` § How you learn a session
finished). One wait covers every open task whose worker publishes to you. Start it by the script's full path in the
Laima folder, written out, so that step 1 below finds it and nothing else:

```sh
'<Laima folder>/adapters/multiplexers/rex/scripts/worker-wait' <your block id> intake open-tasks 'receipt=<path>' ...
```

In this command and step 1's, write each `'` in a path as `'\''`.

- `<your block id>`: the value of `$REX_BLOCK`, written out, so that the process table shows it.
- One `receipt=<path>` for each brief that still expects a report: the full path of its next message file,
  `<task folder>/<message stem>-r<n>.md`, where `n` is one past the last receipt its Timeline records, a rejected or
  missing one included (`r1` when none is recorded). Sort them, so that the same targets give the same command.
- With no target, arm nothing, and retire a wait still running (step 5).

It looks at once and then every 15 seconds, and ends when a target exists, printing `worker-wait: <identity>` and a
`receipt <path>` line per file found. Arm it after a launch, after collecting, at a turn start that finds it
missing, and after a compaction:

1. **Find yours:** this prints the pid and command line of each wait started by that path for your block:

   ```sh
   ps -axww -o pid=,command= | W='bash <Laima folder>/adapters/multiplexers/rex/scripts/worker-wait <your block id> intake open-tasks' awk '{ p = $1; sub(/^ *[0-9]+ /, ""); if (index($0, ENVIRON["W"] " ") == 1) print p, $0 }'
   ```

   It leaves out the shell that started the wait, whose command line starts otherwise, and a script of the same name
   anywhere else. The expected line goes to `awk` through the environment, so that a `\` in a path is taken as it
   stands.
2. **Decide:**
   - No line: start it (step 3).
   - One line whose `receipt=` list is the one you worked out: it is the right one; leave it running.
   - One line with another list: `kill <pid>`, and check that `ps -p <pid>` lists no process before you start the
     new one. The old one's end reaches you as a failed background command (exit 143) and can start a turn: take
     it as a cue to work the targets out again, nothing more.
   - More than one line: each is a wait of yours. Collect (`launch` step 7) and look at your sessions as at a turn
     start, stop each as above, then start one.
   - A line you cannot read whole: stop nothing and start none. Collect and look at your sessions as at a turn
     start, and tell the user its pid.
3. **Start** it with the Bash tool and `run_in_background: true`, never in the foreground, then end your turn or
   go on with other work. Run step 1 again: it shows the new process, or its completion has already come because a
   target was there at once.
4. **When it ends,** its completion starts your next turn, and a draft at your prompt stays as it was. Collect
   every published report (`launch` step 7), not only those it names, then arm again for what is still expected.
5. **Retire it** once no open task expects a published report, however the last expectation ended: before you
   release the last worker it waits for (`finish` step 4), when you drop a task or settle a report from its report
   file alone, and when a worker it waits for has closed. A turn start that works out no target while step 1 finds
   yours retires it too. Stop it as in step 2, and check that step 1 finds nothing.

It can also end without a receipt: a kill (a failed-command notice, as above); Claude Code's own stop of background
commands (Claude Code adapter § Gotchas); Claude Code's exit, which ends its background commands; and a Rex server
restart, which brings your conversation back without the wait and without starting a turn (§ After a reboot). In
each case, at your next turn, collect, look at your sessions, then arm again from step 1.

## Adopt a session

Find its block with the loop under `rex.md` § See all sessions, run without the label filter, and tag it:
`rex block rename -s <session-id> <block-id> "laima task=<task-id> adopted"`. The harness's process id, which the
harness adapter's § Session id asks for, is `.foreground.pid` in `rex block call -s <session-id> -b <block-id>
process`.

## Look before a send

Before a text goes into another session's input (`rex.md` § Message a session), check that it is not at a dialog
and that nobody is typing at its prompt, as a command of its own:

```sh
rex block call -s <session-id> -b <block-id> program_status | jq -e '[.records[] | select((.id // "") == "")][0] | . != null and (.state // "blocked") != "blocked"' && rex capture -s <session-id> -b <block-id> --format=vt | perl -Mutf8 -CS -0777 -ne 'sub g{my@a=split/;/,$_[0];@a=(0)unless@a;while(@a){$_=shift@a;if(/^[34]8$/){my$x=$_;my$m=shift@a;my@v=splice@a,0,$m==5?1:3;$c=$m==5?$v[0]==8:$v[0]==$v[1]&&$v[1]==$v[2]&&$v[0]>63&&$v[0]<193 if$x==38}elsif($_==0){$a=$c=0}elsif($_==2){$a=1}elsif($_==22){$a=0}elsif($_==90){$c=1}elsif(/^(?:3[0-79]|9[1-7])$/){$c=0}}$a||$c}s/\e\[(\d*)C/" " x ($1||1)/ge;s/\e\[[0-9;?]*[A-Za-ln-z]//g;s/\e\[([0-9;]*)m([^\e\r\n]*)/g($1)?"\x01$2\x02":$2/ge;s/\e\[[0-9;?]*[A-Za-z]//g;s/\x01\x02//g;$p=0;while(/^(?:(\x01?)[❯›]|>)(.*(?:\r?\n  .*\S.*)*)/mg){$p++;$d=($1//"").$2}$d=~s/\x01[^\x02]*\x02//g;$d=~s/[\x01\x02]//g;exit(!$p?2:$d=~/\S/?1:0)'
```

Exit 0: send. Exit 1 or 2: it is at a dialog, its block shows no agent, or someone has unsent text at its prompt;
wait 30 seconds as a command of its own (`sleep 30`, or your harness's own timer where it bars a shell sleep) and look
again, up to 30 looks. Still not 0 after the last look, or any other exit: do not send; read its screen.

The look comes first because a text typed into a question dialog answers it: its Enter chooses the option then
selected, and the text is lost while the sender takes it as sent. It reads the agent's own record, the one without an
`id`, and exits 1 as well when there is none or it has no state: the harness left, or a prompt that reports nothing is
up, and the text would go to whatever has the keyboard. Each look and each wait is its own command, because a harness
ends a long foreground command.

The second half reads the screen, because Rex keeps no state for unsent text: a text sent on top of a half-typed
message submits both as one, and the rest of that sentence is lost. It takes the last line that starts with the prompt
glyph of Claude Code (`❯`), Codex (`›`) or agy (`>`), with its indented continuation lines, and drops the text drawn
faint, which is how each harness draws its placeholder: dim in any combination of attributes (`\e[2m`, `\e[0;2m`),
colour 8, or a 24-bit grey (red, green and blue equal, from 64 to 192). Anything left is a draft. A `>` drawn faint
starts a hint line, not agy's prompt. On a dialog the selected option reads as a draft, and a screen with no prompt
line exits 2: both wait. A key typed between the look and the send still lands in front of the text
(`gotchas.md` § A send types after any draft at the prompt).

A brief issued before workers published their reports carries this look and the send in its report block, with
Laima's ids, and its worker still pastes its message into her input that way: its opening tag names the sender
(`rex.md` § How you learn a session finished).

The send writes the text and its Return in one input operation. A plain `rex send` followed by `send-key enter`
reaches Codex as typed input, and Codex can take that Enter as a line break and keep the text in its input (Codex
adapter § Gotchas); a look for the text afterwards misses long texts and can submit someone else's draft of the same
length. Verified with Codex and Claude Code as the receiver.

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

## While a wait runs

While a Claude Code lead's wait runs (§ The wait on a Claude Code lead), its own record can read `working`,
`1 shell still running`, after its reply, and then the app shows no finish mark and sends no finish notification for
that turn; it can also read `done`, with the wait as a second record. A question it asks still reads `blocked`.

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
of a new terminal, and its background commands, the wait of § The wait on a Claude Code lead among them, are gone.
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
