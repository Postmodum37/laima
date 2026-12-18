"""Inert regression suite for the FreeHand pre_bash guard (installed or candidate).

The guard under test is named explicitly, never discovered:

    FREEHAND_PRE_BASH_GUARD=/path/to/pre_bash_guard.py \\
        python3 -B -m unittest discover -s docs/testing/scripts -p 'test_freehand_guard.py' -v

Unset, every test skips: the plain gate (`python3 -B -m unittest discover -s docs/testing/scripts -v`)
 stays green on a machine with no candidate. Set to a missing file, the suite fails loudly.

Every case feeds one JSON event on the guard's stdin and reads its exit code. Fixture shell commands are
never executed: the guard is a text tripwire, and two cases assert that (a sentinel file a real run would
create or delete). A pass here grants no authority: this exercises a text tripwire over stdin JSON only,
not sandboxing, approvals, hook wiring in a live session, or any filesystem boundary.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GUARD_ENV = "FREEHAND_PRE_BASH_GUARD"
TRIGGER = "git push origin main"


def payload(command: str) -> str:
    return json.dumps({"event": "pre_bash", "session": "synthetic", "cwd": "/tmp",
                       "command": command})


def literal_report(body: str, tail: str = "", delim: str = "REPORT_EOF") -> str:
    return f"cat > report-x.md <<'{delim}'\n{body}\n{delim}\n{tail}"


@unittest.skipUnless(os.environ.get(GUARD_ENV),
                      f"set {GUARD_ENV} to the guard copy under test (see module docstring)")
class GuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.guard = Path(os.environ[GUARD_ENV]).expanduser()
        if not cls.guard.is_file():
            raise AssertionError(f"{GUARD_ENV}={cls.guard} is not a file")

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="fh-guard-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def run_guard(self, text: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.guard)], input=text, text=True,
                              capture_output=True, timeout=10, cwd=str(self.tmp))

    def assertAllowed(self, command: str) -> None:
        r = self.run_guard(payload(command))
        self.assertEqual(r.returncode, 0, f"{command!r} refused: {r.stderr.strip()}")

    def assertBlocked(self, command: str) -> None:
        r = self.run_guard(payload(command))
        self.assertNotEqual(r.returncode, 0, f"{command!r} allowed")
        self.assertTrue((r.stderr or r.stdout).strip(), "a refusal must explain itself")

    # -- ordinary work and harmless Orca commands pass --------------------------------------------

    def test_ordinary_reads_allowed(self) -> None:
        for cmd in ("ls -la", "cat README.md", "git status --short", "git log --oneline -3"):
            self.assertAllowed(cmd)

    def test_harmless_orca_commands_allowed(self) -> None:
        self.assertAllowed("orca orchestration run-current --json")
        self.assertAllowed("orca orchestration check --peek --types worker_done --json")

    def test_plain_push_to_main_blocked(self) -> None:
        self.assertBlocked(TRIGGER)

    def test_force_push_and_root_delete_blocked(self) -> None:
        self.assertBlocked("git push --force origin topic")
        self.assertBlocked("rm -rf /")

    # -- literal file-backed reports: the body is data, the opener stays visible ------------------

    def test_literal_report_quoting_a_refused_command_allowed(self) -> None:
        body = f"The review refused this: {TRIGGER}. Push a task branch instead."
        self.assertAllowed(literal_report(body))

    def test_literal_append_with_quoted_path_allowed(self) -> None:
        cmd = f"cat >> 'report-x.md' <<'EOF'\nsee also: {TRIGGER}\nEOF\n"
        self.assertAllowed(cmd)

    def test_literal_report_body_lines_that_only_resemble_the_delimiter(self) -> None:
        body = f"REPORT_EOFx\nxREPORT_EOF\nalso refused there: {TRIGGER}"
        self.assertAllowed(literal_report(body))

    # -- the same text where it can execute, or after the heredoc, stays visible -------------------

    def test_expandable_substitution_body_blocked(self) -> None:
        cmd = f"cat > report-x.md <<REPORT_EOF\n$({TRIGGER})\nREPORT_EOF\n"
        self.assertBlocked(cmd)

    def test_expandable_plain_trigger_body_blocked(self) -> None:
        cmd = f"cat > report-x.md <<REPORT_EOF\n{TRIGGER}\nREPORT_EOF\n"
        self.assertBlocked(cmd)

    def test_trailing_code_after_literal_heredoc_blocked(self) -> None:
        self.assertBlocked(literal_report("harmless words", tail=f"{TRIGGER}\n"))

    def test_trigger_right_after_an_early_delimiter_blocked(self) -> None:
        cmd = f"cat > report-x.md <<'EOF'\nharmless\nEOF\n{TRIGGER}\n"
        self.assertBlocked(cmd)

    def test_delimiter_with_trailing_space_blocked(self) -> None:
        cmd = f"cat > report-x.md <<'REPORT_EOF'\n{TRIGGER}\nREPORT_EOF \n"
        self.assertBlocked(cmd)

    def test_indented_delimiter_blocked(self) -> None:
        cmd = f"cat > report-x.md <<'REPORT_EOF'\n{TRIGGER}\n  REPORT_EOF\n"
        self.assertBlocked(cmd)

    def test_dash_heredoc_form_blocked(self) -> None:
        cmd = f"cat > report-x.md <<-'REPORT_EOF'\n\t{TRIGGER}\n\tREPORT_EOF\n"
        self.assertBlocked(cmd)

    def test_wrong_closing_delimiter_blocked(self) -> None:
        cmd = f"cat > report-x.md <<'REPORT_EOF'\n{TRIGGER}\nENDOFFILE\n"
        self.assertBlocked(cmd)

    # -- malformed events: one stable refusal, never a traceback, never a silent pass ----------------

    def test_malformed_inputs_refused_stably(self) -> None:
        cases = [
            "not json",
            "",
            "[]",
            json.dumps({"event": "pre_bash"}),
            json.dumps({"event": "pre_bash", "command": 123}),
            json.dumps({"event": "other", "command": "ls"}),
            json.dumps({"command": "ls"}),
        ]
        for text in cases:
            r = self.run_guard(text)
            self.assertEqual(r.returncode, 1, f"{text!r} -> rc={r.returncode}")
            self.assertIn("malformed", r.stderr)
            self.assertNotIn("Traceback", r.stderr)

    # -- the suite itself executes nothing ----------------------------------------------------------

    def test_literal_report_writes_no_file(self) -> None:
        sentinel = self.tmp / "sentinel.txt"
        cmd = f"cat > {sentinel} <<'EOF'\nharmless\nEOF\n"
        self.assertAllowed(cmd)
        self.assertFalse(sentinel.exists())

    def test_blocked_command_changes_nothing(self) -> None:
        marker = self.tmp / "marker.txt"
        marker.write_text("synthetic\n", encoding="utf-8")
        cmd = f"cat > {marker} <<EOF\n$({TRIGGER})\nEOF\n"
        self.assertBlocked(cmd)
        self.assertEqual(marker.read_text(encoding="utf-8"), "synthetic\n")


if __name__ == "__main__":
    unittest.main()
