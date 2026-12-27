"""Subprocess tests for .agents/skills/authoring/scripts/check-core."""

from __future__ import annotations

import atexit
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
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


_TEMPLATE_REPO: Optional[Path] = None


def _init_core_repo(repo: Path) -> None:
    # Built once per process (git init+add+commit), then copied per test: the
    # copy's history and files are byte-identical, its .git included. The
    # global is set only after a successful build (a failed build retries
    # next test and surfaces its own error, never a half-built copy), and
    # atexit removes the template when the test process exits.
    global _TEMPLATE_REPO
    if _TEMPLATE_REPO is None:
        tmp = Path(tempfile.mkdtemp(prefix="check-core-template-"))
        try:
            _build_core_repo(tmp)
        except BaseException:
            shutil.rmtree(tmp, ignore_errors=True)
            raise
        atexit.register(shutil.rmtree, tmp, ignore_errors=True)
        _TEMPLATE_REPO = tmp
    shutil.copytree(_TEMPLATE_REPO, repo, symlinks=True, dirs_exist_ok=True)


def _build_core_repo(repo: Path) -> None:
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
        "| `local/work/` ★ | Task records |\n",
        encoding="utf-8",
    )
    (repo / "roles").mkdir(parents=True)
    (repo / "roles" / "AGENTS.md").write_text("# Roles\n", encoding="utf-8")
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
        "Do the thing.\n",
        encoding="utf-8",
    )
    (skill_dir / "reference.md").write_text("# Demo reference\n", encoding="utf-8")
    adapter_ref = repo / "adapters" / "multiplexers" / "demo"
    adapter_ref.mkdir(parents=True)
    (adapter_ref / "reference.md").write_text("# Adapter reference\n", encoding="utf-8")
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
            (repo / "roles" / "builder.md").write_text("# Builder\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Add builder fixture\n\n"
                "Adds a short role file for testing.\n\n"
                "Checks: unittest.\n"
                "Not run: live harness run (unit fixture).\n",
            )
            res = _run_check(repo, "--allow-dirty", "--author", "Sam Example", direct=True)
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            self.assertIn("COMMITS 1", res.stdout)
            self.assertIn("Sam Example <sam@example.invalid>", res.stdout)
            self.assertIn("PASS", res.stdout)

    def test_no_helper_script_accepts_an_abbreviated_option(self) -> None:
        wrap_up = REPO_ROOT / ".agents/skills/wrap-up/scripts"
        orca_view = REPO_ROOT / "adapters/multiplexers/orca/scripts/orca-view"
        cases = (
            (SCRIPT, "--all"),
            (wrap_up / "check-vault", "--stric"),
            (wrap_up / "log-event", "2026-12-03-demo", "opened", "x", "--vaul=/nowhere"),
            (REPO_ROOT / "adapters/multiplexers/herdr/scripts/events-once", "demo", "1", "{}", "--hel"),
            (orca_view, "--hel"),
            (orca_view, "sessions", "--al"),
            (orca_view, "read", "d1", "--lim=1"),
        )
        for script, *args in cases:
            with self.subTest(script=script.name, args=args):
                res = subprocess.run([sys.executable, str(script), *args], text=True, capture_output=True)
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertRegex(res.stderr, r"unrecognized arguments|the following arguments are required: command")
                self.assertEqual(res.stdout, "")

    def test_section_pointers_and_relative_links(self) -> None:
        good = (
            "See `docs/guide.md` § Writing rules, step 2.",
            "See `docs/guide.md` § Writing rules (keep it lean).",
            "See [the guide](guide.md) § Checks and\n[anchor](guide.md#writing-rules-keep-it-lean), [web](https://a.b/#c).",
            "Wrapped: `docs/guide.md`\n§ Checks.",
            "Skill `demo` § Demo; root `AGENTS.md` § Folder map; root § Folder map.",
            "Every harness adapter § Launch it, the harness adapter's § Launch it.",
            "`docs/guide.md` first, later § Checks.",
            "Own heading: § Here.\n\n## Here",
            "Vault: `local/Laima/setup.md` § Roles; `<project>.md` § Anything; `tool --help` § Anything.",
            "The `§` sign, (file and §), and `[x](gone.md)` in code.\n\n```\n[x](gone.md)\n```",
        )
        bad = (
            ("`docs/guide.md` § Writing", '"§ Writing" is no heading in docs/guide.md'),
            ("x\n\n`docs/guide.md`\n§ Fenced", "docs/bad1.md:4: pointer"),
            ("`docs/guide.md` § Twice", "is no heading in docs/guide.md"),
            ("`gone.md` § Checks", "the file named before"),
            ("`docs/guide.md` first.\n\nThen § Checks.", "is no heading here or in a file named before it"),
            ("harness adapter § End it", "is no heading in two.md"),
            ("Vault: `local/Laima/setup.md` § Gone", "is no heading in templates/setup.md"),
            ("[x](gone.md)", "link — gone.md does not exist"),
            ("a\n[x](guide.md#gone)", "docs/bad8.md:2: link — no heading for #gone in guide.md"),
        )
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            files = {
                "docs/guide.md": "# Guide\n## Writing rules (keep it lean)\n## Checks\n## Twice (a)\n## Twice (b)\n"
                "```\n## Fenced\n```\n",
                "adapters/harnesses/one.md": "# One\n## Launch it\n## End it\n",
                "adapters/harnesses/two.md": "# Two\n## Launch it\n",
                "templates/setup.md": "# Setup\n## Roles\n",
                "local/Laima/private.md": "`gone.md` § Nothing [x](gone.md)\n",
            }
            for rel, text in files.items():
                (repo / rel).parent.mkdir(parents=True, exist_ok=True)
                (repo / rel).write_text(text, encoding="utf-8")
            pages = repo / "docs"
            for n, text in enumerate(good):
                (pages / f"good{n}.md").write_text(text + "\n", encoding="utf-8")
            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

            for n, (text, _) in enumerate(bad):
                (pages / f"bad{n}.md").write_text(text + "\n", encoding="utf-8")
            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            for n, (text, expected) in enumerate(bad):
                with self.subTest(bad=text):
                    found = [ln for ln in res.stdout.splitlines() if ln.startswith(f"ERROR docs/bad{n}.md:")]
                    self.assertEqual(len(found), 1, res.stdout)
                    self.assertIn(expected, found[0])
            self.assertIn(f"FAIL ({len(bad)} error(s)", res.stdout)

    def test_private_and_outside_files_never_change_the_verdict(self) -> None:
        with tempfile.TemporaryDirectory() as td, tempfile.TemporaryDirectory() as outside:
            repo = Path(td)
            _init_core_repo(repo)
            pages = {
                "templates/setup.md": "# Setup\n## Roles\n",
                "docs/good.md": "`local/Laima/setup.md` § Roles\n",
                "docs/private.md": "`local/Laima/setup.md` § Other\n",
                "docs/record.md": "[x](../local/work/2026-01-01-x.md#asked)\n",
                "docs/outside.md": "[x](linked.md#secret)\n",
            }
            private = {"local/Laima/setup.md": "# Setup\n## Other\n", "local/work/2026-01-01-x.md": "## Asked\n"}
            (Path(outside) / "secret.md").write_text("# Secret\n", encoding="utf-8")
            verdicts = []
            for files in (pages, private):
                for name, text in files.items():
                    (repo / name).parent.mkdir(parents=True, exist_ok=True)
                    (repo / name).write_text(text, encoding="utf-8")
                if files is pages:
                    (repo / "docs" / "linked.md").symlink_to(Path(outside) / "secret.md")
                verdicts.append(_run_check(repo, "--files-only").stdout)
            (repo / "local/Laima/setup.md").unlink()
            (repo / "local/Laima/setup.md").symlink_to("../../docs/good.md")
            verdicts.append(_run_check(repo, "--files-only").stdout)
            self.assertEqual(verdicts, [verdicts[0]] * 3)
            found = re.findall(r"(?m)^ERROR (docs/\w+\.md):1:", verdicts[0])
            self.assertEqual(sorted(found), ["docs/outside.md", "docs/private.md", "docs/record.md"], verdicts[0])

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
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/subj")
            (repo / "roles" / "x.md").write_text("# X\n", encoding="utf-8")
            _commit(repo, "Fix wrap\n\nBody.\n\nChecks: unittest.\n")
            res = _run_check(repo)
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("subject-area", res.stdout)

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

    def test_claude_md_forbidden(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            (repo / "CLAUDE.md").write_text("# Bad\n", encoding="utf-8")
            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1)
            self.assertIn("claude-md", res.stdout)

    def test_skill_limits_and_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            skill_md = repo / ".agents" / "skills" / "demo" / "SKILL.md"

            # Description >= 1024 chars -> error.
            skill_md.write_text(
                "---\n"
                "name: demo\n"
                "description: " + "d" * 1024 + "\n"
                "---\n\n# Demo\n",
                encoding="utf-8",
            )
            r1 = _run_check(repo, "--files-only")
            self.assertEqual(r1.returncode, 1)
            self.assertIn("skill-description-len", r1.stdout)

            # Wrong name -> error.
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

    def test_claude_md_inside_vault_data_is_ignored_but_guide_folders_are_not(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            data = repo / "local" / "work" / "foo" / "fixture"
            data.mkdir(parents=True)
            (data / "CLAUDE.md").write_text("# Fixture\n", encoding="utf-8")
            ok = _run_check(repo, "--files-only")
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

            for rel in ("local/Laima", "local/Laima/log", "local/work", ".agents/skills/demo"):
                with self.subTest(rel=rel):
                    bad = repo / rel / "CLAUDE.local.md"
                    bad.parent.mkdir(parents=True, exist_ok=True)
                    bad.write_text("# Bad\n", encoding="utf-8")
                    res = _run_check(repo, "--files-only")
                    self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
                    self.assertIn(f"ERROR {rel}/CLAUDE.local.md: claude-md", res.stdout)
                    self.assertNotIn("fixture", res.stdout)
                    bad.unlink()

            # Tracked files count wherever they are.
            _git(repo, "add", "-f", "local/work/foo/fixture/CLAUDE.md")
            tracked = _run_check(repo, "--files-only")
            self.assertIn("local/work/foo/fixture/CLAUDE.md: claude-md", tracked.stdout)

    def test_history_leaks_behind_odd_bytes_and_line_separators(self) -> None:
        leaks = {
            "latin1.md": b"caf\xe9 " + FAKE_USER_PATH.encode() + b"\n",
            "separator.md": "before\u2028 ".encode() + FAKE_USER_PATH.encode() + b"\n",
            "return.md": b"before\r " + FAKE_USER_PATH.encode() + b"\n",
        }
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/odd-bytes")
            for name, content in leaks.items():
                (repo / "roles" / name).write_bytes(content)
            _commit(repo, "roles: Add notes\n\nBody.\n\nChecks: unittest.\n")
            for name in leaks:
                (repo / "roles" / name).write_bytes(b"caf\xe9\n")
            _commit(repo, "roles: Clean notes\n\nBody.\n\nChecks: unittest.\n")
            res = _run_check(repo)
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertEqual(res.stderr, "")
            for name in leaks:
                self.assertIn(f":roles/{name}:1: machine-path", res.stdout)

    def test_folder_map_parity(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            (repo / "workflows").mkdir()
            (repo / "workflows" / "AGENTS.md").write_text("# Workflows\n", encoding="utf-8")
            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1)
            self.assertIn("folder-map", res.stdout)
            self.assertIn("workflows/", res.stdout)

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

    def test_range_handles_spaces_in_filenames_and_catches_leaks_in_history(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            _git(repo, "checkout", "-q", "-b", "feat/snapshots")

            spaced = repo / "roles" / "with space.md"
            spaced.write_text(f"# Spaced\n\nPath: {FAKE_USER_PATH}\n", encoding="utf-8")
            first = _commit(
                repo,
                "roles: Add spaced file with leaked path\n\nLeak.\n\nChecks: unittest.\n",
            )

            # Commit 2 cleans the file on disk/HEAD.
            spaced.write_text("# Spaced\n\nClean line.\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Clean leaked path in spaced file\n\nFixes leak.\n\nChecks: unittest.\n",
            )

            # Both main..HEAD and main..<first> still catch the leak introduced in commit 1.
            for revspec in ("main..HEAD", f"main..{first}"):
                res = _run_check(repo, "--range", revspec)
                self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
                self.assertIn("machine-path", res.stdout)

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

    def test_files_only_catches_staged_claude_md_deleted_on_disk(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            claude = repo / "CLAUDE.md"
            claude.write_text("# Bad\n", encoding="utf-8")
            _git(repo, "add", "CLAUDE.md")
            claude.unlink()

            res = _run_check(repo, "--files-only")
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("staged:CLAUDE.md", res.stdout)
            self.assertIn("claude-md", res.stdout)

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
                "---\n\n# Demo\n",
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
                        "---\n\n# Demo\n",
                        encoding="utf-8",
                    )
                    r_null = _run_check(repo, "--files-only")
                    self.assertEqual(r_null.returncode, 1, msg=r_null.stdout + r_null.stderr)
                    self.assertIn("skill-description", r_null.stdout)

    def test_merge_commits_skipped_in_commit_lint_for_explicit_and_default_range(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_core_repo(repo)
            base_sha = _git(repo, "rev-parse", "HEAD").stdout.strip()

            # Branch 1: valid core commit.
            _git(repo, "checkout", "-q", "-b", "feat/merge-a")
            (repo / "roles" / "alpha.md").write_text("# Alpha\n\nShort line.\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Add alpha role\n\nAdds alpha.\n\nChecks: unittest.\n",
            )

            # Main advances independently so merge creates a 2-parent merge commit.
            _git(repo, "checkout", "-q", "main")
            (repo / "roles" / "beta.md").write_text("# Beta\n\nShort line.\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Add beta role\n\nAdds beta.\n\nChecks: unittest.\n",
            )
            _git(
                repo,
                "merge",
                "--no-ff",
                "-q",
                "-m",
                "Merge pull request #42 from example/feat-merge-a",
                "feat/merge-a",
            )

            # Explicit range with a GitHub-style merge commit must pass (0 errors, 2 non-merge commits).
            res_explicit = _run_check(repo, "--range", f"{base_sha}..HEAD")
            self.assertEqual(res_explicit.returncode, 0, msg=res_explicit.stdout + res_explicit.stderr)
            self.assertIn("COMMITS 2", res_explicit.stdout)
            self.assertNotIn("subject-area", res_explicit.stdout)
            self.assertNotIn("checks-missing", res_explicit.stdout)

            # Default range (main..HEAD) ending in a merge commit must also skip merge commit lint.
            _git(repo, "checkout", "-q", "-b", "feat/merge-b")
            (repo / "roles" / "gamma.md").write_text("# Gamma\n\nShort line.\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Add gamma role\n\nAdds gamma.\n\nChecks: unittest.\n",
            )
            _git(repo, "checkout", "-q", "main")
            (repo / "roles" / "delta.md").write_text("# Delta\n\nShort line.\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Add delta role\n\nAdds delta.\n\nChecks: unittest.\n",
            )
            _git(repo, "checkout", "-q", "feat/merge-b")
            _git(
                repo,
                "merge",
                "--no-ff",
                "-q",
                "-m",
                "Merge commit 'deadbeef' into feat/merge-b",
                "main",
            )
            res_default = _run_check(repo)
            self.assertEqual(res_default.returncode, 0, msg=res_default.stdout + res_default.stderr)
            self.assertIn("COMMITS 1", res_default.stdout)

            # Machine-path leaks introduced in a merge commit itself are still caught on disk/files.
            _git(repo, "checkout", "-q", "-b", "feat/merge-leak", "main")
            (repo / "roles" / "conflict.md").write_text("# Conflict\n\nBranch line.\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Add conflict file on branch\n\nBranch version.\n\nChecks: unittest.\n",
            )
            _git(repo, "checkout", "-q", "main")
            (repo / "roles" / "conflict.md").write_text("# Conflict\n\nMain line.\n", encoding="utf-8")
            _commit(
                repo,
                "roles: Add conflict file on main\n\nMain version.\n\nChecks: unittest.\n",
            )
            _git(repo, "checkout", "-q", "feat/merge-leak")
            merge_proc = subprocess.run(
                ["git", "-C", str(repo), "merge", "--no-commit", "--no-ff", "main"],
                env=_git_env(),
                text=True,
                capture_output=True,
            )
            self.assertNotEqual(merge_proc.returncode, 0)
            (repo / "roles" / "conflict.md").write_text(
                f"# Conflict\n\nPath: {FAKE_USER_PATH}\n",
                encoding="utf-8",
            )
            _git(repo, "add", "roles/conflict.md")
            _git(repo, "commit", "-q", "-m", "Merge branch 'main' into feat/merge-leak")

            res_leak = _run_check(repo, "--range", "main..HEAD")
            self.assertEqual(res_leak.returncode, 1, msg=res_leak.stdout + res_leak.stderr)
            self.assertIn("machine-path", res_leak.stdout)
            self.assertNotIn("subject-area", res_leak.stdout)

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
