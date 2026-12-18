"""A delegation preview kept in a task record, read by the real check-vault and open-tasks.

The `preview` skill keeps no file of its own: the preview is the question in "Questions and answers", with an
indented block under its Q line, and the pending decision is the record's `needs_user` cue. These tests pin that
shape to the scripts that surface pending decisions, so that a preview waiting across an interruption stays listed,
an answered one stops being listed, and a preview whose cue was cleared without an answer is flagged.
"""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts"
CHECK_VAULT = SCRIPTS / "check-vault"
OPEN_TASKS = SCRIPTS / "open-tasks"

TODAY = date.today().isoformat()
TASK = f"{TODAY}-slow-import"

PREVIEW_Q = """- 10:02 Q: Delegation preview: approve, adjust, solo or cancel?
  **Outcome.** Findings and a recommendation on why imports are slow; no fix.
  **Your words.** "find out why" (investigation only); "large files" (read as over 100 MB, a guess).
  | Who | Route | Why | Runs | Told | Hands back |
  |-|-|-|-|-|-|
  | lead | harness-a, model-x, high | integrates two sources | first | the question and the no-fix limit | report |
  | worker | harness-b, model-y, medium | timing traces are mechanical | parallel, under the lead | profile one run | trace |
  **Solo instead.** One worker, harness-a, model-s, high.
  **Deliverables.** One report in the task folder.
  **Not doing.** No code change, no PR, no post.
  **Unknowns.** Lead: the parser, not the disk. Would change the plan: the slowness only on one machine.
  **Approval covers** starting these two sessions within the existing grant, nothing outward."""

ANSWER = '  A (10:09): "Ok, do the structure you proposed."'


def record(needs_user: str, qa: str, timeline: str = "", decisions: str = "", sessions: str = "[]") -> str:
    return f"""---
id: {TASK}
project: none
workflow: investigate
opened: {TODAY} 10:00
not_before:
due:
waiting_on:
needs_user: {needs_user}
closed:
outcome:
sessions: {sessions}
source: the user
---
## Asked
Find out why imports are slow on large files. Show me how you'd split it first.
## Done when
Findings and a recommendation backed by checked evidence.
## Timeline
{timeline}
## Questions and answers
{qa}
## Decisions
{decisions}
## Outcome
## Follow-ups
"""


class PreviewRecordTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self._tmp.name) / "local"
        self.folder = self.vault / "work" / TASK
        self.folder.mkdir(parents=True)
        self.path = self.folder / f"{TASK}.md"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def check(self, *extra: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [str(CHECK_VAULT), "--vault", str(self.vault), "--record", str(self.path), *extra],
            text=True,
            capture_output=True,
        )

    def needs_user(self) -> str:
        proc = subprocess.run(
            [str(OPEN_TASKS), "--needs-user", str(self.vault / "work")], text=True, capture_output=True
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout

    def test_waiting_preview_is_listed_and_clean(self) -> None:
        self.path.write_text(record(f'"{TODAY} 10:02 — Approve delegation preview"', PREVIEW_Q))
        proc = self.check()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn("WARN", proc.stdout)
        self.assertIn(TASK, self.needs_user())

    def test_answered_preview_with_launches_is_clean_and_unlisted(self) -> None:
        timeline = (
            f"- 10:00 opened\n"
            f"- 10:11 lead launched (lead, address t5, harness-a, model-x, high, report-lead.md)\n"
        )
        decisions = '- Dispatch as the preview of 10:02 shows, because "Ok, do the structure you proposed."'
        self.path.write_text(
            record("", PREVIEW_Q + "\n" + ANSWER, timeline, decisions, sessions='["claude:abc"]')
        )
        proc = self.check("--launched", "lead")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn("WARN", proc.stdout)
        self.assertNotIn(TASK, self.needs_user())

    def test_revised_preview_waits_as_the_latest_question(self) -> None:
        revised = PREVIEW_Q.replace("10:02 Q:", "10:10 Q:").replace("model-y, medium", "model-x, high")
        qa = PREVIEW_Q + '\n  A (10:08): "Put the trace worker on model-x."\n' + revised
        self.path.write_text(record(f'"{TODAY} 10:10 — Approve delegation preview"', qa))
        proc = self.check()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn("WARN", proc.stdout)
        self.assertIn(TASK, self.needs_user())

    def test_cancelled_preview_closes_clean(self) -> None:
        body = record("", PREVIEW_Q + '\n  A (10:06): "Cancel that, I will look myself."')
        body = body.replace("closed:\noutcome:", f"closed: {TODAY} 10:07\noutcome: dropped")
        self.path.write_text(body)
        proc = self.check()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn("unanswered-question", proc.stdout)
        self.assertNotIn(TASK, self.needs_user())

    def test_cue_cleared_without_answer_is_flagged(self) -> None:
        self.path.write_text(record("", PREVIEW_Q))
        proc = self.check()
        self.assertIn("unanswered-question", proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
