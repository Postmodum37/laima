"""Subprocess tests for .agents/skills/authoring/scripts/check-core."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "authoring" / "scripts" / "check-core"
FAKE_USER_PATH = "/" + "Users/alice/workspace/secret"
FAKE_HOME_PATH = "/" + "home/bob/notes"


def _git_env() -> Dict[str, str]:
    env = os.environ.copy()
    env.update(
        {
            "GIT_AUTHOR_NAME": "Sam Example",
            "GIT_AUTHOR_EMAIL": "sam@example.invalid",
            "GIT_COMMITTER_NAME": "Sam Example",
            "GIT_COMMITTER_EMAIL": "sam@example.invalid",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
        }
    )
    return env


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        env=_git_env(),
        text=True,
        capture_output=True,
        check=True,
    )


def _init_core_repo(repo: Path) -> None:
    _git(repo, "init", "-q", "-b", "main")
    (repo / ".gitignore").write_text(
        "/local/**\n"
        "!/local/work/\n"
        "!/local/work/AGENTS.md\n"
        "!/local/Laima/\n"
        "!/local/Laima/AGENTS.md\n"
        "!/local/Laima/log/\n"
        "!/local/Laima/log/AGENTS.md\n"
        "!/local/Laima/knowledge/\n"
        "!/local/Laima/knowledge/AGENTS.md\n"
        "!/local/Laima/projects/\n"
        "!/local/Laima/projects/AGENTS.md\n"
        "/.agents/skills/my-*\n"
        "/.claude/skills/my-*\n",
        encoding="utf-8",
    )
    (repo / "AGENTS.md").write_text(
        "# Laima\n\n"
        "## Folder map\n\n"
        "| Path | Holds |\n"
        "|-|-|\n"
        "| `roles/` ★ | One file per role |\n"
        "| `workflows/` ★ | Workflows |\n"
        "| `local/work/` ★ | Task records |\n",
        encoding="utf-8",
    )
    (repo / "roles").mkdir(parents=True)
    (repo / "roles" / "AGENTS.md").write_text("# Roles\n", encoding="utf-8")
    (repo / "workflows").mkdir(parents=True)
    (repo / "workflows" / "AGENTS.md").write_text("# Workflows\n", encoding="utf-8")
    (repo / "workflows" / "build.md").write_text(
        "# Build\n\n"
        "check the whole change (`git diff <base>..<head>`) against `Asked`\n",
        encoding="utf-8",
    )
    (repo / "workflows" / "investigate.md").write_text(
        "# Investigate\n\nstop on decisive evidence\n"
        "After two checks on the same assumption without new evidence, stop.\n",
        encoding="utf-8",
    )
    (repo / "roles" / "builder.md").write_text(
        "# Builder\n\n"
        "The done condition above is the whole bar. Do not add checks.\n",
        encoding="utf-8",
    )
    (repo / "roles" / "reviewer.md").write_text(
        "# Reviewer\n\n"
        "The done condition above is the whole bar. Do not add checks.\n",
        encoding="utf-8",
    )
    (repo / "local" / "work").mkdir(parents=True)
    (repo / "local" / "work" / "AGENTS.md").write_text("# Work\n", encoding="utf-8")
    skill_dir = repo / ".agents" / "skills" / "demo"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(
        "---\n"
        "name: demo\n"
        "description: Use when testing core checks.\n"
        "---\n\n"
        "# Demo\n\n"
        "Do the thing.\n\n"
        "Verified: 2026-01-01, Codex 0.170.0.\n",
        encoding="utf-8",
    )
    (skill_dir / "reference.md").write_text("# Demo reference\n", encoding="utf-8")
    adapter_ref = repo / "adapters" / "multiplexers" / "demo"
    adapter_ref.mkdir(parents=True)
    (adapter_ref / "reference.md").write_text("# Adapter reference\n", encoding="utf-8")
    (repo / "adapters" / "multiplexers" / "demo.md").write_text(
        "# Demo multiplexer\n\n"
        "## Capabilities\n\n"
        "| Capability | Kind | Detail |\n"
        "|---|---|---|\n"
        "| List sessions | native | `demo ls --json` lists live sessions |\n"
        "| Read a session | native | `demo read <address>` prints the screen |\n"
        "| Send a message | native | `demo send <address> '<text>'` delivers text |\n"
        "| Blocked detection | native | `demo get <address> --json` shows blocked state |\n"
        "| Wait/notify | fallback | No wake event; core collects the numbered report file on return |\n",
        encoding="utf-8",
    )
    (repo / "adapters" / "harnesses").mkdir(parents=True, exist_ok=True)
    (repo / "adapters" / "harnesses" / "demo.md").write_text(
        "# Demo harness\n\n"
        "## Capabilities\n\n"
        "| Capability | Kind | Detail |\n"
        "|---|---|---|\n"
        "| Lifecycle hooks | fallback | No lifecycle hooks; core rereads startup files manually |\n"
        "| Session log | native | `~/.demo/sessions/<id>.jsonl` holds the transcript |\n"
        "| Worker report-back | native | `demo report '<file>'` sends the report to the lead |\n"
        "| Remaining usage | n/a | No usage window; the user states the allowance |\n",
        encoding="utf-8",
    )
    claude_skills = repo / ".claude" / "skills"
    claude_skills.mkdir(parents=True)
    os.symlink("../../.agents/skills/demo", claude_skills / "demo")

    _git(repo, "add", "-A")
    _git(
        repo,
        "commit",
        "-q",
        "-m",
        "core: Initialize fixture repo\n\n"
        "Initial test fixture for check-core.\n\n"
        "Checks: unit fixture setup.\n",
    )


def _commit(repo: Path, message: str, force_paths: Optional[List[str]] = None) -> str:
    if force_paths:
        _git(repo, "add", "-f", *force_paths)
    else:
        _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", message)
    return _git(repo, "rev-parse", "--short", "HEAD").stdout.strip()


def _run_check(
    repo: Optional[Path],
    *args: str,
    direct: bool = False,
) -> subprocess.CompletedProcess:
    cmd: List[str] = [str(SCRIPT)] if direct else [sys.executable, str(SCRIPT)]
    if repo is not None:
        cmd.extend(["--repo", str(repo)])
    cmd.extend(args)
    return subprocess.run(cmd, env=_git_env(), text=True, capture_output=True)


class CheckCoreTests(unittest.TestCase):
    def test_clean_repo_and_valid_commit_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/demo")
            (repo / "roles" / "builder.md").write_text(
                "# Builder fixture\n\n"
                "The done condition above is the whole bar. Do not add checks.\n",
                encoding="utf-8",
            )
            _commit(
                repo,
                "roles: Add builder fixture\n\n"
                "Adds a short role file for testing.\n\n"
                "Checks: unittest.\n"
                "Not run: live harness run (unit fixture).\n",
            )
            res = _run_check(repo, "--all", "--author", "Sam Example", direct=True)
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            self.assertIn("COMMITS 1", res.stdout)
            self.assertIn("Sam Example <sam@example.invalid>", res.stdout)
            self.assertIn("PASS", res.stdout)

    def test_dirty_tree_fails_by_default_and_passes_with_flags(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            (repo / "roles" / "draft.md").write_text("# Draft\n", encoding="utf-8")

            res = _run_check(repo)
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("dirty-tree", res.stdout)

            res_allow = _run_check(repo, "--allow-dirty")
            self.assertEqual(res_allow.returncode, 0, msg=res_allow.stdout + res_allow.stderr)

            res_files = _run_check(repo, "--files-only")
            self.assertEqual(res_files.returncode, 0, msg=res_files.stdout + res_files.stderr)

    def test_vault_isolation_blocks_private_local_and_allows_whitelisted(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/local")

            # Editing whitelisted local/work/AGENTS.md passes.
            (repo / "local" / "work" / "AGENTS.md").write_text(
                "# Work\n\nUpdated rule.\n", encoding="utf-8"
            )
            _commit(
                repo,
                "work: Update work guide\n\n"
                "Whitelisted local guide change.\n\n"
                "Checks: unittest.\n",
            )
            ok = _run_check(repo)
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

            # Force-staging a private task record under local/work/ fails.
            private_rec = repo / "local" / "work" / "2026-01-01-x.md"
            private_rec.write_text("# Secret task\n", encoding="utf-8")
            _git(repo, "add", "-f", "local/work/2026-01-01-x.md")
            bad = _run_check(repo, "--files-only")
            self.assertEqual(bad.returncode, 1, msg=bad.stdout + bad.stderr)
            self.assertIn("vault-leak", bad.stdout)

    def test_bad_commit_subjects(self) -> None:
        cases = [
            ("Fix wrap", "subject-area"),
            ("core: Trailing period.", "subject-period"),
            ("core: " + "a" * 70, "subject-len"),
        ]
        for subject, expected_rule in cases:
            with self.subTest(expected_rule=expected_rule):
                with tempfile.TemporaryDirectory() as td:
                    repo = Path(td)
                    _init_core_repo(repo)
                    _git(repo, "checkout", "-q", "-b", "feat/subj")
                    (repo / "roles" / "x.md").write_text("# X\n", encoding="utf-8")
                    _commit(repo, f"{subject}\n\nBody.\n\nChecks: unittest.\n")
                    res = _run_check(repo)
                    self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
                    self.assertIn(expected_rule, res.stdout)

    def test_commit_body_wrap_and_url_exemption(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/body")
            (repo / "roles" / "a.md").write_text("# A\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Add file with long URL\n\n"
                "See https://example.invalid/" + "x" * 60 + "\n"
                "    " + "indented_command " * 6 + "\n\n"
                "Checks: unittest.\n",
            )
            ok = _run_check(repo)
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

            (repo / "roles" / "b.md").write_text("# B\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Add file with unwrapped body\n\n"
                + ("word " * 18).strip()
                + "\n\nChecks: unittest.\n",
            )
            bad = _run_check(repo)
            self.assertEqual(bad.returncode, 1, msg=bad.stdout + bad.stderr)
            self.assertIn("body-len", bad.stdout)

    def test_missing_checks_and_empty_not_run(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/checks")
            (repo / "roles" / "a.md").write_text("# A\n", encoding="utf-8")
            _commit(repo, "roles: Missing checks line\n\nJust a body.\n")
            res1 = _run_check(repo)
            self.assertEqual(res1.returncode, 1)
            self.assertIn("checks-missing", res1.stdout)

        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/notrun")
            (repo / "roles" / "a.md").write_text("# A\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Empty not run\n\nBody.\n\nChecks: unittest.\nNot run:\n",
            )
            res2 = _run_check(repo)
            self.assertEqual(res2.returncode, 1)
            self.assertIn("not-run-empty", res2.stdout)

    def test_machine_path_leaks_and_literal_regex_exemption(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/paths")
            # Literal grep regex in docs must pass.
            (repo / "roles" / "doc.md").write_text(
                "# Doc\n\nRun `grep -n -E '" + "/Users/" + "|/home/' <file>`.\n",
                encoding="utf-8",
            )
            _commit(
                repo,
                "roles: Document path check regex\n\n"
                "Documents the literal grep pattern.\n\n"
                "Checks: unittest.\n",
            )
            ok = _run_check(repo)
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

            # Machine path in commit message fails.
            (repo / "roles" / "doc2.md").write_text("# Doc2\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Leak in message\n\n"
                f"Saw issue in {FAKE_USER_PATH}.\n\n"
                "Checks: unittest.\n",
            )
            bad_msg = _run_check(repo)
            self.assertEqual(bad_msg.returncode, 1)
            self.assertIn("machine-path", bad_msg.stdout)

        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/diffleak")
            (repo / "roles" / "leak.md").write_text(
                f"# Leak\n\nPath: {FAKE_HOME_PATH}\n", encoding="utf-8"
            )
            _commit(
                repo,
                "roles: Add file with path leak\n\n"
                "Adds a leaked home path in diff.\n\n"
                "Checks: unittest.\n",
            )
            bad_diff = _run_check(repo)
            self.assertEqual(bad_diff.returncode, 1)
            self.assertIn("machine-path", bad_diff.stdout)

    def test_prose_wrap_and_exemptions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/wrap")
            long_cmd = "`" + "command --flag value " * 7 + "`"
            (repo / "roles" / "exempt.md").write_text(
                "---\n"
                "description: " + "x" * 130 + "\n"
                "---\n\n"
                "| col1 | " + "table text " * 14 + " |\n"
                "```sh\n"
                + "echo " + "z" * 130 + "\n"
                "```\n"
                "    " + ("code_line " * 15).strip() + "\n"
                "See https://example.invalid/" + "p" * 110 + "\n"
                f"Run {long_cmd}\n"
                "Verified: 2026-01-01, " + ("notes " * 25).strip() + "\n",
                encoding="utf-8",
            )
            _commit(
                repo,
                "roles: Add exempt long lines\n\n"
                "Tables, fences, commands, URLs and Verified stay one line.\n\n"
                "Checks: unittest.\n",
            )
            ok = _run_check(repo)
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

            # Real prose > 120 chars fails.
            (repo / "roles" / "unwrapped.md").write_text(
                "# Unwrapped\n\n" + ("prose " * 25).strip() + "\n",
                encoding="utf-8",
            )
            _commit(
                repo,
                "roles: Add unwrapped prose\n\n"
                "Triggers prose-wrap.\n\n"
                "Checks: unittest.\n",
            )
            bad = _run_check(repo)
            self.assertEqual(bad.returncode, 1, msg=bad.stdout + bad.stderr)
            self.assertIn("prose-wrap", bad.stdout)

    def test_claude_md_forbidden(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            (repo / "CLAUDE.md").write_text("# Bad\n", encoding="utf-8")
            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1)
            self.assertIn("claude-md", res.stdout)

    def test_agents_md_size_warn_and_error(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            base = (repo / "AGENTS.md").read_text(encoding="utf-8")

            def padded_to(target: int) -> str:
                text = base
                while len(text.encode("utf-8")) < target:
                    text += "a" * 80 + "\n"
                return text

            # >= 13,000 B warns but exits 0.
            (repo / "AGENTS.md").write_text(padded_to(13500), encoding="utf-8")
            warn_res = _run_check(repo, "--files-only")
            self.assertEqual(warn_res.returncode, 0, msg=warn_res.stdout + warn_res.stderr)
            self.assertIn("WARN  AGENTS.md: agents-size", warn_res.stdout)

            # >= 14,000 B errors and exits 1.
            (repo / "AGENTS.md").write_text(padded_to(14500), encoding="utf-8")
            err_res = _run_check(repo, "--files-only")
            self.assertEqual(err_res.returncode, 1, msg=err_res.stdout + err_res.stderr)
            self.assertIn("ERROR AGENTS.md: agents-size", err_res.stdout)

    def test_agents_size_cap_ratchet(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            base = (repo / "AGENTS.md").read_text(encoding="utf-8")

            def padded_to(target: int) -> str:
                text = base
                while len(text.encode("utf-8")) < target:
                    text += "a" * 80 + "\n"
                return text

            # Past warn 13,000 only: rc 0 with WARN.
            (repo / "AGENTS.md").write_text(padded_to(13500), encoding="utf-8")
            warn_res = _run_check(repo, "--files-only")
            self.assertEqual(warn_res.returncode, 0, msg=warn_res.stdout + warn_res.stderr)
            self.assertIn("WARN  AGENTS.md: agents-size", warn_res.stdout)

            # Past error 14,000: rc 1.
            (repo / "AGENTS.md").write_text(padded_to(14500), encoding="utf-8")
            err_res = _run_check(repo, "--files-only")
            self.assertEqual(err_res.returncode, 1, msg=err_res.stdout + err_res.stderr)
            self.assertIn("ERROR AGENTS.md: agents-size", err_res.stdout)
            self.assertIn("agents-size", err_res.stdout)

    def test_workflow_role_file_size_caps(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            # workflows/review.md error cap is 4,700 B.
            review = repo / "workflows" / "review.md"
            text = "# Review\n\n"
            while len(text.encode("utf-8")) < 4800:
                text += "a" * 80 + "\n"
            review.write_text(text, encoding="utf-8")
            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("file-size", res.stdout)

            # A roles/lead.md under its warn cap passes.
            review.unlink()
            (repo / "roles" / "lead.md").write_text("# Lead\n", encoding="utf-8")
            ok = _run_check(repo, "--files-only")
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

    def test_unlisted_file_default_cap(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            # Unlisted workflows/*.md default error cap is 5,000 B.
            text = "# Newflow\n\n"
            while len(text.encode("utf-8")) < 5100:
                text += "a" * 80 + "\n"
            (repo / "workflows" / "newflow.md").write_text(text, encoding="utf-8")
            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("file-size", res.stdout)

    def test_required_phrase_missing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            (repo / "workflows" / "build.md").write_text(
                "# Build\n\nSomething else.\n", encoding="utf-8"
            )
            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("required-phrase", res.stdout)
            self.assertIn("build-whole-change", res.stdout)

    def test_required_phrase_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            (repo / "workflows" / "investigate.md").unlink()
            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("required-phrase", res.stdout)
            self.assertIn("investigate-stop-rule", res.stdout)

    def test_skill_limits_frontmatter_and_verified(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            skill_md = repo / ".agents" / "skills" / "demo" / "SKILL.md"

            # Description >= 1024 chars -> error.
            skill_md.write_text(
                "---\n"
                "name: demo\n"
                "description: " + "d" * 1024 + "\n"
                "---\n\n# Demo\n\nVerified: 2026-01-01, Codex 0.170.0.\n",
                encoding="utf-8",
            )
            r1 = _run_check(repo, "--files-only")
            self.assertEqual(r1.returncode, 1)
            self.assertIn("skill-description-len", r1.stdout)

            # Body >= 20,000 chars -> error.
            skill_md.write_text(
                "---\n"
                "name: demo\n"
                "description: Use when testing.\n"
                "---\n\n# Demo\n\n"
                + ("line of text\n" * 1600)
                + "\nVerified: 2026-01-01, Codex 0.170.0.\n",
                encoding="utf-8",
            )
            r2 = _run_check(repo, "--files-only")
            self.assertEqual(r2.returncode, 1)
            self.assertIn("skill-size", r2.stdout)

            # Missing Verified: line and wrong name -> both reported.
            skill_md.write_text(
                "---\n"
                "name: wrong-name\n"
                "description: Use when testing.\n"
                "---\n\n# Demo\n",
                encoding="utf-8",
            )
            r3 = _run_check(repo, "--files-only")
            self.assertEqual(r3.returncode, 1)
            self.assertIn("skill-name", r3.stdout)
            self.assertIn("skill-verified", r3.stdout)

    def test_skill_symlink_missing_and_dangling(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            (repo / ".claude" / "skills" / "demo").unlink()
            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1)
            self.assertIn("skill-symlink", res.stdout)

            # Restore demo, add dangling unmatched link.
            os.symlink("../../.agents/skills/demo", repo / ".claude" / "skills" / "demo")
            os.symlink("../../.agents/skills/ghost", repo / ".claude" / "skills" / "ghost")
            res2 = _run_check(repo, "--files-only")
            self.assertEqual(res2.returncode, 1)
            self.assertIn("ghost", res2.stdout)

            # User-local my-* links are ignored.
            (repo / ".claude" / "skills" / "ghost").unlink()
            os.symlink("../../local/Laima/skills/my-tool", repo / ".claude" / "skills" / "my-tool")
            res3 = _run_check(repo, "--files-only")
            self.assertEqual(res3.returncode, 0, msg=res3.stdout + res3.stderr)

    def test_folder_map_parity(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            (repo / "widgets").mkdir()
            (repo / "widgets" / "AGENTS.md").write_text("# Widgets\n", encoding="utf-8")
            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1)
            self.assertIn("folder-map", res.stdout)
            self.assertIn("widgets/", res.stdout)

    def test_single_commit_no_upstream_and_origin_main_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            # Single commit on main, no upstream -> skips commit check cleanly.
            res = _run_check(repo)
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            self.assertIn("info: no commit range", res.stdout)

            # Add origin/main ref pointing at current main, then commit on main.
            main_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()
            _git(repo, "update-ref", "refs/remotes/origin/main", main_sha)
            (repo / "roles" / "r.md").write_text("# R\n", encoding="utf-8")
            _commit(repo, "roles: Add r\n\nBody.\n\nChecks: unittest.\n")
            res2 = _run_check(repo)
            self.assertEqual(res2.returncode, 0, msg=res2.stdout + res2.stderr)
            self.assertIn("COMMITS 1", res2.stdout)

    def test_author_mismatch_and_invalid_range(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/auth")
            (repo / "roles" / "a.md").write_text("# A\n", encoding="utf-8")
            _commit(repo, "roles: Add a\n\nBody.\n\nChecks: unittest.\n")

            bad_auth = _run_check(repo, "--author", "Other Person")
            self.assertEqual(bad_auth.returncode, 1)
            self.assertIn("author", bad_auth.stdout)

            bad_range = _run_check(repo, "--range", "nonexistent..HEAD")
            self.assertEqual(bad_range.returncode, 2)
            self.assertIn("check-core:", bad_range.stderr)

    def test_diff_check_catches_trailing_whitespace(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/ws")
            (repo / "roles" / "ws.md").write_text("# WS   \n", encoding="utf-8")
            _commit(repo, "roles: Add trailing whitespace\n\nBody.\n\nChecks: unittest.\n")
            res = _run_check(repo)
            self.assertEqual(res.returncode, 1)
            self.assertIn("diff-check", res.stdout)

    def test_add_then_delete_utf8_vault_and_plusplus_leak_in_history(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/history-leaks")

            # Commit 1: force-add UTF-8 private file and a core line starting with `++ `.
            utf8_priv = repo / "local" / "work" / "2026-01-01-\u00e9.md"
            utf8_priv.write_text("# Private\n", encoding="utf-8")
            core_note = repo / "roles" / "temp.md"
            core_note.write_text(f"# Temp\n\n++ {FAKE_HOME_PATH}\n", encoding="utf-8")
            _git(repo, "add", "-f", "local/work/2026-01-01-\u00e9.md")
            _git(repo, "add", "roles/temp.md")
            _git(
                repo,
                "commit",
                "-q",
                "-m",
                "roles: Add temporary files\n\nTemporary commit.\n\nChecks: unittest.\n",
            )

            # Commit 2: remove both so HEAD working tree looks clean.
            utf8_priv.unlink()
            core_note.unlink()
            _commit(
                repo,
                "roles: Remove temporary files\n\nCleanup commit.\n\nChecks: unittest.\n",
            )

            res = _run_check(repo)
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("vault-leak", res.stdout)
            self.assertIn("machine-path", res.stdout)

    def test_range_uses_tip_snapshot_and_handles_spaces_in_filenames(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/snapshots")

            spaced = repo / "roles" / "with space.md"
            spaced.write_text("# Spaced\n\n" + ("word " * 26).strip() + "\n", encoding="utf-8")
            first = _commit(
                repo,
                "roles: Add spaced file with long line\n\nLong prose line.\n\nChecks: unittest.\n",
            )

            # Default diff mode (without --all) must catch the spaced filename.
            res_first_head = _run_check(repo)
            self.assertEqual(res_first_head.returncode, 1, msg=res_first_head.stdout + res_first_head.stderr)
            self.assertIn("prose-wrap", res_first_head.stdout)

            # Commit 2 shortens the line on disk/HEAD.
            spaced.write_text("# Spaced\n\nShort line.\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Wrap long line in spaced file\n\nFixes wrap.\n\nChecks: unittest.\n",
            )

            # Checking main..HEAD passes, while checking main..<first> still fails against <first>'s blob.
            res_head = _run_check(repo, "--range", "main..HEAD")
            self.assertEqual(res_head.returncode, 0, msg=res_head.stdout + res_head.stderr)

            res_old_range = _run_check(repo, "--range", f"main..{first}")
            self.assertEqual(res_old_range.returncode, 1, msg=res_old_range.stdout + res_old_range.stderr)
            self.assertIn("prose-wrap", res_old_range.stdout)

    def test_files_only_checks_staged_index_blob_independently_of_disk(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            target = repo / "roles" / "staged.md"
            target.write_text(f"# Staged\n\nLeak: {FAKE_USER_PATH}\n", encoding="utf-8")
            _git(repo, "add", "roles/staged.md")
            # Fix only the unstaged working-tree copy; staged index blob still has the leak.
            target.write_text("# Staged\n\nClean on disk.\n", encoding="utf-8")

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("staged:roles/staged.md", res.stdout)
            self.assertIn("machine-path", res.stdout)

    def test_files_only_catches_staged_structural_faults_hidden_by_disk(self) -> None:
        # 1. Staged empty skill description fixed only on disk.
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            skill_md = repo / ".agents" / "skills" / "demo" / "SKILL.md"
            good = skill_md.read_text(encoding="utf-8")
            skill_md.write_text(
                "---\nname: demo\ndescription:\n---\n\n# Demo\n\nVerified: 2026-01-01, Codex 0.170.0.\n",
                encoding="utf-8",
            )
            _git(repo, "add", ".agents/skills/demo/SKILL.md")
            skill_md.write_text(good, encoding="utf-8")

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("staged:.agents/skills/demo/SKILL.md", res.stdout)
            self.assertIn("skill-description", res.stdout)

        # 2. Staged CLAUDE.md deleted on disk + staged oversized AGENTS.md fixed on disk.
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            claude = repo / "CLAUDE.md"
            claude.write_text("# Bad\n", encoding="utf-8")
            _git(repo, "add", "CLAUDE.md")
            claude.unlink()

            agents = repo / "AGENTS.md"
            good_agents = agents.read_text(encoding="utf-8")
            agents.write_text(good_agents + ("\n" + "a" * 80) * 310, encoding="utf-8")
            _git(repo, "add", "AGENTS.md")
            agents.write_text(good_agents, encoding="utf-8")

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("staged:CLAUDE.md", res.stdout)
            self.assertIn("claude-md", res.stdout)
            self.assertIn("staged:AGENTS.md", res.stdout)
            self.assertIn("agents-size", res.stdout)

        # 3. Staged bad skill symlink and staged folder-map drift fixed only on disk.
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            link = repo / ".claude" / "skills" / "demo"
            link.unlink()
            os.symlink("../../.agents/skills/wrong", link)
            _git(repo, "add", ".claude/skills/demo")
            link.unlink()
            os.symlink("../../.agents/skills/demo", link)

            (repo / "widgets").mkdir()
            (repo / "widgets" / "AGENTS.md").write_text("# Widgets\n", encoding="utf-8")
            _git(repo, "add", "widgets/AGENTS.md")
            agents = repo / "AGENTS.md"
            agents.write_text(
                agents.read_text(encoding="utf-8") + "| `widgets/` \u2605 | Widgets |\n",
                encoding="utf-8",
            )

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("staged:.claude/skills/demo", res.stdout)
            self.assertIn("skill-symlink", res.stdout)
            self.assertIn("staged:AGENTS.md", res.stdout)
            self.assertIn("folder-map", res.stdout)

        # 4. Staged broken skill and staged non-symlink .claude/skills/<name>/<file> deleted on disk.
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            ghost_dir = repo / ".agents" / "skills" / "ghost"
            ghost_dir.mkdir(parents=True)
            (ghost_dir / "notes.md").write_text("# Incomplete skill\n", encoding="utf-8")
            _git(repo, "add", ".agents/skills/ghost/notes.md")
            shutil.rmtree(ghost_dir)

            bad_claude_dir = repo / ".claude" / "skills" / "ghostdir"
            bad_claude_dir.mkdir(parents=True)
            (bad_claude_dir / "file.md").write_text("# Stray dir\n", encoding="utf-8")
            _git(repo, "add", ".claude/skills/ghostdir/file.md")
            shutil.rmtree(bad_claude_dir)

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("staged:.agents/skills/ghost", res.stdout)
            self.assertIn("skill-missing", res.stdout)
            self.assertIn("staged:.claude/skills/ghost", res.stdout)
            self.assertIn("staged:.claude/skills/ghostdir", res.stdout)
            self.assertIn("skill-symlink", res.stdout)

    def test_yaml_folded_scalar_with_comment_and_null_description(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            skill_md = repo / ".agents" / "skills" / "demo" / "SKILL.md"

            # Folded scalar with inline comment and blank paragraph exceeding 1024 chars -> error.
            skill_md.write_text(
                "---\n"
                "name: demo\n"
                "description: >- # trigger\n"
                "  Use when testing.\n"
                "\n"
                "  " + "d" * 1020 + "\n"
                "---\n\n# Demo\n\nVerified: 2026-01-01, Codex 0.170.0.\n",
                encoding="utf-8",
            )
            r1 = _run_check(repo, "--files-only")
            self.assertEqual(r1.returncode, 1, msg=r1.stdout + r1.stderr)
            self.assertIn("skill-description-len", r1.stdout)

            # YAML null values (`~`, `null`) must fail as missing/empty description.
            for null_val in ("~", "null", "~ # none"):
                with self.subTest(null_val=null_val):
                    skill_md.write_text(
                        "---\n"
                        "name: demo\n"
                        f"description: {null_val}\n"
                        "---\n\n# Demo\n\nVerified: 2026-01-01, Codex 0.170.0.\n",
                        encoding="utf-8",
                    )
                    r_null = _run_check(repo, "--files-only")
                    self.assertEqual(r_null.returncode, 1, msg=r_null.stdout + r_null.stderr)
                    self.assertIn("skill-description", r_null.stdout)

    def test_capability_row_removed_fails_naming_row(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            mux = repo / "adapters" / "multiplexers" / "demo.md"
            lines = [
                ln
                for ln in mux.read_text(encoding="utf-8").splitlines()
                if not ln.startswith("| Send a message |")
            ]
            mux.write_text("\n".join(lines) + "\n", encoding="utf-8")

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("adapters/multiplexers/demo.md", res.stdout)
            self.assertIn("capabilities-row", res.stdout)
            self.assertIn("Send a message", res.stdout)

    def test_capability_heading_removed_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            harness = repo / "adapters" / "harnesses" / "demo.md"
            harness.write_text(
                harness.read_text(encoding="utf-8").replace(
                    "## Capabilities", "## Capability"
                ),
                encoding="utf-8",
            )

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("adapters/harnesses/demo.md", res.stdout)
            self.assertIn("capabilities-table", res.stdout)

    def test_capability_fallback_detail_trivial_fails_real_text_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            harness = repo / "adapters" / "harnesses" / "demo.md"
            good = harness.read_text(encoding="utf-8")
            lines = [
                "| Lifecycle hooks | fallback | ... |"
                if ln.startswith("| Lifecycle hooks |")
                else ln
                for ln in good.splitlines()
            ]
            harness.write_text("\n".join(lines) + "\n", encoding="utf-8")

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("capabilities-fallback", res.stdout)
            self.assertIn("Lifecycle hooks", res.stdout)

            harness.write_text(good, encoding="utf-8")
            res_ok = _run_check(repo, "--files-only")
            self.assertEqual(res_ok.returncode, 0, msg=res_ok.stdout + res_ok.stderr)
            self.assertIn("PASS", res_ok.stdout)

    def test_capability_invalid_kind_and_empty_detail_fail(self) -> None:
        cases = [
            (
                "| List sessions | native |",
                "| List sessions | sometimes |",
                "invalid Kind",
            ),
            (
                "| List sessions | native | `demo ls --json` lists live sessions |",
                "| List sessions | native | |",
                "empty Detail",
            ),
        ]
        for old, new, needle in cases:
            with self.subTest(new=new), tempfile.TemporaryDirectory() as td:
                repo = Path(td)
                _init_core_repo(repo)
                mux = repo / "adapters" / "multiplexers" / "demo.md"
                mux.write_text(
                    mux.read_text(encoding="utf-8").replace(old, new),
                    encoding="utf-8",
                )

                res = _run_check(repo, "--files-only")
                self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
                self.assertIn("capabilities-row", res.stdout)
                self.assertIn("List sessions", res.stdout)
                self.assertIn(needle, res.stdout)

    def test_core_tool_command_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            build = repo / "workflows" / "build.md"
            build.write_text(
                build.read_text(encoding="utf-8")
                + "\nRun `hc send <address> 'text'` to message the worker.\n",
                encoding="utf-8",
            )

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("workflows/build.md", res.stdout)
            self.assertIn("core-tool-command", res.stdout)
            self.assertIn("hc send", res.stdout)

    def test_core_tool_command_allowlist_adapter_and_mention_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            agents = repo / "AGENTS.md"
            agents.write_text(
                agents.read_text(encoding="utf-8")
                + "\nNon-model diagnostic example: `codex debug prompt-input`.\n",
                encoding="utf-8",
            )
            build = repo / "workflows" / "build.md"
            build.write_text(
                build.read_text(encoding="utf-8")
                + "\nSee the `cmux` adapter for its steps.\n",
                encoding="utf-8",
            )
            mux = repo / "adapters" / "multiplexers" / "demo.md"
            mux.write_text(
                mux.read_text(encoding="utf-8")
                + "\nUse `hc send <address> '<text>'` in this adapter.\n",
                encoding="utf-8",
            )

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            self.assertIn("PASS", res.stdout)
            self.assertNotIn("core-tool-command", res.stdout)

    def test_capability_table_must_be_real_and_single_row(self) -> None:
        def _mutate_headerless(text: str) -> str:
            return "\n".join(
                ln
                for ln in text.splitlines()
                if ln
                not in ("| Capability | Kind | Detail |", "|---|---|---|")
            ) + "\n"

        def _mutate_fenced(text: str) -> str:
            lines = text.splitlines()
            start = lines.index("| Capability | Kind | Detail |")
            return (
                "\n".join(lines[:start] + ["```"] + lines[start:] + ["```"])
                + "\n"
            )

        def _mutate_duplicate(text: str) -> str:
            lines = [ln for ln in text.splitlines() if ln.startswith("| Send a message |")]
            return text.rstrip("\n") + "\n" + lines[0] + "\n"

        cases = [
            (_mutate_headerless, "capabilities-table"),
            (_mutate_fenced, "capabilities-table"),
            (_mutate_duplicate, "duplicate capability row"),
        ]
        for mutate, needle in cases:
            with self.subTest(case=needle), tempfile.TemporaryDirectory() as td:
                repo = Path(td)
                _init_core_repo(repo)
                mux = repo / "adapters" / "multiplexers" / "demo.md"
                mux.write_text(
                    mutate(mux.read_text(encoding="utf-8")), encoding="utf-8"
                )

                res = _run_check(repo, "--files-only")
                self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
                self.assertIn("capabilities-", res.stdout)
                self.assertIn(needle, res.stdout)

    def test_capability_fallback_short_real_text_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            harness = repo / "adapters" / "harnesses" / "demo.md"
            good = harness.read_text(encoding="utf-8")
            lines = [
                "| Lifecycle hooks | fallback | Ask user |"
                if ln.startswith("| Lifecycle hooks |")
                else ln
                for ln in good.splitlines()
            ]
            harness.write_text("\n".join(lines) + "\n", encoding="utf-8")

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            self.assertIn("PASS", res.stdout)

    def test_capability_table_rendering_forms_fail(self) -> None:
        def _mutate_fenced_heading_and_table(text: str) -> str:
            lines = text.splitlines()
            start = lines.index("## Capabilities")
            end = start
            for j in range(start, len(lines)):
                if lines[j].lstrip().startswith("|"):
                    end = j
            return (
                "\n".join(
                    lines[:start] + ["```"] + lines[start : end + 1] + ["```"] + lines[end + 1 :]
                )
                + "\n"
            )

        def _mutate_indented_table(text: str) -> str:
            lines = text.splitlines()
            start = lines.index("| Capability | Kind | Detail |")
            return (
                "\n".join(
                    "    " + ln if i >= start and ln.lstrip().startswith("|") else ln
                    for i, ln in enumerate(lines)
                )
                + "\n"
            )

        def _mutate_blank_before_separator(text: str) -> str:
            lines = text.splitlines()
            at = lines.index("| Capability | Kind | Detail |")
            return "\n".join(lines[: at + 1] + [""] + lines[at + 1 :]) + "\n"

        cases = [
            (_mutate_fenced_heading_and_table, "missing ## Capabilities table"),
            (_mutate_indented_table, "not followed by a"),
            (_mutate_blank_before_separator, "no markdown separator row"),
        ]
        for mutate, needle in cases:
            with self.subTest(case=needle), tempfile.TemporaryDirectory() as td:
                repo = Path(td)
                _init_core_repo(repo)
                mux = repo / "adapters" / "multiplexers" / "demo.md"
                mux.write_text(
                    mutate(mux.read_text(encoding="utf-8")), encoding="utf-8"
                )

                res = _run_check(repo, "--files-only")
                self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
                self.assertIn("capabilities-", res.stdout)
                self.assertIn(needle, res.stdout)

        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            harness = repo / "adapters" / "harnesses" / "demo.md"
            harness.write_text(
                harness.read_text(encoding="utf-8").replace(
                    "| Lifecycle hooks | fallback | No lifecycle hooks; core rereads startup files manually |",
                    "| Lifecycle hooks | fallback | | Ask user |",
                ),
                encoding="utf-8",
            )

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("capabilities-", res.stdout)
            self.assertIn("exactly 3", res.stdout)
            self.assertIn("Lifecycle hooks", res.stdout)

    def test_capability_tables_render_as_tables(self) -> None:
        try:
            from markdown_it import MarkdownIt
        except ImportError:
            self.skipTest("markdown-it not available in test env")
        files = sorted((REPO_ROOT / "adapters" / "multiplexers").glob("*.md")) + sorted(
            (REPO_ROOT / "adapters" / "harnesses").glob("*.md")
        )
        self.assertEqual(len(files), 9)
        md = MarkdownIt("commonmark").enable("table")
        for full in files:
            with self.subTest(file=full.name):
                text = full.read_text(encoding="utf-8")
                section = text.split("## Capabilities", 1)[1].split("\n## ", 1)[0]
                html = md.render(section)
                self.assertIn("<table>", html)
                for ln in section.splitlines():
                    if ln.startswith("|") and "Capability" not in ln and "---" not in ln:
                        capability = ln.strip().strip("|").split("|")[0].strip()
                        self.assertIn(capability, html)

    def test_core_tool_command_forms_fail(self) -> None:
        cases = [
            (
                "fenced shell block",
                "\n```sh\nhc send <address> 'text'\n```\n",
                "hc send",
            ),
            (
                "fenced conditional after shell keyword",
                "\n```sh\nif hc send <address> 'text'; then echo sent; fi\n```\n",
                "hc send",
            ),
            (
                "fenced command after separator",
                "\n```sh\ntrue && hc send <address> 'text'\n```\n",
                "hc send",
            ),
            (
                "bare command as second list item",
                "\n- First do the other thing.\n- hc send <address> 'text'\n",
                "hc send",
            ),
            (
                "bare prose command position",
                "\nRun hc send <address> 'text' to message the worker.\n",
                "hc send",
            ),
            (
                "wrapped inline command",
                "\nRun `hc send <address>\n'message'` to message the worker.\n",
                "hc send",
            ),
            (
                "freehand inline",
                "\nRun `freehand status` before launch.\n",
                "freehand status",
            ),
            (
                "freehand bare",
                "\nRun freehand status before launch.\n",
                "freehand status",
            ),
        ]
        for label, addition, needle in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as td:
                repo = Path(td)
                _init_core_repo(repo)
                build = repo / "workflows" / "build.md"
                build.write_text(
                    build.read_text(encoding="utf-8") + addition,
                    encoding="utf-8",
                )

                res = _run_check(repo, "--files-only")
                self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
                self.assertIn("core-tool-command", res.stdout)
                self.assertIn(needle, res.stdout)

    def test_core_tool_command_exemptions_are_occurrence_scoped(self) -> None:
        cases = [
            (
                "AGENTS.md",
                "\nExample `codex debug prompt-input`; run `hc send <address> 'x'`.\n",
                "AGENTS.md",
            ),
            (
                "workflows/build.md",
                "\nVerified: run `hc send <address> 'x'`.\n",
                "workflows/build.md",
            ),
        ]
        for rel, addition, needle in cases:
            with self.subTest(case=rel), tempfile.TemporaryDirectory() as td:
                repo = Path(td)
                _init_core_repo(repo)
                target = repo / rel
                target.write_text(
                    target.read_text(encoding="utf-8") + addition,
                    encoding="utf-8",
                )

                res = _run_check(repo, "--files-only")
                self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
                self.assertIn(needle, res.stdout)
                self.assertIn("core-tool-command", res.stdout)
                self.assertIn("hc send", res.stdout)

    def test_staged_capability_and_tool_command_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            mux = repo / "adapters" / "multiplexers" / "demo.md"
            good_mux = mux.read_text(encoding="utf-8")
            mux.write_text(
                good_mux.replace("## Capabilities", "## Capability"),
                encoding="utf-8",
            )
            _git(repo, "add", "adapters/multiplexers/demo.md")
            mux.write_text(good_mux, encoding="utf-8")

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("staged:adapters/multiplexers/demo.md", res.stdout)
            self.assertIn("capabilities-table", res.stdout)

        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            build = repo / "workflows" / "build.md"
            good_build = build.read_text(encoding="utf-8")
            build.write_text(
                good_build + "\nRun `hc send <address> 'x'` to message.\n",
                encoding="utf-8",
            )
            _git(repo, "add", "workflows/build.md")
            build.write_text(good_build, encoding="utf-8")

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("staged:workflows/build.md", res.stdout)
            self.assertIn("core-tool-command", res.stdout)

    def test_report_status_undefined_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            build = repo / "roles" / "builder.md"
            build.write_text(
                build.read_text(encoding="utf-8")
                + "\n[report demo builder] done | almost_done\n",
                encoding="utf-8",
            )

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("roles/builder.md", res.stdout)
            self.assertIn("report-status", res.stdout)
            self.assertIn("almost_done", res.stdout)

    def test_report_template_statuses_must_be_complete(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            launch_dir = repo / ".agents" / "skills" / "launch"
            launch_dir.mkdir(parents=True)
            skill = launch_dir / "SKILL.md"
            template = (
                "---\n"
                "name: launch\n"
                "description: Use when testing report statuses.\n"
                "---\n\n"
                "# Launch\n\n"
                "    [report <task-id> <role>] {statuses}\n\n"
                "Verified: 2026-01-01, Codex 0.170.0.\n"
            )
            skill.write_text(
                template.format(statuses="done | blocked | question"),
                encoding="utf-8",
            )
            os.symlink(
                "../../.agents/skills/launch",
                repo / ".claude" / "skills" / "launch",
            )

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("report-status", res.stdout)
            self.assertIn("needs_context", res.stdout)

            skill.write_text(
                template.format(
                    statuses=(
                        "done | done_with_concerns | needs_context"
                        " | blocked | question"
                    )
                ),
                encoding="utf-8",
            )
            res_ok = _run_check(repo, "--files-only")
            self.assertEqual(res_ok.returncode, 0, msg=res_ok.stdout + res_ok.stderr)
            self.assertIn("PASS", res_ok.stdout)

    def test_subdirectory_repo_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            res = _run_check(repo / "roles", "--files-only")
            self.assertEqual(res.returncode, 2, msg=res.stdout + res.stderr)
            self.assertIn("check-core:", res.stderr)

    def test_not_a_git_repo_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            res = _run_check(Path(td))
            self.assertEqual(res.returncode, 2)
            self.assertIn("check-core:", res.stderr)


if __name__ == "__main__":
    unittest.main()
