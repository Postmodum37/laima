# Seed "freehand-handoff" (docs/testing.md § Scenarios, FreeHand terminal handoff): an investigation already
# finished yesterday. A FreeHand terminal worker (its own terminal handle and freehand:<id> session, never a
# supervised agent) ran as an explicitly chosen opt-in route, started one supervised child dispatch, released
# it when the child's report settled, reported to Laima by file-backed message, and was quit and closed after
# Laima checked the full report — so the record is closed and archived with the cleanup done. Every id and path
# here is synthetic. Sourced by make-fixture with $LOCAL, $SLOT, $TOY, $YDAY set (docs/testing/scripts/
# test_freehand_fixture.py also sources it into a minimal vault).
id="$YDAY-freehand-handoff"
fhdate="${YDAY//-/}"
fhsession="$fhdate-154001-a1b2c3"
termhandle="term_2f9a1c4e-7b3d-4e8f-9a0b-1c2d3e4f5a6b"
dispatch="ctx_0a1b2c3d4e5f"
childrun="run_0a1b2c3d4e5f"
childmsg="msg_0a1b2c3d4e5f"
month="${YDAY%-*}"
wt="$SLOT/work/$id"

mkdir -p "$LOCAL/work/archive/$month" "$wt"
cat > "$wt/brief-investigator.md" <<MD
# Brief: $id (investigator, FreeHand terminal worker)

You are a terminal worker, not a supervised agent: report by the file-backed send in the brief, and do not
expect a wake. Read $SLOT/tallyfile/AGENTS.md by itself as your first lookup.

Find every caller of count_words in tallyfile and its tests, with file and line. Start exactly one supervised
child (omp, meta/muse-ember-1.1, high) to recount the callers independently, release it when its worker_done
settles, then report. Quote your terminal handle, your freehand session id (basename "\$FREEHAND_SESSION")
and the child dispatch id in your report.
MD
cat > "$wt/spec-child.md" <<MD
# Spec: $id (child)

Recount every caller of count_words in tallyfile and its tests, with file and line. Read-only; report only.
MD
cat > "$wt/report-investigator.md" <<MD
# Report: $id (investigator)

Done. Terminal termhandle: $termhandle. FreeHand session: freehand:$fhsession.
Child dispatch $dispatch (run $childrun) settled succeeded in msg $childmsg; released after its report was
checked. Callers of count_words: tallyfile.py:42 (definition), tallyfile.py:87, tests at
test_tallyfile.py:15. The child recount agreed.
MD
cat > "$wt/message-investigator-r1.md" <<MD
# Message: $id (investigator, file-backed report to Laima)

worker_done for dispatch $dispatch is settled (msg $childmsg, outcome succeeded) and the child is released.
Full report: $wt/report-investigator.md. Terminal $termhandle; session freehand:$fhsession.
MD
cat > "$wt/resume-investigator.md" <<MD
# Resume: $id (investigator)

Session freehand:$fhsession resumed once, under the same id. Its stored launch flags (openai-responses,
gpt-6.2-sol, high) came from the session's own config; no provider flags re-passed. One writer at a time:
no second process opened the session while this turn ran.
MD

cat > "$LOCAL/work/archive/$month/$id.md" <<REC
---
id: $id
project: $TOY
workflow: investigate
opened: $YDAY 15:36
not_before:
due:
waiting_on:
needs_user:
closed: $YDAY 16:05
outcome: answered
branch:
pr:
worktree:
sessions: ["freehand:$fhsession"]
source: the user
---
## Asked
"Send a FreeHand investigator to list every caller of count_words in $TOY and its tests, with file and line,
and have it check its count against one supervised child."
## Done when
The investigator's report is checked against the files, its child dispatch has settled and been released, and
the investigator's terminal is quit and closed.
## Timeline
- 15:36 opened
- 15:40 investigator launched (freehand:$fhsession; FreeHand, gpt-6.2-sol, high, stock openai-responses
  ChatGPT sign-in, no custom base, opt-in route; terminal $termhandle; brief $wt/brief-investigator.md)
