# Pi adapter

Version checked: pi 1.11.0

Release notes: https://github.com/earendil-works/pi/blob/main/packages/coding-agent/CHANGELOG.md

Tool guide: `pi --help`, and the `docs/` folder of the installed version (its path is in the session's system prompt)

For pi (`pi`) under Herdr. OMP is a fork of pi with its own flags, folders and config, so neither adapter holds for the
other. `<agent dir>` is `~/.pi/agent` unless
`PI_CODING_AGENT_DIR` or `--agent-dir` names another. *(read, not run)* marks facts not live-verified.

Tools: `read`, `bash`, `edit` and `write`; no subagents, web search, plan mode, approvals or sandbox.
Brief limits are unenforced.

## Launch with a brief

```sh
pi -a --session-id <uuid> --model <provider>/<id> --thinking <level> \
  "Read <absolute brief path> by itself as your first lookup, then carry it out."
```

- `-a` trusts the folder for this run, so its `.pi/` settings, extensions and skills load without a prompt, also over a
  saved "do not trust" *(that part read, not run)*; whom to trust is in Laima's `AGENTS.md` § Authority.
- Omit `@` before the brief path: `@file` puts the file's text in the prompt.
- **Exact model id:** copy `<provider>/<id>` from `pi --list-models <search>`. A shortened id silently runs a close match;
  one that matches nothing is sent as given and ends in `error`. Without `--model`, pi runs the user's default model,
  also when another pi starts it.
- **Read back model and effort** from the footer, `(<provider>) <model> • <effort>`. An unknown `--thinking` value runs
  at the user's default effort, its warning hidden until exit; a level the model lacks moves to one it has (levels:
  `off`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`;
  [effort rules](../../docs/model-routing.md#cross-harness-effort-translation)). If the user named an
  effort you have not seen this model take, launch without the prompt, check the footer at `idle`, then `hc send` it.
- `-p` answers and exits; close its stdin (`</dev/null`) outside a terminal. Unlike interactive pi it reports no
  status, so under Herdr wrap it with `adapters/multiplexers/herdr/scripts/report-working pi -- pi -p ...`.
- **Claude on the `anthropic` provider needs an API key** *(read, not run)*. With a Claude subscription sign-in pi
  presents itself as Claude Code
  ([source](https://github.com/earendil-works/pi/blob/v1.11.0/packages/ai/src/api/anthropic-messages.ts)), and Anthropic
  prohibits third-party tools that misrepresent their identity
  ([article](https://support.claude.com/en/articles/13189465-log-in-to-your-claude-account)). Run Claude subscription
  work in Claude Code.
- Keep the user's agent dir and extensions: another `--agent-dir` drops their sign-ins and any extension their company
  manages, and `--no-extensions` drops the latter *(read, not run)*.

## Instruction files it loads

The startup screen lists them under `[Context]` and `[Skills]`; the full text is in the transcript's first `system`
message.

- **Instructions:** one file each from the agent dir, the working folder and every folder above it, past the repo root.
  In one folder `AGENTS.override.md` wins over `AGENTS.md`, and that over `CLAUDE.md`. `.claude/CLAUDE.md`,
  `~/.claude/` and files in subfolders are not loaded, and `@` imports stay literal: name required ones in the brief.
- **Skills:** `<agent dir>/skills` and `~/.agents/skills`; with trust also `.agents/skills` from the working folder up
  to the repo root (outside a repo, every folder above) and the working folder's `.pi/skills`. Not `.claude/skills`.

## Session id

Generate a lowercase UUID (`uuidgen | tr 'A-Z' 'a-z'`), pass `--session-id <uuid>` and record `pi:<uuid>`. The worker's
own shell has it as `$PI_SESSION_ID`. For a session the user started, type `/session` at its idle prompt (§ Gotchas).

## Resume from a session id

```sh
pi -a --session <session-id> --model <provider>/<id> --thinking <level> "<what changed and what is wanted now>"
```

Run it in the original folder. From another folder pi asks `Fork this session into current directory? [y/N]` with no
status, and `-p` exits 0 having done nothing; recreate a deleted folder at its old path first. Use `--session`, not
`--session-id`, which in the wrong folder starts an empty session under the same id. Without model flags a resumed
session keeps its own.

## End a session

At `done` or `idle` with an empty prompt, run `hc keys <addr> ctrl+d`, then confirm `state: finished`. It exits 0 and
prints the resume command. A session ended by `hc kill` can be resumed too.

## Transcripts

`<agent dir>/sessions/<folder slug>/<UTC timestamp>_<session id>.jsonl`, written from the first message on (line 1 holds
`id` and `cwd`). What really ran, and the tokens summed over every call (cached context counts again each time):

```sh
f=$(find "${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}/sessions" -name '*_<session-id>.jsonl')
jq -s '{ran: (map(.message // . | select(.provider and .model)
    | "\(.provider)/\(.model) \(.thinkingLevel // "")") | unique),
  tokens: (map((.message.usage // .usage).totalTokens // 0) | add),
  cost: (map((.message.usage // .usage).cost.total // 0) | add)}' "$f"
```

**Folders worked in** (`set-up`), last 30 days:

```sh
find "${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}/sessions" -name '*.jsonl' -mtime -30 \
  -exec sh -c 'for f; do head -n1 "$f"; done' sh {} + 2>/dev/null \
  | jq -rR 'fromjson? | .cwd // empty' | sort | uniq -c | sort -rn
```

## How a worker reports back

Runs unasked: `hc send` works from its `bash`. As a recipient, a message starts a turn when pi is idle; mid-turn it
arrives once the running tool calls return. A background command (`cmd &`) does not wake pi when it ends, so have
children report with `hc send`.

## Remaining usage

No quota command. The footer and § Transcripts give a session's tokens and cost; the provider shows the balance.

## Gotchas

- **Signed-out provider:** pi shows `No API key found`, stays `idle` and drops the brief. Check first with
  `pi auth check --provider <id> --no-refresh` (`ready`, `not_ready` or `invalid`, no secret). `--credentials` and the
  `print-*` subcommands print secrets *(read, not run)*.
- **Slash commands** sent with `hc send` arrive as chat text. Type them: `hc keys <addr> / c o m p a c t enter`.
- **Compaction** runs by itself near the context limit, also mid-turn, and work continues; instruction files stay
  loaded. `/compact` on a short session ends in `error` (`session too small`), which is harmless.
- **As Laima:** use pi for workers. It has no background waits: a long command holds the turn, and messages wait for it.
  Plain `pi` in the clone loads `AGENTS.md` and, once the folder is trusted, the skills.
