# OMP adapter

Version checked: OMP (oh-my-pi) 19.4.4

Release notes: `CHANGELOG.md` in the installed package (`$(dirname "$(readlink -f "$(which omp)")")/../CHANGELOG.md`)

Tool guide: `omp --help`, `omp models <provider>` and `omp config`

How a session runs on OMP (`omp`), a pi-family coding agent that runs any provider listed in
`~/.omp/agent/models.yml`, local OpenAI-compatible servers included. Its system prompt and tool schemas are small next
to the other harnesses', which leaves more of a local model's context for the task. Which provider, model and thinking
level a role uses is `local/Laima/setup.md`'s. The multiplexer adapter covers the terminal. Launch, reporting and the
session file hold under Orca; the rest is *(read, not run)* where marked.

## Launch with a brief

Under Orca, a supervised worker takes OMP directly; Orca runs `omp acp --model <provider>/<id>` and maps `--effort`
to OMP's thinking level:

```sh
orca orchestration worker-start ... --agent omp --model <provider>/<id> --effort <off|minimal|low|medium|high|xhigh|max> ...
```

In a plain terminal *(read, not run)*:

```sh
omp --approval-mode yolo --model <provider>/<id> --thinking <level> "Read <brief-file> and carry it out."
```

- Write the model as `<provider>/<id>` exactly as `omp models <provider>` lists it; a bare name is fuzzy-matched and
  can land on another provider's model.
- Pass the thinking level every time. A model's default level in `models.yml` must be one of its own efforts, so a
  provider whose models default to `low` thinks unless told `off`.
- A local server that holds one model at a time may answer with whichever model is loaded, whatever id the request
  names. Load the model the row names on the server before launching (`local/Laima/setup.md` names the command), and
  check it is still loaded when a session misbehaves.
- Under Orca's full access the worker runs its tools, its report send included, without stopping for approval; the
  session file still records `approvalMode: always-ask`. In a plain terminal, `--approval-mode yolo` is the bypass.
- OMP started in the home folder moves to a temporary folder unless given `--allow-home`; start it in the session
  folder.

## Instruction files it loads

*(read, not run, from the 19.4.4 source)* `AGENTS.md` and `CLAUDE.md` walking up from the session folder,
`.claude/CLAUDE.md`, `.agent/` and `.agents/` (rules, skills, `AGENTS.md`) walking up to the repository root,
project `.codex/` and `.omp/`, and at user level `~/.agent/`, `~/.agents/` and `~/.omp/agent/`. It does not read
`~/.claude/` or `~/.codex/`, so a user's global instruction file kept there does not reach an OMP worker: when the
task needs those rules, the brief names the file's path and asks the worker to read it first. Skills load from the
same `.agents/skills` folders, including `~/.agents/skills/`. Workspaces outside Laima load none of hers.

## Session id

Each session is one file, `~/.omp/agent/sessions/<cwd-slug>/<UTC timestamp>_<session id>.jsonl`, where the slug is
the session folder with `/` turned into `-` (home-relative); its `"type":"session"` line repeats the id and the
folder. After the first turn, take the newest file for the folder and record `omp:<session id>`:

```sh
ls -t ~/.omp/agent/sessions/-<folder-slug>/*.jsonl | head -1
```

Launch one OMP session at a time per folder until its id is recorded. In a plain terminal,
`--session-id <lowercase UUID>` names the session up front *(read, not run)*.

## Resume from a session id

*(read, not run)*

```sh
omp --approval-mode yolo --model <provider>/<id> --thinking <level> --resume <session-id> "<what changed and what is wanted now>"
```

Run in the session's original folder with its model and thinking flags. Never `-c` (it continues whichever session
last ran there).

## Transcripts

The session file above holds the whole conversation as JSON lines (`message`, `model_change`,
`thinking_level_change`, `custom`), with a folder of the same name beside it for attachments. No retention limit is
documented; `omp gc` collects garbage *(read, not run)*. Copy what a task needs into its record. **Folders worked in**
(for `set-up`): the folder names under `~/.omp/agent/sessions/`, each a session folder with `/` turned into `-`.

## How a worker reports back

It runs the send its brief gives in its bash tool (multiplexer adapter § How you learn a session finished). Under
Orca's full access it runs unasked and Orca delivers `worker_done` to the lead.

## Remaining usage

A local provider has no quota: before a launch, read the server's status (is it up, which model is loaded) with the
command `local/Laima/setup.md` names. For a cloud provider, `omp stats` shows usage statistics *(read, not run)*.

## Gotchas

- **One invalid provider block disables every custom provider.** `models.yml` validation fails on the whole file
  (for example `Provider <name>: baseUrl is required`), and `omp models <provider>` then lists nothing. Before a
  launch on a custom provider, check that command lists the model.
- **Starting prompt:** the default system prompt plus tool schemas take roughly 11-12k tokens, which counts against
  a local model's context window.
- **Thinking-off mapping depends on the provider's `reasoningDisableMode`.** A mode the server does not honour turns
  `off` into the lowest effort; check the request on the wire or the model's reply speed when off seems ignored.
- `/exit` ends an interactive session *(read, not run)*; closing its tab or releasing the Orca worker ends it too.
