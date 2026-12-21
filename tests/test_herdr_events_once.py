"""Exercise the executable with a fake hc client and no live sessions."""

import json
import os
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "adapters/multiplexers/herdr/scripts/events-once"
BASELINES = {"t12": 4, "t13": 0}


def event(address, kind, **data):
    return {"method": "event", "params": {"terminal": address, "type": kind, "data": data}}


def record(address, turn, status="idle", state="live"):
    return {"address": address, "turn": turn, "status": None if status is None else {"state": status},
            "state": state, "argv": ["PRIVATE"], "screen": "PRIVATE"}


class HerdrEventsOnceTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.pid_file = self.root / "pid"
        stub = self.root / "hc"
        stub.write_text("""#!/usr/bin/env python3
import json, os, sys, time
from pathlib import Path
assert sys.argv[1:] == ["events", "--json", "--label", "laima.task=fixture"]
pid_file = Path(os.environ["HERDR_FIXTURE_PID"])
pending_pid = pid_file.with_suffix(".tmp")
pending_pid.write_text(str(os.getpid()))
pending_pid.replace(pid_file)
for message in json.loads(os.environ["HERDR_FIXTURE_EVENTS"]):
    print(json.dumps(message), flush=True)
if os.environ["HERDR_FIXTURE_EOF"] != "1":
    time.sleep(20)
""")
        stub.chmod(0o755)
        self.addCleanup(self.kill_stub_if_running)
        self.startup = {"terminals": [record("t12", 4, "done"), record("t13", 0, None)]}

    def kill_stub_if_running(self):
        if self.pid_file.exists():
            try:
                os.kill(int(self.pid_file.read_text()), signal.SIGKILL)
            except ProcessLookupError:
                pass

    def launch_args(self, events, baselines=BASELINES, seconds="10", eof=False):
        self.pid_file.unlink(missing_ok=True)
        env = dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ["PATH"],
                   HERDR_FIXTURE_PID=str(self.pid_file), HERDR_FIXTURE_EVENTS=json.dumps(events),
                   HERDR_FIXTURE_EOF=str(int(eof)))
        return [str(SCRIPT), "fixture", seconds, json.dumps(baselines)], env

    def check_once(self, events, expected, **options):
        command, env = self.launch_args(events, **options)
        result = subprocess.run(command, env=env, text=True, capture_output=True, timeout=5, check=True)
        self.assertEqual(json.loads(result.stdout), expected)
        self.assertNotIn("PRIVATE", result.stdout + result.stderr)
        self.assert_reaped()

    def assert_reaped(self):
        with self.assertRaises(ProcessLookupError):
            os.kill(int(self.pid_file.read_text()), 0)
        self.pid_file.unlink()

    def test_mixed_targets_complete_on_root_turn_and_rearm_for_remaining_work(self):
        self.check_once([
            self.startup,
            {"method": "heartbeat"},
            event("t99", "turn", state="blocked", turn=7),
            event("t12", "turn", state="done", turn=4),
            event("t13", "status", status={"state": "idle"}),
            event("t12", "title", title="PRIVATE"),
            event("t13", "turn", state="done", turn=1),
            event("t12", "turn", state="done", turn=5),
        ], {"type": "turn", "address": "t13", "status": "done", "turn": 1})
        self.check_once([
            {"terminals": [record("t12", 4, "working"), record("t13", 1, "done")]},
            event("t13", "labels", labels={"PRIVATE": "PRIVATE"}),
            event("t12", "turn", state="done", turn=5),
        ], {"type": "turn", "address": "t12", "status": "done", "turn": 5}, baselines={"t12": 4})

    def test_snapshot_reconciles_stop_in_subscribe_gap_missing_block_and_exit(self):
        cases = [
            (record("t12", 5), {"type": "snapshot", "address": "t12", "state": "live", "status": "idle"}),
            (record("t12", 5, "working"),
             {"type": "snapshot", "address": "t12", "state": "live", "status": "working"}),
            (None, {"type": "missing", "address": "t12"}),
            (record("t12", 4, "blocked"),
             {"type": "snapshot", "address": "t12", "state": "live", "status": "blocked"}),
            (record("t12", 4, None, "finished"),
             {"type": "snapshot", "address": "t12", "state": "finished", "status": None}),
        ]
        for updated, expected in cases:
            with self.subTest(expected=expected):
                records = [record("t13", 0, None)]
                if updated is not None:
                    records.append(updated)
                self.check_once([{"terminals": records}], expected)

    def test_block_error_exit_loss_removal_restart_labels_and_stream_gap(self):
        cases = [
            ({"method": "missed", "params": self.startup}, {"type": "missed"}),
            (event("t12", "finished", exit_code=7), {"type": "finished", "address": "t12", "exit_code": 7}),
        ]
        for kind in ("lost", "removed", "restarted", "labels"):
            cases.append((event("t13", kind), {"type": kind, "address": "t13", "exit_code": None}))
        for status in ("blocked", "error"):
            cases.append((event("t13", "status", status={"state": status, "msg": "PRIVATE"}),
                          {"type": "status", "address": "t13", "status": status}))
        for message, expected in cases:
            with self.subTest(expected=expected):
                self.check_once([self.startup, message], expected)

    def test_unreadable_event_requests_reconciliation(self):
        self.check_once([self.startup, event("t12", "turn", state="done")], {"type": "unreadable"})

    def test_deadline_and_disconnect_end_without_retrying(self):
        self.check_once([self.startup], {"type": "deadline"}, seconds="0.5")
        self.check_once([self.startup], {"type": "disconnected"}, eof=True)

    def test_cancel_reaps_subscription(self):
        command, env = self.launch_args([self.startup])
        proc = subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            deadline = time.monotonic() + 5
            while not self.pid_file.exists():
                self.assertLess(time.monotonic(), deadline, "the subscription did not start")
                time.sleep(0.01)
            proc.terminate()
            proc.communicate(timeout=5)
            self.assertEqual(proc.returncode, 143)
            self.assert_reaped()
        finally:
            proc.kill()
            proc.communicate()

    def test_invalid_args_leave_subscription_closed(self):
        for seconds, baselines in (("inf", BASELINES), ("0", BASELINES), ("1", {}), ("1", {"t12": True})):
            with self.subTest(seconds=seconds, baselines=baselines):
                command, env = self.launch_args([], baselines=baselines, seconds=seconds)
                result = subprocess.run(command, env=env, capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(self.pid_file.exists())


if __name__ == "__main__":
    unittest.main()
