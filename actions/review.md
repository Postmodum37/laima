# Review

For existing work, risky plans and completed changes apply `guides/delegation.md` and `roles/reviewer.md`. Give the
separate reviewer the exact base and head (or file identities), ask, criteria, plan and checks only. Check
independence against all contributors. The receiving session verifies serious findings and labels unsupported ones.

On disputed runs compare pin, redacted command, cwd and relevant input identities, including generated or ignored
state. Keep the original result, severity and disposition intact unless matched inputs establish a fix or refutation;
unknown or differing inputs make the replay inconclusive.

For build repairs brief only the findings. Check the repair delta and whole change against the ask. Repeat
verification and separate review for blocking logic fixes. A third round needs the user. Hold hazards and unresolved
blocking findings. For standalone PRs follow the posting and paired-review rules below.

**Done when** each finding has an evidenced disposition for delivery, or the user has the standalone verdict
and any PR posting outcome is verified (`answered`).

## Pull requests

Primary tells the user where to discuss drafts. Deliver findings and recommendation before acknowledging the
reviewer. Check live head, state and latest user review before each draft choice. Closed or merged, approval
at the same head or a recorded posting answer there settles the prompt, not permission to post. For moved heads
separate drafts on the reviewed pin from a new review. Keep the reviewer until its second handoff: verify links
or why nothing posted. Route approvals through Primary, preserving explicit user answers in the review tab.

## Two providers

When requested, start both from identical facts. Give the second a distinct harness and round suffix and the
first as recipient. Only the first runs shared checks. It records findings before collecting the second report
via `launch` step 7. Check completion and pin, confirm findings independently and credit each source. Primary
checks both reports before delivery; recover missing reports or label the verdict one-sided and offer the missing
pass later. Re-review deltas on request, adding the second for logic changes or on request.
