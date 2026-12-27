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
                        "followedBy": "ctx_latest",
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
                        "followedBy": None,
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
        self.assertEqual(first["followedBy"], "ctx_latest")
        self.assertEqual(first["attention"], ["needs-check"])
        self.assertIn("worker-release", first["next"])
        self.assertNotIn("waitingOnHuman", second)
        self.assertNotIn("followedBy", second)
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

    def test_wrong_result_shape_is_a_clear_error(self) -> None:
        env = "--environment local --json"
        cases = (
            (("sessions",), f"worktree ps --agent-wait {env}", "worktrees"),
            (("workers", "--run", "r"), f"orchestration worker-list --run r {env}", "workers"),
            (("terminals",), f"terminal list --include-visual-layouts {env}", "terminals"),
            (("models", "--match", "m"), f"agent models {env}", "models"),
            (("accounts",), "account list --json", "rateLimits"),
            (("current",), f"worktree current {env}", None),
            (("worker", "d"), f"orchestration worker-show --dispatch d {env}", None),
            (("read", "d"), f"orchestration worker-read --dispatch d --limit 5 {env}", None),
        )
        for args, key, field in cases:
            bad = [["x"], "x"] + ([{field: "x"}, {field: ["x"]}] if field else [])
            for result in bad:
                with self.subTest(args=args, result=result):
                    self.write_fixtures({key: {"ok": True, "result": result}})
                    proc = self.run_view(*args)
                    self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                    self.assertTrue(proc.stderr.startswith("orca-view: unexpected JSON from "), proc.stderr)
                    self.assertIn(field if isinstance(result, dict) else "result is not an object", proc.stderr)
                    self.assertEqual((proc.stdout, proc.stderr.count("\n")), ("", 1))

    def test_models_accepts_a_list_of_catalogs(self) -> None:
        catalogs = [
            {"agent": "codex", "models": [{"id": "m-1", "efforts": ["high"]}, {"id": "other"}]},
            {"agent": "omp", "models": None},
            {"agent": "agy", "models": [{"id": "m-2"}]},
        ]
        self.write_fixtures({"agent models --environment local --json": {"ok": True, "result": catalogs}})
        proc = self.run_view("models", "--match", "m-")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        found = json.loads(proc.stdout)["models"]
        self.assertEqual([(row["agent"], row["id"]) for row in found], [("codex", "m-1"), ("agy", "m-2")])

    def test_sessions_takes_several_dispatches_per_flag(self) -> None:
        fixtures = {"worktree ps --agent-wait --environment local --json": make_large_worktree_ps(1)}
        for did in ("d1", "d2", "d3"):
            key = f"orchestration worker-show --dispatch {did} --environment local --json"
            fixtures[key] = {"ok": True, "result": {"dispatchId": did, "state": "ready"}}
        self.write_fixtures(fixtures)
        for flags in (["--dispatch", "d1", "d2", "d3"], ["--dispatch", "d1", "--dispatch", "d2", "d3"]):
            with self.subTest(flags=flags):
                proc = self.run_view("sessions", *flags)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual([d["dispatchId"] for d in json.loads(proc.stdout)["dispatches"]], ["d1", "d2", "d3"])

    def test_read_limit_zero_returns_no_rows(self) -> None:
        # Orca itself refuses --limit 0, so the helper asks for one row and drops it with the cursor past it.
        for body in ({"terminal": {"tail": ["a", "b", "c"]}}, {"transcript": {"messages": [{"role": "user", "text": "a"}]}}):
            key = "orchestration worker-read --dispatch d1 --limit 1 --environment local --json"
            self.write_fixtures({key: {"ok": True, "result": {"dispatchId": "d1", "status": "live", "cursor": "c", **body}}})
            for limit, rows in (("0", 0), ("1", 1)):
                with self.subTest(body=body, limit=limit):
                    proc = self.run_view("read", "d1", "--limit", limit)
                    self.assertEqual(proc.returncode, 0, proc.stderr)
                    out = json.loads(proc.stdout)
                    self.assertEqual(len(out["tail"] if "terminal" in body else out["messages"]), rows)
                    self.assertEqual((out["status"], "cursor" in out), ("live", rows == 1))
        calls = len(self.calls())
        proc = self.run_view("read", "d1", "--limit", "-1")
        self.assertEqual((proc.returncode, len(self.calls())), (2, calls), proc.stderr)

    def test_sessions_terminal_state_needs_a_run(self) -> None:
        proc = self.run_view("sessions", "--terminal-state", "retained")
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("--run", proc.stderr)
        self.assertEqual(self.calls(), [])

    def _write_transcript(self, name: str, lines: List[Dict[str, Any]]) -> Path:
        fp = self.tmp / name
        fp.write_text("\n".join(json.dumps(row) for row in lines) + "\n", encoding="utf-8")
        return fp

    def _worker_show_fixture(
        self,
        dispatch_id: str,
        task_id: Optional[str],
        *,
        agent: Optional[str] = "antigravity",
        orca_sid: Optional[str] = "orca-sid-1",
        follow_up_of: Optional[str] = None,
    ) -> Dict[str, Any]:
        effects = [{"kind": "terminal", "sessionId": orca_sid}] if orca_sid else []
        start_opts = {"agent": agent} if agent else {}
        return {
            "ok": True,
            "result": {
                "dispatch": {"id": dispatch_id, "taskId": task_id, "followUpOf": follow_up_of},
                "worker": {"effects": effects, "startOptions": start_opts},
            },
        }

    def _search_hit(self, agent: str, session_id: str, fp: Path, orca_sid: Optional[str] = None) -> Dict[str, Any]:
        hit: Dict[str, Any] = {"agent": agent, "sessionId": session_id, "source": {"filePath": str(fp)}}
        if orca_sid:
            hit["structuredSession"] = {"sessionId": orca_sid}
        return hit

    def _preamble(self, task_id: str, orca_sid: Optional[str], dispatch_id: str = "ctx_1") -> str:
        sid_line = f"Your Orca session ID is: orca_session_id:{orca_sid}\n" if orca_sid else ""
        return (
            "You are working inside Orca, a multi-agent IDE. You are a dispatched worker.\n"
            f"Your task ID is: {task_id}\n"
            f"{sid_line}"
            f"orca orchestration send --type worker_done --task-id {task_id} --dispatch-id {dispatch_id}\n"
            "\n=== TASK ===\nDo the work.\n"
        )

    def test_session_id_matches_all_harness_formats_and_skips_coordinator(self) -> None:
        preamble = self._preamble("task_abc", "orca-1")
        cases = [
            ("antigravity", "agy", "s-agy", [{"type": "USER_INPUT", "content": f"<USER_REQUEST>\n{preamble}</USER_REQUEST>"}, {"type": "PLANNER_RESPONSE"}]),
            ("omp", "omp", "s-omp", [{"type": "session"}, {"type": "message", "message": {"role": "user", "content": [{"type": "text", "text": preamble}]}}, {"type": "message", "message": {"role": "assistant"}}]),
            ("claude", "claude", "s-cl", [{"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": preamble}]}}, {"type": "assistant"}]),
            ("codex", "codex", "s-cx", [
                {"type": "session_meta"},
                {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "# AGENTS.md instructions for /tmp"}]}},
                {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": preamble}]}},
                {"type": "response_item", "payload": {"type": "message", "role": "assistant"}},
            ]),
        ]
        coord = self._write_transcript("coord.jsonl", [
            {"type": "USER_INPUT", "content": "<USER_REQUEST>\nHey Laima\n</USER_REQUEST>"},
            {"type": "PLANNER_RESPONSE"},
            {"type": "USER_INPUT", "content": f"<USER_REQUEST>\n{preamble}\n</USER_REQUEST>"},
        ])
        for agent, prefix, sid, lines in cases:
            with self.subTest(agent=agent):
                self.log.unlink(missing_ok=True)
                fp = self._write_transcript(f"{agent}.jsonl", lines)
                self.write_fixtures({
                    "orchestration worker-show --dispatch ctx_1 --full --environment local --json": self._worker_show_fixture("ctx_1", "task_abc", agent=agent, orca_sid="orca-1"),
                    f"search --query task_abc --limit 100 --debug --agent {agent} --environment local --json": {
                        "ok": True,
                        "result": {
                            "hits": [
                                self._search_hit("antigravity", "s-coord", coord, "orca-coord"),
                                self._search_hit(agent, sid, fp, "orca-1" if agent != "omp" else None),
                            ],
                            "debug": {"route": "phrase"},
                            "page": {"cursor": None, "hasMore": False},
                        },
                    },
                })
                proc = self.run_view("session-id", "ctx_1")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(
                    json.loads(proc.stdout),
                    {"dispatchId": "ctx_1", "agent": agent, "session": f"{prefix}:{sid}", "transcript": str(fp)},
                )

    def test_session_id_no_match_retries_fresh_and_exits_nonzero(self) -> None:
        coord = self._write_transcript("coord-only.jsonl", [
            {"type": "USER_INPUT", "content": "<USER_REQUEST>\nCheck task_miss\n</USER_REQUEST>"},
            {"type": "PLANNER_RESPONSE"},
        ])
        search_resp = {
            "ok": True,
            "result": {
                "hits": [self._search_hit("antigravity", "s-coord", coord, "orca-coord")],
                "debug": {"route": "or"},
                "page": {"cursor": "next-ignored", "hasMore": True},
            },
        }
        self.write_fixtures({
            "orchestration worker-show --dispatch ctx_miss --full --environment local --json": self._worker_show_fixture("ctx_miss", "task_miss", agent="antigravity", orca_sid="orca-miss"),
            "search --query task_miss --limit 100 --debug --agent antigravity --environment local --json": search_resp,
            "search --query task_miss --limit 100 --debug --agent antigravity --fresh --environment local --json": search_resp,
        })
        proc = self.run_view("session-id", "ctx_miss")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("no transcript preamble matches task_miss", proc.stderr)
        calls = self.calls()
        self.assertEqual(len(calls), 3)
        self.assertIn("--fresh", calls[2])

    def test_session_id_two_matches_is_ambiguous(self) -> None:
        preamble = self._preamble("task_dup", "orca-dup", "ctx_dup")
        fp1 = self._write_transcript("dup1.jsonl", [{"type": "USER_INPUT", "content": preamble}])
        fp2 = self._write_transcript("dup2.jsonl", [{"type": "USER_INPUT", "content": preamble}])
        self.write_fixtures({
            "orchestration worker-show --dispatch ctx_dup --full --environment local --json": self._worker_show_fixture("ctx_dup", "task_dup", agent="antigravity", orca_sid="orca-dup"),
            "search --query task_dup --limit 100 --debug --agent antigravity --environment local --json": {
                "ok": True,
                "result": {
                    "hits": [
                        self._search_hit("antigravity", "sid-a", fp1, "orca-dup"),
                        self._search_hit("antigravity", "sid-b", fp2, "orca-dup"),
                    ],
                    "debug": {"route": "phrase"},
                    "page": {"hasMore": False},
                },
            },
        })
        proc = self.run_view("session-id", "ctx_dup")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("2 transcripts match task_dup", proc.stderr)
        self.assertIn("agy:sid-a", proc.stderr)
        self.assertIn("agy:sid-b", proc.stderr)

    def test_session_id_fresh_retry_finds_new_worker_and_followup_chain(self) -> None:
        preamble = self._preamble("task_root", "orca-root", "ctx_root")
        fp = self._write_transcript("root.jsonl", [{"type": "USER_INPUT", "content": preamble}])
        self.write_fixtures({
            "orchestration worker-show --dispatch ctx_fu2 --full --environment local --json": self._worker_show_fixture("ctx_fu2", "task_fu2", agent=None, orca_sid=None, follow_up_of="ctx_fu1"),
            "orchestration worker-show --dispatch ctx_fu1 --full --environment local --json": self._worker_show_fixture("ctx_fu1", "task_fu1", agent=None, orca_sid=None, follow_up_of="ctx_root"),
            "orchestration worker-show --dispatch ctx_root --full --environment local --json": self._worker_show_fixture("ctx_root", "task_root", agent="antigravity", orca_sid="orca-root"),
            "search --query task_root --limit 100 --debug --agent antigravity --environment local --json": {
                "ok": True,
                "result": {"hits": [], "debug": {"route": "or"}, "page": {"hasMore": False}},
            },
            "search --query task_root --limit 100 --debug --agent antigravity --fresh --environment local --json": {
                "ok": True,
                "result": {"hits": [self._search_hit("antigravity", "sid-root", fp, "orca-root")], "debug": {"route": "phrase"}, "page": {"hasMore": False}},
            },
        })
        proc = self.run_view("session-id", "ctx_fu2")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(
            json.loads(proc.stdout),
            {
                "dispatchId": "ctx_fu2",
                "rootDispatchId": "ctx_root",
                "agent": "antigravity",
                "session": "agy:sid-root",
                "transcript": str(fp),
            },
        )

    def test_session_id_multi_reports_all_and_exits_nonzero_on_partial_failure(self) -> None:
        preamble = self._preamble("task_ok", "orca-ok", "ctx_ok")
        fp = self._write_transcript("ok.jsonl", [{"type": "USER_INPUT", "content": preamble}])
        self.write_fixtures({
            "orchestration worker-show --dispatch ctx_ok --full --environment local --json": self._worker_show_fixture("ctx_ok", "task_ok", agent="antigravity", orca_sid="orca-ok"),
            "search --query task_ok --limit 100 --debug --agent antigravity --environment local --json": {
                "ok": True,
                "result": {"hits": [self._search_hit("antigravity", "sid-ok", fp, "orca-ok")], "debug": {"route": "phrase"}, "page": {"hasMore": False}},
            },
            "orchestration worker-show --dispatch ctx_gone --full --environment local --json": {
                "__rc__": 1,
                "body": {"ok": False, "error": {"code": "dispatch_not_found", "message": "not found"}},
            },
        })
        proc = self.run_view("session-id", "ctx_ok", "ctx_gone")
        self.assertEqual(proc.returncode, 1)
        data = json.loads(proc.stdout)
        self.assertEqual(len(data["sessions"]), 2)
        self.assertEqual(data["sessions"][0]["session"], "agy:sid-ok")
        self.assertIn("dispatch_not_found", data["sessions"][1]["error"])
        self.assertIn("1/2 unresolved", proc.stderr)

    def test_session_id_ignores_brief_quoting_other_preamble_and_missing_task_marker(self) -> None:
        quoted = self._preamble("task_w", "orca-w", "ctx_w")
        reviewer_prompt = self._preamble("task_r", "orca-r", "ctx_r") + f"\nReview this prompt:\n{quoted}"
        reviewer_fp = self._write_transcript("reviewer.jsonl", [{"type": "USER_INPUT", "content": reviewer_prompt}])
        no_marker = self._preamble("task_w", "orca-w", "ctx_w").split("=== TASK ===", 1)[0]
        no_marker_fp = self._write_transcript("nomarker.jsonl", [{"type": "USER_INPUT", "content": no_marker}])
        search_resp = {
            "ok": True,
            "result": {
                "hits": [
                    self._search_hit("antigravity", "s-reviewer", reviewer_fp),
                    self._search_hit("antigravity", "s-nomarker", no_marker_fp),
                ],
                "debug": {"route": "phrase"},
                "page": {"hasMore": False},
            },
        }
        self.write_fixtures({
            "orchestration worker-show --dispatch ctx_w --full --environment local --json": self._worker_show_fixture("ctx_w", "task_w", agent="antigravity", orca_sid="orca-w"),
            "search --query task_w --limit 100 --debug --agent antigravity --environment local --json": search_resp,
            "search --query task_w --limit 100 --debug --agent antigravity --fresh --environment local --json": search_resp,
        })
        proc = self.run_view("session-id", "ctx_w")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("no transcript preamble matches task_w", proc.stderr)

    def test_session_id_attached_terminal_worker_without_orca_session_id(self) -> None:
        term_fp = self._write_transcript("term.jsonl", [{"type": "USER_INPUT", "content": self._preamble("task_t", None, "ctx_t")}])
        other_fp = self._write_transcript("other.jsonl", [{"type": "USER_INPUT", "content": self._preamble("task_t", None, "ctx_t2")}])
        self.write_fixtures({
            "orchestration worker-show --dispatch ctx_t --full --environment local --json": self._worker_show_fixture("ctx_t", "task_t", agent=None, orca_sid=None),
            "search --query task_t --limit 100 --debug --environment local --json": {
                "ok": True,
                "result": {
                    "hits": [
                        self._search_hit("antigravity", "s-other", other_fp),
                        self._search_hit("antigravity", "s-term", term_fp),
                    ],
                    "debug": {"route": "phrase"},
                    "page": {"hasMore": False},
                },
            },
        })
        proc = self.run_view("session-id", "ctx_t")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(
            json.loads(proc.stdout),
            {"dispatchId": "ctx_t", "agent": "antigravity", "session": "agy:s-term", "transcript": str(term_fp)},
        )

    def _full_worker(
        self,
        dispatch_id: str,
        task_id: str,
        *,
        parent_task_id: Optional[str] = None,
        terminal_state: Optional[str] = "released",
        outcome: Optional[str] = "succeeded",
        provider: Optional[Dict[str, str]] = None,
        resource: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        return {
            "dispatchId": dispatch_id,
            "taskId": task_id,
            "terminalState": terminal_state,
            "resource": resource,
            "projection": {
                "dispatchId": dispatch_id,
                "taskId": task_id,
                "parent": {"taskId": parent_task_id} if parent_task_id else None,
                "provider": provider,
                "outcome": outcome,
            },
        }

    def test_workers_task_lineage_pagination_and_classification(self) -> None:
        # 105 workers across 2 pages (>100-row worker-list --full pagination via result.page.nextCursor).
        long_title = (
            "very-long-descriptive-lead-name-exceeding-eighty-characters-before-the-tag-starts "
            "[laima task=2026-12-25-demo]"
        )
        self.assertGreater(len(long_title), 80)

        page1_workers: List[Dict[str, Any]] = [
            # 1. Tagged Lead root (>80-char title).
            self._full_worker(
                "ctx_lead",
                "task_lead",
                terminal_state="released",
                provider={"id": "antigravity", "model": "gemini-4-neon"},
                resource={
                    "id": "wtr_lead",
                    "endpointIncarnation": "structured:inc-lead",
                    "originDispatchId": "ctx_lead",
                    "ownerDispatchId": "ctx_lead",
                    "priorOwnerDispatchIds": [],
                },
            ),
            # 2. Tagged child.
            self._full_worker(
                "ctx_tagged",
                "task_tagged",
                parent_task_id="task_lead",
                terminal_state="released",
                resource={
                    "id": "wtr_tagged",
                    "endpointIncarnation": "structured:inc-tagged",
                    "originDispatchId": "ctx_tagged",
                    "ownerDispatchId": "ctx_tagged",
                    "priorOwnerDispatchIds": [],
                },
            ),
            # 3. Multi-hop follow-up hop 0 (null state, superseded by ctx_fu2).
            self._full_worker(
                "ctx_fu0",
                "task_fu0",
                parent_task_id="task_lead",
                terminal_state=None,
                resource=None,
            ),
            # 4. Multi-hop follow-up hop 1 (null state, superseded by ctx_fu2).
            self._full_worker(
                "ctx_fu1",
                "task_fu1",
                terminal_state=None,
                resource=None,
            ),
            # 5. Matched null-state row NOT in any priorOwnerDispatchIds -> unowned.
            self._full_worker(
                "ctx_null_orphan",
                "task_null_orphan",
                parent_task_id="task_lead",
                terminal_state=None,
                outcome="failed",
                resource=None,
            ),
            # 6. Reopened session copy 1 (same endpointIncarnation as copy 2 on page 2, distinct resource.id).
            self._full_worker(
                "ctx_reopen_a",
                "task_reopen_a",
                parent_task_id="task_lead",
                terminal_state="released",
                resource={
                    "id": "wtr_reopen_1",
                    "endpointIncarnation": "structured:inc-shared",
                    "originDispatchId": "ctx_reopen_a",
                    "ownerDispatchId": "ctx_reopen_a",
                    "priorOwnerDispatchIds": [],
                },
            ),
            # 7. Untagged root / orphan in the shared Run -> unowned (never silently dropped).
            self._full_worker(
                "ctx_untagged_root",
                "task_untagged_root",
                terminal_state="retained",
                outcome="in_progress",
                resource={
                    "id": "wtr_orphan",
                    "endpointIncarnation": "structured:inc-orphan",
                    "originDispatchId": "ctx_untagged_root",
                    "ownerDispatchId": "ctx_untagged_root",
                    "priorOwnerDispatchIds": [],
                },
            ),
        ]
        tasks: List[Dict[str, Any]] = [
            {"id": "task_lead", "task_title": long_title, "parent_id": None},
            {"id": "task_tagged", "task_title": "child-1 [laima task=2026-12-25-demo]", "parent_id": "task_lead"},
            {"id": "task_fu0", "task_title": "worker-hop-0", "parent_id": "task_lead"},
            {"id": "task_fu1", "task_title": "Follow-up: fix test", "parent_id": None},
            {"id": "task_null_orphan", "task_title": "failed-start", "parent_id": "task_lead"},
            {"id": "task_reopen_a", "task_title": "reopen-1", "parent_id": "task_lead"},
            {"id": "task_untagged_root", "task_title": "stray-untagged-worker", "parent_id": None},
        ]

        # Fill remaining 93 slots of page 1 with an unrelated tagged task so total > 100.
        for i in range(93):
            did = f"ctx_other_{i:03d}"
            tid = f"task_other_{i:03d}"
            page1_workers.append(
                self._full_worker(
                    did,
                    tid,
                    terminal_state="released",
                    resource={
                        "id": f"wtr_other_{i:03d}",
                        "endpointIncarnation": f"structured:inc-other-{i:03d}",
                        "originDispatchId": did,
                        "ownerDispatchId": did,
                        "priorOwnerDispatchIds": [],
                    },
                )
            )
            tasks.append({"id": tid, "task_title": f"other-{i} [laima task=2026-12-25-other]", "parent_id": None})

        # Page 2: untagged child + grandchild, truncated-tag child, follow-up final hop, child of hop 1, reopened copy 2.
        page2_workers: List[Dict[str, Any]] = [
            # 8. Untagged child via projection.parent.taskId (no parent_id in task-list).
            self._full_worker(
                "ctx_untagged_child",
                "task_untagged_child",
                parent_task_id="task_lead",
                terminal_state="retained",
                outcome="in_progress",
                provider={"id": "claude", "model": "claude-opus-5-6"},
                resource={
                    "id": "wtr_untagged_child",
                    "endpointIncarnation": "structured:inc-child",
                    "originDispatchId": "ctx_untagged_child",
                    "ownerDispatchId": "ctx_untagged_child",
                    "priorOwnerDispatchIds": [],
                },
            ),
            # 9. Grandchild via multi-hop parent walk + truncated tag without closing ].
            self._full_worker(
                "ctx_grandchild",
                "task_grandchild",
                parent_task_id="task_untagged_child",
                terminal_state="released",
                resource={
                    "id": "wtr_grandchild",
                    "endpointIncarnation": "structured:inc-grandchild",
                    "originDispatchId": "ctx_grandchild",
                    "ownerDispatchId": "ctx_grandchild",
                    "priorOwnerDispatchIds": [],
                },
            ),
            # 10. Multi-hop follow-up final hop linking ctx_fu0 and ctx_fu1 via originDispatchId + priorOwnerDispatchIds.
            self._full_worker(
                "ctx_fu2",
                "task_fu2",
                terminal_state="released",
                resource={
                    "id": "wtr_fu2",
                    "endpointIncarnation": "structured:inc-fu",
                    "originDispatchId": "ctx_fu0",
                    "ownerDispatchId": "ctx_fu2",
                    "priorOwnerDispatchIds": ["ctx_fu0", "ctx_fu1"],
                },
            ),
            # 11. Child spawned from follow-up hop 1 (inherits task via ctx_fu1 -> task_fu1 propagation).
            self._full_worker(
                "ctx_fu1_child",
                "task_fu1_child",
                parent_task_id="task_fu1",
                terminal_state="released",
                resource={
                    "id": "wtr_fu1_child",
                    "endpointIncarnation": "structured:inc-fu1-child",
                    "originDispatchId": "ctx_fu1_child",
                    "ownerDispatchId": "ctx_fu1_child",
                    "priorOwnerDispatchIds": [],
                },
            ),
            # 12. Reopened session copy 2 (distinct resource.id, SAME endpointIncarnation as ctx_reopen_a).
            self._full_worker(
                "ctx_reopen_b",
                "task_reopen_b",
                parent_task_id="task_lead",
                terminal_state="released",
                resource={
                    "id": "wtr_reopen_2",
                    "endpointIncarnation": "structured:inc-shared",
                    "originDispatchId": "ctx_reopen_b",
                    "ownerDispatchId": "ctx_reopen_b",
                    "priorOwnerDispatchIds": [],
                },
            ),
        ]
        tasks.extend(
            [
                {"id": "task_untagged_child", "task_title": "review-s1", "parent_id": None},
                {
                    "id": "task_grandchild",
                    "task_title": "long-subchild-name [laima task=2026-12-25-de...",
                    "parent_id": "task_untagged_child",
                },
                {"id": "task_fu2", "task_title": "Follow-up: re-verify", "parent_id": None},
                {"id": "task_fu1_child", "task_title": "helper-under-fu1", "parent_id": "task_fu1"},
                {"id": "task_reopen_b", "task_title": "reopen-2", "parent_id": "task_lead"},
            ]
        )

        self.write_fixtures(
            {
                "orchestration worker-list --run run_big --full --environment local --json": {
                    "ok": True,
                    "result": {
                        "workers": page1_workers,
                        "page": {"limit": 100, "total": 105, "hasMore": True, "nextCursor": "cur_p2"},
                    },
                },
                "orchestration worker-list --run run_big --full --cursor cur_p2 --environment local --json": {
                    "ok": True,
                    "result": {
                        "workers": page2_workers,
                        "page": {"limit": 100, "total": 105, "hasMore": False, "nextCursor": None},
                    },
                },
                "orchestration task-list --run run_big --full --environment local --json": {
                    "ok": True,
                    "result": {"runId": "run_big", "tasks": tasks, "count": len(tasks)},
                },
            }
        )

        proc = self.run_view("workers", "--run", "run_big", "--task", "2026-12-25-demo")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["task"], "2026-12-25-demo")
        # 11 demo dispatches (exclude 93 other + 1 untagged root).
        self.assertEqual(data["dispatches"], 11)
        # 7 distinct endpointIncarnations (lead, tagged, shared[deduped], child, grandchild, fu, fu1-child).
        self.assertEqual(data["sessions"], 7)
        self.assertEqual(data["unreleased"], ["ctx_untagged_child"])
        self.assertEqual(data["superseded"], ["ctx_fu0", "ctx_fu1"])
        self.assertEqual(
            data["unowned"],
            [
                {"dispatchId": "ctx_null_orphan", "terminalState": None},
                {"dispatchId": "ctx_untagged_root", "terminalState": "retained"},
            ],
        )
        self.assertEqual(len(data["workers"]), 11)
        by_id = {w["dispatchId"]: w for w in data["workers"]}
        self.assertEqual(by_id["ctx_lead"]["title"], long_title)
        self.assertEqual(by_id["ctx_lead"]["agent"], "antigravity/gemini-4-neon")
        self.assertEqual(by_id["ctx_untagged_child"]["agent"], "claude/claude-opus-5-6")
        self.assertEqual(by_id["ctx_null_orphan"]["outcome"], "failed")
        self.assertIsNone(by_id["ctx_null_orphan"]["terminalState"])
        self.assertNotIn("ctx_other_000", by_id)
        self.assertNotIn("ctx_untagged_root", by_id)

    def test_workers_task_unreleased_states_run_current_and_cli_validation(self) -> None:
        states = ("active", "reclaimable", "retained", "release_pending", "release_unknown", "released")
        workers = [
            self._full_worker(
                f"ctx_{st}",
                f"task_{st}",
                terminal_state=st,
                resource={"id": f"wtr_{st}", "endpointIncarnation": f"inc_{st}", "originDispatchId": f"ctx_{st}"},
            )
            for st in states
        ]
        tasks = [{"id": f"task_{st}", "task_title": f"{st} [laima task=2026-12-26-s]", "parent_id": None} for st in states]
        self.write_fixtures(
            {
                "orchestration run-current --environment local --json": {"ok": True, "result": {"runId": "run_cur"}},
                "orchestration worker-list --run run_cur --full --environment local --json": {
                    "ok": True,
                    "result": {"workers": workers, "page": {"hasMore": False, "nextCursor": None}},
                },
                "orchestration task-list --run run_cur --full --environment local --json": {
                    "ok": True,
                    "result": {"runId": "run_cur", "tasks": tasks},
                },
            }
        )
        proc = self.run_view("workers", "--task", "2026-12-26-s")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["dispatches"], 6)
        self.assertEqual(data["sessions"], 6)
        self.assertEqual(
            data["unreleased"],
            ["ctx_active", "ctx_reclaimable", "ctx_retained", "ctx_release_pending", "ctx_release_unknown"],
        )
        self.assertEqual(data["superseded"], [])
        self.assertEqual(data["unowned"], [])

        # Missing active run when --run omitted -> exit 1.
        self.write_fixtures({"orchestration run-current --environment local --json": {"ok": True, "result": {"runId": None}}})
        no_run = self.run_view("workers", "--task", "2026-12-26-s")
        self.assertEqual(no_run.returncode, 1)
        self.assertIn("no active run", no_run.stderr)

        # Incompatible flags with --task -> exit 2.
        for bad in (("--cursor", "c1"), ("--limit", "10"), ("--terminal-state", "retained")):
            err = self.run_view("workers", "--run", "run_cur", "--task", "2026-12-26-s", *bad)
            self.assertEqual(err.returncode, 2, err.stderr)

    def test_workers_task_errors_on_empty_match_stalled_paging_and_blank_task(self) -> None:
        # 1. Empty --task= must fail with OrcaError instead of falling through to unfiltered worker-list.
        for blank in ("", "   "):
            with self.subTest(blank=blank):
                self.log.unlink(missing_ok=True)
                proc = self.run_view("workers", "--run", "run_err", f"--task={blank}")
                self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                self.assertIn("--task must be a non-empty task id", proc.stderr)
                self.assertEqual(self.calls(), [])

        # 2. No matching workers for a mistyped task id or wrong Run -> fail loudly naming run & unowned count.
        self.write_fixtures(
            {
                "orchestration worker-list --run run_err --full --environment local --json": {
                    "ok": True,
                    "result": {
                        "workers": [
                            self._full_worker(
                                "ctx_real",
                                "task_real",
                                terminal_state="retained",
                                resource={"id": "wtr_1", "endpointIncarnation": "inc_1", "originDispatchId": "ctx_real"},
                            ),
                            self._full_worker(
                                "ctx_stray",
                                "task_stray",
                                terminal_state="released",
                                resource={"id": "wtr_2", "endpointIncarnation": "inc_2", "originDispatchId": "ctx_stray"},
                            ),
                        ],
                        "page": {"hasMore": False, "nextCursor": None},
                    },
                },
                "orchestration task-list --run run_err --full --environment local --json": {
                    "ok": True,
                    "result": {
                        "runId": "run_err",
                        "tasks": [
                            {"id": "task_real", "task_title": "lead [laima task=2026-12-26-real]", "parent_id": None},
                            {"id": "task_stray", "task_title": "untagged-stray", "parent_id": None},
                        ],
                    },
                },
            }
        )
        miss = self.run_view("workers", "--run", "run_err", "--task", "2026-12-26-nosuch")
        self.assertEqual(miss.returncode, 1, miss.stdout + miss.stderr)
        self.assertIn("run_err", miss.stderr)
        self.assertIn("1 unowned", miss.stderr)

        # 3. Stalled pagination (hasMore=true with missing or repeated nextCursor) -> fail loudly.
        for label, fixtures in (
            (
                "missing-cursor",
                {
                    "orchestration worker-list --run run_stall --full --environment local --json": {
                        "ok": True,
                        "result": {"workers": [], "page": {"hasMore": True, "nextCursor": None}},
                    }
                },
            ),
            (
                "repeated-cursor",
                {
                    "orchestration worker-list --run run_stall --full --environment local --json": {
                        "ok": True,
                        "result": {"workers": [], "page": {"hasMore": True, "nextCursor": "cur_same"}},
                    },
                    "orchestration worker-list --run run_stall --full --cursor cur_same --environment local --json": {
                        "ok": True,
                        "result": {"workers": [], "page": {"hasMore": True, "nextCursor": "cur_same"}},
                    },
                },
            ),
        ):
            with self.subTest(stall=label):
                self.write_fixtures(fixtures)
                stalled = self.run_view("workers", "--run", "run_stall", "--task", "2026-12-26-any")
                self.assertEqual(stalled.returncode, 1, stalled.stdout + stalled.stderr)
                self.assertIn("pagination stalled", stalled.stderr)

    def test_workers_task_cross_task_session_reuse_prefers_latest_prior_owner(self) -> None:
        # Session starts on task A (ctx_a), is reused by tagged task B (ctx_b), then gets untagged follow-up ctx_b_fu.
        workers = [
            self._full_worker("ctx_a", "task_a", terminal_state=None, resource=None),
            self._full_worker("ctx_b", "task_b", terminal_state=None, resource=None),
            self._full_worker(
                "ctx_b_fu",
                "task_b_fu",
                terminal_state="released",
                resource={
                    "id": "wtr_shared",
                    "endpointIncarnation": "structured:inc-reused",
                    "originDispatchId": "ctx_a",
                    "ownerDispatchId": "ctx_b_fu",
                    "priorOwnerDispatchIds": ["ctx_a", "ctx_b"],
                },
            ),
            self._full_worker(
                "ctx_rel_orphan",
                "task_rel_orphan",
                terminal_state="released",
                resource={
                    "id": "wtr_rel_orphan",
                    "endpointIncarnation": "structured:inc-orphan-rel",
                    "originDispatchId": "ctx_rel_orphan",
                    "ownerDispatchId": "ctx_rel_orphan",
                    "priorOwnerDispatchIds": [],
                },
            ),
        ]
        tasks = [
            {"id": "task_a", "task_title": "lead-a [laima task=2026-12-26-task-a]", "parent_id": None},
            {"id": "task_b", "task_title": "lead-b [laima task=2026-12-26-task-b]", "parent_id": None},
            {"id": "task_b_fu", "task_title": "Follow-up: repair B", "parent_id": None},
            {"id": "task_rel_orphan", "task_title": "old-untagged", "parent_id": None},
        ]
        self.write_fixtures(
            {
                "orchestration worker-list --run run_reuse --full --environment local --json": {
                    "ok": True,
                    "result": {"workers": workers, "page": {"hasMore": False, "nextCursor": None}},
                },
                "orchestration task-list --run run_reuse --full --environment local --json": {
                    "ok": True,
                    "result": {"runId": "run_reuse", "tasks": tasks},
                },
            }
        )
        proc_b = self.run_view("workers", "--run", "run_reuse", "--task", "2026-12-26-task-b")
        self.assertEqual(proc_b.returncode, 0, proc_b.stderr)
        data_b = json.loads(proc_b.stdout)
        self.assertEqual(data_b["dispatches"], 2)
        self.assertEqual([w["dispatchId"] for w in data_b["workers"]], ["ctx_b", "ctx_b_fu"])
        self.assertEqual(data_b["superseded"], ["ctx_b"])
        # Already-released untagged root stays visible in unowned with its terminalState so callers can dismiss it.
        self.assertEqual(data_b["unowned"], [{"dispatchId": "ctx_rel_orphan", "terminalState": "released"}])

        proc_a = self.run_view("workers", "--run", "run_reuse", "--task", "2026-12-26-task-a")
        self.assertEqual(proc_a.returncode, 0, proc_a.stderr)
        data_a = json.loads(proc_a.stdout)
        self.assertEqual(data_a["dispatches"], 1)
        self.assertEqual([w["dispatchId"] for w in data_a["workers"]], ["ctx_a"])
        self.assertEqual(data_a["superseded"], ["ctx_a"])


if __name__ == "__main__":
    unittest.main()
