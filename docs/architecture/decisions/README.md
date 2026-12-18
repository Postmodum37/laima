# Decisions

Short records of the structural choices behind Laima's core: what was chosen, what else was weighed, what it costs and
when to look at it again. They let a later change start from the reasons instead of guessing at them, and they let a
reversal be a decision instead of drift. They are not part of any session's routine startup; the current rules stay in
their owner files, mapped in [the architecture index](../README.md) and [the structure map](../structure.md).

## Index

| # | Decision | Status | Date |
|-|-|-|-|
| [0001](0001-core-and-vault-in-one-checkout.md) | Core and vault in one checkout, the vault git-ignored except its five guides | Accepted | 2026-11-22 |

## When to write one

Write a record when a change to the core meets all three:

- **It is structural:** it changes a boundary (core and vault, Primary and other sessions, what loads at start),
  a folder or kind of file, who owns or writes something, or a lifecycle, across more than one owner file.
- **There was a real alternative** that a reasonable maintainer could pick, so a later reader might undo it without
  knowing why it stands.
- **Reversing it costs more than an edit:** migration, a vault repair, or changed behaviour in every installation.

Most changes meet none of these, and their record is the commit message (`CONTRIBUTING.md` § The commit message):
sharpening a rule after a miss, adding a skill, adapter or note of an existing kind, a version bump, a fix. A short
"why" already in a decision table of [the architecture index](../README.md) is enough for a choice nobody
contests; link it rather than copy it into a record.

Decisions about one user's setup or their projects are private and go to the vault, `local/Laima/design/`
(`local/Laima/AGENTS.md` § Where each kind of document goes). A record here is published with the core, so it
passes `docs/authoring.md` § Core or local: no person, project, task id or machine path, and examples invented.

## Status

| Status | Meaning | Who sets it |
|-|-|-|
| **Proposed** | Written for a decision not yet made; nothing in the owner files depends on it | Anyone, in a local commit |
| **Accepted** | The decision holds, and the owner files carry it | The maintainer's word, cited by date, issue or pull request; or, for a record written after the fact, the core commit that made the change |
| **Rejected** | Proposed and declined; kept so the question is not reopened blind | The maintainer's word, cited the same way |
| **Superseded by NNNN** | A later record replaced it | The later record, when it is accepted |

An agent writes Proposed and never sets Accepted or Rejected on its own judgment. A record written after the fact
for a choice already in the core is Accepted on the evidence of that commit, and says it was recorded later.

## Changing a record

An accepted record is not rewritten when the decision changes. Write a new record that names the old one in
`Supersedes`, set the old one's status to `Superseded by NNNN` and its `Superseded by` line, and change nothing
else in it. Fix typos and broken links in place. Update the index row in the same commit.

Look at a record again when one of its revisit criteria happens, or when a change would contradict it. If the
decision still holds, add a dated line under § Revisit criteria saying so and why; if it does not, supersede it.

## Layout

One file per decision, `NNNN-slug.md`, numbered in order and never reused. Copy the template below. Keep a
record to about a page: link the commit, issue or dated reference that holds the evidence instead of restating it.
The decision's date is when it was made or first shipped; a record written later gives both.

```markdown
# NNNN: <the decision, as a short statement>

- Status: Proposed | Accepted | Rejected | Superseded by NNNN
- Date: YYYY-MM-DD (decided or first shipped); recorded YYYY-MM-DD if later
- Evidence: <commit, issue, pull request, the maintainer's decision with its date, or a dated reference>
- Supersedes: <NNNN or none>
- Superseded by: <NNNN or none>

## Context
The forces and constraints that made this a decision, in a few sentences.

## Decision
What was chosen, stated so the owner files can be checked against it. Link each owner file.

## Alternatives
Each option weighed, and why it was not chosen.

## Consequences
What gets easier and what gets harder, including costs that are accepted.

## Revisit criteria
Observable events that would reopen the decision. Dated lines below record each look and its result.
```
