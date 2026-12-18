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
   - When the target branch is clean on GitHub and every remaining gate is project-enforced, run:
     ```sh
     gh pr merge <pr> --auto <project merge method flag> --match-head-commit <reviewed sha>
     gh pr view <pr> --json state,mergeCommit,autoMergeRequest,headRefOid
     ```
   - It can merge at once or queue. `--match-head-commit` checks the head SHA only when the command runs, and GitHub
     auto-merge does not cancel on a writer's later push unless project rules or a merge queue enforce re-review on
     new commits. Treat any review condition tied to a specific SHA as an outside gate below unless the project
     enforces that review condition on a writer's replacement head: when unenforced, queue nothing with `--auto`, wait
     for checks to pass, and run a direct SHA-checked merge
     (`gh pr merge <pr> <project merge method flag> --match-head-commit <reviewed sha>`). Where queuing is allowed,
     record the queued merge in `waiting_on` with a `not_before`, and on recheck compare `headRefOid` with the
     reviewed SHA; queued is not shipped.
2. **Outside gates or unqueued readback:** where a gate lives outside that mechanism (a person's answer, a condition
   in the pull request's text, the user's word not to ship yet, or a SHA-pinned review not enforced on later pushes by
   project rules), or the readback shows neither a merge nor a queued request, queue nothing (a queue would carry the
   change past that gate). For the user's decision apply `SKILL.md` step 2. Record who acts next. Give an external
   dependency one open record with `waiting_on`, next check (`not_before`) and any deadline (`due`). If the date
   would hide a decision, move the wait to a linked record as in step 6. Keep delivery open until its gates clear.

## Post-merge release wait

When a merge sets off a release or deploy on the target branch (`SKILL.md` step 2), the merge is not delivery:

