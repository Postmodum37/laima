"""Subprocess tests for adapters/multiplexers/orca/laima/tell-laima, on a copy of the core with its own vault."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
ORCA = Path("adapters") / "multiplexers" / "orca"
BOT_CHAT = "orca_session_id:bot-chat"

FAKE_ORCA = """#!/usr/bin/env python3
import json, os, sys
with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
reply = json.loads(os.environ["FAKE_PS" if sys.argv[1] == "worktree" else "FAKE_SEND"])
print(json.dumps(reply))
sys.exit(0 if reply["ok"] else 1)
"""


class TellLaimaTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "core"
        for part in ("laima", "scripts"):
            shutil.copytree(REPO_ROOT / ORCA / part, self.root / ORCA / part, ignore=shutil.ignore_patterns("__pycache__"))
        (self.root / "local").mkdir()
        self.inbox = self.root / "local" / "inbox"
        self.home = self.root.parent / "bots" / "morning"
        self.home.mkdir(parents=True)
        (self.home / "bot.json").write_text('{"name": "Morning"}', encoding="utf-8")
        self.orca = self.root.parent / "orca"
        self.orca.write_text(FAKE_ORCA.replace("/usr/bin/env python3", sys.executable, 1), encoding="utf-8")
        self.orca.chmod(0o755)
        self.log = self.root.parent / "log"
        self.message = self.root.parent / "message.md"
        self.message.write_text("The nightly build is red.\n", encoding="utf-8")

    def tell(self, agents: Optional[List[Dict[str, Any]]], *args: str, send_ok: bool = True) -> subprocess.CompletedProcess:
        worktrees = [{"path": str(self.home), "agents": [{"address": BOT_CHAT, "conversationName": "Morning run 1"}]},
                     {"path": str(self.root), "agents": agents or []}]
        ps = {"ok": True, "result": {"worktrees": worktrees}}
        if agents is None:
            ps = {"ok": False, "error": {"code": "runtime_unavailable", "message": "not running"}}
        send = {"ok": True, "result": {"messageId": "m1"}}
        if not send_ok:
            send = {"ok": False, "error": {"code": "session_caller_not_live", "message": "its chat was closed"}}
        env = {**os.environ, "ORCA_CLI_COMMAND": str(self.orca), "ORCA_AGENT_SESSION_ID": "bot-chat",
               "FAKE_LOG": str(self.log), "FAKE_PS": json.dumps(ps), "FAKE_SEND": json.dumps(send)}
        return subprocess.run([sys.executable, "-B", str(self.root / ORCA / "laima" / "tell-laima"), *args],
                              text=True, capture_output=True, env=env, cwd=self.root.parent)

    def sent(self) -> List[List[str]]:
        calls = [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]
        return [c for c in calls if c[:2] == ["orchestration", "send"]]

    def left(self) -> List[Path]:
        return sorted(self.inbox.glob("*")) if self.inbox.exists() else []

    def test_mails_the_session_that_holds_the_mark_now(self) -> None:
        agents = [{"address": "orca_session_id:old", "conversationName": "old chat", "state": "done"},
                  {"address": "orca_session_id:new", "conversationName": "Laima primary", "state": "working"}]
        proc = self.tell(agents, "work", "Nightly build", str(self.message))
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("DELIVERED", proc.stdout)
        (call,) = self.sent()
        self.assertEqual("orca_session_id:new", call[call.index("--to") + 1])
        self.assertEqual("handoff", call[call.index("--type") + 1])
        self.assertEqual("[bot:Morning] Nightly build", call[call.index("--subject") + 1])
        body = call[call.index("--body") + 1]
        self.assertTrue(body.startswith("From the bot Morning"), body)
        self.assertIn("The nightly build is red.", body)
        self.assertEqual([], self.left())

    def test_keeps_the_message_when_nobody_can_take_it(self) -> None:
        primary = {"address": "orca_session_id:p", "conversationName": "laima primary", "state": "done"}
        ended = {"address": "term_1", "conversationName": "laima primary", "state": "done", "hasLivePty": False}
        cases = {
            "nobody": ([], True, 0),
            "ended terminal": ([ended], True, 0),
            "terminal at a dialog": ([{**ended, "state": "waiting", "hasLivePty": True}], True, 0),
            "two marks": ([primary, {**primary, "address": "orca_session_id:q"}], True, 0),
            "Orca down": (None, True, 0),
            "chat closed meanwhile": ([primary], False, 1),
        }
        for n, (name, (agents, send_ok, mails)) in enumerate(cases.items(), 1):
            with self.subTest(name):
                self.log.write_text("", encoding="utf-8")
                proc = self.tell(agents, "question", "Which\nbranch?", str(self.message), send_ok=send_ok)
                self.assertEqual(0, proc.returncode, proc.stderr)
                self.assertIn("WAITING", proc.stdout)
                self.assertEqual(mails, len(self.sent()))
                files = self.left()
                self.assertEqual(n, len(files))
                text = next(f for f in files if str(f) in proc.stdout).read_text(encoding="utf-8")
                self.assertIn("The nightly build is red.", text)
                self.assertIn("# Which branch?\n", text)
                if agents is not None:
                    self.assertIn("\nfrom: bot:Morning\n", text)

    def test_says_so_when_the_message_went_nowhere(self) -> None:
        shutil.rmtree(self.root / "local")
        proc = self.tell([], "note", "x", str(self.message))
        self.assertEqual(1, proc.returncode)
        self.assertIn("NOT SENT", proc.stderr)


if __name__ == "__main__":
    unittest.main()
