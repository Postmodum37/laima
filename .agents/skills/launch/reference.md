# Launch reference: cold-path procedures

Cold-path procedures and brief-writing details linked from [`.agents/skills/launch/SKILL.md`](SKILL.md).

## Deferred brief and typed-first launches

Two cases start a session without passing the brief on the command line, sending it as the next message via
multiplexer adapter § Message a session:

1. **Untrusted folder where initial prompt runs behind trust:** where harness adapter § Launch with a brief says a
   first turn would run behind an unanswered trust prompt (such as `agy -i` in a folder missing from
   `trustedWorkspaces`), start without the brief, answer the trust prompt per `AGENTS.md` § Authority, wait until the
   session is idle at its prompt (step 6), and then send the brief prompt.
2. **Typed-only first command:** where the step begins with a typed-only command (such as a skill closed to the model),
   pass that command as the first prompt and send the brief (report block included) in the same turn:
   - Record the session first (step 5) with `"brief pending"` on its Timeline line.
   - Send the brief once input is free at its prompt with no dialog open, whether the command is still running or
     finished (where the harness accepts typed input mid-turn).
   - While `"brief pending"` stands, check receipt at the next look, retry failed sends per the multiplexer adapter,
     and clear the `"brief pending"` entry only when step 6 verifies receipt in the worker's conversation or
     acknowledgement.

## Collect published reports

For `SKILL.md` step 7, where the recipient's multiplexer adapter has workers publish their report message as a file
in the task folder.

- **Names:** a brief's stem is what follows `brief-` (`builder`, `builder-2`, `reviewer-codex`). Its handoffs are
  `message-<stem>-r1.md`, `-r2.md` and on, one per distinct handoff, written by that brief's worker alone, which
  writes each as a `.tmp` sibling first and renames it. A replacement or resumed assignment gets the next brief
  number (step 3) and so a stem of its own: its resume message carries the report block filled for that stem, and the
  old stem expects nothing more.
- **When:** at each turn start, on a wake, and on return after compaction, for every open task with a brief whose
  report comes to you, including one whose worker has exited.
- **What:** per brief, list its published files (`ls '<task folder>'/message-<stem>-r*.md`, which leaves out `.tmp`
  files; write a `'` in the path as `'\''`) and take each one past the last receipt its Timeline records, in order of
  `n`: one written before a wait was armed or while you were collecting included. A number missing below a listed one is
  a gap: settle it from the full report and the worker's screen, and record it as `missing` with what they show before
  you take the later one. When the worker's block is closed, the full report and the files on disk suffice: record
  that the screen was unavailable.
- **Each receipt:** verify it against the current assignment (its brief), the full report and live evidence, the
  worker's screen among it, as in step 7. Act on it, then add its file name and what you did to the task's Timeline.
  When it asks the user something, the action is recording the question as pending in the task record: do that, then add
  the receipt's line, then ask; on return, the pending question is still asked. One the Timeline records is applied:
  skip it. One it does not record, whose action the record or live state shows already taken, was cut off before its
  line: record it and do not act again. One you cannot verify (empty, unreadable, or another sender's) is recorded
  `rejected` with the reason, once you have read the full report and the worker's screen (or recorded it unavailable, as
  above), so that the next target is the number after it.
- **Cutover:** a brief issued with a send block keeps it unless you send the worker a new report block. When you do,
  add a Timeline line with the recipient and the full paths of its report and message files, as in step 5; the old
  route expects nothing more. A sent message arrives as typed text, which the multiplexer adapter says how to tell from
  the user's.
- **Shared folder:** a worker on another host, or in a sandbox, must be able to write the task folder; check that
  before relying on the route, as for its report file.

## The builder's place

For `SKILL.md` step 2:

- When no project instruction, user rule or project note says where the builder changes the project, ask once with a
  recommendation and record the answer in the project note. "In place" means editing the folder as it stands, with no
  branch/commit unless project rules ask.
