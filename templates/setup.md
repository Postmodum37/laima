---
updated: YYYY-MM-DD
---
# Setup

## Multiplexer
- <name>, version <found>; adapter `adapters/multiplexers/<name>.md`

## Harnesses
| Harness | Version found | Adapter |
|-|-|-|

## Roles
Which harness, model and effort each role's session runs on; the `launch` skill reads this section at every
launch. Each cell is `harness, model, effort` (or an ordered fallback `a -> b`; fallback keeps the step's effort,
usual or raised, capped at the fallback model's max). A project note may pin a row for that project.

| Role | Usual | Raised | When the usual pool is running short |
|-|-|-|-|
| Laima | | | |
| planner | | | |
| builder | | | |
| investigator | | | |
| researcher | | | |
| reviewer | <different family from builder: ...> | | |

- **Mode:** <the permission mode every row runs in, or the rows that differ>
- **Raise when:** <the condition for the Raised column, in a sentence the launch can be checked against>
- **Costliest models / efforts:** <optional: models or efforts that need the user's word outside the cells above>
- **Running short:** <how to tell from a usage reading that a pool is short: active window threshold, burn rate or
  spend limit>
- **Today's rule:** none. <A rule the user gives for one day goes here with its date, and is removed after.>

## Own workflows
One line per file in `local/Laima/workflows/`: its name and when to use it.

## Workspaces
- Task folders: `<folder>/<task-id>/` (e.g. `~/.local/state/laima/tasks/<task-id>/`), one per task, for its
  briefs, reports and plans only; `set-up` step 12 says where to place `<folder>`. Where a task makes its
  change is the project's to say: its own instructions, or its note's § Workspaces.

## Tools found
Search tools, issue trackers and command-line tools a brief can rely on.

## Set-up runs
- YYYY-MM-DD: <the latest run and what it changed, in a line; earlier runs are in the log>

## Not asked yet
Questions set-up could not put to the user. The next run asks them.
