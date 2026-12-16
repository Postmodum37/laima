# Review

**Use when** the user wants existing work judged: someone's pull request, their own change before it goes out,
a plan or a design document. A review that is a step of a Build task belongs to that task.

**Steps**
1. **Reviewer** (`roles/reviewer.md`): launch pinned to what is reviewed. Only for a pull request, give the
   sole or primary reviewer the role's posting authority, two handoffs and when to prompt.

   **On two providers,** when requested, Laima launches the **primary reviewer** and then a **second reviewer**
   on the other provider. She briefs both from the same facts on one checkout and pin (`launch` step 2), so
   neither frames the other's review. The second reports to the primary, who reports to Laima and is the
   reviewer in step 2. Before delivering the verdict or acknowledging the primary, Laima verifies that the
   combined report lists this round's second report and that its file shows `done` at the pin, or that the
   verdict says one-sided. After delivering the verdict, release the second reviewer via `finish` step 4.

   If the second report is missing, Laima checks that session (`launch` step 7). When a provider runs short
   or the second reviewer cannot finish, she tells the primary to report **one-sided** and offers the user
   the missing side later.
2. **On a pull request,** Laima tells the user, when it starts, that the reviewer's session is where they talk
   over and approve its drafts, and keeps the task open. On the first handoff — after step 1's two-provider check
   when applicable — she checks each serious finding against the work itself (passing on any she cannot confirm as
   unconfirmed), then delivers the verdict, findings, recommendation and report link to the user in her own
   conversation before acknowledging the reviewer; receipt of a worker message is not delivery to the user.
   Before she presents the draft choice, or names it again later, she settles it by the posting rule in
   `roles/reviewer.md` § Hands back, with the record's decisions, and sends the reviewer that disposition.
   **Settled:** she tells the user the choice is settled and why, with the findings, and tells the reviewer, on any
   harness, not to prompt and to send its second handoff. **Open:** where the head has moved, she puts posting the
   drafts at the reviewed head and a review of the new head to the user as two choices (a re-review is a new step,
   below). Where her harness delivers to the user only when her turn ends, she ends her turn with the findings and
   tells the user to reply here or go straight to the reviewer's tab, then messages the reviewer if they reply here.
   A request to post that reaches her goes to the reviewer. On the second handoff she checks the outcome on the pull
   request: the review's links on the reviewed head, or the user's decision to post none.
3. **On other work,** Laima checks each serious finding against the work itself before passing it on; a finding
   she cannot confirm is passed on as unconfirmed. She delivers the findings to the user, most serious first.
   Comments for other people are drafts the user posts.

On any disputed replay in step 2 or step 3, apply the disputed-replay rule in `roles/reviewer.md` § In the
brief: when relevant inputs differ or equivalence is `unknown`, treat the replay as inconclusive and keep the
original finding's evidence, confirmation, severity and blocking disposition intact (note Laima's own replay
limit separately instead of downgrading a confirmed finding to unconfirmed); clear or refute it only on a
matched replay.

**Ask the user:** nothing beyond what the reviewer asks in its own session. Posting is the reviewer's, on the
user's yes there, or the user's own.

**Done when** the user has the findings and, on a pull request, the reviewer has reported the posting outcome
for the head it reviewed, shown on the pull request. Outcome `answered`. A re-review after new commits is a new
step in the same task while it is open, and a new task after it closed. On two providers, the primary reviews the delta.
Laima launches a second reviewer for the delta when it changes logic or the user asks, records which, and numbers
the round's briefs and reports (`launch` step 3), so the primary waits only for a report due this round.
