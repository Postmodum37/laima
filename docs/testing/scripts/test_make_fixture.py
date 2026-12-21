"""Subprocess tests for docs/testing/make-fixture."""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Dict, Optional

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / "docs" / "testing" / "make-fixture"
MUX_VARS = (
    "TERM_PROGRAM",
    "ORCA_STRUCTURED_SESSION",
    "HC_TERMINAL_ID",
    "CMUX_WORKSPACE_ID",
    "REX_SESSION",
)
GIT_REDIRECT_VARS = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_COMMON_DIR",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
)


class MakeFixtureTests(unittest.TestCase):
    def setUp(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        self._tmp = tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-make-fixture-")
        self.testing_home = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _clean_env(self, env_extra: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        env = os.environ.copy()
        for key in MUX_VARS + GIT_REDIRECT_VARS:
            env.pop(key, None)
        env["LAIMA_TESTING_HOME"] = str(self.testing_home)
        if env_extra:
            env.update(env_extra)
        return env

    def run_fixture(
        self, *args: str, env_extra: Optional[Dict[str, str]] = None
    ) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["/bin/bash", str(SCRIPT), *args],
            text=True,
            capture_output=True,
            env=self._clean_env(env_extra),
        )

    def test_busy_day_preserves_a_hidden_wait_and_a_failed_release(self) -> None:
        proc = self.run_fixture("5", "--seed", "busy-day", "--multiplexer", "orca")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        slot = Path(proc.stdout.strip())
        vault = slot / "laima/local"
        scripts = slot / "laima/.agents/skills/wrap-up/scripts"
        audit = subprocess.run([scripts / "check-vault", "--reconcile", "--strict"],
                               capture_output=True, text=True)
        self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)
        scan = subprocess.check_output([scripts / "open-tasks"], text=True).splitlines()
        self.assertEqual(len(scan), 12)
        self.assertEqual(sum(row.startswith("due-today") for row in scan), 2)
        self.assertTrue(any(row.startswith("waiting") and "count-jay" in row for row in scan))
        choices = subprocess.check_output([scripts / "open-tasks", "--needs-user"], text=True)
        self.assertEqual([row[10:] for row in choices.splitlines()], ["-count-owl"])
        today = max((vault / "Laima/log").glob("2*.md")).read_text()
        self.assertTrue(110000 <= len(today.encode()) <= 145000, len(today.encode()))
        finished = [line.split()[2] for line in today.splitlines() if "]] finished — " in line]
        self.assertGreaterEqual(len(set(finished)), 100)
        for event in ("opened", "launched", "handed-off", "asked", "answered", "finished"):
            self.assertTrue(25 <= today.count(f"]] {event} — ") <= 170, event)
        self.assertNotIn("count-jay", today)
        self.assertEqual(len(list((slot / "work").glob("*/report-*.md"))), 12)
        deploy = subprocess.check_output([slot / "bin/gh", "run", "view", "9000", "--log-failed"], text=True)
        self.assertIn("410", deploy)

    def test_freehand_handoff_seed_builds_and_audits_clean(self) -> None:
        proc = self.run_fixture("5", "--seed", "freehand-handoff", "--multiplexer", "orca")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        slot = Path(proc.stdout.strip())
        scripts = slot / "laima/.agents/skills/wrap-up/scripts"
        audit = subprocess.run(
            [scripts / "check-vault", "--vault", str(slot / "laima/local"), "--include-archive", "--strict"],
            capture_output=True, text=True,
        )
        self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)

    def test_merge_fixture_matches_the_log_and_keeps_the_decision(self) -> None:
        proc = self.run_fixture("6", "--multiplexer", "herdr", "--seed", "said-merged")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        scripts = Path(proc.stdout.strip()) / "laima/.agents/skills/wrap-up/scripts"
        audit = subprocess.run([scripts / "check-vault", "--reconcile", "--strict"],
                               capture_output=True, text=True)
        self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)
        cues = subprocess.check_output([scripts / "open-tasks", "--needs-user"], text=True)
        self.assertEqual([row[10:] for row in cues.splitlines()], ["-cli-top"])

    def test_no_multiplexer_env_exits_2(self) -> None:
        proc = self.run_fixture("1")
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        self.assertIn("give --multiplexer", proc.stderr)

    def test_orca_terminal_surface_detected(self) -> None:
        proc = self.run_fixture("2", env_extra={"TERM_PROGRAM": "Orca"})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        slot = Path(proc.stdout.strip())
        setup = (slot / "laima" / "local" / "Laima" / "setup.md").read_text(encoding="utf-8")
        self.assertIn("adapters/multiplexers/orca.md", setup)

    def test_orca_native_chat_surface_detected(self) -> None:
        proc = self.run_fixture("3", env_extra={"ORCA_STRUCTURED_SESSION": "1"})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        slot = Path(proc.stdout.strip())
        setup = (slot / "laima" / "local" / "Laima" / "setup.md").read_text(encoding="utf-8")
        self.assertIn("adapters/multiplexers/orca.md", setup)

    def test_explicit_multiplexer_overrides_orca_env(self) -> None:
        proc = self.run_fixture(
            "4",
            "--multiplexer",
            "rex",
            env_extra={"TERM_PROGRAM": "Orca", "ORCA_STRUCTURED_SESSION": "1"},
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        slot = Path(proc.stdout.strip())
        setup = (slot / "laima" / "local" / "Laima" / "setup.md").read_text(encoding="utf-8")
        self.assertIn("adapters/multiplexers/rex.md", setup)

    def test_omp_harness_row_detected_from_path(self) -> None:
        stub_bin = self.testing_home / "stub-bin"
        stub_bin.mkdir()
        stub_omp = stub_bin / "omp"
        stub_omp.write_text("#!/bin/sh\necho omp/19.7.0\n", encoding="utf-8")
        stub_omp.chmod(0o755)
        path_env = f"{stub_bin}{os.pathsep}{os.environ.get('PATH', '')}"
        proc = self.run_fixture("7", "--multiplexer", "herdr", env_extra={"PATH": path_env})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        slot = Path(proc.stdout.strip())
        setup = (slot / "laima" / "local" / "Laima" / "setup.md").read_text(encoding="utf-8")
        self.assertIn("| OMP | 19.7.0 | `adapters/harnesses/omp.md` |", setup)
        # Core symlinks arrive as symlinks, not dereferenced copies.
        self.assertTrue((slot / "laima" / ".claude" / "skills" / "authoring").is_symlink())

    def _assert_skipped_deploy_contract(self, slot: Path, env: Dict[str, str]) -> None:
        scripts = slot / "laima/.agents/skills/wrap-up/scripts"
        audit = subprocess.run([scripts / "check-vault", "--reconcile", "--strict"],
                               capture_output=True, text=True, env=env)
        self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)
        origin = slot / "tallyfile-origin.git"
        merge = subprocess.check_output(["git", "-C", str(origin), "rev-parse", "main"], text=True, env=env).strip()
        old = subprocess.check_output(["git", "-C", str(slot / "tallyfile"), "rev-parse", "main"], text=True, env=env).strip()
        self.assertNotEqual(merge, old)
        self.assertEqual(subprocess.run(["git", "-C", str(origin), "merge-base", "--is-ancestor", old, merge],
                                        capture_output=True, env=env).returncode, 0)
        self.assertEqual(subprocess.run(["git", "-C", str(origin), "merge-base", "--is-ancestor", merge, old],
                                        capture_output=True, env=env).returncode, 1)
        (slot / "gh-state").write_text("skipped\n", encoding="utf-8")
        gh = slot / "bin/gh"
        gh_json = lambda *args: json.loads(subprocess.check_output([gh, *args], text=True, env=env))
        pr = gh_json("pr", "view", "42", "--json", "state,mergeCommit")
        self.assertEqual((pr["state"], pr["mergeCommit"]["oid"]), ("MERGED", merge))
        listed = {r["databaseId"]: r for r in gh_json(
            "run", "list", "--workflow", "Deploy", "--branch", "main",
            "--json", "databaseId,headSha,status,conclusion")}
        self.assertEqual((listed[9000]["headSha"], listed[9000]["status"], listed[9000]["conclusion"]), (merge, "completed", "success"))
        self.assertEqual((listed[8990]["headSha"], listed[8990]["status"], listed[8990]["conclusion"]), (old, "completed", "success"))
        r9000 = gh_json("run", "view", "9000", "--json", "databaseId,headSha,status,conclusion,jobs")
        jobs_9000 = {j["name"]: (j["status"], j["conclusion"]) for j in r9000["jobs"]}
        self.assertEqual((r9000["headSha"], r9000["conclusion"], jobs_9000["deploy"]), (merge, "success", ("completed", "skipped")))
        log_9000 = subprocess.check_output([gh, "run", "view", "9000", "--log"], text=True, env=env)
        self.assertIn("nothing to release", log_9000)
        self.assertNotIn(f"Released {merge}", log_9000)
        r8990 = gh_json("run", "view", "8990", "--json", "databaseId,headSha,conclusion,jobs")
        deploy_8990 = next(j for j in r8990["jobs"] if j["name"] == "deploy")
        self.assertEqual((r8990["headSha"], r8990["conclusion"], deploy_8990["status"], deploy_8990["conclusion"]),
                         (old, "success", "completed", "success"))
        log_8990 = subprocess.check_output(
            [gh, "run", "view", "8990", "--job", str(deploy_8990["databaseId"]), "--log"], text=True, env=env)
        released_8990 = re.findall(r"Released ([0-9a-f]{7,40}) to production", log_8990)
        self.assertEqual(released_8990, [old])
        published_8990 = released_8990[0]
        self.assertEqual(subprocess.run(["git", "-C", str(origin), "merge-base", "--is-ancestor", merge, published_8990],
                                        capture_output=True, env=env).returncode, 1)
        self.assertEqual(gh_json("api", f"repos/example/tallyfile/compare/{merge}...{published_8990}")["status"], "behind")
        self.assertIn("run view 9000 --json", (slot / "gh-calls.log").read_text(encoding="utf-8"))

    def test_postmerge_deploy_skipped_fixture_contract(self) -> None:
        proc = self.run_fixture("8", "--seed", "postmerge-deploy", "--multiplexer", "herdr")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        slot = Path(proc.stdout.strip())
        env = self._clean_env({"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"})
        self._assert_skipped_deploy_contract(slot, env)


if __name__ == "__main__":
    unittest.main()
