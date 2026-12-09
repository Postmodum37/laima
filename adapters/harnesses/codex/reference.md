# Codex reference: cold-path details

Cold-path commands and extended internals linked from [`codex.md`](../codex.md).

## Disambiguating multiple rollouts

When `lsof -p <pid> | grep -o 'rollout-.*\.jsonl'` lists several distinct rollout files, the PID alone cannot identify
the main session. For a Herdr terminal you own:

1. Read the screen (`Herdr adapter` § Read a session) and confirm the main Codex view is at an idle prompt with empty
   input and no dialog (`Herdr companion skill` § Agent launch: permissions and plan).
2. Enter `/status` as a slash command and record `codex:<id>` from the `Session` UUID in the resulting panel.
3. If you cannot establish the id safely, leave it pending in the task record and check later.

## Idle daemon client

For the idle check in § How a worker reports back, verify the client is connected to the queue's daemon at launch
and recheck the connection at handoff. On macOS, `lsof -nP -a -p <foreground-pid> -U` shows the peer address.
Match it in `lsof -nP -U` to the process serving the resolved socket from `codex app-server daemon version`.
Give the worker that socket, the pin and its rollout path. Read the latest completed turn's public final and start:

```sh
jq -nec 'last(inputs | select(.type == "event_msg" and .payload.type == "task_complete") | .payload | {started_at, last_agent_message})' '<pinned rollout>'
```

Match `last_agent_message` to the latest distinctive lead reply in the idle main view after binding. Use that
record's `started_at` (Unix seconds) below. Hold if either field is missing or the match is ambiguous.

Where Python has `websockets.sync`, give the worker that interpreter's path. This lookup rules out inheritance
when every other loaded thread predates the matched turn. Include the lead's own subagents as possible forks.
Any error or possible fork leaves the wake pending.

```sh
'<checked python>' - '<verified socket>' '<pinned UUID>' '<matched turn start>' <<'PY'
import json
import sys
from websockets.sync.client import unix_connect

socket, pin, start_text = sys.argv[1:]
start = int(start_text)
with unix_connect(socket, uri="ws://localhost/", open_timeout=3) as ws:
    def request(method, params):
        ws.send(json.dumps(dict(id=1, method=method, params=params)))
        while True:
            response = json.loads(ws.recv(timeout=3))
            if response.get("id") == 1:
                return response["result"]

    request("initialize", {"clientInfo": {"name": "return-check", "version": "1"}})
    ws.send(json.dumps({"method": "initialized"}))
    loaded = []
    cursor = None
    while True:
        page = request("thread/loaded/list", {"cursor": cursor})
        loaded.extend(page["data"])
        cursor = page["nextCursor"]
        if cursor is None:
            break
    if pin not in loaded:
        sys.exit("Hold: pinned thread is absent")
    for tid in loaded:
        thread = request("thread/read", {"threadId": tid, "includeTurns": False})["thread"]
        if thread["id"] != tid or thread["status"]["type"] not in ("idle", "active"):
            sys.exit("Hold: thread state changed")
        if tid != pin and thread["createdAt"] >= start:
            sys.exit("Hold: another loaded thread could show this turn")
    print("Pinned thread present. Other loaded threads predate this turn.")
PY
```

## Folders worked in (for set-up)

The first line of each session file under `~/.codex/sessions` is its `session_meta`, with the folder in `payload.cwd`;
lines after it hold the conversation and stay unread. Sessions started by a subagent carry an object with a `subagent`
key in `payload.source` (`thread_source` is `subagent` or `guardian_review`) and are filtered out. Sessions per folder
over the last 30 days:

```sh
[ -d ~/.codex/sessions ] && find ~/.codex/sessions -name '*.jsonl' -mtime -30 -exec sh -c 'for f; do head -n1 "$f"; done' sh {} + \
  | jq -rR 'fromjson? | select((.payload.source|type) != "object" or .payload.source.subagent == null)
      | .payload.cwd // empty' | sort | uniq -c | sort -rn
```

