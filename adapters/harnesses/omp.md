# OMP adapter

Version checked: OMP (oh-my-pi) 19.6.1

Release notes: https://github.com/can1357/oh-my-pi/releases

Tool guide: `omp --help` (and `--help` on its subcommands), and the versioned docs under `docs/` in the repository

How a session runs on OMP (`omp`), a pi-family coding agent that runs any provider in its agent directory's
`models.yml` (`omp config path` prints the directory), local OpenAI-compatible servers included. Which provider,
model and thinking level a role uses is `local/Laima/setup.md`'s. The multiplexer adapter covers the terminal.
Launch, approvals, reporting and the session file hold under Orca native chat; the rest is *(read, not run)* where
marked.

## Capabilities

| Capability | Kind | Detail |
|---|---|---|
| Lifecycle hooks | fallback | No lifecycle hooks documented in this adapter — no hook/event names or files; core runs the start/resume/after-compaction orientation, before-compaction capture at its checkpoints, and the turn-stop/end-of-turn unanswered-message check explicitly, with no hook automation (§ Launch with a brief, § Resume from a session id) |
| Session log | native | `<agent dir>/sessions/<cwd-slug>/<UTC timestamp>_<session id>.jsonl` (§ Session id), JSON lines with per-turn `usage` on `message` entries, plus `model_change`/`thinking_level_change`/`custom` (§ Transcripts); `omp gc` is a dry run unless applied (`--apply`), with `--archive` archiving cold sessions *(read, not run)* (§ Transcripts); cached input is recorded separately as `usage.cacheRead` beside uncached `usage.input` (`input + cacheRead + cacheWrite + output = totalTokens`), so the cached share is `cacheRead` over that input sum where the log carries it |
| Worker report-back | native | Via the recipient route the multiplexer adapter names (§ How you learn a session finished) — Orca supervised mail to the starter where supervised, otherwise that adapter's send or publication; the harness supplies no transport of its own: runs under Orca's full access, which answers the approval gate (§ How a worker reports back, § Launch with a brief); without it the worker stops at its first gated tool; publishing is not verified on OMP |
| Remaining usage | native | `omp usage --provider <id> --json` *(read, not run)* for a provider that reports limits (§ Remaining usage); a self-hosted provider has no quota — read the server's status with the command `local/Laima/setup.md` names (§ Remaining usage); `omp stats --summary` or `--json` *(read, not run)* sums recorded tokens and spend |

## Launch with a brief

Under Orca, a supervised worker takes OMP directly:

```sh
orca orchestration worker-start ... --agent omp --model <provider>/<id> --effort <off|minimal|low|medium|high|xhigh|max> ...
```

- The surface follows Orca's Chat or CLI setting for OMP (`adapters/multiplexers/orca.md` § Start a task session).
  As a chat, Orca runs `omp acp --plugin-dir <Orca resources>/native-chat-visuals --model <provider>/<id>` and sets
  the effort as a session setting after start, so the session file shows the model's default level, then the
  requested one. The terminal surface under Orca is unverified.
- `--model` also takes OMP role aliases (`@worker`) and `provider/model:level` *(read, not run)*; the plain
  `<provider>/<id>` form is the least ambiguous. A bare name is fuzzy-matched and can land on another provider.

In a plain terminal:

```sh
omp --approval-mode yolo --model <provider>/<id> --thinking <level> \
  "Read <absolute brief path> by itself as your first lookup, then carry it out."
```

- The positional prompt starts an interactive session with that first turn; `-p` exits after the run settles.
- Start it in the session folder. OMP started in the home folder moves to a temporary folder unless given
  `--allow-home` or `--cwd`.

