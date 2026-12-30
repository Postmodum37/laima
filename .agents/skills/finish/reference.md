# Finish reference: cold-path release and cleanup

## Post-merge release wait

When a merge triggers a deploy or release workflow, the change is not live until that workflow finishes green and the
live check passes:
1. Verify the merge commit on the target branch, record `waiting_on` (repo, workflow, commit) and `not_before`, and tell
   the user "merged, not yet live". Do not poll; if the user wants immediate notification, start one `fast-worker`
   watcher (`core/delegation.md`).
2. When `not_before` arrives or the watcher reports, inspect the workflow run and live verification check. If green,
   record evidence and finish steps 5–8; if failed, report immediately and ask or take authorized rollback/fix steps.

## Standalone review copy cleanup

A worktree made only for reviewing an existing PR/branch has nothing of its own to push. Remove it with its throwaway
branch (multiplexer adapter § Close a session, else `git worktree remove <path>` without `--force`, then `git branch
-D <branch>`) once `git status --short --untracked-files=all` is empty, `HEAD` matches the recorded review pin, and no
other open brief references it.

## Cross-task workspace references

Before removing a task worktree or staging folder, grep open briefs (`local/work/*/brief-*.md` and active staging
folders) for its path. If another open task references it, keep the folder until that task no longer depends on it and
note the dependency on Timeline.

## Dropped or adopted sessions

- **Dropped task:** preserve any useful partial work in step 3, close owned sessions (even if still running) once
  captured, and record `outcome: dropped` with reason.
- **Adopted or unrecorded tagged session:** verify ownership with the user before closing an adopted session; report an
  unrecorded tagged session and leave it alone until the user decides.
