"""Subprocess tests for .agents/skills/wrap-up/scripts/task."""

from __future__ import annotations

import fcntl
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts"
TODAY = "2026-12-03"
ID = f"{TODAY}-fix-login"


class TaskTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.vault = self.root / "vault"
        self.work = self.vault / "work"
        (self.work / "archive").mkdir(parents=True)
        (self.vault / "Laima" / "log").mkdir(parents=True)
        self.staging = self.root / "tasks" / ID
        self.record = self.work / ID / f"{ID}.md"

    def run_task(self, command: str, *args: str, code: int = 0, now: str = f"{TODAY} 18:05") -> str:
        env = {**os.environ, "LAIMA_CLOCK_NOW": now}
        cmd = [sys.executable, str(SCRIPTS / "task"), command, "--vault", str(self.vault), *args]
        done = subprocess.run(cmd, text=True, capture_output=True, env=env)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def open(self, slug: str = "fix-login", *args: str, code: int = 0) -> str:
        return self.run_task(
            "open", slug, "--project", "shop", "--workflow", "build", "--source", "user", *args, code=code, now=f"{TODAY} 14:05"
        )

    def close(self, *args: str, code: int = 0, lesson: str = "none", outcome: str = "delivered") -> str:
        return self.run_task(
            "close", ID, "--outcome", outcome, "--detail", "login works", "--lesson", lesson, *args, code=code
        )

    def edit(self, old: str, new: str) -> None:
        text = self.record.read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.record.write_text(text.replace(old, new, 1), encoding="utf-8")

    def open_with_session(self) -> None:
        self.open()
        self.edit("sessions: []", 'sessions: ["codex:0199"]')

    def files(self) -> Dict[str, bytes]:
        return {str(p.relative_to(self.vault)): p.read_bytes() for p in self.vault.rglob("*") if p.is_file()}

    def assert_refused(self, expected: str, *args: str, **kwargs) -> None:
        before = self.files()
        self.assertIn(expected, self.close(*args, code=1, **kwargs))
        self.assertEqual(self.files(), before)

    def stage(self, **files: str) -> None:
        self.staging.mkdir(parents=True, exist_ok=True)
        for name, text in files.items():
            (self.staging / f"{name.replace('_', '-')}.md").write_text(text, encoding="utf-8")

    def check_vault(self, *args: str) -> str:
        cmd = [sys.executable, str(SCRIPTS / "check-vault"), "--vault", str(self.vault), "--include-archive", *args]
        return subprocess.run(cmd, text=True, capture_output=True).stdout

    # open

    def test_open_creates_a_record_that_the_other_scripts_accept(self) -> None:
        out = self.open("fix-login", "--asked", "Fix the login.\n\n## Not a heading\n```")
        text = self.record.read_text(encoding="utf-8")
        for line in (f"id: {ID}", "project: shop", "workflow: build", f"opened: {TODAY} 14:05", "source: user"):
            self.assertIn(line + "\n", text)
        self.assertIn("## Asked\n> Fix the login.\n>\n> ## Not a heading\n> ```\n## Done when\n", text)
        self.assertIn("## Timeline\n- 14:05 opened\n", text)
        self.assertEqual(self.record.stat().st_mode & 0o777, 0o600)
        self.assertNotIn("<", re.sub(r'"<harness>:<session id>"', "", text))
        line = f"- 14:05 [[{ID}]] opened — build for shop"
        self.assertIn(line, out)
        self.assertEqual((self.vault / f"Laima/log/{TODAY}.md").read_text(), f"# {TODAY}\n\n{line}\n")
        self.assertIn("OK (0 errors, 0 warnings)", self.check_vault("--strict"))
        listed = subprocess.run([str(SCRIPTS / "open-tasks"), str(self.work)], text=True, capture_output=True)
        self.assertEqual(listed.returncode, 0, listed.stderr)
        self.assertIn(ID, listed.stdout)
        self.assertNotIn("bad-date", listed.stdout)

    def test_open_refuses_a_slug_in_use(self) -> None:
        for taken in ("2026-11-01-fix-login.md", "archive/2026-10/2026-10-01-fix-login/x.md", f"{ID}/x.md"):
            with self.subTest(taken=taken):
                path = self.work / taken
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("x", encoding="utf-8")
                before = self.files()
                self.assertIn("slug already used", self.open(code=1))
                self.assertEqual(self.files(), before)
                path.unlink()
                if path.parent != self.work:
                    path.parent.rmdir()
        self.open()
        self.open("login")

    def test_open_takes_a_registered_workflow(self) -> None:
        own = self.vault / "Laima" / "workflows"
        own.mkdir()
        (own / "audit.md").write_text("# Audit\n", encoding="utf-8")
        self.run_task("open", "books", "--project", "shop", "--workflow", "audit", "--source", "user", now=f"{TODAY} 14:05")
        record = self.work / f"{TODAY}-books" / f"{TODAY}-books.md"
        self.assertIn("\nworkflow: audit\n", record.read_text(encoding="utf-8"))
        for name in ("audits", "../index", "Audit"):
            with self.subTest(workflow=name):
                self.run_task("open", "x", "--project", "shop", "--workflow", name, "--source", "user", code=2)

    def test_open_rejects_bad_arguments(self) -> None:
        for slug in ("Fix", "fix_login", "-fix", "fix--login", "a" * 19, "../x"):
            with self.subTest(slug=slug):
                self.open(slug, code=2)
        self.run_task("open", "x", "--project", "p", "--workflow", "nope", "--source", "user", code=2)
        self.open("x", "--ask", "abbreviated", code=2)
        self.assertEqual(self.files(), {})

    def test_open_leaves_nothing_when_the_log_cannot_be_written(self) -> None:
        (self.vault / "Laima/log").rmdir()
        (self.vault / "Laima/log").symlink_to(self.root)
        self.assertIn("refusing symlink", self.open(code=1))
        self.assertFalse(self.record.parent.exists())

    def test_workflows_match_the_guide(self) -> None:
        guide = (REPO_ROOT / "core" / "workflows.md").read_text(encoding="utf-8")
        source = (SCRIPTS / "task").read_text(encoding="utf-8")
        listed = re.search(r"^WORKFLOWS = \((.*)\)$", source, re.M)
        assert listed is not None
        self.assertEqual(re.findall(r'"([a-z-]+)"', listed[1]), re.findall(r"^## .*\(`([a-z-]+)`\)$", guide, re.M))

    # close

    def test_close_sets_fields_logs_and_adds_the_lesson(self) -> None:
        self.open_with_session()
        out = self.close("--evidence", "abc123", lesson="run the smoke test first")
        text = self.record.read_text(encoding="utf-8")
        self.assertIn(f"\nclosed: {TODAY} 18:05\noutcome: delivered\n", text)
        self.assertTrue(text.endswith("## Follow-ups\n- lesson: run the smoke test first\n"))
        line = f"- 18:05 [[{ID}]] finished — delivered: login works → abc123"
        self.assertIn(line, out)
        self.assertIn(line, (self.vault / f"Laima/log/{TODAY}.md").read_text(encoding="utf-8"))
        self.assertIn("OK (0 errors, 1 warnings)", self.check_vault())
        self.assert_refused("already closed")

    def test_close_dropped_without_sessions_or_lesson(self) -> None:
        self.open()
        self.assertIn(f"[[{ID}]] dropped — login works\n", self.close("--allow-no-sessions", outcome="dropped"))
        self.assertNotIn("lesson", self.record.read_text(encoding="utf-8"))

    def test_close_requires_a_lesson(self) -> None:
        self.open_with_session()
        before = self.files()
        self.run_task("close", ID, "--outcome", "delivered", "--detail", "x", code=2)
        self.close(lesson=" ", code=2)
        self.assertEqual(self.files(), before)

    def test_close_guards_leave_the_vault_unchanged(self) -> None:
        self.assert_refused("no open record")
        self.open()
        clean = self.record.read_text(encoding="utf-8")
        launch = "- 14:05 opened\n- 14:06 work launched (worker, t1, codex)"
        cases = [
            ("sessions is empty", [], {}),
            ("missing-session-id", ["--allow-no-sessions"], {"- 14:05 opened": launch}),
            ("pending-id-closed", [], {"sessions: []": 'sessions: ["codex:id pending"]'}),
            ("worktree is still set", ["--allow-no-sessions"], {"worktree:  ": "worktree: /tmp/wt  "}),
            ("stale-needs-user", ["--allow-no-sessions"], {"needs_user:  ": f"needs_user: {TODAY} 15:00 — pick  "}),
            ('no "## Follow-ups" section', ["--allow-no-sessions"], {"## Follow-ups": "## Later"}),
        ]
        for expected, args, edits in cases:
            with self.subTest(expected=expected):
                self.record.write_text(clean, encoding="utf-8")
                for old, new in edits.items():
                    self.edit(old, new)
                self.assert_refused(expected, *args, lesson="a lesson")

    def test_close_restores_the_record_when_the_log_fails(self) -> None:
        self.open_with_session()
        self.stage(brief_work="brief\n")
        staging = ("--staging", str(self.staging))
        original = self.record.read_text(encoding="utf-8")
        self.edit("needs_user:  ", f"needs_user: {TODAY} 15:00 — pick  ")
        self.assert_refused("stale-needs-user", *staging)
        self.record.write_text(original, encoding="utf-8")
        log = self.vault / f"Laima/log/{TODAY}.md"
        log.unlink()
        log.mkdir()
        self.assertIn("cannot write", self.close(*staging, code=1))
        self.assertEqual(self.record.read_text(encoding="utf-8"), original)
        log.rmdir()
        self.close(*staging)

    def test_close_copies_staged_files(self) -> None:
        self.open_with_session()
        saved = self.record.parent
        (saved / "report-work.md").write_text("first\n", encoding="utf-8")
        (saved / "report-work.md").chmod(0o640)
        (saved / "plan.md").write_text("plan\n", encoding="utf-8")
        staging = ("--staging", str(self.staging))
        self.stage(plan="plan\nand more\n", brief_work="brief\n", report_work="other\n", notes="heavy\n")
        self.assert_refused("differ, nothing changed: plan.md, report-work.md", *staging)
        self.stage(plan="plan\n", report_work="first\nsecond\n")
        self.assertIn("left in staging, not copied: notes.md\n", self.close(*staging))
        self.assertEqual((saved / "report-work.md").read_text(), "first\nsecond\n")
        self.assertEqual((saved / "brief-work.md").read_text(), "brief\n")
        modes = {path.name: path.stat().st_mode & 0o777 for path in saved.iterdir() if path.name != "plan.md"}
        self.assertEqual(modes, {self.record.name: 0o600, "report-work.md": 0o640, "brief-work.md": 0o600})
        self.assertEqual(len(list(self.staging.iterdir())), 4)

    def test_close_copies_a_staged_followup(self) -> None:
        self.open_with_session()
        self.stage(followup_work_r1="Fix the two findings.\n")
        self.close("--staging", str(self.staging))
        self.assertEqual((self.record.parent / "followup-work-r1.md").read_text(), "Fix the two findings.\n")

    def test_close_refuses_a_wrong_staging_folder(self) -> None:
        self.open_with_session()
        self.stage(plan="plan\n")
        other = self.root / "tasks" / "2026-12-03-other"
        other.mkdir()
        link = self.root / ID
        link.symlink_to(self.staging)
        for folder in (other, link, self.root / "gone" / ID):
            with self.subTest(folder=folder.name):
                self.assert_refused("must be this task's own staging folder", "--staging", str(folder))
        self.assert_refused("leads into the vault", "--staging", str(self.record.parent))

    def test_close_commits_the_vault(self) -> None:
        self.init_repo(self.vault)
        self.open_with_session()
        with mock.patch.dict(os.environ, {"GIT_INDEX_FILE": str(self.root / "gone" / "index")}):
            self.close("--commit")
        self.assertEqual(self.git(self.vault, "log", "--format=%s"), f"{ID} delivered\n")
        self.assertEqual(self.git(self.vault, "status", "--short"), "")

    def git(self, repo: Path, *args: str) -> str:
        return subprocess.run(["git", "-C", str(repo), *args], text=True, capture_output=True, check=True).stdout

    def init_repo(self, repo: Path) -> None:
        self.git(repo, "init", "-q")
        for key, value in (("user.name", "T"), ("user.email", "t@example.com"), ("commit.gpgsign", "false")):
            self.git(repo, "config", key, value)

    def test_a_vault_without_its_own_repository_is_never_committed(self) -> None:
        self.init_repo(self.root)
        (self.root / "core.md").write_text("core\n", encoding="utf-8")
        self.git(self.root, "add", "core.md")
        self.git(self.root, "commit", "-qm", "core")
        self.open_with_session()
        repo, core = self.vault / ".git", self.root / ".git"
        before = self.git(self.root, "rev-parse", "HEAD"), (core / "index").read_bytes()
        broken = {
            "missing": lambda: None,
            "symlink": lambda: repo.symlink_to(core),
            "gitfile": lambda: repo.write_text("gitdir: ../.git\n", encoding="utf-8"),
        }
        for name, make in broken.items():
            with self.subTest(vault_repo=name):
                make()
                self.assert_refused("is no git repository of its own", "--commit")
                self.assertIn("is no git repository of its own", self.run_task("commit", "set-up", code=1))
                self.assertIn("is no git repository of its own", self.run_task("status", code=1))
                self.assertEqual((self.git(self.root, "rev-parse", "HEAD"), (core / "index").read_bytes()), before)
                repo.unlink(missing_ok=True)

    def test_commit_takes_new_files_that_git_is_set_to_hide(self) -> None:
        self.init_repo(self.vault)
        self.git(self.vault, "config", "status.showUntrackedFiles", "no")
        (self.vault / "Laima" / "setup.md").write_text("private\n", encoding="utf-8")
        self.assertIn("committed set-up", self.run_task("commit", "set-up"))
        self.assertEqual(self.git(self.vault, "ls-tree", "-r", "--name-only", "HEAD"), "Laima/setup.md\n")
        self.assertIn("nothing to commit", self.run_task("commit", "set-up"))

    def test_close_waits_for_the_vault_lock(self) -> None:
        self.open_with_session()
        env = {**os.environ, "LAIMA_CLOCK_NOW": f"{TODAY} 18:05"}
        cmd = [sys.executable, str(SCRIPTS / "task"), "close", ID, "--vault", str(self.vault)]
        cmd += ["--outcome", "delivered", "--detail", "x", "--lesson", "none"]
        fd = os.open(self.vault / "Laima", os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            proc = subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL)
            with self.assertRaises(subprocess.TimeoutExpired):
                proc.wait(timeout=0.5)
            self.assertNotIn(f"closed: {TODAY}", self.record.read_text(encoding="utf-8"))
        finally:
            os.close(fd)
        self.assertEqual(proc.wait(timeout=20), 0)

    # archive

    def make(self, task_id: str, closed: str = "2026-11-30 10:00", flat: bool = False, outcome: str = "delivered") -> Path:
        folder = self.work if flat else self.work / task_id
        folder.mkdir(exist_ok=True)
        path = folder / f"{task_id}.md"
        path.write_text(
            f"---\nid: {task_id}\nworkflow: build\nopened: 2026-11-01\nclosed: {closed}\noutcome: {outcome if closed else ''}\n"
            "sessions: []\n---\n## Timeline\n",
            encoding="utf-8",
        )
        return path

    def test_archive_moves_closed_records_by_month(self) -> None:
        self.make("2026-11-01-folder").with_name("report-work.md").write_text("r", encoding="utf-8")
        self.make("2026-11-01-flat", closed="2026-12-01", flat=True)
        self.make("2026-11-01-open", closed="")
        before = self.files()
        dry = self.run_task("archive", "--dry-run")
        self.assertIn("would move work/2026-11-01-folder -> work/archive/2026-11/2026-11-01-folder", dry)
        self.assertEqual(self.files(), before)
        self.run_task("archive")
        self.assertTrue((self.work / "archive/2026-11/2026-11-01-folder/report-work.md").is_file())
        self.assertTrue((self.work / "archive/2026-12/2026-11-01-flat.md").is_file())
        self.assertEqual(sorted(p.name for p in self.work.iterdir()), ["2026-11-01-open", "archive"])
        self.assertIn("OK (0 errors", self.check_vault())
        self.assertEqual(self.run_task("archive"), "")

    def test_archive_skips_what_is_unsafe_and_moves_the_rest(self) -> None:
        for name in ("report-x.md.tmp", ".2026-11-01-dot.md.ab12"):
            stem = "2026-11-01-tmp" if name.endswith(".tmp") else "2026-11-01-dot"
            self.make(stem).with_name(name).write_text("half", encoding="utf-8")
        self.make("2026-11-01-clash[2]")  # the brackets are no pattern
        kept = self.work / "archive" / "2026-10" / "2026-11-01-clash[2].md"
        kept.parent.mkdir()
        kept.write_text("kept", encoding="utf-8")
        self.make("2026-11-01-twice")
        self.make("2026-11-01-twice", flat=True)
        self.make("2026-11-01-baddate", closed="2026-11-31")
        self.make("2026-11-01-good")
        out = self.run_task("archive", code=1)
        for expected in ("unfinished-write", "already archived at work/archive/2026-10", "duplicate task id", "invalid-date"):
            self.assertIn(expected, out)
        self.assertEqual(kept.read_text(encoding="utf-8"), "kept")
        self.assertEqual([p.name for p in (self.work / "archive/2026-11").iterdir()], ["2026-11-01-good"])
        self.assertEqual(len(list(self.work.iterdir())), 7)

    def test_archive_refuses_a_linked_archive(self) -> None:
        self.make("2026-11-01-good")
        (self.work / "archive").rmdir()
        (self.work / "archive").symlink_to(self.root)
        self.assertIn("refusing symlink", self.run_task("archive", code=1))


if __name__ == "__main__":
    unittest.main()
