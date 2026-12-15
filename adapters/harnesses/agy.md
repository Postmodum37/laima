# Antigravity CLI adapter

Version checked: Antigravity CLI (agy) 1.5.30

Release notes: `agy changelog`, which runs ahead of the online page (https://antigravity.google/docs/changelog)

Tool guide: `agy --help`, and the built-in skills `antigravity-guide` for the product and `agy-customizations` for its configuration

How a session runs on Google's Antigravity CLI (`agy`): argv, instruction loading and history. The multiplexer adapter
covers the terminal. Everything below holds under Rex; launch, trust prompt, session id and reporting hold under
Herdr, cmux and Orca too. *(read, not run)* marks facts read from docs or `agy --help` and not run.

## Capabilities

| Capability | Kind | Detail |
|---|---|---|
| Lifecycle hooks | fallback | No native lifecycle hooks documented; only cmux's agy hooks (`CMUX_ANTIGRAVITY_HOOKS_DISABLED=1` skips cmux hook installation — hooks an earlier run already installed stay, `cmux/gotchas.md` § cmux's `agy` wrapper writes hooks into the user's agy configuration; § Remaining usage) and multiplexer-managed hooks / OSC 7501 status (`agy/reference.md` § Extended gotchas) — none runs core's steps, so core runs start/resume/after-compaction orientation and before-compaction capture at its checkpoints explicitly, and turn-stop through the multiplexer finish route with the end-of-turn unanswered-message check (§ How a worker reports back); publishing is not verified on agy |
| Session log | native | `~/.gemini/antigravity-cli/brain/<session-id>/.system_generated/logs/transcript.jsonl` (`USER_INPUT`, `PLANNER_RESPONSE`) and `transcript_full.jsonl` beside it; no retention limit documented (§ Transcripts); cached input is recorded separately as `cache_read_tokens` beside `input_tokens` on each `PLANNER_RESPONSE` line (`agy/reference.md` § Usage details and session spend), so the cached share is read over that sum where the log carries it |
| Worker report-back | native | Via the recipient route the multiplexer adapter names (§ How you learn a session finished; § How a worker reports back) — the harness supplies no transport of its own: sent report reaches the lead's prompt while the lead is inside a tool call, unasked under bypass mode (worker default); under `auto` it may wait for a person (not verified), and publishing is not verified on agy |
| Remaining usage | native | `agy usage --json` (§ Remaining usage): starts no conversation and spends no quota, text rounds 99.5% to 100%; readings can lag, so take two or three and keep the lowest `remaining_fraction`, ask the user if no groups print |

## Launch with a brief

```sh
agy --dangerously-skip-permissions --model <model> --effort <level> -i "Read <brief-file> and carry it out."
```

- `-i` starts interactively with that first turn (`-p` exits after one answer).
- In a folder missing from `trustedWorkspaces` in `~/.gemini/antigravity-cli/settings.json` (§ Gotchas): when
  `AGENTS.md` § Authority authorizes trusting that folder (a task folder you created, a registered project folder or
  its worktree), pass `--settings '{"trustedWorkspaces":["<exact-folder>"]}'` (using the resolved real path, e.g.
  `pwd -P`) so `agy` trusts it for that session only, starts `-i` immediately with zero trust prompt, and never
  pollutes `~/.gemini/antigravity-cli/settings.json`. Otherwise omit `-i` and its prompt: a first turn with `-i` runs
  behind an unanswered trust prompt — answer it (`AGENTS.md` § Authority), wait until `idle`, then send
  `Read <brief-file> and carry it out.` (multiplexer adapter § Message a session).
- Bypass mode is the worker default. Without it, `agy` uses the user's default mode (`auto` where allowed, which may
  stop for permissions *(read, not run)*). `--mode plan` is unused: an open issue reports it executes too *(read, not
  run)*.
- `--model` and `--effort` (both optional) come from `local/Laima/setup.md`: write the model id without an effort
  suffix (e.g. `--model gemini-4-neon --effort xhigh`) and cap `--effort` to what `agy models` supports for that model
  (mixing a suffixed id with `--effort` is unverified). Without `--model`, `agy` uses `settings.json`'s default.
- Pass the brief's absolute path; `@file` is not expanded *(read, not run)*.
- Read the folder's current id before launching (§ Session id) and launch only one `agy` session at a time per folder
  until the new id is recorded.

## Instruction files it loads

Loads `AGENTS.md`, `GEMINI.md`, `.agents/AGENTS.md`, `.agents/GEMINI.md` and `.agents/rules/` from the session folder
up to the repo root (never subfolders, never `CLAUDE.md`), plus `~/.gemini/`, `~/.gemini/config/` and
`~/.gemini/config/rules/`, re-read before each turn *(read, not run)*. Files truncate at 24,000 bytes; past 20,000
total tokens the largest become path pointers *(read, not run)*. Keep folders holding workspaces and their ancestors
free of `AGENTS.md`/`GEMINI.md`. Skills load from `.agents/skills/`, `~/.gemini/skills/`, `~/.gemini/config/skills/`,
`~/.gemini/antigravity-cli/skills/` *(read, not run)* and `~/.agents/skills/` (since 1.5.16; `~/.gemini/` wins on
collisions *(read, not run)*). Per-folder memory location, if any, is unknown. Workspaces outside Laima load none of
hers; name a project's `CLAUDE.md` in the brief when its rules live there.