## Question picker

- `request_user_input_async` returns `{"accepted":true}` at once — a receipt, not an answer. Collapsed, its picker
  shows `? 1 question` and `⇧← to answer` above the main prompt; the countdown beside it (`· 16s`) runs out without
  removing the question.
- Codex CLI 0.173.0 drops every unanswered question when the turn ends (completed or interrupted) and when a message
  is submitted at the main prompt, a multiplexer's report included. It leaves a static copy in the transcript and
  moves only a typed, unsent answer into the input (`tui/src/bottom_pane/async_questions/state.rs`,
  `tui/src/chatwidget/input_submission.rs`).
- An answer given in the picker arrives as `<send_user_message_question_reply>` with the question and choice.
- Because the picker lasts only as long as the turn it opens in, write the ask into the record, open the picker, then
  do independent work in the same turn, reporting progress and other results as commentary (a final answer sent only
  to deliver another result closes the picker before the user can use it). Any wait for the answer is yours to choose
  and bound; `clock.sleep` ends early on new input. End the turn once that work finishes (or sooner if the user asks
  to stop).
- The synchronous `request_user_input` resolves itself with no answer after a countdown in Default mode *(read, not
  run)*, so it holds a decision no better.

## As Laima's own session (background)

Codex's built-in instructions are developer messages; the root `AGENTS.md` reaches it as a user message and
`persona.md` as a read file, so on conflict Codex's built-in instructions win. Those built-in instructions ask for a
plain professional tone, no unsolicited recommendations, no contrasts, and a self-contained final answer, pushing it
to run tasks straight through without stopping.

Without `.codex/config.toml`, replies become dense lists with links and no recommendations, tasks close and release
workers as soon as a report arrives before the user sees the result, the lead duplicates a launched worker's reads and
tests while waiting in-turn, and Codex memories get searched and quoted ahead of the vault.

The repository ships [`.codex/config.toml`](../../../.codex/config.toml) with `personality = "none"` and a short
`developer_instructions` bootstrap pointing to `AGENTS.md`, `persona.md` and the vault. Running
`codex debug prompt-input x` confirms it omits the `# Personality` heading and places the Laima bootstrap in the
developer prompt. Even with project config, Codex can still produce bold-led lists or ask decisions in prose; use the
native picker when available and prose when unavailable.

## Own session's window

A profile applies only when the session starts with `-p <name>`: Codex CLI 0.173.0 has no setting that selects one by
default and refuses the old `profile = "<name>"` key (`core/src/config/mod.rs`) *(read, not run)*. A plain `codex` in
a shell therefore runs on the base config and the model's default window, even when its model is the one the profile
sets.

To check the usable window your running session actually received, read its own transcript via `CODEX_THREAD_ID`:

```sh
find ~/.codex/sessions -name "rollout-*-$CODEX_THREAD_ID.jsonl" \
  -exec jq -r 'select(.payload.type == "task_started") | .payload.model_context_window' {} + | tail -n1
```

When `local/Laima/setup.md` names a launch or window for your model, compare the two on your first turn and follow
`setup.md` on a mismatch.

## Rex input paste timing

Under Rex, `rex send` followed immediately by `send-key enter` can leave the text unsent in Codex's input, at its
prompt and during a turn: Codex reads the fast unmarked input as a paste and takes the Enter as a line break. A
2026-12-07 review on Codex 0.174.0 saw it in 5 of 5 trials from 46 to 1,280 characters. Text appears as typed, or from
~1,000 characters as `[Pasted Content <n> chars]`, counting the absorbed Enter; text taller than the input box shows its
trailing lines under `↑`.

A bracketed paste with its Return after it, in one `rex send`, submits at once: Rex's § Message a session sends that
way, and so does a brief issued before reports were published as files (`Rex adapter`). One more Enter later also
submits a stuck text, but a look that decides from the screen whether to press it can miss a long text or press it on
someone else's draft. Into a working Codex worker, a plain send can sit above `tab to queue message`, where one more
Enter sends it.
