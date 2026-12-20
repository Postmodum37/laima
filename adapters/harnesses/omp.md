# OMP adapter

Version checked: OMP (oh-my-pi) 19.8.6

Release notes: https://github.com/can1357/oh-my-pi/releases

Tool guide: `omp --help` (and `--help` on its subcommands), and the versioned docs under `docs/` in the repository

How a session runs on OMP (`omp`), a pi-family coding agent that runs built-in cloud providers and any custom provider
in its agent directory's `models.yml` (`omp config path` prints the directory), local OpenAI-compatible servers
included. Which provider, model and thinking level a role uses is `local/Laima/setup.md`'s. The multiplexer adapter
covers the terminal. Launch, approvals, reporting and session files hold under terminal bypass runs and Orca native
chat; the rest is *(read, not run)* where marked.

## Launch with a brief

In a terminal (Herdr, Rex, cmux or an Orca terminal tab):

```sh
omp --approval-mode yolo --session-id <uuid> --model <provider>/<id> --thinking <level> \
  "Read <absolute brief path> by itself as your first lookup, then carry it out."
```

- Bypass mode (`--approval-mode yolo`) is the worker default; explicit policies (`tools.approval`, `bash.patterns`,
  `tools.restrictedFolders`) still apply *(read, not run)*. Limits in the brief are unenforced instructions.
- `--model` takes `<provider>/<id>` (bare names fuzzy-match across providers); role aliases (`@worker`) and
  `<provider>/<id>:<level>` also work *(read, not run)*.
