---
updated: YYYY-MM-DD
core_rev: <short-sha>  # optional; Laima core commit last synced (absent defaults to a baseline check)
---
# Setup

## Multiplexer
- <name>, version <found>; adapter `adapters/multiplexers/<name>.md`

## Harnesses
| Harness | Version found | Adapter |
|-|-|-|

## Roles
Which harness, model and effort each role's session runs on; the `launch` skill reads this section at every
launch, and its § Which harness, model and effort says how a row is chosen. For choosing models, efforts,
escalation criteria and fallbacks from available providers, see `docs/model-routing.md`. Each cell is
`harness, model, effort`, or a pool: several such routes separated by `;`, or the name of a pool listed under the
table, any of which the role may run on. The last column lists fallbacks in order (`a -> b`), or says to hold or
ask. A row for one step of a role is optional. A project note may pin a row for that project.

| Role or step | Usual | Raised | When the selected pool is running short |
|-|-|-|-|
| Laima | | | |
| lead | | | |
| worker | | | |
| fast-worker | | | |
| <optional: role (step, and when it applies), such as worker (investigate, bounded sweep) or worker (research, bounded gatherer)> | <e.g. small/low-tier, medium effort for bounded gatherers> | <e.g. single high-effort slice retry on coverage or citation miss> | |
| advisor (on request) | <prefer a permitted provider different from the main session> | | |
| reviewer | <chosen against the author of the plan or change: ...> | | |

- **Pools:** <optional: a named list of routes that several rows share, with any limit the user set on it>
- **Mode:** <the permission mode every row runs in, or the rows that differ>
- **Raise when:** <the condition for the Raised column, in a sentence the launch can be checked against>
- **Review independence:** <optional: which steps get a review before approval, which reviews must run on another
  provider than the author's, and what happens when that provider is short>
- **Costliest models / efforts:** <optional: models, efforts or routes that need the user's word outside the cells
  above>
- **Helpers:** <optional: which models a worker's own subagents may or may not run on>
- **Running short:** <how to tell from a usage reading that a pool is short: active window threshold, burn rate or
  spend limit>
- **Today's rule:** none. <A rule the user gives for one day goes here with its date, and is removed after.>

## Own workflows
One line per file in `local/Laima/workflows/`: its name and when to use it.

## Own guides, actions and roles
One line per file in `local/Laima/{guides,actions,roles}/`: its name and when to use it.

## Workspaces
- Task folders: `local/work/<task-id>/`, one per task, for its record, briefs, reports, messages and plans
  (`local/work/AGENTS.md`). Where a task makes its change is the project's to say: its own instructions, or its
  note's § Workspaces.
- Staging folders: `<folder>/<task-id>/` (e.g. `~/.local/state/laima/tasks/<task-id>/`), outside Laima, where
  `project: none` sessions start and sessions without vault paths write (`launch` step 2); `set-up` step 12 says
  where to place `<folder>`.
- Staging workspace: the multiplexer workspace registered over `<folder>` and its selector, or `none`.

## Tools found
Search tools, issue trackers and command-line tools a brief can rely on.

## Set-up runs
- YYYY-MM-DD: <the latest run and what it changed, in a line; earlier runs are in the log>

## Not asked yet
Questions set-up could not put to the user. The next run asks them.
