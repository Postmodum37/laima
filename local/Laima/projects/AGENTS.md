# local/Laima/projects/: what you work on

`registry.md` lists every tracked folder, grouped under its project. A project is one or more folders worked on
together, most often git repositories. One line per folder:

```markdown
## <project>
- **<name>**: <purpose in a few words> | path: `<local path>` | remote: <url or none> | instructions: `<the instruction files in the folder (AGENTS.md, CLAUDE.md, .claude/CLAUDE.md, GEMINI.md), or none>`
```

The name is the key; the path is a lead, so check it exists before launching there.

A project note, `<project>.md`, holds only personal or Laima-specific operating facts that do not belong in the
project's own repository (workspace paths, harness/model pins, local shipping preferences). Create it when there
is such a fact, with only the headings that have content:

```markdown
---
project: <name>
updated: YYYY-MM-DD
---
## Relates to          other projects or single-project knowledge notes, and when to read them
## Issues              where work comes from and how it is tracked
## Done means          the definition of done; who reviews; how a change ships (in place, a commit, a pull request)
## Workflow and harness   which workflow, actions, harness or model its work needs, and why
## Workspaces          where and how a task makes its change (the folder itself, a branch, new or kept
                       worktrees and their place), how many tasks may at once, and what is heavy to run
## Authority           what this project grants or restricts beyond the default
## Obligations         standing duties for any work here, such as a log to keep updated
## Existing memory     pointers to memory the harnesses already hold for it
```

- Shared project facts (architecture, commands, conventions, gotchas) belong in the project's own instruction file
  (`AGENTS.md` / `CLAUDE.md`): read them there, and propose or make updates there instead of stashing them here.
  Put shipping or workspace rules in this note only when they are local to this user or Laima's setup.
- Dormant folders get no line and no note. Add one through the `set-up` skill when work starts there.
- Existing memory is pointed to, never copied in.
- Single-project notes in `local/Laima/knowledge/` link from `## Relates to` per `local/Laima/knowledge/AGENTS.md`; a
  tracked project with no other local facts can hold a `## Relates to`-only note for that link. Whenever a project note
  is created, add `[[<project>]]` to `local/Laima/index.md` § Projects.
