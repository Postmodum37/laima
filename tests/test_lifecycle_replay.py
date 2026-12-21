"""A task's life replayed through the real scripts, in the order sessions run them.

Each test drives log-event, check-vault and open-tasks on a throwaway vault and checks the whole vault before and
after each step: a reader changes no byte, a writer adds only its own lines and loses, truncates or replaces nothing,
and nothing open drops out of the listings. Hand edits (a question, a cue, closing) are made as plain text edits.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
WRAP_UP = REPO_ROOT / ".agents" / "skills" / "wrap-up"
LOG_EVENT = WRAP_UP / "scripts" / "log-event"
CHECK_VAULT = WRAP_UP / "scripts" / "check-vault"
OPEN_TASKS = WRAP_UP / "scripts" / "open-tasks"

TODAY = date.today().isoformat()
TOMORROW = (date.today() + timedelta(days=1)).isoformat()
TASK = f"{TODAY}-tally-docs"

RECORD = f"""---
id: {TASK}
project: tallyfile
workflow: build
opened: {TODAY} 09:00
not_before:
due:
waiting_on:
needs_user:
closed:
outcome:
branch: docs-usage
pr:
worktree:
sessions: []
source: the user
---
## Asked
Document the counter's flags.
## Done when
The README lists every flag and the tests pass.
## Timeline
## Questions and answers
## Decisions
## Outcome
## Follow-ups
"""


def archive_folder_command() -> str:
    """The folder archive command exactly as wrap-up step 4 gives it."""
    blocks = re.findall(r"```sh\n\s*(test ! -e .*?mv -- .*?)\n\s*```", (WRAP_UP / "SKILL.md").read_text(encoding="utf-8"), re.S)
    assert len(blocks) == 1, blocks
    return 'src="$1"; dst="$2"; ' + blocks[0]


def snapshot(root: Path) -> Dict[str, bytes]:
    """Every file under root, dotfiles and unfinished writes included, by relative path."""
    files: Dict[str, bytes] = {}
    for dirpath, _, names in os.walk(root):
        for name in names:
            path = Path(dirpath) / name
            files[str(path.relative_to(root))] = (
                b"L" + os.readlink(path).encode() if path.is_symlink() else path.read_bytes()
            )
    return files


def lines_kept_in_order(old: bytes, new: bytes) -> bool:
    """Every line of old is in new, in the same order: nothing lost, rewritten or reordered."""
    it = iter(new.splitlines())
    return all(any(line == other for other in it) for line in old.splitlines())


class Vault:
    """A throwaway vault and the scripts a session runs on it, each run checked against the vault's state."""

    def __init__(self, case: unittest.TestCase, root: Path) -> None:
        self.case = case
        self.root = root
        self.vault = root / "local"
        self.work = self.vault / "work"
        self.folder = self.work / TASK
        self.record = self.folder / f"{TASK}.md"
        self.log = self.vault / "Laima" / "log" / f"{TODAY}.md"
        (self.work / "archive").mkdir(parents=True)
        (self.vault / "Laima" / "log").mkdir(parents=True)
        (self.vault / "Laima" / "index.md").write_text("# Index\n\nSynthetic vault.\n", encoding="utf-8")

    def _run(self, argv: List[str], clock: str) -> subprocess.CompletedProcess:
        env = dict(os.environ, LAIMA_CLOCK_NOW=f"{TODAY} {clock}")
        return subprocess.run(argv, text=True, capture_output=True, env=env)

    def read(self, argv: List[str], clock: str = "18:00") -> subprocess.CompletedProcess:
        """A reader: whatever it prints, the vault keeps every byte."""
        before = snapshot(self.vault)
        done = self._run(argv, clock)
        self.case.assertEqual(snapshot(self.vault), before, f"{argv[1:3]} changed the vault")
        return done

    def check_vault(self, *args: str) -> subprocess.CompletedProcess:
        return self.read([sys.executable, str(CHECK_VAULT), "--vault", str(self.vault), *args])

    def open_tasks(self, *args: str) -> List[str]:
        done = self.read([str(OPEN_TASKS), *args, str(self.work)])
        self.case.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout.splitlines()

    def listed(self, *args: str) -> int:
        """How many lines of open-tasks name this task: an open task is listed exactly once."""
        return sum(TASK in line for line in self.open_tasks(*args))

    def log_event(self, clock: str, *args: str, timeline: Optional[str] = None) -> str:
        """log-event as a session runs it: the log gains one line, the record (with --timeline) one Timeline line."""
        before = snapshot(self.vault)
        argv = [sys.executable, str(LOG_EVENT), TASK, *args, "--vault", str(self.vault)]
        if timeline is not None:
            argv += ["--timeline", timeline]
        done = self._run(argv, clock)
        self.case.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        after = snapshot(self.vault)
        log, rec = str(self.log.relative_to(self.vault)), str(self.record.relative_to(self.vault))
        grown = {log} | ({rec} if timeline is not None else set())
        self.case.assertEqual(set(after), set(before) | {log}, "log-event added or lost a file")
        for name in set(before) - grown:
            self.case.assertEqual(after[name], before[name], f"log-event changed {name}")
        old_log = before.get(log, b"")
        self.case.assertTrue(after[log].startswith(old_log), "log-event rewrote earlier log lines")
        start = b"" if old_log else f"# {TODAY}\n\n".encode()
        self.case.assertEqual(after[log][len(old_log) :], start + done.stdout.encode(), "the log gained other than its line")
        if timeline is not None:
            self.case.assertTrue(lines_kept_in_order(before[rec], after[rec]), "the record lost or moved a line")
            self.case.assertEqual(len(after[rec].splitlines()), len(before[rec].splitlines()) + 1)
            timeline_lines = after[rec].decode().split("## Timeline\n", 1)[1].split("\n## ", 1)[0].splitlines()
            self.case.assertEqual(timeline_lines[-1], f"- {clock} {timeline}", "the line went elsewhere")
        return done.stdout.strip()

    def open_record(self, text: str = RECORD) -> None:
        self.folder.mkdir()
        with open(self.record, "x", encoding="utf-8") as f:
            f.write(text)

    def edit_record(self, old: str, new: str) -> None:
        text = self.record.read_text(encoding="utf-8")
        self.case.assertEqual(text.count(old), 1, old)
        self.record.write_text(text.replace(old, new), encoding="utf-8")


