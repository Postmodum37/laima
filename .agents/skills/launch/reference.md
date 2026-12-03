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
   first ran in (recorded on its launch Timeline line).
2. Run `SKILL.md` step 1's search for rules again for that folder and add the flags it gives, together with any flags
   the Timeline recorded; where they differ, the current rules win.
3. Refresh the session's pool usage first when today's reading is missing, stale or post-limit, so the resume does not
   hit a quota wall mid-turn.
4. Give a first message saying what changed and what is wanted now.
5. Add a Timeline line and a `launched` log line saying `"resumed"`.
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
