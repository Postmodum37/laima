# local/work/: task records

One folder per task, `<id>/`, holding its record `<id>/<id>.md`, with id `YYYY-MM-DD-slug` (the day it was opened,
and a slug of at most 18 characters that names the subject in two or three words, different from every existing id).
The slug becomes the task's session names (`launch` step 4), so it is never only a ticket number; the ticket goes in
`source`. Create both when the task opens. First run `find local \( -name '<id>' -o -name '<id>.md' \)`, which
covers all archive months and every note, so that `[[<id>]]` finds one file. Require success and no match; on
collision choose a distinct slug. Then
`mkdir local/work/<id>` and create the record exclusively, so nothing existing is truncated.
Quick lookups stay outside the task records; one that leaves a decision or follow-up opens a record for it.

## The task folder

Beside the record, the folder keeps the task's working files under fixed names, one slug per assignment
(`launch` step 3): `plan.md`, `brief-<slug>.md`, `report-<slug>.md` and `message-<slug>-r<n>.md`. Heavy or
private evidence (screenshots, traces, dumps, project files) stays where it was made; the record points to it by
path with what it proves.
- **Links:** tasks by id (`[[2026-01-31-fix-login]]`, which resolves before and after archiving); the folder's
  own files by a relative link (`[build report](report-build.md)`), since those names repeat across tasks.
- **Writers:** you write the record. A session writes only the files its brief names here: its report and
  messages, and a Lead its children's briefs.
- **Older records:** a flat `local/work/<id>.md` opened before task folders keeps its briefs and reports in its
  staging folder (`local/Laima/setup.md` § Workspaces) and finishes and archives as it is. Leave it unconverted.
- **Staged copies** (`launch` step 7, `finish` step 3): a staging folder's file comes in where its name is free or
  the copy is identical. A report also comes in when it extends its task-folder copy unchanged, since a later
  handoff appends to it. Any other difference: keep both and ask. This command checks, then copies:

  ```sh
  sh -c 'test -f "$1" && test ! -L "$1" && test ! -L "$2" && { test ! -e "$2" || cmp -s "$1" "$2" || { case "${2##*/}" in report-*.md) test -f "$2" && n=$(($(wc -c < "$2"))) && head -c "$n" "$1" | cmp -s - "$2" ;; *) false ;; esac; }; } && cp -- "$1" "$2" && cmp -s "$1" "$2"' copy "$staged" "$dst"
  ```
- **Unfinished writes:** a `*.tmp` (a message not yet published) or `.<name>.md.*` (an interrupted `log-event`)
  stays out of the vault's history (`local/.gitignore`). Leave it while its session runs. Once the session has
  ended, copy into the record what it holds that no published file does, marked unpublished, then delete it. A
  closed task folder holding one fails `check-vault` and `wrap-up`'s archive.
- **One id, one place:** a record in both layouts, a task folder without its record, or a symlinked folder is a
  `check-vault` error. Stop and ask before merging or moving anything.

```markdown
---
id: 2026-01-31-fix-login
project: <name from the registry, or none for a task of no project>
workflow: build
actions:            # optional: the actions in use, when they differ from the workflow's steps
opened: 2026-01-31 14:05
not_before:         # act, or look again at what it waits on, from then: 2026-02-07 or 2026-02-07 09:30
due:                # a deadline someone set; most tasks have none
waiting_on:         # who or what other than the user: a reviewer, a release
needs_user:         # optional scalar: local ask time and a short cue for the pending decision
closed:
outcome:
branch:             # where the project uses them; one per repository when the task changes several; the same for pr
pr:
worktree:           # a worktree or copy made for this task alone, while it exists; one per repository when the task changes several
sessions: []        # each "claude:<session id>", "codex:<session id>", "agy:<session id>" or "omp:<session id>"
source: <where the ask came from: the user, an issue link, a follow-up of [[other-id]]>
---
## Asked
The request, in the user's words where short.
## Done when
What must be true and how it will be shown: the actions' "Done when", made specific to this task; for a
change, the project's definition of done. The user's own words win.
## Timeline
- 14:05 opened
- 14:12 worker launched (claude:<id>, address t7)
## Questions and answers
- 15:02 Q: <what you asked>  A (15:40): "<the user's words>"
## Decisions
- <decision>, because <reason>
## Outcome
What happened, with evidence: commands and their results, and where the change is (files, commit, pull request).
## Follow-ups
```