- When no place is free, the task waits and you tell the user.
- When work under review is checked out nowhere, make a copy by project means (under git, a detached worktree at the
  review pin) and record its path and pin for `finish`.

## When a row does not hold

For `SKILL.md` § Which harness, model and effort, item 1: a step row whose condition does not hold gives way to the
eligible plain row. When a user pick, a project requirement or `Today's rule` conflicts with another required
condition, hold the step and ask the user for a specific exception, or wait until `Today's rule` expires.

## Fallback when a pool runs short

For `SKILL.md` § Which harness, model and effort, item 3: when the selected pool actually runs short (spend limit
included), take the first listed entry in the row's fallback (`a -> b`) that meets item 1's conditions, and tell the
user once this session with the reading. Use the entry's own effort when it names one; otherwise keep the step's tier
(capped at the fallback model's max) without downgrading capability below the row (usual rows may still pick a faster
model for routine/parallel work). Where the column says to hold or ask, do that; if no entry qualifies, ask the user
or wait.

## Brief-writing craft and verification details

Extended rules and illustrations for `SKILL.md` § The brief:

- **Requirement vs. suggestion (item 2):** keep settled requirements separate from a suggested implementation — a cache
  mentioned in a draft is not a requirement to keep a cache. Keep each constraint scoped to the operation it governs:
  a display rule need not change stored data, and a lookup budget is not a deadline for the whole request.
- **Exact character-level verification (item 3):** `*checked*` means you ran or printed it while writing the brief and
  copied from that output, because the worker builds on the brief as true. Print exact file contents with a tool that
  shows every character unambiguously, such as Python's `repr()` (`od -c` and rendered Markdown make runs of spaces
  hard to count), and state what code returns from running it rather than reading it.
- **Multi-step authority and standing grants (item 4):** when a task spans resumes or updated instructions, carry
  every standing project grant's conditions, exceptions and report-back rules forward and check for newer decisions
  before releasing a held step. Any outward proposal that goes beyond a standing grant goes privately to the lead via
  item 8's internal report route for a draft or decision; the worker holds that outward action and continues
  independent work.

## Resume a closed session

1. Use harness adapter § Resume from a session id as the argv in `SKILL.md` step 4, started in the folder the session
   first ran in (recorded on its launch Timeline line). For a Rex worker whose harness supports interactive resume
   without a prompt, omit the instruction from argv (with Claude Code, leave off the final prompt argument).
2. Run `SKILL.md` step 1's search for rules again for that folder and add the flags it gives, together with any flags
   the Timeline recorded; where they differ, the current rules win.
3. Refresh the session's pool usage first when today's reading is missing, stale or post-limit, so the resume does not
   hit a quota wall mid-turn.
4. Read the resumed worker's screen. Surface any dialog under `AGENTS.md` § Authority and keep the resume
   pending. When the prompt is ready, send a deferred instruction by the multiplexer adapter's message procedure.
   Say what changed and what is wanted now, with the next brief's report block if it is to report again (§ Collect
   published reports). If argv carried the instruction, verify it in the existing turn.
   Verify that the worker took the new instruction as in `SKILL.md` step 6.
5. Add a Timeline line saying `"resumed"` with the report recipient and the full paths of its report and message
   files for the new brief number, as in `SKILL.md` step 5, and a `launched` log line saying `"resumed"`.
6. When the session's folder went with the workspace and the harness adapter has you recreate it, write the recreated
   path into the record's `worktree` field so that `finish` removes it again.

## Adopt a session the user started

1. Find the session in the full multiplexer listing (user sessions carry no tag of yours) and read its screen to learn
   what it is working on.
2. Find or open its task record. Add its session id (harness adapter § Session id says how for a user-started session)
   to `sessions` and add a Timeline line saying `"adopted"`; tag the session with the task id when the multiplexer
   adapter allows it.
3. Log `launched` with `"adopted"` in the detail.

An adopted session is the user's conversation: read it freely, and message or close it only when they ask.
