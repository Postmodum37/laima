# Laima

Laima is the coordinator you talk to instead of checking every agent yourself: she briefs visible worker
sessions across your projects, checks their reports against the facts, and brings back only decisions,
each with a recommendation. She is plain Markdown instructions and small local helper scripts — no daemon,
no database, nothing running when you close the tab.

> Early, macOS only today — see [Requirements](#requirements) for supported harnesses and multiplexers.

*The name is the Baltic goddess of fate and good fortune; in Lithuanian, kin to laimė: luck, happiness.*

```text
you -> Laima (coordinator)
         |  briefs workers, checks reports
         v
  lead / worker / fast-worker / reviewer / advisor
         |
         v
  your projects  -- lessons -->  local/ (your private vault)
```

Illustrative — what using her feels like:

> **Waiting on you**
> - **Retry limit** — open the setting follow-up today while we both remember why, or leave it
>   hardcoded? *(asked 10:15)*
>
> The export fix went in at 11:47, approved on the first pass — after yesterday's three rounds with
> the reviewer I'll take that. The release is still to do; I'll follow it unless you'd rather.

- **Architecture.** Diagrams, flows and the reasons behind them: [docs/architecture/](docs/architecture/README.md).
- **Plain files.** Workflows, actions, roles, guides, skills and adapters in Markdown — read and change all of it.
- **Bring your own harness.** Claude Code, Codex, Antigravity or OMP can coordinate (see [Requirements](#requirements)
  for what is live-verified); workers may use any supported harness and provider, local models included. She brings no
  harness or tools of her own.
- **Visible sessions.** Workers are ordinary multiplexer sessions in each project — watch, answer
  or take over a tab.

A second session observes unless explicitly given a task. To switch coordinators, stop the first and designate
its successor so only one session acts on reports and writes the vault.

## Quick start

Pick one multiplexer first: [Herdr](https://github.com/herdrdev/herdr-app) is recommended for a first
run; [Orca](https://github.com/stablyai/orca), [cmux](https://github.com/manaflow-ai/cmux) and
[Rex](https://www.superlogical.com/rex/docs/installation) also work. Start Laima inside that
multiplexer's terminal (or an Orca Chat tab): cmux runs inside its own terminal under its default
policy, and Rex needs beta access. Install `git`, `jq` and `python3` (on macOS, e.g.
`brew install git jq python3`): `jq` and `python3` are used by the adapters and core helper scripts,
not by `git clone` itself.

**1. Clone Laima, clear of any ancestor `CLAUDE.md`.** Clone where no folder above it holds a
`CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` (your own `~/.claude/CLAUDE.md` does not count):

```sh
git clone <repository-url> laima
cd laima
d=$(pwd -P); while :; do for f in CLAUDE.md .claude/CLAUDE.md CLAUDE.local.md; do
  [ -f "$d/$f" ] && [ "$d/$f" != "$HOME/.claude/CLAUDE.md" ] && echo "$d/$f"; done
  [ "$d" = / ] && break; d=$(dirname "$d"); done
```

Expected output is empty. If it prints a path, clone elsewhere (or remove that `CLAUDE.md`) before
starting Claude Code — such a file shadows Laima's `AGENTS.md` and switches her off without a message.

**2. Open your harness from the clone, in your multiplexer.** Run `claude`, `codex`, `agy` or `omp` from
the clone folder. Codex, `agy` and `omp` load `AGENTS.md` directly; Claude Code reads `AGENTS.md` by
default, but only where none of the three `CLAUDE.md` files above shadows it in that folder. Codex also
reads `.codex/config.toml` once the clone is trusted (under Herdr, start it with `codex --no-daemon`);
some harnesses ask you to trust the folder on first launch. A plain answer means `AGENTS.md` did not
load: in Claude Code, `/context` lists it under Memory files; in Codex, `/status` names it on its
`Agents.md` line; in OMP, `omp render-system` includes it.

**3. Say hello; the first turn runs `set-up`.** It is a short, resumable interview — you, your projects,
and which harness and model runs each role — and it is safe to re-run. Before it writes, know what it
creates: a private `local/` folder (a git repository of its own, never pushed) inside the clone, and a
staging folder outside the clone for sessions with no project or without vault access. Give Laima's own
session a capable model: in a fixture, a small model skipped the task record and did the worker's work
itself, and `set-up` warns about that choice.

- **Update:** `git pull`. Git ignores your private files in `local/` (except the five core `AGENTS.md`
  guides), so your vault is untouched; then ask her to run `set-up` after a core update. Coming from v0.2.0,
  an earlier `main` or the `rework/full` branch, follow [Upgrading to v0.3.0](docs/migrating-to-v0.3.0.md).
- **Remove:** have her finish or drop open tasks first, then delete the clone and the staging folder.
  Removing the clone leaves the harnesses' trusted-folder records and any companion-skill symlinks you
  made (see [Making her yours](#making-her-yours)).

## Why

With agent sessions open in several projects at once, the code stops being the hard part. The hard part
is knowing what each session is doing, which one waits on you, and carrying what each project taught
into the next task. Laima holds that: each task gets a record and each day a log in your vault; she
reads your rules and a project's note before she briefs its workers, and brings you only decisions.

She is built on four goals:

- **Lean.** Plain Markdown instructions and small local helper scripts in a fixed folder structure,
  and nothing to keep running.
- **Portable by design.** The core describes the work in general terms; an adapter says how each tool
  does it, and a new tool can be added with its own adapter.
- **Structure for everyone, the rest yours.** The core is the same for every user. Everything about
  you, your projects and your additions lives in `local/`, which never leaves your machine.
- **Fits what you already have.** She works under your global instructions and skills and each
  project's rules, issue tracker and definition of done, and asks once where they are silent.

### What Laima is not

- **Not an application or a service.** Nothing runs when no session is open. She looks at your sessions
  when you talk to her, and a dated task comes up when a session starts on or after its day.
- **Not a sandbox or a guard.** By default she launches workers in the harness's bypass mode, so they
  do not stop for a permission on every command; your setup can name another mode for any role. Her
  limits are written instructions, and nothing enforces them.
- **Not a notification system.** Your multiplexer can alert you when an agent waits on you, and she
  relies on that; each adapter says what it covers.
- **Not an inbox, and not a voice of yours.** She takes work from you and never posts to a chat
  service: she drafts the message and hands it to you.
- **Not an installer.** She adds nothing to your global configuration (beyond a harness's own record
  of a folder she trusted) or to your projects' files. One exception is cmux's own: in a cmux terminal
  its `agy` wrapper adds cmux's hooks to your Antigravity CLI configuration, and `set-up` asks you once
  whether to keep them.

### How Laima differs

| | In-harness subagents | Daemon frameworks | Laima |
|---|---|---|---|
| Who you talk to | One harness session | The orchestrator, via its own UI/API | One coordinator session you have open |
| Where workers run | Hidden inside that session | Its own workers, often unseen | Visible multiplexer sessions, in each project |
| When nothing is open | Nothing runs | Daemon keeps running, holds state | Nothing runs; files on disk only |
| Memory | That harness's memory | Its database/state store | Records and a vault you can read and edit |

## Requirements

macOS is the only system she has run on; Linux is untried. One harness and one multiplexer is enough:
with one provider a review runs in a fresh session, and with several a reviewer can use another
provider. Each adapter holds its `Version checked:` line and the deep mechanics.

`set-up` lists a harness or multiplexer without an adapter (tmux, Zellij, …) as found and unusable
until one is written — see the [authoring guide](docs/authoring.md#adapter-document).

### Harnesses

| Tool | Limits |
|---|---|
| [Claude Code](https://claude.com/product/claude-code) · [adapter](adapters/harnesses/claude-code.md) | Coordinator and worker use run; skills/permissions follow your setup. |
| [Codex CLI](https://github.com/openai/codex) · [adapter](adapters/harnesses/codex.md) | Worker and scoped coordinator use run; delivery varies with prompt and multiplexer. |
| [Antigravity CLI](https://antigravity.google) (`agy`) · [adapter](adapters/harnesses/agy.md) | Worker and plain-`agy` coordinator use run; default-permission path unverified. |
| [OMP](https://github.com/can1357/oh-my-pi) (`omp`) · [adapter](adapters/harnesses/omp.md) | Worker use run (Orca and terminal, cloud and local models); coordinator use and default-permission path unverified. |
| [FreeHand](https://github.com/microsoft/FreeHand) (`freehand`) · [adapter](adapters/harnesses/freehand.md) | Worker and lead use in an Orca terminal tab run; no approvals or sandbox; coordinator, ACP and other multiplexers unverified. |

### Multiplexers

| Tool | Limits |
|---|---|
| [Herdr](https://github.com/herdrdev/herdr-app) · [adapter](adapters/multiplexers/herdr.md) | Suggested first run; some harnesses wait on report publication. |
| [Rex](https://www.superlogical.com/rex/docs/installation) · [adapter](adapters/multiplexers/rex.md) | Live Codex/Claude Code sessions run; notification/reboot paths read, not run; paste is not draft-safe. |
| [cmux](https://github.com/manaflow-ai/cmux) · [adapter](adapters/multiplexers/cmux.md) | Smoke tests incl. a request-to-finish fixture; start in a cmux terminal. |
| [Orca](https://github.com/stablyai/orca) · [adapter](adapters/multiplexers/orca.md) | Supervised workers/native-chat coordinator run; reboot recovery, supervised ask/reply, bot handoff not yet run. |

Those checks cover the named paths. Combined harness and multiplexer behaviour, coordinator recovery and
prompt handling have narrower coverage.

## How she works

A task is one thing you asked for. She answers a quick lookup herself; otherwise she picks the workflow and
actions it needs, hands the work to one worker or to a Lead who owns it end to end, checks each report
against the facts, and closes the task only when they show it done: a commit, a pull request, a test
result, the file as it stands. Everything is written down when it happens — a record per task beyond a
quick answer, one log file per day in `local/`.

### Workflows, actions and roles

A role is what kind of session it is, an action is what kind of job it does, and a workflow orchestrates
sessions and actions into a sequence: who carries each step, who receives each handoff, where you approve.
Judgment that several steps share (briefing, code search, delegation, verification, handoffs) lives in `guides/`.

| Workflow | Use when |
|---|---|
| [Answer](workflows/answer.md) | A short answer that leaves a decision or follow-up worth a record. |
| [Incident](workflows/incident.md) | Delay causes harm: impact and relief before cause. |
| [Investigate](workflows/investigate.md) | You want to know what is happening in your code, systems or logs, and why; it stops at a recommendation. |
| [Research](workflows/research.md) | You want to know what is known outside your projects. |
| [Build](workflows/build.md) | A change, clear enough to brief: build, separate review, verify, ship. |
| [Planned build](workflows/planned-build.md) | Design first: plan, your approval, a fresh build session, separate review, ship. |
| [Review](workflows/review.md) | You want existing work judged: a pull request, your own change, a plan or a design. |

| Action | Use when |
|---|---|
| [Triage](actions/triage.md) | Delay causes harm: establish impact and relief before deep diagnosis. |
| [Explore](actions/explore.md) | The next decision depends on what exists. |
| [Investigate](actions/investigate.md) | You want to know what is happening in your code, systems or logs, and why. |
| [Research](actions/research.md) | You want to know what is known outside your projects: documentation, the web, other projects. |
| [Plan](actions/plan.md) | A change needs its design agreed before it is made. |
| [Build](actions/build.md) | You want a change made. |
| [Review](actions/review.md) | Work is judged in a separate session: a pull request, a change, a plan or a design. |
| [Verify](actions/verify.md) | A result needs its evidence checked. |
| [Ship](actions/ship.md) | A verified change is delivered within its grant. |

### Roles

| Role | Purpose |
|---|---|
| [Lead](roles/lead.md) | Owns a multi-step task end to end: works itself or delegates to child sessions within its brief's bounds, verifies them and releases them. |
| [Worker](roles/worker.md) | Owns one bounded result: an investigation, research note, plan or change. |
| [Fast worker](roles/fast-worker.md) | Finishes a mechanical slice with an objective check. |
| [Reviewer](roles/reviewer.md) | Judges work it did not make; finds what is wrong or risky, does not fix. |
| [Advisor](roles/advisor.md) | On request, follows a named session while its next decision can still change. |

Workers run in your project's workspace under its instructions (and nothing of Laima's); the brief carries
the task context and points to any extra rules a harness does not load on its own. A Lead also reads Laima's
workflows, guides, actions and roles directly, and the vault files its brief points to once its model is
cleared for them. Without asking, Laima launches sessions, creates workspaces and — where user rules,
project instructions or the project note confirm a branch-and-PR workflow — commits, pushes a branch and
opens a pull request. Only on your word does she merge or deploy; your rules or a project note can widen or
narrow that ([`AGENTS.md`](AGENTS.md) § Authority).

### Walk through a pull request review

You ask, “Review the retry change in the file importer before it merges.” This illustrative walkthrough
uses an invented project to show how a pull request review flows.

1. Laima opens a task record and pins the reviewer to the pull request head. The reviewer checks that
   revision in its own tab, drafts findings there (one shows how a retry can upload a file twice), and
   hands findings and verdict to Laima first.
2. Laima delivers findings, recommendation and report link in her own conversation before the reviewer
   prompts you to pick drafts (or respects it if you open the reviewer's tab first). You discuss that
   finding in the reviewer's tab and approve only its inline comment; the reviewer posts the approved
   text on the pinned head and sends Laima a second handoff with the link.
3. Laima checks the posted comment and reviewed head, tells you the outcome, and records it. She keeps
   the reviewer open while you use its tab, then closes it.

If you ask for two providers, a primary reviewer and a second reviewer on the other provider review the
same pin, and only the primary can post on a pull request. Right before any prompt to post, the posting is
settled against the pull request's current head and your latest review — settled means no prompt,
open means you are asked — and nothing is posted without your yes. Any code change or merge follows its
own project rules. See the [review action](actions/review.md).

## What is where

- [`AGENTS.md`](AGENTS.md): how Laima works, written for her — the entry point to understand or change her.
- [`persona.md`](persona.md), `workflows/`, `guides/`, `actions/`, `roles/`, `adapters/`, `docs/`,
  `templates/`: the tracked core.
- `.agents/skills/`: the eight tracked skills — `authoring` (create or edit a core file), `consolidate`
  (file what closed tasks taught and fold old logs), `finish` (close a task when its last step reports),
  `hygiene` (audit context bloat, startup pruning and tool drift), `launch` (start, resume or adopt a
  session), `preview` (show how a task would be split, staffed and briefed, and start it only on your
  word), `set-up` (first run and repairs) and `wrap-up` (end the day, check nothing is dropped, opt-in
  retrospective) — plus their helper `scripts/`. `.claude/skills/` holds a relative symlink to each skill
  folder for harnesses that look there.
- `adapters/harnesses/` and `adapters/multiplexers/`: one file per supported tool, with optional
  `reference.md` detail; multiplexers also carry `gotchas.md`, helper `scripts/` where needed, and for
  Herdr and cmux a companion skill beside the adapter.
- [`.codex/config.toml`](.codex/config.toml): Codex defaults for Laima's own session, loaded once the
  clone is trusted.
- `templates/`: starter files `set-up` copies into a new vault (`index.md`, `persona.md`, `registry.md`,
  `setup.md`, `user.md`).
- `docs/`: the [authoring guide](docs/authoring.md), [testing guide](docs/testing.md),
  [architecture](docs/architecture/README.md), [structure map](docs/architecture/structure.md) of where
  each kind of file lives in the core and vault, and [decision records](docs/architecture/decisions/README.md).
- Model selection: [routing guide](docs/model-routing.md) for choosing a model and effort,
  [December 2026 report](docs/model-routing-2026-12.md) for model profiles, billing and findings, and
  [benchmark comparison and addenda](docs/model-routing-2026-12.md#comparison) for the benchmark data and
  sources.
- [`CONTRIBUTING.md`](CONTRIBUTING.md): what a contribution needs before its pull request.
- `local/`: five tracked vault guides (`local/work/AGENTS.md` and `local/Laima/{,log/,knowledge/,projects/}AGENTS.md`)
  plus your private untracked vault — you, your projects, task records, the log and your notes. It is its
  own git repository, never pushed, committed by `set-up`, `finish` and `wrap-up` so a bad write can be
  undone. `local/work/` holds one folder per task (its record beside the briefs, reports and plans its
  sessions wrote, archived whole); `local/Laima/` holds operating context, knowledge, cross-task design
  decisions, project notes and the daily log.

## Testing and verification

The tracked core includes deterministic lints, unit tests and isolated behavioral harnesses (run from the
clone root):

```sh
.agents/skills/authoring/scripts/check-core --files-only           # core invariants, wrap and leak checks
.agents/skills/authoring/scripts/check-core --range main..HEAD     # same, plus commit messages in range
.agents/skills/wrap-up/scripts/check-vault --vault local --include-archive --structure
.agents/skills/hygiene/scripts/measure-context                     # startup and skill-description byte totals
docs/testing/laima-eval                                            # 5-gate fitness scoreboard
```

- `laima-eval` runs five gates in one command: core invariants (`check-core`), startup and skill-description
  byte budgets (`measure-context`), vault lint (`check-vault` + `open-tasks` on a live vault or an ephemeral
  `make-fixture` vault), unit tests under `docs/testing/scripts/` (the core twelve on every run, plus any
  module the change touches; `--all-tests` runs every retained module), and skill `cases.md` lint (add
  `--triggers` for opt-in trigger classification).
- `docs/testing/laima-replay` runs portable Core-Alone dual-slot A/B behavioral verification against the
  golden scenarios in [`docs/testing/evals/`](docs/testing/evals/README.md).
- Manual throwaway-slot scenarios (`docs/testing/make-fixture`) and when each check applies are documented
  in [`docs/testing.md`](docs/testing.md).

## Making her yours

- Who she is to you: your persona file in the vault. Your rules: your user file. The harness and model
  for each role: your setup file (see the [model routing reference](docs/model-routing.md) when choosing
  models and efforts across available providers). Rules for one project: a note in your projects folder.
  All live under `local/Laima/`; the persona, user and setup files are seeded by `set-up` from `templates/`.
- A workflow, guide, action, role or skill of your own lives in the vault too, so it survives core updates.
  A guide, action or role named like a core file layers over it (`local/Laima/{guides,actions,roles}/`);
  workflows (`local/Laima/workflows/`) and skills (`local/Laima/skills/my-*`) only add under new names.
  Where each goes is in [Core or local](docs/authoring.md#core-or-local).
- Notes of your own beside hers: keep the folder in `local/` as a plain folder, list it in your user
  file with who writes there and how, and she reads it and writes there only as that line says.
- The core changes through her `authoring` skill, for a miss that happened or because you ask.
- Herdr or cmux know-how in your other sessions too: link the multiplexer companion skill under
  `adapters/multiplexers/<multiplexer>/` into `~/.claude/skills/<multiplexer>` and
  `~/.agents/skills/<multiplexer>` (Rex and Orca ship their own skills). Those sessions then read the core
  folder as it stands: a `git pull`, or an uncommitted edit, changes what they read.

## Contributing

Issues and pull requests are welcome — read [`CONTRIBUTING.md`](CONTRIBUTING.md) first: what belongs in
the core, how a change fits the goals, and how to test it. Found a bug? Use the
[bug report form](.github/ISSUE_TEMPLATE/bug_report.yml) (harness, multiplexer, models, what happened,
what you expected).

## License

MIT. See [`LICENSE`](LICENSE).
