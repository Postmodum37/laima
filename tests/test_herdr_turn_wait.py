"""Exercise turn-wait with a fake hc client, a fake clock and no live sessions."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "adapters/multiplexers/herdr/scripts/turn-wait"

# `get` returns the scripted records in order and then repeats the last one; every call is logged.
STUB = """#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
root = Path(os.environ["HERDR_FIXTURE"])
with (root / "calls").open("a") as log:
    log.write(json.dumps(sys.argv[1:]) + "\\n")
script = json.loads((root / "script.json").read_text())
if sys.argv[1] == "get":
    assert sys.argv[2:] == ["t12", "--json"]
    record = script["gets"].pop(0) if len(script["gets"]) > 1 else script["gets"][0]
    (root / "script.json").write_text(json.dumps(script))
    if record is None:
        sys.exit(3)
    print(json.dumps(record))
elif sys.argv[1] == "send":
    print(json.dumps(script["send"]))
    sys.exit(script["send_rc"])
else:
    assert sys.argv[1] == "wait"
"""

# Sourced by the script's bash: each sleep moves its clock instead of the test's.
FAKE_CLOCK = "sleep() { SECONDS=$((SECONDS + 5)); }\n"


def at(status, turn, state="live"):
    return {"address": "t12", "state": state, "turn": turn, "status": None if status is None else {"state": status}}


@unittest.skipUnless(shutil.which("jq"), "turn-wait needs jq")
class HerdrTurnWaitTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        (self.bin / "hc").write_text(STUB)
        (self.bin / "hc").chmod(0o755)
        (self.root / "clock").write_text(FAKE_CLOCK)

    def run_wait(self, *args, gets=(at("idle", 4),), send=None, send_rc=0, **env):
        (self.root / "calls").write_text("")
        (self.root / "script.json").write_text(json.dumps({"gets": list(gets), "send": send, "send_rc": send_rc}))
        base = {"PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", "HERDR_FIXTURE": str(self.root),
                "BASH_ENV": str(self.root / "clock")}
        return subprocess.run([str(SCRIPT), *args], env={**os.environ, **base, **env}, text=True,
                              capture_output=True, timeout=30)

    def calls(self, name):
        return [call for call in map(json.loads, (self.root / "calls").read_text().splitlines()) if call[0] == name]

    def check(self, result, code, reason="", final=None):
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertIn(reason, result.stderr)
        self.assertEqual(bool(result.stderr), code != 0, "every exit but 0 says why, and only those")
        if final is not None:
            self.assertEqual(json.loads(result.stdout), final)

    def test_sent_text_waits_for_the_turn_it_starts(self):
        done = at("done", 5)
        # Still idle at turn 4 just after the send: the wait has to outlast that reading.
        result = self.run_wait("t12", "go on", gets=[at("idle", 4), at("idle", 4), at("working", 4), done], send={"turn": 4})
        self.check(result, 0, final=done)
        self.assertEqual(self.calls("send"), [["send", "--json", "t12", "go on"]])
        self.assertEqual(len(self.calls("wait")), 1)

    def test_without_text_waits_for_the_running_turn_or_reports_rest(self):
        done = at("idle", 8)
        self.check(self.run_wait("t12", gets=[at("idle", 7), at("working", 7), done]), 0, final=done)
        self.check(self.run_wait("t12", gets=[done]), 0, final=done)
        self.assertEqual(self.calls("send") + self.calls("wait"), [])

    def test_blocked_exits_9(self):
        blocked = at("blocked", 5)
        self.check(self.run_wait("t12", gets=[at("working", 4), blocked]), 9, "blocked on a dialog", blocked)
        self.check(self.run_wait("t12", "go", gets=[at("idle", 4), blocked], send={"turn": 4}), 9, "blocked on a dialog", blocked)

    def test_error_exit_and_missing_status_exit_1(self):
        for record, reason in (
            (at("error", 4), "is in error"),
            (at("idle", 4, state="finished"), "has exited"),
            (at(None, 4), "reports no status"),
            (None, "cannot read"),
        ):
            with self.subTest(reason=reason):
                self.check(self.run_wait("t12", gets=[record]), 1, reason)

    def test_text_is_not_sent_to_a_terminal_that_cannot_take_it(self):
        for status in ("working", "error", None):
            with self.subTest(status=status):
                self.check(self.run_wait("t12", "go", gets=[at(status, 4)], send={"turn": 4}), 1, "nothing was sent")
                self.assertEqual(self.calls("send"), [])

    def test_a_turn_that_never_starts_or_never_counts_exits_1(self):
        self.check(self.run_wait("t12", "go", send={"turn": 4}), 1, "started no turn in 30 s")
        self.check(self.run_wait("t12", gets=[at("working", 4), at("idle", 4)]), 1, "its turn count has not moved")

    def test_deadline_exits_124(self):
        self.check(self.run_wait("t12", gets=[at("working", 4)], TURN_WAIT_MAX="12"), 124, "still working after 12 s")

    def test_refused_send_keeps_hc_exit_code(self):
        result = self.run_wait("t12", "go", send={"error": "agent_prompt_blocked"}, send_rc=7)
        self.check(result, 7, "agent_prompt_blocked")

    def test_usage_and_missing_tools_exit_2(self):
        self.check(self.run_wait(), 2, "usage")
        self.check(self.run_wait("t12", "a", "b"), 2, "usage")
        self.check(self.run_wait("t12", TURN_WAIT_MAX="soon"), 2, "TURN_WAIT_MAX")
        self.assertEqual(self.calls("get"), [])
        bare = self.root / "bare"
        bare.mkdir()
        (bare / "bash").symlink_to(shutil.which("bash"))
        self.check(self.run_wait("t12", PATH=str(bare)), 2, "hc is not on PATH")


if __name__ == "__main__":
    unittest.main()