- Pass `--thinking` every time: CLI values are `off`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, `persistent`
  and `auto` (`omp --help`), subject to `omp models` for that model. Cap on a tier/fallback; hold an unsupported
  explicit user pick ([When a row does not hold](../../.agents/skills/launch/reference.md#when-a-row-does-not-hold)).
  Without it, saved state, a preset or `thinking.defaultLevel` applies. `off` wire behavior depends on
  `compat.reasoningDisableMode` (§ Gotchas).
- `<uuid>` is your fresh lowercase UUID (§ Session id). Omit `@` before the brief path (`@file` expands into the
  prompt). Positional prompts run interactively (`-p` exits when done; add `--wait-async` to wait for background jobs
  and wake with their results, bounded only by `--max-time`); `--add-dir <dir>` adds folders and `--advisor` enables
  the passive turn advisor *(read, not run)*.
- Start in the session folder; starting in `$HOME` moves to a temp folder unless `--allow-home` or `--cwd` is passed.
- A `-p` run reports no status to its terminal, so the multiplexer lists it as a plain program. Under Herdr, start it
  as `report-working omp -- omp -p ...` (Herdr adapter § Start a task session).

Under Orca, a supervised worker takes OMP directly:

```sh
orca orchestration worker-start ... --agent omp --model <provider>/<id> --effort <level> ...
```

- The surface follows Orca's Chat or CLI setting for OMP (`adapters/multiplexers/orca.md` § Start a task session).
  As a chat, Orca runs `omp acp --plugin-dir <Orca resources>/native-chat-visuals --model <provider>/<id>` and sets
  the effort as a session setting after start, so the session file shows the model's default level, then the
  requested one. The terminal surface under Orca is unverified.
- **ACP approvals:** default config downgrades schema-default `yolo` to `always-ask` over ACP, prompting on unmatched
  `bash` and destructive file ops (`delete`, `move`, destructive `edit`); explicit opt-in (`--yolo`, `--approval-mode
  yolo` or `tools.approvalMode: yolo`) bypasses that gate outside explicit policies *(read, not run)*. Because Orca
  starts `omp acp` without a yolo flag, default config triggers it: Orca full access answers each request allow-once so
  tools and report sends run without stopping (logged as `tool_approval_requested` with `always-ask` then approval).
  Without full access, the worker stops until answered in its tab.

**Helper and subagent models.** `--model` sets the main model only; helper roles keep `config.yml` and preset settings
(§ Gotchas). To pin subagents to one provider, pass `--preset <name>` and per-role `<provider>/<id>:<level>` flags from
`omp --help` at launch *(read, not run)*. Later subagent writes accept only role kinds (`task:high`) and reject full
`<provider>/<id>` or preset names, so changing providers outside configured roles requires a relaunch *(read, not run)*.
Subagents never think harder than their spawning parent's current thinking level (a parent at `off` spawns children
with thinking `off`), unless a subagent model's lowest effort is higher or the model is tagged `^model:level`
*(read, not run)*.

**Single-model servers.** A local server that holds one model at a time may answer with whichever model is loaded,
whatever id the request names. Before launching, check the server is up and the row's model and context are loaded
(`local/Laima/setup.md` names the commands), and check again when a session misbehaves.

## Instruction files it loads

`omp render-system` prints the exact system prompt, context files, rules, skills, extensions and MCP tools a fresh
session in the current folder loads without calling a model (in the Laima clone, root `AGENTS.md` and
`.agents/skills/` load directly).

- **Project** *(read, not run beyond `omp render-system`)*: standalone `AGENTS.md` and `CLAUDE.md` from the session
  folder up to the repository root (beyond it, when the repository sits under home, up to just below home); `.agent/`
  and `.agents/` (`AGENTS.md`, rules, skills) walking up to the repository root; `.claude/CLAUDE.md` in the session
  folder only; the nearest non-empty `.omp/`. At one folder depth one instruction file wins, in this order: `.omp/`,
  `.claude/CLAUDE.md`, `.agent/`, `.agents/`, `AGENTS.md`, `CLAUDE.md`; the winners load far to near. A nearer `.omp/`
  holding any file hides a farther one. Project `.codex/` adds skills and MCP servers, not instructions.
- **User:** the active agent directory (`AGENTS.md`, `RULES.md`, skills) and `~/.agent/`, `~/.agents/` (skills). It
  does not read `~/.claude/` or `~/.codex/`, so a user's global instruction file kept there does not reach an OMP
  worker: when the task needs those rules, the brief names the file's path and asks the worker to read it first.
- **Skills** *(read, not run beyond `.agents/skills` and `~/.agents/skills`)*: `.agents/skills` and `.agent/skills` at
  project and user level (`~/.agents/skills/` included), the agent directory's and project `.omp/skills`,
  `.claude/skills` walking up, and session-folder `.codex/skills`. Duplicate paths fold. No size cap on instruction
  files or skill bodies was found.
- `@` imports in an instruction file resolve relative to that file, up to 5 levels *(read, not run)*.

Workspaces outside Laima load none of hers unless they share an ancestor folder, a configured context file or a
linked skill with it.

## Session id

In a terminal, you choose it: generate a lowercase UUID with `uuidgen | tr 'A-Z' 'a-z'`, pass `--session-id <uuid>`,
and record `omp:<uuid>` at launch. OMP stores the session as
`<agent dir>/sessions/<cwd-slug>/<UTC timestamp>_<session id>.jsonl`, where the `"type":"session"` line (which may
follow a `"type":"title"` line) gives `id`, `cwd` and `timestamp`; mid-turn, the sibling directory can exist before
the `.jsonl` flushes. `omp session lease --json -- <id>...` checks which session ids a live process holds *(read, not
run)*.

Under Orca the supervised launch passes no id, so after its first turn find it with Orca's session search using a
phrase only this brief contains:

```sh
orca search --query '<distinctive phrase from the brief>' --agent omp --path '<session folder>' --json \
  | jq -r '.result.hits[] | [.sessionId, .source.filePath] | @tsv'
```

Record `omp:<session id>` for a single hit alongside the Orca dispatch. With no single hit, or for a user-started
terminal session, compare the session folder's files before and after launch and match the `"type":"session"` line's
`cwd` and `timestamp`; newest by time alone can be another session.

## Resume from a session id

In a terminal *(read, not run)*:

```sh
omp --approval-mode yolo --model <provider>/<id> --thinking <level> --resume <session-id> \
  "<what changed and what is wanted now>"
```

Run it in the session's original folder with the same agent directory or profile; recreate a deleted folder first as
under Claude Code adapter § Resume from a session id. `--restore <id>` instead resumes work a crashed process left
unfinished, takes no prompt and is interactive. Never `-c` (it continues whichever session last ran there).

For a supervised Orca worker, continue through Orca: `orchestration send --to dispatch:<dispatchId>` while it is
retained (`adapters/multiplexers/orca.md` § Message a session). Opening an Orca-owned session from a terminal is
unverified; never write to one conversation from two processes.

## Transcripts

The session file holds the conversation as JSON lines (`title`, `session`, `model_change` with `model`,
`resolvedModelIsFallback` and `runtime`, `thinking_level_change` with `configured`, `thinkingLevel` and `runtime`,
`message` with per-turn `usage`, `custom`), with a folder of the same name beside it for attachments and spilled
output. `omp gc` is a dry run unless applied (`--apply`); with `--archive` it archives cold sessions, keeping the
newest `--retain-newest-global` sessions overall and `--retain-newest-per-cwd` per folder active, and archiving only
sessions at least `--cold-archive-after-days` old *(read, not run; `omp gc --help` names no defaults)*. Copy what a
task needs into its record.

**Folders worked in**, for `set-up`: read the `"type":"session"` line under `<agent dir>/sessions/` and
`archive/sessions/` (the folder names lose information; a `"type":"title"` line can precede `"type":"session"`).
Sessions per folder over the last 30 days:

```sh
d="$(omp config path)"
for sub in "$d/sessions" "$d/archive/sessions"; do
  [ -d "$sub" ] && find "$sub" -name '*.jsonl' -mtime -30 -exec sh -c 'for f; do head -n5 "$f"; done' sh {} +
done | jq -rR 'fromjson? | select(.type == "session") | .cwd // empty' | sort | uniq -c | sort -rn
```

**Proving a subagent's model.** A session's main model is proven by its `model_change` entry (`model`, plus
`resolvedModelIsFallback`); a subagent's own view lacks resolution attestation (`resolvedModelIdentity`,
`resolvedThinkingLevel`, `resolvedModelIsFallback`), so it cannot prove from inside what actually served it. The parent
proves it from its own session file: the `"customType":"job_result"` entry's `data.result.details.progress[]` carries
`resolvedModel`, `resolvedModelIdentity`, `resolvedThinkingLevel` and `modelRole` for each child that ran, so select
the launched child's entry rather than assuming `progress[0]`. List the entries with their identifiers, then pass the
launched child's `id` or exact `task`:

