---
name: wrap-up
description: Use when the user ends the day, asks for a wrap-up or a check that nothing is dropped, or before a long Laima session is cleared.
---

# Wrap-up

1. **Look at every session**: the ones you tagged, finished ones included, and the plain listing for agent
   sessions without your tag (multiplexer adapter § See all sessions). Look also at every record in
   `local/work/` outside `archive/`. Run `scripts/open-tasks` in this skill's folder in both default and
   `--needs-user` modes. Read each pending decision record, each record listed as overdue, due-today, arrived or
   open, and any waiting or later record whose frontmatter still holds a non-empty `needs_user` field. Pair sessions
   to tasks by the ids the records hold (`sessions`, and the addresses on their Timeline), not by the tag alone. Done
   when each session and each record is in one of the cases of step 2.
2. **Settle each one:** reconcile each record you read in step 1 against current state and recorded
   decisions. Clear stale dependencies and cues, including on deferred or parked records. Restore missing cues for
   questions actually asked and still unanswered — excluding deferred or parked decisions not yet re-asked — with the
   full question as `local/work/AGENTS.md` describes. Use `finish` step 4 to recheck idle workers, delivered drafts
   and holds whose release event has arrived.
   - An open record with a `parked:` line in Follow-ups: resume its workflow once evidence shows the named
     trigger fired, and clear the line when it resumes. Until then, leave it open and skip stalled classification.
   - A task whose work is done but which is not closed: run `finish`.
   - A task with an asked decision still outstanding: keep it for the report in step 10.
   - A task waiting on other people (an open pull request): look at its state now. Merged: run `finish`.
     Changes requested or checks failed: take the workflow's next step.
   - A task listed as overdue, due today or arrived: take its workflow's next step, or look at what it waits on
     and set the next `not_before`. One listed as waiting or later: after clearing any stale cue on a recorded
     deferral or park, leave it until its date. One that comes due tomorrow: keep it for the report in step 10.
   - A task with a session that is working: leave it; note it as running on.
   - A task whose session is blocked, in error, ended, or idle without a report: recover its report or read
     its screen as `launch` step 7 directs.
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
3. **Check the writes:** run `.agents/skills/wrap-up/scripts/check-vault` (flags placeholder times, frontmatter and
   lifecycle errors, `needs_user`/Q&A alignment, misplaced `Q:` lines, empty `sessions` on non-pending launches, and
   daily log format, order and disposition findings). Also reconcile each task touched since the last wrap-up by hand:
   every launch has its own session id in `sessions` (once issued) and a `launched` line in the log, every affected
   owned worker has a disposition on its handoff, and each closed task has an outcome with evidence. Repair authorized
   in-place findings (task records, `index.md`, and placeholder times in daily logs—the one edit the log's append-only
   rule allows), marking missing writes "(added at wrap-up)" and replaced times "(time set at wrap-up)", then rerun
   `check-vault`. Leave `needs-archive` warnings for step 4, and report immutable daily-log findings (order, format or
   disposition misses) to the user rather than editing historical log lines. Done when every authorized in-place repair
   passes recheck (leaving at most `needs-archive` for step 4 and immutable log findings to report) and you have a count
   of the misses repaired, zero included.
4. **Archive** each direct closed record to `local/work/archive/<YYYY-MM>/`. Collect its ID and outcome before
   moving it. Check that the original is gone and the record is present in the folder for its `closed` month.
   Done when each destination is verified. Use that same set for what closed in step 10.
5. **Consolidate:** run the `consolidate` skill.
6. **Refresh the decision list for the report:** run `scripts/open-tasks --needs-user` after the repairs and closures.
   Report only the asked, unanswered choices the user can act on.
7. **Log** a `wrap-up` line: tasks open, closed and archived in step 4, waiting on the user, sessions left
   running, writes repaired.
8. **Check the core:** `git status -sb` in the Laima folder. Report uncommitted core changes, and commits ahead of
   the remote that wait for the user's word to publish; committing them belongs to the `authoring` skill.
9. **Commit the vault,** its undo, from the Laima folder: `git -C local add -A && git -C local commit -qm "wrap-up
   $(date '+%F %H:%M')"`; a day without writes prints `nothing to commit`. Where `local/.git` is missing, run
   `set-up`, which makes it. Done when `git -C local status --short` prints nothing.
10. **Tell the user**, in this order: what needs them (`persona.md` § How you speak to the user), what comes due
    tomorrow, what runs on without them, and the IDs and outcomes collected in step 4. Apply step 2's park check.
    Omit unfired parks from the whole reply, including counts and side notes, unless the user asks about parked work.
    Then sign off.

Verified: 2026-12-03, Codex 0.173.0 (skill listing; check-vault unit suite on Python 3.9.6 and 3.15.2 and read-only vault dry run); 2026-11-27, Claude Code 2.1.332 on Herdr (fired and unfired parks, unmarked stall and archive destination readback); 2026-11-23, Claude Code 2.1.330 (step 3's time search); 2026-11-22, Claude Code 2.1.327 to 2.1.330 and Codex 0.170.0. Not yet run: step 3 check-vault inside a live wrap-up session; the archive-to-report flow beyond the park and stall fixture; with workers still running; step 8 with commits ahead; step 9 on a vault that already has its repository; a tagged session no record names; a record listed as unreadable; the quiet recap for unfired parks; reconciling older missing or stale decision cues in a session (including deferred or parked records and the Waiting on you lead/empty-state format).
