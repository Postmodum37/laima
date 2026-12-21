# local/Laima/knowledge/: curated notes

Durable lessons, research pointers, or system facts not captured in any project repo. One kebab-case file per
topic (`worktree-cleanup.md`); update an existing note before adding a new one.

```markdown
---
topic: <a few words>
updated: YYYY-MM-DD
origin: task | user | external     # external = web page or fetched doc
source: "[[task-id]]" or a URL
---
The fact or lesson in a sentence or two, then the detail.
**Why:** what happened that taught it.
**Applies when:** when to recall it.
```

- **Belongs elsewhere:** shared project facts belong in that repo's `AGENTS.md`; per-project local operating facts
  in `projects/`; one task's plan/research in its task folder; cross-task design decisions in `design/`; user
  preferences in `user.md`.
- **Entering:** via `consolidate`, research delivery (`core/workflows.md`), or when the user asks to remember
  something. Log `promoted`.
- **Linking:** every note must be linked so it is findable. Link cross-project notes from `local/Laima/index.md`
  § Knowledge; link single-project notes from `local/Laima/projects/<project>.md` § Relates to (creating a minimal
  project note and adding `[[<project>]]` to `index.md` § Projects if needed).
- Delete wrong or obsolete notes (removing their links), or note what replaced them if archived tasks still link
  to them.
