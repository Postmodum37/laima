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


if __name__ == "__main__":
    unittest.main()
