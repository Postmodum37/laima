# Build

**Use when** the user wants a change made and the way to make it is clear enough to brief. When the design needs
agreeing first, use Planned build.

**Steps**
1. **Builder** (`roles/builder.md`): launch in the place the project gives for a change (`launch` step 2). Its
   brief says how far delivery goes until you send word. The builder makes the change, verifies it, has it
   reviewed inside its own harness and reports with evidence. Laima makes the change herself, with no builder,
   when it is one command or API call the user approved in that form (a merge, closing an issue, one setting),
   followed by a read-back that shows it took effect: a session would cost more than the change. The record's
   Timeline says she made it and why, and the project's documentation rules still apply to it.
2. **Laima** checks the report against facts: the change is where the report says (the commit on its branch, or
   the files in the folder), the verification named in "Done when" was run and passed, and the builder's review
   ran, with each finding fixed or answered. Run or read it yourself when it is cheap. A test target that passed
   shows behaviour only through the examples it executed, so read the runner's own counts (its summary or result
   file): when they show none, or only skipped, ignored or pending ones, say that the target exited green with
   no example run, because a runner reports such a target as passed, and add only the build or fixture steps the
   output shows. When the report gives no counts, say that the claim stops at the target's status. Where the
   user's ask or the done condition requires that behaviour to pass, the work goes back to the builder.
   Otherwise deliver the report as it stands, with the gap named, and offer the test that would close it: a
   second brief for that test is new work, started on the user's word (`persona.md` § How you work), since the
   named gap is often all they needed to decide.
   Write into the record where the change is and what the builder made for it (a branch, a worktree: the
   record's `branch` and `worktree` fields).
3. **Reviewer** (`roles/reviewer.md`), only when the change touches a risky area (authentication, payments,
   stored data, concurrency), follows an approved plan, or the project note or the user asks for one: a new
   session, pinned to the commit or to the files as they stand, while the builder waits. Any other change goes
   to step 5 on the builder's own review: a session for each step costs a handoff and a wait, which pays only
   where a miss is expensive. Write in the record's Decisions which of these applies, or that none does, so the
   choice is made on the change rather than out of habit.
4. **Builder** fixes what the reviewer found and reports the new state. Brief the fix with the findings to fix and
   nothing more: anything else the builder finds goes in its report for you to decide, because each unasked fix
   is new code for the next round to review. Read the fix yourself (under git, `git diff <reviewed>..<new>`;
   otherwise the files the builder lists as changed). Fixes that change no logic end the review once you have read
   them. When a fix changed logic, repeat steps 2 to 4 and write in the record which fix and why; a third round of
   review needs the user.
5. **Deliver and finish** with the `finish` skill: its step 2 says how the reviewed change is delivered, and the
   task stays open while a pull request, a merge or its release waits. Where the project ships by pull request,
   delivery starts with your word to the builder to push the branch and open one.

**Ask the user** before a merge or a deploy, unless the project note grants it; and when the reviewer and the
builder disagree and the evidence does not settle it.

**Done when** the project's definition of done is met and verified, with any release the merge sets off verified
(`finish` step 2), or the user has taken the work over. Without one: the user has the change where the project keeps
a finished one (the pull request merged where it uses them, otherwise the commit or the files in its folder) or has
taken the work over. Outcome `delivered`.

While a pull request or a merge-triggered release (`finish` step 2) waits, the task stays open. A merge that is the
user's is a question in the record; a wait on others or a release is `waiting_on` with the next look (`not_before`).
Look at its state (merged, changes requested, checks or release failed) when you orient and at wrap-up. A builder
you launched may be closed once the pull request is open and its checks have passed, or, where delivery is a commit
the user merges, once you have checked that commit; resume it from its session id when changes are requested.
