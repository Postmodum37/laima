"""Task folders (local/work/<id>/<id>.md) beside older flat records, across every reader and writer."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_check_vault import _make_clean_vault, _run_vault  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts"
OPEN_TASKS = SCRIPTS / "open-tasks"
LOG_EVENT = SCRIPTS / "log-event"
WRAP_UP = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "SKILL.md"
SET_UP = REPO_ROOT / ".agents" / "skills" / "set-up" / "SKILL.md"
WORK_GUIDE = REPO_ROOT / "local" / "work" / "AGENTS.md"
MAKE_FIXTURE = REPO_ROOT / "docs" / "testing" / "make-fixture"
LAIMA_EVAL = REPO_ROOT / "docs" / "testing" / "laima-eval"
FIXED_NOW = "2026-12-03 18:05"


def to_folder(work: Path, task: str) -> Path:
    """Move a flat record into its task folder and give it sibling files."""
    folder = work / task
    folder.mkdir()
    (work / f"{task}.md").rename(folder / f"{task}.md")
    (folder / "brief-worker.md").write_text("---\nid: not-a-record\nclosed:\n---\n", encoding="utf-8")
    (folder / "report-worker.md").write_text("# Report\n", encoding="utf-8")
    (folder / "message-worker-r1.md").write_text("[report] done\n", encoding="utf-8")
    (folder / "plan.md").write_text("# Plan\n", encoding="utf-8")
    return folder / f"{task}.md"


def open_tasks(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(OPEN_TASKS), *args], text=True, capture_output=True)


def log_event(vault: Path, *args: str) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["LAIMA_CLOCK_NOW"] = FIXED_NOW
    return subprocess.run(
        [sys.executable, str(LOG_EVENT), *args, "--vault", str(vault)], text=True, capture_output=True, env=env
    )


def archive_commands() -> tuple:
    """The folder and flat archive commands, as wrap-up step 4 gives them."""
    blocks = re.findall(r"```sh\n\s*(sh -c .*?)\n\s*```", WRAP_UP.read_text(encoding="utf-8"), re.S)
    folder = [b for b in blocks if "mv --" in b]
    flat = [b for b in blocks if "ln " in b]
    assert len(folder) == 1 and len(flat) == 1, blocks
    return folder[0], flat[0]


def staged_copy_command() -> str:
    """The staged-copies command, as local/work/AGENTS.md § The task folder gives it."""
    blocks = re.findall(r"```sh\n\s*(sh -c .*? copy .*?)\n\s*```", WORK_GUIDE.read_text(encoding="utf-8"), re.S)
    assert len(blocks) == 1, blocks
    return blocks[0]


def run_staged_copy(src, dst) -> subprocess.CompletedProcess:
    command = staged_copy_command().replace('"$staged"', '"$1"').replace('"$dst"', '"$2"')
    return subprocess.run(["/bin/sh", "-c", command, "x", str(src), str(dst)], text=True, capture_output=True)


def close_record(rec: Path, day: str = "2026-12-03 17:00") -> None:
    text = rec.read_bytes()
    text = re.sub(rb"(?m)^closed:[^\r\n]*", b"closed: " + day.encode(), text)
    text = re.sub(rb"(?m)^outcome:[^\r\n]*", b"outcome: answered", text)
    rec.write_bytes(text)


def core_update_gitignore_patterns() -> list:
    """What set-up § After a core update adds to an existing vault's local/.gitignore, from any line there naming it."""
    section = SET_UP.read_text(encoding="utf-8").split("\n## After a core update\n", 1)[1].split("\n## ", 1)[0]
    lines = [line for line in section.splitlines() if "`local/.gitignore`" in line]
    assert lines, "set-up § After a core update no longer brings local/.gitignore up to date"
    return [p for line in lines for p in re.findall(r"`([^`]+)`", line) if p != "local/.gitignore"]


def run_archive(command: str, src, dst) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["/bin/sh", "-c", command.replace('"$src"', '"$1"').replace('"$dst"', '"$2"'), "x", str(src), str(dst)],
        text=True,
        capture_output=True,
    )


