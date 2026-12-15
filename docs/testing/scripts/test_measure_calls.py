"""Tests for .agents/skills/hygiene/scripts/measure-calls (fixture log per reader)."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "hygiene" / "scripts" / "measure-calls"


def load_module():
    loader = importlib.machinery.SourceFileLoader("measure_calls", str(SCRIPT))
    spec = importlib.util.spec_from_loader("measure_calls", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def rows_by_metric(stdout: str) -> Dict[str, List[Dict[str, str]]]:
    rows: Dict[str, List[Dict[str, str]]] = {}
    for line in stdout.splitlines():
        parts = line.split("\t")
        while len(parts) < 4:
            parts.append("")
        metric, value, name, detail = parts[:4]
        rows.setdefault(metric, []).append({"value": value, "name": name, "detail": detail})
    return rows


class MeasureCallsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write_log(self, name: str, records: List) -> Path:
        path = self.root / name
        lines = [r if isinstance(r, str) else json.dumps(r) for r in records]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def run_measure(self, *args: str, direct: bool = False) -> subprocess.CompletedProcess:
        cmd = [str(SCRIPT)] if direct else [sys.executable, str(SCRIPT)]
        return subprocess.run([*cmd, *args], text=True, capture_output=True)

    # --- one fixture per reader -------------------------------------------------

    def test_codex_fixture_counts_and_bytes(self) -> None:
        log = self.write_log(
            "rollout.jsonl",
            [
                {"type": "session_meta", "payload": {"id": "s1"}},
                {
                    "type": "response_item",
                    "payload": {
                        "type": "custom_tool_call",
                        "name": "exec",
                        "call_id": "c1",
                        "input": "await eval(load(''))(`ls -la`)",
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "custom_tool_call_output",
                        "call_id": "c1",
                        "output": [{"type": "input_text", "text": "total 0\n"}],
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call",
                        "name": "exec_command",
                        "call_id": "c2",
                        "arguments": json.dumps({"cmd": "ls -la"}),
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "function_call_output",
                        "call_id": "c2",
                        "output": "total 0\n",
                    },
                },
            ],
        )
        proc = self.run_measure(str(log))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = rows_by_metric(proc.stdout)
        self.assertEqual(rows["harness"][0]["value"], "codex")
        self.assertEqual(rows["tool_calls"][0]["value"], "2")
        self.assertEqual(rows["bytes_returned"][0]["value"], "16")
        # exec extracted from the backtick literal matches the plain cmd? No:
        # names differ (exec vs exec_command), so no identical repeat group.
        self.assertEqual(rows["repeated_readonly"][0]["value"], "0")
        top_total = sum(int(r["value"]) for r in rows["top_commands"] if r["detail"] == "ls -la")
        self.assertEqual(top_total, 2)

    def test_claude_fixture_repeats_and_barrier(self) -> None:
        def assistant(blocks):
            return {"type": "assistant", "message": {"role": "assistant", "content": blocks}}

        def user(blocks):
            return {"type": "user", "message": {"role": "user", "content": blocks}}

        log = self.write_log(
            "claude.jsonl",
            [
                assistant([{"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "git status"}}]),
                user([{"type": "tool_result", "tool_use_id": "t1", "content": "clean"}]),
                assistant([{"type": "tool_use", "id": "t2", "name": "Bash", "input": {"command": "git status"}}]),
                user([{"type": "tool_result", "tool_use_id": "t2", "content": "clean"}]),
                assistant([{"type": "tool_use", "id": "t3", "name": "Write", "input": {"file_path": "x", "content": "y"}}]),
                assistant([{"type": "tool_use", "id": "t4", "name": "Bash", "input": {"command": "git status"}}]),
            ],
        )
        proc = self.run_measure(str(log))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = rows_by_metric(proc.stdout)
        self.assertEqual(rows["harness"][0]["value"], "claude-code")
        self.assertEqual(rows["tool_calls"][0]["value"], "4")
        self.assertEqual(rows["bytes_returned"][0]["value"], "10")
        by_tool = {r["name"]: r["value"] for r in rows["calls_by_tool"]}
        self.assertEqual(by_tool, {"Bash": "3", "Write": "1"})
        # t2 repeats t1 with no barrier; t4 is after the Write barrier.
        self.assertEqual(rows["repeated_readonly"][0]["value"], "1")
        groups = rows["repeated_readonly_group"]
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["detail"], "git status")
        bytes_by_tool = {r["name"]: r["value"] for r in rows["bytes_by_tool"]}
        self.assertEqual(bytes_by_tool["Bash"], "10")
        self.assertEqual(bytes_by_tool["Write"], "unknown")

    def test_omp_fixture(self) -> None:
        log = self.write_log(
            "omp.jsonl",
            [
                {"type": "session", "id": "s1"},
                {
                    "type": "message",
                    "message": {
                        "role": "assistant",
                        "content": [
                            {"type": "toolCall", "id": "k1", "name": "bash", "arguments": {"command": "ls"}},
                            {"type": "toolCall", "id": "k2", "name": "read", "arguments": {"path": "a.md"}},
                        ],
                    },
                },
                {
                    "type": "message",
                    "message": {
                        "role": "toolResult",
                        "toolCallId": "k1",
                        "toolName": "bash",
                        "content": [{"type": "text", "text": "a.md\n"}],
                        "isError": False,
                    },
                },
                {
                    "type": "message",
                    "message": {
                        "role": "assistant",
                        "content": [
                            {"type": "toolCall", "id": "k3", "name": "read", "arguments": {"path": "a.md"}},
                        ],
                    },
                },
            ],
        )
        proc = self.run_measure(str(log))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = rows_by_metric(proc.stdout)
        self.assertEqual(rows["harness"][0]["value"], "omp")
        self.assertEqual(rows["tool_calls"][0]["value"], "3")
        self.assertEqual(rows["bytes_returned"][0]["value"], "5")
        self.assertEqual(rows["repeated_readonly"][0]["value"], "1")

    # --- unknown / edge behaviour ----------------------------------------------

    def test_unknown_shape_reports_unknown_never_estimated(self) -> None:
        log = self.write_log("mystery.jsonl", [{"type": "wat", "payload": {"x": 1}}])
        proc = self.run_measure(str(log))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = rows_by_metric(proc.stdout)
        self.assertEqual(rows["harness"][0]["value"], "unknown")
        self.assertEqual(rows["tool_calls"][0]["value"], "unknown")
        self.assertEqual(rows["bytes_returned"][0]["value"], "unknown")

    def test_empty_and_malformed_lines(self) -> None:
        log = self.write_log("empty.jsonl", ["", "not json {"])
        proc = self.run_measure(str(log))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("harness\tunknown", proc.stdout)
        self.assertIn("skipped=1", proc.stdout)

    def test_no_paired_results_bytes_unknown(self) -> None:
        log = self.write_log(
            "claude.jsonl",
            [
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "tool_use", "id": "t1", "name": "Read", "input": {"path": "a"}}],
                    },
                }
            ],
        )
        proc = self.run_measure(str(log))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = rows_by_metric(proc.stdout)
        self.assertEqual(rows["bytes_returned"][0]["value"], "unknown")
        self.assertEqual(rows["bytes_by_tool"][0]["value"], "unknown")

    def test_missing_file_exits_2_and_help(self) -> None:
        proc = self.run_measure(str(self.root / "nope.jsonl"))
        self.assertEqual(proc.returncode, 2)
        help_proc = self.run_measure("--help")
        self.assertEqual(help_proc.returncode, 0)
        self.assertIn("measure-calls", help_proc.stdout)

    def test_direct_execution(self) -> None:
        if not os.access(SCRIPT, os.X_OK):
            self.skipTest("script not executable")
        log = self.write_log("empty.jsonl", [])
        proc = self.run_measure(str(log), direct=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("harness\tunknown", proc.stdout)

    def test_shell_readonly_classification(self) -> None:
        mod = load_module()
        self.assertTrue(mod.shell_readonly("ls -la && git status | head -5"))
        self.assertTrue(mod.shell_readonly("git branch"))
        self.assertTrue(mod.shell_readonly("cd /tmp && ls"))
        self.assertTrue(mod.shell_readonly("L=/tmp; ls $L"))
        self.assertFalse(mod.shell_readonly("cd /tmp && rm -rf build"))
        self.assertTrue(mod.shell_readonly("find . -name '*.md'"))
        self.assertFalse(mod.shell_readonly("git branch -D feature"))
        self.assertFalse(mod.shell_readonly("ls > out.txt"))
        self.assertFalse(mod.shell_readonly("sed -i 's/a/b/' f"))
        self.assertFalse(mod.shell_readonly("find . -exec rm {} +"))
        self.assertFalse(mod.shell_readonly("cat $(pwd)/f"))
        self.assertFalse(mod.shell_readonly("rm -rf build"))
        self.assertFalse(mod.shell_readonly("sudo ls"))
        self.assertFalse(mod.shell_readonly(""))
        self.assertFalse(mod.shell_readonly(None))
        wrapped = 'await eval(load(""))(`ls ${load("dirs")}`)'
        self.assertEqual(mod.extract_shell_from_text(wrapped), 'ls ${load("dirs")}')
        self.assertFalse(mod.shell_readonly(mod.extract_shell_from_text(wrapped)))
        self.assertIsNone(mod.extract_shell_from_text("await tools.exec_command({cmd: dynamic})"))


if __name__ == "__main__":
    unittest.main()
