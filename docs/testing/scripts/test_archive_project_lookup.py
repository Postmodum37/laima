"""Subprocess tests for .agents/skills/wrap-up/scripts/archived-tasks."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Dict, Optional

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts" / "archived-tasks"
WORK_AGENTS = REPO_ROOT / "local" / "work" / "AGENTS.md"


def write_rec(
    path: Path, project_line: str, body: str = "## Outcome\nDone.\n", crlf: bool = False
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    nl = "\r\n" if crlf else "\n"
    content = (
        f"---{nl}"
        f"id: {path.stem}{nl}"
        f"{project_line}{nl}"
        f"opened: 2026-11-01 10:00{nl}"
        f"closed: 2026-11-01 11:00{nl}"
        f"---{nl}"
        f"{body}"
    )
    path.write_bytes(content.encode("utf-8"))


def run_lookup(
    *args: str, cwd: Optional[Path] = None, env_extra: Optional[Dict[str, str]] = None
) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [str(SCRIPT), *args],
        cwd=cwd,
        text=True,
        capture_output=True,
        env=env,
    )


class ArchivedTasksTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.arch = self.root / "local" / "work" / "archive"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_matches_variants_across_layouts_and_non_ascii_punctuation(self) -> None:
        self.assertIn(
            ".agents/skills/wrap-up/scripts/archived-tasks",
            WORK_AGENTS.read_text(encoding="utf-8"),
        )
        write_rec(self.arch / "2026-11" / "2026-11-01-exact.md", "project: Acme")
        write_rec(self.arch / "2026-11" / "2026-11-02-prose.md", "project: acme (api)")
        write_rec(self.arch / "2026-11" / "2026-11-03-quoted.md", 'project: "Acme"  # note')
        write_rec(self.arch / "2026-11" / "2026-11-04-multi.md", "project: billing, acme")
        write_rec(self.arch / "2026-12" / "2026-12-01-emdash.md", "project: acme\u2014core")
        write_rec(
            self.arch / "2026-12" / "2026-12-02-dir" / "2026-12-02-dir.md",
            "project: \u201cacme\u201d",
            crlf=True,
        )

        # False-positive traps: body line, comment, sibling file, nested file, symlink, non-month dir
        write_rec(
            self.arch / "2026-12" / "2026-12-03-body.md",
            "project: other",
            body="Example:\nproject: acme\n",
        )
        write_rec(
            self.arch / "2026-12" / "2026-12-04-comment.md",
            "project: other  # relates to acme",
        )
        write_rec(
            self.arch / "2026-12" / "2026-12-02-dir" / "2026-12-02-notes.md",
            "project: acme",
        )
        write_rec(
            self.arch / "2026-12" / "2026-12-02-dir" / "sub" / "2026-12-02-nested.md",
            "project: acme",
        )
        write_rec(self.arch / "misc" / "2026-12-05-stray.md", "project: acme")
        os.symlink(
            self.arch / "2026-11" / "2026-11-01-exact.md",
            self.arch / "2026-12" / "2026-12-06-link.md",
        )

        expected = sorted(
            [
                "local/work/archive/2026-11/2026-11-01-exact.md",
                "local/work/archive/2026-11/2026-11-02-prose.md",
                "local/work/archive/2026-11/2026-11-03-quoted.md",
                "local/work/archive/2026-11/2026-11-04-multi.md",
                "local/work/archive/2026-12/2026-12-01-emdash.md",
                "local/work/archive/2026-12/2026-12-02-dir/2026-12-02-dir.md",
            ],
            reverse=True,
        )
        utf8_env = {"LC_ALL": "en_US.UTF-8", "LANG": "en_US.UTF-8"}
        for query in ("Acme", "acme"):
            proc = run_lookup(query, "local/work/archive", cwd=self.root, env_extra=utf8_env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stdout.splitlines(), expected)

    def test_token_boundaries_and_literal_project_names(self) -> None:
        write_rec(self.arch / "2026-12" / "2026-12-01-ui.md", "project: acme-ui")
        write_rec(self.arch / "2026-12" / "2026-12-02-both.md", "project: acme-ui, acme")
        write_rec(self.arch / "2026-12" / "2026-12-03-pref.md", "project: my-acme")
        write_rec(self.arch / "2026-12" / "2026-12-04-under.md", "project: acme_v2")
        write_rec(self.arch / "2026-12" / "2026-12-05-num.md", "project: acme2")
        write_rec(self.arch / "2026-12" / "2026-12-06-dot.md", "project: pkg.v2 (cli)")
        write_rec(self.arch / "2026-12" / "2026-12-07-dotx.md", "project: pkgXv2")
        write_rec(self.arch / "2026-12" / "2026-12-08-bs.md", r"project: a\nb")

        proc_acme = run_lookup("acme", "local/work/archive", cwd=self.root)
        self.assertEqual(proc_acme.returncode, 0, proc_acme.stderr)
        self.assertEqual(
            proc_acme.stdout.splitlines(),
            ["local/work/archive/2026-12/2026-12-02-both.md"],
        )

        proc_ui = run_lookup("acme-ui", "local/work/archive", cwd=self.root)
        self.assertEqual(proc_ui.returncode, 0, proc_ui.stderr)
        self.assertEqual(
            proc_ui.stdout.splitlines(),
            [
                "local/work/archive/2026-12/2026-12-02-both.md",
                "local/work/archive/2026-12/2026-12-01-ui.md",
            ],
        )

        proc_dot = run_lookup("pkg.v2", "local/work/archive", cwd=self.root)
        self.assertEqual(proc_dot.returncode, 0, proc_dot.stderr)
        self.assertEqual(
            proc_dot.stdout.splitlines(),
            ["local/work/archive/2026-12/2026-12-06-dot.md"],
        )

        proc_bs = run_lookup(r"a\nb", "local/work/archive", cwd=self.root)
        self.assertEqual(proc_bs.returncode, 0, proc_bs.stderr)
        self.assertEqual(
            proc_bs.stdout.splitlines(),
            ["local/work/archive/2026-12/2026-12-08-bs.md"],
        )

    def test_absent_archive_and_explicit_failures(self) -> None:
        # Absent archive directory returns empty with exit 0.
        absent = run_lookup("acme", str(self.root / "missing-archive"))
        self.assertEqual(absent.returncode, 0, absent.stderr)
        self.assertEqual(absent.stdout, "")

        # Usage and empty project name exit 2.
        no_args = run_lookup()
        self.assertEqual(no_args.returncode, 2)
        self.assertIn("Usage:", no_args.stderr)
        empty_proj = run_lookup("   ", str(self.arch))
        self.assertEqual(empty_proj.returncode, 2)
        self.assertIn("must not be empty", empty_proj.stderr)

        # Non-directory or symlinked archive root exits nonzero.
        not_dir = self.root / "plain-file"
        not_dir.write_text("x\n", encoding="utf-8")
        proc_file = run_lookup("acme", str(not_dir))
        self.assertNotEqual(proc_file.returncode, 0)
        self.assertIn("not a directory", proc_file.stderr)

        self.arch.mkdir(parents=True)
        link_dir = self.root / "arch-link"
        os.symlink(self.arch, link_dir)
        proc_link = run_lookup("acme", str(link_dir))
        self.assertNotEqual(proc_link.returncode, 0)
        self.assertIn("not a directory", proc_link.stderr)

        # Unreadable record file exits nonzero rather than masking failure.
        if os.geteuid() != 0:
            locked = self.arch / "2026-12" / "2026-12-09-locked.md"
            write_rec(locked, "project: acme")
            locked.chmod(0)
            try:
                proc_locked = run_lookup("acme", str(self.arch))
                self.assertNotEqual(proc_locked.returncode, 0)
                self.assertIn("cannot read", proc_locked.stderr)
            finally:
                locked.chmod(0o644)


if __name__ == "__main__":
    unittest.main()
