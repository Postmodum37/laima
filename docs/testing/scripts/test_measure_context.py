"""Subprocess and in-process tests for .agents/skills/hygiene/scripts/measure-context."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import List

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "hygiene" / "scripts" / "measure-context"


def load_module():
    loader = importlib.machinery.SourceFileLoader("measure_context", str(SCRIPT))
    spec = importlib.util.spec_from_loader("measure_context", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


class MeasureContextTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.home = self.root / "home"
        self.repo = self.root / "repo"
        self.home.mkdir()
        self.repo.mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, base: Path, rel: str, text: str) -> Path:
        path = base / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_measure(self, *extra: str, direct: bool = False) -> subprocess.CompletedProcess:
        cmd: List[str] = [str(SCRIPT)] if direct else [sys.executable, str(SCRIPT)]
        cmd.extend(["--repo", str(self.repo), "--home", str(self.home), *extra])
        return subprocess.run(cmd, text=True, capture_output=True)

    def test_global_and_laima_totals_with_missing(self) -> None:
        self.write(self.home, ".codex/AGENTS.md", "a" * 10)
        self.write(self.home, ".claude/CLAUDE.md", "b" * 5)
        self.write(self.repo, "AGENTS.md", "c" * 20)
        self.write(self.repo, "persona.md", "d" * 7)
        self.write(self.repo, "local/Laima/user.md", "e" * 3)

        proc = self.run_measure()

        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("10  ~/.codex/AGENTS.md", proc.stdout)
        self.assertIn("~/.gemini/GEMINI.md (missing)", proc.stdout)
        self.assertIn("15 (2 files, 2 unique)", proc.stdout)
        self.assertIn("30 (3 files, 3 unique)", proc.stdout)
        self.assertNotIn("setup.md", proc.stdout)

    def test_symlinked_global_file_counted_once_in_total(self) -> None:
        target = self.write(self.home, ".codex/AGENTS.md", "a" * 10)
        link = self.home / ".claude" / "CLAUDE.md"
        link.parent.mkdir(parents=True)
        try:
            link.symlink_to(target)
        except OSError as exc:
            self.skipTest(f"symlinks unavailable: {exc}")

        proc = self.run_measure()

        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("10 (2 files, 1 unique)", proc.stdout)

    def test_skill_description_totals_and_largest(self) -> None:
        self.write(
            self.home,
            ".agents/skills/alpha/SKILL.md",
            '---\nname: alpha\ndescription: "Alpha desc"\n---\nBody\n',
        )
        self.write(
            self.home,
            ".agents/skills/beta/SKILL.md",
            "---\nname: beta\ndescription: Beta longer desc\n---\nBody\n",
        )
        self.write(
            self.home,
            ".agents/skills/gamma/SKILL.md",
            "---\nname: gamma\n---\nBody\n",
        )
        self.write(
            self.repo,
            ".agents/skills/core-one/SKILL.md",
            "---\nname: core-one\ndescription: Core\n---\nBody\n",
        )

        proc = self.run_measure()

        self.assertEqual(proc.returncode, 0, proc.stderr)
        global_line = next(line for line in proc.stdout.splitlines() if "global" in line)
        self.assertIn("3 files", global_line)
        self.assertIn(f"{len('Alpha desc') + len('Beta longer desc')} bytes", global_line)
        self.assertIn("largest: beta", global_line)
        laima_line = next(line for line in proc.stdout.splitlines() if "laima" in line.strip().split()[0:1])
        self.assertIn("1 files", laima_line)
        self.assertIn("core-one 4", laima_line)

    def test_symlinked_skill_counted_once(self) -> None:
        alpha = self.home / ".agents" / "skills" / "alpha"
        self.write(
            self.home,
            ".agents/skills/alpha/SKILL.md",
            "---\nname: alpha\ndescription: Alpha\n---\nBody\n",
        )
        try:
            (self.home / ".agents" / "skills" / "alias").symlink_to(alpha, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"symlinks unavailable: {exc}")

        proc = self.run_measure()

        self.assertEqual(proc.returncode, 0, proc.stderr)
        global_line = next(line for line in proc.stdout.splitlines() if "global" in line)
        self.assertIn("1 files", global_line)

    def test_missing_repo_dir_exits_2(self) -> None:
        cmd = [sys.executable, str(SCRIPT), "--repo", str(self.root / "nope"), "--home", str(self.home)]
        proc = subprocess.run(cmd, text=True, capture_output=True)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--repo", proc.stderr)

    def test_direct_execution(self) -> None:
        if not os.access(SCRIPT, os.X_OK):
            self.skipTest("script is not executable")
        proc = self.run_measure(direct=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Global instructions", proc.stdout)

    def test_json_output_structure_and_totals(self) -> None:
        self.write(self.home, ".codex/AGENTS.md", "a" * 10)
        self.write(self.home, ".claude/CLAUDE.md", "b" * 5)
        self.write(self.repo, "AGENTS.md", "c" * 20)
        self.write(self.repo, "persona.md", "d" * 7)
        self.write(self.repo, "local/Laima/AGENTS.md", "e" * 4)
        self.write(self.repo, "local/Laima/user.md", "f" * 3)
        self.write(
            self.home,
            ".agents/skills/alpha/SKILL.md",
            '---\nname: alpha\ndescription: "Alpha desc"\n---\nBody\n',
        )
        self.write(
            self.repo,
            ".agents/skills/core-one/SKILL.md",
            "---\nname: core-one\ndescription: Core\n---\nBody\n",
        )

        proc = self.run_measure("--json")

        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        glob = data["global_instructions"]
        self.assertEqual(glob["bytes_by_path"]["~/.codex/AGENTS.md"], 10)
        self.assertEqual(glob["bytes_by_path"]["~/.claude/CLAUDE.md"], 5)
        self.assertIsNone(glob["bytes_by_path"]["~/.gemini/GEMINI.md"])
        self.assertEqual(glob["total_bytes"], 15)
        self.assertEqual(glob["file_count"], 2)
        self.assertEqual(glob["unique_count"], 2)
        missing = [f for f in glob["files"] if f["missing"]]
        self.assertEqual([f["path"] for f in missing], ["~/.gemini/GEMINI.md"])
        laima = data["laima_startup"]
        self.assertEqual(laima["total_bytes"], 34)
        self.assertEqual(laima["bytes_by_path"]["AGENTS.md"], 20)
        self.assertEqual(laima["bytes_by_path"]["local/Laima/user.md"], 3)
        self.assertIsNone(laima["bytes_by_path"]["local/Laima/setup.md"])
        skills = data["skill_descriptions"]
        self.assertEqual(skills["global"]["skills"], {"alpha": len("Alpha desc")})
        self.assertEqual(skills["global"]["total_bytes"], len("Alpha desc"))
        self.assertEqual(skills["global"]["count"], 1)
        self.assertEqual(skills["laima"]["skills"], {"core-one": 4})
        self.assertEqual(skills["laima"]["total_bytes"], 4)
        # Text output must stay available and unchanged in shape.
        text = self.run_measure()
        self.assertIn("Global instructions", text.stdout)
        self.assertNotIn("{", text.stdout.splitlines()[1])

    def test_json_symlink_counted_once_in_total(self) -> None:
        target = self.write(self.home, ".codex/AGENTS.md", "a" * 10)
        link = self.home / ".claude" / "CLAUDE.md"
        link.parent.mkdir(parents=True)
        try:
            link.symlink_to(target)
        except OSError as exc:
            self.skipTest(f"symlinks unavailable: {exc}")

        proc = self.run_measure("--json")

        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        glob = data["global_instructions"]
        self.assertEqual(glob["total_bytes"], 10)
        self.assertEqual(glob["file_count"], 2)
        self.assertEqual(glob["unique_count"], 1)

    def test_json_missing_files_and_empty_catalogs(self) -> None:
        proc = self.run_measure("--json")

        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["global_instructions"]["total_bytes"], 0)
        self.assertEqual(data["global_instructions"]["file_count"], 0)
        self.assertTrue(
            all(f["missing"] for f in data["global_instructions"]["files"])
        )
        self.assertEqual(data["laima_startup"]["total_bytes"], 0)
        self.assertEqual(
            data["skill_descriptions"]["laima"],
            {"skills": {}, "total_bytes": 0, "total": 0, "count": 0},
        )

    def test_json_symlinked_skill_counted_once(self) -> None:
        alpha = self.home / ".agents" / "skills" / "alpha"
        self.write(
            self.home,
            ".agents/skills/alpha/SKILL.md",
            "---\nname: alpha\ndescription: Alpha\n---\nBody\n",
        )
        try:
            (self.home / ".agents" / "skills" / "alias").symlink_to(
                alpha, target_is_directory=True
            )
        except OSError as exc:
            self.skipTest(f"symlinks unavailable: {exc}")

        proc = self.run_measure("--json")

        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["skill_descriptions"]["global"]["count"], 1)
        self.assertEqual(list(data["skill_descriptions"]["global"]["skills"].values()), [5])

    def test_json_missing_home_exits_2(self) -> None:
        cmd = [
            sys.executable,
            str(SCRIPT),
            "--repo",
            str(self.repo),
            "--home",
            str(self.root / "nope"),
            "--json",
        ]
        proc = subprocess.run(cmd, text=True, capture_output=True)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--home", proc.stderr)
        self.assertNotIn("{", proc.stdout)

    def test_parse_description_variants(self) -> None:
        mod = load_module()
        self.assertEqual(
            mod.parse_description('---\ndescription: "Quoted desc"\n---\n'),
            "Quoted desc",
        )
        self.assertEqual(
            mod.parse_description("---\ndescription: 'Single quoted'\n---\n"),
            "Single quoted",
        )
        self.assertEqual(
            mod.parse_description("---\ndescription: >\n  folded one\n  folded two\n---\n"),
            "folded one folded two",
        )
        self.assertEqual(mod.parse_description("no frontmatter\n"), "")
        self.assertEqual(mod.parse_description("---\nname: x\n---\n"), "")
        self.assertEqual(mod.parse_description("---\ndescription: unclosed\n"), "")

    def test_parse_description_matches_check_core_on_blank_paragraph_and_edge_cases(self) -> None:
        mc = load_module()
        cc_path = REPO_ROOT / ".agents" / "skills" / "authoring" / "scripts" / "check-core"
        cc_loader = importlib.machinery.SourceFileLoader("check_core_blank_para", str(cc_path))
        cc_spec = importlib.util.spec_from_loader("check_core_blank_para", cc_loader)
        cc = importlib.util.module_from_spec(cc_spec)
        cc_loader.exec_module(cc)

        second_para = "x" * 860
        folded_blank = (
            "---\nname: sample\ndescription: >-\n"
            "  Use when first.\n\n"
            f"  {second_para}\n---\nBody\n"
        )
        self.assertEqual(mc.parse_description(folded_blank), f"Use when first.\n{second_para}")
        self.assertEqual(len(mc.parse_description(folded_blank).encode("utf-8")), 876)

        cases = [
            folded_blank,
            "---\nname: sample\ndescription: |-\n  line one\n\n  line two\n---\n",
            "---\nname: sample\ndescription: > # comment\n  part a\n  part b\n\n  part c\n---\n",
            '---\nname: sample\ndescription: "Say \\"hi\\" \\\\ ok" # note\n---\n',
            "---\nname: sample\ndescription: 'It''s fine' # note\n---\n",
            "---\nname: sample\ndescription: null\n---\n",
            "---\nname: sample\ndescription: ~\n---\n",
            "---\nname: sample\nnote: |\n  description: fake\ndescription: Real\n---\n",
        ]
        for sample in cases:
            cc_fields, _inv, _body = cc.parse_frontmatter(sample)
            cc_desc = (cc_fields or {}).get("description", "")
            mc_desc = mc.parse_description(sample)
            self.assertEqual(mc_desc, cc_desc, sample)
            self.assertEqual(len(mc_desc.encode("utf-8")), len(cc_desc.encode("utf-8")), sample)

        # Also verify end-to-end JSON byte reporting for the 876-byte folded scalar.
        self.write(self.repo, ".agents/skills/sample/SKILL.md", folded_blank)
        proc = self.run_measure("--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["skill_descriptions"]["laima"]["skills"]["sample"], 876)


    def test_volatile_top_lines_flagged_and_stable_file_clean(self) -> None:
        # Seeded fixture: volatile lines near the top of an always-loaded
        # file are flagged by kind; a stable file and a dated line below
        # the scanned top are not.
        self.write(
            self.repo,
            "local/Laima/setup.md",
            "updated: 2026-12-15\n"
            "Today: 3 open tasks\n"
            "Stable rules follow.\n"
            + "filler\n" * 17
            + "Dated 2026-01-01 below the top\n",
        )
        self.write(self.repo, "AGENTS.md", "Stable rules only.\nNo dates here.\n")

        proc = self.run_measure()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Volatile content near tops (first 20 lines)", proc.stdout)
        self.assertIn("local/Laima/setup.md:", proc.stdout)
        self.assertIn("1 dated: updated: 2026-12-15", proc.stdout)
        self.assertIn("2 today-state: Today: 3 open tasks", proc.stdout)
        self.assertNotIn("below the top", proc.stdout)
        self.assertNotIn("AGENTS.md:", proc.stdout.split("Skill descriptions")[0].split("Laima startup")[1])

        proc = self.run_measure("--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        flagged = data["volatile_content"]["flagged"]
        self.assertEqual(data["volatile_content"]["top_lines"], 20)
        self.assertEqual(list(flagged), ["local/Laima/setup.md"])
        self.assertEqual(
            [(h["line"], h["kind"]) for h in flagged["local/Laima/setup.md"]],
            [(1, "dated"), (2, "today-state")],
        )

    def test_volatile_count_kind_and_clean_run(self) -> None:
        self.write(self.repo, "AGENTS.md", "Currently 12 pending reports await review.\n")
        proc = self.run_measure("--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        flagged = json.loads(proc.stdout)["volatile_content"]["flagged"]
        self.assertEqual(flagged["AGENTS.md"][0]["kind"], "count")

        self.write(self.repo, "AGENTS.md", "Stable rules only.\n")
        proc = self.run_measure()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Volatile content near tops (first 20 lines)\n  none", proc.stdout)


if __name__ == "__main__":
    unittest.main()