class TaskLifeReplay(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.v = Vault(self, Path(tmp.name))

    def test_a_task_from_open_to_archive(self) -> None:
        v = self.v
        v.open_record()
        v.log_event("09:00", "opened", "document the counter's flags", timeline="opened")
        self.assertEqual(v.check_vault("--record", str(v.record)).returncode, 0)
        self.assertEqual(v.listed(), 1)

        # Launch: brief, record line, log, session id, check-vault --record.
        (v.folder / "brief-work.md").write_text("Brief.\n", encoding="utf-8")
        v.log_event(
            "09:10",
            "launched",
            "worker on the build row: opus high",
            "--session",
            "worker claude:w1",
            timeline=f"work launched (worker, t5, claude:w1, opus, high, {v.folder}, report-work.md)",
        )
        v.edit_record("sessions: []", 'sessions: ["claude:w1"]')
        gate = v.check_vault("--record", str(v.record))
        self.assertEqual(gate.returncode, 0, gate.stdout)

        # Worker writes its report; Primary verifies and logs handed-off.
        (v.folder / "report-work.md").write_text("# Report\n\nBuilt README and tests.\n", encoding="utf-8")
        v.log_event(
            "10:00",
            "handed-off",
            "build verified: README and tests; held t5 until review",
            "--session",
            "worker claude:w1",
            "--evidence",
            "report-work.md",
            timeline="report-work.md verified; held t5 until review",
        )

        # Ask user a question: question and cue in one edit, then asked event.
        v.edit_record("## Questions and answers\n", "## Questions and answers\n- 10:20 Q: Rename --words to --count?\n")
        v.edit_record("needs_user:\n", f'needs_user: "{TODAY} 10:20 - rename --words?"\n')
        v.log_event("10:20", "asked", "rename --words to --count?", timeline="question relayed to the user")
        self.assertEqual(v.listed("--needs-user"), 1)
        orient = "\n".join(v.open_tasks("--orient"))
        self.assertIn(f"## Waiting on you\n{TASK}", orient)
        self.assertIn("rename --words to --count?", orient)

        # User answers: record verbatim, clear cue; leaves --needs-user while task stays open.
        v.edit_record(
            "- 10:20 Q: Rename --words to --count?\n",
            '- 10:20 Q: Rename --words to --count?  A (10:40): "yes, keep --words as an alias"\n',
        )
        v.edit_record(f'needs_user: "{TODAY} 10:20 - rename --words?"\n', "needs_user:\n")
        v.log_event("10:40", "answered", "rename approved with an alias")
        self.assertEqual(v.listed("--needs-user"), 0)
        self.assertEqual(v.listed(), 1)

        # Wait on reviewer until tomorrow with nothing left to ask: listed in open-tasks, not in --needs-user.
        v.edit_record("waiting_on:\n", "waiting_on: reviewer\n")
        v.edit_record("not_before:\n", f"not_before: {TOMORROW}\n")
        self.assertEqual(v.listed(), 1)
        self.assertEqual(v.listed("--needs-user"), 0)
        v.edit_record("waiting_on: reviewer\n", "waiting_on:\n")
        v.edit_record(f"not_before: {TOMORROW}\n", "not_before:\n")

        # Worker finishes follow-up; release worker and close task.
        v.log_event(
            "11:00",
            "handed-off",
            "review passed: rename and alias; released t5",
            "--session",
            "worker claude:w1",
            timeline="review passed; released t5",
        )
        v.edit_record("closed:\n", f"closed: {TODAY} 11:05\n")
        v.edit_record("outcome:\n", "outcome: delivered\n")
        v.log_event("11:05", "finished", "delivered: README documents every flag", timeline="finished: delivered")
        self.assertEqual(v.check_vault("--record", str(v.record)).returncode, 0)
        self.assertEqual(v.listed(), 0)

        ready = v.check_vault()
        self.assertEqual(ready.returncode, 0, ready.stdout)
        self.assertIn("needs-archive", ready.stdout)

        # wrap-up step 4: move folder whole (refuses existing target), then check clean with archive.
        before = snapshot(v.folder)
        month = v.work / "archive" / TODAY[:7]
        month.mkdir()
        dst = month / TASK
        (month / f"{TASK}.md").write_text("collision\n", encoding="utf-8")
        refused = subprocess.run(["/bin/sh", "-c", archive_folder_command(), "x", str(v.folder), str(dst)], text=True, capture_output=True)
        self.assertNotEqual(refused.returncode, 0)
        self.assertTrue(v.folder.exists())
        (month / f"{TASK}.md").unlink()
        moved = subprocess.run(["/bin/sh", "-c", archive_folder_command(), "x", str(v.folder), str(dst)], text=True, capture_output=True)
        self.assertEqual(moved.returncode, 0, moved.stderr)
        self.assertFalse(v.folder.exists())
        self.assertEqual(snapshot(dst), before, "the archive is not the folder as it was")
        final = v.check_vault("--include-archive", "--strict")
        self.assertEqual(final.returncode, 0, final.stdout)
        self.assertEqual(v.listed(), 0)

    def test_a_worker_that_leaves_an_unfinished_write_is_recovered_before_archive(self) -> None:
        v = self.v
        v.open_record()
        v.log_event("09:00", "opened", "document the counter's flags", timeline="opened")
        (v.folder / "brief-work.md").write_text("Brief.\n", encoding="utf-8")
        v.log_event(
            "09:10",
            "launched",
            "worker on the build row: opus high",
            "--session",
            "worker claude:w1",
            timeline=f"work launched (worker, t5, claude:w1, report-work.md)",
        )
        v.edit_record("sessions: []", 'sessions: ["claude:w1"]')
        (v.folder / "report-work.md").write_text("# Report\n\nBlocked: the build fails.\n", encoding="utf-8")
        unfinished = v.folder / "report-work.md.tmp"
        unfinished.write_text("Blocked: build fails.\n", encoding="utf-8")
        v.log_event(
            "10:00",
            "failed",
            "worker exited silently; report read",
            timeline="work exited: silent; report-work.md read, report-work.md.tmp unfinished",
        )
        v.edit_record("closed:\n", f"closed: {TODAY} 10:05\n")
        v.edit_record("outcome:\n", "outcome: failed\n")
        v.log_event("10:05", "finished", "failed: the build fails", timeline="finished: failed")

        # Closed with unfinished write: wrap-up step 3 (check-vault) blocks archiving until settled.
        held = v.check_vault("--include-archive")
        self.assertEqual(held.returncode, 1, held.stdout)
        self.assertIn("report-work.md.tmp", held.stdout)

        # Salvage into the record and remove the temp file, then check-vault clears and archive succeeds.
        v.edit_record("## Outcome\n", '## Outcome\nUnfinished report-work.md.tmp held: "Blocked: build fails."\n')
        unfinished.unlink()
        month = v.work / "archive" / TODAY[:7]
        month.mkdir()
        before = snapshot(v.folder)
        moved = subprocess.run(["/bin/sh", "-c", archive_folder_command(), "x", str(v.folder), str(month / TASK)], text=True, capture_output=True)
        self.assertEqual(moved.returncode, 0, moved.stderr)
        self.assertEqual(snapshot(month / TASK), before)
        final = v.check_vault("--include-archive", "--strict")
        self.assertEqual(final.returncode, 0, final.stdout)


if __name__ == "__main__":
    unittest.main()
