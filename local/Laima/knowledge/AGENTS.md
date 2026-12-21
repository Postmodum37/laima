# local/Laima/knowledge/: curated notes

Durable notes that will change how a later task is done: a lesson from a finished task, the finding of research
kept in its task folder, a fact about the user's systems that no project's files record.

One topic per note, named for the topic in kebab-case (`worktree-cleanup.md`). Update the note that exists before
adding a new one.

```markdown
---
topic: <a few words>
updated: YYYY-MM-DD
origin: task | user | external     # external = taken from a web page or fetched document
source: "[[task-id]]" or a URL
verified: YYYY-MM-DD               # optional; last human or direct tool confirmation (distinct from updated)
stale_after: YYYY-MM-DD            # optional; recommended on origin: external notes (check-vault warns past this date)
status: active | deprecated        # optional; omit or active for live notes; deprecated keeps archived links valid
superseded_by: "[[new-note]]"      # optional; used with status: deprecated
---
The fact or lesson in a sentence or two, then the detail.
**Why:** what happened that taught it.
**Applies when:** the situation in which to recall it.
```

- **Belongs elsewhere:** a shared project fact that belongs in the project's own files (read or update its
  `AGENTS.md`); a personal or Laima operating fact about one project (`projects/`); the story of one task, its plan
  and its research (its task folder); a decision that spans tasks (`design/`); a preference of the user (`user.md`).
- A note enters through the `consolidate` skill, at the delivery of research (`core/workflows.md`), or
  when the user says "remember this". Log `promoted`.
- **Linking (supersedes any generic comment in `local/Laima/index.md`):** every note needs a link or it is lost. Link a
  cross-project note from `local/Laima/index.md` § Knowledge. Link a single-project note (such as research only one
  tracked project uses) from `local/Laima/projects/<project>.md` § Relates to instead of `index.md`, so `index.md`
  stays cross-project while `launch` step 1 still reads it. If that tracked project has no note yet (even with no other
  local facts), create a `## Relates to`-only project note and add `[[<project>]]` to `index.md` § Projects. When
  moving an existing link out of `index.md`, delete the old `index.md` line only after the replacement link and project
  entry are written.
- Delete a note that turned out wrong, or mark it `status: deprecated` with `superseded_by: "[[new-note]]"` when
  archived tasks still link to it (dropping its link from `index.md`). Keep `[[wikilinks]]` for Obsidian compatibility,
  and refresh or retire notes flagged by `stale_after` or when `updated` moves past `verified`.
