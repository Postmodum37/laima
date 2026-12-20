"""Subprocess tests for .agents/skills/wrap-up/scripts/log-event."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts"
SCRIPT = SCRIPTS / "log-event"
CHECK_VAULT = SCRIPTS / "check-vault"
FIXED_NOW = "2026-12-03 18:05"

# Runs log-event in-process with a log file whose write or flush fails after some bytes land.
FAULT_DRIVER = """
import errno, importlib.machinery, importlib.util, os, sys
sys.dont_write_bytecode = True
script, mode, argv = sys.argv[1], sys.argv[2], sys.argv[3:]
loader = importlib.machinery.SourceFileLoader("log_event", script)
mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("log_event", loader))
loader.exec_module(mod)
real_open = open

def full():
    return OSError(errno.ENOSPC, "No space left on device")

class Faulty:
    def __init__(self, fh):
        self.fh = fh
    def __enter__(self):
        return self
    def __exit__(self, *exc):
        self.fh.close()
        return False
    def __getattr__(self, name):
        return getattr(self.fh, name)
    def write(self, data):
        if mode.startswith("partial"):
            self.fh.write(data[:10])
            self.fh.flush()
            raise full()
        return self.fh.write(data)
    def flush(self):
        self.fh.flush()
        if mode == "flush":
            raise full()

def fake_open(path, m="r", *args, **kwargs):
    fh = real_open(path, m, *args, **kwargs)
    return Faulty(fh) if "a" in m else fh

def no_truncate(*args):
    raise OSError(errno.EROFS, "Read-only file system")

mod.open = fake_open
if mode in ("partial-stuck", "partial-stuck-record"):
    os.truncate = no_truncate
if mode in ("record-undo-fail", "partial-stuck-record"):
    real_replace = mod.replace_file
    calls = {"n": 0}
    def faulty_replace(path, content):
        calls["n"] += 1
        if calls["n"] >= 2:
            raise OSError(errno.EROFS, "Read-only file system")
        return real_replace(path, content)
    mod.replace_file = faulty_replace
