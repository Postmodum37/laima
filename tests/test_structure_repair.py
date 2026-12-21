#!/usr/bin/env python3
"""The shell commands of set-up reference.md § Repair the vault's structure, run on a synthetic vault."""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import List

REPO_ROOT = Path(__file__).resolve().parents[1]


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


REPAIR = REPO_ROOT / ".agents" / "skills" / "set-up" / "reference.md"


def repair_commands() -> List[str]:
    """The shell blocks of set-up reference.md § Repair the vault's structure, as written."""
    text = REPAIR.read_text(encoding="utf-8").split("## Repair the vault's structure", 1)[1]
    return [re.sub(r"(?m)^   ", "", block) for block in re.findall(r"(?s)```sh\n(.*?)```", text)]


class RepairCommandTests(unittest.TestCase):
    """The repair's own commands, run as a session would run them."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.core = Path(self._tmp.name) / "core"
        self.local = self.core / "local"
        write(self.local / "notes/my-note.md", "x\n")
        self.git("init", "-q", str(self.core))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str, cwd: Path = None) -> subprocess.CompletedProcess:
        env = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="Sam",
                   GIT_AUTHOR_EMAIL="sam@example.invalid", GIT_COMMITTER_NAME="Sam",
                   GIT_COMMITTER_EMAIL="sam@example.invalid")
        return subprocess.run(["git", *args], cwd=cwd, env=env, text=True, capture_output=True)

    def sh(self, command: str, **env: str) -> subprocess.CompletedProcess:
        return subprocess.run(["/bin/sh", "-c", command], cwd=self.core, env=dict(os.environ, **env), text=True,
                              capture_output=True)

    def test_guard_refuses_a_vault_that_is_not_its_own_repository(self) -> None:
        guard = repair_commands()[0]
        self.assertNotEqual(self.sh(guard).returncode, 0, "local/ without .git would let git -C local act on core")
        self.git("init", "-q", str(self.local))
        self.assertEqual(self.sh(guard).returncode, 0)
        # A vault whose .git is a stray folder, not a repository: git resolves the core above it.
        other = self.core / "elsewhere/local"
        (other / ".git").mkdir(parents=True)
        self.assertNotEqual(self.sh(guard.replace("local", "elsewhere/local")).returncode, 0)

    def test_move_refuses_links_and_existing_targets_and_moves_tracked_and_untracked_files(self) -> None:
        move = repair_commands()[1]
        self.git("init", "-q", str(self.local))
        self.git("add", "-A", cwd=self.local)
        self.git("commit", "-qm", "seed", cwd=self.local)
        write(self.local / "notes/untracked.md", "u\n")
        write(self.local / "notes/taken.md", "t\n")
        (self.local / "kept").mkdir()
        os.symlink(self.local / "notes/taken.md", self.local / "notes/link.md")
        os.symlink(self.local / "notes", self.local / "linked-dir")
        (self.local / "notes/sub").mkdir()
        (self.core / "outside/sub").mkdir(parents=True)
        os.symlink(self.core / "outside", self.local / "out-link")
        refused = [("notes/link.md", "kept/link.md"), ("notes/my-note.md", "notes/taken.md"),
                   ("notes/untracked.md", "notes/taken.md"),  # mv -n alone leaves the source and reports success
                   ("notes/gone.md", "kept/gone.md"), ("notes/my-note.md", "linked-dir/moved.md"),
                   ("notes/my-note.md", "linked-dir/sub/moved.md"),  # a link above the target's own folder
                   ("notes/my-note.md", "out-link/sub/moved.md"), ("linked-dir/my-note.md", "kept/moved.md"),
                   ("notes/my-note.md", "missing-dir/moved.md")]
        for src, dst in refused:
            with self.subTest(src=src, dst=dst):
                self.assertNotEqual(self.sh(move, src=src, dst=dst).returncode, 0)
        self.assertEqual((self.local / "notes/taken.md").read_text(), "t\n")
        self.assertTrue((self.local / "notes/my-note.md").is_file())
        self.assertEqual(list((self.core / "outside/sub").iterdir()), [])
        # The folder the command is run from stays the same: the next git -C local still finds the vault.
        stays = move.rstrip() + ' && test "$(pwd -P)" = "$(cd "$start" && pwd -P)"'
        self.assertEqual(self.sh(stays, src="notes/my-note.md", dst="kept/my-note.md", start=str(self.core)).returncode, 0)
        self.assertEqual(self.sh(move, src="notes/untracked.md", dst="kept/untracked.md").returncode, 0)
        self.assertEqual((self.local / "kept/untracked.md").read_text(), "u\n")
        # Both moves are staged by the command itself, so the entry's commit needs no path that no longer exists.
        staged = self.git("status", "--short", cwd=self.local).stdout
        self.assertIn("R  notes/my-note.md -> kept/my-note.md", staged)
        self.assertIn("A  kept/untracked.md", staged)
        self.assertEqual(self.git("commit", "-qm", "repair 1", cwd=self.local).returncode, 0)

    def test_reference_check_finds_every_form_of_a_link_and_no_lookalike(self) -> None:
        template = REPAIR.read_text(encoding="utf-8")
        check = re.search(r"- Before: `([^`]+)`", template).group(1)
        write(self.local / "a.md", "[[notes/my-note]] [[my-note.md]] [[my-note|x]] [[my-note#part]]\n")
        write(self.local / "upper.md", "[[MY-NOTE]]\n")
        write(self.local / "data.json", '{"path": "notes/my-note.md"}\n')
        write(self.local / "b.md", "[[v1X2]] and my note\n")
        write(self.local / "c.md", "[[v1.2]]\n")
        found = self.sh(check.replace("<name>", "my-note")).stdout
        self.assertEqual(sorted({line.split(":")[0] for line in found.splitlines()}),
                         ["local/a.md", "local/data.json", "local/upper.md"])
        self.assertEqual(found.count("local/a.md"), 1)  # one line, four links on it
        dotted = self.sh(check.replace("<name>", "v1.2")).stdout
        self.assertEqual([line.split(":")[0] for line in dotted.splitlines()], ["local/c.md"])


if __name__ == "__main__":
    unittest.main()
