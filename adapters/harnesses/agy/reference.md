# Antigravity CLI reference: cold-path details

Cold-path commands and extended notes linked from [`agy.md`](../agy.md).

## Folders worked in (for set-up)

`~/.gemini/antigravity-cli/history.jsonl` has one line per prompt typed at the session's prompt, with its folder in
`workspace` and the time in `timestamp` (milliseconds). A first turn given with `-i` or `-p` makes no line, and a
slash command has `"type": "slash_command"`. Its `display` field holds the prompt's text, so select only the folder.
The keys of `cache/last_conversations.json` add every folder a session ran in, without a count. Prompts per folder
over the last 30 days:

```sh
jq -rR 'fromjson? | select(.timestamp > (now-30*86400)*1000 and .type != "slash_command") | .workspace // empty' ~/.gemini/antigravity-cli/history.jsonl | sort | uniq -c | sort -rn
```

## Usage details and session spend

- **Plan groups and quota:** models share limits by group. On a Google AI Pro plan, one group holds the Gemini models
  (the Orchestrator's included), one holds the other providers' models `agy` offers, each with a weekly and a
  five-hour window, and one model has a weekly group of its own. Quota is spent in proportion to the list-price cost
  of the tokens, so a higher effort uses it faster.
- **Window reset time:** `reset_time` (UTC) is the first use in the window plus the window; on a bucket not used yet
  it is only now plus the window, so it says nothing there.
- **Per-session spend:** what one session spent is in its transcript (`agy.md` § Transcripts), where each
  `PLANNER_RESPONSE` line is one model call; this sums them per model:

  ```sh
  jq -s -c 'map(select(.type == "PLANNER_RESPONSE")) | group_by(.model)[] | {model: .[0].model, calls: length,
    input: (map(.input_tokens) | add), cache_read: (map(.cache_read_tokens) | add),
    output: (map(.output_tokens) | add)}' \
    ~/.gemini/antigravity-cli/brain/<session-id>/.system_generated/logs/transcript.jsonl
  ```

## Extended gotchas

- **Cross-multiplexer status and OSC 7501:** under Rex and Herdr, status comes from `agy` itself (app `antigravity`):
  `working` in a turn, `done` at its end (Rex with the last reply as the message). Under Orca, status comes from
  Orca's managed hooks as `agentType` and `programStatus`
  ([Orca § See all sessions](../../multiplexers/orca.md#see-all-sessions)). `agy` also reports state to terminals by
  OSC 7501 *(read, not run)*. What its question dialog and permission prompts look like is not known: read the screen
  when it shows `blocked`.
- **Consumer Google AI plan terms:** Google's FAQ says that wrapping `agy`, headless mode included, inside a
  third-party coding agent is not supported, and its terms allow suspension for third-party access
  (https://antigravity.google/docs/faq). Laima runs `agy` as its own interactive session in a terminal, as she runs
  the other harnesses, and the one non-interactive call she makes is `agy usage`, which starts no conversation or
  model turn; whether to use `agy` on such a plan is the user's decision.
- **10 s `WaitMsBeforeAsync` and SIGKILL on background tasks:** `agy`'s shell tool waits at most 10 s for a command
  (`WaitMsBeforeAsync`, 500 to 10000 ms), then turns it into a background task and ends the call; the task's result
  arrives later as a message. Pressing Esc during the call, or running `manage_task kill` on a task, ends the command
  with SIGKILL so its traps do not run. Escaping a turn leaves a background task running, and a task that finishes
  after an interrupted turn starts no turn: its message waits for the next input. Seen under Herdr; the Herdr
  companion skill's `scripts/child-run` stops its child after such a SIGKILL.
