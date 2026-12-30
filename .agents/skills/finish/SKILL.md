---
name: finish
description: Use when a task's last step has reported, when the user says a task is done or should be dropped, or when a task found at wrap-up should be closed. Use step 4 alone to release an owned session after its handoff or recheck it when a hold's release event arrives.
---

# Finish

Stopping before step 6 is normal while delivery waits on the user, a review or a release; keep the task open until
delivery is verified.

1. **Verify the work** against Done when (`core/verification.md`), checking the change in place and any review on the
   exact delivery head. A dropped task skips to step 3 with the reason.
   Done when every pre-delivery condition has recorded evidence.
2. **Deliver** within `AGENTS.md` § Authority and project rules:
   - Answers/findings go to the user; drafted external messages are saved in the record and handed to the user to send.
   - Code changes: tell the user the verified stage (local, PR or shipped) and next actor. Before merging, check what
     the merge triggers (CI/deploy) and whether target-branch checks pass (`gh run list --branch <branch> --limit 5`).
     If merge triggers a release/deploy, verify the merge commit, set `waiting_on` and `not_before`, tell the user
     "merged, not yet live", and verify the live release before closing ([`reference.md`](reference.md#post-merge-release-wait)).
   - Record actionable user decisions in the record (`needs_user`, log `asked`) before asking; clear cues once settled.
   Done when delivery is complete or its wait/decision is recorded.
3. **Preserve artifacts:** copy outcome, evidence, decisions, review resolutions and follow-ups into the record, and
   settle unfinished writes (`*.tmp`). Step 6 copies staged plans, briefs and reports; save any other staged file a
   conclusion rests on into `local/work/<id>/` now. Move named user deliverables to their destination and record their
   path.
   Done when the record stands on its own.
4. **Release owned sessions** once their report is checked, so that an open session means running work. When a review,
   an approval or a fix later sends one more work, resume it from its id with its context (`launch` § Resume or adopt).
   Hold one only while it watches something or the user is reading it (record holds on Timeline and recheck on the
   release event). Close eligible idle/ended owned sessions (multiplexer adapter § Close a session), confirm absence in
   the listing, and note released or held sessions in Timeline and today's log.
   Dropped/adopted sessions: [`reference.md`](reference.md#dropped-or-adopted-sessions).
   Done when eligible sessions are closed and holds/releases are recorded.
5. **Clean task-only workspaces** (after all holds release):
   - Task worktree: verify `git status --short --untracked-files=all` is empty and commits are pushed/merged (for
     squash/rebase merges check `gh pr view <pr> --json state,headRefOid`; standalone review copies:
     [`reference.md`](reference.md#standalone-review-copy-cleanup)). Stop and ask if anything is uncommitted or unpushed.
   - Check other open tasks' briefs for references to this workspace or staging folder before removing either
     ([`reference.md`](reference.md#cross-task-workspace-references)).
   - Remove the task worktree and merged local branch, or the multiplexer workspace of a task without one, and clear
     `worktree:`. Never remove a project's main checkout.
   Done when the worktree and branch are gone and `worktree:` is empty.
6. **Record follow-ups and close:** open linked records for accepted unresolved obligations (moving any still-open user
   decision with its `needs_user` cue there and clearing the parent cue). Then close, log and commit in one call:

   ```sh
   .agents/skills/wrap-up/scripts/task close <id> --outcome <delivered|answered|dropped|failed> --detail '<one clause>' \
     --lesson '<what this task taught, or none>' --evidence '<commit, PR or report>' [--staging <staging folder>] --commit
   ```

   Fix what it refuses. Pass `--allow-no-sessions` only when no session ran, and no `--staging` for a flat record.
   Done when it exits 0. If it fails after printing `closed`, only the commit is missing: fix the cause and run the
   `task commit` it names.
7. **Remove the staging folder** once `diff -rq <staging folder> local/work/<id>` shows no differing or staged-only file
   except those the record explains, and `.agents/skills/wrap-up/scripts/check-vault --tasks-dir <staging parent>`
   exits 0. Keep a flat record's folder: it holds the task's files.
8. **Tell the user** what was delivered and where (avoid repeating outcomes already delivered verbatim).
