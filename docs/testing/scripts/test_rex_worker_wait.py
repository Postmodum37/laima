"""Subprocess tests for adapters/multiplexers/rex/scripts/worker-wait."""

from __future__ import annotations

import os
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from typing import List

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / "adapters" / "multiplexers" / "rex" / "scripts" / "worker-wait"
LEAD = "block:01a00000-0000-7000-8000-000000000001"
INTERVAL = "0.1"


def start(args: List[str], interval: str = INTERVAL) -> subprocess.Popen:
    env = os.environ.copy()
    env["WORKER_WAIT_INTERVAL"] = interval
    return subprocess.Popen(
        [str(SCRIPT), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
        start_new_session=True,
    )


def group_alive(pgid: int) -> bool:
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return False
    return True


def children(pid: int) -> List[str]:
    out = subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True)
    return out.stdout.split()


class WorkerWaitTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.r1 = self.dir / "message-builder-r1.md"
        self.r2 = self.dir / "message-reviewer-codex-r1.md"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def identity(self) -> List[str]:
        return [LEAD, "intake", "open-tasks"]

    def test_receipt_published_by_rename_ends_the_wait(self) -> None:
        proc = start([*self.identity(), f"receipt={self.r1}", f"receipt={self.r2}"])
        tmp = Path(str(self.r1) + ".tmp")
        tmp.write_text("[report t builder] question\n")
        time.sleep(0.5)
        self.assertIsNone(proc.poll(), "a populated .tmp sibling must not end the wait")
        tmp.rename(self.r1)
        out, err = proc.communicate(timeout=5)
        self.assertEqual(proc.returncode, 0, err)
        self.assertEqual(
            out.splitlines(),
            [f"worker-wait: {LEAD} intake open-tasks", f"receipt {self.r1}"],
        )
        self.assertFalse(group_alive(proc.pid), "no child may outlive the wait")

    def test_receipts_present_at_entry_are_all_reported_at_once(self) -> None:
        self.r1.write_text("a\n")
        self.r2.write_text("b\n")
        proc = start([*self.identity(), f"receipt={self.r1}", f"receipt={self.r2}"])
        out, err = proc.communicate(timeout=5)
        self.assertEqual(proc.returncode, 0, err)
        self.assertEqual(out.splitlines()[1:], [f"receipt {self.r1}", f"receipt {self.r2}"])

    def test_empty_final_file_still_ends_the_wait(self) -> None:
        self.r1.write_text("")
        proc = start([*self.identity(), f"receipt={self.r1}"])
        out, err = proc.communicate(timeout=5)
        self.assertEqual(proc.returncode, 0, err)
        self.assertIn(f"receipt {self.r1}", out)

    def test_term_stops_the_wait_and_its_sleep(self) -> None:
        # A long interval, so that only the trap can end the sleep within the test.
        proc = start([*self.identity(), f"receipt={self.r1}"], interval="60")
        try:
            deadline = time.monotonic() + 5
            while not children(proc.pid):
                self.assertLess(time.monotonic(), deadline, "the wait never started its sleep")
                time.sleep(0.05)
            proc.send_signal(signal.SIGTERM)
            self.assertEqual(proc.wait(timeout=2), 143)
            deadline = time.monotonic() + 2
            while group_alive(proc.pid) and time.monotonic() < deadline:
                time.sleep(0.05)
            self.assertFalse(group_alive(proc.pid), "the sleep must stop with the wait")
        finally:
            if group_alive(proc.pid):
                os.killpg(proc.pid, signal.SIGKILL)
            proc.wait(timeout=5)
            for pipe in (proc.stdout, proc.stderr):
                if pipe:
                    pipe.close()

    def test_usage_errors(self) -> None:
        cases = [
            [],
            [LEAD, "intake", "open-tasks"],
            ["01a-no-prefix", "intake", "open-tasks", f"receipt={self.r1}"],
            [LEAD, "two words", "open-tasks", f"receipt={self.r1}"],
            [LEAD, "intake", "open-tasks", str(self.r1)],
            [LEAD, "intake", "open-tasks", "receipt="],
        ]
        for args in cases:
            with self.subTest(args=args):
                proc = start(args)
                _, err = proc.communicate(timeout=5)
                self.assertEqual(proc.returncode, 2)
                self.assertIn("worker-wait:", err)

    def test_an_interval_that_would_spin_is_refused(self) -> None:
        for interval in ["0", ".", "0.0", "x"]:
            with self.subTest(interval=interval):
                proc = start([*self.identity(), f"receipt={self.r1}"], interval)
                _, err = proc.communicate(timeout=5)
                self.assertEqual(proc.returncode, 2)
                self.assertIn("WORKER_WAIT_INTERVAL", err)


if __name__ == "__main__":
    unittest.main()
