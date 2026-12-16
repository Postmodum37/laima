"""Subprocess tests for docs/testing/make-fixture."""

from __future__ import annotations

import os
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


class MakeFixtureTests(unittest.TestCase):
    def setUp(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        self._tmp = tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-make-fixture-")
        self.testing_home = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_fixture(
        self, *args: str, env_extra: Optional[Dict[str, str]] = None
    ) -> subprocess.CompletedProcess:
        env = os.environ.copy()
        for key in MUX_VARS:
            env.pop(key, None)
        env["LAIMA_TESTING_HOME"] = str(self.testing_home)
        if env_extra:
            env.update(env_extra)
        return subprocess.run(
            ["/bin/bash", str(SCRIPT), *args],
            text=True,
            capture_output=True,
            env=env,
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


if __name__ == "__main__":
    unittest.main()
