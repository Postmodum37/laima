# local/work/: task records

One folder per task, `<id>/`, holding its record `<id>/<id>.md`, with id `YYYY-MM-DD-slug` (opening date + a
distinct slug ≤18 chars naming the subject, not just a ticket number). Create it with
`.agents/skills/wrap-up/scripts/task open <slug> --project <registry name|none> --workflow <name> --source <user|issue
link|[[other-id]]> --asked '<the user's words>'`; `finish` closes it with `task close` and `wrap-up` moves it with
`task archive`. Quick lookups stay outside task records unless they leave a decision or follow-up.

## The task folder

Working files live beside the record under fixed names, one slug per assignment (`launch` step 3): `plan.md`,
`brief-<slug>.md` (follow-ups as `brief-<slug>-r<n>.md`, saved before sending), and `report-<slug>.md`. Heavy or
private evidence stays where it was made, unless that is staging: keep the few files a conclusion rests on; link the
rest by path with what it proves.
- **Links:** tasks by `[[<id>]]`; folder files by relative link (`[build report](report-build.md)`).
- **Writers:** Primary writes the record; workers write only the report (and a Lead its `plan.md` and children's
  briefs) named in their brief.
- **Older flat records:** keep legacy `local/work/<id>.md` unconverted, staging briefs/reports in its staging
  folder (`local/Laima/setup.md` § Workspaces), which the record names and which stays after closing.
- **Staged copies:** `task close --staging` copies plans, briefs and reports. To save one earlier (`launch` step 7),
  copy it only when the saved file is absent, identical, or a report the staged one continues; on any other difference
  keep both and ask.
- **Unfinished writes:** `*.tmp` or `.<name>.md.*` (interrupted writes) are git-ignored (`local/.gitignore`).
  After the session ends, salvage any missing content into the record and remove the temp file; closing and archiving
  refuse a folder containing one.
- **One id, one place:** on a duplicate or symlinked record, stop and ask before moving anything.

## The record

Fields and sections come from [`templates/record.md`](../../templates/record.md). Entries:

- **Asked:** the user's words, deciding clauses verbatim.
- **Done when:** task-specific criteria and the project's definition of done.
- **Questions and answers:** one line per decision, answered right below it, so that each can stay open or close alone:
  `- 2026-12-03 15:02 Q: <the decision>? Recommended: <x>. Draft: <file and heading>`, then
  `  A (15:40): "<the user's words>"`.
  The user meets a decision in these words every time, so start with what they decide. "First X" is an answer too:
  note it, and ask anew once X is done.
- **Decisions:** `- <decision>, because <reason>`.
- **Outcome:** what happened, with commands and results, and where the change lives (files, commit, PR).
- **Status:** empty `closed` means open; check live work in the multiplexer. Use
  `.agents/skills/wrap-up/scripts/open-tasks` (`--orient` at startup, `--needs-user` for pending decisions).
- **User questions (`needs_user`):** before sending a question, write it verbatim under `## Questions and answers`
  and set `needs_user` (plus `due` if it has a deadline) in the same edit. Record answers verbatim, update or
  clear `needs_user` and recompute `due` as choices settle (clear `needs_user` if the question was never sent or
  the user defers/parks the task). A dismissed dialog is not an answer. If a batch defers one choice while
  another stays active, split the deferred choice into a linked open follow-up record.
- **Waits and parking:** use `waiting_on` + `not_before` for external waits. For an explicit deferral, put an
  unindented `parked: <actor and resumption trigger>` line under `## Follow-ups` (`- parked:` / `* parked:` also
  recognized) and clear `needs_user`. `open-tasks --needs-user` lists every unanswered question line of a record with
  `needs_user` set and skips `parked:` records only; a question still open beside a future `not_before` stays listed.
- **Reading `archive/`:** keep `archive/` unread at startup. When continuing prior project work, follow `[[id]]`
  links from the project note or `source:` first; if needed, find matching archived records with
  `rg -l '^project:.*<project>' local/work/archive/` and read only the 1–3 relevant ones.
