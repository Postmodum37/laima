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

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "hygiene" / "scripts" / "measure-context"


def load_module():
    loader = importlib.machinery.SourceFileLoader("measure_context", str(SCRIPT))
    spec = importlib.util.spec_from_loader("measure_context", loader)
    mod = importlib.util.module_from_spec(spec)
    kept, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = kept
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
        self.assertIn("~/.omp/agent/AGENTS.md (missing)", proc.stdout)
        self.assertIn("~/.omp/agent/RULES.md (missing)", proc.stdout)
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

    def test_budgets_warn_or_fail_and_skip_closed_records(self) -> None:
        self.write(self.repo, "AGENTS.md", "a" * 10000)
        self.write(self.repo, "local/Laima/setup.md", "a" * 6001)
        self.write(self.repo, "local/Laima/user.md", "é" * 3001)
        self.write(self.repo, "persona.md", "a" * 10000)
        self.write(self.home, ".agents/skills/a/SKILL.md", "---\ndescription: " + "x" * 8001 + "\n---")
        self.write(self.repo, "local/work/1/1.md", "---\nclosed: null\n---\n" + "a" * 6001)
        self.write(self.repo, "local/work/2.md", "---\nclosed: 2020-01-01\n---\n" + "a" * 7000)
        proc = self.run_measure()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("WARNING", proc.stdout)
        strict = self.run_measure("--strict", "--json")
        self.assertEqual(strict.returncode, 1, strict.stderr)
        data = json.loads(strict.stdout)
        self.assertEqual(data["open_records"], {"1": 6022})
        self.assertEqual({row["name"] for row in data["over_budget"]}, {
            "local/Laima/setup.md", "local/Laima/user.md", "startup", "global descriptions", "record 1"
        })

    def test_strict_at_limit_and_incomplete_scan(self) -> None:
        self.write(self.repo, "AGENTS.md", "x" * 10000)
        self.assertEqual(self.run_measure("--strict").returncode, 0)
        self.write(self.repo, "local/work/1.md", "broken")
        proc = self.run_measure("--strict")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("cannot read", proc.stderr)

    def test_overruns_prints_only_warnings_and_stays_silent_when_clean(self) -> None:
        self.write(self.repo, "AGENTS.md", "x" * 500)
        clean = self.run_measure("--overruns")
        self.assertEqual(clean.returncode, 0, clean.stderr)
        self.assertEqual(clean.stdout, "")

        self.write(self.repo, "local/Laima/setup.md", "s" * 6050)
        self.write(self.home, ".agents/skills/a/SKILL.md", "---\ndescription: " + "y" * 8050 + "\n---")
        over = self.run_measure("--overruns")
        self.assertEqual(over.returncode, 0, over.stderr)
        lines = over.stdout.strip().splitlines()
        self.assertEqual(len(lines), 2, over.stdout)
        self.assertTrue(all(ln.startswith("WARNING ") for ln in lines), over.stdout)
        self.assertIn("WARNING local/Laima/setup.md: 6050 > 6000 bytes", over.stdout)
        self.assertIn("WARNING global descriptions: 8050 > 8000 bytes", over.stdout)
        self.assertNotIn("Global instructions", over.stdout)
        self.assertEqual(self.run_measure("--overruns", "--strict").returncode, 1)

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
        self.write(self.home, ".omp/agent/AGENTS.md", "o" * 6)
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
        self.assertEqual(glob["bytes_by_path"]["~/.omp/agent/AGENTS.md"], 6)
        self.assertIsNone(glob["bytes_by_path"]["~/.omp/agent/RULES.md"])
        self.assertEqual(glob["total_bytes"], 21)
        self.assertEqual(glob["file_count"], 3)
        self.assertEqual(glob["unique_count"], 3)
        missing = [f for f in glob["files"] if f["missing"]]
        self.assertEqual(
            [f["path"] for f in missing],
            ["~/.gemini/GEMINI.md", "~/.omp/agent/RULES.md"],
        )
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
        kept, sys.dont_write_bytecode = sys.dont_write_bytecode, True
        try:
            cc_loader.exec_module(cc)
        finally:
            sys.dont_write_bytecode = kept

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

    def test_git_repo_excludes_untracked_and_gitignored_my_skills_from_core(self) -> None:
        git_env = {
            **os.environ,
            "GIT_AUTHOR_NAME": "Sam Example",
            "GIT_AUTHOR_EMAIL": "sam@example.invalid",
            "GIT_COMMITTER_NAME": "Sam Example",
            "GIT_COMMITTER_EMAIL": "sam@example.invalid",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        for key in (
            "GIT_DIR",
            "GIT_WORK_TREE",
            "GIT_COMMON_DIR",
            "GIT_INDEX_FILE",
            "GIT_OBJECT_DIRECTORY",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        ):
            git_env.pop(key, None)

        def git(*args: str) -> None:
            subprocess.run(
                ["git", "-C", str(self.repo), *args],
                env=git_env,
                check=True,
                capture_output=True,
                text=True,
            )

        git("init", "-q", "-b", "main")
        self.write(self.repo, ".gitignore", "/local/**\n/.agents/skills/my-*\n")
        self.write(
            self.repo,
            ".agents/skills/core-one/SKILL.md",
            "---\nname: core-one\ndescription: Core skill\n---\nBody\n",
        )
        git("add", ".gitignore", ".agents/skills/core-one/SKILL.md")
        git("commit", "-q", "-m", "core: add core-one")

        # Add a gitignored my-* symlink (mirroring local/Laima/skills/my-*) and untracked dirs.
        local_target = self.repo / "local/Laima/skills/my-peer-lessons"
        self.write(
            self.repo,
            "local/Laima/skills/my-peer-lessons/SKILL.md",
            "---\nname: my-peer-lessons\ndescription: " + ("x" * 221) + "\n---\nBody\n",
        )
        try:
            (self.repo / ".agents/skills/my-peer-lessons").symlink_to(
                local_target, target_is_directory=True
            )
        except OSError as exc:
            self.skipTest(f"symlinks unavailable: {exc}")
        self.write(
            self.repo,
            ".agents/skills/my-local-dir/SKILL.md",
            "---\nname: my-local-dir\ndescription: " + ("y" * 50) + "\n---\nBody\n",
        )
        self.write(
            self.repo,
            ".agents/skills/scratch-untracked/SKILL.md",
            "---\nname: scratch-untracked\ndescription: " + ("z" * 30) + "\n---\nBody\n",
        )

        proc = self.run_measure("--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        skills = data["skill_descriptions"]
        self.assertEqual(skills["laima"]["skills"], {"core-one": 10})
        self.assertEqual(skills["laima"]["total_bytes"], 10)
        self.assertEqual(skills["laima"]["count"], 1)
        self.assertEqual(
            skills["local"]["skills"],
            {"my-local-dir": 50, "my-peer-lessons": 221, "scratch-untracked": 30},
        )
        self.assertEqual(skills["local"]["total_bytes"], 301)

        text = self.run_measure()
        self.assertEqual(text.returncode, 0, text.stderr)
        laima_line = next(ln for ln in text.stdout.splitlines() if ln.strip().startswith("laima "))
        local_line = next(ln for ln in text.stdout.splitlines() if ln.strip().startswith("local "))
        self.assertIn("1 files  10 bytes", laima_line)
        self.assertIn("3 files  301 bytes", local_line)

    def test_non_git_fallback_excludes_my_skills_from_core(self) -> None:
        self.write(
            self.repo,
            ".agents/skills/core-one/SKILL.md",
            "---\nname: core-one\ndescription: Core\n---\nBody\n",
        )
        self.write(
            self.repo,
            ".agents/skills/my-custom/SKILL.md",
            "---\nname: my-custom\ndescription: " + ("m" * 20) + "\n---\nBody\n",
        )
        proc = self.run_measure("--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["skill_descriptions"]["laima"]["skills"], {"core-one": 4})
        self.assertEqual(data["skill_descriptions"]["local"]["skills"], {"my-custom": 20})


if __name__ == "__main__":
    unittest.main()
