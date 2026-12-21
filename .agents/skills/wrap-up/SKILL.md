---
name: wrap-up
description: Use when the user ends the day, asks for a wrap-up or a check that nothing is dropped, before a long Laima session is cleared, or when they explicitly ask for an end-of-day retrospective.
---

# Wrap-up

**Opt-in retrospective:** never run automatically. On a standalone retrospective request, skip steps 1–10 and follow
[`.agents/skills/wrap-up/reference.md`](reference.md#opt-in-retrospective) for only explicitly listed conversations.
On a combined request, run steps 1–10 and apply that reference to listed conversations only.

1. **Inspect sessions and tasks:** list all sessions (multiplexer adapter § See all sessions), including unlabelled user
   sessions. Run `.agents/skills/wrap-up/scripts/open-tasks --summary` and `--needs-user`. Pair sessions to open records
   by recorded ids and Timeline addresses; expand only records that need action or look uncertain.
   Done when every session and open record is accounted for.
2. **Reconcile each open record:** collect missing reports (`launch` step 7), check worker holds/releases (`finish` step
   4), verify arrived waits (`not_before`) and fired `parked:` triggers, clear stale cues, and restore missing
   `needs_user` cues for asked unanswered questions. Run `finish` on completed unclosed tasks, advance overdue/due-today
   work within authority, flag stalled or unreadable records, and mention untagged user sessions without touching them.
   Done when every open record has a current disposition.
3. **Check vault integrity:** run `.agents/skills/wrap-up/scripts/check-vault --reconcile` (with
   `--tasks-dir <staging folders>`; add `--since YYYY-MM-DD` only when the prior wrap-up through that day was clean and
   no older log/archive changed). Verify every finding firsthand without rewriting history; repair authorized record or
   index errors (mark added lines `(added at wrap-up)`), leaving `needs-archive` and same-inode `duplicate-id` to step
   4, and rerun after repairs. Check cross-task brief references before deleting any flagged stale staging folder.
   Done when repairs are verified and findings are listed.
4. **Archive** closed records in `local/work/` outside `archive/` without an ID conflict (skip if none). Create
   `local/work/archive/<closed YYYY-MM>/`:
   - Task folder (`src=local/work/<id>`, `dst=local/work/archive/<YYYY-MM>/<id>`, no trailing slash):

   ```sh
   sh -c 'test -d "$1" && test ! -L "$1" && test -f "$1/${1##*/}.md" && test ! -L "$1/${1##*/}.md" && test "${1##*/}" = "${2##*/}" && test ! -e "$2" && test ! -L "$2" && test ! -e "$2.md" && test ! -L "$2.md" && u=$(find "$1" \( -name "*.tmp" -o -name ".*.md.*" \) -print) && test -z "$u" && mv -- "$1" "$2" && test ! -e "$1" && test -d "$2" && test ! -L "$2" && test ! -e "$2/${1##*/}"' archive "$src" "$dst"
   ```

   - Older flat record (links before unlinking so history is never overwritten):

   ```sh
   sh -c 'test -f "$1" && test ! -L "$1" && test ! -d "$2" && test ! -e "${2%.md}" && test ! -L "${2%.md}" && ! { test "$(dirname -- "$1")" -ef "$(dirname -- "$2")" && test "$(basename -- "$1")" = "$(basename -- "$2")"; } && { { test -f "$2" && test ! -L "$2" && test "$1" -ef "$2"; } || ln "$1" "$2"; } && test "$1" -ef "$2" && unlink "$1" && test ! -e "$1" && test -f "$2"' archive "$src" "$dst"
   ```

   On failure stop for that record, keep both copies and report the paths. Done when moves verify.
5. **Consolidate** (`consolidate` skill) when there are closed/archived records since `consolidated` (or an explicit
   memory request), or an unarchived daily log month > 30 days past; otherwise skip and leave `index.md` untouched.
6. **Refresh decisions:** re-run `open-tasks --needs-user` if any record changed in steps 2–5; otherwise reuse step 1.
7. **Check the core:** run `git status -sb` in the Laima folder and note uncommitted changes or unpublished commits.
8. **Log** with `.agents/skills/wrap-up/scripts/log-event laima wrap-up "<counts and dispositions>"` when steps 2–5
   changed anything, recorded a worker disposition, or found new issues (skip logging on a clean no-op pass). Before
   committing after an interrupted run, inspect pending daily logs with
   `git -C local status --short -uall -- Laima/log/` and `git -C local diff HEAD -- Laima/log/` so no unverified or
   duplicate `wrap-up` line is committed.
   Done when today's log is verified or no-op holds.
9. **Commit the vault:** verify `local/.git` exists (else run `set-up`). When `git -C local status --short` is
   non-empty, run `git -C local add -A && git -C local commit -qm "wrap-up $(date '+%F %H:%M')"`; otherwise skip.
   Done when `local/.git` exists and working tree is clean.
10. **Tell the user**, in order: **Waiting on you**, pending deliveries, what comes due tomorrow, running sessions,
    archived tasks, consolidation summary, unresolved vault findings, and core git status. Omit unfired parks and
    skipped no-op steps.

Verified: 2026-12-21, Codex 0.179.0, OMP 19.7.0.
