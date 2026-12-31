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
  lead / worker / fast-worker / reviewer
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

- **Plain files.** Workflows, roles, verification, skills and adapters in Markdown — read and change all of it.
- **Architectural decisions.** Short ADRs for hard-to-reverse boundaries live in [docs/adr/](docs/adr/).
- **Bring your own harness.** Claude Code, Codex, Antigravity or OMP can coordinate (see [Requirements](#requirements)
  for what is live-verified); workers may use any supported harness and provider, local models included. She brings no
  harness or tools of her own.
- **Visible sessions.** Workers are ordinary multiplexer sessions in each project — watch, answer
  or take over a tab.

A second session observes unless explicitly given a task. To switch coordinators, stop the first and designate
its successor so only one session acts on reports and writes the vault.

## Quick start

Pick one multiplexer first: [Orca](https://github.com/stablyai/orca) and
[Herdr](https://github.com/herdrdev/herdr-app) are the recommended ones,
[Rex](https://www.superlogical.com/rex/docs/installation) comes second, and
[cmux](https://github.com/manaflow-ai/cmux) also works. Start Laima inside that
multiplexer's terminal (or an Orca Chat tab): cmux runs inside its own terminal under its default
policy, and Rex puts `rex` on `PATH` only inside its own terminals. Install `git`, `jq` and `python3`
(on macOS, e.g. `brew install git jq python3`): `jq` and `python3` are used by the adapters and core
helper scripts, not by `git clone` itself.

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
default, but only where none of the three `CLAUDE.md` files above shadows it in that folder or an
ancestor. Codex also reads `.codex/config.toml` once the clone is trusted (under Herdr, start it with
`codex --no-daemon`); some harnesses ask you to trust the folder on first launch. A plain answer means
`AGENTS.md` did not load: in Claude Code, `/context` lists it under Memory files; in Codex, `/status`
names it on its `Agents.md` line; in OMP, `omp render-system` includes it; in `agy`, `/skills` lists
Laima's workspace skills and `/context` shows `Rules` tokens after the first turn (`agy` does not list
`AGENTS.md` by path).

**3. Say hello; the first turn runs `set-up`.** It is a short, resumable interview — you, your projects,
and which harness and model runs each role — and it is safe to re-run. Every provider you pick there may
see your vault, work and customer data; name any that should not. Before it writes, know what it creates: a
private `local/` folder (a git repository of its own, never pushed) inside the clone, and a staging folder
outside the clone for sessions that have no project or cannot write to the vault. Give Laima's own session a
capable model: in a fixture, a small model skipped the task record and did the worker's work itself.

- **Update:** `git pull`. Git ignores your private files in `local/` (except the five core `AGENTS.md`
  guides), so your vault is untouched; then ask her to run `set-up` after a core update. (Upgrading from pre-v0.3.0
  tags? Read `git show v0.3.0:docs/migrating-to-v0.3.0.md`.)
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
- **Not an installer without your yes.** She asks before she installs, updates or changes a harness, and
  adds nothing else to your global configuration (beyond a harness's own record of a folder she trusted)
  or to your projects' files. One exception is cmux's own: in a cmux terminal its `agy` wrapper adds
  cmux's hooks to your Antigravity CLI configuration.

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
until one is written — see the [authoring guide](docs/authoring.md#checklists).

### Harnesses

| Tool | Limits |
|---|---|
| [Claude Code](https://claude.com/product/claude-code) · [adapter](adapters/harnesses/claude-code.md) | Coordinator and worker use run; skills/permissions follow your setup. |
| [Codex CLI](https://github.com/openai/codex) · [adapter](adapters/harnesses/codex.md) | Worker and scoped coordinator use run; delivery varies with prompt and multiplexer. |
| [Antigravity CLI](https://antigravity.google) (`agy`) · [adapter](adapters/harnesses/agy.md) | Worker and plain-`agy` coordinator use run; default-permission path unverified. |
| [OMP](https://github.com/can1357/oh-my-pi) (`omp`) · [adapter](adapters/harnesses/omp.md) | Worker use run (Orca and terminal, cloud and local models); coordinator use and default-permission path unverified. |
| [pi](https://github.com/earendil-works/pi) (`pi`) · [adapter](adapters/harnesses/pi.md) | Worker use run under Herdr with one cloud model; coordinator use only on a throwaway copy with a small model; no approvals, sandbox or subagents. |
| [FreeHand](https://github.com/microsoft/FreeHand) (`freehand`) · [adapter](adapters/harnesses/freehand.md) | Worker and lead use in an Orca terminal tab run; no approvals or sandbox; coordinator, ACP and other multiplexers unverified. |

### Multiplexers

| Tool | Limits |
|---|---|
| [Orca](https://github.com/stablyai/orca) · [adapter](adapters/multiplexers/orca.md) | Recommended. Supervised workers with ask/reply and native-chat coordinator run; reboot recovery and bot handoff not yet run. |
| [Herdr](https://github.com/herdrdev/herdr-app) · [adapter](adapters/multiplexers/herdr.md) | Recommended. Direct reporting via `hc send` or Codex queue. |
| [Rex](https://www.superlogical.com/rex/docs/installation) · [adapter](adapters/multiplexers/rex.md) | Live Codex/Claude Code sessions run; notification/reboot paths read, not run; paste is not draft-safe. |
| [cmux](https://github.com/manaflow-ai/cmux) · [adapter](adapters/multiplexers/cmux.md) | Smoke tests incl. a request-to-finish fixture; start in a cmux terminal. |

Those checks cover the named paths. Combined harness and multiplexer behaviour, coordinator recovery and
prompt handling have narrower coverage.

## How she works

A task is one thing you asked for. She answers a quick lookup herself; otherwise she picks the workflow
it needs, hands the work to one worker or to a Lead who owns it end to end, checks each report
against the facts, and closes the task only when they show it done: a commit, a pull request, a test
result, the file as it stands. Everything is written down when it happens — a record per task beyond a
quick answer, one log file per day in `local/`.

### Workflows, roles and verification

Laima's declarative layer lives in three files under `core/`: [`workflows.md`](core/workflows.md) (the seven
task workflows and their `Done when`), [`delegation.md`](core/delegation.md) (roles, preview, model-routing
pass-through, briefing and handoffs) and [`verification.md`](core/verification.md) (evidence standards and
independent review).

| Workflow | Use when |
|---|---|
| Answer | A short answer that leaves a decision or follow-up worth a record. |
| Incident | Delay causes harm: impact and relief before cause. |
| Investigate | You want to know what is happening in your code, systems or logs, and why; stops at a recommendation. |
| Research | You want to know what is known outside your projects. |
| Build | A change, clear enough to brief: build, separate review, verify, ship. |
| Planned build | Design first: plan, your approval, a fresh build session, separate review, ship. |
| Review | You want existing work judged: a pull request, your own change, a plan or a design. |

| Role | Purpose |
|---|---|
| Lead | Owns a task with more than one step to its end: does the work itself, starts its own reviewer or parallel sessions within its brief's bounds, and returns one result. |
| Worker | Owns one bounded result: an investigation, research note, plan or change. |
| Fast worker | Finishes a mechanical slice with an objective check. |
| Reviewer | Judges work it did not make; finds what is wrong or risky, does not fix. |

Workers run in your project's workspace under its instructions (and nothing of Laima's); the brief carries
the task context and points to any extra rules a harness does not load on its own. A Lead also reads Laima's
`core/` files directly, and the vault files its brief points to. Every session starts with a one-line card: its
role and model, why not the nearest other model, and what it brings back. For new multi-session or
consequential tasks, Laima shows it and asks first; a single reversible session starts right away. Within that
scope she creates workspaces and —
where your rules, the project note or a registered project's docs confirm a branch-and-PR workflow — commits,
pushes a branch and opens a pull request. Live host/DB changes, merges and deploys wait for your word; your rules
or a project note can widen or narrow that ([`AGENTS.md`](AGENTS.md) § Authority).

### Walk through a pull request review

You ask, “Review the retry change in the file importer before it merges.” This illustrative walkthrough
uses an invented project to show how a pull request review flows.

1. Laima opens a task record and pins a fresh reviewer to the pull request head. The reviewer checks the live
   head, the pull request's state and your latest review, judges that revision in its own tab, and writes
   findings and comment drafts (one shows how a retry can upload a file twice) into its report.
2. Laima confirms the serious findings herself, then gives you the findings, her recommendation and the
   drafts. You approve one inline comment and drop the rest.
3. Only the text you approved is posted, on the head you approved it for. Laima checks the posted link, tells
   you the outcome, records it and closes the reviewer.

If you ask for two providers, two reviewers on different harnesses start from the same facts. The first runs the
shared checks and collects the second report, and Laima confirms both before she gives you a verdict. Nothing is
posted without your yes, and any code change or merge follows its own project rules. See
[`core/verification.md`](core/verification.md).

## What is where

- [`AGENTS.md`](AGENTS.md): how Laima works, written for her — the entry point to understand or change her.
- [`persona.md`](persona.md), `core/`, `adapters/`, `docs/`, `templates/`: the tracked core.
- `.agents/skills/`: the eight tracked skills — `authoring` (create or edit a core file), `consolidate`
  (file what closed tasks taught and fold old logs), `finish` (close a task when its last step reports),
  `hygiene` (audit context bloat, startup pruning and tool drift), `launch` (start, resume or adopt a
  session), `promote` (find local rules and lessons that belong in the core), `set-up` (first run and
  repairs) and `wrap-up` (end the day, check nothing is dropped, offer to stop asking or doing by hand what
  keeps repeating, opt-in retrospective) — plus their helper `scripts/`. `.claude/skills/` holds a relative
  symlink to each skill folder for harnesses that look there.
- `adapters/harnesses/` and `adapters/multiplexers/`: one file per supported tool, with optional
  `reference.md` detail; harnesses also carry a `setup.md` (install, sign-in and suggested settings);
  multiplexers also carry `gotchas.md`, helper `scripts/` where needed, for Herdr and cmux a companion
  skill beside the adapter, and for Orca a skill that brings the user's bots to Laima.
- [`.codex/config.toml`](.codex/config.toml): Codex defaults for Laima's own session, loaded once the
  clone is trusted.
- `templates/`: starter files `set-up` copies into a new vault (`index.md`, `persona.md`, `registry.md`,
  `setup.md`, `user.md`), and the task record that `task open` fills (`record.md`).
- `docs/`: the [authoring guide](docs/authoring.md), [decision records](docs/adr/), and model selection
  ([routing guide](docs/model-routing.md) + [December 2026 snapshot](docs/model-routing-2026-12.md)).
- `tests/`: unit tests for core helper scripts.
- [`CONTRIBUTING.md`](CONTRIBUTING.md): what a contribution needs before its pull request.
- `local/`: five tracked vault guides (`local/work/AGENTS.md` and `local/Laima/{,log/,knowledge/,projects/}AGENTS.md`)
  plus your private untracked vault — you, your projects, task records, the log and your notes. It is its
  own git repository, never pushed, committed by `set-up`, `finish` and `wrap-up` so a bad write can be
  undone. `local/work/` holds one folder per task (its record beside the briefs, reports and plans its
  sessions wrote, archived whole); `local/Laima/` holds operating context, knowledge, cross-task design
  decisions, project notes and the daily log.

## Testing and verification

The tracked core includes deterministic lints and unit tests for its helper scripts (run from the clone root):

```sh
.agents/skills/authoring/scripts/check-core --files-only           # core safety, symlink and leak checks
.agents/skills/authoring/scripts/check-core --range main..HEAD     # same, plus commit messages in range
.agents/skills/wrap-up/scripts/check-vault --vault local --include-archive
ls tests/test_*.py | xargs -P 10 -n 1 python3 -B -m unittest       # unit tests for core helper scripts
```

## Making her yours

- Who she is to you: your persona file in the vault. Your rules: your user file. The harness and model
  for each role: your setup file (see the [model routing reference](docs/model-routing.md) when choosing
  models and efforts across available providers). Rules for one project: a note in your projects folder.
  All live under `local/Laima/`; the persona, user and setup files are seeded by `set-up` from `templates/`.
- A workflow, skill or tool of your own lives in the vault too, so it survives core updates: custom workflows in
  `local/Laima/workflows/`, skills in `local/Laima/skills/my-*` and programs in `local/Laima/tools/` (adjust core
  rules in `user.md` or a project note). Where each goes is in [Core or local](docs/authoring.md#core-or-local).
- Notes of your own beside hers: keep the folder in `local/` as a plain folder, list it in your user
  file with who writes there and how, and she reads it and writes there only as that line says.
- The core changes through her `authoring` skill, for a miss that happened or because you ask. `promote` goes
  through your vault for what would help every user, and moves only what you pick.
- Herdr or cmux know-how in your other sessions too: link the multiplexer companion skill under
  `adapters/multiplexers/<multiplexer>/` into `~/.claude/skills/<multiplexer>` and
  `~/.agents/skills/<multiplexer>` (Rex and Orca ship their own skills). Those sessions then read the core
  folder as it stands: a `git pull`, or an uncommitted edit, changes what they read.
- Orca bots that know Laima and can reach her: link `adapters/multiplexers/orca/laima/` as `laima` into
  `~/.claude/skills/` and `~/.agents/skills/`. Every bot on Claude then knows it, one made later too; a Codex bot
  may see only its name, so say in that bot's `SOUL.md` when to use it. What a bot says while no Primary runs waits
  in `local/inbox/`.

## Contributing

Issues and pull requests are welcome — read [`CONTRIBUTING.md`](CONTRIBUTING.md) first: what belongs in
the core, how a change fits the goals, and how to test it. Found a bug? Use the
[bug report form](.github/ISSUE_TEMPLATE/bug_report.yml) (harness, multiplexer, models, what happened,
what you expected).

## License

MIT. See [`LICENSE`](LICENSE).