- **Status is read from the record and the multiplexer.** Empty `closed` means open. Read pending decisions with
  `.agents/skills/wrap-up/scripts/open-tasks --needs-user`. What a session is doing comes from the multiplexer.
- **Ask and answer in the record.** Before sending, write the full question verbatim in "Questions and answers"
  and, in the same edit, set a scalar such as `needs_user: "2026-01-31 15:02 — Approve login fallback for review"`.
  When a decision has an expiry or deadline, put it in `due` when it applies and in the cue. The cue belongs to an
  outstanding question you asked. Clear it if the question was never sent. A voluntary tab hold stays in the
  Timeline (`finish` step 4) and is not a `needs_user` decision. If the user must answer or act in another tab,
  name that tab as they see it and who acts, in the cue and the prompt. For a batch, use one cue for the
  outstanding decisions in that section. Record each answer verbatim — including one given in another tab — and
  remove only the settled choice, keeping the cue current until the last answer on that task (then clear it to
  `needs_user:`) without touching unrelated tasks. A closed or displaced question dialog is not an answer and leaves
  `needs_user` set. When the user defers or parks a task's remaining decision (`not_before` or a `parked:` line in
  Follow-ups), record the deferral and clear `needs_user:` in the same edit, setting it again only when re-asked
  after its date or trigger arrives (`open-tasks --needs-user` also skips future `not_before` and `parked:` records).
  A deferral marks the whole record, so when one choice in a batch is deferred while another stays actionable,
  move the deferred one, with its own deadline and the deferral marker, to a linked open follow-up record. Each
  time a choice is answered or moved, recompute `due` from what is left (task-wide deadlines and the remaining
  choices' own), clearing it when nothing is, and keep `needs_user` true for the choices left. A missing field also
  means no pending decision. Use an open follow-up record when the parent has closed or the decision needs to
  outlast its closure.
- **A date or a wait is a field,** so that it can be listed: `.agents/skills/wrap-up/scripts/open-tasks` prints
  the open records as overdue, due today, arrived, open, waiting or later, and no written list of them is kept.
  Use `waiting_on` for a real dependency outside the user's decisions. A wait gets a `not_before` for the next
  look. Take a date from `date`. When the look or wait is over, clear the field or set the next one.
- **Accepted follow-ups** name the next actor and observable trigger in Follow-ups. Add a date when agreed or
  useful for the next check. For an explicit deferral, put one unindented line at column zero under `## Follow-ups`
  starting `parked:` with the actor and resumption trigger (`open-tasks --needs-user` also recognizes column-zero
  `- parked:` and `* parked:` aliases, and ignores top-level fenced code and HTML comment blocks). The default
  scanner still lists it as open, while `--needs-user` skips it. Wrap-up uses that line to decide when to resume.
- `outcome` is one of `delivered`, `answered`, `dropped`, `failed` (ended without its result), set with
  `closed` by the `finish` skill.
- Session ids are kept because they resume a session and find its transcript. Paths are leads that break.
- `wrap-up` moves a closed task folder (or older flat record) to `archive/<YYYY-MM>/` by its `closed` month,
  whole and without replacing anything there. Records are kept for good.
- **Reading `archive/`:** leave `archive/` unread at session start so startup stays fast. When opening or launching
  work that continues, repeats or investigates prior work for a project, follow `[[task-id]]` links from its project
  note or `source:` first; if more recent context is needed, treat an absent `local/work/archive/` as no archived
  records, otherwise list candidates newest archive months first with
  `if [ -d local/work/archive ]; then grep -rlFx --include='[0-9]*.md' 'project: <name>' local/work/archive/ | sort -r; fi`
  (records in either layout), verify each
  chosen record's frontmatter `project:` line, and read only the 1–3 records whose slug or follow-ups match the ask.
