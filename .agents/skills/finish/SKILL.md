---
name: finish
description: Use when a task's last step has reported, when the user says a task is done or should be dropped, or when a task found at wrap-up should be closed. Use step 4 alone to release an owned worker after its handoff or recheck it when a hold's release event arrives.
---

# Finish

Stopping before step 6 is normal while delivery waits on the user, a review or a release; keep the task open until
delivery is verified.

1. **Verify the work** against Done when (`core/verification.md`). Check the change in place (diff, checks, review
   independence on the exact delivery head). If the head changed after review by anything other than a clean rebase or
   non-logic edits, get the new diff reviewed before shipping. A dropped task skips to step 3 with the reason.
   Done when every pre-delivery condition has recorded evidence.
2. **Deliver** within `AGENTS.md` § Authority and project rules:
   - Answers/findings go to the user; drafted external messages are saved in the record and handed to the user to send.
   - Code changes: tell the user the verified stage (local, PR or shipped) and next actor. Before merging, check what
     the merge triggers (CI/deploy) and whether target-branch checks pass (`gh run list --branch <branch> --limit 5`).
     If merge triggers a release/deploy, verify the merge commit, set `waiting_on` and `not_before`, tell the user
     "merged, not yet live", and verify the live release before closing ([`reference.md`](reference.md#post-merge-release-wait)).
   - Record actionable user decisions in the record (`needs_user`, log `asked`) before asking; clear cues once settled.
   Done when delivery is complete or its wait/decision is recorded.
3. **Preserve artifacts:** copy outcome, evidence, decisions, review resolutions and follow-ups into the record. Copy
   any staged briefs, plans or reports into `local/work/<id>/` (`local/work/AGENTS.md` § The task folder,
   staged copies) and settle unfinished writes (`*.tmp`). Move named user deliverables to their destination and record
   their path. Note any recurring brief lesson under Follow-ups as `lesson:`.
   Done when the record stands on its own and, if a staging folder exists,
   `diff -rq <staging folder> local/work/<id>` shows no differing file and no staged-only file except those the record
   names as dropped.
4. **Release owned workers:** verify handoffs first. Keep a plan/build author while approval or review repairs are
   pending, a reviewer while PR posting is pending, or any session the user is actively reading/holding (record holds on
   Timeline and recheck on the release event). Close eligible idle/ended owned sessions (multiplexer adapter § Close a
   session), confirm absence in the listing, and note released or held workers in Timeline and today's log.
   Dropped/adopted sessions: [`reference.md`](reference.md#dropped-or-adopted-sessions).
   Done when eligible sessions are closed and holds/releases are recorded.
5. **Clean task-only workspaces** (after all holds release):
   - Task worktree: verify `git status --short --untracked-files=all` is empty and commits are pushed/merged (for
     squash/rebase merges check `gh pr view <pr> --json state,headRefOid`; standalone review copies:
     [`reference.md`](reference.md#standalone-review-copy-cleanup)). Stop and ask if anything is uncommitted or unpushed.
   - Check other open tasks' briefs for references to this workspace or staging folder before removing either
     ([`reference.md`](reference.md#cross-task-workspace-references)).
   - Remove the task worktree, merged local branch and staging folder (only after
     `.agents/skills/wrap-up/scripts/check-vault --tasks-dir <staging parent>` passes with no `staging-alias` error),
     and clear `worktree:`. Never remove a project's main checkout or `local/work/<id>/` (`wrap-up` archives it).
   Done when task-only artifacts and staging are gone and `worktree:` is empty.
6. **Record follow-ups and close:** open linked records for accepted unresolved obligations (moving any still-open user
   decision with its `needs_user` cue there and clearing the parent cue). Set `closed` and `outcome` (`delivered`,
   `answered`, `dropped` or `failed`), then run
   `.agents/skills/wrap-up/scripts/check-vault --record <record file>` and fix any errors.
   Done when `check-vault --record` passes cleanly.
7. **Log and commit vault:** log `finished` (starting with `<outcome>:`) or `dropped` with evidence. If `local/.git`
   exists, commit the vault: `git -C local add -A && git -C local commit -qm "<task-id> <outcome>"`.
8. **Tell the user** what was delivered and where (avoid repeating outcomes already delivered verbatim).
