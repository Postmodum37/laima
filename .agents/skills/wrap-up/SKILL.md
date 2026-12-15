---
name: wrap-up
description: Use when the user ends the day, asks for a wrap-up or a check that nothing is dropped, or before a long Laima session is cleared.
---

# Wrap-up

1. **Look at every session**: the ones you tagged, finished ones included, and the plain listing for agent
   sessions without your tag (multiplexer adapter § See all sessions). Look also at every record in
   `local/work/` outside `archive/`. Run `scripts/open-tasks` in this skill's folder in both default and
   `--needs-user` modes. Read every open record in full, including waits and later work without a cue. Pair sessions
   to tasks by the ids the records hold (`sessions`, and the addresses on their Timeline), not by the tag alone. Done
   when each session and each record is in one of the cases of step 2.
2. **Settle each one:** reconcile each record you read in step 1 against current state and recorded
   decisions. Clear stale dependencies and cues, including on deferred or parked records. Restore missing cues for
   questions actually asked and still unanswered — excluding deferred or parked decisions not yet re-asked — with the
   full question as `local/work/AGENTS.md` describes. Before setting any record aside, collect assigned reports
   and recover blocked, idle, failed or exited workers' missing reports (`launch` step 7). Check due releases and worker
   holds (`finish`, including step 4's idle, draft and window checks), decisions and accepted follow-ups.
   Verify and record arrivals even on a park; advance only what the date or trigger allows.
   - An open record with a `parked:` line in Follow-ups: resume its workflow once evidence shows the named
     trigger fired, and clear the line when it resumes. Until then, leave it open and skip stalled classification.
   - A task whose work is done but which is not closed: run `finish`.
   - Keep asked, unanswered decisions for step 10's **Waiting on you**. Report pending delivery separately.
   - Check the delivery stage and next actor even before a PR exists. Name the next action and use
     `finish` step 2 to ask any outstanding question the user can decide now but hasn't yet been asked.
   - A wait on others: follow the schedule in root § At the start of a session. Merged: run `finish`.
     Changes requested or checks failed: take the workflow's next step.
   - A task listed as overdue, due today or arrived: take its next allowed step. Recheck a wait from `not_before`
     and set the next look if needed. For waiting or later work, settle arrived obligations first, then leave
     the rest until its date or trigger. Keep tomorrow's due work for the report in step 10.
   - A task with a session that is working: leave it; note it as running on.
   - Any other task with no session and no open question: it stalled. Take its workflow's next step, or ask
     the user.
   - A closed or archived task with a session of yours still listed: apply `finish` step 4 to release it.
   - A session tagged as yours that no record names is unknown: tell the user it is there, and leave it.
   - A live session that shows no status: read its screen.
   - A record listed as unreadable: read it, repair its frontmatter from its body where it shows what was
     meant, otherwise tell the user it is there.
   - An agent session without your tag is the user's: mention it, offer to adopt it, and leave it.
   Bring a rolled item back to the user when a relevant event, useful check or concrete decision makes it
   actionable. If several rolled records need the same review, check the evidence together and group the
   choices with each record's own next actor and trigger. Done when each record has a current disposition.
3. **Check the writes:** run `.agents/skills/wrap-up/scripts/check-vault --reconcile --since YYYY-MM-DD` (plus
   `--tasks-dir <task folders>` to flag stale task dirs) from the last completed wrap-up's day, inclusive. Check
   `finish` step 5's cross-task brief references before removing any flagged dir. This checks
   IDs globally and full lifecycles for unarchived tasks and those opened, closed or mentioned since then. Omit
   `--since` for full audits, an uncertain boundary or changes to older logs or archives since that wrap-up (compare
   vault history and pending edits).
   Missing coverage and unlabeled outcomes need evidence; a mismatch never authorizes rewriting history or
   inferring delivery.
   Check the source files and vault history. For uncertain `log-event --timeline` writes, rerun the same `log-event`
   command: it derives from current state and skips the exact line already present on either side. For each task
   touched since wrap-up verify launch logs and session
   ids, owned worker dispositions and evidence for each outcome. Repair authorized record/index errors; mark
   missing writes "(added at wrap-up)". Daily logs are append-only except placeholder times marked "(time set at
   wrap-up)". Rerun the check. Done when repairs pass, you have their count (zero included), and unresolved or
   historical findings are identified for the report. Leave `needs-archive` warnings to step 4.
4. **Archive** each direct closed record without an identity conflict. Collect ID and outcome for step 10. Make
   the `local/work/archive/<closed YYYY-MM>/` directory. With exact source and destination filenames, link before
   unlinking: an existing file makes the link fail rather than replace history.

   ```sh
   sh -c 'test ! -d "$2" && ln "$1" "$2" && test "$1" -ef "$2" && unlink "$1" && test ! -e "$1" && test -f "$2"' archive "$src" "$dst"
   ```

   On failure stop for that record, preserve both copies and report the paths. Done when each move is verified
   or its exception accounted for.
5. **Consolidate:** run the `consolidate` skill.
6. **Refresh the decision list for the report:** run `scripts/open-tasks --needs-user` after the repairs and closures.
   Report only the asked, unanswered choices the user can act on.
7. **Log** a `wrap-up` line with `.agents/skills/wrap-up/scripts/log-event laima wrap-up "<detail>"`: tasks open,
   closed and archived in step 4, waiting on the user, sessions left running, writes repaired.
8. **Check the core:** `git status -sb` in the Laima folder. Report uncommitted core changes, and commits ahead of
   the remote that wait for the user's word to publish; committing them belongs to the `authoring` skill.
9. **Commit the vault,** its undo, from the Laima folder: `git -C local add -A && git -C local commit -qm "wrap-up
   $(date '+%F %H:%M')"`; a day without writes prints `nothing to commit`. Where `local/.git` is missing, run
   `set-up`, which makes it. Done when `git -C local status --short` prints nothing.
10. **Tell the user**, in this order: what needs them (`persona.md` § How you speak to the user), what comes due
    tomorrow, what runs on without them, and the IDs and outcomes collected in step 4. Apply step 2's park check.
    Omit unfired parks from the whole reply, including counts and side notes, unless the user asks about parked work.
    Then sign off.

Verified: 2026-12-14, Codex 0.177.4 on Herdr 0.1.23 (synthetic decision lists only). Not yet run: live PR judgment turn in docs/testing.md and unrun cases in cases.md.
