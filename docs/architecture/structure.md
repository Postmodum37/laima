# Structure: where things live and why

A map of the two trees Laima works in, the tracked core and the private vault, and of the places outside both
that a task uses. It says what each place is for, who writes there, what must exist and what may, and where an
artifact goes when its home is not obvious. Read it when you add, move or place something and the folder's own
guide leaves you unsure, or when you want to see the layout without reading every guide.

This page is for people. It is not part of any session's routine startup, and it holds no rule of its own: each row
links the file that owns the rule, and when this page and an owner disagree, the owner wins and this page gets fixed.
The tree itself is the final word on what exists; this page names kinds of things and their homes, not every file, so
that adding a skill or a note following an existing convention leaves it true. Decisions behind the layout are in
[decisions](decisions/README.md).

## The two trees and the boundary

| Tree | What it is | Shared how | Owner of the boundary |
|-|-|-|-|
| **Core** | Every tracked file: Laima's instructions, skills, adapters, templates, docs, and the five vault guides inside `local/` | Published with git; written so it holds for a stranger who clones it | [`.gitignore`](../../.gitignore), [`docs/authoring.md`](../authoring.md) § Core or local |
| **Vault** | Everything else under `local/`: the user's records, memory, settings and own notes | Never tracked by the core or pushed. Its own git repository, committed by Laima for undo. Its content reaches a model or service only on a route cleared for it (root `AGENTS.md` § Authority, wall 2) | [`local/Laima/AGENTS.md`](../../local/Laima/AGENTS.md) |

Both trees sit in one checkout so that a session started in the Laima folder loads the core's instructions and
finds the vault by a relative path. [ADR 0001](decisions/0001-core-and-vault-in-one-checkout.md) records why and
what it costs.

The boundary in one line each:

- **A core line is true for every installation.** A line true only for this user, a choice a stranger could make
  otherwise, or anything naming the user, their employer, projects, repositories or machine paths goes in the
  vault, in the file that owns that kind of fact. Examples in core files use invented names.
- **The vault never enters the core.** Nothing under `local/` other than the five guides is tracked or staged.
  [`check-core`](../../.agents/skills/authoring/scripts/check-core) refuses vault files and machine paths.
- **Rules live in the core, choices in the vault.** A vault file holds the user's answers (`setup.md`, `user.md`),
  records and notes. A rule that every user should get changes a core file through the `authoring` skill.
- **The five vault guides are core files that sit in the vault**, beside the files they govern. The root folder
  map tells every session to read them before working there; Claude Code also loads one when it reads a file in
  that folder. They follow the core-or-local check like any core file.

## Status of an entry

Each entry below carries one status. The status describes the layout's contract, not how often a folder is used.

| Status | Meaning | What to do when it is missing |
|-|-|-|
| **Required** | A skill, script, test or startup read expects it; something fails or refuses without it | In the vault, the writer the row names recreates it (`set-up` for the folders and startup files); in the core it is a defect |
| **Conventional** | A guide names it as the home for a kind of document; it appears the first time one exists | Nothing: absence means none yet. Create it in the named place when the first item arrives |
| **Optional** | The user's choice. A user workflow, guide, action or role is found through its `setup.md` line, a user skill through its two links, a notes area through its `user.md` line | Nothing. Never create one unasked |
| **Legacy** | An older layout that existing items keep. Nothing new is made in it | Leave existing items unconverted; they finish and archive as they are |

Anything in the vault that no guide names and no `user.md` § Notes areas line lists is **unlisted**: leave it
alone and ask the user what it is. `check-vault --structure` reports it as `unlisted-entry`; a move happens only
through `set-up`'s repair, on the user's word.

## Core tree

