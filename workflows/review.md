# Review

**Use when** the user wants existing work judged: someone's pull request, their own change before it goes out,
a plan or a design document. A review that is a step of a Build task belongs to that task.

**Steps**
1. **Reviewer** (`roles/reviewer.md`): launch pinned to what is reviewed. When the project or the user has a
   review skill, the brief names it. For a pull request, the brief quotes the role's posting authority and its
   two pull-request handoffs (findings ready, then posting settled), telling the reviewer to send its findings
   to Laima and wait for her acknowledgement — or for the user to speak in its tab — before prompting the user
   to select drafts.

   **On two providers,** when the user asks for two providers, Laima launches two reviewers on
   one review checkout (`launch` step 2), a **lead** and then a **second reviewer** on the other provider. Both briefs
   name that checkout and the same head and base commits (`roles/reviewer.md` § In the brief says what each brief
   adds). Laima starts both herself and writes the second brief from the same facts, because a reviewer briefed by
   another returns its frame, and a session she started is one the user can watch and answer. The second reviewer
   reports to the lead, and the lead to Laima. Posting authority and the two handoffs go in the lead's brief only,
   and "the reviewer" in step 2 is the lead. Before delivering the first handoff to the user or acknowledging the
   lead, she checks that the lead's report lists this round's second report and that its file is on disk with status
   `done` for the pinned head — or that the verdict is marked one-sided — and then releases the second reviewer
   (`finish` step 4).

   When a provider is running short, or the second reviewer cannot finish, the review runs **one-sided**. Laima
   tells the lead, the verdict says which side is missing and why, and she offers the user that side later. For a
   lead that reports the second report missing, Laima checks the second reviewer's session (`launch` step 7).
2. **On a pull request,** Laima tells the user, when it starts, that the reviewer's session is where they talk
   over and approve its drafts, and keeps the task open. On the first handoff — after step 1's two-provider check
   when applicable — she checks each serious finding against the work itself (passing on any she cannot confirm as
   unconfirmed), then delivers the verdict, findings, recommendation and report link to the user in her own
   conversation first before acknowledging the reviewer; receipt of a worker message is not delivery to the user.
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

**Ask the user:** nothing beyond what the reviewer asks in its own session. Posting is the reviewer's, on the
user's yes there, or the user's own.

**Done when** the user has the findings and, on a pull request, the reviewer has reported the posting outcome
for the head it reviewed, shown on the pull request. Outcome `answered`. A re-review after new commits is a new
step in the same task while it is open, and a new task after it closed. On two providers, the lead reviews the delta.
Laima launches a second reviewer for the delta when it changes logic or the user asks, records which, and numbers
the round's briefs and reports (`launch` step 3), so the lead waits for this round's report.