sys.exit(mod.main(argv))
"""
TASK = "2026-12-03-demo"

RECORD = (
    "---\n"
    f"id: {TASK}\n"
    "project: demo\n"
    "workflow: build\n"
    "opened: 2026-12-03 10:00\n"
    "needs_user:\n"
    "closed:\n"
    "outcome:\n"
    "worktree:\n"
    'sessions: ["claude:abc"]\n'
    "---\n"
    "## Asked\n"
    "Build it.\n"
    "## Timeline\n"
    "- 10:00 opened\n"
    "- 10:05 builder launched (claude:abc, address t1)\n"
    "\n"
    "## Questions and answers\n"
    "- 10:30 Q: Approve plan?\n"
    '  A (10:35): "Yes"\n'
    "## Follow-ups\n"
)


def _env(clock_now: Optional[str] = FIXED_NOW) -> Dict[str, str]:
    env = os.environ.copy()
    env.pop("LAIMA_CLOCK_NOW", None)
    if clock_now is not None:
        env["LAIMA_CLOCK_NOW"] = clock_now
    return env


class LogEventTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self._tmp.name)
        (self.vault / "Laima").mkdir()
        (self.vault / "work").mkdir()
        self.record = self.vault / "work" / f"{TASK}.md"
        self.record.write_text(RECORD, encoding="utf-8")
        self.log = self.vault / "Laima" / "log" / "2026-12-03.md"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_log(
        self,
        *args: str,
        clock_now: Optional[str] = FIXED_NOW,
        direct: bool = False,
        vault: bool = True,
    ) -> subprocess.CompletedProcess:
        cmd: List[str] = [str(SCRIPT)] if direct else [sys.executable, str(SCRIPT)]
        cmd.extend(args)
        if vault:
            cmd.extend(["--vault", str(self.vault)])
        return subprocess.run(cmd, env=_env(clock_now), text=True, capture_output=True)

    def run_check_vault(self, *args: str) -> subprocess.CompletedProcess:
        cmd = [sys.executable, str(CHECK_VAULT), "--vault", str(self.vault), *args]
        return subprocess.run(cmd, env=_env(), text=True, capture_output=True)

    def snapshot(self) -> Dict[str, bytes]:
        return {
            str(p.relative_to(self.vault)): p.read_bytes()
            for p in sorted(self.vault.rglob("*"))
            if p.is_file()
        }

    def assert_rejected(self, code: int, *args: str, message: str, **kw: object) -> None:
        before = self.snapshot()
        res = self.run_log(*args, **kw)  # type: ignore[arg-type]
        self.assertEqual(res.returncode, code, res.stdout + res.stderr)
        self.assertIn(message, res.stderr)
        self.assertEqual(res.stdout, "")
        self.assertEqual(self.snapshot(), before, "nothing may be written on failure")

    def test_creates_log_and_echoes_canonical_line(self) -> None:
        res = self.run_log(TASK, "opened", "build the demo", direct=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        expected = f"- 18:05 [[{TASK}]] opened — build the demo"
        self.assertEqual(res.stdout, expected + "\n")
        self.assertEqual(
            self.log.read_text(encoding="utf-8"), "# 2026-12-03\n\n" + expected + "\n"
        )

    def test_appends_after_missing_trailing_newline(self) -> None:
        self.log.parent.mkdir(parents=True)
        self.log.write_text(f"- 17:00 [[{TASK}]] opened — earlier", encoding="utf-8")
        res = self.run_log("laima", "set-up", "added a project")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(
            self.log.read_text(encoding="utf-8"),
            f"- 17:00 [[{TASK}]] opened — earlier\n"
            "- 18:05 [[laima]] set-up — added a project\n",
        )

    def test_appends_to_existing_log_unchanged(self) -> None:
        self.log.parent.mkdir(parents=True)
        self.log.write_text("- 17:00 [[laima]] set-up — added a project\n", encoding="utf-8")
        res = self.run_log("laima", "set-up", "added a second project")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(
            self.log.read_text(encoding="utf-8"),
            "- 17:00 [[laima]] set-up — added a project\n"
            "- 18:05 [[laima]] set-up — added a second project\n",
        )

    def test_session_evidence_and_dispositions_format(self) -> None:
        res = self.run_log(
            TASK,
            "handed-off",
            "  build verified  ",
            "--session",
            "builder claude:3f2a",
            "--evidence",
            "9c1e2d4",
            "--disposition",
            "held t42 until review",
            "--disposition",
            "released t43",
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        expected = (
            f"- 18:05 [[{TASK}]] handed-off — build verified (builder claude:3f2a) → 9c1e2d4;"
            " held t42 until review; released t43"
        )
        self.assertEqual(res.stdout, expected + "\n")
        self.assertEqual(
            self.log.read_text(encoding="utf-8"), "# 2026-12-03\n\n" + expected + "\n"
        )

    def test_launched_session_without_id(self) -> None:
        res = self.run_log(TASK, "launched", "builder", "--session", "builder claude")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout, f"- 18:05 [[{TASK}]] launched — builder (builder claude)\n")

    def test_handed_off_session_requires_disposition(self) -> None:
        self.assert_rejected(
            2,
            TASK,
            "handed-off",
            "done",
            "--session",
            "builder claude:1",
            message="requires --disposition",
        )
        res = self.run_log(
            TASK, "handed-off", "done", "--session", "reviewer codex:9", "--no-disposition"
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(
            res.stdout, f"- 18:05 [[{TASK}]] handed-off — done (reviewer codex:9); unowned\n"
        )
        check = self.run_check_vault("--strict")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_no_disposition_scope_and_stray_unowned_rejected(self) -> None:
        self.assert_rejected(
            2,
            TASK,
            "answered",
            "ok",
            "--session",
            "reviewer codex:9",
            "--no-disposition",
            message="only for handed-off",
        )
        self.assert_rejected(
            2,
            TASK,
            "handed-off",
            "checked report",
            "--no-disposition",
            message="requires a named session",
        )
        self.assert_rejected(
            2,
            TASK,
            "handed-off",
            "checked report",
            "--session",
            "reviewer codex",
            "--no-disposition",
            message="requires a named session",
        )
        self.assert_rejected(
            2,
            TASK,
            "handed-off",
            "done; unowned",
            "--session",
            "reviewer codex:9",
            message="pass it with --no-disposition",
        )
        self.assert_rejected(
            2,
            TASK,
            "handed-off",
            "done",
            "--session",
            "reviewer codex:9",
            "--evidence",
            "PR #9; unowned",
            message="pass it with --no-disposition",
        )
        # Named session in detail text also satisfies --no-disposition and round-trips cleanly.
        res = self.run_log(
            TASK, "handed-off", "checked (reviewer codex:9)", "--evidence", "report", "--no-disposition"
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(
            res.stdout,
            f"- 18:05 [[{TASK}]] handed-off — checked (reviewer codex:9) → report; unowned\n",
        )
        check = self.run_check_vault("--strict")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_handed_off_without_session_needs_no_disposition(self) -> None:
        res = self.run_log(TASK, "handed-off", "checked the report")
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_no_disposition_conflicts_with_disposition(self) -> None:
        self.assert_rejected(
            2,
            TASK,
            "handed-off",
            "done",
            "--session",
            "builder claude:1",
            "--disposition",
            "released t1",
            "--no-disposition",
            message="conflicts",
        )

    def test_invalid_dispositions_rejected(self) -> None:
        for disp in (
            "released",
            "released t1 now",
            "freed t1",
            "held t1",
            "held t1 until",
            "held t1 until review → x",
            "held t1 until a; b",
            "released t1;",
        ):
            with self.subTest(disp=disp):
                self.assert_rejected(
                    2, TASK, "answered", "ok", "--disposition", disp, message="--disposition"
                )

    def test_stray_disposition_in_text_rejected(self) -> None:
        self.assert_rejected(
            2, TASK, "handed-off", "done; released t1", message="pass it with --disposition"
        )
        self.assert_rejected(
            2,
            TASK,
            "answered",
            "ok",
            "--evidence",
            "PR #3; held t1 until merge",
            message="pass it with --disposition",
        )

    def test_invalid_event_and_task_ids_rejected(self) -> None:
        self.assert_rejected(2, TASK, "closed", "x", message='unknown event "closed" (valid: opened,')
        for task_id in ("[[2026-12-03-demo]]", "'2026-12-03-demo'", "demo", "2026-12-03-Demo", "Laima"):
            with self.subTest(task_id=task_id):
                self.assert_rejected(2, task_id, "opened", "x", message="task id")

    def test_bad_text_rejected(self) -> None:
        cases = [
            ("at 17:3x", "placeholder time"),
            ("at 9:XX", "placeholder time"),
            ("line\nbreak", "newline"),
            ("crlf\r", "newline"),
            ("esc \x1b[31m", "control character U+001B"),
            ("tab\there", "control character U+0009"),
            ("del\x7f", "control character U+007F"),
            ("sep x", "control character U+2028"),
            ("   ", "detail is empty"),
            ("", "detail is empty"),
        ]
        for detail, message in cases:
            with self.subTest(detail=detail):
                self.assert_rejected(2, TASK, "opened", detail, message=message)
        self.assert_rejected(2, TASK, "opened", "x", "--evidence", "", message="--evidence is empty")
        self.assert_rejected(
            2, TASK, "opened", "x", "--timeline", "at 10:xx", message="placeholder time"
        )

    def test_bad_session_rejected(self) -> None:
        for session in ("builder", "Builder claude:1", "builder claude:1 extra", "builder (claude:1)"):
            with self.subTest(session=session):
                self.assert_rejected(
                    2, TASK, "launched", "x", "--session", session, message="--session"
                )

    def test_no_time_flag_even_abbreviated(self) -> None:
        for flag in ("--time", "--now", "--tim"):
            with self.subTest(flag=flag):
                self.assert_rejected(
                    2, TASK, "opened", "x", flag, "10:00", message="unrecognized arguments"
                )

    def test_clock_env_validation(self) -> None:
        for value in ("2026-12-03", "2026-12-03T18:05", "2026-13-03 18:05", "2026-12-03 24:00"):
            with self.subTest(value=value):
                self.assert_rejected(
                    2, TASK, "opened", "x", message="LAIMA_CLOCK_NOW", clock_now=value
                )

    def test_real_clock_when_env_unset(self) -> None:
        res = self.run_log("laima", "set-up", "x", clock_now=None)
        self.assertEqual(res.returncode, 0, res.stderr)
        logs = list((self.vault / "Laima" / "log").glob("*.md"))
        self.assertEqual(len(logs), 1)
        line = logs[0].read_text(encoding="utf-8")
        self.assertTrue(line.startswith(f"# {logs[0].stem}\n\n"))
        self.assertTrue(line.endswith(res.stdout))
        self.assertRegex(logs[0].name, r"^\d{4}-\d{2}-\d{2}\.md$")
        self.assertRegex(line, r"^# \d{4}-\d{2}-\d{2}\n\n- \d{2}:\d{2} \[\[laima\]\] set-up — x\n$")

    def test_missing_vault_rejected(self) -> None:
        res = subprocess.run(
            [sys.executable, str(SCRIPT), "laima", "set-up", "x", "--vault", str(self.vault / "nope")],
            env=_env(),
            text=True,
            capture_output=True,
        )
        self.assertEqual(res.returncode, 2)
        self.assertIn("not a Laima vault", res.stderr)

    def test_timeline_same_day_inserts_before_next_section(self) -> None:
        res = self.run_log(TASK, "asked", "plan approval", "--timeline", "asked for plan approval")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout, f"- 18:05 [[{TASK}]] asked — plan approval\n")
        self.assertEqual(
            self.record.read_text(encoding="utf-8"),
            RECORD.replace(
                "address t1)\n\n## Questions",
                "address t1)\n- 18:05 asked for plan approval\n\n## Questions",
            ),
        )

    def test_timeline_later_day_is_dated(self) -> None:
        res = self.run_log(TASK, "failed", "tests red", "--timeline", "tests red", clock_now="2026-12-05 09:01")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("- 2026-12-05 09:01 tests red\n\n## Questions", self.record.read_text(encoding="utf-8"))
        self.assertTrue((self.vault / "Laima" / "log" / "2026-12-05.md").is_file())

    def test_timeline_missing_opened_is_dated(self) -> None:
        self.record.write_text(RECORD.replace("opened: 2026-12-03 10:00\n", ""), encoding="utf-8")
        res = self.run_log(TASK, "failed", "x", "--timeline", "y")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("- 2026-12-03 18:05 y\n", self.record.read_text(encoding="utf-8"))

    def test_timeline_last_section_without_trailing_newline(self) -> None:
        text = "---\nid: x\nopened: 2026-12-03 10:00\n---\n## Asked\nIt.\n## Timeline\n- 10:00 opened"
        self.record.write_text(text, encoding="utf-8")
        res = self.run_log(TASK, "failed", "x", "--timeline", "step failed")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(self.record.read_text(encoding="utf-8"), text + "\n- 18:05 step failed\n")

    def test_timeline_empty_section_and_trailing_blank_lines(self) -> None:
        text = "---\nopened: 2026-12-03 10:00\n---\n## Timeline\n\n\n## Outcome\n"
        self.record.write_text(text, encoding="utf-8")
        res = self.run_log(TASK, "opened", "x", "--timeline", "opened")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(
            self.record.read_text(encoding="utf-8"),
            "---\nopened: 2026-12-03 10:00\n---\n## Timeline\n- 18:05 opened\n\n\n## Outcome\n",
        )

    def test_timeline_crlf_record_keeps_crlf(self) -> None:
        crlf = RECORD.replace("\n", "\r\n").encode("utf-8")
        self.record.write_bytes(crlf)
        res = self.run_log(TASK, "asked", "x", "--timeline", "asked")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(
            self.record.read_bytes(),
            crlf.replace(b"address t1)\r\n", b"address t1)\r\n- 18:05 asked\r\n"),
        )

    def test_timeline_ignores_heading_in_fence_and_keeps_mode(self) -> None:
        text = (
            "---\nopened: 2026-12-03 10:00\n---\n## Asked\n```\n## Timeline\n- fake\n```\n"
            "## Timeline\n- 10:00 opened\n```\n## Not a heading\n```\n## Outcome\n"
        )
        self.record.write_text(text, encoding="utf-8")
        os.chmod(self.record, 0o640)
        res = self.run_log(TASK, "opened", "x", "--timeline", "late")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(
            self.record.read_text(encoding="utf-8"),
            text.replace("```\n## Outcome", "```\n- 18:05 late\n## Outcome"),
        )
        self.assertEqual(self.record.stat().st_mode & 0o777, 0o640)

    def test_timeline_failures_write_nothing(self) -> None:
        self.assert_rejected(
            1, "2026-12-03-missing", "opened", "x", "--timeline", "y", message="not found"
        )
        self.record.write_text(RECORD.replace("## Timeline\n", "## Log\n"), encoding="utf-8")
        self.assert_rejected(1, TASK, "opened", "x", "--timeline", "y", message='no "## Timeline"')
        self.assert_rejected(2, "laima", "wrap-up", "x", "--timeline", "y", message="not laima")
        self.assert_rejected(
            2, TASK, "asked", "x", "--timeline", "Q: approve?", message="Questions and answers"
        )

    def test_log_write_failure_rolls_back_record(self) -> None:
        log_dir = self.vault / "Laima" / "log"
        log_dir.mkdir()
        self.log.mkdir()  # a directory where the log file should be
        before = self.record.read_bytes()
        res = self.run_log(TASK, "opened", "x", "--timeline", "y")
        self.assertEqual(res.returncode, 1)
        self.assertIn("nothing written", res.stderr)
        self.assertEqual(self.record.read_bytes(), before)

    def test_undecodable_argument_rejected_before_any_write(self) -> None:
        before = self.snapshot()
        cmd = [sys.executable, str(SCRIPT), TASK, "opened", b"bad\xff", "--timeline", "fine"]
        cmd += ["--vault", str(self.vault)]
        res = subprocess.run(cmd, env=_env(), capture_output=True)
        self.assertEqual(res.returncode, 2, res.stderr)
        self.assertIn(b"detail is not valid UTF-8", res.stderr)
        self.assertNotIn(b"Traceback", res.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_session_in_detail_needs_disposition_on_handed_off(self) -> None:
        self.assert_rejected(
            2, TASK, "handed-off", "report checked (builder claude:3f)", message="requires --disposition"
        )
        res = self.run_log(TASK, "handed-off", "report checked (builder claude:3f)", "--disposition", "released t3")
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_earlier_time_than_last_line_warns_but_writes(self) -> None:
        self.log.parent.mkdir(parents=True)
        self.log.write_text("- 18:30 [[laima]] set-up — first change\n", encoding="utf-8")
        res = self.run_log("laima", "set-up", "second change")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("after a 18:30 line", res.stderr)
        self.assertTrue(
            self.log.read_text(encoding="utf-8").endswith("- 18:05 [[laima]] set-up — second change\n")
        )
        quiet = self.run_log("laima", "set-up", "third change", clock_now="2026-12-03 18:30")
        self.assertEqual(quiet.stderr, "")

    def test_narrow_stdout_encoding_still_succeeds(self) -> None:
        env = _env()
        env["PYTHONIOENCODING"] = "ascii"
        cmd = [sys.executable, str(SCRIPT), TASK, "opened", "x", "--vault", str(self.vault)]
        res = subprocess.run(cmd, env=env, capture_output=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout, f"- 18:05 [[{TASK}]] opened — x\n".encode("utf-8"))

    def test_timeline_skips_heading_inside_html_comment(self) -> None:
        text = (
            "---\nopened: 2026-12-03 10:00\n---\n## Timeline\n- 10:00 opened\n<!--\n## old notes\n-->\n"
            "## Outcome\n"
        )
        self.record.write_text(text, encoding="utf-8")
        res = self.run_log(TASK, "opened", "x", "--timeline", "late")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(
            self.record.read_text(encoding="utf-8"),
            text.replace("-->\n## Outcome", "-->\n- 18:05 late\n## Outcome"),
        )

    def test_timeline_iso_opened_counts_as_same_day(self) -> None:
        self.record.write_text(RECORD.replace("opened: 2026-12-03 10:00", "opened: 2026-12-03T10:00"), encoding="utf-8")
        res = self.run_log(TASK, "opened", "x", "--timeline", "same day")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("\n- 18:05 same day\n", self.record.read_text(encoding="utf-8"))

    def test_event_list_matches_log_guide_and_check_vault(self) -> None:
        def events(path: Path, pattern: str) -> List[str]:
            return sorted(re.findall(pattern, path.read_text(encoding="utf-8")))

        guide = REPO_ROOT / "local" / "Laima" / "log" / "AGENTS.md"
        listed = events(guide, r"(?m)^\| `([a-z-]+)` \|")
        self.assertEqual(len(listed), 11)
        found = {}
        for script in (SCRIPT, CHECK_VAULT):
            source = script.read_text(encoding="utf-8")
            block = re.search(r"VALID_EVENTS = [^)]*\)", source)
            assert block is not None
            with self.subTest(script=script.name):
                found[script] = sorted(re.findall(r'"([a-z-]+)"', block.group(0)))
                expected = listed if script is SCRIPT else sorted(set(listed) | {"usage"})
                self.assertEqual(found[script], expected)
        # check-vault keeps "usage" so historical logs using it still validate; log-event no longer writes it.
        self.assertEqual(found[CHECK_VAULT], sorted(set(found[SCRIPT]) | {"usage"}))

    def run_faulty(self, mode: str, *args: str) -> subprocess.CompletedProcess:
        driver = self.vault.parent / f"{self.vault.name}-driver.py"
        driver.write_text(FAULT_DRIVER, encoding="utf-8")
        self.addCleanup(driver.unlink)
        cmd = [sys.executable, "-B", str(driver), str(SCRIPT), mode, *args, "--vault", str(self.vault)]
        return subprocess.run(cmd, env=_env(), text=True, capture_output=True)

    def test_partial_append_failure_restores_log_and_record(self) -> None:
        self.log.parent.mkdir(parents=True)
        self.log.write_text("- 17:00 [[laima]] usage — 40% left\n", encoding="utf-8")
        before = self.snapshot()
        res = self.run_faulty("partial", TASK, "opened", "x", "--timeline", "y")
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertIn("nothing written", res.stderr)
        self.assertEqual(res.stdout, "")
        self.assertEqual(self.snapshot(), before)

    def test_flush_failure_removes_new_log(self) -> None:
        before = self.snapshot()
        res = self.run_faulty("flush", TASK, "opened", "x", "--timeline", "y")
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertIn("nothing written", res.stderr)
        self.assertFalse(self.log.exists())
        self.assertEqual(self.snapshot(), before)

    def test_failed_log_restore_is_reported(self) -> None:
        self.log.parent.mkdir(parents=True)
        self.log.write_text("- 17:00 [[laima]] usage — 40% left\n", encoding="utf-8")
        record_before = self.record.read_bytes()
        res = self.run_faulty("partial-stuck", TASK, "opened", "x", "--timeline", "y")
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertIn("could not undo", res.stderr)
        self.assertIn("may end in a partial line", res.stderr)
        self.assertIn("compare both files", res.stderr)
        self.assertNotIn("nothing written", res.stderr)
        self.assertEqual(self.record.read_bytes(), record_before)

    def test_failed_record_rollback_is_reported_and_timeline_remains(self) -> None:
        self.log.parent.mkdir(parents=True)
        self.log.write_text("- 17:00 [[laima]] usage — 40% left\n", encoding="utf-8")
        res = self.run_faulty("partial-stuck-record", TASK, "opened", "x", "--timeline", "y")
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertIn("could not undo", res.stderr)
        self.assertIn("may end in a partial line", res.stderr)
        self.assertIn("the Timeline line stays in", res.stderr)
        self.assertIn("compare both files", res.stderr)
        self.assertNotIn("nothing written", res.stderr)
        self.assertIn("- 18:05 y\n", self.record.read_text(encoding="utf-8"))

    def test_symlinks_inside_vault_rejected_without_touching_sentinels(self) -> None:
        with tempfile.TemporaryDirectory() as ext_td:
            ext = Path(ext_td)
            sentinel_log = ext / "sentinel-log.md"
            sentinel_log.write_text("SENTINEL LOG\n", encoding="utf-8")
            sentinel_rec = ext / "sentinel-rec.md"
            sentinel_rec.write_text(RECORD, encoding="utf-8")
            ext_log_dir = ext / "ext-log"
            ext_log_dir.mkdir()
            ext_work_dir = ext / "ext-work"
            ext_work_dir.mkdir()
            (ext_work_dir / f"{TASK}.md").write_text(RECORD, encoding="utf-8")
            ext_laima = ext / "ext-laima"
            ext_laima.mkdir()

            # 1. Symlinked vault root itself is permitted (resolved once).
            vault_link = ext / "vault-link"
            vault_link.symlink_to(self.vault)
            res_root = subprocess.run(
                [sys.executable, str(SCRIPT), "laima", "set-up", "ok", "--vault", str(vault_link)],
                env=_env(),
                text=True,
                capture_output=True,
            )
            self.assertEqual(res_root.returncode, 0, res_root.stderr)
            self.log.unlink()

            # 2. Live symlink log leaf -> sentinel untouched.
            self.log.parent.mkdir(parents=True, exist_ok=True)
            self.log.symlink_to(sentinel_log)
            res = self.run_log(TASK, "opened", "x", "--timeline", "y")
            self.assertEqual(res.returncode, 1, res.stderr)
            self.assertIn("refusing symlink", res.stderr)
            self.assertEqual(sentinel_log.read_text(encoding="utf-8"), "SENTINEL LOG\n")
            self.assertEqual(self.record.read_text(encoding="utf-8"), RECORD)
            self.log.unlink()

            # 3. Dangling symlink log leaf -> target not created.
            dangling_log = ext / "dangling-log.md"
            self.log.symlink_to(dangling_log)
            res = self.run_log(TASK, "opened", "x")
            self.assertEqual(res.returncode, 1, res.stderr)
            self.assertIn("refusing symlink", res.stderr)
            self.assertFalse(dangling_log.exists())
            self.log.unlink()

            # 4. Symlinked Laima/log/ directory -> external dir stays empty.
            self.log.parent.rmdir()
            self.log.parent.symlink_to(ext_log_dir)
            res = self.run_log(TASK, "opened", "x")
            self.assertEqual(res.returncode, 1, res.stderr)
            self.assertIn("refusing symlink", res.stderr)
            self.assertEqual(list(ext_log_dir.iterdir()), [])
            self.log.parent.unlink()

            # 5. Live & dangling symlink record leaf -> sentinel untouched, log not created.
            self.record.unlink()
            self.record.symlink_to(sentinel_rec)
            res = self.run_log(TASK, "opened", "x", "--timeline", "y")
            self.assertEqual(res.returncode, 1, res.stderr)
            self.assertIn("refusing symlink", res.stderr)
            self.assertEqual(sentinel_rec.read_text(encoding="utf-8"), RECORD)
            self.assertFalse(self.log.exists())
            self.record.unlink()

            dangling_rec = ext / "dangling-rec.md"
            self.record.symlink_to(dangling_rec)
            res = self.run_log(TASK, "opened", "x", "--timeline", "y")
            self.assertEqual(res.returncode, 1, res.stderr)
            self.assertIn("refusing symlink", res.stderr)
            self.assertFalse(dangling_rec.exists())
            self.assertFalse(self.log.exists())
            self.record.unlink()

            # 6. Symlinked work/ parent: rejected WITH --timeline, allowed WITHOUT --timeline.
            (self.vault / "work").rmdir()
            (self.vault / "work").symlink_to(ext_work_dir)
            res_tl = self.run_log(TASK, "opened", "x", "--timeline", "y")
            self.assertEqual(res_tl.returncode, 1, res_tl.stderr)
            self.assertIn("refusing symlink", res_tl.stderr)
            self.assertEqual((ext_work_dir / f"{TASK}.md").read_text(encoding="utf-8"), RECORD)
            self.assertFalse(self.log.exists())

            res_log_only = self.run_log(TASK, "opened", "x")
            self.assertEqual(res_log_only.returncode, 0, res_log_only.stderr)
            self.assertTrue(self.log.is_file())
            (self.vault / "work").unlink()
            (self.vault / "work").mkdir()
            self.record.write_text(RECORD, encoding="utf-8")

            # 7. Symlinked Laima/ parent -> external dir untouched.
            shutil.rmtree(self.vault / "Laima")
            (self.vault / "Laima").symlink_to(ext_laima)
            res_laima = self.run_log("laima", "set-up", "x")
            self.assertEqual(res_laima.returncode, 1, res_laima.stderr)
            self.assertIn("refusing symlink", res_laima.stderr)
            self.assertEqual(list(ext_laima.iterdir()), [])

    def test_task_id_with_trailing_newline_rejected(self) -> None:
        self.assert_rejected(
            2, f"{TASK}\n", "opened", "x", "--timeline", "y", message="newline not allowed in task id"
        )
        self.assert_rejected(2, "２026-12-03-demo", "opened", "x", message="task id")

    def test_timeline_open_to_eof_in_unclosed_block_rejected(self) -> None:
        for opener, block in (("<!--", "HTML comment"), ("~~~text", "code fence"), ("```", "code fence")):
            with self.subTest(opener=opener):
                self.record.write_text(
                    "---\nopened: 2026-12-03 10:00\n---\n## Timeline\n- 10:00 opened\n"
                    f"{opener}\n## hidden\n- 10:01 hidden\n",
                    encoding="utf-8",
                )
                self.assert_rejected(
                    1, TASK, "launched", "x", "--timeline", "y", message=f"runs into an unclosed {block}"
                )

    def test_clock_env_set_but_empty_or_non_ascii_rejected(self) -> None:
        for value in ("", "٢٠٢٦-12-03 18:05", "2026-12-03 18:05\n"):
            with self.subTest(value=value):
                self.assert_rejected(2, TASK, "opened", "x", message="LAIMA_CLOCK_NOW", clock_now=value)

    def test_vault_argument_checked_without_trimming(self) -> None:
        for value, message in (
            (f"{self.vault}\nother", "newline not allowed in --vault"),
            (f"{self.vault}-17:3x", "placeholder time"),
            ("", "--vault is empty"),
        ):
            with self.subTest(value=value):
                before = self.snapshot()
                cmd = [sys.executable, str(SCRIPT), "laima", "set-up", "x", "--vault", value]
                res = subprocess.run(cmd, env=_env(), text=True, capture_output=True)
                self.assertEqual(res.returncode, 2, res.stderr)
                self.assertIn(message, res.stderr)
                self.assertEqual(self.snapshot(), before)
        spaced = Path(f"{self.vault} ")
        (spaced / "Laima").mkdir(parents=True)
        self.addCleanup(shutil.rmtree, spaced)
        cmd = [sys.executable, str(SCRIPT), "laima", "set-up", "x", "--vault", str(spaced)]
        res = subprocess.run(cmd, env=_env(), text=True, capture_output=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue((spaced / "Laima" / "log" / "2026-12-03.md").is_file())

    def test_finished_requires_outcome_label_before_suffixes(self) -> None:
        suffix = ("--session", "builder claude:abc", "--evidence", "delivered: old build")
        for detail in ("answered", "Answered a question", "dropped: cancelled", "done"):
            with self.subTest(detail=detail):
                self.assert_rejected(2, TASK, "finished", detail, *suffix, message="finished detail")
        archived = self.record.parent / "archive" / "2026-12" / self.record.name
        archived.parent.mkdir(parents=True)
        self.record.rename(archived)
        for outcome in ("delivered", "answered", "failed"):
            with self.subTest(outcome=outcome):
                archived.write_text(RECORD.replace("closed:\noutcome:", f"closed: {FIXED_NOW}\noutcome: {outcome}"))
                self.assertEqual(self.run_log(TASK, "opened", "demo").returncode, 0)
                result = self.run_log(TASK, "finished", f"{outcome}: demo", *suffix)
                self.assertEqual(result.returncode, 0, result.stderr)
                check = self.run_check_vault("--strict", "--reconcile", "--include-archive")
                self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
                self.log.unlink()

    def test_round_trip_passes_check_vault_strict(self) -> None:
        calls = [
            (TASK, "handed-off", "builder claude:abc at t1 already absent; verified diff",
             "--evidence", "full listing and abc1234", "--timeline", "claude:abc absent from listing; checked abc1234"),
            (TASK, "launched", "reviewer", "--session", "reviewer codex:9", "--timeline", "reviewer launched (codex:9)"),
            (TASK, "handed-off", "review clean", "--session", "reviewer codex:9", "--evidence", "report", "--disposition", "held t9 until merge"),
            (TASK, "handed-off", "adopted check", "--session", "builder claude:4", "--evidence", "abc1234", "--no-disposition"),
            (TASK, "answered", "user approved merge", "--evidence", "PR #12", "--disposition", "released t9"),
            ("laima", "wrap-up", "1 open, 0 closed; 0 repaired"),
        ]
        for i, call in enumerate(calls):
            res = self.run_log(*call, clock_now=f"2026-12-03 18:0{i}")
            self.assertEqual(res.returncode, 0, res.stderr)
        check = self.run_check_vault("--strict")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertIn("OK (0 errors, 0 warnings)", check.stdout)

    def test_shell_expansion_guard_rejects_zsh_artifacts_and_allows_legitimate_text(self) -> None:
        bad_samples = (
            "cost ~zsh.50",
            "cost ~zsh",
            "cost ~/opt/homebrew/bin/zsh.50",
            "free (zsh)",
            "free (/opt/homebrew/bin/zsh)",
            "cost (zsh.12)",
            "bench (zsh.001887, p50 194ms)",
            "spend (zsh.293 cash)",
            "audit (zsh, no git corruption)",
            "Deferred (zsh, 4 children)",
            "spent zsh.50 today",
            "zsh.00 budget",
            "spent /opt/homebrew/bin/zsh.50 today",
            "using zsh local tier",
            "using /opt/homebrew/bin/zsh local tier",
            "using zsh promo lane",
            "running (zsh promo)",
        )
        for sample in bad_samples:
            with self.subTest(field="detail", sample=sample):
                self.assert_rejected(2, TASK, "opened", sample, message="zsh $0 expansion")
            with self.subTest(field="evidence", sample=sample):
                self.assert_rejected(
                    2, TASK, "opened", "ok", "--evidence", sample, message="zsh $0 expansion"
                )
            with self.subTest(field="timeline", sample=sample):
                self.assert_rejected(
                    2, TASK, "opened", "ok", "--timeline", sample, message="zsh $0 expansion"
                )

        good_samples = (
            "updated zsh config",
            "edited ~/.config/zsh/local.zsh",
            "fixed quoting (in zsh)",
            "zsh 5.9 installed",
            "edit zsh local.zsh",
            "cost ~$0.50",
            "free ($0)",
            "note ~zshfoo",
        )
        for i, sample in enumerate(good_samples):
            with self.subTest(sample=sample):
                res = self.run_log(
                    TASK,
                    "opened",
                    sample,
                    "--evidence",
                    sample,
                    "--timeline",
                    sample,
                    clock_now=f"2026-12-03 18:1{i}",
                )
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_positional_param_expansion_guard_rejects_stripped_decimals_and_allows_prose(
        self,
    ) -> None:
        bad_samples = (
            ".00/hr",
            "rate .00/hr",
            "billed (.20/hr)",
            "cost ~.50",
            "paid .50, confirmed",
            "total (.75)",
            "spent .25",
        )
        for sample in bad_samples:
            with self.subTest(field="detail", sample=sample):
                self.assert_rejected(2, TASK, "opened", sample, message="shell $1-$9 expansion")
            with self.subTest(field="evidence", sample=sample):
                self.assert_rejected(
                    2, TASK, "opened", "ok", "--evidence", sample, message="shell $1-$9 expansion"
                )
            with self.subTest(field="timeline", sample=sample):
                self.assert_rejected(
                    2, TASK, "opened", "ok", "--timeline", sample, message="shell $1-$9 expansion"
                )

        # --detail-file bypasses shell expansion and accepts literal values.
        detail_file = self.vault / "rate.txt"
        detail_file.write_text("rate .00/hr literal\n", encoding="utf-8")
        res_file = self.run_log(TASK, "opened", "--detail-file", str(detail_file))
        self.assertEqual(res_file.returncode, 0, res_file.stderr)
        self.assertIn("rate .00/hr literal", res_file.stdout)

        good_samples = (
            "v0.5 released",
            "score 0.75 passed",
            "edited .md files",
            "updated .local/bin helper",
            "checked .env config",
            "range a..b and ..",
            "latency .5s improved",
            "rate $3.00/hr",
            "billed ($1.20/hr)",
            "checked file.1 and /tmp/.123",
        )
        for i, sample in enumerate(good_samples):
            with self.subTest(sample=sample):
                res = self.run_log(
                    TASK,
                    "opened",
                    sample,
                    "--evidence",
                    sample,
                    "--timeline",
                    sample,
                    clock_now=f"2026-12-03 18:{20 + i:02d}",
                )
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_timeline_rejects_work_record_paths_and_allows_event_text(self) -> None:
        bad_paths = (
            f"local/work/{TASK}.md",
            f"local/work/{TASK}/{TASK}.md",
            f"work/{TASK}.md",
            f"work/{TASK}/{TASK}.md",
            f"./local/work/{TASK}.md",
        )
        for path_str in bad_paths:
            with self.subTest(timeline=path_str):
                self.assert_rejected(
                    2,
                    TASK,
                    "opened",
                    "ok",
                    "--timeline",
                    path_str,
                    message="--timeline takes event text, not a record path",
                )

        # Event text that merely mentions a record path is still valid.
        res = self.run_log(
            TASK,
            "opened",
            "ok",
            "--timeline",
            f"updated local/work/{TASK}.md with review verdict",
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_detail_file_reads_shell_sensitive_strings_and_validates(self) -> None:
        detail_file = self.vault / "detail.txt"
        detail_file.write_text("delivered: saved ~$0.50 ($0) using `zsh`\r\n", encoding="utf-8")
        res = self.run_log(
            TASK,
            "finished",
            "--detail-file",
            str(detail_file),
            "--timeline",
            "closed cleanly",
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        expected = f"- 18:05 [[{TASK}]] finished — delivered: saved ~$0.50 ($0) using `zsh`"
        self.assertEqual(res.stdout, expected + "\n")
        self.assertIn(expected + "\n", self.log.read_text(encoding="utf-8"))

        # Conflict: both positional detail and --detail-file.
        self.assert_rejected(
            2,
            TASK,
            "opened",
            "inline",
            "--detail-file",
            str(detail_file),
            message="cannot pass both",
        )
        # Missing: neither detail nor --detail-file.
        self.assert_rejected(2, TASK, "opened", message="detail is required")
        # Empty --detail-file argument.
        self.assert_rejected(2, TASK, "opened", "--detail-file", "", message="--detail-file is empty")
        # Missing file -> exit 1.
        self.assert_rejected(
            1,
            TASK,
            "opened",
            "--detail-file",
            str(self.vault / "missing.txt"),
            message="cannot read --detail-file",
        )
        # Multiline file -> exit 2.
        multi = self.vault / "multi.txt"
        multi.write_text("line one\nline two\n", encoding="utf-8")
        self.assert_rejected(
            2, TASK, "opened", "--detail-file", str(multi), message="newline not allowed"
        )
        # --detail-file bypasses the shell-expansion guard since it never passes through a shell,
        # allowing legitimate strings like "default shell (zsh)" or "set zsh local options".
        literal_file = self.vault / "literal.txt"
        literal_file.write_text("default shell (zsh) with zsh local options\n", encoding="utf-8")
        res_lit = self.run_log(
            TASK, "opened", "--detail-file", str(literal_file), clock_now="2026-12-03 18:06"
        )
        self.assertEqual(res_lit.returncode, 0, res_lit.stdout + res_lit.stderr)
        self.assertIn("default shell (zsh) with zsh local options", res_lit.stdout)


# Runs log-event in-process to inject write, rename and rollback faults the real filesystem cannot.
RECOVERY_DRIVER = """
import errno, importlib.machinery, importlib.util, os, sys
sys.dont_write_bytecode = True
script, mode, argv = sys.argv[1], sys.argv[2], sys.argv[3:]
loader = importlib.machinery.SourceFileLoader("log_event", script)
mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("log_event", loader))
loader.exec_module(mod)
real_open = open

