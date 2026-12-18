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

    def test_instruction_file_at_the_vault_root_is_reported_not_a_crash(self) -> None:
        write(self.vault / "CLAUDE.md", "# Root\n")
        result = run(self.vault, "--structure")
        self.assertNotIn("Traceback", result.stdout + result.stderr)
        found = warnings(result, "nested-instructions")
        self.assertEqual(len(found), 1, result.stdout + result.stderr)
        self.assertTrue(found[0].startswith("WARN  .: "), found[0])
        self.assertIn("CLAUDE.md (", found[0])  # the guides themselves mention the bare name: counted, never fewer

    def test_no_symbolic_link_is_followed_read_or_counted(self) -> None:
        tid = "2026-12-01-fix-login"
        write(self.vault / f"work/{tid}/{tid}.md", record(tid))
        outside = self.vault.parent / "outside"
        write(outside / "CLAUDE.md", "# Outside\n")
        write(outside / "note.md", "[[Laima/knowledge/lost-lesson]]\n")
        write(outside / "areas.md", "## Notes areas\n- `secret-dir`: mine\n- `notes`: mine\n")
        write(self.vault / "secret-dir/a.md", "x\n")
        write(self.vault / "notes/a.md", "x\n")
        write(self.vault / "Laima/knowledge/lost-lesson.md", "x\n")
        (self.vault / "Laima/user.md").unlink()
        os.symlink(outside / "areas.md", self.vault / "Laima/user.md")
        os.symlink(outside, self.vault / "notes/linked-dir")
        os.symlink(outside, self.vault / f"notes/{tid}")
        os.symlink(outside / "note.md", self.vault / "notes/linked-file.md")
        os.symlink(outside / "missing.md", self.vault / "notes/CLAUDE.md")
        os.symlink(outside / "areas.md", self.vault / "notes/linked.base")
        write(self.vault / "Laima/index.md", "[[notes/linked.base]] [[linked-file]]\n")
        result = run(self.vault, "--structure")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("ERROR Laima/user.md: incomplete-scan", result.stdout)
        self.assertEqual(len(warnings(result, "symlink")), 1, result.stdout)  # one line for the class
        links = warnings(run(self.vault, "--structure", "--detail", "symlink"), "symlink")
        self.assertEqual(
            sorted(line.split(":")[0] for line in links),
            ["WARN  Laima/user.md", f"WARN  notes/{tid}", "WARN  notes/CLAUDE.md", "WARN  notes/linked-dir",
             "WARN  notes/linked-file.md", "WARN  notes/linked.base"],
        )
        broken = "".join(warnings(result, "broken-link"))
        self.assertIn("notes/linked.base", broken)  # a link is no file for an index line to find
        self.assertIn("linked-file", broken)
        # Nothing behind a link counts: no instruction file, no task-named folder, no inbound link, no listed area.
        self.assertEqual(warnings(result, "nested-instructions"), [], result.stdout)
        self.assertEqual(warnings(result, "task-named-folder"), [], result.stdout)
        self.assertIn("knowledge/lost-lesson", "".join(warnings(result, "orphan-note")))
        self.assertIn("secret-dir", "".join(warnings(result, "unlisted-entry")))

    def test_a_linked_laima_folder_stops_the_run_before_anything_is_read(self) -> None:
        outside = self.vault.parent / "laima-elsewhere"
        os.rename(self.vault / "Laima", outside)
        os.symlink(outside, self.vault / "Laima")
        write(outside / "user.md", "## Notes areas\n- `secret-dir`: mine\n")
        write(outside / "outside-name.txt", "x\n")
        result = run(self.vault, "--structure")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("Laima/", result.stderr)
        self.assertIn("symbolic link", result.stderr)
        self.assertEqual(result.stdout, "")  # no finding, so no name from behind the link

    def test_symlinked_index_stops_its_checks_instead_of_misreporting(self) -> None:
        write(self.vault / "Laima/projects/demo.md", "---\nproject: demo\n---\n")
        real = self.vault.parent / "index-elsewhere.md"
        write(real, "## Projects\n[[demo]] [[gone]]\n")
        (self.vault / "Laima/index.md").unlink()
        os.symlink(real, self.vault / "Laima/index.md")
        result = run(self.vault, "--structure")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("ERROR Laima/index.md: incomplete-scan", result.stdout)
        self.assertEqual(warnings(result, "unindexed-project") + warnings(result, "broken-link"), [], result.stdout)

    def test_links_resolve_one_way_for_every_rule(self) -> None:
        tid = "2026-12-01-one"
        write(self.vault / f"work/{tid}/{tid}.md", record(tid))
        write(self.vault / f"work/{tid}/plan.md", "# Plan\n")
        for name in ("used", "Upper", "fenced-only", "spanned"):
            write(self.vault / f"Laima/knowledge/{name}.md", "x\n")
        write(self.vault / "Laima/projects/demo.md", "---\nproject: demo\n---\n")
        write(self.vault / "Laima/projects/listed.md", "---\nproject: listed\n---\n")
        write(
            self.vault / "Laima/index.md",
            "## Knowledge\n- [[knowledge/used]] and [[Upper.MD]] and `[[code-example]]` and [[   ]]\n"
            "- [[plan]] and [[work/2026-12-01-one/plan]] and [[../broken/demo]] and [[spanned\nacross]]\n"
            "```md\n[[fenced-only]]\n```\n"
            "- [[2026-12-01]] and [[2026-12-01-one]]\n"
            "## Projects\n[[Laima/projects/registry|registry]] [[listed]]\n",
        )
        write(self.vault / "Laima/log/2026-12-01.md", "# 2026-12-01\n")

        def labels(rule: str) -> List[str]:
            found = warnings(run(self.vault, "--structure", "--detail", rule), rule)
            return sorted(line.split(" — ")[0].split(": ")[0].split()[-1] + "|" + line.split(" — ")[1] for line in found)

        # [[plan]] is no note by name (only a task folder's working file); by path the same file is found. A
        # day's log and a task record are found by name.
        self.assertEqual(
            [line.split("|")[1] for line in labels("broken-link")],
            ["[[../broken/demo]] finds no file", "[[plan]] finds no file"],
        )
        self.assertEqual([line.split("|")[0] for line in labels("orphan-note")],
                         ["Laima/knowledge/fenced-only.md", "Laima/knowledge/spanned.md"])
        self.assertEqual([line.split("|")[0] for line in labels("unindexed-project")], ["Laima/projects/demo.md"])

    def test_comment_marks_and_short_fences_inside_code_hide_no_link(self) -> None:
        for name in ("between", "after", "quoted"):
            write(self.vault / f"Laima/knowledge/{name}.md", "x\n")
        write(
            self.vault / "Laima/index.md",
            "```md\n<!--\n```\n[[between]]\n```md\n-->\n```\n"
            "````md\n```\n[[quoted]]\n```\n````\n[[after]] and `<!--` then [[gone]] `-->`\n",
        )
        orphans = "".join(warnings(run(self.vault, "--structure"), "orphan-note"))
        broken = "".join(warnings(run(self.vault, "--structure"), "broken-link"))
        self.assertNotIn("between", orphans)
        self.assertNotIn("after", orphans)
        self.assertIn("knowledge/quoted", orphans)  # inside the four-backtick fence: an example, not a link
        self.assertIn("gone", broken)  # between two code spans, not inside a comment

    def test_notes_areas_take_only_the_path_that_opens_a_line(self) -> None:
        for name in (".env", "commented-dir", "notes", "kept", "one", "two", "three"):
            write(self.vault / name / "a.md" if name != ".env" else self.vault / name, "x\n")
        write(
            self.vault / "Laima/user.md",
            "## Notes areas\n- `local/notes/`: mine; never touch `.env` or `kept`\n<!-- - `commented-dir`: old -->\n"
            "- `one/`, `two` and `three/`: edit only on my word\n",
        )
        result = run(self.vault, "--structure", "--detail", "unlisted-entry")
        self.assertEqual(sorted(line.split(":")[0] for line in warnings(result, "unlisted-entry")),
                         ["WARN  .env", "WARN  commented-dir", "WARN  kept"])

    @unittest.skipIf(os.geteuid() == 0, "root reads every file")
    def test_files_that_are_not_notes_are_opened_only_to_count_citations(self) -> None:
        write(self.vault / "notes/keys.env", "TOKEN=1\n")
        write(self.vault / "Laima/user.md", "## Notes areas\n- `notes`: the user's notes\n")
        locked = self.vault / "notes/keys.env"
        locked.chmod(0)
        try:
            clean = run(self.vault, "--structure", "--strict")
            write(self.vault / "notes/old/AGENTS.md", "# Old\n")
            asked = run(self.vault, "--structure")
        finally:
            locked.chmod(0o644)
        self.assertEqual(clean.returncode, 0, clean.stdout)
        self.assertIn("ERROR notes/keys.env: incomplete-scan", asked.stdout)

    def test_detail_reports_and_notes_only_its_own_rule(self) -> None:
        write(self.vault / "brainstorm/a.md", "x\n")
        result = run(self.vault, "--structure", "--detail", "name-collision", "--strict")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("NOTE structure", result.stdout)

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
