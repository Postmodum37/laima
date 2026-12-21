# Rex adapter

Version checked: rex 1.0.1 (API revision 31) with Rex for Mac 1.0.0 (2275)

Release notes: the `#changelog` channel of the Rex Discord, which the community MCP server also serves (https://www.superlogical.com/rex/docs/community/community-mcp.md); docs index https://www.superlogical.com/rex/docs.md

Tool guide: `rex skill show`; `rex api list` and `rex api describe <method>` for what the connected server can do

A Rex session holds windows (tabs) and blocks (panes). Get your address with `rex whoami --json`. Pass `-s` and `-b`
for [other-session blocks](rex/gotchas.md#a-block-outside-your-own-rex-session-needs--s). Outside Rex terminals, see
[CLI path](rex/gotchas.md#outside-rexs-terminals-rex-is-not-on-the-path).

## Start a task session

A task's workers share one Rex session named `<subject>` (task id without date, <=128 chars; add a numeric suffix if
taken in `rex ls --json`), with each tab named for its role.

First worker:

```sh
rex new <subject> --window <tab> -c <folder> --interactive --keep-open --json -- <harness argv>
```

Record `.session_id` (`S`) and `.initial_windows[0].block_ids[0]` (`B`). Additional workers/resumes reuse the task's
surviving `S` (verify in `rex ls --json`, else use `rex new`):

```sh
rex window new -s <S> <tab> --focus=false -c <folder> --interactive --keep-open --json -- <harness argv>
```

Tag every launched block and record both `S` and `B` on the Timeline:

```sh
rex block rename -s <S> <B> "laima task=<task-id> <role>"
```

- Prepend `Keep the Rex session name <subject>.` to the initial/resume prompt (a Rex start hook can rename the shared
  sidebar entry; hook compliance unverified).
- `--interactive` loads shell PATH; `--keep-open` preserves label and screen on exit. Block labels cap at 128 chars.
- To adopt a user block, inspect without label filter, tag `laima task=<task-id> adopted`, and record as adopted.

## See all sessions

```sh
for s in $(rex ls --json | jq -r '.sessions[].session_id'); do
  rex block ls -s "$s" --json | jq -r --arg s "$s" '.blocks[]
    | select(.label | startswith("laima task=")) | [$s, .block_id, .label] | @tsv'
done
# one task: select(.label | test("^laima task=<task-id>( |$)"))
rex block call -s <session-id> -b <block-id> program_status | jq -c '.records[] | {id, state, kind, msg, updated_at}'
rex block call -s <session-id> -b <block-id> process | jq -c '{last_exit, pid: .foreground.pid, foreground: .foreground.argv0}'
```

The coordinating block is labelled `laima primary`. When checking session ownership, look for that label first (same
loop, `select(.label == "laima primary")`). If no live block has it and the vault is yours, take it with `rex block
rename -s <S> <B> "laima primary"` on your own block; on handover, rename the old one *(read, not run)*.

Root status has empty/absent `id`; `process.last_exit` shows exit while `--keep-open` keeps the block readable. Verify
`rex ls --json` before treating a failed listing as gone.

## Waiting on the user

Read the screen and apply `AGENTS.md` § Authority. Claude Code reports root `blocked` for trust/permission/questions
(resume account dialog can omit it); Codex uses `blocked` for `request_user_input` and `startup/trust` for trust
(`/model` picker can stay `idle`).

For an authorized choice, verify highlight on screen, move with `rex send-key -s <S> -b <B> up`/`down`, re-capture,
then `enter` (at Claude Code questions, `down` can submit—use a visible shortcut or ask the user). For a typed-answer
row, bracketed-paste without Return (`'` escaped as `'\''`), verify on screen, then send `enter`:

```sh
rex send -s <session-id> -b <block-id> "$(printf '\033[200~%s\033[201~' '<answer>')"
```

## How you learn a session finished

- **Local Codex recipient:** write `<report file>`, then [queue the short report](../harnesses/codex.md#how-a-worker-reports-back).
- **Claude Code, agy or OMP recipient:** write `<report file>`, capture the recipient block (`rex capture`), and if the
  main prompt is idle and clear (no user draft, dialog or picker) send the short report via § Message a session's
  bracketed paste; if occupied or blocked, leave `<report file>` and stop.

Any terminal paste types into input — return any preceding user text
(`rex/gotchas.md` § A send types after any draft at the prompt). End your turn while waiting. Non-reporting wait:
[`rex/reference.md`](rex/reference.md#wait-on-a-session-that-will-not-report).

## What you are not told

Inspect unreported stops on your next turn by listing workers and capturing stale blocks.

## Read a session

`rex capture -s <session-id> -b <block-id> --trim | grep -v '^$'` (Claude/Codex alternate screen holds only visible
24×80 when unopened; shell scrollback needs `| tail -n <lines>`). Full details live in the worker's report file.

## Message a session

Prefer the Codex queue when the recipient is Codex. For a terminal prompt send, verify `program_status` (pause on
`blocked`) and capture a clear main prompt with no dialog, picker or draft, then send bracketed paste + CR as one
operation (limit ~64 KB; tag with `[laima <task-id>] <text>` or `[report <task-id> <slug>] ...`; unverified on
agy — re-read screen):

```sh
[ -n "$m" ] && ! printf '%s' "$m" | grep -q "$(printf '\033')" && rex send -s <session-id> -b <block-id> "$(printf '\033[200~%s\033[201~\r' "$m")"
```

## Close a session

```sh
rex block close -s <session-id> <block-id>
rex block ls -s <session-id> --json
```

Close only recorded launched blocks (never `adopted` unless requested; leave unrecorded tagged blocks and tell the
user). Run `rex kill <session-id>` on a Laima-created session only once `blocks` is confirmed empty, and retire any
remaining wait.

## What the user is notified of without you

*(read, not run)* Rex marks tabs on `blocked`, `done` and failure; published reports trigger no alert by themselves. A
Claude Code lead holding an active wait can still show `working` and skip finish alerts. Manual alert:
[`rex/reference.md`](rex/reference.md#notify-the-user-yourself).

## After a reboot

`rex server stop` ends all programs; on restart, sessions/tabs/blocks return with the same ids. Claude Code resumes its
conversation without background commands; other harnesses return as shells *(read, not run)*. Recover via
[`rex/reference.md`](rex/reference.md#after-a-reboot).

## Gotchas

See [`rex/gotchas.md`](rex/gotchas.md).
