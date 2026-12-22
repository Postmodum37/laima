# Antigravity CLI adapter

Version checked: Antigravity CLI (agy) 1.6.1

Release notes: `agy changelog` (ahead of https://antigravity.google/docs/changelog)

Tool guide: `agy --help`, plus built-in skills `antigravity-guide` and `agy-customizations`

Argv, instruction loading, session tracking and gotchas for Antigravity CLI (`agy`). The multiplexer adapter covers the
terminal. Verified under Rex; launch, trust prompt, session id and reporting also hold under Herdr, cmux and Orca.
*(read, not run)* marks doc/`--help` facts not live-verified.

## Launch with a brief

```sh
agy --dangerously-skip-permissions --model <model> --effort <level> -i "Read <brief-file> and carry it out."
```

- `-i` starts interactively with that first turn (`-p` exits after one answer); `@file` is not expanded *(read, not
  run)*.
- **Trusting authorized folders without polluting settings:** if the resolved folder (`pwd -P`) is absent from
  `trustedWorkspaces` in `~/.gemini/antigravity-cli/settings.json` and `AGENTS.md` § Authority covers trusting it, pass
  `--settings '{"trustedWorkspaces":["<exact-folder>"]}'` so `-i` runs immediately without prompting. Otherwise omit
  `-i`, wait for trust + `idle`, then send the brief.
- Bypass is the worker default (`--mode plan` is unused—an upstream issue reports it executes *(read, not run)*).
- **Model & effort:** direct `agy` CLI takes unsuffixed `--model <family>` plus `--effort` (`none`, `low`, `medium`,
  `high`, `xhigh`, `max`, subject to `agy models`; cap tier/fallback, hold unsupported explicit picks:
  [effort rules](../../docs/model-routing.md#cross-harness-effort-translation)). Under Orca `worker-start`,
  `--effort xhigh` fails (`invalid_argument`, `#45701`)—pass the leveled model id without `--effort` (e.g.
  `--model gemini-4-neon-xhigh`,
  [`orca/reference.md`](../multiplexers/orca/reference.md#worker-start-settings-and-surfaces)).
- Read the folder's current id before launching (§ Session id) and launch only one `agy` session per folder at a time.

## Instruction files it loads

Loads `AGENTS.md`, `GEMINI.md`, `.agents/{AGENTS,GEMINI}.md` and `.agents/rules/` from cwd up to repo root (no
subfolders, no `CLAUDE.md`), plus `~/.gemini/`, `~/.gemini/config/` and `~/.gemini/config/rules/` (re-read each turn;
24,000-byte per-file cutoff; past 20k tokens largest files become pointers *(read, not run)*). Skills load from
`.agents/skills/`, `~/.gemini/skills/`, `~/.gemini/config/skills/`, `~/.gemini/antigravity-cli/skills/` and
`~/.agents/skills/` (`~/.gemini/` wins on collisions *(read, not run)*). Name project `CLAUDE.md` files in the brief
when needed.

## Session id

Under Orca supervised launch, the cache below never updates; run `adapters/multiplexers/orca/scripts/orca-view session-id
<dispatchId>` after turn 1. Elsewhere, read `~/.gemini/antigravity-cli/cache/last_conversations.json` (passed cwd and
`pwd -P`) before launch and after turn 1:

```sh
jq -r --arg d "<folder>" '.[$d] // empty' ~/.gemini/antigravity-cli/cache/last_conversations.json
```

Record `agy:<id>` once changed (one `agy` per folder at a time).

## Resume from a session id

```sh
agy --dangerously-skip-permissions --conversation <session-id> --model <model> --effort <level> \
  -i "<what changed and what is wanted now>"
```

Run in the original folder with its mode/model/effort flags. Never `-c`. Sessions whose transcript is under
Orca's `agy-sessions` folder cannot be opened with `agy --conversation` (only `agy acp` accepts `--app-data-dir`); resume
them in Orca instead (e.g. `orchestration send --to dispatch:<id>`).

## Transcripts

`~/.gemini/antigravity-cli/brain/<session-id>/.system_generated/logs/transcript.jsonl` (and `transcript_full.jsonl`;
under Orca, use the path from § Session id; no documented retention cap). **Folders worked in** (`set-up`):
[`agy/reference.md`](agy/reference.md#folders-worked-in-for-set-up).

## How a worker reports back

Runs unasked under bypass (`auto` mode and file publication are unverified).

## Remaining usage

```sh
agy usage --json | jq -c '.command.data.groups[]
  | {name, buckets: [.buckets[] | {window, remaining_fraction, reset_time}]}'
```

Spends no quota; read JSON (text rounds 99.5% to 100%). Readings can lag/alternate—take 2–3 samples a few seconds apart
and keep the lowest `remaining_fraction`. Under cmux with agy hooks off, prefix `CMUX_ANTIGRAVITY_HOOKS_DISABLED=1`.
Details: [`agy/reference.md`](agy/reference.md#usage-details-and-session-spend).

## Gotchas

- `/compact <focus>` steers summary and continues; bare `/compact` stops. `/btw` keeps lookups out of history;
  `/context` shows token load *(read, not run)*.
- **Trust prompt:** triggers in any folder not explicitly in `trustedWorkspaces` (ancestors don't count; `Yes, I trust
  this folder` selected first; answering yes persists permanently). Apply `AGENTS.md` § Authority.
- **Plugins & privacy:** spec-format plugin `hooks.json` runs locally (not shown in `/hooks` *(read, not run)*). Omit
  the signed-in email/plan printed on the start screen from records.
- **Bypass footer & plain Laima:** footer still displays `auto` under bypass. Run plain `agy` in the Laima clone with no
  custom primary agent wrapper. `/exit` or closing the tab ends the session.
- **Orca native chat `schedule`:** never use `agy`'s built-in `schedule` in Orca native chat (leaves `Working...` active
  and blocks incoming prompts); terminal `agy` is unaffected.
- Status/OSC 7501 and 10s background-task behavior: [`agy/reference.md`](agy/reference.md#extended-gotchas).