## Session id

`agy` picks a UUID at the first turn (`-i` or first message) and saves the latest id per folder in
`~/.gemini/antigravity-cli/cache/last_conversations.json` under the passed cwd (try `pwd -P` if absent):

```sh
jq -r --arg d "<folder>" '.[$d] // empty' ~/.gemini/antigravity-cli/cache/last_conversations.json
```

Run before launch (in both path forms) and after the first turn; once it changes, record `agy:<id>` (same id names
`~/.gemini/antigravity-cli/conversations/<id>.db`). Launch one `agy` session at a time per folder so ids are not
overwritten. For a user-started session, the entry is its id while no newer `agy` session started there; else leave
pending and ask.

## Resume from a session id

```sh
agy --dangerously-skip-permissions --conversation <session-id> --model <model> --effort <level> \
  -i "<what changed and what is wanted now>"
```

Run in the session's original folder with its mode, model and effort flags. Never `-c` (it resumes whichever session
last ran in that folder).

## Transcripts

`~/.gemini/antigravity-cli/brain/<session-id>/.system_generated/logs/transcript.jsonl` (`type`: `USER_INPUT`,
`PLANNER_RESPONSE`, including canceled/interrupted steps *(read, not run)*) and `transcript_full.jsonl` beside it. No
retention limit is documented and conversations over a month old stay; copy what a task needs into its record.

For **Folders worked in** (for `set-up`), read [`agy/reference.md`](agy/reference.md#folders-worked-in-for-set-up).

## How a worker reports back

Under bypass mode it runs unasked, and a sent report reaches the lead's prompt while the lead is inside a tool
call. Under `auto` mode such a command may wait for a person (not verified); publishing is not verified on agy
(multiplexer adapter § How you learn a session finished).

## Remaining usage

```sh
agy usage --json | jq -c '.command.data.groups[]
  | {name, buckets: [.buckets[] | {window, remaining_fraction, reset_time}]}'
```

Starts no conversation and spends no quota (`agy -p "/usage" --output-format json` returns the same shape). Read JSON
(text rounds 99.5% to 100%). Readings can lag and alternate for minutes after use: take two or three a few seconds
apart and keep the lowest `remaining_fraction` per bucket. If no groups print (e.g. API-key billing), ask the user.
Under cmux with cmux's agy hooks off, prefix `CMUX_ANTIGRAVITY_HOOKS_DISABLED=1` (`adapters/multiplexers/cmux.md`
§ Start a task session). For plan groups, `reset_time` and per-session token spend, read
[`agy/reference.md`](agy/reference.md#usage-details-and-session-spend).

## Gotchas

- `/compact <focus>` steers the summary and runs the next turn; bare `/compact` stops after summarizing.
  `/btw` keeps lookups out of history; `/context` shows token load (see § Instruction files it loads). *(read, not run)*
- **Trust prompt (`Do you trust the contents of this project?`):** opens in any folder absent from `trustedWorkspaces`
  in `~/.gemini/antigravity-cli/settings.json` (even in bypass mode; trusted ancestors do not count). `Yes, I trust
  this folder` is selected first, then `No, exit`; answering yes adds the folder permanently. Because `-i` runs behind
  it, omit `-i` in untrusted folders (§ Launch with a brief). Rex/Herdr report `blocked` (`Trust this folder?`), Orca
  reports `state: waiting` (`agentWait.reason: "agent-trust-workspace"`), cmux per its adapter § See all sessions.
  Apply `AGENTS.md` § Authority and multiplexer adapter § Waiting on the user.
- **Privacy:** the start screen prints the signed-in account's address and plan; omit them from records.
- **Bypass footer:** under `--dangerously-skip-permissions`, footer and prompt still show `auto`, while nothing stops
  for permissions under Rex, Herdr, cmux or Orca.
- **Plain `agy` as Laima:** start `agy` directly from the Laima folder (terminal or Orca Chat) with no wrapper or
  custom agent (`AGENTS.md` loads in `<user_rules>` with full built-in tools; custom primary agents with a fixed
  `tools` list strip omitted tools and an unknown tool name may hang `agy` *(read, not run)*).
- `/exit` ends a session *(read, not run)*; closing its pane/tab ends it too.
- **Orca native chat `schedule`:** Antigravity's built-in `schedule` tool leaves `Working... / 1 worker` active and
  Orca queues incoming prompts until the timer fires. Never use `schedule` in Orca native chat; use Orca automations
  or turn-start reads instead. Terminal `agy`, Herdr included, is unaffected.
- For cross-multiplexer status/OSC 7501 details, consumer Google AI plan FAQ/terms note, and 10 s `WaitMsBeforeAsync`
  / Esc / SIGKILL background-task behavior, read [`agy/reference.md`](agy/reference.md#extended-gotchas).
