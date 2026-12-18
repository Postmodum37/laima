# Trigger cases: finish

Should start the skill:

- A reviewer reports "ready" and the pull request is open.
- "That one's merged, close it out."
- "Drop the caching task, we won't do it."
- Wrap-up finds a task whose pull request merged days ago.
- "I've finished reading the investigation worker's tab. Close that worker and keep the follow-up open." → step 4 only.

Near misses, with what handles each:

- A worker reports done and an action is left before delivery (its separate reviewer
  session) → that step, through `launch`.
- "Close that tab." about a user's unrelated tab → multiplexer adapter § Close a session.
- "Are we done for today?" → `wrap-up`.

## Prior verified runs

- 2026-11-27, Claude Code 2.1.332 lead and Codex 0.172.0 worker on Herdr: local merge and cue, hold and release,
  orderly terminal exit, report retained while referenced and retired on reference release.
- 2026-11-26, Codex 0.172.0 on Herdr (`herdr-app` 0.1.18, `hc` 0.1.22) and Claude Code 2.1.330 earlier.

## Not yet run

- Step 3 copying a staged brief and report into the task folder, and step 5 removing only the staging folder
  while the task folder stays for archiving, on a live task.
- Step 3 taking a second handoff's extended staged report and settling an unfinished write an ended session left,
  and step 5's `check-vault --tasks-dir` guard before removing a staging folder, on a live task.
- A reviewed branch under an explicit local-only limit in a project that ships by PR. Report the local commit,
  ask whether to push and open the PR, and leave both actions pending until approval.
- Remote-free cleanup of a standalone reviewer copy.
- Review findings copied in step 3.
- Target branch's checks read before a merge, as now worded.
- Delivery by a push without a pull request.
- A worktree the project keeps.
- Step 6 with linked open obligations (including keeping `needs_user` empty on deferred or parked follow-ups).
- The project note's duties at delivery.
- A tagged session the record does not name.
- A working session of a dropped task closed by step 4.
- A task whose only open item is a message drafted for the user, delivered by step 2.
- A reviewer kept open for posting, closed by step 4 only after its outcome.
- A held descendant.
- Live plan-author and change-author holds through approval and repairs, including a Lead and a later repair after
  release.
- Receipt of a durable replacement path by an active referring worker.
- Step 5 cross-task brief reference search catching paths into the staging folder being removed (not only the
  workspace).
- An incomplete delivery given an owner before release (a merge queued or made after step 2's target-branch check and
  read back, an outside gate recorded with its owner), on a real task.
- Hold-release worker disposition logging in today's log.
- An absent worker with a failed listing or an unsettled dispatch.
- Step 7 writing the record's outcome as a colon label before the session and evidence.
- Brief delivery with a long verification record and an unrelated pending decision.
- A merge that sets off a release (seed `postmerge-deploy` in `docs/testing.md`): steps 3 to 5 run at the merge (or
  pause on a step 4 delivery hold if an owned worker is still present, finishing on readback without polling) and the
  task waits open without early polling across restart; on arrival a running, failed or green run is handled per
  `reference.md` § Post-merge release wait, keeping the record open through the final carrying the verified green
  release and closing on step 6 readback.
- The same merge when the user asks to hear the moment the release ends: one watcher (`guides/delegation.md`), found
  again on a repeated request, its report verified as news under `reference.md` § Post-merge release wait item 3.
- A hold that watches a window past wrap-up, rechecked at the next orientation: the final observation or the
  uncovered interval recorded before the window is called covered or the worker released.
- Standing user grant covering a merge and release versus an excluded effect.
- Replacement head after cold review: authorized fresh review and checks, permitted diff credit, review round
  limit and another push before merge. Contrast a Review task requiring the user's word for a new review.
- Live interruption after a commentary-only result: confirm the sent final on return before release, and open the
  linked report after task cleanup and record rotation.
- Delivery substance gate in steps 4 and 6: a two-line status/headline aside (even with a report link or `delivered`
  label) or a grouped final omitting one applicable element (e.g. recommendation) holds release and closure until
  missing elements are sent and rechecked; a concise grouped synthesis passes without essays or invented questions;
  a late revision adding a caveat, changing a recommendation or withdrawing a moot pilot choice fails until its
  correction or withdrawal is sent (superseded claims do not count; moot cues cleared), then passes across related
  sent finals on recheck or duplicate wake without resending unchanged synthesis or repeating the delivered result or
  location in step 8; direct step 6 resume after green deploy holds open until the live outcome is sent and read back;
  internal handoffs release without waiting on a user reply.