def full():
    return OSError(errno.ENOSPC, "No space left on device")

def readonly(*args):
    raise OSError(errno.EROFS, "Read-only file system")

class Faulty:
    def __init__(self, fh):
        self.fh = fh
    def __enter__(self):
        return self
    def __exit__(self, *exc):
        self.fh.close()
        return False
    def __getattr__(self, name):
        return getattr(self.fh, name)
    def write(self, data):
        if mode == "newlog-partial-unlink-fail":
            self.fh.write(data[:10])
            self.fh.flush()
        raise full()
    def flush(self):
        self.fh.flush()
        raise full()

def fake_open(path, m="r", *args, **kwargs):
    fh = real_open(path, m, *args, **kwargs)
    return Faulty(fh) if "a" in m else fh

if mode == "record-kept-clean-log":
    mod.open = fake_open
    real_replace = mod.replace_file
    calls = {"n": 0}
    def faulty_replace(path, content):
        calls["n"] += 1
        if calls["n"] >= 2:
            raise readonly()
        return real_replace(path, content)
    mod.replace_file = faulty_replace
elif mode == "newlog-partial-unlink-fail":
    mod.open = fake_open
    # log-event removes a new log with Path.unlink, which calls os.unlink only from Python 3.11 on: patch both.
    import pathlib
    os.unlink = readonly
    pathlib.Path.unlink = readonly
