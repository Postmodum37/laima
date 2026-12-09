# Rex adapter

Version checked: rex 1.0.1 (API revision 31) with Rex for Mac 1.0.0 (2275)

Release notes: the `#changelog` channel of the Rex Discord, which the community MCP server also serves (https://www.superlogical.com/rex/docs/community/community-mcp.md); docs index https://www.superlogical.com/rex/docs.md

Tool guide: `rex skill show`; `rex api list` and `rex api describe <method>` for what the connected server can do

A Rex session is a sidebar entry holding windows (tabs) and blocks (panes). A Laima session is an agent in a block.
Get your address with `rex whoami --json`. Use both ids for
[commands targeting a block in another session](rex/gotchas.md#a-block-outside-your-own-rex-session-needs--s).
Outside Rex, see [the path to the Rex CLI](rex/gotchas.md#outside-rexs-terminals-rex-is-not-on-the-path).

## Start a task session

A task's workers share one Rex session. For the name in `launch` step 4, use just `<subject>` (the task id without its
date, up to 128 characters) for the Rex sidebar. Name each worker's tab for its role, adding the harness when needed.
Use the next free numeric suffix for a tab-name collision.

For the first worker, check the label in `rex ls --json`. If another session uses it, choose the next free suffix
as in `launch` step 4 and use that actual label in the command and prompt. Create the session and name its first tab.

```sh
rex new <subject> --window <tab> -c <folder> --interactive --keep-open --json -- <harness argv>
```

Record `.session_id` as `S` and `.initial_windows[0].block_ids[0]` as the worker's block `B`.

For another worker or a resume, take the id of the Laima-created Rex session for this task from its record.
Confirm that id in `rex ls --json`. If older launches left several such sessions, use the most recent surviving
one. With no such session, use the first-worker command. If the lookup or creation result is unclear, inspect
before retrying.

```sh
rex window new -s <S> <tab> --focus=false -c <folder> --interactive --keep-open --json -- <harness argv>
```

The added tab returns `.block_ids[0]` for its new `B`. Use the same `S`. For either launch, tag the block and
record both ids on the worker's Timeline line:

```sh
rex block rename -s <S> <B> "laima task=<task-id> <role>"
```

- In the initial prompt argument, include the literal line `Keep the Rex session name <subject>.` with the actual
  label before the brief instruction. A Rex start hook can prompt a worker to rename the shared sidebar entry.
  Include the line in a resume prompt or the first free-text instruction after a deferred or typed-only start.
  Check the sidebar and tab labels at startup. Hook handling of this line on startup and resume is unverified.
- `<harness argv>` comes from harness adapter § Launch with a brief. It travels as arguments.
- `--interactive` loads interactive shell startup files. A harness on that PATH can show `command not found`
  without this flag even though launch returned ids. `--keep-open` preserves the block label and screen on exit.
- A block has one label of at most 128 characters.
- To adopt a session, omit the label filter in § See all sessions, then read the block's screen. Use that
  section's process command for the foreground PID. Tag the block with `laima task=<task-id> adopted` and record
  it as adopted (`launch` § Adopt a session the user started).

## See all sessions

```sh
for s in $(rex ls --json | jq -r '.sessions[].session_id'); do
  rex block ls -s "$s" --json | jq -r --arg s "$s" '.blocks[]
    | select(.label | startswith("laima task=")) | [$s, .block_id, .label] | @tsv'
done
# one task's: select(.label | test("^laima task=<task-id>( |$)"))
rex block call -s <session-id> -b <block-id> program_status | jq -c '.records[] | {id, state, kind, msg, updated_at}'
rex block call -s <session-id> -b <block-id> process | jq -c '{last_exit, pid: .foreground.pid, foreground: .foreground.argv0}'
```

Each tagged row is one worker. Siblings share the session id and have their own block ids. The root status record
has an empty or absent `id`. `process.last_exit` can show an exit while the keep-open block remains readable.
A successful listing without a tracked block shows it is gone. If a listing fails, check `rex ls --json` for the
session before treating it as gone.

## Waiting on the user

Read the screen for the dialog and apply root `AGENTS.md` § Authority. Claude Code reports root `blocked` for
trust, Bash permission and question dialogs. Its resume account dialog can appear without a blocked root. Codex
uses root `blocked` for `request_user_input` and `startup/trust` for folder trust. Its `/model` picker can leave
the root `idle`.

For an authorized choice, read the selection. Where arrows only move the highlight, use
`rex send-key -s <session-id> -b <block-id> up` or `down`, then capture again before sending `enter`.
At a Claude Code question, `down` can submit the current choice. Use a visible shortcut if the dialog offers one,
or ask the user to select when you cannot safely reach the intended choice.
At a Claude Code question with a typed-answer row, an authorized paste from the option list enters that row.
Paste without Return. In the quoted answer, write any apostrophe as `'\''`.

```sh
rex send -s <session-id> -b <block-id> "$(printf '\033[200~%s\033[201~' '<answer>')"
```

Check the typed answer on screen before confirming with `rex send-key -s <session-id> -b <block-id> enter`.

## How you learn a session finished

From the worker's own report, published as a file in the task folder, so that nothing is typed into your input and
a draft or dialog there stays as it is. Copy this block into the brief whole, in place of `launch` § The brief item
8's block, with `<report file>`, `<task folder>`, `<message stem>` (`message-` and the brief's stem from `launch` step
3, as in `message-builder-2`), task id and role written out. Quote each `'` in a shell path as `'\''`.
Fill the delivery line for the **recipient** before issuing the brief:

- Local Codex terminal: insert [Codex § How a worker reports back](../harnesses/codex.md#how-a-worker-reports-back)'s
  queue command with the recipient UUID and the **final** message file. On wake collect the numbered file (`launch`
  step 7); a queued copy after collection is the same handoff, not another action.
- Claude Code or agy: arm the recipient's background wait below and use “The recipient's wait wakes on publication.”
  Give a worker receiving peer reports the wait command as well as the expected path.
- Without a reachable queue or waking wait, tell the user before launch that automatic intake is unavailable in this
  pairing. Publication alone is recovery. Do not silently substitute a paste, app alert or next-turn collection.

```
When you are done, blocked, or need a decision: first write your full report to <report file>
(add to the file when it exists). Then publish the message below as a file of its own in <task folder>;
it is read from there, and nothing is typed into anyone's session. Number each new handoff from r1:
the first is <message stem>-r1.md, the next r2, and so on. For each handoff, write the message with your
file tool, not through a shell, to <task folder>/<message stem>-r<n>.md.tmp, then publish it as a
command of its own:
    [ ! -e '<task folder>/<message stem>-r<n>.md' ] && mv '<task folder>/<message stem>-r<n>.md.tmp' '<task folder>/<message stem>-r<n>.md'
An existing final file for this handoff counts as published. On recovery, do not repeat its wake unless you know
it was never sent. If the file holds an earlier handoff, use the next number for the new one.
If the rename fails, check the two paths before retrying. Without the final file, record the error and stop.
After publication: <delivery line>. On error or uncertain submission, record it in the full report; do not resend.
The message:
    [report <task-id> <role>] done | blocked | question
    <what you did or found, in at most five lines>
    Evidence: <commands and results; change location; absolute report path; this message's numbered filename>
    Needs: <the decision or input you need, or "nothing">
Publish one message per handoff, complete in itself, and no progress updates. Start no other agent
sessions; the subagents of your own harness, such as a review skill's, are not sessions.
```

For a background wait, use the receiving session's own harness tool so its completion starts a turn there.

Use the script's full path and your full block id (from `$REX_BLOCK`), with one `receipt=<path>` per outstanding
brief's next receipt (`launch` § Collect published reports). Quote both paths as above and sort the receipt paths
for comparison. Reconcile after launch, intake, turn start and compaction.

```sh
'<Laima folder>/adapters/multiplexers/rex/scripts/worker-wait' <your block id> 'receipt=<path>' ...
```

Check `ps -axww -o pid=,command=` for a Bash command starting with that exact script path and your block id.
Keep one wait with the current targets. For a changed target list or duplicate waits, send `kill -TERM <pid>` to
each verified wait of yours and confirm it exited before replacing it. If a possible wait cannot be verified,
leave it in place and defer replacement. Start with Claude Code's Bash tool (`run_in_background: true`) or agy's
shell tool (short `WaitMsBeforeAsync`; let the turn finish normally, since an interrupted turn does not wake).
If the last target is dropped, settled or released, retire the wait. It checks at entry and every 15 seconds.
When it exits and starts a turn, collect the files and rearm for the remaining targets.

A brief issued with a send block still types its tagged report into the lead's input. Treat text before the tag as
the user's draft (`rex/gotchas.md` § A send types after any draft at the prompt). If you give the worker a new
report block, record the recipient and full report and message paths on the Timeline and use that route from then on.

End your turn or continue working while the report is outstanding. For a test session that will not report, use
[`rex/reference.md` § Wait on a session that will not report](rex/reference.md#wait-on-a-session-that-will-not-report).

## What you are not told

Inspect unreported stops on your next turn. List workers and read the screen of one that stopped or looks stale.

## Read a session

`rex capture -s <session-id> -b <block-id> --trim | grep -v '^$'` prints the screen. Claude Code and Codex draw
on the alternate screen, which has no scrollback, so a capture holds only what the harness shows now: 24 lines
of 80 columns in a block the user has not opened. What scrolled away is in the worker's report file. Where a
program does leave scrollback, such as a shell, `capture` prints all of it and has no line count: keep the end
with `tail -n <lines>`.

## Message a session

For an addressed message to local Codex use [its queue](../harnesses/codex.md#how-a-worker-reports-back).
For a Claude Code or agy recipient use its waking wait for the **first** question, instruction or blocker as well as
an answer or report. In each receiving brief assign a distinct next message path per sender and recipient; have it
arm the wait above before going idle, read the short message when woken and rearm for the next expected number.
Give the sender the matching publish command. A file with no armed recipient is not this route.

For a task-owned prompt with no concurrent human input, a terminal send is also possible. Check `program_status`
(§ See all sessions) and pause on root `blocked`. Read `rex capture --trim` with the target
ids (§ Read a session) even when there is no root record. Send only at the intended harness's clear main prompt,
with no dialog, picker, user activity or draft. If the capture is ambiguous, leave input alone. For a clear
prompt, write the text to a file in the task folder and send it as one command:

```sh
m=$(cat '<message file>') && [ -n "$m" ] && ! printf '%s' "$m" | grep -q "$(printf '\033')" && rex send -s <session-id> -b <block-id> "$(printf '\033[200~%s\033[201~\r' "$m")"
```

One input operation sends the bracketed paste and its Return, so Codex submits it. On agy this is unverified,
so read its screen after the send. The command refuses text containing an escape character.

The file's text arrives as typed input, including mid-turn, with internal line breaks preserved and trailing
ones dropped. Long content travels as a file path: a send over about 64,000 bytes fails with `control message too
large`. Identify yourself with `[laima <task-id>] <text>` because Rex marks no sender. Rex sends into drafts and
dialogs too (§ Waiting on the user).

## Close a session

```sh
rex block close -s <session-id> <block-id>
rex block ls -s <session-id> --json
```

Closing a worker's block ends its program and removes the tab if the tab has no other blocks. Check the full block
listing for surviving siblings, including any untagged blocks. Only if the listing succeeds and shows an empty
`blocks` array, run `rex kill <session-id>` on a Laima-created Rex session. If Rex reports that the session is
gone, cleanup is complete.

Close only the launched block whose ids the task record holds, with your label and no `adopted`. Tell the user
about a tagged block with no record and leave it. Close an adopted session only at the user's request, by its
block alone. If closing ends the last receipt expectation, retire the wait (§ How you learn a session finished).
The user controls the server, app and their own sessions.

## What the user is notified of without you

*(read, not run)* The app marks tabs for reported `blocked`, `done` and failure states. Settings > Notifications >
Program Activity controls macOS notifications while Rex is in the background, Dock badges and sounds. A published
report triggers no app alert by itself. A Claude Code lead with an active wait can still show `working` after replying
and send no finish notification. Its questions still show `blocked`. Prompts without status and exits have no mark.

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

See [`rex/gotchas.md`](rex/gotchas.md) for known Rex behavior when these commands or hooks surprise you.
