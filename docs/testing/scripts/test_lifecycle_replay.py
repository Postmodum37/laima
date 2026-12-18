"""A task's life replayed through the real scripts, in the order sessions run them.

Each test drives log-event, check-vault, primary-address and open-tasks on a throwaway vault, feeds them lines in
the shapes sessions write (the wrong shapes seen in use included), and checks the whole vault before and after each
step: a reader changes no byte, a writer adds only its own lines and loses, truncates or replaces nothing, every
published handoff is surfaced until its file name is recorded and never after, and nothing open drops out of the
listings. The edits a session makes by hand (a question, a cue, closing) are made here as plain text edits.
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

REPO_ROOT = Path(__file__).resolve().parents[3]
WRAP_UP = REPO_ROOT / ".agents" / "skills" / "wrap-up"
LOG_EVENT = WRAP_UP / "scripts" / "log-event"
CHECK_VAULT = WRAP_UP / "scripts" / "check-vault"
OPEN_TASKS = WRAP_UP / "scripts" / "open-tasks"
PRIMARY_ADDRESS = REPO_ROOT / ".agents" / "skills" / "launch" / "scripts" / "primary-address"

TODAY = date.today().isoformat()
YESTERDAY = (date.today() - timedelta(days=1)).isoformat()
TOMORROW = (date.today() + timedelta(days=1)).isoformat()
TASK = f"{TODAY}-tally-docs"
ROUTE_A = "wait:herdr:t1"
ROUTE_B = "wait:herdr:t9"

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
    blocks = re.findall(r"```sh\n\s*(sh -c .*?)\n\s*```", (WRAP_UP / "SKILL.md").read_text(encoding="utf-8"), re.S)
    folder = [b for b in blocks if "mv --" in b]
    assert len(folder) == 1, blocks
    return folder[0].replace('"$src"', '"$1"').replace('"$dst"', '"$2"')


def snapshot(root: Path) -> Dict[str, bytes]:
    """Every file under root, dotfiles and unfinished writes included, by relative path."""
    files: Dict[str, bytes] = {}
    for dirpath, _, names in os.walk(root):
        for name in names:
            path = Path(dirpath) / name
            files[str(path.relative_to(root))] = b"L" + os.readlink(path).encode() if path.is_symlink() \
                else path.read_bytes()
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

    # -- running the scripts ------------------------------------------------------------------------------------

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

    def pending(self) -> List[str]:
        done = self.read([sys.executable, str(PRIMARY_ADDRESS), "pending", "--vault", str(self.vault)])
        self.case.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout.replace(str(self.folder) + "/", "").splitlines()

    def wake(self, message: Path) -> subprocess.CompletedProcess:
        return self.read([sys.executable, str(PRIMARY_ADDRESS), "wake", "--vault", str(self.vault), str(message)])

    def route(self, *args: str) -> subprocess.CompletedProcess:
        return self._run([sys.executable, str(PRIMARY_ADDRESS), *args[:1], "--vault", str(self.vault), *args[1:]],
                         "09:00")

    def open_tasks(self, *args: str) -> List[str]:
        done = self.read([str(OPEN_TASKS), *args, str(self.work)])
        self.case.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout.splitlines()

    def listed(self, *args: str) -> int:
        """How many lines of open-tasks name this task: an open task is listed exactly once."""
        return sum(TASK in line for line in self.open_tasks(*args))

    def log_event(self, clock: str, *args: str, timeline: Optional[str] = None) -> str:
        """log-event as a session runs it: the log gains its one line, the record (with --timeline) its one
        Timeline line, and no other file changes."""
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
        self.case.assertEqual(after[log][len(old_log):], start + done.stdout.encode(),
                              "the log gained other than its line")
        if timeline is not None:
            self.case.assertTrue(lines_kept_in_order(before[rec], after[rec]), "the record lost or moved a line")
            self.case.assertEqual(len(after[rec].splitlines()), len(before[rec].splitlines()) + 1)
            timeline_lines = after[rec].decode().split("## Timeline\n", 1)[1].split("\n## ", 1)[0].splitlines()
            self.case.assertEqual(timeline_lines[-1], f"- {clock} {timeline}", "the line went elsewhere")
        return done.stdout.strip()

    # -- what sessions write by hand ----------------------------------------------------------------------------

    def open_record(self, text: str = RECORD) -> None:
        """local/work/AGENTS.md: mkdir the folder, then create the record exclusively."""
        self.folder.mkdir()
        with open(self.record, "x", encoding="utf-8") as f:
            f.write(text)

    def edit_record(self, old: str, new: str) -> None:
        text = self.record.read_text(encoding="utf-8")
        self.case.assertEqual(text.count(old), 1, old)
        self.record.write_text(text.replace(old, new), encoding="utf-8")

    def publish(self, slug: str, n: int, status: str, body: str = "Synthetic.") -> Path:
        """The worker's two steps from launch § Publish a handoff: the .tmp, then the brief's guarded mv."""
        tmp = self.folder / f"message-{slug}-r{n}.md.tmp"
        tmp.write_text(f"[report {TASK} {slug}] {status}\n{body}\nEvidence: report-{slug}.md\nNeeds: nothing\n",
                       encoding="utf-8")
        final = self.folder / f"message-{slug}-r{n}.md"
        mv = subprocess.run(["/bin/sh", "-c", f"[ ! -e '{final}' ] && mv '{tmp}' '{final}'"])
        self.case.assertEqual(mv.returncode, 0)
        return final

    def launch_line(self, slug: str, address: str, session: str) -> str:
        return (f"{slug} launched (worker, address {address}, {session}, opus, high, report recipient "
                f"primary-address, report {self.folder}/report-{slug}.md, messages "
                f"{self.folder}/message-{slug}-r<n>.md)")


class TaskLifeReplay(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.v = Vault(self, Path(tmp.name))

    def test_a_task_from_open_to_archive_across_a_primary_rollover(self) -> None:
        v = self.v
        self.assertEqual(v.route("set", ROUTE_A, "--expect", "none").returncode, 0)

        # Open: the record exclusively, then its opened event.
        v.open_record()
        v.log_event("09:00", "opened", "document the counter's flags", timeline="opened")
        self.assertEqual(v.check_vault("--record", str(v.record)).returncode, 0)
        self.assertEqual(v.listed(), 1)

        # Launch (step 5): brief, record line, log, session id, then the gate.
        (v.folder / "brief-work.md").write_text("Brief.\n", encoding="utf-8")
        v.log_event("09:10", "launched", "worker on the build row: opus high", "--session", "worker claude:w1",
                    timeline=v.launch_line("work", "t5", "claude:w1"))
        v.edit_record("sessions: []", 'sessions: ["claude:w1"]')
        gate = v.check_vault("--record", str(v.record), "--launched", "work")
        self.assertEqual(gate.returncode, 0, gate.stdout)
        self.assertEqual(v.pending(), [f"next {TASK} work message-work-r1.md"])

        # The worker writes its report and an unfinished message; Primary sees it as unpublished, not as a head.
        (v.folder / "report-work.md").write_text("# Report\n\nr1: built.\n", encoding="utf-8")
        tmp = v.folder / "message-work-r1.md.tmp"
        tmp.write_text("[report", encoding="utf-8")
        self.assertEqual(v.pending(), [f"unpublished {TASK} message-work-r1.md.tmp",
                                       f"next {TASK} work message-work-r1.md"])
        tmp.unlink()
        r1 = v.publish("work", 1, "done")
        woke = v.wake(r1)
        self.assertEqual(woke.returncode, 0, woke.stdout + woke.stderr)
        self.assertIn(ROUTE_A, woke.stdout)
        self.assertEqual(v.pending(), [f"new {TASK} work r1 message-work-r1.md",
                                       f"next {TASK} work message-work-r2.md"])

        # Primary A collects r1 and holds the worker for review: the head is surfaced no more.
        v.log_event("10:00", "handed-off", "build verified: README and tests", "--session", "worker claude:w1",
                    "--disposition", "held t5 until review",
                    timeline="message-work-r1.md received: build verified; held t5 until review")
        self.assertEqual(v.pending(), [f"next {TASK} work message-work-r2.md"])
        self.assertEqual(v.wake(r1).returncode, 0)  # a late duplicate wake
        self.assertEqual(v.pending(), [f"next {TASK} work message-work-r2.md"])

        # The worker asks a question while Primary A is gone; Primary B takes the route and finds it once.
        r2 = v.publish("work", 2, "question", "Rename --words to --count?")
        self.assertEqual(v.route("set", ROUTE_B, "--expect", ROUTE_A).returncode, 0)
        self.assertEqual(v.route("check", ROUTE_A).returncode, 5, "the old Primary still believes it holds")
        self.assertEqual(v.pending(), [f"new {TASK} work r2 message-work-r2.md",
                                       f"next {TASK} work message-work-r3.md"])
        self.assertEqual(v.wake(r2).returncode, 0)
        self.assertEqual(v.listed("--needs-user"), 0)

        # Primary B asks the user: question and cue in one edit, then the asked event with the receipt.
        v.edit_record("## Questions and answers\n",
                      "## Questions and answers\n- 10:20 Q: Rename --words to --count?\n")
        v.edit_record("needs_user:\n", f'needs_user: "{TODAY} 10:20 - rename --words?"\n')
        v.log_event("10:20", "asked", "rename --words to --count?",
                    timeline="message-work-r2.md received: question relayed to the user")
        self.assertEqual(v.pending(), [f"next {TASK} work message-work-r3.md"])
        self.assertEqual(v.listed("--needs-user"), 1)

        # The answer: recorded verbatim, the cue cleared; the decision leaves the list and the task stays open.
        v.edit_record("- 10:20 Q: Rename --words to --count?\n",
                      '- 10:20 Q: Rename --words to --count?  A (10:40): "yes, keep --words as an alias"\n')
        v.edit_record(f'needs_user: "{TODAY} 10:20 - rename --words?"\n', "needs_user:\n")
        v.log_event("10:40", "answered", "rename approved with an alias", "--disposition", "held t5 until review")
        self.assertEqual(v.listed("--needs-user"), 0)
        self.assertEqual(v.listed(), 1)

        # A wait on the reviewer, looked at again tomorrow: still listed, not as a decision.
        v.edit_record("waiting_on:\n", "waiting_on: reviewer\n")
        v.edit_record("not_before:\n", f"not_before: {TOMORROW}\n")
        self.assertEqual(v.listed(), 1)
        self.assertEqual(v.listed("--needs-user"), 0)
        v.edit_record("waiting_on: reviewer\n", "waiting_on:\n")
        v.edit_record(f"not_before: {TOMORROW}\n", "not_before:\n")

        # r3 ends the work; the hold is released and the task finishes.
        v.publish("work", 3, "done", "Renamed, alias kept.")
        self.assertEqual(v.pending(), [f"new {TASK} work r3 message-work-r3.md",
                                       f"next {TASK} work message-work-r4.md"])
        v.log_event("11:00", "handed-off", "review passed: rename and alias", "--session", "worker claude:w1",
                    "--disposition", "released t5",
                    timeline="message-work-r3.md received: review passed; released t5")
        v.edit_record("closed:\n", f"closed: {TODAY} 11:05\n")
        v.edit_record("outcome:\n", "outcome: delivered\n")
        v.log_event("11:05", "finished", "delivered: README documents every flag", timeline="finished: delivered")
        self.assertEqual(v.check_vault("--record", str(v.record)).returncode, 0)
        self.assertEqual(v.pending(), [])
        self.assertEqual(v.listed(), 0)

        # A late correction after closing: surfaced as late, and archiving is blocked until it is read.
        r4 = v.publish("work", 4, "done", "Typo fixed in report.")
        self.assertIn("is closed", v.wake(r4).stdout)
        self.assertEqual(v.pending(), [f"late {TASK} work r4 message-work-r4.md"])
        blocked = v.check_vault()
        self.assertEqual(blocked.returncode, 1, blocked.stdout)
        self.assertIn("unread-handoff", blocked.stdout)
        self.assertIn("message-work-r4.md", blocked.stdout)
        v.edit_record("## Decisions\n", "- 11:30 message-work-r4.md read after closing: typo fix, outcome kept\n"
                                        "## Decisions\n")
        self.assertEqual(v.pending(), [])
        ready = v.check_vault()
        self.assertEqual(ready.returncode, 0, ready.stdout)
        self.assertIn("needs-archive", ready.stdout)

        # wrap-up step 4: the folder moves whole, and the vault checks clean with the archive included.
        before = snapshot(v.folder)
        month = v.work / "archive" / TODAY[:7]
        month.mkdir()
        dst = month / TASK
        moved = subprocess.run(["/bin/sh", "-c", archive_folder_command(), "x", str(v.folder), str(dst)],
                               text=True, capture_output=True)
        self.assertEqual(moved.returncode, 0, moved.stderr)
        self.assertFalse(v.folder.exists())
        self.assertEqual(snapshot(dst), before, "the archive is not the folder as it was")
        final = v.check_vault("--include-archive", "--reconcile", "--strict")
        self.assertEqual(final.returncode, 0, final.stdout)
        self.assertEqual(v.pending(), [])
        self.assertEqual(v.listed(), 0)

    def test_a_worker_that_exits_without_publishing_is_recovered_before_archive(self) -> None:
        v = self.v
        v.open_record()
        v.log_event("09:00", "opened", "document the counter's flags", timeline="opened")
        (v.folder / "brief-work.md").write_text("Brief.\n", encoding="utf-8")
        v.log_event("09:10", "launched", "worker on the build row: opus high", "--session", "worker claude:w1",
                    timeline=v.launch_line("work", "t5", "claude:w1"))
        v.edit_record("sessions: []", 'sessions: ["claude:w1"]')
        # The session dies between writing its message and the guarded mv.
        (v.folder / "report-work.md").write_text("# Report\n\nBlocked: the build fails.\n", encoding="utf-8")
        unfinished = v.folder / "message-work-r1.md.tmp"
        unfinished.write_text(f"[report {TASK} work] blocked\nThe build fails.\n", encoding="utf-8")
        self.assertEqual(v.pending(), [f"unpublished {TASK} message-work-r1.md.tmp",
                                       f"next {TASK} work message-work-r1.md"])
        v.log_event("10:00", "failed", "worker exited without publishing; report read", timeline="work exited: "
                    "silent; report-work.md read, message-work-r1.md.tmp unpublished")
        v.edit_record("closed:\n", f"closed: {TODAY} 10:05\n")
        v.edit_record("outcome:\n", "outcome: failed\n")
        v.log_event("10:05", "finished", "failed: the build fails", timeline="finished: failed")

        # Closed with the unfinished write still there: the vault check fails and the archive refuses, touching
        # nothing.
        held = v.check_vault()
        self.assertEqual(held.returncode, 1, held.stdout)
        self.assertIn("message-work-r1.md.tmp", held.stdout)
        month = v.work / "archive" / TODAY[:7]
        month.mkdir()
        before = snapshot(v.vault)
        refused = subprocess.run(["/bin/sh", "-c", archive_folder_command(), "x", str(v.folder), str(month / TASK)],
                                 text=True, capture_output=True)
        self.assertNotEqual(refused.returncode, 0)
        self.assertEqual(snapshot(v.vault), before, "a refused archive changed the vault")

        # local/work/AGENTS.md § Unfinished writes: copy what it holds into the record, marked, then delete it.
        v.edit_record("## Outcome\n", "## Outcome\nUnpublished message-work-r1.md.tmp held: \"blocked: The build "
                                      "fails.\"\n")
        unfinished.unlink()
        self.assertEqual(v.pending(), [])
        before = snapshot(v.folder)
        moved = subprocess.run(["/bin/sh", "-c", archive_folder_command(), "x", str(v.folder), str(month / TASK)],
                               text=True, capture_output=True)
        self.assertEqual(moved.returncode, 0, moved.stderr)
        self.assertEqual(snapshot(month / TASK), before)
        final = v.check_vault("--include-archive", "--reconcile", "--strict")
        self.assertEqual(final.returncode, 0, final.stdout)


class LaunchLineShapes(unittest.TestCase):
    """Launch step 5's gate against the launch lines sessions have written. Whatever the gate passes, pending must
    read: a passed line whose first handoff pending cannot surface is the silent loss the gate exists to stop."""

    def shapes(self, folder: Path) -> Dict[str, tuple]:
        # name: (slug, Timeline line(s), expected gate exit)
        return {
            "observed: address first, no '<slug> launched'": (
                "work", f"- {TODAY} 09:10 t5 owner {ROUTE_A} claude:w1 claude --model opus {folder}/report-work.md "
                        f"{folder}/message-work-r<n>.md", 1),
            "observed: a bare 'launched'": ("work", "- 09:10 launched", 1),
            "observed: a colon for the parenthesis": (
                "work", f"- {TODAY} 09:10 work launched: t5 owner {ROUTE_A} claude:w1, report report-work.md, "
                        f"messages {folder}/message-work-r<n>.md", 0),
            "an older line: the role word, naming one stem": (
                "work-api", f"- 09:10 worker launched (claude:w1, address t5, report report-work-api.md, messages "
                            f"message-work-api-r<n>.md)", 0),
            "launch form": ("work", f"- 09:10 work launched (worker, address t5, claude:w1, report "
                                    f"{folder}/report-work.md, messages {folder}/message-work-r<n>.md)", 0),
            "launch form, dated and wrapped": (
                "work", f"- {TODAY} 09:10 work launched (worker, address t5, claude:w1, opus, high,\n"
                        f"  report {folder}/report-work.md,\n  messages {folder}/message-work-r<n>.md)", 0),
            "a resume under its own stem": (
                "work-2", f"- 09:10 work-2 resumed (claude:w1 from report-work.md, brief {folder}/brief-work-2.md, "
                          f"messages message-work-2-rN.md)", 0),
        }

    def test_every_line_the_gate_passes_lets_pending_surface_the_first_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            for name, (slug, line, expected) in self.shapes(Path(td) / "local" / "work" / TASK).items():
                with self.subTest(shape=name), tempfile.TemporaryDirectory() as one:
                    v = Vault(self, Path(one))
                    folder_text = str(v.folder)
                    v.open_record(RECORD.replace("## Timeline\n", f"## Timeline\n- 09:00 opened\n"
                                                 f"{line.replace(str(Path(td) / 'local' / 'work' / TASK), folder_text)}\n")
                                  .replace("sessions: []", 'sessions: ["claude:w1"]'))
                    (v.folder / f"brief-{slug}.md").write_text("Brief.\n", encoding="utf-8")
                    gate = v.check_vault("--record", str(v.record), "--launched", slug)
                    v.publish(slug, 1, "done")
                    surfaced = [p for p in v.pending() if p.startswith(f"new {TASK} {slug} r1 ")]
                    if gate.returncode == 0:
                        self.assertEqual(len(surfaced), 1, f"the gate passed but pending cannot read: {line}")
                    else:
                        self.assertIn("undeclared-launch", gate.stdout)
                    self.assertEqual(gate.returncode, expected, gate.stdout)


if __name__ == "__main__":
    unittest.main()
