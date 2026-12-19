---
name: wrap-up
description: Use when the user ends the day, asks for a wrap-up or a check that nothing is dropped, before a long Laima session is cleared, or when they explicitly ask for an end-of-day retrospective.
---

# Wrap-up

**Opt-in retrospective (route before step 1):** never run one automatically. On a standalone retrospective request
(not ordinary or combined wrap-up), root `AGENTS.md` skips `set-up`, startup reads, routine orientation and due work
while retaining ownership, privacy and independently owed delivery/report checks (§ Look before you speak); stop
before step 1, follow [`.agents/skills/wrap-up/reference.md`](reference.md#opt-in-retrospective) for only listed
authorized conversations (ask first if omitted), and return without unapproved edits or unlisted discovery. On a
combined wrap-up and retrospective request, run normal startup and steps 1–10 and follow that reference only for
listed authorized conversations.

1. **Look at every session**: the ones you tagged, finished ones included, and the plain listing for agent
   sessions without your tag (multiplexer adapter § See all sessions). Run `scripts/open-tasks --summary`
   and `scripts/open-tasks --needs-user`. Wrap-up reconciles every open record, including future waits without
   a cue. Inspect decisions, Timeline, Outcome and Follow-ups task by task. Expand on action or uncertainty
   per root startup rules. Leave archived records and unrelated transcripts out. Pair sessions
   to tasks by the ids the records hold (`sessions`, and the addresses on their Timeline), not by the tag alone. Done
   when each session and each record is in one of the cases of step 2.
2. **Settle each one:** reconcile each record you read in step 1 against current state and recorded
   decisions. Clear stale dependencies and cues, including on deferred or parked records. Restore missing cues for
   questions actually asked and still unanswered — excluding deferred or parked decisions not yet re-asked — with the
   full question as `local/work/AGENTS.md` describes. Before setting any record aside, collect assigned reports
   and recover blocked, idle, failed or exited workers' missing reports (`launch` step 7). Check due releases and worker
   holds (`finish`, including step 4's idle, draft and window checks), decisions and accepted follow-ups.
   Verify and record arrivals even on a park; advance only what the date or trigger allows.
   - An open record with a `parked:` line in Follow-ups: resume its workflow once evidence shows the named
     trigger fired, and clear the line when it resumes. Until then, leave it open and skip stalled classification.
   - A task whose work is done but which is not closed: run `finish`.
   - Keep asked, unanswered decisions for step 10's **Waiting on you**. Report pending delivery separately.
   - Check the delivery stage and next actor even before a PR exists. Name the next action and use
     `finish` step 2 to ask any outstanding question the user can decide now but hasn't yet been asked.
   - A wait on others: follow the schedule in root § At the start of a session. Merged: run `finish`.
     Changes requested or checks failed: take the workflow's next step.
   - A task listed as overdue, due today or arrived: take its next allowed step. Recheck a wait from `not_before`
     and set the next look if needed. For waiting or later work, settle arrived obligations first, then leave
     the rest until its date or trigger. Keep tomorrow's due work for the report in step 10.
   - A task with a session that is working: leave it; note it as running on.
   - Any other task with no session and no open question: it stalled. Take its workflow's next step, or ask
     the user.
   - A closed or archived task with a session of yours still listed: apply `finish` step 4 to release it.
   - A session tagged as yours that no record names is unknown: tell the user it is there, and leave it.
   - A live session that shows no status: read its screen.
   - A record listed as unreadable: read it, repair its frontmatter from its body where it shows what was
     meant, otherwise tell the user it is there.
   - An agent session without your tag is the user's: mention it, offer to adopt it, and leave it.
   Bring a rolled item back to the user when a relevant event, useful check or concrete decision makes it
   actionable. If several rolled records need the same review, check the evidence together and group the
   choices with each record's own next actor and trigger. Done when each record has a current disposition.
3. **Check the writes:** run `.agents/skills/wrap-up/scripts/check-vault --reconcile` (plus
   `--tasks-dir <staging folders>`) on every wrap-up, even when `git -C local status --short` is empty (commits absorb
   unlogged writes, staging dirs sit outside `local/`, core updates drift `setup.md` roles, and clock waits fire on
   unchanged files). Pass `--since YYYY-MM-DD` (last verified wrap-up's day, inclusive) only when that prior wrap-up is
   clean through that day and no older log/archive changed. Omit `--since` for full audits, uncertain boundaries,
   unresolved findings on the latest `wrap-up` line, or older log/archive edits (`--since` skips older archives). Check
   `finish` step 5's cross-task brief references before removing a flagged dir.
   Also run `.agents/skills/hygiene/scripts/measure-context --overruns` (non-blocking; budget debt is not a wrap-up
   write or blocker) and carry any `WARNING` lines to step 10 pointing to `hygiene`.
   Verify every finding — including `log-coverage` on absent logs — never treating exit 0 as clean. Never rewrite
   history or infer delivery from a mismatch. Check sources and git history; compare uncertain `log-event --timeline`
   writes by event reference before repairing only a proven missing side; verify launch logs, session ids, owned worker
   dispositions and outcomes for touched tasks. Repair authorized record/index errors; mark missing writes "(added at
   wrap-up)". Daily logs are append-only except placeholder times marked "(time set at wrap-up)". Rerun after any
   repair. Done when repairs pass (or none needed), you have their count, current-pass closures/repairs/archives plus
   closed/archived records changed in pending `local/.git` edits or commits since the last verified wrap-up (recheck
   conservatively if the boundary is uncertain) are listed for step 5, and new vs persistent findings are noted for
   steps 8 and 10. Leave `needs-archive` and same-inode `duplicate-id` to step 4.
4. **Archive** each closed record in `local/work/` outside `archive/` without an ID conflict (a `duplicate-id` where two
   distinct regular-file paths share an inode resumes here); skip with zero writes when none exist. Collect ID, outcome
   and archived path for steps 5 and 10. Make `local/work/archive/<closed YYYY-MM>/`.
   - A task folder moves whole, `src=local/work/<id>` to `dst=local/work/archive/<YYYY-MM>/<id>` (no trailing slash).
     The rename refuses a symlink, a folder without its record, an unfinished write left inside (`*.tmp` or
     `.<name>.md.*`; settle it by `finish` step 3) and an existing target in either layout:

   ```sh
   sh -c 'test -d "$1" && test ! -L "$1" && test -f "$1/${1##*/}.md" && test ! -L "$1/${1##*/}.md" && test "${1##*/}" = "${2##*/}" && test ! -e "$2" && test ! -L "$2" && test ! -e "$2.md" && test ! -L "$2.md" && u=$(find "$1" \( -name "*.tmp" -o -name ".*.md.*" \) -print) && test -z "$u" && mv -- "$1" "$2" && test ! -e "$1" && test -d "$2" && test ! -L "$2" && test ! -e "$2/${1##*/}"' archive "$src" "$dst"
   ```

   - An older flat record links before unlinking: a different existing file, or a task folder of the same id, fails
     instead of replacing history; an interrupted retry resumes only for the same non-symlink file:

   ```sh
   sh -c 'test -f "$1" && test ! -L "$1" && test ! -d "$2" && test ! -e "${2%.md}" && test ! -L "${2%.md}" && ! { test "$(dirname -- "$1")" -ef "$(dirname -- "$2")" && test "$(basename -- "$1")" = "$(basename -- "$2")"; } && { { test -f "$2" && test ! -L "$2" && test "$1" -ef "$2"; } || ln "$1" "$2"; } && test "$1" -ef "$2" && unlink "$1" && test ! -e "$1" && test -f "$2"' archive "$src" "$dst"
   ```

   On failure stop for that record, keep both copies and report the paths. Done when moves verify and exceptions are
   noted.
5. **Consolidate:** run `consolidate` — passing step 3–4's closed, repaired, archived and Git-reconstructed records —
   only when due:
   - current-pass or Git-reconstructed closed/archived records since the last verified wrap-up, a missing/malformed
     `consolidated` cursor (or `never` with closures; `never` with zero closures is idle), closed records at or after
     `consolidated`, or an explicit memory request;
   - an unarchived `local/Laima/log/YYYY-MM-DD.md` in a calendar month >30 days past (including partial folds); or
   - `consolidate` step 5's single cold self-audit rule is due (latest-state guards first; unresolved arrived deferral,
     unhandled completed fold, or ~25–30 closures since baseline even behind `consolidated`, carried until disposition).
   Otherwise skip `consolidate` and leave `index.md` untouched. Done when due work finishes or all three are false.
6. **Refresh decisions:** run `scripts/open-tasks --needs-user` after steps 2–5 only if a record changed or `not_before`
   crossed the clock since step 1; otherwise reuse step 1's output. Report only asked, unanswered choices.
7. **Check the core:** `git status -sb` in the Laima folder. Report uncommitted changes and commits ahead of the remote
   waiting for the user's word to publish; core commits belong to `authoring`.
8. **Log** with `.agents/skills/wrap-up/scripts/log-event laima wrap-up "<detail>"` (open, archived, waiting, running,
   repaired counts plus any worker disposition, audit decision/deferral or new unresolved finding) only when this run
   wrote in steps 2–5 (incl. pending-delivery Timeline notes), recorded a worker disposition or audit decision, recorded
   new recovery evidence or a new unresolved finding, or was asked for a checkpoint.
   - **Interrupted before commit:** inspect every pending daily log across dates (including a prior day across midnight)
     with `git -C local status --short -uall -- Laima/log/` and `git -C local diff HEAD -- Laima/log/`, reading each
     untracked (`??`) daily file directly (tracked and staged diffs, including new staged files, appear in `HEAD`).
     Verify any pending `wrap-up` line against current reconciliation, events, counts, dispositions and findings: reuse
     a match without duplicating; if facts changed, keep that log append-only and log today's verified line. Never let
     step 9 commit an unverified pending append.
   - **Unchanged unresolved finding:** if the latest logged `wrap-up` line already holds the same unresolved finding
     with no new writes, dispositions, audit decisions or findings, retain it with zero new log lines or commits (keep
     step 3's full-reconcile fallback and re-report in step 10).
   - **Clean idle or repeat (incl. unanswered audit offer or duplicate delivery wake with no writes):** skip logging
     regardless of the last vault commit's subject (`set-up`, typo fix or earlier wrap-up).
   Done when a new line is written, a matching pending line is verified for step 9, or the no-write pass holds.
9. **Commit the vault,** its undo, from the Laima folder: verify `local/.git` exists first (else run `set-up` — never
   let `git -C local` resolve the core repo). When `git -C local status --short` is non-empty (after step 8 verified
   any pending `Laima/log/` append across dates), run
   `git -C local add -A && git -C local commit -qm "wrap-up $(date '+%F %H:%M')"`; when empty, skip so unchanged runs
   keep `HEAD`, log bytes and event counts unchanged. Done when `local/.git` exists and status is empty.
10. **Tell the user**, in order: what needs them (`persona.md` § How you speak to the user), pending delivery separately
    (carrying missing substantive results, verified delivery/release outcomes or corrections owed under `finish` steps 4
    and 6 — incl. with no worker — not a link or headline alone, without repeating outcomes already covered by prior
    sent finals or triggered only by a duplicate notification), what comes due tomorrow, what runs on, step 4's IDs and
    outcomes, any one-line consolidation summary or cold self-audit offer, new or persistent step 3 findings and budget
    overruns (pointing to `hygiene`), and step 7 core status. Apply step 2's park check. Omit unfired parks (incl.
    counts/side notes) unless asked, and omit skipped no-op steps. Then sign off.

Verified: 2026-12-19, Codex 0.179.0 (summary and decision scans). 2026-12-16, Codex 0.178.0 and OMP 19.7.0 (skill listing, check-core, CLI command/link tests); 2026-12-14, Codex 0.177.4 on Herdr 0.1.23 (synthetic decision lists). Not yet run: live judgment turns in docs/testing.md and cases.md.
