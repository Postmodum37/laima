# Build

**Use when** the user wants a change made and the way to make it is clear enough to brief. When the design needs
agreeing first, use Planned build.

**Steps**
1. **Builder** (`roles/builder.md`): launch in the place the project gives for a change (`launch` step 2), on a
   harness with an independent in-harness review route unless you also plan the independent reviewer step below.
   Its brief says how far delivery goes until you send word. The builder makes the change, verifies it, has it
   reviewed inside its own harness when available, and reports with evidence. Laima makes the change herself, with no
   builder, when it is one command or API call the user approved in that form (a merge, closing an issue, one setting),
   followed by a read-back that shows it took effect: a session would cost more than the change. The record's
   Timeline says she made it and why, and the project's documentation rules still apply to it.

   When the work splits into parallel child sessions or repeated waves worth supervising, step 1
   is a **Lead** (`roles/lead.md`) instead: the brief authorizes named children with their launch
   bounds quoted from the setup rows, the lead briefs and supervises them, integrates their work
   and reports each wave. Steps 2 to 5 then apply with the lead in the builder's place: check its
   integrated report, return gaps and review findings to the lead (which briefs its children), and
   deliver on your word to the lead.
2. **Laima** checks the report against facts: the change is where the report says (the commit on its branch, or
   the files in the folder), the verification named in "Done when" was run and passed, and the builder's independent
   in-harness review ran, with each finding fixed or answered — or, where the builder's harness lacks one, Laima
   runs step 3's independent reviewer before advancing past verification (never credit self-review as that check).
   Run or read it yourself when it is cheap. Claim only what ran: report
   the runner's exit status and its own counts apart, since a target can exit green with no example run (or only
   skipped ones), and credit only the build or fixture steps its output shows; without counts the claim stops at
   the target's status. If the change touches tests, fixtures, or what selects tests, inspect that delta before
   crediting a pass; send back any out-of-scope weakening, removal, skip, or deselection even when the runner is
   green. A gap in what the user asked for or the done condition requires goes back to the builder; any
   other gap goes to the user named, with the test that would close it offered as new work.
   Write into the record where the change is and what the builder made for it (a branch, a worktree: the
   record's `branch` and `worktree` fields).
3. **Reviewer** (`roles/reviewer.md`), when the builder's harness lacks an independent in-harness review route
   (required before delivery — no project note waives it), or when the change touches a risky area
   (authentication, payments, stored data, concurrency), follows an approved plan, or the project note or the user
   asks for one (for those optional triggers, a project note may say the builder's own independent bug-focused pass
   suffices instead): a new session, pinned to the commit or to the files as they stand, while the builder waits.
   Carry `roles/reviewer.md`'s necessity and seam check in its brief alongside correctness and tests, so unnecessary
   shared abstractions or misplaced seams are challenged before delivery. Any other change goes
   to step 5 on the builder's own review: a session for each step costs a handoff and a wait, which pays only
   where a miss is expensive. Write in the record's Decisions which of these applies, or that none does, so the
   choice is made on the change rather than out of habit.
4. **Builder** fixes what the reviewer found and reports the new state. Brief the fix with the findings to fix and
   nothing more: anything else the builder finds goes in its report for you to decide, because each unasked fix
   is new code for the next round to review. Read the fix yourself (under git, `git diff <reviewed>..<new>`;
   otherwise the files the builder lists as changed). When a blocking fix changed logic, repeat steps 2 to 4
   and write in the record which fix and why; a non-blocking fix ends the review once read. A third round of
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
Look at its state (merged, changes requested, checks or release failed) when you orient and at wrap-up.
Closing that builder follows `finish` step 4; resuming it follows `launch` § Resume a closed session.
