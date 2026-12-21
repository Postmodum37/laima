# local/Laima/projects/: what you work on

`registry.md` lists every tracked folder, grouped by project (one or more repos worked on together):

```markdown
## <project>
- **<name>**: <short purpose> | path: `<local path>` | remote: <url or none> | instructions: `<AGENTS.md, CLAUDE.md, GEMINI.md, or none>`
```

Verify the path exists before launching there. Dormant folders get no entry; add new ones via `set-up`.

A project note `<project>.md` holds only personal or Laima-specific operating facts (workspace paths, harness/model
pins, local shipping preferences). Include only headings with content:

```markdown
---
project: <name>
updated: YYYY-MM-DD
---
## Relates to            other projects or single-project knowledge notes, and when to read them
## Issues                where work comes from and how it is tracked
## Done means            definition of done, reviewer, and how changes ship
## Workflow and harness  workflow, actions, harness, or model overrides and why
## Workspaces            branch/worktree rules, concurrency, and heavy commands
## Authority             grants or restrictions beyond defaults
## Obligations           standing duties for work here
## Existing memory       pointers (never copies) to memory harnesses already hold
```

- Shared project facts belong in the repo's own `AGENTS.md`/`CLAUDE.md`, not here.
- When creating `<project>.md` (including a `## Relates to`-only note for a single-project knowledge note), add
  `[[<project>]]` to `local/Laima/index.md` § Projects.
