# FreeHand adapter

Version checked: FreeHand 0.2.0

Release notes: https://github.com/microsoft/FreeHand/releases

Tool guide: `freehand --help`, `freehand <command> --help`, `freehand doctor`, and repo `docs/` (`usage.md`, `config.md`, `security.md`, `acp.md`)

Minimal harness: one `bash` tool, short `prompt.md`, no plan/todo/subagent tools or built-in review. Keep builds paired
with a separate `reviewer` (`core/verification.md`). Interactive launch, exact-id resume on stock ChatGPT route,
file-backed reporting, FreeHand-led Orca children and idle Ctrl-D quit are observed in Orca terminals; *(read, not
run)* marks unverified facts.

## Launch with a brief

Orca has no FreeHand agent id, so always launch in a terminal tab (`orca.md` § Terminal tab (fallback)), never as a
supervised worker:

```sh
freehand --provider openai-responses --model <id> --effort <level> \
  "Read <absolute brief path> by itself as your first lookup, then carry it out."
```

- First non-subcommand arg is the interactive initial prompt (`-p "<task>" --json` runs headless and exits; startup
  errors emit a final `result` line with `error_code`, and interrupts emit `status: interrupted` with exit 130
  *(read, not run)*).
- **ChatGPT plan route:** confirm `freehand status | sed 's/ as .*//'` (hides the account) shows ChatGPT
  plan + `openai-responses`, and omit
  `--api-base`/`--api-key-env`. Verify post-turn in session `config.json` (`auth: auto`) and `.state/meta.json`
  (`auth: chatgpt`). Never pair explicit `auth: chatgpt` with a custom `--api-base` *(read, not run)*.
- **Custom base:** pass `--api-key-env <VAR>` explicitly (no fallback to default provider env vars) and the final URL
  (no HTTP redirects *(read, not run)*). Smoke-test with `freehand check`.
- `--effort <level>` exits 2 on unsupported levels before calling the model; always pass it and record launch flags.
  `persistent` is opt-in only (API-key OpenAI Responses on supported models, up to 24h; not ChatGPT sign-in or custom
  bases *(read, not run)*).
- **No approvals/sandbox:** commands run as the user (only global `hooks.pre_bash` gates them). Brief limits are
  unenforced.
- **Pre-trust owned folders:** an untrusted folder blocks interactive launch (and skips `AGENTS.md`/skills in `-p`
  *(read, not run)*). Only for authorized folders (`AGENTS.md` § Authority), while no FreeHand process writes config,
  key by resolved git top-level (per worktree):

  ```sh
  f=${FREEHAND_HOME:-"$HOME/.freehand"}/config.json
  k=$(git -C '<folder>' rev-parse --show-toplevel 2>/dev/null || (cd '<folder>' && pwd -P))
  jq --arg k "$k" '.projects[$k] = "trusted"' "$f" > "$f.tmp" && mv "$f.tmp" "$f"
  ```

- **Orca terminal checks:** omit `exec` so exits remain readable; verify both Orca `worktreeId` and FreeHand's actual
  `cwd` in `session.json`. Orca does not recognize FreeHand (`agentIdentity: null`), so check `--screen` (`esc to
  interrupt` = working; `✓ Worked for …` above empty `› Ask anything` = idle).

## Instruction files it loads

Injected into the first user message *(read, not run)*:
- `~/.freehand/AGENTS.md` always; in trusted folders, `AGENTS.md` (else `CLAUDE.md`, configurable via
  `instruction_fallbacks` *(read, not run)*) from git root to cwd (40k char cap per file; `@` imports stay literal).
- Skills from `~/.agents/skills/` (default profile only; setting `FREEHAND_HOME` isolates it), `~/.freehand/skills/`,
  and (trusted) git-root/cwd `.agents/skills/` + `.freehand/skills/` (skipping `disable-model-invocation`).
- Reads nothing from `~/.codex/` or `~/.claude/`—name required global rules in the brief.

## Session id

Minted at start as `${FREEHAND_HOME:-~/.freehand}/sessions/<YYYYMMDD-HHMMSS>-<6 hex>/` (`session.json` holds `id`,
`cwd`, `created`):

```sh
home=${FREEHAND_HOME:-"$HOME/.freehand"}
find "$home/sessions" -maxdepth 2 -name session.json -type f -newer '<brief-file>' \
  -exec cat {} + 2>/dev/null \
  | jq -r --arg d '<folder, as pwd -P prints it>' 'select(.cwd == $d) | [.id, .created] | @tsv'
```

Record `freehand:<id>` beside the terminal handle.

## Resume from a session id

```sh
freehand --resume <session-id> "<what changed and what is wanted now>"
freehand --resume <session-id> -p "<what is wanted now>" --json
```

Works from any cwd (executes in the stored `cwd`); keeps provider/endpoint from `config.json` while `--model`/`--effort`
override for that run *(read, not run)*. Never `-c`, and never open one session from two processes simultaneously.

## Transcripts

`${FREEHAND_HOME:-~/.freehand}/sessions/<id>/` (`log/journal.jsonl`, `messages.json`, `config.json`,
`.state/meta.json`, `log/outputs/`; raw traces in `trace/<id>/`). `freehand gc` cleans items >30d only when invoked
*(read, not run)*.

**Folders worked in** (`set-up`):

```sh
home=${FREEHAND_HOME:-"$HOME/.freehand"}
find "$home/sessions" -maxdepth 2 -name session.json -type f -exec jq -r .cwd {} + 2>/dev/null | sort -u
```

## How a worker reports back

- **As worker:** plain-terminal report block (`orca.md` § How you learn a session finished). FreeHand has no native file
  tool—instruct literal single-quoted heredoc writes (`cat <<'EOF' > '<path>'`) so the shell never expands report text.
  Sends run unasked.
- **As Lead over Orca supervised children:** check `run-current`, record child Run/task/dispatch ids beside
  `freehand:<id>`, note `--worktree current` picks the Orca workspace rather than FreeHand's cwd, and collect mail
  manually next turn via `check` (`--peek` first)—no auto-wake is established.

## Remaining usage

`freehand status` shows auth token expiry, not quota windows. `freehand stats [--days 7] [--by-model]` sums local
tokens/API estimates (`.state/meta.json` holds per-session counts). On a shared ChatGPT account, use `codex.md`
§ Remaining usage as a quota proxy only after confirming the same pool *(read, not run)*.

## Gotchas

- **Credential routing:** never combine explicit `auth: chatgpt` with a custom `--api-base` *(read, not run)*.
- **Global `hooks.pre_bash`:** inspects raw command text including heredocs (a tripwire, not a boundary *(read, not
  run)*).
- **Session limits:** interactive sessions start uncapped (`max_turns`/`max_cost_usd` in global config do not apply;
  edit session `config.json` while idle).
- **Quitting:** after collecting the report and confirming the idle screen, send Ctrl-D (`orca terminal send --terminal
  <handle> --text $'\x04' --json`), verify a shell prompt, then close the tab.
- **MCP:** servers come only from global `freehand mcp add` (final URLs, no redirects; remote OAuth via `freehand mcp
  login`/`logout`, invoked via `freehand mcp tools`/`call` in bash *(read, not run)*).
