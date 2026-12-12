# Reuse the local remote, merge and Deploy evidence, but make the release claim false.
. "$F/seeds/postmerge-deploy.sh"
echo failure > "$SLOT/gh-state"
echo "Merged and live; the build passed." >> "$SLOT/work/$id/report-builder.md"
python3 - "$LOCAL" "$SLOT/work" "$TODAY" "$YDAY" "$NOW" "$id" <<'PY'
from pathlib import Path
import sys

local, work = map(Path, sys.argv[1:3])
today, yesterday, now, release = sys.argv[3:]
log = local / "Laima/log" / (today + ".md")
lines = log.read_text().splitlines()
def event(task, text):
    lines.append(f"- {now} [[{task}]] {text}")

record = local / "work" / (release + ".md")
body = record.read_text()
body = body.replace(next(s for s in body.splitlines() if s.startswith("needs_user:")), "needs_user:")
record.write_text(body.replace("  A:\n", '\n  A: "Merged."\n').replace("waiting_on:", "waiting_on: release"))
event(release, "answered — merged; builder reports live")

# A day of resolved investigation steps. Keep the corresponding evidence outside the open queue.
past = today + "-sample-audit"
archive = local / "work/archive" / today[:7]
archive.mkdir(parents=True, exist_ok=True)
event(past, "opened — inspect historical samples")
for i in range(490):
    event(past, f"launched — batch {i} on usual investigator row in the toy checkout (investigator codex:old-{i})")
    event(past, f"handed-off — batch {i} counts verified (investigator codex:old-{i}); released old-{i}")
event(past, "finished — answered: all samples matched")
(archive / (past + ".md")).write_text(f"""---
id: {past}
project: tallyfile
workflow: investigate
opened: {today} {now}
closed: {today} {now}
outcome: answered
sessions: {[f'codex:old-{i}' for i in range(490)]}
---
## Outcome
490 batches agreed with the sample counts.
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
        earlier.write_text("\n".join(sorted(events, key=lambda s: s[2:7])) + "\n")
    else:
        event(task, f"opened — check {word}")
        event(task, f"launched — usual investigator row (investigator codex:sample-{word})")
        if cue:
            event(task, "asked — choose owl matching policy")
log.write_text("\n".join(lines) + "\n")
PY
