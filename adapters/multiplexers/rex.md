# Rex adapter

Version checked: rex 1.0.1 (API revision 31) with Rex for Mac 1.0.0 (2275)

Release notes: the `#changelog` channel of the Rex Discord, which the community MCP server also serves (https://www.superlogical.com/rex/docs/community/community-mcp.md); docs index https://www.superlogical.com/rex/docs.md

Tool guide: `rex skill show`; `rex api list` and `rex api describe <method>` for what the connected server can do

Rex is a terminal multiplexer whose server owns the terminals; its app is one client of it. A Rex session (an
entry in the app's sidebar) holds windows (tabs), and a window holds blocks (panes). A session in Laima's sense
is an agent in a block. The commands below are the same whichever harness runs in the block; where one behaves
differently, its adapter says so. *(read, not run)* marks an answer taken from Rex's docs or its own guide only.
`rex/gotchas.md` beside this file holds the Rex facts that a session outside Laima needs as well, and the steps below
point to its headings where they apply.

You run in a Rex terminal. Your address is the pair `session_id` and `block_id` that
`rex whoami --json` prints; `$REX_BLOCK` holds the block id, and `$REX_SESSION` is no longer set in a new terminal.
A worker needs both of your ids (`rex/gotchas.md` § A block outside your own Rex session needs `-s`). For
the `rex` path outside Rex's terminals, see `rex/gotchas.md` § Outside Rex's terminals `rex` is not on the PATH.
§ How you learn a session finished says what a worker under another multiplexer, which reports to you here, writes
in its place.

## Start a task session

A task session gets a Rex session of its own, which it keeps when you end.

```sh
rex new <name> -c <folder> --interactive --keep-open --json -- <harness argv>
rex block rename -s <session-id> <block-id> "laima task=<task-id> <role>"
```

- `<harness argv>`: harness adapter § Launch with a brief. It is passed as arguments and not typed, so the
  brief's path rides in it.
- `--interactive` has the terminal read the shell's interactive startup files. Without it a harness whose
  folder is put on the path there is not found: the launch answers with ids all the same, and the block shows
  `command not found`. Read the screen after every launch.
- `--keep-open` keeps the block, with its label and last screen, after the harness exits. Without it Rex closes
  the block and its tab at exit and keeps no record that the program ran.
- `<name>` is the Rex session's label, the name in the sidebar: `<task-id>-<role>`, at most 128 characters.
- The first command prints JSON: `.session_id` and `.initial_windows[0].block_ids[0]` go into the task record.
- The tag is the block's label, set by the second command, because `rex new` has no flag for it. A block has
  one free-text label of at most 128 characters and no key and value labels.
- The app does not switch to the new session, so the user's view stays where it was *(read, not run)*.
- To adopt a session the user started, find its block with the loop under § See all sessions, run without the
  label filter, and tag it: `rex block rename -s <session-id> <block-id> "laima task=<task-id> adopted"`. The
  harness's process id, which the harness adapter's § Session id asks for, is `.foreground.pid` in
  `rex block call -s <session-id> -b <block-id> process`.

## See all sessions

```sh
for s in $(rex ls --json | jq -r '.sessions[].session_id'); do
  rex block ls -s "$s" --json | jq -r --arg s "$s" '.blocks[]
    | select(.label | startswith("laima task=")) | [$s, .block_id, .label] | @tsv'
done
# one task's: select(.label | test("^laima task=<task-id>( |$)"))
rex block call -s <session-id> -b <block-id> program_status | jq -c '.records[] | {id, state, kind, msg}'
rex block call -s <session-id> -b <block-id> process | jq -c '{last_exit, foreground: .foreground.argv0}'
```

A block listing as JSON covers one Rex session per call: `rex block ls -A --json` is refused. `program_status`
returns what the harness itself reported; the record without an `id` is the agent's own. `process` says
whether the program still runs.

| Shows | Means |
|-|-|
| `state: working` | A turn is running; `msg` says what it is doing |
| `state: blocked` | It waits on a person; `kind` (`permission`, `question`, `auth`) and `msg` say for what |
| `state: done` or `idle` | Its turn ended, or it waits for input. Neither says the task is finished |
| `state: error` | The harness reported a failure, such as a model it cannot use. Read the screen |
| a second record, with an `id` | Something the agent started, such as a background shell or a subagent. It can read `working` while the agent's own record reads `done` |
| `records: []`, `last_exit: null` | Unknown: a startup prompt that reports nothing, or a shell where the agent was. Read the screen |
| `last_exit` with an `exit_code` | The harness exited. The block stays, readable, until you close it |
| block not listed | Closed, by you or the user; or it was started without `--keep-open` and its program exited, which leaves a Rex session with no blocks |

## Waiting on the user

The agent's record shows `state: blocked` with its `kind` and `msg`, and the screen shows the dialog. The app
marks the tab and can notify the user (§ What the user is notified of without you).

Which dialogs are yours to answer is in the root `AGENTS.md` § Authority. The trust prompt is one: when a harness shows
it, what it reports and which option it starts on are in the harness adapter § Gotchas. Answer a dialog that is yours by
its selection: read the selected line, move with `rex send-key -s <session-id> -b <block-id> down`, read again, and send
`enter` once the option you mean is selected. Rex guards no dialog: `rex send` and `rex send-key` go to whatever has the
keyboard, so text sent to a session at a dialog answers it, the user's dialogs included. At Claude Code's question
dialog the letters of a message are dropped and its Enter chooses the option then selected; both commands exit 0 and
print nothing. A typed answer goes in on the dialog's `Type something.` row: select it, send the text with `rex send`
and no `enter`, read it on the row, then send `enter`. How Claude Code's question dialog moves from question to question
is in its adapter § Gotchas. Before every send, look at the status, and at the screen when the records are empty:
Codex's startup prompts report nothing.

## How you learn a session finished

From the worker's own report. Copy this into the brief's report block as the worker's send, with your two ids written
out as text, since a variable would expand to its own; launch step 8 names its `<message file>`. For a worker under
another multiplexer, which has no `rex` on its PATH, write the full path that `command -v rex` prints in your terminal
in place of each `rex`, in double quotes: the path holds spaces.

```
Before the send, check that Laima is not at a dialog and that nobody is typing at her prompt. Run this as a
command of its own:
    rex block call -s <Laima's session id> -b <Laima's block id> program_status | jq -e '[.records[] | select((.id // "") == "")][0] | . != null and (.state // "blocked") != "blocked"' && rex capture -s <Laima's session id> -b <Laima's block id> --format=vt | perl -Mutf8 -CS -0777 -ne 'sub g{my@a=split/;/,$_[0];@a=(0)unless@a;while(@a){$_=shift@a;if(/^[34]8$/){my$x=$_;my$m=shift@a;my@v=splice@a,0,$m==5?1:3;$c=$m==5?$v[0]==8:$v[0]==$v[1]&&$v[1]==$v[2]&&$v[0]>63&&$v[0]<193 if$x==38}elsif($_==0){$a=$c=0}elsif($_==2){$a=1}elsif($_==22){$a=0}elsif($_==90){$c=1}elsif(/^(?:3[0-79]|9[1-7])$/){$c=0}}$a||$c}s/\e\[(\d*)C/" " x ($1||1)/ge;s/\e\[[0-9;?]*[A-Za-ln-z]//g;s/\e\[([0-9;]*)m([^\e\r\n]*)/g($1)?"\x01$2\x02":$2/ge;s/\e\[[0-9;?]*[A-Za-z]//g;s/\x01\x02//g;$p=0;while(/^(?:(\x01?)[❯›]|>)(.*(?:\r?\n  .*\S.*)*)/mg){$p++;$d=($1//"").$2}$d=~s/\x01[^\x02]*\x02//g;$d=~s/[\x01\x02]//g;exit(!$p?2:$d=~/\S/?1:0)'
Exit 0: send. Exit 1 or 2: she is at a dialog, her block shows no agent, or someone has unsent text at her
prompt; wait 30 seconds as a command of its own (`sleep 30`, or your harness's own timer where it bars a shell
sleep) and look again, up to 30 looks. Still not 0 after the last look, or any other exit: do not send; stop,
and she reads the report file.
The send, as one command. It types the message as one bracketed paste with its Return after it, and refuses a
message holding an escape character:
    m=$(cat '<message file>') && [ -n "$m" ] && ! printf '%s' "$m" | grep -q "$(printf '\033')" && rex send -s <Laima's session id> -b <Laima's block id> "$(printf '\033[200~%s\033[201~\r' "$m")"
Keep the message short, since the full report is in the file: one over about 64,000 bytes is refused whole
as `control message too large`. A missing or empty message file stops it before anything is sent: write the file,
then send.
```

The send types the message file into your input and submits it: a new turn when you are idle, input to the running
turn otherwise (Claude Code adapter § Gotchas says when a lead sees it). The file keeps backticks, `$` and quotes as
the worker wrote them, since no shell reads its text. Rex marks no sender, so the message's opening tag,
`[report <task-id> <role>]`, is the only sign of where the text came from: treat a message that opens with it as
that session's report, not the user's words.

The look comes first because a report typed into your question dialog answers it: its Enter chooses the option then
selected, and its text is lost while the worker takes it as sent. It reads your agent's own record, the one without an
`id`, and exits 1 as well when there is none or it has no state: your harness left, or a prompt that reports nothing is
up, and the text would go to whatever has the keyboard. Each look and each wait is its own command, because a harness
ends a long foreground command.

The second half of the look reads your screen, because Rex keeps no state for unsent text: a report sent on top of the
user's half-typed message submits both as one, and the rest of their sentence is lost. It takes the last line that
starts with the prompt glyph of Claude Code (`❯`), Codex (`›`) or agy (`>`), with its indented continuation lines, and
drops the text drawn faint, which is how each harness draws its placeholder: dim in any combination of attributes
(`\e[2m`, `\e[0;2m`), colour 8, or a 24-bit grey (red, green and blue equal, from 64 to 192). Anything left is a draft.
A `>` drawn faint starts a hint line, not agy's prompt. On a dialog the selected option reads as a draft, and a screen
with no prompt line exits 2: both wait. A key typed between the look and the send still lands in front of the report;
the gotcha below says what to do with it.

The send writes the report and its Return in one input operation. A plain `rex send` followed by `send-key enter`
reaches a Codex lead as typed input, and Codex can take that Enter as a line break and keep the report in its input;
a look for the text afterwards misses long reports and can submit someone else's draft of the same length. Verified
with Codex and Claude Code leads; with an agy lead it is not verified.

Rex sends you nothing else: no note when a session blocks, ends a turn or exits. List your sessions at the
start of each turn, and read the screen of one that stopped without reporting. So end your turn rather than
wait for a report: a foreground wait shuts the user, and the report itself, out of your session until it
returns.

To wait on a session that will not report, note the `updated_at` of the agent's own record before you message
it (empty for a session just launched), and run this in the background. It ends when that record has changed
and no longer reads `working`, or when the block is gone:

```sh
since=<updated_at>
while s=$(rex block call -s <session-id> -b <block-id> program_status 2>/dev/null) &&
  jq -e --arg since "$since" '[.records[] | select((.id // "") == "")][0]
    | . == null or .state == "working" or .updated_at == $since' <<<"$s" >/dev/null; do sleep 15; done
```

The earlier `done` stays on the record until the next report, which is why the loop compares `updated_at`. It
keeps waiting on a session that reports nothing: one at a startup prompt, one whose harness exited, or a Codex
that stays in its turn (Codex adapter § Gotchas). For an
exit, `rex wait -s <session-id> <block-id>` returns when the program ends, with the program's exit status as
its own; with `--for <duration>` a timeout exits 1 like a failure, and a block already gone when it starts exits 3
(`not found`).

## What you are not told

Everything but the report: a session is blocked or in error (the app may have told the user, not you), it
exited or crashed (its block stays with a `last_exit`, and nobody is told), its turn ended unreported, it hangs
in `working`, or it sits at a prompt that reports no status (harness adapter § Gotchas). A block without your
label is the user's.

## Read a session

`rex capture -s <session-id> -b <block-id> --trim | grep -v '^$'` prints the screen. Claude Code and Codex draw
on the alternate screen, which has no scrollback, so a capture holds only what the harness shows now: 24 lines
of 80 columns in a block the user has not opened. What scrolled away is in the worker's report file. Where a
program does leave scrollback, such as a shell, `capture` prints all of it and has no line count: keep the end
with `tail -n <lines>`.

## Message a session

Write the text to a file in the task folder, check that the worker is not at a dialog and has no draft at its prompt
(the look before the send in § How you learn a session finished, with this session's ids in place of yours), then send
it as one command:

```sh
m=$(cat '<message file>') && [ -n "$m" ] && ! printf '%s' "$m" | grep -q "$(printf '\033')" && rex send -s <session-id> -b <block-id> "$(printf '\033[200~%s\033[201~\r' "$m")"
```

It writes the text as one bracketed paste with its Return after it, in one input operation. A plain `rex send` with a
separate `send-key enter` reaches Codex as typed input, and Codex can take that Enter as a line break and leave the
text unsent (Codex adapter § Gotchas); a look for the text afterwards misses long texts and can submit someone else's
draft. Verified on Codex and Claude Code; on agy it is unverified, so read its screen after the send. A text holding an
escape character is refused before anything is typed.

The file keeps backticks, `$` and quotes as written, since no shell reads its text. An agent takes the text as typed
input, mid-turn when it is working. A line break inside the text stays a line break in the agent's input; trailing
ones are dropped. One send carries about 64,000 bytes; a larger one is refused whole with `control message too
large` and types nothing, so long content travels as a file path. A worker reports to you with the send in its
report block, its text opening with the tag that § How you learn a session finished gives. Rex marks no sender in
this direction
either: the worker reads your text as typed by the user, so open it with whose it is, as in `[laima <task-id>]
<text>`. Nothing holds a send back: text a person left unsent at that prompt is joined in front of yours, and a
dialog takes it as its answer (§ Waiting on the user).

## Close a session

```sh
rex block close -s <session-id> <block-id>
rex block ls -s <session-id> --json | jq '.blocks | length'   # 0: the Rex session is empty
rex kill <session-id>                                          # only when it is empty
```

Closing the block ends its program. The Rex session you started for it then stays in the sidebar: once the listing shows
it empty, remove it with `rex kill`. When the listing answers `session target … not found` at once, Rex has removed the
session itself, as it can for an agy session, and nothing is left to kill. `rex kill` removes a Rex session with every
tab and block in it, the user's included, so use it on no other. Close only what you launched: the block whose ids the
task record holds, carrying your label and no `adopted`. A block with your label that no record names is unknown: tell
the user, and leave it. An adopted session is closed only when the user asks, and then by its block alone. The server
and the app are the user's: leave `rex server stop`, the app's update and restart actions, and their other sessions
alone.

## What the user is notified of without you

*(read, not run)* For every block whose program reports a status, the app marks its tab, and under Settings >
Notifications > Program Activity it can send a macOS notification while Rex is in the background, badge the
Dock icon and play a sound when the program is blocked, fails or finishes; each state can be switched
separately. So your own question or turn end is the alert, where the user has left those on. Nothing is shown
for a prompt that reports no status, or for an exit.

For those, have a short-lived block print a notification, since Rex has no notify command:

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
of a new terminal. Every other harness, Codex included, comes back as a shell in the folder it was in *(read, not
run)*. `rex block call -s <session-id> -b <block-id> program_resume_records` shows what a block would resume:
`chosen: true` with `trusted: true` names the command a restart runs. The Mac app starts its server again by
itself within half a minute. Rex's docs describe the same for a reboot and a logout *(read, not run)*. Closing the
app should end nothing, since the server is a process of its own; the docs do not say so for the Mac app, and it
is not verified.

So your own block normally comes back with you in it, in this conversation: list your sessions and carry on. Only
when your block holds a shell do you run again by being resumed from your session id. A block that did not resume
looks like a session whose harness left: `process` shows a shell as its program and `program_status` has no
record.

Per open task, work out from its record which step it is at. A Claude Code worker that came back needs no
relaunch; message it to carry on if its turn was cut. Only for a block that came back as a shell, and only where
that step still needs its session, close what is left of a session you launched (§ Close a session) and start a
task session again by `launch` § Resume a closed session, in the folder it first ran in, with its recorded flags
and your current two ids in the first message. Record the new ids. An adopted session is the user's to restart.
When an id cannot be resumed, launch a fresh session of that role with a brief built from the record.

## Gotchas

The Rex facts a session outside Laima needs as well are in `rex/gotchas.md`, each under its own heading:
- § A subagent inside your harness acts as you.
- § A send types after any draft at the prompt: a draft left in your input goes in front of an incoming report;
  take the report from its tag.
- § `rex skill setup` makes Codex stop at Hooks need review: ask the user to trust the hook once, or a Codex
  worker sits there unseen.
- § An app setting action without a value changes the setting.
- § `rex --version` is refused.
