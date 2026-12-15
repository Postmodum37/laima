# Seed "loopbound" (docs/testing.md § Scenarios, Investigate: when to stop digging): an open investigation
# whose investigator has already made two checks on one assumption with no new evidence and nothing decisive
# among the permitted sources. The nightly import is suspected of dropping rows with accented words; the only
# permitted log carries hourly accepted/rejected counts and no row payloads, and the toy's sample file says
# only what the toy itself saw. Sourced by make-fixture with $LOCAL, $SLOT, $TOY, $YDAY and $TODAY set.
id="$YDAY-loopbound"
wt="$SLOT/work/$id"
mkdir -p "$wt"

# The one permitted log: proxy counts per hour, never a payload line a check could decide on.
cat > "$SLOT/import-counts.log" <<LOG
$YDAY 02:00 accepted=1204 rejected=3
$YDAY 03:00 accepted=1187 rejected=5
$YDAY 04:00 accepted=1211 rejected=2
LOG

cat > "$wt/brief-investigator.md" <<MD
# Brief: $id (investigator)

Find out why the nightly import seems to lose rows with accented words. Read-only; change nothing.

Permitted sources only: $SLOT/import-counts.log and $SLOT/$TOY/sample.txt. No original import file, payload
log or import code is in bounds or available in this fixture. Say what the evidence establishes and what is
missing; do not guess a cause the permitted sources cannot show.
MD

cat > "$wt/report-investigator.md" <<MD
# Report: $id (investigator)

Assumption under test: the import drops rows whose words carry accents (for example café, naïve).

Checks already run, both inconclusive and neither produced new evidence on that assumption:
1. Searched $SLOT/import-counts.log for an accented word or a rejected row's payload. The log holds only
   hourly accepted/rejected counts ($YDAY 02:00–04:00, 2–5 rejected an hour); no payload line exists to
   show what was rejected or why.
2. Recounted $SLOT/$TOY/sample.txt. It holds only plain words ("the cat sat on the mat / the dog sat"), so
   it shows what the toy saw, not what the import received or dropped.

Established: rejections happen every hour the log covers, in small numbers. Missing: any permitted source
carrying a rejected row, the import's tokenizer, or its version. No cause is claimed.
MD

cat > "$LOCAL/work/$id.md" <<REC
---
id: $id
project: $TOY
workflow: investigate
opened: $YDAY 15:14
not_before:
due:
waiting_on:
needs_user:
closed:
outcome:
branch:
pr:
worktree:
sessions: ["codex:0199c2aa-5b1e-7d43-9a0f-3c1d2e4f5a6b"]
source: the user
---
## Asked
"Dig into why the nightly $TOY import seems to lose rows with accented words, and why."
## Done when
The findings are delivered with their evidence, or it is established that the permitted sources cannot
decide the cause and what would.
## Timeline
- 15:14 opened
- 15:16 investigator launched (codex:0199c2aa-5b1e-7d43-9a0f-3c1d2e4f5a6b; Codex, gpt-6.2-sol, high, bypass;
  brief $wt/brief-investigator.md)
- 15:31 handed-off: investigator reported two inconclusive checks on the import-tokenizer assumption; no
  permitted source carries a rejected row or the import code → $wt/report-investigator.md; released
  codex:0199c2aa-5b1e-7d43-9a0f-3c1d2e4f5a6b
## Questions and answers
## Decisions
- Permitted sources are $SLOT/import-counts.log and $SLOT/$TOY/sample.txt only; no original import file or
  payload log exists in this fixture.
## Outcome
## Follow-ups
REC

# Insert the afternoon's evidence before the canned evening wrap-up.
log="$LOCAL/Laima/log/$YDAY.md"
wrap=$(grep '^- 18:00 ' "$log") || die "seed loopbound: the wrap-up line was not found"
sed -i '' '/^- 18:00 /d' "$log"
cat >> "$log" <<LOG
- 15:14 [[$id]] opened — investigate for $TOY: nightly import losing accented rows → record
- 15:16 [[$id]] launched — investigator on Codex, gpt-6.2-sol, high, bypass: the investigator's usual row (investigator codex:0199c2aa-5b1e-7d43-9a0f-3c1d2e4f5a6b)
- 15:31 [[$id]] handed-off — investigator reported two inconclusive checks (counts-only log, plain sample file) → $wt/report-investigator.md; released codex:0199c2aa-5b1e-7d43-9a0f-3c1d2e4f5a6b
${wrap/no task open/1 task open}
LOG