class OpenTasksFolderTests(unittest.TestCase):
    def test_lists_folder_and_flat_records_and_ignores_siblings(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            to_folder(root / "work", "2026-12-03-active")
            res = open_tasks(str(root / "work"))
            self.assertEqual(res.returncode, 0, res.stderr)
            names = [line.split()[1] for line in res.stdout.splitlines()]
            self.assertEqual(sorted(names), ["2026-12-01-later", "2026-12-02-parked", "2026-12-03-active"])
            self.assertNotIn("not-a-record", res.stdout)
            self.assertNotIn("brief", res.stdout)

    def test_needs_user_reads_folder_record(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            rec = to_folder(root / "work", "2026-12-03-active")
            rec.write_bytes(rec.read_bytes().replace(b"needs_user:\r\n", b'needs_user: "2026-12-03 11:00 - pick"\r\n'))
            res = open_tasks("--needs-user", str(root / "work"))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stdout.split(), ["2026-12-03-active"])

    def test_duplicate_missing_and_symlinked_folders_fail_loudly(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            work = root / "work"
            rec = to_folder(work, "2026-12-03-active")
            (work / "2026-12-03-active.md").write_bytes(rec.read_bytes())
            (work / "2026-12-04-empty").mkdir()
            elsewhere = root / "elsewhere" / "2026-12-04-link"
            elsewhere.mkdir(parents=True)
            (elsewhere / "2026-12-04-link.md").write_text("---\nid: 2026-12-04-link\nclosed:\n---\n", encoding="utf-8")
            (work / "2026-12-04-link").symlink_to(elsewhere)
            for args in ((), ("--needs-user",)):
                res = open_tasks(*args, str(work))
                self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
                self.assertIn("duplicate task id", res.stderr)
                self.assertIn("2026-12-04-empty/2026-12-04-empty.md", res.stderr)
                self.assertIn("2026-12-04-link/2026-12-04-link.md", res.stderr)
                self.assertNotIn("2026-12-04-link ", res.stdout)


class CheckVaultFolderTests(unittest.TestCase):
    def test_archived_flat_record_can_keep_its_evidence_folder(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            month = root / "work/archive/2026-11"
            evidence = month / "2026-11-29-done"
            evidence.mkdir()
            (evidence / "report-worker.md").write_text("Evidence only", encoding="utf-8")
            res = _run_vault(root, "--include-archive", "--reconcile")
            self.assertIn("OK (0 errors", res.stdout, res.stdout)
            (month / "2026-11-29-done.md").unlink()
            res = _run_vault(root, "--include-archive")
            self.assertIn("task-folder", res.stdout)

    def test_folder_records_and_folder_archive_pass_clean(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            to_folder(root / "work", "2026-12-03-active")
            month = root / "work/archive/2026-11"
            folder = month / "2026-11-29-done"
            folder.mkdir()
            (month / "2026-11-29-done.md").rename(folder / "2026-11-29-done.md")
            (folder / "report-worker.md").write_text("---\nid: x\n---\n", encoding="utf-8")
            res = _run_vault(root, "--include-archive", "--reconcile")
            self.assertIn("OK (0 errors", res.stdout, res.stdout)
            self.assertNotIn("2026-12-03-active", res.stdout)
            self.assertNotIn("task-folder", res.stdout)

    def test_folder_record_checks_run(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            rec = to_folder(root / "work", "2026-12-03-active")
            rec.write_bytes(rec.read_bytes().replace(b"id: 2026-12-03-active", b"id: 2026-12-03-other"))
            res = _run_vault(root)
            self.assertIn("work/2026-12-03-active/2026-12-03-active.md: id-mismatch", res.stdout)

    def test_layout_errors(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            work = root / "work"
            rec = to_folder(work, "2026-12-03-active")
            (work / "2026-12-03-active.md").write_bytes(rec.read_bytes())
            (work / "2026-12-04-orphan").mkdir()
            (work / "2026-12-04-orphan" / "report-worker.md").write_text("evidence\n", encoding="utf-8")
            target = root / "outside" / "2026-12-04-link"
            target.mkdir(parents=True)
            (work / "2026-12-04-link").symlink_to(target)
            for args in ((), ("--reconcile",)):
                res = _run_vault(root, *args)
                self.assertEqual(res.returncode, 1, res.stdout)
                self.assertEqual(res.stdout.count("duplicate-id"), 1, res.stdout)
                self.assertIn("work/2026-12-04-orphan: task-folder", res.stdout)
                self.assertIn("work/2026-12-04-link: task-folder — task folder is a symlink", res.stdout)
            self.assertTrue((work / "2026-12-04-orphan" / "report-worker.md").is_file())

    def test_closed_folder_needs_archive_and_archive_month(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            month = root / "work/archive/2026-10"
            folder = month / "2026-11-29-done"
            folder.mkdir(parents=True)
            (root / "work/archive/2026-11/2026-11-29-done.md").rename(folder / "2026-11-29-done.md")
            res = _run_vault(root, "--include-archive")
            self.assertIn("2026-11-29-done/2026-11-29-done.md: archive-month", res.stdout)
            # --record without --vault still knows a five-part archive path.
            res = _run_vault(None, "--record", str(folder / "2026-11-29-done.md"))
            self.assertIn("archive-month", res.stdout)

    def test_stale_staging_folder_for_closed_folder_record(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vault = root / "vault"
            _make_clean_vault(vault)
            month = vault / "work/archive/2026-11"
            (month / "2026-11-29-done").mkdir()
            (month / "2026-11-29-done.md").rename(month / "2026-11-29-done/2026-11-29-done.md")
            staging = root / "staging"
            (staging / "2026-11-29-done").mkdir(parents=True)
            res = _run_vault(vault, "--tasks-dir", str(staging))
            self.assertIn("stale-task-dir", res.stdout)


class LogEventFolderTests(unittest.TestCase):
    def test_timeline_goes_to_folder_record(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            rec = to_folder(root / "work", "2026-12-03-active")
            res = log_event(root, "2026-12-03-active", "answered", "picked", "--timeline", "answered: picked")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("18:05 answered: picked", rec.read_text(encoding="utf-8"))
            self.assertFalse((root / "work/2026-12-03-active.md").exists())

    def test_flat_record_still_written(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            res = log_event(root, "2026-12-03-active", "answered", "picked", "--timeline", "answered: picked")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("18:05 answered: picked", (root / "work/2026-12-03-active.md").read_text(encoding="utf-8"))

    def test_duplicate_and_symlinked_folder_write_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            work = root / "work"
            rec = to_folder(work, "2026-12-03-active")
            (work / "2026-12-03-active.md").write_bytes(rec.read_bytes())
            before = rec.read_bytes()
            res = log_event(root, "2026-12-03-active", "answered", "x", "--timeline", "answered: x")
            self.assertEqual(res.returncode, 1)
            self.assertIn("duplicate task id", res.stderr)
            self.assertEqual(rec.read_bytes(), before)
            (work / "2026-12-03-active.md").unlink()
            moved = root / "elsewhere"
            (work / "2026-12-03-active").rename(moved)
            (work / "2026-12-03-active").symlink_to(moved)
            res = log_event(root, "2026-12-03-active", "answered", "x", "--timeline", "answered: x")
            self.assertEqual(res.returncode, 1)
            self.assertIn("refusing symlink", res.stderr)
            self.assertEqual((moved / "2026-12-03-active.md").read_bytes(), before)
            self.assertFalse((root / "Laima/log/2026-12-03.md").read_text(encoding="utf-8").count("answered — x"))


class ArchiveCommandTests(unittest.TestCase):
    def setUp(self) -> None:
        self.folder_cmd, self.flat_cmd = archive_commands()
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        _make_clean_vault(self.root)
        self.work = self.root / "work"
        self.rec = to_folder(self.work, "2026-12-03-active")
        self.month = self.work / "archive/2026-12"
        self.month.mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_folder_moves_whole(self) -> None:
        src, dst = self.work / "2026-12-03-active", self.month / "2026-12-03-active"
        res = run_archive(self.folder_cmd, src, dst)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertFalse(src.exists())
        self.assertEqual(
            sorted(p.name for p in dst.iterdir()),
            ["2026-12-03-active.md", "brief-worker.md", "message-worker-r1.md", "plan.md", "report-worker.md"],
        )

    def test_existing_target_is_never_replaced(self) -> None:
        src, dst = self.work / "2026-12-03-active", self.month / "2026-12-03-active"
        for make in (lambda: dst.mkdir(), lambda: dst.write_text("history\n")):
            make()
            res = run_archive(self.folder_cmd, src, dst)
            self.assertNotEqual(res.returncode, 0)
            self.assertTrue(self.rec.is_file())
            self.assertFalse((dst / "2026-12-03-active").exists() if dst.is_dir() else False)
            dst.rmdir() if dst.is_dir() else dst.unlink()

    def test_refuses_symlink_missing_record_wrong_name_and_trailing_slash(self) -> None:
        src = self.work / "2026-12-03-active"
        link = self.work / "2026-12-05-link"
        link.symlink_to(src)
        cases = [
            (link, self.month / "2026-12-05-link"),
            (src, self.month / "2026-12-03-other"),
            (str(src) + "/", self.month / "2026-12-03-active"),
        ]
        empty = self.work / "2026-12-06-empty"
        empty.mkdir()
        cases.append((empty, self.month / "2026-12-06-empty"))
        for case_src, case_dst in cases:
            res = run_archive(self.folder_cmd, case_src, case_dst)
            self.assertNotEqual(res.returncode, 0, case_src)
            self.assertFalse(case_dst.exists(), case_dst)
        self.assertTrue(self.rec.is_file())

    def test_flat_command_still_archives_older_records(self) -> None:
        src, dst = self.work / "2026-12-02-parked.md", self.month / "2026-12-02-parked.md"
        res = run_archive(self.flat_cmd, src, dst)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(dst.is_file())
        self.assertFalse(src.exists())


class UnfinishedWriteTests(unittest.TestCase):
    """A message .tmp or log-event temp stays out of commits and archives; live writers are left alone."""

    def test_closed_folder_with_unfinished_write_is_an_error_open_one_is_not(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            work = root / "work"
            live = to_folder(work, "2026-12-03-active")
            (live.parent / "message-worker-r2.md.tmp").write_text("in flight\n", encoding="utf-8")
            res = _run_vault(root)
            self.assertNotIn("unfinished-write", res.stdout)
            close_record(live)
            for args in ((), ("--record", str(live))):
                res = _run_vault(root if not args else None, *args)
                self.assertEqual(res.returncode, 1, res.stdout)
                self.assertIn("unfinished-write — message-worker-r2.md.tmp", res.stdout)
            (live.parent / "message-worker-r2.md.tmp").unlink()
            (live.parent / ".2026-12-03-active.md.x1y2z3").write_text("half\n", encoding="utf-8")
            res = _run_vault(root)
            self.assertIn("unfinished-write — .2026-12-03-active.md.x1y2z3", res.stdout)

    def test_archived_folder_with_unfinished_write_is_an_error(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            month = root / "work/archive/2026-11"
            (month / "2026-11-29-done").mkdir()
            (month / "2026-11-29-done.md").rename(month / "2026-11-29-done/2026-11-29-done.md")
            (month / "2026-11-29-done/message-worker-r1.md.tmp").write_text("x\n", encoding="utf-8")
            res = _run_vault(root, "--include-archive")
            self.assertIn("2026-11-29-done/2026-11-29-done.md: unfinished-write", res.stdout)

    def test_archive_refuses_folder_with_unfinished_write_and_keeps_it(self) -> None:
        folder_cmd, _ = archive_commands()
        for name in ("message-worker-r2.md.tmp", ".2026-12-03-active.md.abc123"):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                _make_clean_vault(root)
                work = root / "work"
                rec = to_folder(work, "2026-12-03-active")
                (rec.parent / name).write_text("draft\n", encoding="utf-8")
                dst = work / "archive/2026-11/2026-12-03-active"
                res = run_archive(folder_cmd, rec.parent, dst)
                self.assertNotEqual(res.returncode, 0, name)
                self.assertFalse(dst.exists())
                self.assertEqual((rec.parent / name).read_text(encoding="utf-8"), "draft\n")

    def test_vault_gitignore_keeps_unfinished_writes_out_of_history(self) -> None:
        text = SET_UP.read_text(encoding="utf-8")
        seed = re.search(r"seed it with (.*?) so editor noise", text, re.S)
        self.assertIsNotNone(seed)
        # A new vault gets the seed; an existing one only what § After a core update adds.
        for name, patterns in (("seed", re.findall(r"`([^`]+)`", seed[1])), ("update", core_update_gitignore_patterns())):
            with self.subTest(gitignore=name), tempfile.TemporaryDirectory() as td:
                local = Path(td)
                subprocess.run(["git", "init", "-q", str(local)], check=True)
                (local / ".gitignore").write_text("\n".join(patterns) + "\n", encoding="utf-8")
                folder = local / "work/2026-12-03-active"
                folder.mkdir(parents=True)
                names = ["message-worker-r1.md.tmp", ".2026-12-03-active.md.a1b2c3", "report-worker.md",
                         "2026-12-03-active.md"]
                for n in names:
                    (folder / n).write_text("x\n", encoding="utf-8")
                res = subprocess.run(
                    ["git", "-C", str(local), "check-ignore", "--no-index",
                     *[f"work/2026-12-03-active/{n}" for n in names]],
                    text=True, capture_output=True,
                )
                ignored = sorted(Path(line).name for line in res.stdout.split())
                self.assertEqual(ignored, sorted(names[:2]))


class DiscoveryVisibilityTests(unittest.TestCase):
    """Dangling links, stray archived files, symlinked months and unreadable folders are never silently skipped."""

    def test_dangling_symlinks_are_errors_in_every_mode(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            work = root / "work"
            month = work / "archive/2026-11"
            (work / "2026-12-03-dangling-flat.md").symlink_to(root / "gone.md")
            (month / "2026-11-29-bad.md").symlink_to(root / "gone2.md")
            (work / "2026-12-03-dangling-dir").symlink_to(root / "gone-dir")
            (month / "2026-11-28-dangling-archdir").symlink_to(root / "gone-dir2")
            for args in (("--include-archive",), ("--include-archive", "--reconcile")):
                res = _run_vault(root, *args)
                self.assertEqual(res.returncode, 1, res.stdout)
                self.assertIn("work/2026-12-03-dangling-flat.md: incomplete-scan", res.stdout)
                self.assertIn("work/archive/2026-11/2026-11-29-bad.md: incomplete-scan", res.stdout)
                self.assertIn("work/2026-12-03-dangling-dir: task-folder", res.stdout)
                self.assertIn("work/archive/2026-11/2026-11-28-dangling-archdir: task-folder", res.stdout)
            (work / "2026-12-03-dangling-flat.md").unlink()
            for args in ((), ("--needs-user",)):
                res = open_tasks(*args, str(work))
                self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
                self.assertIn("2026-12-03-dangling-dir", res.stderr)

    def test_stray_archived_markdown_fails_reconcile(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            (root / "work/archive/2026-11/stray.md").write_text("no frontmatter\n", encoding="utf-8")
            res = _run_vault(root, "--reconcile")
            self.assertEqual(res.returncode, 1, res.stdout)
            self.assertIn("work/archive/2026-11/stray.md: record-identity", res.stdout)

    def test_symlinked_archive_month_is_an_error_and_not_followed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vault = root / "vault"
            _make_clean_vault(vault)
            outside = root / "outside"
            outside.mkdir()
            (outside / "2026-10-01-elsewhere.md").write_text("broken\n", encoding="utf-8")
            (vault / "work/archive/2026-10").symlink_to(outside)
            (vault / "work/archive/2026-09").symlink_to(root / "missing")
            for args in (("--include-archive",), ("--reconcile",)):
                res = _run_vault(vault, *args)
                self.assertEqual(res.returncode, 1, res.stdout)
                self.assertIn("work/archive/2026-10: archive-path — month folder is a symlink", res.stdout)
                self.assertIn("work/archive/2026-09: archive-path — month folder is a symlink", res.stdout)
                self.assertNotIn("elsewhere", res.stdout)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root reads unreadable folders")
    def test_unreadable_task_folder_reports_without_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            work = root / "work"
            flat = work / "2026-12-04-locked.md"
            flat.write_bytes((work / "2026-12-03-active.md").read_bytes().replace(b"2026-12-03-active", b"2026-12-04-locked"))
            rec = to_folder(work, "2026-12-04-locked")
            rec.parent.chmod(0)
            try:
                res = _run_vault(root, "--reconcile")
                self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
                self.assertNotIn("Traceback", res.stderr)
                self.assertIn("work/2026-12-04-locked: incomplete-scan", res.stdout)
                self.assertRegex(res.stdout, r"FAIL \(\d+ errors")
                log = log_event(root, "2026-12-04-locked", "answered", "x", "--timeline", "answered: x")
                self.assertEqual(log.returncode, 1, log.stderr)
                self.assertNotIn("Traceback", log.stderr)
                self.assertIn("cannot inspect", log.stderr)
            finally:
                rec.parent.chmod(0o755)


class StagingOutsideVaultTests(unittest.TestCase):
    """--tasks-dir takes staging folders; the vault, its folders and their aliases are never staging."""

    def test_vault_paths_and_aliases_are_refused(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vault = root / "Laima" / "local"
            _make_clean_vault(vault)
            month = vault / "work/archive/2026-11"
            (month / "2026-11-29-done").mkdir()
            (month / "2026-11-29-done.md").rename(month / "2026-11-29-done/2026-11-29-done.md")
            alias = root / "alias"
            alias.symlink_to(vault / "work")
            candidates = [vault / "work", vault, alias, root / "Laima", vault / "work/archive/2026-11"]
            upper = Path(str(vault / "work").replace("/local/work", "/LOCAL/work"))
            if upper.is_dir():  # a case-insensitive file system aliases by case too
                candidates.append(upper)
            for tasks in candidates:
                res = _run_vault(vault, "--tasks-dir", str(tasks))
                self.assertEqual(res.returncode, 2, (tasks, res.stdout, res.stderr))
                self.assertIn("outside the vault", res.stderr)
                self.assertNotIn("stale-task-dir", res.stdout)

    def test_staging_entry_leading_into_vault_is_never_stale(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vault = root / "vault"
            _make_clean_vault(vault)
            month = vault / "work/archive/2026-11"
            (month / "2026-11-29-done").mkdir()
            (month / "2026-11-29-done.md").rename(month / "2026-11-29-done/2026-11-29-done.md")
            staging = root / "staging"
            staging.mkdir()
            (staging / "2026-11-29-done").symlink_to(month / "2026-11-29-done")
            res = _run_vault(vault, "--tasks-dir", str(staging))
            self.assertEqual(res.returncode, 1, res.stdout)
            self.assertIn("tasks/2026-11-29-done: staging-alias", res.stdout)
            self.assertNotIn("stale-task-dir", res.stdout)


class ArchiveLayoutCollisionTests(unittest.TestCase):
    def test_neither_layout_archives_over_the_other(self) -> None:
        folder_cmd, flat_cmd = archive_commands()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            work, month = root / "work", root / "work/archive/2026-11"
            rec = to_folder(work, "2026-12-03-active")
            (month / "2026-12-03-active.md").write_text("history\n", encoding="utf-8")
            res = run_archive(folder_cmd, rec.parent, month / "2026-12-03-active")
            self.assertNotEqual(res.returncode, 0)
            self.assertTrue(rec.is_file())
            self.assertFalse((month / "2026-12-03-active").exists())
            (month / "2026-12-02-parked").mkdir()
            res = run_archive(flat_cmd, work / "2026-12-02-parked.md", month / "2026-12-02-parked.md")
            self.assertNotEqual(res.returncode, 0)
            self.assertTrue((work / "2026-12-02-parked.md").is_file())
            self.assertFalse((month / "2026-12-02-parked.md").exists())


class StagedCopyTests(unittest.TestCase):
    """A staged report may extend its task-folder copy; nothing else replaces a differing file."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.staging, self.folder = root / "staging", root / "folder"
        self.staging.mkdir()
        self.folder.mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def pair(self, name: str, staged: str, kept: Optional[str]):
        src, dst = self.staging / name, self.folder / name
        src.write_text(staged, encoding="utf-8")
        if kept is not None:
            dst.write_text(kept, encoding="utf-8")
        return src, dst

    def test_new_identical_and_extended_report_come_in(self) -> None:
        r1 = "# Report\n\n## message-worker-r1.md\n\nfirst\n"
        r2 = r1 + "\n## message-worker-r2.md\n\nsecond\n"
        for name, staged, kept in (
            ("message-worker-r1.md", "[report] done\n", None),
            ("brief-worker.md", "brief\n", "brief\n"),
            ("report-worker.md", r2, r1),
        ):
            src, dst = self.pair(name, staged, kept)
            res = run_staged_copy(src, dst)
            self.assertEqual(res.returncode, 0, (name, res.stderr))
            self.assertEqual(dst.read_text(encoding="utf-8"), staged)

    def test_rewritten_shorter_or_non_report_difference_is_refused(self) -> None:
        r1 = "# Report\n\n## message-worker-r1.md\n\nfirst\n"
        for name, staged, kept in (
            ("report-worker.md", "# Report\n\n## message-worker-r1.md\n\nrewritten\n## r2\n", r1),
            ("report-worker.md", "# Report\n", r1),
            ("brief-worker.md", "brief\nmore\n", "brief\n"),
            ("message-worker-r1.md", "[report] done again\n", "[report] done\n"),
        ):
            src, dst = self.pair(name, staged, kept)
            res = run_staged_copy(src, dst)
            self.assertNotEqual(res.returncode, 0, name)
            self.assertEqual(dst.read_text(encoding="utf-8"), kept, name)
            self.assertEqual(src.read_text(encoding="utf-8"), staged, name)


@unittest.skipUnless(sys.platform == "darwin", "make-fixture uses BSD date and sed")
class FolderSeedLifecycleTests(unittest.TestCase):
    """The folder-tasks seed through collection, archive and the vault gate, old and new layouts together."""

    def test_lifecycle(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        with tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-task-folders-") as home:
            env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "HC_", "ORCA_", "CMUX_", "REX_"))}
            env["LAIMA_TESTING_HOME"] = home
            build = subprocess.run(
                ["/bin/bash", str(MAKE_FIXTURE), "31", "--seed", "folder-tasks", "--multiplexer", "herdr"],
                text=True, capture_output=True, env=env,
            )
            self.assertEqual(build.returncode, 0, build.stderr)
            slot = Path(build.stdout.strip().splitlines()[-1])
            vault, staging = slot / "laima/local", slot / "work"
            work = vault / "work"
            open_ids = sorted(p.stem for p in work.glob("*/*.md") if p.stem == p.parent.name)
            self.assertEqual(len(open_ids), 2)

            listed = open_tasks(str(work))
            self.assertEqual(listed.returncode, 0, listed.stderr)
            self.assertEqual(len(listed.stdout.splitlines()), 2, listed.stdout)
            self.assertIn("flat-count", listed.stdout)
            self.assertIn("tally-docs", listed.stdout)

            before = _run_vault(vault, "--include-archive", "--reconcile", "--tasks-dir", str(staging), "--strict")
            self.assertEqual(before.stdout.count("WARN"), 1, before.stdout)
            self.assertIn("top-check.md: needs-archive", before.stdout)

            folder_cmd, _ = archive_commands()
            done = next(p for p in work.iterdir() if p.name.endswith("top-check"))
            closed_month = re.search(r"^closed: (\d{4}-\d{2})", (done / f"{done.name}.md").read_text(), re.M)[1]
            (work / "archive" / closed_month).mkdir(parents=True, exist_ok=True)
            dst = work / "archive" / closed_month / done.name
            res = run_archive(folder_cmd, done, dst)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((dst / "brief-worker.md").is_file() and (dst / "report-worker.md").is_file())

            after = _run_vault(vault, "--include-archive", "--reconcile", "--tasks-dir", str(staging), "--strict")
            self.assertIn("OK (0 errors, 0 warnings)", after.stdout, after.stdout)
            self.assertTrue(any(p.suffix == ".md" for p in (work / "archive").glob("*/*-readme.md")))
            flat_staging = next(p for p in staging.iterdir() if p.name.endswith("flat-count"))
            self.assertTrue((flat_staging / "brief-worker.md").is_file())

            # The vault gate takes a needs-user id from a task folder.
            rec = next(work.glob("*tally-docs/*tally-docs.md"))
            rec.write_text(rec.read_text().replace("waiting_on:\n", 'waiting_on:\nneeds_user: "x - pick"\n'))
            loader_env = dict(os.environ)
            proc = subprocess.run(
                [sys.executable, "-B", "-c", (
                    "import importlib.machinery, importlib.util, json, sys\n"
                    "from pathlib import Path\n"
                    "l = importlib.machinery.SourceFileLoader('le', sys.argv[1])\n"
                    "m = importlib.util.module_from_spec(importlib.util.spec_from_loader('le', l)); l.exec_module(m)\n"
                    "r = m.gate_vault(Path(sys.argv[2]), m.VaultContext('explicit', Path(sys.argv[3]), True))\n"
                    "print(json.dumps(r))\n"
                ), str(LAIMA_EVAL), str(REPO_ROOT), str(vault)],
                text=True, capture_output=True, env=loader_env,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn('"needs_user_count": 1', proc.stdout)
            self.assertIn('"open_tasks_ok": true', proc.stdout)
            self.assertNotIn("lacks record", proc.stdout)


if __name__ == "__main__":
    unittest.main()
