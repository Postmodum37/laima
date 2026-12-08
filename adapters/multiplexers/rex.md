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
A command that names a block in another Rex session needs both ids (`rex/gotchas.md` § A block outside your own Rex
session needs `-s`). For the `rex` path outside Rex's terminals, see `rex/gotchas.md` § Outside Rex's terminals `rex`
is not on the PATH. A worker reports to you through the task folder and needs neither (§ How you learn a session
finished). Cold paths are in [`rex/reference.md`](rex/reference.md), each linked where it applies.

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
- To adopt a session the user started: [`rex/reference.md` § Adopt a session](rex/reference.md#adopt-a-session).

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

From the worker's own report, published as a file in the task folder, so that nothing is typed into your input and
a draft or dialog there stays as it is. Copy this block into the brief whole, in place of `launch` § The brief item
8's block, with `<report file>`, `<task folder>`, `<message stem>` (`message-` and the brief's stem from `launch` step
3, as in `message-builder-2`), task id and role written out. In the publish command, which holds the paths in
single quotes, write each `'` in a path as `'\''`. It holds no address and no `rex`: any worker that can write the
task folder uses it as it stands.

```
When you are done, blocked, or need a decision: first write your full report to <report file>
(add to the file when it exists). Then publish the message below as a file of its own in <task folder>;
it is read from there, and nothing is typed into anyone's session. Number each new handoff from r1:
the first is <message stem>-r1.md, the next r2, and so on. For each handoff, write the message with your
file tool, not through a shell, to <task folder>/<message stem>-r<n>.md.tmp, then publish it as a
command of its own:
    [ ! -e '<task folder>/<message stem>-r<n>.md' ] && mv '<task folder>/<message stem>-r<n>.md.tmp' '<task folder>/<message stem>-r<n>.md'
Exit 0: published. Exit 1 with nothing printed: that number is already published. When it holds this
same handoff, it was delivered and there is nothing to retry; when it holds an earlier one, publish this
handoff as the next number. An error from mv with the .tmp file gone: write it again. An error from mv with
the .tmp file still there: the rename failed; add the error to your report file. Then stop and wait.
The message:
    [report <task-id> <role>] done | blocked | question
    <what you did or found, in at most five lines>
    Evidence: <commands with results; where the change is (files, commit, pull request); the report file's path>
    Needs: <the decision or input you need, or "nothing">
Publish one message per handoff, complete in itself, and no progress updates. Start no other agent
sessions; the subagents of your own harness, such as a review skill's, are not sessions.
```

A `.tmp` sibling is a message still being written, and is not read. The opening tag, `[report <task-id> <role>]`,
names the sender. How a published message reaches you depends on your harness:
- **Claude Code:** while an open task expects one, keep one background wait running. Its completion starts your
  next turn and leaves a draft at your prompt as it was: collect (`launch` step 7) and arm it again for what is still
  expected. Retire it once nothing is, however the last expectation ended: a release, a drop, a worker already
  closed. To arm, change, retire or recover it, read [`rex/reference.md` § The wait on a Claude Code
  lead](rex/reference.md#the-wait-on-a-claude-code-lead), before the first arm in a session and after a compaction.
- **Codex or agy:** arm no wait; collect at the start of each turn (`launch` step 7). An idle lead learns of a report
  when the user next types; until then the worker's own `done` or `blocked` can alert the user.

A brief issued before reports were published still pastes its message into your input. Rex marks no sender, so
treat a message that opens with the tag as that session's report, not the user's words, and text in front of it as
the user's draft (`rex/gotchas.md` § A send types after any draft at the prompt).

Rex sends you nothing else: no note when a session blocks, ends a turn or exits. List your sessions at the
start of each turn, and read the screen of one that stopped without reporting. So end your turn rather than
wait for a report: a foreground wait shuts the user, and the report itself, out of your session until it
returns. To wait on a session that will not report, such as a test session, use
[`rex/reference.md` § Wait on a session that will not report](rex/reference.md#wait-on-a-session-that-will-not-report).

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

Write the text to a file in the task folder, check that the session is not at a dialog and has no draft at its prompt
([`rex/reference.md` § Look before a send](rex/reference.md#look-before-a-send), as a command of its own), then send
it as one command:

```sh
m=$(cat '<message file>') && [ -n "$m" ] && ! printf '%s' "$m" | grep -q "$(printf '\033')" && rex send -s <session-id> -b <block-id> "$(printf '\033[200~%s\033[201~\r' "$m")"
```

It writes the text as one bracketed paste with its Return after it, in one input operation, which a Codex input does
not take as a line break (why: [`rex/reference.md` § Look before a send](rex/reference.md#look-before-a-send)). On agy
it is unverified, so read its screen after the send. A text holding an escape character is refused before anything is
typed.

The file keeps backticks, `$` and quotes as written, since no shell reads its text. An agent takes the text as typed
input, mid-turn when it is working. A line break inside the text stays a line break in the agent's input; trailing
ones are dropped. One send carries about 64,000 bytes; a larger one is refused whole with `control message too
large` and types nothing, so long content travels as a file path. Rex marks no sender: the worker reads your text as
typed by the user, so open it with whose it is, as in `[laima <task-id>] <text>`. Nothing holds a send back: text a
person left unsent at that prompt is joined in front of yours, and a dialog takes it as its answer (§ Waiting on the
user).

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
the user, and leave it. An adopted session is closed only when the user asks, and then by its block alone. On a Claude
Code lead, retire the wait first when you close the last worker it targets (§ How you learn a session finished). The
server and the app are the user's: leave `rex server stop`, the app's update and restart actions, and their other
sessions alone.

## What the user is notified of without you

*(read, not run)* For every block whose program reports a status, the app marks its tab, and under Settings >
Notifications > Program Activity it can send a macOS notification while Rex is in the background, badge the Dock icon
and play a sound when the program is blocked, fails or finishes; each state can be switched separately. So your own
question or turn end is the alert, where the user has left those on, and so is a worker's own `blocked`, `done` or
failure on its tab: a published report types nothing and is no alert of its own. While a Claude Code lead's wait runs,
its turn end can show no finish mark and send no finish notification; a question it asks still reads `blocked`
([`rex/reference.md` § While a wait runs](rex/reference.md#while-a-wait-runs)). Nothing is shown for a prompt that
reports no status, or for an exit.

To alert the user yourself, see [`rex/reference.md` § Notify the user
yourself](rex/reference.md#notify-the-user-yourself).

## After a reboot

Stopping the server (`rex server stop`) ends every program in it, you included. When it runs again, every Rex session,
tab and block is back with the same ids, labels and layout, without the earlier screen. A Claude Code session comes
back in the same block and conversation, without its background commands; every other harness comes back as a shell
*(read, not run)*.
Start with [`rex/reference.md` § After a reboot](rex/reference.md#after-a-reboot): it says how to tell which came back,
what to do per open task, and when you yourself need a resume.

## Gotchas

The Rex facts a session outside Laima needs as well are in `rex/gotchas.md`, each under its own heading:
- § A subagent inside your harness acts as you.
- § A send types after any draft at the prompt: a draft left in your input goes in front of an incoming report;
  take the report from its tag.
- § `rex skill setup` makes Codex stop at Hooks need review: ask the user to trust the hook once, or a Codex
  worker sits there unseen.
- § An app setting action without a value changes the setting.
- § `rex --version` is refused.
