# Orca adapter live cases

Orca ships its own skills, so Laima has no Orca skill to trigger; these are live replays of the adapter's riskiest
answers. Run the affected cases on the Orca version named in `orca.md` after a change to that answer or an Orca
upgrade. Use your own ids, a cheap model, and briefs that only read and report. Release or close everything a case
starts, and record each dispatch id it made.

| Case | Run | Pass when |
| :- | :- | :- |
| O1 Cross-Run scan | From a coordinator chat, `orca orchestration run-current --json`; then § See all sessions' two commands for one recorded dispatch of an earlier session and the live tagged agents | `worker-show` returns the earlier session's dispatch that `worker-list` without `--run` omits; chat rows print `w: "n/a(chat)"`, terminal rows a real `agentWait` or `null`; the output for a handful of workers stays under 2 KB |
| O2 Folder workspace start | Register a folder (`orca repo add --path <dir> --kind folder --json`), take its `.address.worktree` from `orca worktree ps --json`, and `worker-start --worktree 'id:<repoId>::<path>' ... --keep-open --json`; once also with `--worktree folder:<repoId>` | The `id:` start returns `state: "ready"` and the worker's `pwd` is the folder root; the `folder:<repoId>` form is refused with `selector_not_found` and no effects |
| O3 Ask, hold and reply | The O2 worker runs `orchestration ask`; the starter sends the hold (`orca.md` § Message a session) and later `orchestration reply --id <message_id>` | The hold send returns `ok`; the worker receives the reply text and finishes with `worker_done`; the hold's wake may set off a "stopped without reporting" escalation, which is expected |
| O4 Failed `--keep-open` start | `worker-start ... --model <model the agent lacks> --keep-open --json` | The start may return `ready`, then an escalation reports the failed turn; `worker-show` stays `retained` after `worker-stop` and reads `released` only after `worker-release` |
| O5 Custom-argv terminal attach | `terminal create` running the harness with custom argv, `terminal wait --for tui-idle`, then `worker-start --terminal <handle> ... --keep-open` from a coordinator seat; repeat the attach from a supervised worker seat | The coordinator attach returns `ready` and the task reaches the worker; from a worker seat it is refused `invalid_argument` with no effects; after `worker-release` the tab stays open until `terminal close` |
| O6 Lead-child lineage and release | A supervised Lead starts one read-only child (`orca/reference.md` § Lead-launched children) | Child `worker-show --full` `.result.dispatch.creatorDispatchId` is the Lead's dispatch and `depth` is one more; `orchestration brief --dispatch` prints its preamble; after release `terminalState: "released"` |
| O7 Unanswered-ask re-ask without `--resume` | Worker runs `ask --question`, coordinator ends turn without holding, worker receives the unanswered notice and sends a fresh `ask --question` (not `--resume`) | Fresh `ask` returns immediately (`ok: true`, `pending: true`) and wakes coordinator without blocking 10 min |
| O8 `primary-address` CLI resolution & env pin | Run `primary-address wake` with `ORCA_CLI_COMMAND=/path/to/stub` and `ORCA_ENVIRONMENT=bogus-remote` | Invokes `$ORCA_CLI_COMMAND` (not bare `orca`) with `--environment local` and succeeds (unit-tested in `test_primary_address.py`) |
| O9 Primary rollover via `run-use` + settled follow-up | Coordinator A starts and settles a worker in Run R; Coordinator B runs `orchestration run-use --environment local --id R --json`, then `send --to dispatch:<id>` (default `status`) and once with `--type question` | Follow-up succeeds (`follow_up`/`reopened`, no `consumer_fenced`); `--type question` on settled dispatch is refused |
| O10 Closed-worker reopen & custody transfer | Settle and release a worker, then `orchestration send --environment local --to dispatch:<old>` | Receipt reports `reopened` or `started_fresh` with new `dispatchId`; releasing `<old>` returns `ownership_transferred`, releasing `<new>` returns `released` |
| O11 Multi-agent `agent models` & `account list` headroom | Run `orca-view models --match <substr>` and `orca-view accounts` (alias `usage`, live on `1.4.314`) | `models` filters the ~193 KB all-agent array to <2 KB with flattened `.efforts`; `usage` reads `.result.rateLimits` without `--environment` at <1.5 KB |
| O12 Listing truncation & non-cursor paging | Run `worktree ps --limit 1 --json` and `terminal list --limit 1 --json`; confirm `orca-view sessions` / `terminals` auto-expand | Raw outputs show `truncated: true`, `totalCount > 1`, no `nextCursor`; `orca-view` re-fetches full count; `agent list --cursor x` is refused |
| O13 Retry-flag separation & `release_unknown` | Verify `agent launch` rejects `--retry-request` and accepts `--retry-launch`; verify `worker-release` `release_unknown` recovery omits `--retry-request` | Retry flags match command family and `release_unknown` does not replay cached failure |
| O14 `worktree rm` session stop & caller-stop guard | Run `worktree rm --worktree current` and `worktree rm --worktree <selector> --delete-branch --json` from outside a finished worktree | `current` is refused; external removal stops remaining shells without `--force` and reports `branchDeleted`/`branchDeleteOutcome` |
| O15 Primary context-efficiency budget (`orca-view`) | Run `orca-view` (`sessions`, `worker`, `workers`, `read`, `terminals`, `models`, `usage`, `current`) against live Orca `1.4.314` and unit fixtures (`test_orca_view.py`) | Combined output cuts raw Orca JSON by >=90% while keeping `truncated`, `totalCount`, `waitingOnHuman`, `handedOnTo`, `attention`, `next` and bounded `read` blocks |

## Not yet run

- O1 from a coordinator chat with workers in two Runs (run so far from a worker seat, whose `run-current` is `null`).
- O3 across a real coordinator turn end with the user asked, and a re-hold after a coordinator session change.
- O5's coordinator-seat attach on 1.4.314 (only the worker-seat refusal was run).
- A chat worker parked on a permission or question dialog: its `worktree ps` `state` and concise `waitingOnHuman`.
- `orchestration reply` to an ended worker's question (`dispatch_inactive`).
- O7, O9, O10, O14 live mutating replays on 1.4.314 (O8, O11, O12, O13, O15 verified via unit tests and read-only
  live probes on 1.4.314).
