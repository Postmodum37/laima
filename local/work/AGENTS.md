# local/work/: task records

One folder per task, `<id>/`, holding its record `<id>/<id>.md`, with id `YYYY-MM-DD-slug` (opening date + a
distinct slug ≤18 chars naming the subject, not just a ticket number). Before creating, check
`find local \( -name '<id>' -o -name '<id>.md' \)` returns no match, then `mkdir local/work/<id>` and create the
record exclusively. Quick lookups stay outside task records unless they leave a decision or follow-up.

## The task folder

Working files live beside the record under fixed names, one slug per assignment (`launch` step 3): `plan.md`,
`brief-<slug>.md`, and `report-<slug>.md`. Heavy or private evidence stays where it was made, unless that is
staging: keep the few files a conclusion rests on; link the rest by path with what it proves.
- **Links:** tasks by `[[<id>]]`; folder files by relative link (`[build report](report-build.md)`).
- **Writers:** Primary writes the record; workers write only the report (and a Lead its `plan.md` and children's
  briefs) named in their brief.
- **Older flat records:** keep legacy `local/work/<id>.md` unconverted, staging briefs/reports in its staging
  folder (`local/Laima/setup.md` § Workspaces).
- **Staged copies** (`launch` step 7, `finish` step 3): copy a staging file into the task folder
  (`cp -- "$staged" "$dst"`) only when `$dst` does not exist, matches `$staged` (`cmp -s`), or is a `report-*.md`
  whose existing bytes are an unchanged prefix of `$staged`; on any other difference keep both and ask.
- **Unfinished writes:** `*.tmp` or `.<name>.md.*` (interrupted writes) are git-ignored (`local/.gitignore`).
  After the session ends, salvage any missing content into the record and remove the temp file; `check-vault`
  rejects closed folders containing one (`wrap-up` step 3 checks before step 4 archives).
- **One id, one place:** duplicate flat/folder ids, missing `<id>.md`, or symlinked folders fail `check-vault`;
  stop and ask before moving anything.

```markdown
---
id: 2026-01-31-fix-login
project: <registry name, or none>
workflow: build
opened: 2026-01-31 14:05
not_before:         # next check or wait-until: YYYY-MM-DD or YYYY-MM-DD HH:MM
due:                # deadline, if any
waiting_on:         # external dependency (other than the user)
needs_user:         # optional scalar: "YYYY-MM-DD HH:MM — short cue for pending user decision"
closed:
outcome:            # delivered | answered | dropped | failed
branch:
pr:
worktree:           # task-only worktree path while it exists; clear before closing
sessions: []        # "<harness>:<session id>"
source: <user, issue link, or [[other-id]]>
---
## Asked
The request in the user's words (deciding clauses verbatim).
## Done when
Task-specific verification criteria and project definition of done.
## Timeline
- 14:05 opened
- 14:12 work launched (worker, t7, claude-code, <model>, <effort>, <folder>, report-work.md)
## Questions and answers
- 15:02 Q: <what you asked>  A (15:40): "<the user's words>"
## Decisions
- <decision>, because <reason>
## Outcome
What happened, with commands/results and where the change lives (files, commit, PR).
## Follow-ups
```

- **Status:** empty `closed` means open; check live work in the multiplexer. Use
  `.agents/skills/wrap-up/scripts/open-tasks` (`--orient` at startup, `--needs-user` for pending decisions).
- **User questions (`needs_user`):** before sending a question, write it verbatim under `## Questions and answers`
  and set `needs_user` (plus `due` if it has a deadline) in the same edit. Record answers verbatim, update or
  clear `needs_user` and recompute `due` as choices settle (clear `needs_user` if the question was never sent or
  the user defers/parks the task). A dismissed dialog is not an answer. If a batch defers one choice while
  another stays active, split the deferred choice into a linked open follow-up record.
- **Waits and parking:** use `waiting_on` + `not_before` for external waits. For an explicit deferral, put an
  unindented `parked: <actor and resumption trigger>` line under `## Follow-ups` (`- parked:` / `* parked:` also
  recognized) and clear `needs_user`. `open-tasks --needs-user` skips `parked:` records only; a question still
  open beside a future `not_before` stays listed.
- **Closing and archiving:** `finish` sets `closed` + `outcome` and clears `worktree`; `wrap-up` moves closed
  task folders (or legacy flat records) into `archive/<YYYY-MM>/` by `closed` month without overwriting.
- **Reading `archive/`:** keep `archive/` unread at startup. When continuing prior project work, follow `[[id]]`
  links from the project note or `source:` first; if needed, find matching archived records with
  `rg -l '^project:.*<project>' local/work/archive/` and read only the 1–3 relevant ones.
