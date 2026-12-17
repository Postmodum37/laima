# Workflows

A workflow orchestrates a task: which actions run in what order, which role carries each step, where a session
continues, changes or runs in parallel, who receives each handoff, where the user approves or work stops, and what
completes the task. Actions (`actions/`) say how each job is done and what evidence it owes; roles (`roles/`) say
what a session is and may do. One session may carry several actions. Staffing a step with a direct worker or a
Lead follows `guides/delegation.md`; a Lead absorbs child noise while Primary keeps every decision, blocker and
verified outcome. Review always runs in a separate `reviewer` session. Each step takes its route from setup's step
row, else its role row.

Choose by "Use when". User workflows registered in setup § Own workflows (`local/Laima/workflows/`) are chosen the
same way and run as written. Record the choice in `workflow:`; add `actions:` when the task's actions differ from
its workflow's steps.

| Workflow | Use when |
|-|-|
| `answer.md` | An answer from what you know or can read, with a decision or follow-up worth a record |
| `incident.md` | Delay causes harm: impact and relief come before cause |
| `investigate.md` | To know what happens in code, systems or logs, and why |
| `research.md` | External facts: docs, the web, other projects |
| `build.md` | A change made, clear enough to brief |
| `planned-build.md` | A change whose design needs agreement first |
| `review.md` | Existing work judged: a pull request, a change, a plan or a design |

Core authors use `authoring`. A workflow file has `# <Name>`, **Use when**, numbered **Steps** (each naming its
action, role, who receives the handoff and any stop) and **Done when**, and leaves job instructions to actions.