**Approvals.** Over ACP, a default-config session downgrades the schema-default `yolo` to `always-ask` and asks the
host on unmatched `bash` and destructive file operations (`delete`, `move`, destructive `edit`); explicit opt-in
(`--yolo`, `--approval-mode yolo`, or an explicit `tools.approvalMode: yolo` setting) bypasses that gate except where
explicit policies (`tools.approval`, `bash.patterns`) or `tools.restrictedFolders` apply *(read, not run)*. Because
Orca launches `omp acp` without a yolo flag, default config triggers that gate: Orca's full access answers each request
with allow-once, so the worker runs its tools, its report send included, without stopping; the session file records
each `tool_approval_requested` with `always-ask` and the approval after it. Without full access, a worker stops at its
first such tool until someone answers in its tab. In a terminal, `--approval-mode yolo` bypasses the tier prompts;
explicit policies still apply.

**Thinking level.** Pass it every time. Without it, the level comes from saved state, a preset or the model's
`thinking.defaultLevel`, which must be one of that model's efforts. Whether `off` reaches the server depends on the
provider's `compat.reasoningDisableMode` (§ Gotchas).

**Helper and subagent models.** `--model` sets the main model only; helper roles keep the assignments in the agent
directory's `config.yml` and the preset chosen at launch (§ Gotchas). When subagents must stay on one provider, pin the
preset and the helper roles in the launch argv (`--preset <name>` and the per-role flags `omp --help` lists, each as
`<provider>/<id>:<level>`). The pins hold from launch: in a session launched without them, a later model write to a
subagent accepts a role kind such as `task:high`, resolved through that role's launch-time assignment, and rejects a
full `<provider>/<id>` and a preset name as values, so a provider outside the permitted role kinds needs a relaunch
with pins, not a later write.

**Single-model servers.** A local server that holds one model at a time may answer with whichever model is loaded,
whatever id the request names. Before launching, check the server is up and the row's model and context are loaded
(`local/Laima/setup.md` names the commands), and check again when a session misbehaves.

## Instruction files it loads

*(read, not run)*
- **Project:** standalone `AGENTS.md` and `CLAUDE.md` from the session folder up to the repository root (beyond it,
  when the repository sits under home, up to just below home); `.agent/` and `.agents/` (`AGENTS.md`, rules, skills)
  walking up to the repository root; `.claude/CLAUDE.md` in the session folder only; the nearest non-empty `.omp/`.
  At one folder depth one instruction file wins, in this order: `.omp/`, `.claude/CLAUDE.md`, `.agent/`, `.agents/`,
  `AGENTS.md`, `CLAUDE.md`; the winners load far to near. A nearer `.omp/` holding any file hides a farther one.
  Project `.codex/` adds skills and MCP servers, not instructions.
- **User:** the active agent directory (`AGENTS.md`, `RULES.md`, skills) and `~/.agent/`, `~/.agents/`. It does not
  read `~/.claude/` or `~/.codex/`, so a user's global instruction file kept there does not reach an OMP worker: when
  the task needs those rules, the brief names the file's path and asks the worker to read it first.
- **Skills:** `.agents/skills` and `.agent/skills` at project and user level (`~/.agents/skills/` included), the agent
  directory's and project `.omp/skills`, `.claude/skills` walking up, and session-folder `.codex/skills`. Duplicate
  paths fold. No size cap on instruction files or skill bodies was found.
- `@` imports in an instruction file resolve relative to that file, up to 5 levels.

Workspaces outside Laima load none of hers unless they share an ancestor folder, a configured context file or a
linked skill with it.

## Session id

OMP mints a UUID per session and stores it as `<agent dir>/sessions/<cwd-slug>/<UTC timestamp>_<session id>.jsonl`;
the file's `"type":"session"` line gives the `id`, `cwd` and `timestamp`. Under Orca the worker's launch passes no id,
so after its first turn find it with Orca's session search, using a phrase only this brief contains:

```sh
orca search --query '<distinctive phrase from the brief>' --agent omp --path '<session folder>' --json \
  | jq -r '.result.hits[] | [.sessionId, .source.filePath] | @tsv'
```

Record `omp:<session id>` for a single hit, alongside the Orca dispatch. With no single hit, compare the session
folder's files before and after the launch and match the `session` line's `cwd` and `timestamp`; the newest file by
time alone can be another session. In a terminal, `--session-id <fresh lowercase UUID>` names the session up front.

## Resume from a session id

