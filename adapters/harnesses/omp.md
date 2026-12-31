# OMP adapter

Version checked: OMP (oh-my-pi) 19.9.1

Release notes: https://github.com/can1357/oh-my-pi/releases

Tool guide: `omp --help` (and `--help` on subcommands), plus versioned `docs/` in the repository

Argv, instruction loading, session tracking and gotchas for OMP (`omp`), configured via `models.yml` and `config.yml`
in `$(omp config path)`. The multiplexer adapter covers the terminal. `*(read, not run)*` marks unverified facts.

## Launch with a brief

Terminal (Herdr, Rex, cmux or Orca terminal tab):

```sh
omp --approval-mode yolo --session-id <uuid> --model <provider>/<id> --thinking <level> \
  "Read <absolute brief path> by itself as your first lookup, then carry it out."
```

- `--approval-mode yolo` is the worker default (explicit `tools.approval`/`bash.patterns`/`tools.restrictedFolders`
  policies still apply *(read, not run)*; brief limits are unenforced).
- `--model` takes `<provider>/<id>` (or `@role`). Always pass `--thinking` (`off`, `minimal`, `low`, `medium`, `high`,
  `xhigh`, `max`, `persistent`, `auto`, subject to `omp models`; cap on tier/fallback, hold unsupported explicit picks:
  [effort rules](../../docs/model-routing.md#cross-harness-effort-translation)).
- Pass `<uuid>` (§ Session id); omit `@` before the brief path (`@file` expands inline). Positional prompts run
  interactively (`-p` exits when done; wrap `-p` under Herdr with
  `adapters/multiplexers/herdr/scripts/report-working omp -- omp -p ...`). Start in the session folder (starting in
  `$HOME` moves to temp unless `--allow-home`/`--cwd`).
- **Helper models:** `--model` sets the main model only; helpers keep `config.yml` / preset `modelRoles`. Pin helper
  roles at launch via `--preset` + per-role flags (or `--config <overlay.yml>`). While `task.capEffortAtParent` is on
  (the default), subagents never think harder than their parent unless their floor is higher or tagged `^model:level`
  *(read, not run)*.
- **New profile / upgrade prompts:** setup screens and interactive setting-default prompts *(read, not run)* block a
  TUI brief before it is sent (default-change prompts also fire on `--resume`); pass `OMP_SKIP_SETUP=1` (or set
  `startup.setupWizard: false` for existing profiles; `-p` and `omp acp` skip them).
- **Untrusted repo:** start outside the folder and pass `--untrusted-project --cwd <dir>` to ignore project config,
  prompts, extensions and LSP *(extensions/LSP read, not run)*; use absolute paths for `--config`/`--extension`.
- **Single-model local servers:** verify server health, loaded model and context before launch.

Under Orca supervised workers:

```sh
orca orchestration worker-start ... --agent omp --model <provider>/<id> --effort <level> ...
```

`worker-start` cannot pass `--config`. For an overlay, make the workspace before its session (Orca adapter § One card
per session) and link the file in as project settings, which load the same way; the `.gitignore` hides it from Git:

```sh
mkdir <workspace>/.omp && ln -s </absolute/overlay.yml> <workspace>/.omp/config.yml &&
  printf '*\n' > <workspace>/.omp/.gitignore
```

Link it only into a worktree made for the task: anywhere else the user's own OMP would load it too. A staging card (it
starts at the shared root) or a repository that tracks its own `.omp/` takes a terminal tab with `--config` instead.

A worktree Orca makes lacks the main checkout's untracked files. Link what the job needs into `<workspace>/.omp/` the
same way: `mcp.json` for its MCP servers and `skills` for a skills folder. Orca starts `omp acp`, which loads only the
servers that `mcp.acpServers` names (none by default), so name them in the overlay too. A terminal start needs no such
list; there `--skill <folder>` loads a skills folder, and `--add-dir <dir>` loads instructions but no skills.

Orca Chat runs `omp acp` and applies effort after start; default ACP downgrades schema-default `yolo` to `always-ask`,
which Orca full access approves allow-once (without full access, the worker prompts in its tab).

## Instruction files it loads

Verify exact startup load with `omp render-system` (no LLM call).

- **Project** *(read, not run beyond `omp render-system`)*: `AGENTS.md`, `CLAUDE.md`, `.agent/`, `.agents/`,
  `.claude/CLAUDE.md` (cwd only) and nearest non-empty `.omp/` walking up to repo root (precedence per depth: `.omp/` >
  `.claude/CLAUDE.md` > `.agent/` > `.agents/` > `AGENTS.md` > `CLAUDE.md`; far to near). `@` imports resolve up to 5
  levels.
- **User:** active agent dir (`AGENTS.md`, `RULES.md`, skills) and `~/.agent/`, `~/.agents/` (skills). Does **not**
  read `~/.claude/` or `~/.codex/`—name required global files in the brief.
- **Skills:** `.agents/skills`, `.agent/skills`, `.omp/skills`, `.claude/skills`, and cwd `.codex/skills` (no size cap).

## Session id

Generate lowercase UUID (`uuidgen | tr 'A-Z' 'a-z'`), pass `--session-id <uuid>`, and record `omp:<uuid>`. Stored at
`<agent dir>/sessions/<cwd-slug>/<UTC timestamp>_<session id>.jsonl` (`"type":"session"` line holds `id`, `cwd`,
`timestamp`). Live-process check: `omp session lease --json -- <id>...` returns `{held, unknown}` (treat `unknown` as
unverified, not free *(live held/unknown read, not run)*).

Under Orca supervised launch, run `adapters/multiplexers/orca/scripts/orca-view session-id <dispatchId>` after turn 1.

## Resume from a session id

```sh
omp --approval-mode yolo --model <provider>/<id> --thinking <level> --resume <session-id> \
  "<what changed and what is wanted now>"
```

Run in the original folder with the same agent dir/profile (`--restore <id>` recovers crashed sessions interactively;
never `-c`). For supervised Orca workers, continue via `orchestration send --to dispatch:<dispatchId>`.

## End a session

At an idle, empty prompt press Ctrl-D once, or enter `/exit`; it exits 0. Closing the terminal also ends it.

## Transcripts

JSONL entries (`title`, `session`, `model_change`, `thinking_level_change`, `message`, `custom`) plus sibling folder
for attachments/spills. `omp gc` dry-runs unless `--apply`.

**Folders worked in** (`set-up`), last 30 days:

```sh
d="$(omp config path)"
for sub in "$d/sessions" "$d/archive/sessions"; do
  [ -d "$sub" ] && find "$sub" -name '*.jsonl' -mtime -30 -exec sh -c 'for f; do head -n5 "$f"; done' sh {} +
done | jq -rR 'fromjson? | select(.type == "session") | .cwd // empty' | sort | uniq -c | sort -rn
```

**Proving a subagent's model** (from parent session JSONL — subagent view lacks resolution attestation):

```sh
jq -c --arg child '<child id or task>' '
  select(.type == "custom" and .customType == "job_result")
  | .data.result.details.progress[]?
  | select($child == "" or .id == $child or .task == $child)
  | {id, agent, task, resolvedModel, resolvedModelIdentity, resolvedThinkingLevel, modelRole}' <parent session file>
```

## How a worker reports back

Runs unasked under terminal `--approval-mode yolo` and Orca full access. As a receiving coordinator/lead, OMP's `bash`
supports background jobs (`cmd &`, `proc://`) that wake after turn end *(waking flow read, not run)*.

## Remaining usage

```sh
omp usage --json --redact                # all authenticated accounts
omp usage --provider <id> --json --redact # one provider
```

`omp stats --summary` / `--json` sums recorded tokens/spend. Self-hosted servers have no quota—check server health and
loaded model per `local/Laima/setup.md`.

## Gotchas

- **Plain `omp` as Laima:** start directly in the Laima clone (`AGENTS.md` and `.agents/skills/` load directly; confirm
  with `omp render-system`).
- **Invalid `models.yml` block:** one bad custom provider drops the entire file; recheck `omp models` after config
  edits. `omp models` lists only active authenticated providers (omitting unauthenticated or catalog-paused providers
  unless listed in `auth.unpausedProviders`), so stale `config.yml` role entries fail at launch rather than config load.
- **First-turn context:** read the first assistant `message`'s `usage.input` before sizing local model context.
- **Thinking `off`:** wire behavior depends on `compat.reasoningDisableMode` (`none-effort`,
  `qwen-enable-thinking-false`, `omit`) *(read, not run)*; `defaultThinkingLevel` maps `off` to `high` unlike
  `--thinking off`.
- **Helper routing & offline:** `models.offline` pins helper calls to the session's provider (breaking web search
  without a backend); `retry.modelFallback` and `contextPromotion` can switch models unless disabled in config.
- **Built-in `ast-grep`, `sg`, `rg` shadowing:** OMP's bash puts built-ins ahead of `PATH`. Verify with `type -a <cmd>`
  and call the absolute binary path when exact installed versions matter.
- **`--no-tools`:** also switches off MCP servers, extensions, memory and auto-learn.
- **Checks before a command:** an extension's `tool_call` handler sees `bash`, not calls made inside `eval`; OMP's
  commit helper runs there, so set `commit.enabled: false` where commits must be checked. When a handler
  takes longer than `extensionHandlers.toolCallTimeoutMs` (30 s by default), OMP refuses the command.
- **`CI` in bash:** OMP sets it, and some test presets then expect a build server. `PI_BASH_NO_CI=1` in
  `<agent dir>/.env` stops that; found in the 19.9.1 program, not in its docs.
- **Compaction / import:** `soft` ignores in-chat format prompts; `handoff` uses the live prompt. `--from-agy` drops
  subagent transcripts and running background tools.
