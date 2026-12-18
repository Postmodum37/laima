"""Subprocess tests for check-vault --structure (local/Laima/AGENTS.md § Where each kind of document goes)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import List

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts" / "check-vault"
GUIDES = (
    "Laima/AGENTS.md",
    "Laima/knowledge/AGENTS.md",
    "Laima/log/AGENTS.md",
    "Laima/projects/AGENTS.md",
    "work/AGENTS.md",
)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def record(tid: str) -> str:
    return (
        f"---\nid: {tid}\nproject: demo\nworkflow: build\nopened: {tid[:10]} 10:00\nnot_before:\ndue:\n"
        "waiting_on:\nneeds_user:\nclosed:\noutcome:\nbranch:\npr:\nworktree:\nsessions: []\nsource: the user\n"
        "---\n## Asked\nDo it.\n## Timeline\n- 10:00 opened\n## Follow-ups\n"
    )


def fresh_vault(root: Path) -> Path:
    """What set-up leaves: the five vault guides and the templates, wikilinks in comments included."""
    vault = root / "local"
    for guide in GUIDES:
        write(vault / guide, (REPO_ROOT / "local" / guide).read_text(encoding="utf-8"))
    templates = REPO_ROOT / "templates"
    for name in ("index", "user", "persona", "setup"):
        write(vault / "Laima" / f"{name}.md", (templates / f"{name}.md").read_text(encoding="utf-8"))
    write(vault / "Laima/projects/registry.md", (templates / "registry.md").read_text(encoding="utf-8"))
    (vault / "work").mkdir(parents=True, exist_ok=True)
    (vault / "Laima/log").mkdir(parents=True, exist_ok=True)
    write(vault / ".gitignore", "*.tmp\n")
    return vault


def run(vault: Path, *args: str) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["LAIMA_CLOCK_NOW"] = "2026-12-18 12:00"
    cmd = [sys.executable, str(SCRIPT), "--vault", str(vault), "--roles-dir", str(REPO_ROOT / "roles"), *args]
    return subprocess.run(cmd, env=env, text=True, capture_output=True)


def warnings(result: subprocess.CompletedProcess, rule: str) -> List[str]:
    return [line for line in result.stdout.splitlines() if line.startswith("WARN") and f": {rule} — " in line]


class StructureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.vault = fresh_vault(Path(self._tmp.name))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_fresh_vault_is_clean(self) -> None:
        result = run(self.vault, "--structure", "--strict")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("OK (0 errors, 0 warnings)", result.stdout)

    def test_task_folder_files_repeat_names_without_collision(self) -> None:
        for tid in ("2026-12-01-one", "2026-12-02-two"):
            write(self.vault / f"work/{tid}/{tid}.md", record(tid))
            write(self.vault / f"work/{tid}/plan.md", "# Plan\n")
            write(self.vault / f"work/{tid}/report-build.md", "# Report\n")
        result = run(self.vault, "--structure", "--strict")
        self.assertEqual(warnings(result, "name-collision"), [], result.stdout)

    def test_note_named_like_a_task_id_collides_with_link_count(self) -> None:
        tid = "2026-12-01-fix-login"
        write(self.vault / f"work/{tid}/{tid}.md", record(tid))
        write(self.vault / f"notes/{tid}.md", "# Notes\n")
        write(self.vault / "notes/day.md", f"See [[{tid}]] and [[{tid}|the fix]].\n")
        write(self.vault / "Laima/user.md", "## Notes areas\n- `local/notes/`: the user's notes\n")
        found = warnings(run(self.vault, "--structure", "--detail", "name-collision"), "name-collision")
        self.assertEqual(len(found), 1, found)
        self.assertIn(f"notes/{tid}.md", found[0])
        self.assertIn(f"work/{tid}/{tid}.md", found[0])
        self.assertIn("(2 links by name)", found[0])

    def test_collision_with_a_record_ignores_case(self) -> None:
        tid = "2026-12-01-fix-login"
        write(self.vault / f"work/archive/2026-12/{tid}/{tid}.md", record(tid))
        write(self.vault / f"notes/{tid.upper()}.md", "x\n")
        write(self.vault / "Laima/user.md", "## Notes areas\n- `notes`: the user's notes\n")
        found = warnings(run(self.vault, "--structure", "--include-archive"), "name-collision")
        self.assertEqual(len(found), 1, found)

    def test_repeated_names_without_a_record_are_the_users(self) -> None:
        for folder in ("notes/a", "notes/b/sub", "Laima/knowledge"):
            write(self.vault / f"{folder}/Untitled.md", "x\n")
        write(self.vault / "notes/a/user.md", "x\n")
        write(self.vault / "Laima/index.md", "[[Laima/knowledge/Untitled]]\n")
        write(self.vault / "Laima/user.md", "## Notes areas\n- `notes`: the user's notes\n")
        self.assertEqual(warnings(run(self.vault, "--structure"), "name-collision"), [])

    def test_folder_named_for_a_task_outside_work_is_reported_once_per_parent(self) -> None:
        ids = ["2026-12-01-fix-login", "2026-12-02-add-export", "2026-11-03-old-audit"]
        for tid in ids[:2]:
            write(self.vault / f"work/{tid}/{tid}.md", record(tid))
            write(self.vault / f"notes/design/{tid}/plan.md", "# Plan\n")
        # An archived flat record with its evidence folder beside it, and a dated folder no task has.
        write(self.vault / f"work/archive/2026-11/{ids[2]}.md", record(ids[2]))
        write(self.vault / f"work/archive/2026-11/{ids[2]}/shot.txt", "x\n")
        write(self.vault / "notes/design/2026-12-03-no-such-task/plan.md", "# Plan\n")
        write(self.vault / "Laima/user.md", "## Notes areas\n- `notes`: the user's notes\n")
        result = run(self.vault, "--structure", "--include-archive")
        found = warnings(result, "task-named-folder")
        self.assertEqual(len(found), 1, result.stdout)
        self.assertTrue(found[0].startswith("WARN  notes/design: "), found[0])
        self.assertIn("2 folders outside work/ named for a task id", found[0])
        self.assertNotIn(ids[2], found[0])
        self.assertNotIn("no-such-task", found[0])
        self.assertEqual(warnings(result, "name-collision"), [], result.stdout)
        detail = warnings(run(self.vault, "--structure", "--detail", "task-named-folder"), "task-named-folder")
        self.assertEqual([line.split(":")[0] for line in detail],
                         [f"WARN  notes/design/{tid}" for tid in sorted(ids[:2])])

    @unittest.skipIf(os.geteuid() == 0, "root reads every folder")
    def test_folder_that_cannot_be_listed_is_an_incomplete_scan(self) -> None:
        write(self.vault / "notes/locked/CLAUDE.md", "# Hidden\n")
        write(self.vault / "Laima/user.md", "## Notes areas\n- `notes`: the user's notes\n")
        locked = self.vault / "notes/locked"
        locked.chmod(0)
        try:
            result = run(self.vault, "--structure")
        finally:
            locked.chmod(0o755)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("ERROR notes/locked: incomplete-scan", result.stdout)

    def test_nested_instruction_file_reported_with_citations_and_guides_not(self) -> None:
        frozen = "notes/pilot/fixtures/old-root/AGENTS.md"
        write(self.vault / frozen, "# Old root\n")
        write(self.vault / "notes/pilot/children.jsonl", f'{{"instructions": "{frozen}"}}\n')
        write(self.vault / "notes/pilot/CLAUDE.md", "# Child\n")
        write(self.vault / "Laima/user.md", "## Notes areas\n- `notes`: the user's notes\n")
        found = warnings(run(self.vault, "--structure", "--detail", "nested-instructions"), "nested-instructions")
        self.assertEqual(len(found), 2, found)
        cited = [line for line in found if frozen in line]
        self.assertEqual(len(cited), 1, found)
        self.assertIn("1 files cite its path", cited[0])
        self.assertFalse(any("Laima/AGENTS.md:" in line or "work/AGENTS.md:" in line for line in found), found)

    def test_citation_relative_to_another_folder_counts(self) -> None:
        frozen = "notes/pilot/old-root/AGENTS.md"
        write(self.vault / frozen, "# Old root\n")
        write(self.vault / "notes/pilot/meta.json", '{"root": "old-root/AGENTS.md"}\n')
        write(self.vault / "Laima/user.md", "## Notes areas\n- `notes`: the user's notes\n")
        found = warnings(run(self.vault, "--structure", "--detail", "nested-instructions"), "nested-instructions")
        self.assertEqual(len(found), 1, found)
        self.assertIn("1 files cite its path", found[0])

    def test_index_drift(self) -> None:
        write(self.vault / "Laima/projects/demo.md", "---\nproject: demo\n---\n## Relates to\n- [[used-lesson]]\n")
        write(self.vault / "Laima/projects/other.md", "---\nproject: other\n---\n")
        write(self.vault / "Laima/knowledge/used-lesson.md", "x\n")
        write(self.vault / "Laima/knowledge/lost-lesson.md", "x\n")
        write(self.vault / "Laima/design/kept-decision.md", "x\n")
        write(
            self.vault / "Laima/index.md",
            "## Knowledge\n- [[Laima/knowledge/gone|gone]] when\n## Design\n- [[kept-decision]]\n"
            "## Projects\n[[Laima/projects/registry|registry]] [[demo]]\n<!-- [[Laima/projects/other]] -->\n",
        )
        def detail(rule: str) -> List[str]:
            return warnings(run(self.vault, "--structure", "--detail", rule), rule)

        self.assertEqual([line.split(":")[0] for line in detail("unindexed-project")], ["WARN  Laima/projects/other.md"])
        self.assertEqual([line.split(":")[0] for line in detail("orphan-note")], ["WARN  Laima/knowledge/lost-lesson.md"])
        broken = detail("broken-link")
        result = run(self.vault, "--structure")
        self.assertEqual(len(broken), 1, result.stdout)
        self.assertIn("laima/knowledge/gone", broken[0])

    def test_index_link_to_a_file_that_is_not_a_note_is_not_broken(self) -> None:
        write(self.vault / "Laima/Open work.base", "views:\n")
        (self.vault / "Laima/board.canvas").write_bytes(b"\0\1 not text")
        write(
            self.vault / "Laima/index.md",
            "[[Laima/Open work.base|Open work]] [[board.canvas]] [[Laima/Gone.base|gone]] [[lost.canvas]]\n"
            "[[../outside.base]]\n",
        )
        write(self.vault.parent / "outside.base", "views:\n")
        broken = warnings(run(self.vault, "--structure", "--detail", "broken-link"), "broken-link")
        self.assertEqual(sorted(line.split("[[")[1].split("]]")[0] for line in broken),
                         ["../outside.base", "laima/gone.base", "lost.canvas"], broken)

    def test_unlisted_entries_and_listed_areas(self) -> None:
        write(self.vault / ".env", "EXAMPLE=1\n")
        write(self.vault / "brainstorm/a.md", "x\n")
        write(self.vault / "notes/a.md", "x\n")
        write(self.vault / "Laima/design/a.md", "x\n")
        write(self.vault / "Laima/scratch/a.md", "x\n")
        write(self.vault / "Laima/msg.md.tmp", "x\n")
        write(self.vault / "Laima/index.md", "[[Laima/design/a]]\n")
        write(self.vault / "Laima/user.md", "## Notes areas\n- `local/notes/`: the user's notes\n")
        result = run(self.vault, "--structure", "--detail", "unlisted-entry")
        self.assertEqual(
            sorted(line.split(":")[0] for line in warnings(result, "unlisted-entry")),
            ["WARN  .env", "WARN  Laima/scratch", "WARN  brainstorm"],
        )
        self.assertNotIn("EXAMPLE", result.stdout)

    def test_summary_names_every_item_once_per_class_and_points_once(self) -> None:
        ids = [f"2026-11-{1 + i % 28:02d}-task-number-{i:03d}" for i in range(60)]
        for tid in ids:
            write(self.vault / f"work/{tid}/{tid}.md", record(tid))
            write(self.vault / f"notes/{tid}.md", "x\n")
        for side in ("fixtures-a", "fixtures-b"):
            for i in range(3):
                write(self.vault / f"notes/pilot/{side}/child-{i}/AGENTS.md", "# Old\n")
        write(self.vault / "Laima/user.md", "## Notes areas\n- `notes`: the user's notes\n")
        result = run(self.vault, "--structure")
        collisions = warnings(result, "name-collision")
        self.assertEqual(len(collisions), 1, result.stdout)
        self.assertIn("60 task ids also name another file", collisions[0])
        for tid in ids:
            self.assertIn(tid, collisions[0])
        nested = warnings(result, "nested-instructions")
        self.assertEqual(sorted(line.split(":")[0] for line in nested),
                         ["WARN  notes/pilot/fixtures-a", "WARN  notes/pilot/fixtures-b"])
        self.assertEqual(result.stdout.count("§ Repair the vault's structure"), 1, result.stdout)
        detail = run(self.vault, "--structure", "--detail", "name-collision")
        self.assertEqual(len(warnings(detail, "name-collision")), 60, detail.stdout)

    def test_detail_requires_structure(self) -> None:
        self.assertEqual(run(self.vault, "--detail", "orphan-note").returncode, 2)

    def test_structure_is_opt_in(self) -> None:
        write(self.vault / "brainstorm/a.md", "x\n")
        write(self.vault / "notes/x/AGENTS.md", "# Old\n")
        result = run(self.vault, "--strict")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_structure_refuses_record_mode(self) -> None:
        tid = "2026-12-01-one"
        write(self.vault / f"work/{tid}/{tid}.md", record(tid))
        env = os.environ.copy()
        cmd = [sys.executable, str(SCRIPT), "--record", str(self.vault / f"work/{tid}/{tid}.md"), "--structure"]
        result = subprocess.run(cmd, env=env, text=True, capture_output=True)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
