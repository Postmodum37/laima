"""Subprocess tests for .agents/skills/wrap-up/scripts/log-event."""

from __future__ import annotations

import fcntl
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
CARD = "worker on Sonnet high, not Opus: one file, and a test proves it; brings back a branch"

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

    def test_session_and_evidence_format(self) -> None:
        res = self.run_log(
            TASK,
            "handed-off",
            "  build verified  ",
            "--session",
            "worker claude:3f2a",
            "--evidence",
            "9c1e2d4",
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        expected = f"- 18:05 [[{TASK}]] handed-off — build verified (worker claude:3f2a) → 9c1e2d4"
        self.assertEqual(res.stdout, expected + "\n")
        self.assertEqual(
            self.log.read_text(encoding="utf-8"), "# 2026-12-03\n\n" + expected + "\n"
        )

    def test_launched_session_without_id(self) -> None:
        res = self.run_log(TASK, "launched", CARD, "--session", "worker claude")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout, f"- 18:05 [[{TASK}]] launched — {CARD} (worker claude)\n")

    def test_launch_takes_a_card(self) -> None:
        folder = self.vault / "work" / TASK
        folder.mkdir()
        (folder / "brief-lead-gone.md").symlink_to("nowhere")
        (self.vault / "Laima" / "setup.md").write_text(
            "| worker | not this table |\n## Roles\n| worker, fast-worker | small jobs: Muse |\n| lead | Opus |\n"
        )
        leaf, routed = "Start no other agent sessions.", "Read docs/model-routing.md before choosing a route."
        ran, failed = f"- 09:00 [[{TASK}]] launched — x\n", f"- 09:01 [[{TASK}]] failed — x\n"
        lead, own = "lead on Opus high, not Neon: only Claude has the tools; brings back a PR", "starts its own reviewer on Neon high"
        for brief, log, detail, miss in (
            ({}, "", CARD, ""),
            ({}, "", "fast-worker on Muse Ember 1.1 max, not Claude Sonnet high: a test proves it; brings back a branch", ""),
            ({}, "", "worker on GPT-5.4 Mini default, not GPT-5.4: small; brings back a list", ""),
            ({}, "", "worker on qwen3:32b high, not Opus: offline; brings back a list", ""),
            ({}, "", "work: opus high, since saves write stored data", "a launch needs its card"),
            ({}, "", CARD.replace("worker", "work"), "a launch needs its card"),
            ({}, "", CARD.replace(" high", ""), "a launch needs its card"),
            ({}, "", CARD.split(";")[0], "a launch needs its card"),
            ({}, "", "worker on Opus high, not claude-opus-5-6 medium: small; brings back a branch", "are one model"),
            ({}, "", "worker on Opus 5.6 high, not Opus: small; brings back a branch", "are one model"),
            ({"lead": routed}, "", lead, "says what it starts"),
            ({"lead": routed}, "", f"Task {lead}; starts nobody", "says what it starts"),
            ({"lead": routed}, "", lead.replace("only Claude has the tools", "fix a start script"), "says what it starts"),
            ({"lead": routed}, "", f"{lead}; {own}", ""),
            ({"lead": leaf}, "", f"{lead}; {own}", "brief-lead.md lets the lead start nobody"),
            ({"lead": routed, "lead-r2": leaf}, "", f"{lead}; {own}", "brief-lead-r2.md lets the lead start nobody"),
            ({"lead": leaf}, "", f"{lead}; the cold start is slow; starts nobody: one small file", ""),
            ({"lead": leaf, "review": leaf}, "", f"{lead}; {own}", ""),
            ({}, ran, CARD, "had a session today"),
            ({}, ran, f"{CARD}; again: the plan is approved, so a fresh build", ""),
            ({}, ran + failed, CARD, ""),
            ({}, ran.replace(TASK, "2026-12-03-other"), CARD, ""),
            ({}, ran, "adopted: a session the user started", ""),
        ):
            with self.subTest(detail=detail, log=log):
                for age, (name, text) in enumerate(brief.items()):
                    (folder / f"brief-{name}.md").write_text(text)
                    os.utime(folder / f"brief-{name}.md", (age, age))
                self.log.parent.mkdir(exist_ok=True)
                self.log.write_bytes(f"# 2026-12-03\n\n{log}".encode() + b"- 09:02 [[laima]] set-up \xe2\x80\x94 \xff\n")
                res = self.run_log(TASK, "launched", detail)
                self.assertEqual(res.returncode, 2 if miss else 0, res.stderr)
                self.assertEqual(self.log.read_text(errors="replace").count(detail), 0 if miss else 1)
                for name in brief:
                    (folder / f"brief-{name}.md").unlink()
                self.assertIn(miss or ("" if "adopted" in detail else "show the user this card"), res.stderr)
                if miss:
                    self.assertIn("<role> on <model effort>, not <other model>: <why>", res.stderr)
                    self.assertIn("| lead | Opus |" if "lead" in detail[:9].lower() else "small jobs: Muse", res.stderr)
                    self.assertNotIn("not this table", res.stderr)

    def test_asked_needs_an_open_question_line_and_counts_what_waits(self) -> None:
        for cue, qa, miss in (
            ("Ship", "- 10:30 Q: Ship?\n- 10:31 Q: Merge?\n", ""),
            ("", "- 10:30 Q: Ship?\n", "no open question"),
            ("2026-12-03 10:30 — Ship", '- 10:30 Q: Ship?\n  A (10:31): "Yes"\n', "no open question"),
            ("Ship", "- 2026-12-02 10:30 Q: Ship?\n", "no open question from today"),
            ("Ship", "- 10:30 Q: (1) Ship? (2) Merge?\n", "several decisions in one question"),
            ("Ship", "- 10:30 Q: Ship (1) with a toggle or (2) without? Recommended: (1).\n", ""),
        ):
            with self.subTest(qa=qa, cue=cue):
                record = RECORD.replace('- 10:30 Q: Approve plan?\n  A (10:35): "Yes"\n', qa)
                self.record.write_text(record.replace("needs_user:", f"needs_user: {cue}"), encoding="utf-8")
                before = self.snapshot()
                res = self.run_log(TASK, "asked", "ship and merge")
                self.assertEqual(res.returncode, 1 if miss else 0, res.stderr)
                self.assertIn(miss or f"how many decisions wait in all: {qa.count(' Q: ')} (", res.stderr)
                self.assertNotIn("Ship?", res.stderr)
                self.assertEqual(self.snapshot() == before, bool(miss))
        for task in ("laima", "2026-12-03-no-record"):
            self.assertEqual(self.run_log(task, "asked", "x").returncode, 0)
        (self.vault / "work" / "2026-12-03-broken").mkdir()
        res = self.run_log(TASK, "answered", "x")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("wait in all: 1 (", res.stderr)
        self.assertRegex(res.stderr, "cannot read .*2026-12-03-broken")

    def test_invalid_event_and_task_ids_rejected(self) -> None:
        self.assert_rejected(2, TASK, "closed", "x", message='unknown event "closed" (valid: opened,')
        for task_id in ("[[2026-12-03-demo]]", "'2026-12-03-demo'", "demo", "2026-12-03-Demo", "Laima"):
            with self.subTest(task_id=task_id):
                self.assert_rejected(2, task_id, "opened", "x", message="task id")

    def test_bad_text_rejected(self) -> None:
        cases = [
            ("at 17:3x", "placeholder time"),
            ("at 09:XX", "placeholder time"),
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

    def test_ratio_is_not_a_placeholder_time(self) -> None:
        res = self.run_log(TASK, "handed-off", "preview scaled 1:1x, spec at 10:0x1f")
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_parallel_calls_lose_no_line(self) -> None:
        cmd = [sys.executable, str(SCRIPT), "--vault", str(self.vault), TASK, "handed-off"]
        count = 16
        procs = [
            subprocess.Popen([*cmd, f"step {n}", "--timeline", f"line {n}."], env=_env(), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            for n in range(count)
        ]
        for proc in procs:
            _, err = proc.communicate()
            self.assertEqual(proc.returncode, 0, err)
        record, log = self.record.read_text(encoding="utf-8"), self.log.read_text(encoding="utf-8")
        for n in range(count):
            self.assertEqual(record.count(f"- 18:05 line {n}.\n"), 1)
        self.assertEqual(log.count("# 2026-12-03\n"), 1)
        self.assertEqual(log.count("] handed-off — step "), count)
        self.assertEqual([p.name for p in (self.vault / "Laima").iterdir()], ["log"], "no lock file may stay in the vault")

    def test_waits_for_the_vault_lock_before_writing(self) -> None:
        fd = os.open(self.vault / "Laima", os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            cmd = [sys.executable, str(SCRIPT), "--vault", str(self.vault), TASK, "answered", "x", "--timeline", "y"]
            proc = subprocess.Popen(cmd, env=_env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            with self.assertRaises(subprocess.TimeoutExpired):
                proc.wait(timeout=1)
            self.assertFalse(self.log.exists())
            self.assertEqual(self.record.read_text(encoding="utf-8"), RECORD)
        finally:
            os.close(fd)
        _, err = proc.communicate(timeout=30)
        self.assertEqual(proc.returncode, 0, err)
        self.assertTrue(self.log.exists())

    def test_long_detail_warns_but_writes(self) -> None:
        for event, length, warned in (("answered", 200, False), ("answered", 201, True), ("launched", 300, False), ("launched", 301, True)):
            with self.subTest(event=event, length=length):
                detail = f"{CARD}; again: ".ljust(length, "x") if event == "launched" else "x" * length
                res = self.run_log(TASK, event, detail)
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(f"warning: detail is {length} characters" in res.stderr, warned, res.stderr)
                self.assertIn(f"— {detail}\n", self.log.read_text(encoding="utf-8"))

    def test_unknown_task_id_warns_but_writes(self) -> None:
        typo = "2026-12-03-dmeo"
        res = self.run_log(typo, "opened", "demo")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn(f"warning: no record for {typo}", res.stderr)
        self.assertIn(f"[[{typo}]] opened — demo", self.log.read_text(encoding="utf-8"))
        folder = self.vault / "work" / "archive" / "2026-11" / "2026-11-20-old"
        folder.mkdir(parents=True)
        (folder / "2026-11-20-old.md").write_text(RECORD, encoding="utf-8")
        for known in ("laima", TASK, "2026-11-20-old"):
            with self.subTest(known=known):
                res = self.run_log(known, "handed-off", "demo")
                self.assertEqual((res.returncode, res.stderr), (0, ""))

    def test_linked_records_do_not_silence_the_unknown_id_warning(self) -> None:
        # Each shape of outside folder holds the record that the linked level would lead to.
        tid = "2026-11-20-old"
        with tempfile.TemporaryDirectory() as td:
            outside = Path(td)
            for shape in ("flat", "folder"):
                month = outside / shape / "archive" / "2026-11"
                for base in (outside / shape, month):
                    rec = base / f"{tid}.md" if shape == "flat" else base / tid / f"{tid}.md"
                    rec.parent.mkdir(parents=True, exist_ok=True)
                    rec.write_text(RECORD, encoding="utf-8")
            flat, folder = outside / "flat", outside / "folder"
            cases = [
                ("work", flat),
                ("work", folder),
                ("work/archive", flat / "archive"),
                ("work/archive", folder / "archive"),
                ("work/archive/2026-11", flat / "archive/2026-11"),
                ("work/archive/2026-11", folder / "archive/2026-11"),
                (f"work/{tid}.md", flat / f"{tid}.md"),
                (f"work/{tid}", folder / tid),
                (f"work/{tid}/{tid}.md", folder / tid / f"{tid}.md"),
                (f"work/archive/2026-11/{tid}", folder / tid),
            ]
            for rel, target in cases:
                with self.subTest(link=rel, target=target.relative_to(outside).as_posix()):
                    work, link = self.vault / "work", self.vault / rel
                    work.unlink() if work.is_symlink() else shutil.rmtree(work)
                    link.parent.mkdir(parents=True, exist_ok=True)
                    link.symlink_to(target)
                    self.assertTrue(link.exists())
                    res = self.run_log(tid, "answered", "demo")
                    self.assertEqual(res.returncode, 0, res.stderr)
                    self.assertIn(f"warning: no record for {tid}", res.stderr)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root reads unreadable folders")
    def test_unreadable_archive_still_writes(self) -> None:
        archive = self.vault / "work" / "archive"
        archive.mkdir()
        archive.chmod(0)
        try:
            res = self.run_log("2026-11-20-old", "answered", "demo")
        finally:
            archive.chmod(0o755)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("warning: no record", res.stderr)
        self.assertNotIn("Traceback", res.stderr)
        self.assertIn("answered — demo", self.log.read_text(encoding="utf-8"))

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
        res = self.run_log(TASK, "handed-off", "plan approval", "--timeline", "asked for plan approval")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout, f"- 18:05 [[{TASK}]] handed-off — plan approval\n")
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
        res = self.run_log(TASK, "handed-off", "x", "--timeline", "asked")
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
                    1, TASK, "failed", "x", "--timeline", "y", message=f"runs into an unclosed {block}"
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
                check = self.run_check_vault("--strict", "--include-archive")
                self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
                self.log.unlink()

    def test_round_trip_passes_check_vault_strict(self) -> None:
        calls = [
            (TASK, "handed-off", "worker claude:abc at t1 already absent; verified diff",
             "--evidence", "full listing and abc1234", "--timeline", "claude:abc absent from listing; checked abc1234"),
            (TASK, "launched", "reviewer on Neon high, not Opus: another family; brings back findings", "--session", "reviewer codex:9", "--timeline", "reviewer launched (codex:9)"),
            (TASK, "handed-off", "review clean; held t9 until merge", "--session", "reviewer codex:9", "--evidence", "report"),
            (TASK, "handed-off", "adopted check", "--session", "worker claude:4", "--evidence", "abc1234"),
            (TASK, "answered", "user approved merge; released t9", "--evidence", "PR #12"),
            ("laima", "wrap-up", "1 open, 0 closed; 0 repaired"),
        ]
        for i, call in enumerate(calls):
            res = self.run_log(*call, clock_now=f"2026-12-03 18:0{i}")
            self.assertEqual(res.returncode, 0, res.stderr)
        check = self.run_check_vault("--strict")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertIn("OK (0 errors, 0 warnings)", check.stdout)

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

        self.assertNotIn(f"[[{TASK}]] opened", self.log.read_text(encoding="utf-8"))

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
        clean = self.run_check_vault("--strict")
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
            "work passed; released t42",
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
            "work passed; released t42",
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
        check = self.run_check_vault("--strict")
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
