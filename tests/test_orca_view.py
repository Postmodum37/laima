"""Subprocess and unit tests for adapters/multiplexers/orca/scripts/orca-view."""

from __future__ import annotations

import importlib.machinery
import importlib.util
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
SCRIPT = REPO_ROOT / "adapters" / "multiplexers" / "orca" / "scripts" / "orca-view"

FAKE_ORCA = """#!/usr/bin/env python3
import json, os, sys
from pathlib import Path

log_path = Path(os.environ["FAKE_ORCA_LOG"])
with log_path.open("a", encoding="utf-8") as f:
    f.write(json.dumps(sys.argv) + "\\n")

fixtures = json.loads(Path(os.environ["FAKE_ORCA_FIXTURES"]).read_text(encoding="utf-8"))
args = sys.argv[1:]

# Match exact key first, then subcommand prefix.
key = " ".join(args)
if key in fixtures:
    resp = fixtures[key]
else:
    prefix = " ".join(a for a in args if not a.startswith("-"))
    if prefix in fixtures:
        resp = fixtures[prefix]
    else:
        print(json.dumps({"ok": False, "error": {"code": "no_fixture", "message": key}}))
        sys.exit(1)

if isinstance(resp, dict) and "__rc__" in resp:
    sys.stdout.write(json.dumps(resp["body"]))
    sys.exit(resp["__rc__"])

print(json.dumps(resp))
"""


def load_module():
    loader = importlib.machinery.SourceFileLoader("orca_view_mod", str(SCRIPT))
    spec = importlib.util.spec_from_loader("orca_view_mod", loader)
    mod = importlib.util.module_from_spec(spec)
    kept, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = kept
    return mod


def make_large_worktree_ps(worktree_count: int = 18) -> Dict[str, Any]:
    worktrees = []
    for i in range(worktree_count):
        agents = []
        if i == 0:
            agents.append(
                {
                    "address": "orca_session_id:sess-lead-1",
                    "state": "working",
                    "conversationName": "Fix adapter [laima task=2026-12-19-orca-fix]",
                    "extraVerboseMetadata": "x" * 600,
                }
            )
            agents.append(
                {
                    "address": "term_worker_2",
                    "state": "waiting",
                    "agentWait": {"kind": "permission", "message": "Approve command?"},
                    "conversationName": "Helper [laima task=2026-12-19-other]",
                    "programStatus": {"state": "blocked"},
                }
            )
        agents.append(
            {
                "address": f"term_user_{i}",
                "state": "idle",
                "conversationName": f"User personal session {i}",
                "extraPayload": "y" * 1800,
            }
        )
        worktrees.append(
            {
                "workspaceKind": "git",
                "worktreeId": f"repo-{i}::/work/project-{i}",
                "repo": f"project-{i}",
                "path": f"/work/project-{i}",
                "branch": "refs/heads/main",
                "displayName": "main",
                "comment": "z" * 400,
                "agents": agents,
            }
        )
    return {"ok": True, "result": {"worktrees": worktrees, "totalCount": worktree_count, "truncated": False}}


def make_large_agent_models() -> Dict[str, Any]:
    efforts = [
        {"value": lvl, "label": lvl.title(), "description": f"Detailed reasoning description for {lvl} effort level."}
        for lvl in ("low", "medium", "high", "xhigh")
    ]
    catalogs = [
        {
            "agent": "codex",
            "models": [
                {
                    "id": "gpt-6.3-astra",
                    "label": "GPT-6.3-Astra",
                    "description": "Primary flagship coding model " + ("detail " * 25),
                    "isDefault": True,
                    "efforts": efforts,
                    "defaultEffort": "medium",
                },
                {
                    "id": "gpt-6.3-mini",
                    "label": "GPT-6.3-Mini",
                    "description": "Fast lightweight coding model " + ("detail " * 25),
                    "isDefault": False,
                    "efforts": efforts[:3],
                    "defaultEffort": "low",
                },
            ],
        },
        {
            "agent": "omp",
            "models": [
                {
                    "id": f"provider/model-{i:03d}",
                    "label": f"Provider Model {i:03d}",
                    "description": "Catalog description " + ("verbose " * 12),
                    "isDefault": i == 0,
                    "efforts": efforts[:2],
                }
                for i in range(400)
            ],
        },
    ]
    return {"ok": True, "result": catalogs}