For a supervised Orca worker, continue through Orca: `orchestration send --to dispatch:<dispatchId>` while it is
retained (`adapters/multiplexers/orca.md` § Message a session). Opening an Orca-owned session from a terminal is
unverified; never write to one conversation from two processes. For a terminal session *(read, not run)*:

```sh
omp --approval-mode yolo --model <provider>/<id> --thinking <level> --resume <session-id> "<what changed and what is wanted now>"
```

Run it in the session's original folder with the same agent directory or profile. `--restore <id>` instead resumes
work a crashed process left unfinished, takes no prompt and is interactive. Never `-c` (it continues whichever
session last ran there).

## Transcripts

The session file holds the conversation as JSON lines (`message` with per-turn `usage`, `model_change`,
`thinking_level_change`, `custom`), with a folder of the same name beside it for attachments and spilled output.
`omp gc` is a dry run unless applied (`--apply`); with `--archive` it archives cold sessions, keeping the newest
`--retain-newest-global` sessions overall and `--retain-newest-per-cwd` per folder active, and archiving only
sessions at least `--cold-archive-after-days` old *(read, not run; `omp gc --help` names no defaults)*. Copy what
a task needs into its record.

For **Folders worked in** (for `set-up`), read the `cwd` of each file's `session` line under `<agent dir>/sessions/`
and `archive/sessions/`; the folder names lose information.

**Proving a subagent's model.** A session's main model is proven by its `model_change` entry (`model`, plus
`resolvedModelIsFallback`); a subagent's is not in its own view, which names its label and role rather than the model
it resolved to, so it cannot prove that model from inside. The parent proves it from this session file: the child's
`job_result` entry (`"customType":"job_result"`) carries `data.result.details.progress[]` with `resolvedModel`,
`resolvedModelIdentity` and `resolvedThinkingLevel` for the child that ran. Read them there and report those values
rather than the role kind the child was asked for, for example:

```sh
sed -n '<line>p' <session file> | jq -c '.data.result.details.progress[0] | {resolvedModel, resolvedModelIdentity, resolvedThinkingLevel, modelRole}'
```

## How a worker reports back

Under Orca's full access the approval gate is answered for it (§ Launch with a brief), so the send runs;
publishing is not verified on OMP (multiplexer adapter § How you learn a session finished).

## Remaining usage

A self-hosted provider has no quota: before a launch, read the server's status (up, which model and context are
loaded) with the command `local/Laima/setup.md` names. For a provider that reports limits, `omp usage --provider <id>
--json` *(read, not run)*. `omp stats --summary` or `--json` sums recorded tokens and spend across sessions, local
ones included *(read, not run)*.

## Gotchas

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
- **Helper models are separate.** Their launch-time pinning is under § Launch with a brief; OMP's helper roles (`smol`,
  `slow`, `plan`, `task`, `commit`, `memory` and the rest of `modelRoles`) keep their own assignments, which may point
  at another provider *(read, not run)*. The agent directory's `config.yml` decides where they go: `modelRoles`
  assigns each role; `models.offline` keeps helper calls (judge, Spotlight, image and speech) and web search on the
  session's provider, so web search fails where that provider has no search backend, and `models.noJudge` or
  `models.noSpotlight` does so for that one kind; `retry.modelFallback` and `contextPromotion` can move a session to
  another model. Which of these a user sets is their policy (`local/Laima/setup.md`). Orca's launch takes no profile or
  environment, so a profile reaches only terminal sessions. `--thinking` takes `off` and the levels `omp --help` lists;
  `defaultThinkingLevel` takes the same except `off`, which it reads as `high`; a role's model takes a level suffix,
  and `<provider>/<id>:off` turns that role's thinking off *(read, not run)*.
- **`--from-agy` / `/resume @agy` limits:** imports prompts, replies, thinking, paired tool results, user images and
  compactions, but drops subagent/side-question transcripts, `RUNNING` backgrounded tools, assistant images, the
  separate thought level, and MCP/approval/Orca state *(read, not run)*.
- `/exit` ends an interactive session *(read, not run)*; release a supervised Orca worker through Orca.