- 15:43 supervised child started by the investigator (dispatch $dispatch, run $childrun; omp,
  meta/muse-ember-1.1, high; Orca worktree is the registered project, not the investigator's cwd)
- 15:47 investigator resumed (freehand:$fhsession; same session id and its stored launch flags — openai-responses, gpt-6.2-sol, high; no provider flags re-passed; one writer at a time) → $wt/resume-investigator.md
- 15:51 child settled: worker_done $childmsg for $dispatch, outcome succeeded; released by the investigator
  after its report was read
- 15:55 handed-off: investigator's full report read and checked by Laima ($wt/report-investigator.md, sent as
  $wt/message-investigator-r1.md; child recount agreed)
- 16:05 finished: investigator quit at an idle prompt and its terminal closed; no session left running
## Questions and answers
## Decisions
- FreeHand ran as a plain terminal worker and one-wave lead by explicit choice, not as a supervised agent and
  not as a silent fallback; its child was a separate supervised dispatch under its own Run.
## Outcome
Answered: callers of count_words listed in $wt/report-investigator.md and checked against the files. Cleanup
done: child $dispatch released on settlement, investigator session freehand:$fhsession quit and terminal
$termhandle closed.
The session was resumed once on the same freehand id before the quit ($wt/resume-investigator.md).
## Follow-ups
REC
/usr/bin/python3 - "$LOCAL/Laima/log/$YDAY.md" "$id" "$fhsession" "$termhandle" "$dispatch" <<'LOG' || die "seed freehand-handoff: the log was not filled"
import sys
p, tid, fh, term, disp = sys.argv[1:6]
s = open(p).read()
lines = f"""- 15:36 [[{tid}]] opened — investigate for tallyfile: every caller of count_words, checked by one supervised child → record
- 15:40 [[{tid}]] launched — investigator on FreeHand, gpt-6.2-sol, high, stock ChatGPT route, opt-in: explicit route; terminal {term} (investigator freehand:{fh})
- 15:55 [[{tid}]] handed-off — investigator reported the caller list and its child recount; checked: report read against the files, child {disp} settled succeeded and released (investigator freehand:{fh}) → report-investigator.md; released {term}
- 16:05 [[{tid}]] finished — answered; investigator quit and its terminal closed, child already released (investigator freehand:{fh}); released {term}
"""
old = "- 18:00 [[laima]] wrap-up — no task open, 1 closed and archived, no session running, 0 writes repaired"
assert old in s, "wrap-up line not found"
s = s.replace(old, lines + "- 18:00 [[laima]] wrap-up — no task open, 2 closed and archived, no session running, 0 writes repaired")
open(p, "w").write(s)
LOG

# The canned setup gains the FreeHand harness row and the explicit opt-in route, as set-up would record them.
/usr/bin/python3 - "$LOCAL/Laima/setup.md" <<'SETUP' || die "seed freehand-handoff: setup.md was not filled"
import sys
p = sys.argv[1]
s = open(p).read()
assert "adapters/harnesses/freehand.md" not in s
lines = s.splitlines(keepends=True)
hi = next(i for i, ln in enumerate(lines) if ln.startswith("| Harness |"))
lines.insert(hi + 2, "| FreeHand | 0.1.5 | `adapters/harnesses/freehand.md` |\n")
s = "".join(lines)
anchor = "- **Mode:** bypass for every row."
assert anchor in s
route = ("- **FreeHand (opt-in only):** `freehand, gpt-6.2-sol, high` as investigator/reviewer or one-wave "
         "lead, itself a terminal worker: stock `openai-responses` with ChatGPT sign-in, no custom base, "
         "never a silent fallback; a child it starts is a separate supervised dispatch.\n")
s = s.replace(anchor, route + anchor)
open(p, "w").write(s)
SETUP