```sh
jq -c 'select(.type == "custom" and .customType == "job_result")
  | .data.result.details.progress[]? | {index, id, agent, task}' <parent session file>
jq -c --arg child '<child id or task>' '
  select(.type == "custom" and .customType == "job_result")
  | .data.result.details.progress[]?
  | select(.id == $child or .task == $child)
  | {id, agent, task, resolvedModel, resolvedModelIdentity, resolvedThinkingLevel, modelRole}' <parent session file>
```

## How a worker reports back

Under terminal `--approval-mode yolo`, numbered file publication and report sends run unasked. Under Orca's full access
the ACP approval gate is answered for it (§ Launch with a brief), so the send runs. As a receiving coordinator or lead
on a publication route, OMP's `bash` tool runs background jobs (`cmd &`, tracked as `proc://`) that deliver on
completion after turn end (`launch/reference.md` § Wake on a published message; waking flow *(read, not run)*).

## Remaining usage

```sh
omp usage --json --redact                # every authenticated account (omit account emails/ids)
omp usage --provider <id> --json --redact # one provider
```

*(read, not run)* `omp stats --summary` or `--json` sums recorded tokens and spend across sessions, local ones included
*(read, not run)*. A self-hosted provider has no quota: before a launch, read the server's status (up, which model and
context are loaded) with the command `local/Laima/setup.md` names.

