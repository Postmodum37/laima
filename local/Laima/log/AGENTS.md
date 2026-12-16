# local/Laima/log/: what happened, by day

One file per day, `YYYY-MM-DD.md`, append-only. A new file starts with a `# YYYY-MM-DD` heading and a blank
line, written by `log-event`. One line per write moment, added in the turn it happens:

```
- HH:MM [[task-id]] <event> — <detail> (<role> <harness:id>) → <evidence>
```

Write each line with `.agents/skills/wrap-up/scripts/log-event`, which stamps the clock and checks the format.

- `<detail>` is one short clause, about 100 characters: what happened. Every session reads today's log at the
  start, so further counts, commands and reasons go in the task record the line links. What an event's own row
  below asks for (a `launched` line's row and reason) stays on the line.
- `(<role> <harness:id>)` names the session involved; leave it out when none is, and leave the id out of a
  `launched` line when the harness has not issued it yet: the record takes it once known.
- `→ <evidence>` is a commit, pull request, command result or record section; leave it out when there is none.
- A line about no task (set-up, wrap-up) uses `[[laima]]` in place of a task id.

| Event | Write it when |
|-|-|
| `opened` | A task record is created |
| `launched` | A session starts for a step, or one the user started is adopted |
| `handed-off` | A session's report is checked and written into its record (root § A task, start to finish, step 3), and its result passes on: to the next step, or in a further brief to the same session; the detail says what it found or did and what you checked. End with each affected owned worker's disposition (below). |
| `asked` | A question is sent to the user. For a task question, record the question and cue before sending as `local/work/AGENTS.md` describes. |
| `answered` | The user answers and the task is updated; end with any changed worker disposition when the answer releases a hold (below). Also log when you answer a session's dialog under the root's § Authority, with the session and where the answer came from. |
| `failed` | A session or a step fails; the task stays open |
| `finished` | A task closes; start the detail with `delivered:`, `answered:` or `failed:` so the outcome is distinct from prose |
| `dropped` | A task closes without delivery; say why |
| `promoted` | A lesson, preference or fact moves into `knowledge/`, `user.md` or a project note |
| `wrap-up` | A wrap-up recorded work, repairs, dispositions, audit decisions or new recovery evidence; say what it found |
| `set-up` | Set-up changed the vault; say what |

**Worker dispositions (`finish` step 4):** on any `handed-off` line, and on any event line that releases or
changes a held worker's disposition (`answered`, `finished`, `dropped`, `wrap-up`), end the line with each
affected owned worker's disposition: `released <address>` or `held <address> until <specific event>`.
For an owned worker verified already absent, use prose instead: name role, id and address in the detail
(e.g. `builder codex:7 at t4 already absent; verified diff`), cite the listing and result in `--evidence` and
record both in the Timeline. Omit the parenthesized session and session/disposition flags for that worker:
`--session` on a handoff requires a disposition that would misstate what happened.
For a `handed-off` line naming a session you do not own (such as an adopted session), pass `--no-disposition` to
`log-event`, which writes `; unowned` at the end of the line.

Examples:

```
- 16:20 [[2026-01-31-fix-login]] handed-off — build verified (builder claude:3f2a) → 9c1e2d4; held t42 until review
- 16:45 [[2026-01-31-fix-login]] answered — user approved merge → PR #12; released t42
```

Other events stay out of the log. The multiplexer answers what is running now, and decision-relevant details go
in the task record. When a worker's report and its verified handoff record the same change, one `handed-off` line
covers both.
`consolidate` summarises a month in `YYYY-MM-summary.md` once it is about 30 days past and moves its daily files
to `archive/<YYYY-MM>/`.
