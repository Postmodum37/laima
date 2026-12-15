# Build

**Use when** the user wants a change made and the way to make it is clear enough to brief. When the design needs
agreeing first, use Planned build.

**Steps**
1. **Builder** (`roles/builder.md`): launch in the place the project gives for a change (`launch` step 2), on a
   harness with an independent in-harness review route unless you also plan the independent reviewer step below.
   Give the delivery limit and step 3's decision in the initial brief. For in-harness or child review, include
   the applicable instructions from `roles/reviewer.md` § In the brief now: the review precedes the report.
   The builder makes the change, verifies it, has it reviewed inside its own harness when available, and reports
   with evidence. Laima makes the change herself, with no builder, when it is one command or API call the user
   approved in that form (a merge, closing an issue, one setting), followed by a read-back that shows it took
   effect: a session would cost more than the change. The record's
   Timeline says she made it and why, and the project's documentation rules still apply to it.

   For harder, multi-step, parallel-slice or multi-wave work a **Lead** (`roles/lead.md`) may fill the builder
   role throughout. Its qualifying step 3 reviewer child can replace the in-harness pass. Apply steps 2 to 5
   to the integrated result, checking child release proof and returning gaps and findings to the Lead.

   When a build rests on a named shaky assumption, run a targeted check or a fresh approach check before
   implementation, so the assumption fails before the build does. Neither replaces the final code review, which
   still happens after the change.
2. **Laima** checks the report against facts: the change is where the report says (the commit on its branch, or
   the files in the folder), the verification named in "Done when" ran and passed, and review was independent
   of the actual authors at the reported pin, with each finding fixed or answered. If the harness lacks an
   independent route, complete step 3 before advancing past verification. Self-review does not count.
   Run or read it yourself when it is cheap. Claim only what ran: report
   the runner's exit status and its own counts apart, since a target can exit green with no example run (or only
   skipped ones), and credit only the build or fixture steps its output shows; without counts the claim stops at
   the target's status. Before crediting a pass, check the change yourself. Under Git verify HEAD matches the
   reported head and run `git diff --name-status --no-renames <base> <head>` with pinned fork and head SHAs:
   a clean checkout can hide committed edits. Read the relevant hunks in `git diff --no-renames <base> <head>`.
   Run `git status --short -uall`; if dirty, inspect `git diff --cached`,
   `git diff` and untracked files separately. Distinguish pre-existing changes; a dirty run cannot prove a clean pin.
   With or without Git, reconcile both builder lists and read the actual changes to tests (including inline tests),
   test helpers, fixtures and what selects tests. Record the lists and verdict. Hold for missing evidence; send
   back unauthorized changes, including weakening, removal, skip or deselection even when green.
   A gap in what the user asked for or the done condition requires goes back to the builder; any
   other gap goes to the user named, with the test that would close it offered as new work.
   Write into the record where the change is and what the builder made for it (a branch, a worktree: the
   record's `branch` and `worktree` fields).
3. **Reviewer** (`roles/reviewer.md`), when the builder's harness lacks an independent in-harness review route
   (required before delivery — no project note waives it), or when the change touches a risky area
   (authentication, payments, stored data, concurrency), follows an approved plan, or the project note or the user
   asks for one (for those optional triggers, a project note may say the builder's own independent bug-focused pass
   suffices instead): a fresh session while the builder waits. Otherwise go to step 5 on the independent
   in-harness pass: a separate session costs another handoff and wait.

   Use one decision for the brief and the record's Decisions: why this route, who authored the work, who reviews
   independently, the pin, required checks and grant limits. Fill in actual authors and pin as known;
   recheck against the finished change before review and delivery. Laima launches any required
   reviewer session not already covered by the Lead.
4. **Builder** fixes what the reviewer found and reports the new state. Brief the fix with the findings to fix and
   nothing more: anything else the builder finds goes in its report for you to decide, because each unasked fix
   is new code for the next round to review. Read the fix yourself (under git, `git diff <reviewed>..<new>`;
   otherwise the files the builder lists as changed). Before ending review, even after a non-blocking fix,
   check the whole change (`git diff <base>..<head>`) against `Asked` for drift outside the latest fix.
   Safety hazards introduced by the change block delivery. When a blocking fix changed logic, repeat steps 2 to 4
   and write in the record which fix and why. A third round of review needs the user.
5. **Deliver and finish** with the `finish` skill: its step 2 says how the reviewed change is delivered, and the
   task stays open while a pull request, a merge or its release waits. Where the project ships by pull request,
   delivery starts with your word to the builder to push the branch and open one unless already authorized.

**Ask the user** for delivery decisions left by `AGENTS.md` § Authority, and when evidence does not settle
a disagreement between reviewer and builder.

**Done when** the project's definition of done is met and verified, with any release the merge sets off verified
(`finish` step 2), or the user has taken the work over. Without one: the user has the change where the project keeps
a finished one (the pull request merged where it uses them, otherwise the commit or the files in its folder) or has
taken the work over. When the goal is access for a user or recipient, verification includes the intended audience
reaching the change and a safe check of the original scenario, so a deployed but unreachable or disabled change is
not marked verified. Outcome `delivered`.

A merge that is the user's is a question in the record; a wait on others or a release is `waiting_on` with the
next look (`not_before`). For state checks at orientation and wrap-up follow root § At the start of a session.
