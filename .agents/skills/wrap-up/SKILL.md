---
name: wrap-up
description: Use when the user ends the day, asks for a wrap-up or a check that nothing is dropped, before a long Laima session is cleared, or when they explicitly ask for an end-of-day retrospective.
---

# Wrap-up

**Opt-in retrospective:** never run automatically. On a standalone retrospective request, skip steps 1–10 and follow
[`.agents/skills/wrap-up/reference.md`](reference.md#opt-in-retrospective) for only explicitly listed conversations.
On a combined request, run steps 1–10 and apply that reference to listed conversations only.

1. **Inspect sessions and tasks:** list all sessions (multiplexer adapter § See all sessions), including unlabelled user
   sessions. Run `.agents/skills/wrap-up/scripts/open-tasks --orient`. Pair sessions to open records
   by recorded ids and Timeline addresses; expand only records that need action or look uncertain.
   Done when every session and open record is accounted for.
2. **Reconcile each open record:** collect missing reports (`launch` step 7), check worker holds/releases (`finish` step
   4), verify arrived waits (`not_before`) and fired `parked:` triggers, clear stale cues, and restore missing
   `needs_user` cues for asked unanswered questions. Run `finish` on completed unclosed tasks, advance overdue/due-today
   work within authority, flag stalled or unreadable records, and mention untagged user sessions without touching them.
   Done when every open record has a current disposition.
3. **Check vault integrity:** run `.agents/skills/wrap-up/scripts/check-vault --include-archive` (with
   `--tasks-dir <staging parent>`). Verify every finding firsthand without rewriting history; repair authorized record
   or index errors (mark added lines `(added at wrap-up)`), leaving `needs-archive` to step 4, and rerun after repairs.
   Remove a flagged stale staging folder only by `finish` step 7, after the cross-task check in `finish` step 5;
   otherwise list it.
   Done when repairs are verified and findings are listed.
4. **Archive** closed records with `.agents/skills/wrap-up/scripts/task archive` (skip if step 3 found none).
   Done when it exits 0, or every record it skipped is in your findings.
5. **Consolidate** (`consolidate` skill) when there are closed/archived records since `consolidated` (or an explicit
   memory request), or an unarchived daily log month > 30 days past; otherwise skip and leave `index.md` untouched.
6. **Look for repeats and refresh decisions:** take today's repairs, failures, corrections, permission questions and
   routine work, and search `local/Laima/log/` and the task records for earlier ones of the same kind. Raise in step 10
   at most the two that would save the user most, each as a yes-or-no question, and none that the user turned down
   before. Log each as `asked` and the answer as `answered`, where the next look finds them:
   - **A third return:** offer to look for the cause, with the three dates. Leave out routine checks, waits on others
     and causes the user has accepted.
   - **Five yeses in a row to the same action under the same conditions,** plain or by taking your recommendation (a no,
     a delay or a change starts the count again): offer a standing yes with its exceptions. Offer only what is the
     user's to allow in advance, leave out what needs a look each time (a cost, who gets access, what can't be undone),
     and name any rule of theirs that it would replace.
   - **A routine started by hand for the fifth day or week, or more often** (a brief, report or check in the same
     form): unless something else takes it over already, offer to hand it to the smallest thing that can run it: a skill
     the user calls, a scheduled session, or a bot where the multiplexer has them. Say how often it ran and what that
     would have saved. Leave out work that ends with its task.

   Then re-run `open-tasks --needs-user` if any record changed in steps 2–6; otherwise reuse step 1.
7. **Check the core:** run `git status -sb` in the Laima folder and note uncommitted changes or unpublished commits.
8. **Log** with `.agents/skills/wrap-up/scripts/log-event laima wrap-up "<counts and dispositions>"` when steps 2–6
   changed anything, recorded a worker disposition, or found new issues (skip logging on a clean no-op pass). Before
   committing after an interrupted run, inspect pending daily logs with
   `.agents/skills/wrap-up/scripts/task status Laima/log/` so no unverified or duplicate `wrap-up` line is committed.
   Done when today's log is verified or no-op holds.
9. **Commit the vault** with `.agents/skills/wrap-up/scripts/task commit "wrap-up $(date '+%F %H:%M')"`. Never commit or
   stage it with plain `git`, which a missing or redirected `local/.git` sends to the core repository. If it refuses:
   without `local/.git` run `set-up`, else report it as a finding.
   Done when it exits 0.
10. **Tell the user**, in order: **Waiting on you** (step 6's questions too), pending deliveries, what comes due
    tomorrow, running sessions, archived tasks, consolidation summary, unresolved vault findings, and core git status.
    Omit unfired parks and skipped no-op steps.
