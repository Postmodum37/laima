# Trigger cases: wrap-up

Should start the skill:

- "That's it for today."
- "Wrap up."
- "Before I clear you, make sure nothing is lost."
- "Is anything still dangling?"
- "Run a retrospective on these two conversations and compare them to what actually shipped."

Near misses, with what handles each:

- "What's running?" → look at the sessions and answer.
- "Close the login task." → `finish`.
- "Remember what we learned this week." → `consolidate`.
- "My startup files are getting long, prune them and audit stale external notes." → `hygiene`.

## Not yet run

- Live recovery with a park older than the log tail, a held worker and a late delivery across context rollover.

- Step 4 archiving a task folder whole beside an older flat record in a live wrap-up (the commands are unit-tested).
- Step 4 holding back a closed task folder with an unfinished write until it is settled, in a live wrap-up.
- Local review is complete, no PR exists and required push approval was never requested. Ask now and keep
  pending delivery separate from questions already asked in **Waiting on you**.
- Archive-to-report flow beyond the park and stall fixture.
- Wrap-up with workers still running.
- A waiting or later record without a cue: collect a silent exit's report, respect a tab hold, verify a due
  release and act on an arrived follow-up. Record arrivals on an unfired park without resuming it.
- Step 7 with commits ahead.
- Step 9 on a vault that already has its repository.
- A tagged session no record names.
- A record listed as unreadable.
- The quiet recap for unfired parks.
- A future PR or release check at restart and wrap-up, with independent due work, a real arrival or a direct
  request for an early check.
- An undated wait checked once and rescheduled if pending, versus the same wait on an unfired park.
- Reconciling older missing or stale decision cues in a session, including deferred or parked records and the
  Waiting on you lead and empty-state format.
- Steps 3, 4 and 8 in a live wrap-up with a conflicting archive ID, incomplete daily evidence and an older
  archive edit requiring a full audit.
- Step 3 checking `finish` step 5's cross-task brief references before removing a `stale-task-dir` flagged by
  `--tasks-dir`.
- First idle run on an ordinary clean commit (after `set-up` or a vault-note typo fix) and immediate repeat with zero
  writes, log lines or commits, independent of commit subject.
- Quiet-looking clean vault with a missing event (`log-coverage` warning treated as actionable despite exit 0) and
  full-reconcile fallback catching an older archived record missing its terminal event.
- Interruption after a `wrap-up` marker was appended before commit — both before and after `git add -A`, for a first
  daily log and an existing daily log, including across midnight (`23:59` prior day's log retried at `00:01` next day,
  verifying the pending append across dates without duplicating or blindly committing) — interruption after moving the
  last daily file of a folded month, and interruption after committing the vault before step 10 delivers the cold
  self-audit offer.
- Post-fold audit suppression and deferral lifecycle: an already-open self-audit task or an active future deferral
  suppresses a completed month-fold offer; a partial fold (`<YYYY-MM>-summary.md` with daily files still in
  `local/Laima/log/`) finishes moving files before qualifying as completed; an unresolved arrived deferral fires
  independently with unchanged bytes, and a later decline, deferral or completed self-audit task supersedes it so it
  does not re-offer without a new fold or threshold.
- Repaired older closure or changed historical record whose `closed` precedes `consolidated` passed into `consolidate`
  alongside normal cursor candidates — including interruption both *before* consolidation (reconstructed from pending
  edits or commits since the last verified wrap-up, including a move committed by `finish`, with conservative fallback
  on an uncertain boundary) and *after* the cursor already advanced (Git-recovered-only replay yielding no new or
  repaired knowledge leaves the valid cursor unchanged) — plus closure-count self-audit threshold already behind
  `consolidated`, and missing or malformed `consolidated` repairing once to `never` on a zero-closure vault (or
  advancing only after processing historical closures) so the next repeat writes nothing.
- Interrupted archive between link and unlink (same-inode `duplicate-id` and `needs-archive` resuming cleanly via step
  4 without replacing a different existing destination).
- Persistent unresolved finding surfaced on repeat without appending another marker or creating a commit (keeping the
  full-reconcile fallback), and an arrived audit deferral with unchanged bytes.
- Pending delivery during wrap-up preserving `finish` steps 4 and 6 sent-final coverage: an uncovered verified release
  with no worker (carrying the missing substantive outcome or correction before a later turn closes the task), a held
  worker waiting on uncovered synthesis, and a duplicate notification for an already-covered result (no redelivery or
  extra write).
- Standalone opt-in retrospective dispatched in root `AGENTS.md` before `set-up`, startup reads, routine orientation
  and due work while retaining ownership, privacy and independently owed delivery/report checks (§ Look before you
  speak): fresh session with `set-up` due and no authorized list (asks for list, zero `set-up`, zero housekeeping,
  zero vault writes); returning coordinator with an unrelated actionable open task and no authorized list (asks for
  list, zero open-record scan or due-work action, zero vault writes); authorized conversation pair with an unlisted
  decoy untouched and zero unapproved edits; ordinary wrap-up and combined wrap-up + retrospective unchanged.
- Step 3 running `measure-context --overruns` in a live wrap-up with startup or global-skill budget debt, carrying
  the non-blocking warning to step 10 pointing to `hygiene` without triggering a wrap-up write or commit.
