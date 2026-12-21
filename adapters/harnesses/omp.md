# OMP adapter

Version checked: OMP (oh-my-pi) 19.8.6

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
  [fallbacks](../../.agents/skills/launch/reference.md#recovery-workspaces-and-fallbacks)).
- Pass `<uuid>` (§ Session id); omit `@` before the brief path (`@file` expands inline). Positional prompts run
  interactively (`-p` exits when done; wrap `-p` under Herdr with `report-working omp -- omp -p ...`). Start in the
  session folder (starting in `$HOME` moves to temp unless `--allow-home`/`--cwd`).
- **Helper models:** `--model` sets the main model only; helpers keep `config.yml` / preset `modelRoles`. Pin helper
  roles at launch via `--preset` + per-role flags (or `--config <overlay.yml>`). Subagents never think harder than
  their parent unless their floor is higher or tagged `^model:level` *(read, not run)*.
- **Single-model local servers:** verify server health, loaded model and context before launch.

Under Orca supervised workers:

```sh
orca orchestration worker-start ... --agent omp --model <provider>/<id> --effort <level> ...
```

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
`timestamp`). Live-process check: `omp session lease --json -- <id>...` *(read, not run)*.

Under Orca supervised launch, find the id after turn 1 via unique brief phrase:

```sh
orca search --query '<distinctive phrase from the brief>' --agent omp --path '<session folder>' --json \
  | jq -r '.result.hits[] | [.sessionId, .source.filePath] | @tsv'
```

Fallback: diff the session folder before/after launch and match `"type":"session"` `cwd` + `timestamp`.

## Resume from a session id

```sh
omp --approval-mode yolo --model <provider>/<id> --thinking <level> --resume <session-id> \
  "<what changed and what is wanted now>"
```

Run in the original folder with the same agent dir/profile (`--restore <id>` recovers crashed sessions interactively;
never `-c`). For supervised Orca workers, continue via `orchestration send --to dispatch:<dispatchId>`.

## Transcripts

JSONL entries (`title`, `session`, `model_change`, `thinking_level_change`, `message`, `custom`) plus sibling folder
for attachments/spills. `omp gc` dry-runs unless `--apply` *(read, not run)*.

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

`omp stats --summary` / `--json` sums recorded tokens/spend *(read, not run)*. Self-hosted servers have no quota—check
server health and loaded model per `local/Laima/setup.md`.

## Gotchas

- **Plain `omp` as Laima:** start directly in the Laima clone (`AGENTS.md` and `.agents/skills/` load directly; confirm
  with `omp render-system`).
- **Invalid `models.yml` block:** one bad custom provider drops the entire file; recheck `omp models` after config
  edits. `omp models` lists only active authenticated providers (omitting unauthenticated or catalog-paused providers
  unless listed in `auth.unpausedProviders`), so stale `config.yml` role entries fail at launch rather than config load.
- **First-turn context:** read the first assistant `message`'s `usage.input` before sizing local model context.
- **Thinking `off`:** wire behavior depends on `compat.reasoningDisableMode` (`none-effort`,
  `qwen-enable-thinking-false`, `omit`); `defaultThinkingLevel` maps `off` to `high` unlike `--thinking off` *(read,
  not run)*.
- **Helper routing & offline:** `models.offline` pins helper calls to the session's provider (breaking web search
  without a backend); `retry.modelFallback` and `contextPromotion` can switch models unless disabled in config.
- **Harness memory isolation:** `memory.backend` is not path-scoped in global `config.yml`. When global memory
  (`mnemopi`, `local`, `sharpshooter`, `hindsight`) is enabled and a project or worker needs isolation, set
  `memory: { backend: off }` via an untracked `.omp/config.yml` (in `.git/info/exclude`) or `--config <overlay.yml>`
  / `PI_CONFIG_FILES` (honored by `omp` and `omp acp`); `--no-tools` disables memory too but strips MCP, LSP,
  extensions, and custom tools.
- **Large MCP servers:** servers exceeding `mcp.namespaceThreshold` (default 12) collapse into one `eval` global and
  `mcp-<server>` bash command *(read, not run)*.
- **Built-in `ast-grep`, `sg`, `rg` shadowing:** OMP's bash puts built-ins ahead of `PATH`. Verify with `type -a <cmd>`
  and call the absolute binary path when exact installed versions matter.
- **Compaction / import / exit:** `soft` ignores in-chat format prompts; `handoff` uses the live prompt. `--from-agy`
  drops subagent transcripts and running background tools. `/exit` ends interactive sessions *(read, not run)*.