1. **At the merge,** before any cleanup that could pause: read the merge commit from the project tool (on GitHub,
   `gh pr view <pr> --json state,mergeCommit,headRefOid`) and write it and the wait into the record. Set
   `waiting_on: post-merge <repository> <workflow> on <branch> (<short merge sha>)`, one entry per repository when
   several merged, and `not_before` from `date` to when the runs should end (the window the project note or the
   project's instructions give, else about 15 minutes after the merge). Leave `closed`, `outcome` and `needs_user`
   empty, and keep no `sleep` or watch command of your own on it: `open-tasks` shows the record `arrived` at
   `not_before`, so orientation, catch-up or wrap-up picks it up. Only a wait that must be acted on sooner gets a
   session, the one watcher of `guides/delegation.md`, whose report counts as news under item 3. Then run
   `SKILL.md` steps 3, 4 and 5. The record holds the evidence, and a fix for a failed release starts from the updated
   target branch in a new workspace, so the merged one is not kept (a worktree the record's "Done when" keeps for a
   later check stays). A step 4 hold or a step 5 question pauses cleanup without ending the wait; step 6 waits for
   both cleanup and the releases.
2. **Asking the user during the wait** (a cleanup question, a manual gate, an overrun, a failure): clear
   `not_before` in the same edit that sets `needs_user`, because a future `not_before` hides the question from
   `open-tasks --needs-user` and `check-vault` rejects the pair. Keep `waiting_on` entries for releases still
   pending, and look at them again when the user answers or at the next orientation.
3. **On or after `not_before`,** check each repository separately. For earlier news or an explicit check request
   (root § At the start of a session), verify just the affected release:
   - **What counts is the release, not a green workflow.** A workflow that deploys the branch's latest commit can
     pass with its deploy job skipped, or publish a later revision than the commit it ran for. Read the deploy job
     or release and the revision it published (on GitHub, `gh run view <id> --json jobs` and that job's log or
     summary), then confirm the merge commit is that revision or an ancestor of it:
     `git merge-base --is-ancestor <merge sha> <deployed sha>` after a fetch (on GitHub, also
     `gh api repos/<owner>/<repo>/compare/<merge sha>...<deployed sha>` showing `ahead` or `identical`). Take the
     run's own commit as the published revision only where the project says its deploy publishes exactly that.
     Include the project's live checks and any post-delivery check in the task's "Done when" per `SKILL.md` step 2.
   - **Finding the run:** start from the branch's recent runs (on GitHub, `gh run list --branch <branch> --limit 5`).
     When no qualifying release shows, look up the release workflow and its prerequisite for the merge commit and
     newer ones (on GitHub, `gh run list --workflow <name> --commit <sha>`, or a wider `--limit`).
   - **Pending:** a release or its prerequisite queued, running or not started yet, or a cancelled or superseded
     run whose successor (which would contain the merge) is queued or running. Set the next `not_before` from
     `date`; a cancelled run with a live successor is not a failure.
   - **Blocked:** apply `AGENTS.md` § Authority to a manual gate. Ask for approvals reserved to the user.
     A prerequisite that failed, a release that never started, a green workflow that published nothing, or one
     still not done at about twice its window: investigate as for a failure.
   - **Verified:** record the release (run id or link, the deployed revision, any live check) under Outcome and
     remove that repository's entry from `waiting_on`.
   - **Failed, cancelled or timed out,** with no later release that contains the merge commit: read the failure (on
     GitHub, `gh run view <id> --log-failed`) into the record, log `failed`, remove that repository's entry, and
     apply `SKILL.md` step 2 to recovery: fix from the updated target, rerun or revert. Ask with a
     recommendation unless already decided and authorized. Keep other repositories' entries.
     After a fix or rerun, apply the close condition below. After a revert the task closes `failed`, and `dropped`
     only on the user's word.
4. **Close** after every required release and outcome check passes (or the user takes over). When `waiting_on`
   and `not_before` are empty, go on to `SKILL.md` step 6 (outcome `delivered` once its sent-final coverage check
   passes).
5. **No release on merge:** use the project's delivery target and `SKILL.md` step 2 for any remaining outcome check.
   If the user takes over watching the release, record the handoff.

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

When a search of other open tasks' briefs finds paths into the workspace or staging folder being removed:

1. Check that each referenced artifact exists and matches its recorded pin where applicable.
2. Read the durable copy back and update the referring brief to point to the durable copy before removing its source.
3. If a live worker already holds that referring brief, keep the source workspace or staging folder until the worker no
   longer needs it or receives the new durable path in its task conversation (multiplexer adapter § Message a session),
   and confirm receipt or acknowledgement before removing the source.
4. If any reference remains unresolved or an artifact is missing, keep the source workspace or staging folder and record
   the referring task or brief and the event that permits removal.

## Sent-final coverage

From `SKILL.md` step 4. For each result, decision or verified delivery/release outcome owed to the user, match the
latest verified report revision (or step 2's latest verified facts where there is no worker report) against the
actual final replies already sent for that task (Codex: harness adapter § Gotchas, Result delivery) before releasing
the worker or closing the task. The check passes only when those clearly related sent finals together state each
applicable element the latest revision or outcome establishes or leaves open: material findings, implications and
why (decisive evidence, material scope or limits), the recommendation, and any outstanding user decision. Earlier
claims superseded, contradicted or withdrawn by a later revision or outcome do not count: deliver the correction or
withdrawal in a later sent final clearly tied to the task (without repeating unchanged elements already covered),
and clear any moot decision cue while settling its `Q` entry. A concise synthesis — standalone or grouped — passes
when it carries every applicable element (omit elements the source does not raise; no essays or invented questions).
A status or headline aside omitting any applicable element fails, even with a report link or a `delivered` label or
record note, because links and labels drop what the user needs to judge or decide. If any applicable element is
missing — or a later revision or outcome adds, changes or withdraws one not yet in sent final text — record pending
delivery, the revision or outcome reference and what is missing on the Timeline, keep the task open and hold the
worker if present, deliver the missing synthesis or delta in your next final reply (recording `needs_user` per step
2 for any open decision), and recheck on the next turn or return. A duplicate notification or wake neither settles
an undelivered revision nor calls for re-sending one those sent finals already cover.
