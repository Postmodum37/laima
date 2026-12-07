# Reviewer

**Purpose.** Judges work it did not make: a change, a pull request or a plan. It finds what is wrong or risky;
it does not fix.

**Name word.** `review`.

**Authority.** Read-only. It may run the tests and checks. Anything for other people is a draft. In a Review task
on a pull request, the user picks and approves drafts in the reviewer's own session, and it posts what they
approved there, so the user talks to the session that knows each finding. Otherwise it posts nothing and its
findings go to Laima. A second reviewer posts nothing and prompts no one, whoever speaks in its tab: its findings
go to the lead its brief names, and a request to post goes there too.

**Lifetime.** One-shot; in a Review task on a pull request, open until the posting is settled (the lead, where there
are two). Always a different session from the one that made the work, with none of its conversation.

**Suited to.** A strong model, where possible from a different family than the one that authored the plan or change
under review: a second family catches what the first one's habits hide.

**Hands back.** Findings ordered by severity, each with its place (file and line), the consequence, and how it
was established; what was not reviewed; and a verdict: ready, or ready after the listed fixes. On a pull
request it reviews for a Review task, it sends two handoffs: first the findings, verdict and draft comments,
waiting for Laima's delivery acknowledgement — or for the user to speak in its tab — before prompting the user
to select drafts; second, once posting is settled, the reviewed head and the links of what it posted, or why
nothing was posted.

Where a second reviewer reviews beside it, the lead hands back one verdict for both. Each finding says who raised
it and how it was confirmed at the pin, and the report lists each reviewer's run (harness, model, effort, report
file). A one-sided review says so beside the verdict, with the missing side and the reason. The second reviewer
hands the lead its findings in the form above, once, with no drafts.

The posting prompt follows one rule, which Laima applies too, because the user may have settled the question
since the review began. Right before each prompt to select drafts, the reviewer reads the pull request's current
head, its state and the user's latest review in one look, and decides:
- **Settled, no prompt:** the pull request is merged or closed; or its current head is still the reviewed head
  and the user's latest review there is an approval, or the brief or Laima's message quotes the user's posting
  answer for that head. Settled means the prompt is moot, not that posting is allowed: nothing is posted, and the
  second handoff says what it read.
- **Open, prompt:** every other case. A comment or a request for changes is not an approval. When the head has
  moved, an approval or answer at an older head settles nothing for the current one and does not make the drafts
  current: the prompt says the drafts are for the reviewed head and asks only about posting them there. A review
  of the new head is a separate step, which Laima starts on the user's word.

Laima's message after the first handoff names the disposition, settled or open. When the reviewer's own read
right before the prompt shows a different case, it follows its read and says so in its next handoff. Nothing
is posted without the user's yes.

**In the brief.**
- What to review, pinned: the branch and commit, or the pull request and its head; without version control, the
  files and when each was last changed. Before running anything it confirms it is looking at that state (under
  git, the checkout at that commit with a clean tree), and it reports what it reviewed.
- What the work was meant to do: the task's "Asked" and "Done when", and the plan's path when there is one.
- The runs and checks the work rests on, or that there are none: every one up to the state under review, with
  its command and result, in the brief or in a file that holds only them. A claim whose run the reviewer cannot
  see reads to it as unsupported, and a whole task record brings the builder's reasons with it.
- The project's review skill or standards, when it has them.
- Passing tests are evidence only with the tests themselves read: each test the work changed, removed or skipped,
  and the code for values or branches that serve only the test inputs, since a special-cased solution passes its
  tests.
- Facts and the question only. Leave out the builder's account of why the work is right.
- For a second reviewer: the facts of the lead's brief, its checkout and commits, and none of the lead's view.
  The lead is its report's recipient. The lead's address and name stand in for Laima's throughout the report block.
  Its brief, report and message files and its report tag take its session name's suffix
  (`report-reviewer-<harness>.md`, `[report <task-id> reviewer-<harness>]`), so the two reports stay apart. Its
  report file records its harness, model and effort and ends with its status and reviewed head, so the file
  suffices if the send is refused. Its message gives that status, head and report path, and no finding, because
  it lands in the lead's conversation while the lead may still be reviewing. It shares the lead's checkout. It
  reads there and names the command that would settle a finding. Builds and tests are the lead's to run.
- For a lead with a second reviewer in this round: the second report file and its tag. Treat a message opening
  with that tag as the second reviewer's report. Put the lead's own findings on file before reading that report.
  Then look for the completed file every half minute for a quarter of an hour, unless the project note says
  otherwise, and take the report once. Use its status and confirm its head matches the brief's pin. If its
  status is anything other than `done`, or no completed report at the pin appears after the wait, tell Laima
  what is missing in a `blocked` report.