def make_large_account_list() -> Dict[str, Any]:
    rate_limits: Dict[str, Any] = {
        "claude": {
            "provider": "claude",
            "status": "ok",
            "session": {"usedPercent": 12, "windowMinutes": 300, "resetDescription": "4:00 PM"},
            "weekly": {"usedPercent": 64, "windowMinutes": 10080, "resetDescription": "9:00 PM"},
            "usageMetadata": {"raw": "m" * 2000},
        },
        "codex": {
            "provider": "codex",
            "status": "ok",
            "session": {"usedPercent": 88, "windowMinutes": 300, "resetDescription": "5:09 PM"},
            "weekly": {"usedPercent": 27, "windowMinutes": 10080, "resetDescription": "Fri 1:27 AM"},
            "usageMetadata": {"raw": "c" * 2000},
        },
        "opencodeGo": {
            "provider": "opencode-go",
            "status": "ok",
            "session": {"usedPercent": 4, "windowMinutes": 300, "resetsAt": 1797697634000},
            "weekly": {"usedPercent": 40, "windowMinutes": 10080, "resetsAt": 1797811200000},
            "usageMetadata": {"raw": "o" * 2000},
        },
        "deepseek": {
            "provider": "deepseek",
            "status": "unavailable",
            "error": None,
            "usageMetadata": {"raw": "d" * 2000},
        },
        "inactiveClaudeAccounts": [{"id": f"acc-{i}", "blob": "a" * 800} for i in range(8)],
        "claudeTarget": {"email": "example@example.invalid", "blob": "b" * 1500},
    }
    return {"ok": True, "result": {"accounts": [{"id": "a", "blob": "k" * 3000}], "rateLimits": rate_limits}}


def make_large_worker_read() -> Dict[str, Any]:
    messages = []
    for i in range(10):
        messages.append(
            {
                "id": f"msg-{i}",
                "timestamp": 1797683658000 + i,
                "source": "transcript",
                "role": "assistant",
                "blocks": [
                    {
                        "type": "tool-call",
                        "name": "run_command",
                        "state": "completed",
                        "input": {"cmd": "cat huge_file " + ("arg " * 120)},
                        "callId": f"call-{i}",
                    },
                    {
                        "type": "tool-result",
                        "callId": f"call-{i}",
                        "isError": False,
                        "output": "line output " * 140,
                    },
                ],
            }
        )
    return {
        "ok": True,
        "result": {
            "dispatchId": "ctx_demo",
            "source": "transcript",
            "status": {"worker": "ready", "terminal": "running", "liveness": "live"},
            "cursor": "owr1_next",
            "warnings": ["Oversized tool input was clipped."],
            "transcript": {
                "messages": messages,
                "nextCursor": "owr1_next",
                "limited": True,
                "returnedMessageCount": len(messages),
            },
        },
    }


class OrcaViewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.fake = self.tmp / "fake-orca"
        self.fake.write_text(FAKE_ORCA, encoding="utf-8")
        self.fake.chmod(0o755)
        self.log = self.tmp / "calls.jsonl"
        self.fixtures_path = self.tmp / "fixtures.json"

    def write_fixtures(self, data: Dict[str, Any]) -> None:
        self.fixtures_path.write_text(json.dumps(data), encoding="utf-8")

    def run_view(self, *args: str, extra_env: Optional[Dict[str, str]] = None) -> subprocess.CompletedProcess:
        env = {
            k: v
            for k, v in os.environ.items()
            if k not in ("ORCA_CLI_COMMAND", "ORCA_DEV_REPO_ROOT", "ORCA_ENVIRONMENT", "ORCA_PAIRING_CODE")
        }
        env.update(
            {
                "ORCA_CLI_COMMAND": str(self.fake),
                "FAKE_ORCA_LOG": str(self.log),
                "FAKE_ORCA_FIXTURES": str(self.fixtures_path),
            }
        )
        if extra_env:
            env.update(extra_env)
        return subprocess.run([sys.executable, str(SCRIPT), *args], text=True, capture_output=True, env=env)

    def calls(self) -> List[List[str]]:
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines() if line]

    def test_cli_resolution_matches_orca_cli_skill(self) -> None:
        mod = load_module()
        self.assertEqual(mod.orca_cli({"ORCA_CLI_COMMAND": "/custom/orca"}, "linux"), "/custom/orca")
        self.assertEqual(mod.orca_cli({"ORCA_DEV_REPO_ROOT": "/repo"}, "darwin"), "orca-dev")
        self.assertEqual(mod.orca_cli({}, "linux"), "orca-ide")
        self.assertEqual(mod.orca_cli({"ORCA_TERMINAL_HANDLE": "term_1"}, "linux"), "orca")
        self.assertEqual(mod.orca_cli({}, "darwin"), "orca")

    def test_sessions_expands_truncated_ps_and_pins_environment_local(self) -> None:
        truncated_ps = {
            "ok": True,
            "result": {
                "worktrees": [
                    {
                        "agents": [
                            {"address": "orca_session_id:s1", "state": "working", "conversationName": "A [laima task=t1]"}
                        ]
                    }
                ],
                "totalCount": 2,
                "truncated": True,
            },
        }
        full_ps = {
            "ok": True,
            "result": {
                "worktrees": [
                    {
                        "agents": [
                            {"address": "orca_session_id:s1", "state": "working", "conversationName": "A [laima task=t1]"}
                        ]
                    },
                    {
                        "agents": [
                            {
                                "address": "term_2",
                                "state": "waiting",
                                "agentWait": {"kind": "question", "message": "Pick A or B"},
                                "conversationName": "B [laima task=t2]",
                            }
                        ]
                    },
                ],
                "totalCount": 2,
                "truncated": False,
            },
        }
        self.write_fixtures(
            {
                "worktree ps --agent-wait --environment local --json": truncated_ps,
                "worktree ps --agent-wait --limit 2 --environment local --json": full_ps,
            }
        )
        proc = self.run_view("sessions", extra_env={"ORCA_ENVIRONMENT": "remote-should-not-win"})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["truncated"], False)
        self.assertEqual(data["totalCount"], 2)
        self.assertEqual(len(data["agents"]), 2)
        self.assertEqual(data["agents"][0]["w"], "n/a(chat)")
        self.assertEqual(data["agents"][1]["w"], {"kind": "question", "message": "Pick A or B"})
        self.assertEqual(len(self.calls()), 2)
        for call in self.calls():
            self.assertEqual(call[0], str(self.fake))
            self.assertIn("--environment", call)
            self.assertIn("local", call)

    def test_session_inventory_exposes_omissions_and_can_include_untagged(self) -> None:
        self.write_fixtures({"worktree ps --agent-wait --environment local --json": make_large_worktree_ps(2)})
        tagged = json.loads(self.run_view("sessions").stdout)
        self.assertEqual(tagged["omittedAgents"], 2)
        self.assertEqual(tagged["agents"][1]["programState"], "blocked")
        full = json.loads(self.run_view("sessions", "--all").stdout)
        self.assertEqual(full["omittedAgents"], 0)
        self.assertEqual(len(full["agents"]), 4)
        self.assertNotIn("extraPayload", str(full))

    def test_worker_preserves_tristate_waiting_and_diagnostic_fields(self) -> None:
        self.write_fixtures(
            {
                "orchestration worker-show --dispatch ctx_chat --environment local --json": {
                    "ok": True,
                    "result": {
                        "dispatchId": "ctx_chat",
                        "state": "ready",
                        "liveness": "live",
                        "terminalState": "retained",
                        "waitingOnHuman": "unknown",
                        "activity": "modelWait",
                        "attention": ["needs-check"],
                        "handedOnTo": "ctx_next",
                        "next": "orca orchestration worker-release --dispatch ctx_next",
                        "settings": {"configured": {"model": "gemini-4-neon", "effort": "high"}},
                    },
                },
                "orchestration worker-show --dispatch ctx_term_clear --environment local --json": {
                    "ok": True,
                    "result": {
                        "dispatchId": "ctx_term_clear",
                        "state": "ready",
                        "liveness": "live",
                        "terminalState": "retained",
                        "autoReleaseAt": "2026-12-19T15:00:00Z",
                    },
                },
            }
        )
        proc = self.run_view("worker", "ctx_chat", "ctx_term_clear")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        first, second = data["workers"]
        self.assertEqual(first["waitingOnHuman"], "unknown")
        self.assertEqual(first["activity"], "modelWait")
        self.assertEqual(first["handedOnTo"], "ctx_next")
        self.assertEqual(first["attention"], ["needs-check"])
        self.assertIn("worker-release", first["next"])
        self.assertNotIn("waitingOnHuman", second)
        self.assertEqual(second["autoReleaseAt"], "2026-12-19T15:00:00Z")

    def test_terminals_treats_absent_agent_identity_as_null_and_uses_visual_layout_titles(self) -> None:
        self.write_fixtures(
            {
                "terminal list --include-visual-layouts --environment local --json": {
                    "ok": True,
                    "result": {
                        "terminals": [
                            {
                                "handle": "term_shell",
                                "worktreeId": "r1::/p",
                                "tabId": "tab_1",
                                "title": "zsh",
                                "orphaned": False,
                                # agentIdentity intentionally omitted (Orca 1.4.314 plain shell behavior)
                            }
                        ],
                        "visualLayouts": [
                            {"root": {"tabs": [{"tabId": "tab_1", "title": "Lead [laima task=2026-12-19-demo]"}]}}
                        ],
                        "totalCount": 1,
                        "truncated": False,
                    },
                }
            }
        )
        proc = self.run_view("terminals", "--task", "2026-12-19-demo")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(len(data["terminals"]), 1)
        row = data["terminals"][0]
        self.assertEqual(row["handle"], "term_shell")
        self.assertEqual(row["title"], "Lead [laima task=2026-12-19-demo]")
        self.assertIsNone(row["agentIdentity"])

    def test_models_requires_nonblank_filter_before_request(self) -> None:
        for args in [(), ("--agent", "codex"), ("--match", "  ")]:
            proc = self.run_view("models", *args)
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertIn("--match", proc.stderr)
        self.assertEqual(self.calls(), [])

    def test_accounts_uses_same_compact_provider_filter_as_usage(self) -> None:
        self.write_fixtures({"account list --json": make_large_account_list()})
        proc = self.run_view("accounts", "--provider", "codex")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(list(json.loads(proc.stdout)["providers"]), ["codex"])
        self.assertNotIn("usageMetadata", proc.stdout)
        self.assertEqual(proc.stdout, self.run_view("usage", "--provider", "codex").stdout)

    def test_usage_omits_environment_flag_for_account_list(self) -> None:
        self.write_fixtures({"account list --json": make_large_account_list()})
        proc = self.run_view("usage")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.calls(), [[str(self.fake), "account", "list", "--json"]])
        data = json.loads(proc.stdout)
        self.assertEqual(sorted(data["providers"].keys()), ["claude", "codex", "opencodeGo"])
        self.assertEqual(data["providers"]["codex"]["session"]["used"], 88)
        self.assertEqual(data["omitted"], ["deepseek"])
        full = json.loads(self.run_view("usage", "--all").stdout)
        self.assertIn("deepseek", full["providers"])
        self.assertNotIn("omitted", full)

    def test_context_efficiency_before_vs_after_reductions(self) -> None:
        ps_raw = make_large_worktree_ps(18)
        models_raw = make_large_agent_models()
        usage_raw = make_large_account_list()
        read_raw = make_large_worker_read()
        self.write_fixtures(
            {
                "worktree ps --agent-wait --environment local --json": ps_raw,
                "agent models --environment local --json": models_raw,
                "account list --json": usage_raw,
                "orchestration worker-read --dispatch ctx_demo --limit 5 --environment local --json": read_raw,
            }
        )

        cases = [
            ("sessions", ps_raw, ("sessions",), 0.95),
            ("models", models_raw, ("models", "--match", "astra"), 0.98),
            ("usage", usage_raw, ("usage",), 0.90),
            ("read", read_raw, ("read", "ctx_demo", "--limit", "5", "--max-chars", "120"), 0.85),
        ]
        for name, raw_obj, argv, min_reduction in cases:
            with self.subTest(case=name):
                raw_bytes = len(json.dumps(raw_obj, indent=2).encode("utf-8"))
                proc = self.run_view(*argv)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                out_bytes = len(proc.stdout.encode("utf-8"))
                reduction = 1.0 - (out_bytes / raw_bytes)
                self.assertGreaterEqual(
                    reduction,
                    min_reduction,
                    f"{name}: {raw_bytes} B -> {out_bytes} B ({reduction:.1%}) below target {min_reduction:.0%}",
                )

    def test_current_returns_compact_address(self) -> None:
        self.write_fixtures(
            {
                "worktree current --environment local --json": {
                    "ok": True,
                    "result": {
                        "worktree": {
                            "id": "repo1::/work/tasks",
                            "repoId": "repo1",
                            "path": "/work/tasks",
                            "branch": "",
                            "displayName": "tasks",
                            "address": {"worktree": "id:repo1::/work/tasks", "environment": "local"},
                            "git": {"status": "verbose" * 200},
                        }
                    },
                }
            }
        )
        proc = self.run_view("current")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["worktree"], "id:repo1::/work/tasks")
        self.assertLess(len(proc.stdout.encode("utf-8")), 250)

    def test_workers_and_single_agent_models_and_terminal_read(self) -> None:
        self.write_fixtures(
            {
                "orchestration worker-list --run run_1 --terminal-state retained --limit 10 --cursor cur_1 --environment local --json": {
                    "ok": True,
                    "result": {
                        "workers": [
                            {
                                "dispatchId": "ctx_1",
                                "taskId": "task_1",
                                "state": "ready",
                                "liveness": "live",
                                "terminalState": "retained",
                                "outcome": "in_progress",
                                "stalled": True,
                                "attention": ["slow"],
                            }
                        ],
                        "scope": {"run": "run_1", "source": "flag"},
                        "nextCursor": "cur_2",
                    },
                },
                "agent models --agent codex --environment local --json": {
                    "ok": True,
                    "result": {
                        "agent": "codex",
                        "models": [
                            {
                                "id": "gpt-6.3-astra",
                                "label": "GPT-6.3-Astra",
                                "isDefault": True,
                                "efforts": [
                                    {"value": "low", "isDefault": False},
                                    {"value": "medium", "isDefault": True},
                                ],
                            }
                        ],
                    },
                },
                "orchestration worker-read --dispatch ctx_term --limit 2 --source auto --environment local --json": {
                    "ok": True,
                    "result": {
                        "dispatchId": "ctx_term",
                        "source": "terminal",
                        "status": {"worker": "ready", "terminal": "running", "liveness": "live"},
                        "terminal": {"tail": ["line 1", "line 2", "line 3 " + ("x" * 200)]},
                    },
                },
            }
        )
        wl = self.run_view("workers", "--run", "run_1", "--terminal-state", "retained", "--limit", "10", "--cursor", "cur_1")
        self.assertEqual(wl.returncode, 0, wl.stderr)
        wl_data = json.loads(wl.stdout)
        self.assertEqual(wl_data["nextCursor"], "cur_2")
        self.assertTrue(wl_data["workers"][0]["stalled"])

        ml = self.run_view("models", "--agent", "codex", "--match", "Astra")
        self.assertEqual(ml.returncode, 0, ml.stderr)
        ml_data = json.loads(ml.stdout)
        self.assertEqual(ml_data["models"][0]["efforts"], ["low", "medium"])
        self.assertEqual(ml_data["models"][0]["defaultEffort"], "medium")

        rd = self.run_view("read", "ctx_term", "--limit", "2", "--max-chars", "40", "--source", "auto")
        self.assertEqual(rd.returncode, 0, rd.stderr)
        rd_data = json.loads(rd.stdout)
        self.assertEqual(len(rd_data["tail"]), 2)
        self.assertLessEqual(len(rd_data["tail"][-1]), 40)

    def test_error_response_exits_nonzero_with_message(self) -> None:
        self.write_fixtures(
            {
                "orchestration worker-show --dispatch ctx_bad --environment local --json": {
                    "__rc__": 1,
                    "body": {"ok": False, "error": {"code": "not_found", "message": "dispatch ctx_bad not found"}},
                }
            }
        )
        proc = self.run_view("worker", "ctx_bad")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("not_found", proc.stderr)

    def test_null_result_and_non_object_json_are_errors_without_traceback(self) -> None:
        for body in ({"ok": True, "result": None}, {"ok": True}, None):
            with self.subTest(body=body):
                self.write_fixtures(
                    {
                        "worktree ps --agent-wait --environment local --json": body,
                        "account list --json": body,
                    }
                )
                for command in ("sessions", "accounts"):
                    proc = self.run_view(command)
                    self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                    self.assertTrue(proc.stderr.startswith("orca-view: "), proc.stderr)
                    self.assertNotIn("Traceback", proc.stderr)

    def test_sessions_terminal_state_needs_a_run(self) -> None:
        proc = self.run_view("sessions", "--terminal-state", "retained")
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("--run", proc.stderr)
        self.assertEqual(self.calls(), [])


if __name__ == "__main__":
    unittest.main()
