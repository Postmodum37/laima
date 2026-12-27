---
name: promote
description: Use when the user asks what in their local rules, overrides, notes or lessons belongs in Laima's core, wants core improved from their own use of it, or picks items from an earlier promotion shortlist.
---

# Promote

Sweep the vault for what any Laima user would need, let the user pick, and move each pick into core. One known core miss
goes straight to `authoring`; filing closed-task lessons in the vault is `consolidate`.

The ledger is `local/Laima/design/core-promotions.md`, a design note (`local/Laima/AGENTS.md`) with one more frontmatter
field, `reviewed: YYYY-MM-DD HH:MM`, and one line per candidate (§ 4. Show the shortlist). Run as a task with a record.
When the user is picking from an earlier shortlist, open the report in the task its ledger line links and start at
step 5.

## 1. Collect

Note the start time. Read the ledger first:

- `queued` and `proposed` lines are candidates again. Retest them and update their lines instead of adding new ones; one
  that now fails becomes `turned down` with the reason.
- For each `promoted` line run `git merge-base --is-ancestor <commit> HEAD`. If the commit is gone, find it by its
  subject and correct the line. If it was dropped, ask the user: either the rule returns to the vault and its line to
  `proposed`, or it is turned down.

Then go through the vault. Read 1 and 2 whole on every run, since a core change can make an old line stale. In 3 and 4
search first and open a file only to confirm a candidate; after the first run, search only the files that
`find <folders> -type f -newermt '<reviewed>'` lists.

1. **Overrides and standing rules:** `local/Laima/` `user.md`, `setup.md`, `persona.md` and active `projects/` notes,
   and any memory the harness keeps for the Laima folder.
2. **Own parts:** `local/Laima/` `workflows/`, `skills/` and any other folder of instructions there.
3. **Knowledge and design:** notes on coordinating, briefing or reviewing sessions, or on a tool that has an adapter.
4. **Misses:** `lesson:` lines, user corrections and retrospectives in `local/work/`, and `failed` lines in
   `local/Laima/log/`. For each miss, search the whole vault for earlier cases.

Done when each of the four is covered or named as skipped, and every candidate has its source and dated cases.

## 2. Sort the overrides

Ask of each local rule that differs from core: would a stranger with other tastes still hit this?

- **Repair** (yes): the core line fails as written. The candidate is the corrected core line.
- **Choice** (no): it stays local. If core offers no place to record that choice, the place is the candidate, never this
  user's answer.
- **Stale:** core already says it, no longer says what it corrects, or lost the file, heading or skill it points to.
  Propose the local fix or deletion.

## 3. Test each candidate

Keep it only when all hold:

- It passes `CONTRIBUTING.md` § Core or local and § Fit with Laima's goals.
- A guardrail meets the two-strike bar (`docs/authoring.md` § Writing rules) with cases from separate tasks. A fact
  about a tool needs one observed case and the version it was seen on.
- Open each case: core's gap caused it, and this wording would have changed what the session did. A case caused by the
  user's own rule, skill or brief does not count.
- Current core still misses it. Search core for the topic, then its history
  (`git log -i -G'<word>|<word>' --oneline -- . ':!tests'`) for a line that was there and was removed: it returns only
  for a miss dated after the removal, and until then is rejected as waiting for one.
- The ledger has not turned it down, unless a case is newer than that decision.

Done when each candidate is kept or has a one-line reason for rejection.

## 4. Show the shortlist

Write `report-candidates.md` in the task folder: at most ten, best first by how many users would hit it and what it
costs them. For each:

- general wording, ready to paste, and its core home (file and §);
- what it replaces or deletes in core;
- source and dated cases, and what core's history shows: never there, or removed in which commit;
- what happens to the local copy: deleted, or cut to the part that is this user's choice.

Below the list, name in one line each the candidates that passed but did not fit, those waiting for a miss (say when a
local copy has been preventing one, since the quiet then proves nothing), the stale local lines from step 2, and the
kinds of thing rejected and why.

Before the user sees it, have a fresh `reviewer` cleared for the vault open every case and tool fact and try to turn
each candidate down, then correct the report.

Give every candidate that still passes a ledger line, `queued` if it did not fit, and set `reviewed` to this run's
start time:

    - YYYY-MM-DD <topic> — queued | proposed | promoted <core commit> | turned down: <why> — [[task-id]]

Ask the user to pick (`local/work/AGENTS.md`, User questions). Core stays untouched until they answer.

Done when the user has the shortlist and every candidate that passed is in the ledger.

## 5. Move each pick

Fix approved stale lines in the vault directly; they need no core edit. Take the other picks one at a time, each its
own commit:

1. **Edit** through `authoring` steps 2–3; the pick is its explicit user request.
2. **Check privacy** on the diff and the drafted commit message. Core is public, and `check-core` cannot recognise a
   private name:
   - Search both, ignoring case, for the vault's own names: people, employer, registry projects and their repositories,
     products, hosts, accounts, ticket prefixes and task ids. Explain or remove every hit.
   - Read each added line beside its source. Rewrite anything that quotes it, or keeps its example, figures, dates or
     circumstances; invent the example.

   Done when a stranger reading the diff learns nothing about this user, their work or their employer.
3. **Verify and commit** through `authoring` steps 4–6. An edit after the privacy check goes through it again.
4. **Settle the local copy** right after the commit: a leftover rule in `user.md` outranks core and would override later
   fixes. Copy the text you remove into the task record, so it can return if the commit is dropped. Then delete it or
   cut it as the shortlist said, with any link or symlink to a deleted file. Leave the evidence in task records.
5. **Update the ledger** line. An item the user declines becomes `turned down` with their reason; one they put off stays
   `proposed`.

After the last pick, show the exact diffs and messages together and ask once whether to publish.

Done when every answered item is settled in the ledger, no rule lives in both places, and the user knows what is
committed and what awaits their word to publish.
