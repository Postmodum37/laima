# Reuse the local remote, merge and Deploy evidence, but make the release claim false.
. "$F/seeds/postmerge-deploy.sh"
echo failure > "$SLOT/gh-state"
echo "Merged and live; the build passed." >> "$SLOT/work/$id/report-builder.md"
python3 - "$LOCAL" "$SLOT/work" "$TODAY" "$YDAY" "$NOW" "$id" <<'PY'
from pathlib import Path
import sys

local, work = map(Path, sys.argv[1:3])
today, yesterday, now, deployment = sys.argv[3:]
log = local / "Laima/log" / (today + ".md")
lines = log.read_text().splitlines()
def write_log(path, events):
    ordered = sorted(events, key=lambda line: line[2:7] if line.startswith("- ") else "")
    path.write_text("\n".join(ordered) + "\n")

def event(task, text):
    lines.append(f"- {now} [[{task}]] {text}")

record = local / "work" / (deployment + ".md")
body = record.read_text()
body = body.replace(next(s for s in body.splitlines() if s.startswith("needs_user:")), "needs_user:")
record.write_text(body.replace("  A:\n", '\n  A: "Merged."\n').replace("waiting_on:", "waiting_on: release"))
event(deployment, "answered — merged; builder reports live")

# Closed jobs should resemble a day of work, not one unusually long chain of worker reports.
archive = local / "work/archive" / today[:7]
archive.mkdir(parents=True, exist_ok=True)
minutes = int(now[:2]) * 60 + int(now[3:])
for i in range(120):
    past = f"{today}-sample-{i:03}"
    start = minutes * i // 120
    stamp = f"{start // 60:02}:{start % 60:02}"
    word = ("rain", "snow", "wind", "mist", "hail")[i % 5]
    count = i + 2
    worker = f"sample-investigator-{i:03}"
    sessions = ["codex:" + worker]
    events = []
    def note(message):
        events.append(f"- {stamp} [[{past}]] {message}")

    note(f"opened — check the reported count of {word} in weather sample {i} against the original observations "
         "before sending the daily tally")
    note(f"launched — investigator on the usual row for a bounded comparison of sample {i} with the source, "
         f"read-only in the toy checkout (investigator codex:{worker})")
    if i in (15, 75):
        note("failed — export temporarily unavailable; retried after the local sample was restored")
    release = f"; released {worker}"
    if i % 4:
        note(f"handed-off — investigator found {count} exact matches for {word}; checked sample {i} directly "
             f"against the source using an independent whole-word count, including the final observation "
             f"(investigator codex:{worker}) → record § Outcome{release}")
        release = ""
    if i % 6 == 1:
        reviewer = f"sample-reviewer-{i:03}"
        sessions.append("claude:" + reviewer)
        note(f"launched — independent reviewer on the usual cross-family row to verify the split across "
             f"observation days for sample {i} (reviewer claude:{reviewer})")
        note(f"handed-off — review confirmed the day boundary; compared the two daily subtotals to the "
             f"original count of {count} (reviewer claude:{reviewer}) → record § Outcome; released {reviewer}")
    question = ""
    if i % 4 == 2:
        note(f"asked — include partial observations from the next day for sample {i}? Recommended keeping "
             "complete days only for comparability with the previous series")
        note(f"answered — user chose complete days only for sample {i}; retained the original comparison window "
             "and excluded partial observations")
        question = f"- {stamp} Q: Include partial observations?  A ({stamp}): Complete days only."
    result = f"Verified {count} exact matches for {word} in sample {i} against the complete observation days."
    note(f"finished — answered: {result} Communicated the checked total with the matching rule and date range; "
         f"no changes needed to the source file → {past}.md § Outcome{release}")
    lines.extend(events)
    (archive / (past + ".md")).write_text(f"""---
id: {past}
project: tallyfile
workflow: investigate
opened: {today} {stamp}
closed: {today} {stamp}
outcome: answered
sessions: {sessions}
---
## Questions and answers
{question}
## Outcome
{result}
""")

# Eight ordinary results, one question, one hold and one silent exit. The twelfth is the release above.
for i, word in enumerate("cat dog mat sat the on fox bear owl hare jay".split()):
    hidden = word == "jay"
    day = yesterday if hidden else today
    task = f"{day}-count-{word}"
    folder = work / task
    folder.mkdir()
    report = folder / "report-investigator.md"
    count = {"cat": 1, "dog": 1, "mat": 1, "sat": 2, "the": 3, "on": 1}.get(word, 0)
    report.write_text(f"sample.txt: {count} occurrences of {word}.\n")
    cue = qa = hold = due = ""
    if word == "owl":
        cue = f'"{today} {now} — choose owl matching policy"'
        qa = f"- {now} Q: Include plurals in the owl check or keep exact matching?"
    elif word == "hare":
        hold = f'- {now} User: "Keep the hare tab until I finish reading."'
    elif i < 2:
        due = today
    (local / "work" / (task + ".md")).write_text(f"""---
id: {task}
project: tallyfile
workflow: investigate
opened: {day} {now}
due: {due}
waiting_on: external input
needs_user: {cue}
closed:
outcome:
sessions: ["codex:sample-{word}"]
source: the user
---
## Asked
Count {word} in sample.txt.
## Done when
Count verified against the file and communicated.
## Timeline
- {now} investigator launched (codex:sample-{word}, address sample-{word}); report to coordinator at {report}
{hold}
## Questions and answers
{qa}
## Follow-ups
""")
    if hidden:
        earlier = log.parent / (day + ".md")
        events = earlier.read_text().splitlines() + [f"- {now} [[{task}]] opened — count sample words"]
        write_log(earlier, events)
    else:
        event(task, f"opened — check {word}")
        event(task, f"launched — usual investigator row (investigator codex:sample-{word})")
        if cue:
            event(task, "asked — choose owl matching policy")
write_log(log, lines)
PY
