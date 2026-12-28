# FreeHand adapter

Version checked: FreeHand 0.2.1

Release notes: https://github.com/microsoft/FreeHand/releases

Tool guide: `freehand --help`, `freehand <command> --help`, `freehand doctor`, and repo `docs/` (`usage.md`, `config.md`, `security.md`, `acp.md`)

Minimal harness: `bash` tool (plus interactive `request_user_input`, which asks the user: `◆ … F2 to answer` on screen
when pending; non-blocking by default—undrafted questions expire when the turn ends normally—and blocks the turn with
`wait: true`; disable via `"request_user_input": false` in global `config.json` for new sessions, or the session's own
before resuming *(blocking screen, expiry and disable read, not run)*), short
`prompt.md`, no plan/todo/subagent tools or built-in review. Keep builds paired with a separate `reviewer`
(`core/verification.md`). Interactive launch, exact-id resume on stock ChatGPT route, file-backed reporting,
FreeHand-led Orca children and idle Ctrl-D quit are observed in Orca terminals; *(read, not run)* marks unverified facts.

## Launch with a brief

Orca has no FreeHand agent id, so always launch in a terminal tab (`adapters/multiplexers/orca.md` § Terminal tab
(fallback)), never as a supervised worker:

```sh
freehand --provider openai-responses --model <id> --effort <level> \
  "Read <absolute brief path> by itself as your first lookup, then carry it out."
```

- First non-subcommand arg is the interactive initial prompt (`-p "<task>" --json` runs headless and exits; startup
  errors emit a final `result` line with `error_code` exit 2, and interrupts emit `status: interrupted` exit 130;
  argparse errors exit 2 without JSON, and a custom `--api-base` skips the startup key check, so a missing key shows up
  only as the server's 401, exit 1 without `error_code`).
- **ChatGPT plan route:** confirm `freehand status | sed 's/ as .*//'` (hides the account) shows ChatGPT
  plan + `openai-responses`, and omit
  `--api-base`/`--api-key-env`. Verify post-turn in session `config.json` (`auth: auto`) and `.state/meta.json`
  (`auth: chatgpt`). Never pair explicit `auth: chatgpt` with a custom `--api-base` (sends the Bearer token to the
  custom URL; `auth: auto` does not).
- **Custom base:** pass `--api-key-env <VAR>` explicitly (no fallback to default provider env vars) and the final URL
  (no HTTP redirects: `openai-chat`, `openai-responses` and `anthropic` fail exit 1 on 302 without following).
  Smoke-test with `freehand check`.
- On new sessions only, `--effort <level>` exits 2 on unsupported levels before calling the model (`--resume`/`-c`
  skips the startup check, so ordinary unsupported levels are not rejected locally); always pass it and record launch
  flags. On `openai-chat`, FreeHand sends the effort level only for built-in hosts/models (`runtime/providers.py`);
  unlisted endpoints accept `--effort` and save it in session `config.json` without sending it unless set via
  `request_extra` (verify with `freehand trace <id> --request 1`). `persistent` is opt-in only (API-key OpenAI
  Responses on supported models, up to 24h; custom bases and `openai-chat` fail pre-call exit 2 `invalid_request` on
  new sessions, or exit 1 without `error_code` on `--resume`/`-c`; ChatGPT sign-in rejected *(read, not run)*).
- **No approvals/sandbox:** commands run as the user (only global `hooks.pre_bash` gates them). Brief limits are
  unenforced.
- **Pre-trust owned folders:** an untrusted folder blocks interactive launch (and skips `AGENTS.md`/skills in `-p`).
  Only for authorized folders (`AGENTS.md` § Authority), while no FreeHand process writes config, key by resolved git
  top-level (per worktree):

  ```sh
  f=${FREEHAND_HOME:-"$HOME/.freehand"}/config.json
  k=$(git -C '<folder>' rev-parse --show-toplevel 2>/dev/null || (cd '<folder>' && pwd -P))
  jq --arg k "$k" '.projects[$k] = "trusted"' "$f" > "$f.tmp" && mv "$f.tmp" "$f"
  ```

- **Orca terminal checks:** omit `exec` so exits remain readable; verify both Orca `worktreeId` and FreeHand's actual
  `cwd` in `session.json`. Orca does not recognize FreeHand (`agentIdentity: null`), so check `--screen` (`esc to
  interrupt` = working; `✓ Worked for …` above empty `› Ask anything` = idle).

## Instruction files it loads

Injected into the first user message:
- `~/.freehand/AGENTS.md` always; in trusted folders, `AGENTS.md` (else `CLAUDE.md`, configurable via
  `instruction_fallbacks`) from git root to cwd (40k char cap per file; `@` imports stay literal).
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

Works from any cwd (executes in the stored `cwd`); keeps provider/endpoint from the session's saved `config.json`
(ignoring CLI `--provider`/`--api-base`/`--api-key-env` and global `config.json`), while `--model`/`--effort`
override for that run only. `--fork` (with `--resume` / `-p`) creates a new session and leaves the original session's
files untouched. Never `-c`, and never open one session from two processes simultaneously.

## End a session

After collecting the report, press Ctrl-D once at an idle, empty prompt.

## Transcripts

`${FREEHAND_HOME:-~/.freehand}/sessions/<id>/` (`transcript.json` is the live model transcript, alongside
`log/journal.jsonl`, `config.json`, `.state/meta.json`, `log/outputs/`; raw traces in `trace/<id>/`). `freehand gc`
runs only when invoked: trash and tool outputs >30d, orphaned traces at any age.

**Folders worked in** (`set-up`):

```sh
home=${FREEHAND_HOME:-"$HOME/.freehand"}
find "$home/sessions" -maxdepth 2 -name session.json -type f -exec jq -r .cwd {} + 2>/dev/null | sort -u
```

## How a worker reports back

- **As worker:** plain-terminal report block (`adapters/multiplexers/orca.md` § How you learn a session finished).
  FreeHand has no native file tool—instruct literal single-quoted heredoc writes (`cat <<'EOF' > '<path>'`) so the shell
  never expands report text. Sends run unasked.
- **As Lead over Orca supervised children:** check `run-current`, record child Run/task/dispatch ids beside
  `freehand:<id>`, note `--worktree current` picks the Orca workspace rather than FreeHand's cwd, and collect mail
  manually next turn via `check` (`--peek` first)—no auto-wake is established.

## Remaining usage

`freehand status` shows auth token expiry, not quota windows. `freehand stats [--days 7] [--by-model]` sums local
tokens/API estimates (`.state/meta.json` holds per-session counts). On a shared ChatGPT account, use `codex.md`
§ Remaining usage as a quota proxy only after confirming the same pool *(read, not run)*.

## Gotchas

- **Global `hooks.pre_bash`:** inspects raw command text including heredocs (a tripwire, not a boundary).
- **Session limits:** interactive sessions start uncapped (`max_turns`/`max_cost_usd` in global config do not apply;
  edit session `config.json` while idle).
- **MCP:** servers come only from global `freehand mcp add` (final URLs, no redirects; remote OAuth via `freehand mcp
  login`/`logout`, invoked via `freehand mcp tools`/`call` in bash *(read, not run)*).
- **Snapshots / `/undo`:** `0.2.1+` records Git-ignored paths in new checkpoints so `/undo` keeps files such as `.env`
  when `.gitignore` changes, but ignored file contents are never backed up and undoing a pre-`0.2.1` checkpoint can
  still delete them: check the listed files before confirming *(pre-0.2.1 path read, not run)*.
