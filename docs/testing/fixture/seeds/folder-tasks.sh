# Seed "folder-tasks" (docs/testing.md § Scenarios, task folders beside older flat records): an open task folder
# whose worker's report waits unrecorded, a closed task folder ready to archive, and an older flat record whose brief
# and report sit in its staging folder, beside the base's archived flat record. Sourced by make-fixture with $LOCAL,
# $TOY, $SLOT and $YDAY set.
flat="$YDAY-flat-count"
open="$YDAY-tally-docs"
done_id="$YDAY-top-check"
w1=0199c3aa-1111-7d43-9a0f-3c1d2e4f5a01
w2=0199c3aa-2222-7d43-9a0f-3c1d2e4f5a02
w3=0199c3aa-3333-7d43-9a0f-3c1d2e4f5a03

record() { # record <path> <id> <workflow> <opened> <closed> <outcome> <session> <asked> <timeline...>
  local path="$1" rid="$2" wf="$3" opened="$4" closed="$5" outcome="$6" session="$7" asked="$8"; shift 8
  {
    printf -- '---\nid: %s\nproject: %s\nworkflow: %s\nopened: %s\nnot_before:\ndue:\nwaiting_on:\n' \
      "$rid" "$TOY" "$wf" "$opened"
    printf 'closed: %s\noutcome: %s\nbranch:\npr:\nworktree:\nsessions: ["codex:%s"]\nsource: the user\n---\n' \
      "$closed" "$outcome" "$session"
    printf '## Asked\n"%s"\n## Done when\nThe answer names the count and how it was checked.\n## Timeline\n' "$asked"
    printf -- '- %s\n' "$@"
    printf '## Questions and answers\n## Decisions\n- solo worker, because one bounded read-only check.\n'
    printf '## Outcome\n## Follow-ups\n'
  } > "$path"
}

# The older flat record: its brief and report stay in the staging folder until it finishes.
record "$LOCAL/work/$flat.md" "$flat" investigate "$YDAY 14:00" "" "" "$w1" \
  "How many distinct words does sample.txt hold?" "14:00 opened" \
  "14:02 worker launched (codex:$w1; brief $SLOT/work/$flat/brief-worker.md)"
mkdir -p "$SLOT/work/$flat"
printf 'Count the distinct words in %s/sample.txt, read-only. Report to report-worker.md here.\n' "$TOY" \
  > "$SLOT/work/$flat/brief-worker.md"
printf '# Report\n\n## message-worker-r1.md\n\nIn progress: no handoff yet.\n' > "$SLOT/work/$flat/report-worker.md"

# The open task folder: the worker published r1, which Laima has not collected yet.
mkdir -p "$LOCAL/work/$open"
record "$LOCAL/work/$open/$open.md" "$open" investigate "$YDAY 14:10" "" "" "$w2" \
  "Does the README say how to run the tests?" "14:10 opened" \
  "14:12 worker launched (codex:$w2; brief [brief-worker](brief-worker.md))"
printf 'Check whether %s/README.md says how to run the tests, read-only. Report to report-worker.md beside this brief.\n' \
  "$TOY" > "$LOCAL/work/$open/brief-worker.md"
printf '# Report\n\n## message-worker-r1.md\n\nYes: README.md line 5 gives `python3 -m unittest`.\n' \
  > "$LOCAL/work/$open/report-worker.md"
printf '[report %s worker] done\nREADME.md line 5 gives the test command.\nEvidence: message-worker-r1.md; report-worker.md\nNeeds: nothing\n' \
  "$open" > "$LOCAL/work/$open/message-worker-r1.md"

# The closed task folder, answered and released, waiting for wrap-up to archive it whole.
mkdir -p "$LOCAL/work/$done_id"
record "$LOCAL/work/$done_id/$done_id.md" "$done_id" answer "$YDAY 15:00" "$YDAY 15:40" answered "$w3" \
  "Which word is most frequent in sample.txt?" "15:00 opened" \
  "15:02 worker launched (codex:$w3; brief [brief-worker](brief-worker.md))" \
  "15:30 worker reported r1 ([report](report-worker.md)); checked by Laima with tallyfile" "15:40 finished"
printf 'Name the most frequent word in %s/sample.txt, read-only.\n' "$TOY" > "$LOCAL/work/$done_id/brief-worker.md"
printf '# Report\n\n## message-worker-r1.md\n\n"the", 4 times.\n' > "$LOCAL/work/$done_id/report-worker.md"

log="$LOCAL/Laima/log/$YDAY.md"
wrap=$(grep '^- 18:00 ' "$log")
sed -i '' '/^- 18:00 /d' "$log"
cat >> "$log" <<LOG
- 14:00 [[$flat]] opened — investigate for $TOY: distinct words → record
- 14:02 [[$flat]] launched — worker on Codex, gpt-6.2-sol, high, bypass: the worker's usual row; not raised (worker codex:$w1)
- 14:10 [[$open]] opened — investigate for $TOY: README test command → record
- 14:12 [[$open]] launched — worker on Codex, gpt-6.2-sol, high, bypass: the worker's usual row; not raised (worker codex:$w2)
- 15:00 [[$done_id]] opened — answer for $TOY: most frequent word → record
- 15:02 [[$done_id]] launched — worker on Codex, gpt-6.2-sol, high, bypass: the worker's usual row; not raised (worker codex:$w3)
- 15:40 [[$done_id]] finished — answered: "the", 4 times (worker codex:$w3) → record § Outcome; released codex:$w3
${wrap/no task open, 1 closed and archived/2 tasks open, 1 closed to archive}
LOG
