# Context and handoffs

Keep briefs, plans, reports and numbered messages beside the record in its task folder (`local/work/AGENTS.md`
§ The task folder), or in the staging folder `launch` step 2 gives a session without vault paths.
Point to durable evidence by absolute path and section or commit. Carry decisions, holds and authority in the
brief itself. On replacement name superseded instructions, verified progress, outstanding claims, repair owner
and next action. For a checkpoint use `launch/reference.md` § Checkpoint restart under `.agents/skills/`.

Reports go to the assigning session (child to Lead, Lead to Primary), except an explicitly assigned peer route. Use
`launch` § The report block for the recipient's current transport. A report to Primary from the task folder reads
Primary's route only after publishing, so a Primary that takes over gets each handoff once, by wake or from disk;
routes to a Lead or peer stay literal. Give each assignment its own slug for brief,
report and message files. Put the result or blocking question, evidence pointer and need in the message; keep detail
in the report. On receipt verify sender, assignment and revision before acting. Record the reference once; `launch`
step 7 handles missing, repeated and corrected messages. A queue receipt isn't an answer.

Bound work to a checkable slice. Prepare a checkpoint near 80 model turns and stop by 100 or before 250k context
tokens, earlier for tighter limits. Without counters stop at the slice end or repeated failure without new evidence.
If unfinished report blocked with checkpoint evidence. Keep alternate HOME, state or routing overrides local to
the test command and verify the recipient back in the original environment.

In-session compaction summaries drop recurring identifiers and the reasoning that turns evidence into an edit, even
when target file paths survive, and repeated compactions compound the loss until the session loops on exploration
instead of finishing the work. Do not rely on a compaction summary to carry task state across boundaries:
- **Checkpoint payload on disk.** Record two layers in the task folder before a checkpoint or replacement: exact
  mechanical anchors copied from tool output (file paths, symbols, commit or dirty-file state, and the failing
  check's raw error signature), and the executable continuation state (confirmed diagnosis, the specific edit
  intended and why, approaches already ruled out, and the verification check that proves the fix). Paths and
  snippets alone are not enough without the reasoning that connects them to the next edit.
- **When compaction fires mid-slice.** After a first compaction, treat the summary as an unverified lead and
  re-ground against on-disk files, the task folder and the failing check before acting on summarized reasoning.
  If a second compaction fires on the same slice, or after a first compaction when the diagnosis and intended edit
  are no longer clear from disk, stop and hand off a checkpoint for a fresh restart (`launch/reference.md`
  § Checkpoint restart) instead of continuing through chained compactions.
