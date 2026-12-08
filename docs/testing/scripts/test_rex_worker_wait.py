"""Subprocess tests for adapters/multiplexers/rex/scripts/worker-wait."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from typing import List, Optional

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / "adapters" / "multiplexers" / "rex" / "scripts" / "worker-wait"
LEAD = "block:01a00000-0000-7000-8000-000000000001"
INTERVAL = "0.1"
SESSION = "session:01a00000-0000-7000-8000-000000000001"
WORKER = "block:01a00000-0000-7000-8000-000000000002"
SIBLING = "block:01a00000-0000-7000-8000-000000000003"
STOP = "2026-12-08T10:00:00+02:00"
NEXT_STOP = "2026-12-08T10:01:00+02:00"

REX_STUB = """#!/usr/bin/env python3
import os
import sys
from pathlib import Path

root = Path(os.environ["REX_WAIT_FIXTURE"])
args = sys.argv[1:]
session = args[args.index("-s") + 1]
if args[2:4] == ["block", "ls"]:
    with (root / "list-calls").open("a") as log:
        print(session, file=log)
    path = root / (session + ".json")
else:
    block = args[args.index("-b") + 1]
    path = root / (block + "-" + args[-1] + ".json")
try:
    print(path.read_text())
except FileNotFoundError:
    sys.exit(1)
"""


def start(
    args: List[str], interval: str = INTERVAL, fixture: Optional[Path] = None
) -> subprocess.Popen:
    env = os.environ.copy()
    env["WORKER_WAIT_INTERVAL"] = interval
    if fixture is not None:
        env["PATH"] = str(fixture) + os.pathsep + env["PATH"]
        env["REX_WAIT_FIXTURE"] = str(fixture)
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

    def rex_fixture(self) -> None:
        stub = self.dir / "rex"
        stub.write_text(REX_STUB)
        stub.chmod(0o755)

    def publish_json(self, name: str, data: dict) -> None:
        final = self.dir / (name + ".json")
        temp = final.with_suffix(".tmp")
        temp.write_text(json.dumps(data))
        temp.rename(final)

    def track(self, *blocks: str) -> None:
        self.publish_json(SESSION, {"blocks": [{"block_id": block} for block in blocks]})

    def arm(self, *args: str) -> subprocess.Popen:
        return start([*self.identity(), *args], fixture=self.dir)

    def assert_wake(self, proc: subprocess.Popen, *reasons: str) -> None:
        out, err = proc.communicate(timeout=5)
        self.assertEqual(proc.returncode, 0, err)
        self.assertEqual(
            out.splitlines(), [f"worker-wait: {LEAD} intake open-tasks", *reasons]
        )
        self.assertFalse(group_alive(proc.pid))

    def stop_after_test(self, proc: subprocess.Popen) -> None:
        if proc.poll() is None:
            proc.terminate()
        proc.communicate(timeout=5)

    def listing_count(self) -> int:
        log = self.dir / "list-calls"
        return len(log.read_text().splitlines()) if log.exists() else 0

    def wait_for_listings(self, proc: subprocess.Popen, count: int) -> None:
        deadline = time.monotonic() + 5
        while self.listing_count() < count:
            self.assertIsNone(proc.poll(), "a wait ended before polling the fixture")
            self.assertLess(time.monotonic(), deadline, "the expected scans never ran")
            time.sleep(0.05)
        self.assertIsNone(proc.poll(), "the wait woke on a nonqualifying signal")

    def test_persistent_hold_and_child_activity_stay_quiet_until_new_root_stop(self) -> None:
        self.rex_fixture()
        self.track(WORKER, SIBLING)
        self.publish_json(
            WORKER + "-program_status",
            {"records": [{"state": "blocked", "updated_at": STOP}]},
        )
        self.publish_json(
            SIBLING + "-program_status",
            {"records": [
                {"state": "working", "updated_at": STOP},
                {"id": "child", "state": "blocked", "updated_at": NEXT_STOP},
            ]},
        )
        for block in (WORKER, SIBLING):
            self.publish_json(block + "-process", {"last_exit": None})
        proc = self.arm(f"worker={SESSION}", WORKER, f"blocked={STOP}",
                        f"worker={SESSION}", SIBLING, "-")
        self.addCleanup(self.stop_after_test, proc)
        self.wait_for_listings(proc, 2)
        self.publish_json(
            WORKER + "-program_status",
            {"records": [{"id": "", "state": "blocked", "updated_at": NEXT_STOP}]},
        )
        self.assert_wake(proc, f"blocked {SESSION} {WORKER} {NEXT_STOP}")

    def test_retained_exit_and_its_later_close_stay_quiet(self) -> None:
        self.rex_fixture()
        self.track(WORKER, SIBLING)
        self.publish_json(WORKER + "-process", {"last_exit": {"exit_code": 0}})
        self.publish_json(
            WORKER + "-program_status",
            {"records": [{"state": "blocked", "updated_at": STOP}]},
        )
        proc = self.arm(f"worker={SESSION}", WORKER, "-")
        self.addCleanup(self.stop_after_test, proc)
        self.assert_wake(proc, f"exited {SESSION} {WORKER}")

        first_listing = self.listing_count()
        proc = self.arm(f"worker={SESSION}", WORKER, "exited",
                        f"worker={SESSION}", SIBLING, "-")
        self.addCleanup(self.stop_after_test, proc)
        self.wait_for_listings(proc, first_listing + 2)
        self.track(SIBLING)
        self.wait_for_listings(proc, self.listing_count() + 2)
        self.track()
        self.assert_wake(proc, f"absent {SESSION} {SIBLING}")

    def test_lookup_gap_preserves_receipts_and_recovers_worker_detection(self) -> None:
        self.rex_fixture()
        proc = self.arm(f"worker={SESSION}", WORKER, "-", f"receipt={self.r1}")
        self.addCleanup(self.stop_after_test, proc)
        self.wait_for_listings(proc, 2)
        (self.dir / (SESSION + ".json")).touch()
        self.wait_for_listings(proc, self.listing_count() + 2)
        self.r1.write_text("receipt during gap\n")
        self.assert_wake(proc, f"receipt {self.r1}")

        first_listing = self.listing_count()
        proc = self.arm(f"worker={SESSION}", WORKER, "-")
        self.addCleanup(self.stop_after_test, proc)
        self.wait_for_listings(proc, first_listing + 2)
        self.track()
        self.assert_wake(proc, f"absent {SESSION} {WORKER}")


if __name__ == "__main__":
    unittest.main()
