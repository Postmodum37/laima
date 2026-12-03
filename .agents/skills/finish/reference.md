# Finish reference: cold-path release and cleanup

Cold-path procedures linked from [`.agents/skills/finish/SKILL.md`](SKILL.md).

## Incomplete delivery before release

When delivery is still incomplete (an approval not yet given, an authorized merge not yet made, a release blocked by a
check or an owner's answer), give it an owner in the same turn before releasing the worker, because a released worker
no longer brings it back:

1. **Automated project gates only:** where every remaining gate is enforced by the project's own mechanism, take the
   next authorized step and read back what it did.
   - Before queuing or running a merge, run `SKILL.md` step 2's target-branch check first (what the merge sets off and
     `gh run list --branch <branch> --limit 5` passing now); a failing target branch is a gate outside auto-merge, so
     queue nothing and record it as an outside gate below.
   - When the target branch is clean on GitHub, run:
     ```sh
     gh pr merge <pr> --auto <project merge method flag> --match-head-commit <reviewed sha>
     gh pr view <pr> --json state,mergeCommit,autoMergeRequest,headRefOid
     ```
   - It can merge at once or queue. Because the head SHA is checked only when the command runs (not on later pushes),
     record a queued merge in `waiting_on` with a `not_before`, and on recheck compare `headRefOid` with the reviewed
     SHA; queued is not shipped.
2. **Outside gates or unqueued readback:** where a gate lives outside that mechanism (a person's answer, a condition
   in the pull request's text, the user's word not to ship yet), or the readback shows neither a merge nor a queued
   request, queue nothing (a queue would carry the change past that gate) and record its owner per
   `local/work/AGENTS.md`. A delivery already shown complete needs neither.

## Dropped, adopted and unrecorded sessions

- **Dropped task:** close sessions still working or at a dialog as well, once `SKILL.md` step 3 captures what their
  screens show and any live user hold has released.
- **Adopted session:** belongs to the user and stays open; tell the user when the task closes.
- **Unrecorded tagged session:** a session tagged with the task id that the task record does not name is not one you
  can prove is yours; leave it open and tell the user it is there.

## Standalone review copy cleanup

Eligibility check only for a standalone Review detached worktree (exempt from the remote check in `SKILL.md` step 5):
1. Confirm delivery is complete, this path is the recorded detached reviewer copy, and no other task uses it.
2. Confirm the worktree is clean and `git rev-parse HEAD` matches the pin in the task record, original review brief or
   report.
3. Return to `SKILL.md` step 5 to run the mandatory cross-task brief reference search before removing the worktree
   there with `git worktree remove` (without `--force`).

## Cross-task workspace references

When a search of other open tasks' briefs in the task folders from `local/Laima/setup.md` finds paths into the
workspace being removed:

1. Check that each referenced artifact exists and matches its recorded pin where applicable.
2. Read the durable copy back and update the referring brief to point to the durable copy before removing its source.
3. If a live worker already holds that referring brief, keep the source workspace until the worker no longer needs it
   or receives the new durable path in its task conversation (multiplexer adapter § Message a session), and confirm
   receipt or acknowledgement before removing the source.
4. If any reference remains unresolved or an artifact is missing, keep the workspace and record the referring task or
   brief and the event that permits removal.