| Path | Holds | Status | Written by, under |
|-|-|-|-|
| `.gitignore` | The boundary: ignores all of `local/` except the five vault guides, and the user's `my-*` skill links | Required | `authoring`; [`docs/authoring.md`](../authoring.md) § Core or local |
| `AGENTS.md` | What every session needs: startup reads, folder map, skills table, authority | Required | `authoring`; [`docs/authoring.md`](../authoring.md) § Root `AGENTS.md` |
| `persona.md` | Who Laima is and how she sounds | Required | `authoring`; § `persona.md` |
| `roles/`, `actions/`, `workflows/`, `guides/` | The declarative layer: session postures, jobs, orchestration, shared judgment. Each has an `AGENTS.md` with its naming and headings | Required | `authoring`; each folder's `AGENTS.md` |
| `.agents/skills/<name>/` | One procedure per skill: `SKILL.md`, `cases.md`, optional `reference.md` and `scripts/` | Required | `authoring`; § Skill |
| `.claude/skills/<name>` | A relative symlink to each skill folder, the only symlinks in the repository | Required | `authoring`; § Skill |
| `adapters/harnesses/`, `adapters/multiplexers/` | One `<tool>.md` per tool; optional `<tool>/` with `reference.md`, and for a multiplexer `gotchas.md` and an optional companion skill | Required per supported tool | `authoring`; § Adapter document |
| `templates/` | Starting content `set-up` copies once into a vault that lacks the file | Required | `authoring`; § Template |
| `local/**/AGENTS.md` (five) | The vault guides: rules for writing in the vault | Required | `authoring`; § Folder `AGENTS.md` |
| `docs/authoring.md` | What a finished core file must satisfy and the checks that show it | Required | `authoring` |
| `docs/testing.md` | Manual scenarios and when to test; the root folder map and `authoring` step 5 point to it | Required | `authoring` |
| `docs/testing/` | The synthetic fixture vault (invented data, instruction files under other names), test scripts, the eval tool | Conventional | `authoring`; `docs/testing.md` |
| `docs/model-routing.md`, `docs/model-routing-<YYYY-MM>.md` | How to choose a model and effort, and the dated comparison it links; `launch` puts both in every brief and a test checks the references | Required | Their own files |
| `docs/migrating-to-<version>.md` | For people: how an existing clone and vault reach that release, with rollback; the README's Update line links the current one | Optional | Their own files |
| `docs/architecture/` | For people: diagrams, this map, decision records, history and dated reference | Conventional | [Changing these diagrams](README.md#changing-these-diagrams), [decisions](decisions/README.md) |
| `README.md`, `CONTRIBUTING.md`, `LICENSE` | For people: what Laima is, what is where, how to contribute, the terms | Required for publishing | Changed in the same commit as what they describe |
| `.codex/config.toml`, `.github/` | Codex defaults for Laima's own session; the issue template | Conventional | `authoring` |

Status in the core means: a Required path missing or misnamed breaks a session, `set-up`, `check-core` or a test.
Required for publishing means no session needs it, but the core is not fit to share without it: `authoring` step 7
reads `CONTRIBUTING.md` for the commit form, and `docs/authoring.md` § Core or local keeps the README current.
Conventional paths are where that kind of file goes when one exists. The lists inside a folder (which skills,
which adapters, which workflows) are not frozen here; read the folder.

## Vault tree

Paths are relative to `local/`.

| Path | Holds | Status | Written by, under |
|-|-|-|-|
| `.git/`, `.gitignore` | The vault's own repository for undo; ignores editor noise, unfinished writes and the live route | Required | `set-up` step 3; `finish`, `wrap-up` and `set-up` commit |
| `work/` | Task records | Required | `set-up` step 3 |
| `work/<id>/<id>.md` | One task's record, with its plan, briefs, reports and messages beside it | Required per task | Primary writes the record; a session writes only the files its brief names; [`work/AGENTS.md`](../../local/work/AGENTS.md) |
| `work/archive/<YYYY-MM>/` | Closed task folders (`<id>/`) and older flat records (`<id>.md`), moved whole by their `closed` month, kept for good; absent means nothing archived yet | Conventional | `wrap-up` |
| `work/<id>.md` (flat) and briefs in staging | Records opened before task folders | Legacy | Finish and archive as they are |
| `Laima/AGENTS.md`, `Laima/{log,knowledge,projects}/AGENTS.md`, `work/AGENTS.md` | The five vault guides (tracked core files) | Required | `authoring` only |
| `Laima/index.md`, `setup.md`, `user.md`, `persona.md` | Startup set: vault map, tool and route choices, the user and their rules, voice additions | Required | `set-up`, `consolidate`, `hygiene` compaction, standing preferences; [`Laima/AGENTS.md`](../../local/Laima/AGENTS.md) |
| `Laima/primary-address` | Primary's report route, git-ignored | Required while a Primary holds the vault | `launch` |
| `Laima/log/` | What happened: `YYYY-MM-DD.md`, one append-only file per day with events, made by the day's first event | Required | `set-up` step 3 makes the folder; `log-event` writes the days; [`log/AGENTS.md`](../../local/Laima/log/AGENTS.md) |
| `Laima/log/<YYYY-MM>-summary.md`, `Laima/log/archive/<YYYY-MM>/` | Folded months | Conventional | `consolidate` |
| `Laima/knowledge/<topic>.md` | Short durable lessons and pointers a later task reuses | Conventional | `consolidate`, research delivery, "remember this"; [`knowledge/AGENTS.md`](../../local/Laima/knowledge/AGENTS.md) |
| `Laima/design/<topic>.md` | Decisions that span tasks about the user's setup or their projects' designs | Conventional | Primary, `consolidate`; `Laima/AGENTS.md` § Where each kind of document goes |
| `Laima/projects/registry.md` | Every tracked folder, grouped by project | Required | `set-up`; [`projects/AGENTS.md`](../../local/Laima/projects/AGENTS.md) |
| `Laima/projects/<project>.md`, `projects/archive/` | Operating facts a project's own files do not hold; notes of untracked projects | Conventional | `set-up`, `consolidate` |
| `Laima/{workflows,guides,actions,roles}/` | The user's own additions and layers over core files, each with its `setup.md` line (§ Own workflows, § Own guides, actions and roles; a new role also a § Roles row) | Optional | `authoring`; [`Laima/AGENTS.md`](../../local/Laima/AGENTS.md) § The user's own workflows, guides, actions, roles and skills |
| `Laima/skills/my-<name>/` | The user's own skills. A harness lists them only through two links in the core folder, `.agents/skills/my-<name>` and `.claude/skills/my-<name>`, which git ignores | Optional | `authoring` makes skill and links; `set-up` step 3 remakes missing links; [`docs/authoring.md`](../authoring.md) § Core or local |
| User notes areas | The user's own notes, anywhere in the vault | Optional | As each `user.md` § Notes areas line says |
| `.obsidian/` | Editor settings, when the user reads the vault in Obsidian | Optional | The editor |

`set-up` step 3 creates `.git/`, `.gitignore`, `work/` and `Laima/{log,knowledge,projects}/`, and seeds the startup set
and the registry from `templates/`; every other entry appears when its writer first needs it.
[`check-vault`](../../.agents/skills/wrap-up/scripts/check-vault) checks records and logs, and with `--structure`
reports where documents depart from these homes.

## Outside both trees

| Place | Holds | Owner |
|-|-|-|
| Staging folders, `<folder>/<id>/` outside the Laima folder | Where `project: none` sessions start and where a session not cleared for vault paths writes its brief copy, report and messages; copied into the task folder on arrival or at `finish`, then removed | [`templates/setup.md`](../../templates/setup.md) § Workspaces, `launch` step 2, `finish` steps 3 and 5 |
| Project workspaces and worktrees | Where a task makes its change, as the project's own rules or its note's § Workspaces say | The project; the record's `worktree:` field names one made for the task |
| Heavy or private evidence (screenshots, traces, dumps) | Stays where it was made; the record points to it by path with what it proves | [`work/AGENTS.md`](../../local/work/AGENTS.md#the-task-folder) |
| Harness memory and global config | Nothing of Laima's beyond a harness's trusted-folder record; durable facts go in `local/Laima/` | Root [`AGENTS.md`](../../AGENTS.md) § The user's setup comes first |

A staging folder sits outside the Laima folder so a session started there does not load Laima's `AGENTS.md`, and
outside project repositories so a `git clean` there cannot take it. Its location is a per-machine choice in
`setup.md`, never a core path.

## Naming

| Thing | Name | Owner |
|-|-|-|
| Task | `YYYY-MM-DD-slug`, the day opened and a slug of at most 18 characters; unique across the whole vault | [`work/AGENTS.md`](../../local/work/AGENTS.md) |
| Task-folder files | `plan.md`, `brief-<slug>.md`, `report-<slug>.md`, `message-<slug>-r<n>.md`, one slug per assignment | `work/AGENTS.md`, `launch` step 3 |
| Daily log | `YYYY-MM-DD.md` | `log/AGENTS.md` |
| Knowledge or design note | Topic in kebab-case; never a name a task id or another note has, so `[[name]]` finds one file | `Laima/AGENTS.md` § Writing here |
| Project note | `<project>.md`, the registry's project name | `projects/AGENTS.md` |
| Action, guide, role, workflow | `actions/<verb>.md` with its line in `actions/AGENTS.md`; `workflows/<name>.md` with its row in `workflows/AGENTS.md`'s table; `guides/<topic>.md`; `roles/<name>.md` | Each folder's `AGENTS.md`, [`docs/authoring.md`](../authoring.md) § Checklists |
| Skill | Lowercase and hyphens, folder name equals `name`; the user's own start `my-` | [`docs/authoring.md`](../authoring.md) § Skill, § Core or local |
| Adapter | `<tool>.md`, detail in `<tool>/` | § Adapter document |
| Decision record | `NNNN-slug.md` | [decisions](decisions/README.md) |

## Lifecycle

| Kind | Starts | Changes | Ends |
|-|-|-|-|
| Task folder | `mkdir` and exclusive create when the task opens | Primary edits the record; sessions add their named files | `finish` closes it; `wrap-up` moves it whole to `archive/<YYYY-MM>/`, never over a target |
| Daily log | First `log-event` of the day | Append only | `consolidate` folds a month about 30 days past into a summary and archives the days |
| Knowledge note | Promoted from a closed task, research delivery or "remember this" | Updated in place; the note that exists before a new one | Deleted when wrong |
| Design note | A decision spanning tasks | Edited in place; the vault's git keeps the old one | Edited or removed when the decision changes |
| Project note | `set-up` or `consolidate` when there is a fact the project's files lack | In place | Moved to `projects/archive/` when tracking stops |
| Startup set | `set-up` seeds from `templates/` | Changed lines only; user edits kept | Reconciled with new template sections by `set-up` § After a core update |
| Core file | `authoring` | `authoring`; commit locally | Published only on the user's word |
| Staging folder | `launch` step 2, for a `project: none` session or one not cleared for vault paths; older flat records keep theirs until they finish | The session writes there | Removed at `finish` once its files are copied in |

## Placing an artifact

Check the first four rows before any other: they are limits, and they win over every row below them (root
`AGENTS.md` § Authority, wall 2, and the harness adapters' instruction-file loading). Then take the first row that
fits. When two seem to fit, the more specific owner wins: a project fact beats a general lesson, a task's own
evidence beats a note about it.

| It is | It goes | Not in |
|-|-|-|
| A credential or secret | Nowhere in either tree; write where it lives | Any file, brief or report |
| Output of a session not cleared for vault paths | Its staging folder, copied into the task folder on arrival or at `finish` | The vault directly; that session never gets vault paths |
| A screenshot, trace, dump or project file produced by the work, or anything carrying customer data | Where it was made; the record points to it by path with what it proves | The vault, and any route not cleared for it |
| A copied instruction file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) or a fixture holding one | Where its evidence belongs, under a non-instruction file name (as `docs/testing/fixture/` keeps `project-instructions.md`), restored to its real name only in a throwaway copy. One already in the vault stays where evidence cites it, read as data | Any folder under its real name: in a staging, project or workspace folder it loads into sessions started there, and in a vault folder it can load when a session reads beside it |
| A plan, research, written evidence or handoff for one task | That task's folder, `local/work/<id>/` | `design/`, `knowledge/`, a staging folder once the task folder can hold it |
| A finding from that research that later tasks will reuse | A short note in `Laima/knowledge/` that links the task folder's research, linked as the next two rows say | `knowledge/` as the full research |
| A lesson or finding that crosses projects | `Laima/knowledge/`, linked from `index.md` § Knowledge | `user.md`, harness memory |
| A lesson or finding only one project uses | `Laima/knowledge/`, linked from `Laima/projects/<project>.md` § Relates to (a note with only that heading if none exists, added to `index.md` § Projects) | `index.md` § Knowledge |
| A fact about how one project works or ships, which its own files do not hold | `Laima/projects/<project>.md` | `knowledge/`, `user.md` |
| A decision spanning tasks about the user's setup or a project's design | `Laima/design/<topic>.md`, linked from `index.md` § Design | A task folder alone, where later tasks will not find it |
| Which harness, model or tool a role or step uses | `Laima/setup.md`; a pin for one project in its note's § Workflow and harness | `user.md`, a core file |
| A standing preference or rule of the user | `Laima/user.md` § Their rules | A core file, unless every user should get it |
| A voice adjustment | `Laima/persona.md`, the additions only | `persona.md` in the core |
| A workflow, guide, action or role only this user needs | `local/Laima/<kind>/`, with its `setup.md` line (a new role also its § Roles row) | The core folders |
| A skill only this user needs | `local/Laima/skills/my-<name>/`, linked from `.agents/skills/my-<name>` and `.claude/skills/my-<name>` | The core skill folders as a real folder; a `setup.md` line, which no harness reads for skills |
| A rule or behaviour every installation should get | The owning core file, through `authoring` | A template, which holds no rule; the vault |
| Starting content every new vault should get | `templates/`, as headings and placeholders | An instantiated vault file only |
| A decision about Laima's own structure or boundaries for every installation | Its owner files, plus a [decision record](decisions/README.md) when it meets the bar there | `Laima/design/`, which is about this user's setup |
| An explanation or diagram of how Laima works, for people | `docs/architecture/` | An instruction file that sessions load |
| Dated research or alternatives from a core redesign, kept as history | `docs/architecture/reference/`, marked historical | A current owner file |
| The user's own notes | A notes area listed in `user.md` § Notes areas | Laima's homes, unless that line says so |

A **template** and the file `set-up` makes from it are different things. The template is core, generic and holds
no rule; the vault copy is the user's, and a later template addition reaches an existing vault only through
`set-up` § After a core update. A **local override** is a vault file named like a core file that layers over it
(`Laima/persona.md`, and guides, actions or roles under a core name); workflows only add under new names, and
skills only add as `my-<name>`.

## Proposed changes

Open proposals about this layout, kept apart from what holds. None is decided; each needs the user's word before an
owner file changes. A proposal that meets the [decision bar](decisions/README.md#when-to-write-one) becomes a
Proposed record and leaves this list; one that is decided or dropped leaves it in the same commit.

| Proposal | Why it was raised | Cost |
|-|-|-|
| Move the wake script `worker-wait` from `adapters/multiplexers/rex/scripts/` to `.agents/skills/launch/scripts/` | More than one multiplexer route uses it, and the Rex folder is not where a reader looks | References in several files; a thin wrapper at the old path for running waits, since a symlink would break the rule that skill links are the only ones |
| Move test code and the eval tool from `docs/testing/` to a top-level `tests/` | Executable tests are not documentation | Path constants in scripts and skills; worth doing only together with a review of which tests to keep |

## Keeping this page current

Change the owner file first, then this page in the same commit, when a change:

- adds, removes or renames a folder or a kind of file in either tree, or a place outside them that tasks use;
- changes an entry's status, its writer or the rule that governs it;
- changes where a kind of artifact goes;
- settles, adds or drops a proposal under § Proposed changes.

Adding one more item of an existing kind (a skill, an adapter, a note) changes nothing here. A rule sharpened in
its owner file, a fixed typo or a version bump changes nothing here either. When a structural change was a real
choice between alternatives, record it as a [decision](decisions/README.md) as well; the commit message records
everything else.