## Gotchas

- **Plain `omp` as Laima:** start `omp` directly from the Laima clone folder; `AGENTS.md` and `.agents/skills/` load
  directly (confirm with `omp render-system`; live coordinator session *(read, not run)*).
- `soft` ignores in-chat format requests; `handoff` uses the live prompt. `shake`/`snapcompact` make no LLM call.
  Code tracks file reads/edits across compactions. `idle-gate` runs warm-prefix methods before expiry. *(read, not run)*
- **One invalid provider block disables every custom provider.** A failed `models.yml` validation (for example
  `Provider <name>: baseUrl is required`) drops the whole file. After a config edit, check the error output and that
  the exact model is listed. `omp models` can query the provider's server when its catalog is not cached.
- **Context at start:** the first request carries the system prompt, tool schemas, instruction files, skills list
  and brief together. Read it from the first assistant `message`'s `usage.input` in the session file before sizing a
  local model's context; it grows with the folder's instruction files and the skill catalog.
- **Thinking off is a wire setting.** `compat.reasoningDisableMode` decides what `off` sends: `none-effort` sends
  `reasoning_effort: none`, `qwen-enable-thinking-false` sends `enable_thinking: false`, `omit` sends nothing. A
  server that ignores the sent field keeps reasoning while the session records `off`. Check the reply for a
  reasoning stream when off seems ignored.
- **Helper models are separate.** Launch-time pinning is under § Launch with a brief; helper roles (`smol`, `slow`,
  `plan`, `task`, `commit`, `memory`, etc. in `config.yml`'s `modelRoles`) can point at another provider *(read, not
  run)*. `models.offline` pins helper calls (judge, Spotlight, image, speech) and web search to the session's provider
  (so web search fails without a backend); `models.noJudge` / `models.noSpotlight` scope that to one kind; Stencil
  Spotlight compaction, `find` ranking and `omp spot` also require `spotlight.experiment.enabled` (signing in to
  Stencil alone no longer enables Spotlight compaction) *(read, not run)*. `retry.modelFallback` and `contextPromotion`
  can switch models. Which settings apply is the user's policy (`local/Laima/setup.md`). Orca passes no profile/env,
  so profiles apply only in terminals. `defaultThinkingLevel` maps `off` to `high`, unlike `--thinking` or a role
  suffix `<provider>/<id>:off` *(read, not run)*.
- **Large MCP servers collapse into one namespace.** Servers with more tools than `mcp.namespaceThreshold` (12 by
  default) expose a single `mcp-<server>` Bash command with subcommands and an eval namespace instead of one command
  per tool *(read, not run)*.
- **Built-in `ast-grep`, `sg` and `rg` can shadow installed ones.** A session's bash tool can answer these names
  with OMP's own built-ins ahead of `PATH`, whose version and output differ from the installed binary (`rg`: *(read,
  not run)*); `omp bash` in a terminal resolves `PATH`, so it shows nothing of this. Before quoting a result or
  version, run `type -a <name>` and `<name> --version` in the session's shell; on a built-in or an unexpected
  version, call the installed binary by the absolute path `command -v <name>` prints in a plain terminal, and name
  that path in briefs that rely on it.
- **`--from-agy` / `/resume @agy` limits:** imports prompts, replies, thinking, paired tool results, user images and
  compactions, but drops subagent/side-question transcripts, `RUNNING` backgrounded tools, assistant images, the
  separate thought level, and MCP/approval/Orca state *(read, not run)*.
- `/exit` ends an interactive session *(read, not run)*; release a supervised Orca worker through Orca.