elif mode == "replace-fail":
    os.replace = readonly
sys.exit(mod.main(argv))
"""


class LogRecoveryTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self._tmp.name)
        (self.vault / "Laima").mkdir()
        (self.vault / "work").mkdir()
        self.record = self.vault / "work" / f"{TASK}.md"
        self.record.write_text(RECORD, encoding="utf-8")
        self.log = self.vault / "Laima" / "log" / "2026-12-03.md"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_log(
        self, *args: str, clock_now: Optional[str] = FIXED_NOW, umask: Optional[int] = None
    ) -> subprocess.CompletedProcess:
        cmd: List[str] = [sys.executable, str(SCRIPT), *args, "--vault", str(self.vault)]
        kwargs: Dict[str, object] = {}
        if umask is not None:
            kwargs["preexec_fn"] = lambda: os.umask(umask)
        return subprocess.run(cmd, env=_env(clock_now), text=True, capture_output=True, **kwargs)  # type: ignore[arg-type]

    def run_check_vault(self, *args: str) -> subprocess.CompletedProcess:
        cmd = [sys.executable, str(CHECK_VAULT), "--vault", str(self.vault), *args]
        return subprocess.run(cmd, env=_env(), text=True, capture_output=True)

    def run_faulty(self, mode: str, *args: str, clock_now: Optional[str] = FIXED_NOW) -> subprocess.CompletedProcess:
        driver = self.vault.parent / f"{self.vault.name}-recovery-driver.py"
        driver.write_text(RECOVERY_DRIVER, encoding="utf-8")
        self.addCleanup(driver.unlink)
        cmd = [sys.executable, "-B", str(driver), str(SCRIPT), mode, *args, "--vault", str(self.vault)]
        return subprocess.run(cmd, env=_env(clock_now), text=True, capture_output=True)

    def snapshot(self) -> Dict[str, bytes]:
        return {
            str(p.relative_to(self.vault)): p.read_bytes()
            for p in sorted(self.vault.rglob("*"))
            if p.is_file()
        }

    def test_interrupted_minute_boundary_repairs_only_missing_log_line(self) -> None:
        opened_record = (
            "---\n"
            f"id: {TASK}\n"
            "project: demo\n"
            "workflow: build\n"
            "opened: 2026-12-03 18:05\n"
            "needs_user:\n"
            "closed:\n"
            "outcome:\n"
            "worktree:\n"
            'sessions: ["claude:abc"]\n'
            "---\n"
            "## Asked\n"
            "Build it.\n"
            "## Timeline\n"
            "- 10:00 started\n"
            "## Questions and answers\n"
            "## Follow-ups\n"
        )
        self.record.write_text(opened_record, encoding="utf-8")
        self.log.parent.mkdir(parents=True)
        self.log.write_text("- 10:00 [[laima]] set-up — 40% left\n", encoding="utf-8")

        res = self.run_faulty(
            "record-kept-clean-log",
            TASK,
            "opened",
            "build the demo",
            "--timeline",
            "opened the record",
            clock_now="2026-12-03 18:05",
        )
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertIn("could not undo", res.stderr)
        self.assertIn("the Timeline line stays in", res.stderr)
        self.assertIn("- 18:05 opened the record\n", self.record.read_text(encoding="utf-8"))
        self.assertEqual(
            self.log.read_text(encoding="utf-8"), "- 10:00 [[laima]] set-up — 40% left\n"
        )

        detected = self.run_check_vault("--reconcile")
        self.assertEqual(detected.returncode, 1, detected.stdout + detected.stderr)
        self.assertIn("missing-opened", detected.stdout)
        self.assertEqual(self.run_check_vault("--strict", "--reconcile").returncode, 1)

        record_after_fault = self.record.read_bytes()
        repair = self.run_log(TASK, "opened", "build the demo", clock_now="2026-12-03 18:06")
        self.assertEqual(repair.returncode, 0, repair.stderr)
        self.assertEqual(repair.stdout, f"- 18:06 [[{TASK}]] opened — build the demo\n")
        self.assertEqual(self.record.read_bytes(), record_after_fault)
        self.assertEqual(self.record.read_text(encoding="utf-8").count("opened the record"), 1)
        self.assertEqual(
            self.log.read_text(encoding="utf-8"),
            "- 10:00 [[laima]] set-up — 40% left\n"
            f"- 18:06 [[{TASK}]] opened — build the demo\n",
        )
        clean = self.run_check_vault("--strict", "--reconcile")
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertIn("OK (0 errors, 0 warnings)", clean.stdout)

    def test_interrupted_midnight_repair_lands_next_day_without_duplicate_timeline(self) -> None:
        self.log.parent.mkdir(parents=True)
        seed = self.run_log(TASK, "opened", "build the demo", clock_now="2026-12-03 10:00")
        self.assertEqual(seed.returncode, 0, seed.stderr)
        before_record = self.record.read_bytes()

        res = self.run_faulty(
            "record-kept-clean-log",
            TASK,
            "handed-off",
            "work passed",
            "--disposition",
            "released t42",
            "--timeline",
            "handed off the work",
            clock_now="2026-12-03 23:59",
        )
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertIn("could not undo", res.stderr)
        record_after_fault = self.record.read_bytes()
        self.assertNotEqual(record_after_fault, before_record)
        self.assertEqual(record_after_fault.decode("utf-8").count("- 23:59 handed off the work\n"), 1)
        log_03 = self.vault / "Laima" / "log" / "2026-12-03.md"
        self.assertEqual(
            log_03.read_text(encoding="utf-8"),
            "# 2026-12-03\n\n" f"- 10:00 [[{TASK}]] opened — build the demo\n",
        )
        log_04 = self.vault / "Laima" / "log" / "2026-12-04.md"
        self.assertFalse(log_04.exists())

        repair = self.run_log(
            TASK,
            "handed-off",
            "work passed",
            "--disposition",
            "released t42",
            clock_now="2026-12-04 00:01",
        )
        self.assertEqual(repair.returncode, 0, repair.stderr)
        self.assertEqual(
            repair.stdout, f"- 00:01 [[{TASK}]] handed-off — work passed; released t42\n"
        )
        self.assertEqual(self.record.read_bytes(), record_after_fault)
        self.assertEqual(record_after_fault.decode("utf-8").count("handed off the work"), 1)
        self.assertNotIn("2026-12-04 00:01 handed off", self.record.read_text(encoding="utf-8"))
        self.assertEqual(
            log_03.read_text(encoding="utf-8"),
            "# 2026-12-03\n\n" f"- 10:00 [[{TASK}]] opened — build the demo\n",
        )
        self.assertEqual(
            log_04.read_text(encoding="utf-8"),
            "# 2026-12-04\n\n"
            f"- 00:01 [[{TASK}]] handed-off — work passed; released t42\n",
        )
        check = self.run_check_vault("--strict", "--reconcile")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_same_minute_repeats_are_both_written(self) -> None:
        first = self.run_log(TASK, "answered", "option A", clock_now="2026-12-03 18:05")
        second = self.run_log(TASK, "answered", "option B", clock_now="2026-12-03 18:05")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(
            self.log.read_text(encoding="utf-8"),
            "# 2026-12-03\n\n"
            f"- 18:05 [[{TASK}]] answered — option A\n"
            f"- 18:05 [[{TASK}]] answered — option B\n",
        )
        check = self.run_check_vault("--strict")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

        same_a = self.run_log(TASK, "answered", "option A", clock_now="2026-12-03 18:05")
        same_b = self.run_log(TASK, "answered", "option A", clock_now="2026-12-03 18:05")
        self.assertEqual(same_a.returncode, 0, same_a.stderr)
        self.assertEqual(same_b.returncode, 0, same_b.stderr)
        self.assertEqual(
            self.log.read_text(encoding="utf-8").count(
                f"- 18:05 [[{TASK}]] answered — option A\n"
            ),
            3,
        )
        check = self.run_check_vault("--strict")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_umask_077_creates_private_log_and_preserves_record_mode(self) -> None:
        res = self.run_log("laima", "set-up", "private", umask=0o077)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(self.log.is_file())
        self.assertEqual(self.log.stat().st_mode & 0o077, 0)
        self.assertEqual(self.log.stat().st_mode & 0o777, 0o600)

        os.chmod(self.record, 0o600)
        res = self.run_log(TASK, "opened", "private", "--timeline", "private note", umask=0o077)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(self.record.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.log.stat().st_mode & 0o777, 0o600)
        leftovers = [p.name for p in (self.vault / "work").iterdir() if p.name != self.record.name]
        self.assertEqual(leftovers, [], "no temp files may remain in work/")

    def test_replace_fault_leaves_record_log_and_workdir_clean(self) -> None:
        self.log.parent.mkdir(parents=True)
        self.log.write_text("- 10:00 [[laima]] set-up — earlier\n", encoding="utf-8")
        before = self.snapshot()

        res = self.run_faulty("replace-fail", TASK, "opened", "x", "--timeline", "y")
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertIn("nothing written", res.stderr)
        self.assertEqual(res.stdout, "")
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(
            sorted(p.name for p in (self.vault / "work").iterdir()), [self.record.name]
        )

    def test_new_log_unlink_failure_reports_could_not_undo_and_restores_record(self) -> None:
        before_record = self.record.read_bytes()
        self.assertFalse(self.log.exists())

        res = self.run_faulty(
            "newlog-partial-unlink-fail", TASK, "opened", "x", "--timeline", "y"
        )
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertIn("could not undo", res.stderr)
        self.assertIn("may end in a partial line", res.stderr)
        self.assertIn("compare both files", res.stderr)
        self.assertNotIn("nothing written", res.stderr)
        self.assertEqual(res.stdout, "")
        self.assertEqual(self.record.read_bytes(), before_record)
        self.assertNotIn("- 18:05 y\n", self.record.read_text(encoding="utf-8"))
        self.assertTrue(self.log.is_file())
        self.assertEqual(self.log.read_bytes(), b"# 2026-12-")
        self.assertEqual(
            sorted(p.name for p in (self.vault / "work").iterdir()), [self.record.name]
        )


if __name__ == "__main__":
    unittest.main()
