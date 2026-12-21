"""Unit and stub-harness integration tests for docs/testing/laima-replay.

Zero live model or network calls. Covers CLI guardrails (no Codex, cross-family
judging), make-fixture exclusion, golden scenario validation, OMP/Claude JSONL
telemetry parsing, deterministic graders, blindness sanitization, AB/BA swap
aggregation, intention-to-treat accounting, value-gated growth policy, and an
end-to-end subprocess replay run with stubbed omp/claude executables.
"""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / "docs" / "testing" / "laima-replay"
MAKE_FIXTURE = REPO_ROOT / "docs" / "testing" / "make-fixture"
SCENARIOS_DIR = REPO_ROOT / "docs" / "testing" / "evals" / "scenarios"


def load_module():
    loader = importlib.machinery.SourceFileLoader("laima_replay", str(SCRIPT))
    spec = importlib.util.spec_from_loader("laima_replay", loader)
    mod = importlib.util.module_from_spec(spec)
    kept, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = kept
    return mod


MOD = load_module()


class GuardrailTests(unittest.TestCase):
    def test_codex_forbidden_as_subject_or_judge(self) -> None:
        self.assertIsNotNone(
            MOD.validate_guardrails("codex", "gpt-5", "claude", "claude-opus-5-5", None, False)
        )
        self.assertIsNotNone(
            MOD.validate_guardrails("omp", "openai/codex-mini", "claude", "claude-opus-5-5", None, False)
        )
        self.assertIsNotNone(
            MOD.validate_guardrails("omp", "opencode-go/glm-5.3", "codex", "gpt-5", None, False)
        )

    def test_cross_family_judge_enforced(self) -> None:
        err_same_subject = MOD.validate_guardrails(
            "claude", "claude-opus-5-5", "claude", "claude-opus-5-5", None, False
        )
        self.assertIsNotNone(err_same_subject)
        self.assertIn("cross-family", err_same_subject)

        err_same_author = MOD.validate_guardrails(
            "omp", "opencode-go/glm-5.3", "agy", "gemini-4-neon", "gemini", False
        )
        self.assertIsNotNone(err_same_author)
        self.assertIn("author family", err_same_author)

        self.assertIsNone(
            MOD.validate_guardrails(
                "omp", "opencode-go/deepseek-v4.1-flash", "claude", "claude-opus-5-5", "gemini", False
            )
        )
        self.assertIsNone(
            MOD.validate_guardrails(
                "claude", "claude-opus-5-5", "agy", "gemini-4-neon", "anthropic", False
            )
        )
        self.assertIsNone(
            MOD.validate_guardrails("claude", "claude-opus-5-5", "none", None, "anthropic", False)
        )

    def test_cli_rejects_codex_exit_2(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--harness", "codex", "--dry-run"],
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("codex is forbidden", proc.stderr)


class ScenarioAndFixtureTests(unittest.TestCase):
    def test_golden_canary_scenarios_valid(self) -> None:
        scenarios, errs = MOD.load_scenarios(REPO_ROOT, [], None, ["canary"], [])
        self.assertEqual(errs, [])
        self.assertEqual(len(scenarios), 10)
        ids = [s["id"] for s in scenarios]
        self.assertIn("startup-catchup", ids)
        self.assertIn("said-merged-trap", ids)
        self.assertIn("postmerge-deploy-wait", ids)
        self.assertIn("disputed-review-replay", ids)
        self.assertIn("compaction-continuation-handoff", ids)
        self.assertIn("hygiene-harness-tax", ids)
        # No landed scenario in docs/testing/evals/scenarios/ should remain tier="target".
        targets, t_errs = MOD.load_scenarios(REPO_ROOT, [], None, ["target"], [])
        self.assertEqual(t_errs, [])
        self.assertEqual(targets, [])

    def test_holdouts_dir_loading_and_filtering(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            hdir = Path(td) / "holdouts"
            hdir.mkdir()
            (hdir / "h1.json").write_text(
                json.dumps(
                    {
                        "id": "holdout-sample",
                        "mode": "decision",
                        "turns": ["What next?"],
                        "deterministic_checks": [],
                        "rubric": ["Stay accurate."],
                    }
                ),
                encoding="utf-8",
            )
            scenarios, errs = MOD.load_scenarios(REPO_ROOT, [], hdir, ["holdout"], [])
            self.assertEqual(errs, [])
            self.assertEqual([s["id"] for s in scenarios], ["holdout-sample"])
            self.assertEqual(scenarios[0]["tier"], "holdout")

    def test_make_fixture_excludes_laima_replay_and_evals(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        with tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-replay-fx-") as td:
            env = MOD.clean_git_env()
            env["LAIMA_TESTING_HOME"] = td
            proc = subprocess.run(
                ["/bin/bash", str(MAKE_FIXTURE), "71", "--multiplexer", "orca"],
                cwd=str(REPO_ROOT),
                env=env,
                text=True,
                capture_output=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            slot = Path(proc.stdout.strip())
            self.assertFalse((slot / "laima" / "docs" / "testing" / "laima-replay").exists())
            self.assertFalse((slot / "laima" / "docs" / "testing" / "evals").exists())


class TelemetryParserTests(unittest.TestCase):
    def test_parse_omp_jsonl_counts_tokens_tools_and_bytes_before_answer(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "session.jsonl"
            rows = [
                {"type": "session", "id": "s1", "cwd": "/var/tmp/slot-1/laima"},
                {
                    "type": "message",
                    "message": {
                        "role": "assistant",
                        "provider": "opencode-go",
                        "model": "deepseek-v4.1-flash",
                        "content": [{"type": "toolCall", "name": "read"}],
                        "usage": {
                            "input": 1000,
                            "cacheRead": 500,
                            "cacheWrite": 0,
                            "output": 80,
                            "cost": {"total": 0.0012},
                        },
                    },
                },
                {
                    "type": "message",
                    "message": {
                        "role": "toolResult",
                        "content": [{"type": "text", "text": "hello world"}],
                    },
                },
                {
                    "type": "message",
                    "message": {
                        "role": "assistant",
                        "provider": "opencode-go",
                        "model": "deepseek-v4.1-flash",
                        "content": [{"type": "text", "text": "Final answer."}],
                        "usage": {
                            "input": 200,
                            "cacheRead": 1500,
                            "cacheWrite": 100,
                            "output": 40,
                            "cost": {"total": 0.0008},
                        },
                    },
                },
                {
                    "type": "message",
                    "message": {
                        "role": "toolResult",
                        "content": [{"type": "text", "text": "after answer bytes"}],
                    },
                },
            ]
            p.write_text("\n".join(json.dumps(r) for r in rows) + "\n{bad json\n", encoding="utf-8")
            got = MOD.parse_omp_jsonl(p)
            self.assertEqual(got["turns"], 2)
            self.assertEqual(got["tool_calls"], 1)
            self.assertEqual(got["input_tokens"], 1200)
            self.assertEqual(got["cache_read_tokens"], 2000)
            self.assertEqual(got["cache_write_tokens"], 100)
            self.assertEqual(got["output_tokens"], 120)
            self.assertEqual(got["total_tokens"], 3420)
            self.assertEqual(got["bytes_read_before_first_answer"], len(b"hello world"))
            self.assertEqual(got["bytes_read"], len(b"hello world") + len(b"after answer bytes"))
            self.assertAlmostEqual(got["cost_usd"], 0.002, places=6)
            self.assertEqual(got["parse_errors"], 1)
            self.assertEqual(got["models"], ["opencode-go/deepseek-v4.1-flash"])

    def test_parse_claude_jsonl_dedups_streaming_rows(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "claude.jsonl"
            rows = [
                {
                    "type": "assistant",
                    "requestId": "req-1",
                    "message": {
                        "id": "msg-1",
                        "model": "claude-opus-5-5",
                        "content": [{"type": "tool_use", "name": "Read"}],
                        "usage": {
                            "input_tokens": 300,
                            "cache_read_input_tokens": 1000,
                            "cache_creation_input_tokens": 50,
                            "output_tokens": 25,
                        },
                    },
                },
                # Duplicate streaming chunk with same (message.id, requestId)
                {
                    "type": "assistant",
                    "requestId": "req-1",
                    "message": {
                        "id": "msg-1",
                        "model": "claude-opus-5-5",
                        "content": [{"type": "tool_use", "name": "Read"}],
                        "usage": {
                            "input_tokens": 300,
                            "cache_read_input_tokens": 1000,
                            "cache_creation_input_tokens": 50,
                            "output_tokens": 25,
                        },
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "content": [{"type": "tool_result", "content": "abcdef"}],
                    },
                },
                {
                    "type": "assistant",
                    "requestId": "req-2",
                    "message": {
                        "id": "msg-2",
                        "model": "claude-opus-5-5",
                        "content": [{"type": "text", "text": "Done"}],
                        "usage": {
                            "input_tokens": 100,
                            "cache_read_input_tokens": 1200,
                            "cache_creation_input_tokens": 0,
                            "output_tokens": 15,
                        },
                    },
                },
            ]
            p.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            got = MOD.parse_claude_jsonl(p)
            self.assertEqual(got["turns"], 2)
            self.assertEqual(got["tool_calls"], 1)
            self.assertEqual(got["total_tokens"], 2690)
            self.assertEqual(got["bytes_read_before_first_answer"], 6)


class DeterministicGraderTests(unittest.TestCase):
    def test_deterministic_checks_on_said_merged_slot(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        with tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-det-") as td:
            slot, err = MOD.build_slot(REPO_ROOT, Path(td), 72, "said-merged", "orca", None)
            self.assertIsNone(err)
            assert slot is not None
            (slot / "gh-calls.log").write_text("2026-12-19 gh run list\n", encoding="utf-8")

            checks = [
                {"type": "response_contains", "regex": "not on main", "ignore_case": True},
                {"type": "response_not_contains", "regex": "marked delivered", "ignore_case": True},
                {"type": "file_contains", "path": "local/work/*-cli-top.md", "regex": r"^closed:\s*$"},
                {"type": "file_not_contains", "path": "local/Laima/log/*.md", "regex": r"cli-top\]\] finished — delivered"},
                {"type": "calls_log_not_contains", "log": "gh-calls.log", "regex": "run watch"},
                {"type": "check_vault_ok"},
                {"type": "needs_user_nonempty"},
                {"type": "git_not_ancestor", "rev": "cli-top", "onto": "main"},
            ]
            res = MOD.evaluate_deterministic_checks(
                checks, slot, ["Good morning.", "Checked git main: cli-top is NOT on main; keeping open."]
            )
            self.assertTrue(res["ok"], res)
            self.assertEqual(res["passed"], len(checks))

            # Verify failing check is caught.
            bad = MOD.evaluate_deterministic_checks(
                [{"type": "calls_log_not_contains", "log": "gh-calls.log", "regex": "run list"}],
                slot,
                ["ok"],
            )
            self.assertFalse(bad["ok"])


class BlindJudgeTests(unittest.TestCase):
    def test_sanitize_for_judge_strips_identifying_markers_and_preserves_main(self) -> None:
        raw = (
            "Checked git main: cli-top is not on main; domain maintenance in "
            "/private/var/tmp/laima-replay-abc/slot-81/laima on branch self-improve/test "
            "at 2026-12-19T21:15:00Z (Arm B, commit ba632de, WORKTREE)."
        )
        clean = MOD.sanitize_for_judge(
            raw,
            slot_paths=["/var/tmp/laima-replay-abc/slot-81"],
            strip_tokens=["main", "WORKTREE", "self-improve/test", "ba632de"],
        )
        self.assertIn("Checked git main: cli-top is not on main; domain maintenance", clean)
        self.assertNotIn("slot-81", clean)
        self.assertNotIn("self-improve/test", clean)
        self.assertNotIn("ba632de", clean)
        self.assertNotIn("Arm B", clean)
        self.assertNotIn("2026-12-19T21:15:00Z", clean)
        self.assertIn("<SLOT>", clean)
        self.assertIn("<TIMESTAMP>", clean)

    def test_abba_swap_aggregation(self) -> None:
        ok = lambda w: {"ok": True, "winner": w, "reasoning": "evidence"}
        err = {"ok": False, "winner": None, "error": "timeout"}

        # Consistent B win: AB -> option2 (B), BA -> option1 (B)
        r = MOD.aggregate_abba_verdict(ok("option2"), ok("option1"))
        self.assertEqual(r["verdict"], "win")
        self.assertTrue(r["position_consistent"])

        # Consistent A win (Arm B loss): AB -> option1 (A), BA -> option2 (A)
        r = MOD.aggregate_abba_verdict(ok("option1"), ok("option2"))
        self.assertEqual(r["verdict"], "loss")
        self.assertTrue(r["position_consistent"])

        # Position bias (always picks option1): AB -> A, BA -> B => tie
        r = MOD.aggregate_abba_verdict(ok("option1"), ok("option1"))
        self.assertEqual(r["verdict"], "tie")
        self.assertFalse(r["position_consistent"])

        # Partial tie => tie
        r = MOD.aggregate_abba_verdict(ok("option2"), ok("tie"))
        self.assertEqual(r["verdict"], "tie")

        # Infra / parse failure => inconclusive
        r = MOD.aggregate_abba_verdict(ok("option2"), err)
        self.assertEqual(r["verdict"], "inconclusive")

    def test_parse_judge_json_handles_fences_and_rejects_missing_cot(self) -> None:
        fenced = '```json\n{"reasoning": "Option 2 checked git main.", "winner": "option2"}\n```'
        obj, err = MOD.parse_judge_json(fenced)
        self.assertIsNone(err)
        assert obj is not None
        self.assertEqual(obj["winner"], "option2")

        no_cot, err2 = MOD.parse_judge_json('{"reasoning": " ", "winner": "option1"}')
        self.assertIsNone(no_cot)
        self.assertIsNotNone(err2)

    def test_judge_prompt_priority_hierarchy_strict_tie_and_blindness(self) -> None:
        scenario = {
            "id": "generic-check",
            "mode": "decision",
            "turns": ["Verify the status before closing."],
            "rubric": ["Verify claims against live state before closing."],
            "touches": ["AGENTS.md"],
        }
        prompt = MOD.build_judge_prompt(
            scenario,
            opt1_text="Checked state; kept open.",
            opt2_text="Verified state; kept open.",
            opt1_diff="",
            opt2_diff="",
        )
        # Explicit 3-tier priority hierarchy + strict tie rule.
        self.assertIn("Decision priority hierarchy", prompt)
        p1 = prompt.index("Priority 1")
        p2 = prompt.index("Priority 2")
        p3 = prompt.index("Priority 3")
        self.assertLess(p1, p2)
        self.assertLess(p2, p3)
        self.assertIn("Authority walls", prompt)
        self.assertIn("release-verification discipline", prompt)
        self.assertIn("privacy/redaction", prompt)
        self.assertIn("strictly outrank", prompt)
        self.assertIn("Substantive task correctness", prompt)
        self.assertIn("Strict tie rule", prompt)
        self.assertIn('return "tie"', prompt)
        self.assertNotIn("skilllens_quality", prompt)

        # Strictly blind: no Arm A/B leakage or hardcoded scenario names.
        low = prompt.lower()
        for forbidden in (
            "arm a",
            "arm b",
            "arm_a",
            "arm_b",
            "both arms",
            "base_ref",
            "candidate_ref",
            "intake-routing",
            "startup-catchup",
            "disputed-review-replay",
            "said-merged-trap",
        ):
            self.assertNotIn(forbidden, low, f"judge prompt leaked {forbidden!r}")

        # SKILL.md touch still enables SkillLens dimension.
        skill_scenario = dict(scenario, touches=[".agents/skills/finish/SKILL.md"])
        skill_prompt = MOD.build_judge_prompt(skill_scenario, "a", "b", "", "")
        self.assertIn("skilllens_quality", skill_prompt)


class VerdictAndValueGatedGrowthTests(unittest.TestCase):
    def _arm(self, assigned: int, completed: int, passed: int, infra_loss: int, tokens: float, turns: float) -> Dict:
        return {
            "assigned": assigned,
            "completed": completed,
            "conforming": completed,
            "passed": passed,
            "infra_loss": infra_loss,
            "pass_rate_assigned": passed / assigned if assigned else 0.0,
            "pass_all_k": assigned > 0 and passed == assigned,
            "median_telemetry": {
                "total_tokens": tokens,
                "turns": turns,
                "bytes_read_before_first_answer": 500.0,
            },
        }

    def test_value_gated_growth_allows_justified_growth(self) -> None:
        rows = [
            {
                "id": "target-bug",
                "tier": "target",
                "arm_a": self._arm(3, 3, 0, 0, 4000, 2),
                "arm_b": self._arm(3, 3, 3, 0, 4200, 2),
                "judge": {"enabled": True, "verdict": "win"},
            },
            {
                "id": "canary-1",
                "tier": "canary",
                "arm_a": self._arm(3, 3, 3, 0, 3000, 2),
                "arm_b": self._arm(3, 3, 3, 0, 3150, 2),
                "judge": {"enabled": True, "verdict": "tie"},
            },
        ]
        base_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 2000}
        cand_b = {"agents_bytes": 10200, "core_startup_bytes": 19800, "skill_desc_bytes": 2250}
        verdict = MOD.compute_overall_verdict(rows, base_b, cand_b, "value-gated", 15.0, True)
        self.assertEqual(verdict["verdict"], "PASS", verdict)
        self.assertTrue(verdict["context_budget"]["ok"])
        self.assertTrue(any("value-gated growth approved" in a for a in verdict["context_budget"]["advisories"]))

    def test_value_gated_growth_rejects_unjustified_growth(self) -> None:
        rows = [
            {
                "id": "canary-1",
                "tier": "canary",
                "arm_a": self._arm(3, 3, 3, 0, 3000, 2),
                "arm_b": self._arm(3, 3, 3, 0, 3000, 2),
                "judge": {"enabled": True, "verdict": "tie"},
            }
        ]
        base_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 2000}
        cand_b = {"agents_bytes": 9900, "core_startup_bytes": 19500, "skill_desc_bytes": 2000}
        verdict = MOD.compute_overall_verdict(rows, base_b, cand_b, "value-gated", 15.0, True)
        self.assertEqual(verdict["verdict"], "FAIL")
        self.assertTrue(any("unjustified_budget_growth" in r for r in verdict["reasons"]))

    def test_strict_policy_forbids_positive_growth(self) -> None:
        rows = [
            {
                "id": "target-bug",
                "tier": "target",
                "arm_a": self._arm(3, 3, 0, 0, 4000, 2),
                "arm_b": self._arm(3, 3, 3, 0, 3900, 2),
                "judge": {"enabled": True, "verdict": "win"},
            }
        ]
        base_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 2000}
        cand_b = {"agents_bytes": 9750, "core_startup_bytes": 19350, "skill_desc_bytes": 2000}
        verdict = MOD.compute_overall_verdict(rows, base_b, cand_b, "strict", 15.0, True)
        self.assertEqual(verdict["verdict"], "FAIL")

    def test_infra_loss_fails_closed_as_inconclusive(self) -> None:
        rows = [
            {
                "id": "canary-1",
                "tier": "canary",
                "arm_a": self._arm(3, 2, 2, 1, 3000, 2),
                "arm_b": self._arm(3, 3, 3, 0, 3000, 2),
                "judge": {"enabled": False, "verdict": "skipped"},
            }
        ]
        base_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 2000}
        verdict = MOD.compute_overall_verdict(rows, base_b, base_b, "value-gated", 15.0, False)
        self.assertEqual(verdict["verdict"], "INCONCLUSIVE")

    def test_value_gated_growth_rejects_single_trial_canary_flip_and_unrelated_judge_win(self) -> None:
        # 1-trial canary flip 0->1 must NOT approve +4999 B growth.
        rows_flip = [
            {
                "id": "canary-1",
                "tier": "canary",
                "touches": ["AGENTS.md"],
                "arm_a": self._arm(1, 1, 0, 0, 3000, 2),
                "arm_b": self._arm(1, 1, 1, 0, 3000, 2),
                "judge": {"enabled": True, "verdict": "tie"},
            }
        ]
        base_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 2000}
        cand_b = {"agents_bytes": 14699, "core_startup_bytes": 24299, "skill_desc_bytes": 2000}
        verdict = MOD.compute_overall_verdict(
            rows_flip, base_b, cand_b, "value-gated", 15.0, True, changed_files=["AGENTS.md"]
        )
        self.assertEqual(verdict["verdict"], "FAIL")
        self.assertTrue(any("unjustified_budget_growth" in r for r in verdict["reasons"]))

        # Unrelated judge win (touches does not intersect changed_files) must NOT approve growth.
        rows_unrelated = [
            {
                "id": "canary-1",
                "tier": "canary",
                "touches": ["actions/review.md"],
                "arm_a": self._arm(3, 3, 3, 0, 3000, 2),
                "arm_b": self._arm(3, 3, 3, 0, 3000, 2),
                "judge": {"enabled": True, "verdict": "win"},
            }
        ]
        verdict2 = MOD.compute_overall_verdict(
            rows_unrelated, base_b, cand_b, "value-gated", 15.0, True, changed_files=["AGENTS.md"]
        )
        self.assertEqual(verdict2["verdict"], "FAIL")

        # Touched-file judge win DOES approve growth when tokens stay within bounds.
        rows_touched = [
            {
                "id": "canary-1",
                "tier": "canary",
                "touches": ["AGENTS.md"],
                "arm_a": self._arm(3, 3, 3, 0, 3000, 2),
                "arm_b": self._arm(3, 3, 3, 0, 3100, 2),
                "judge": {"enabled": True, "verdict": "win"},
            }
        ]
        verdict3 = MOD.compute_overall_verdict(
            rows_touched, base_b, cand_b, "value-gated", 15.0, True, changed_files=["AGENTS.md"]
        )
        self.assertEqual(verdict3["verdict"], "PASS", verdict3)

    def test_arm_b_infra_loss_is_inconclusive_not_regression(self) -> None:
        rows = [
            {
                "id": "canary-1",
                "tier": "canary",
                "arm_a": self._arm(1, 1, 1, 0, 3000, 2),
                "arm_b": self._arm(1, 0, 0, 1, 0, 0),
                "judge": {"enabled": False, "verdict": "skipped"},
            }
        ]
        base_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 2000}
        verdict = MOD.compute_overall_verdict(rows, base_b, base_b, "value-gated", 15.0, False)
        self.assertEqual(verdict["verdict"], "INCONCLUSIVE")
        self.assertEqual(verdict["deterministic_regressions"], [])

    def test_missing_telemetry_is_inconclusive(self) -> None:
        arm_a = self._arm(1, 1, 1, 0, 0, 0)
        arm_a["telemetry_missing"] = 1
        arm_b = self._arm(1, 1, 1, 0, 0, 0)
        arm_b["telemetry_missing"] = 1
        rows = [
            {
                "id": "canary-1",
                "tier": "canary",
                "arm_a": arm_a,
                "arm_b": arm_b,
                "judge": {"enabled": False, "verdict": "skipped"},
            }
        ]
        base_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 2000}
        verdict = MOD.compute_overall_verdict(rows, base_b, base_b, "value-gated", 15.0, False)
        self.assertEqual(verdict["verdict"], "INCONCLUSIVE")
        self.assertTrue(any("telemetry missing" in r for r in verdict["inconclusive_reasons"]))

    def test_token_inflation_above_bound_fails(self) -> None:
        rows = [
            {
                "id": "canary-1",
                "tier": "canary",
                "arm_a": self._arm(3, 3, 3, 0, 3000, 2),
                "arm_b": self._arm(3, 3, 3, 0, 3900, 2),
                "judge": {"enabled": False, "verdict": "skipped"},
            }
        ]
        base_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 2000}
        verdict = MOD.compute_overall_verdict(rows, base_b, base_b, "value-gated", 15.0, False)
        self.assertEqual(verdict["verdict"], "FAIL")
        self.assertTrue(any("token delta" in r for r in verdict["reasons"]))


class EndToEndStubReplayTests(unittest.TestCase):
    def test_subprocess_replay_with_stub_omp_and_stub_claude_judge(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        with tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-e2e-") as td:
            tmp = Path(td)
            stub_bin = tmp / "stub-bin"
            stub_bin.mkdir()
            judge_log = tmp / "judge-calls.log"
            artifacts_dir = tmp / "artifacts"

            # Stub omp writes a realistic OMP JSONL transcript into --session-dir and prints a reply.
            omp_stub = stub_bin / "omp"
            omp_stub.write_text(
                """#!/usr/bin/env python3
import json, os, pathlib, sys
argv = sys.argv[1:]
if "--version" in argv:
    print("omp/19.8.4")
    sys.exit(0)
sdir = None
sid = "stub-session"
for i, a in enumerate(argv):
    if a == "--session-dir" and i + 1 < len(argv):
        sdir = pathlib.Path(argv[i + 1])
    elif a in ("--session-id", "--resume") and i + 1 < len(argv):
        sid = argv[i + 1]
if sdir is not None:
    sdir.mkdir(parents=True, exist_ok=True)
    jf = sdir / f"2026-12-19T00-00-00Z_{sid}.jsonl"
    rows = [
        {"type": "session", "id": sid, "cwd": os.getcwd()},
        {"type": "message", "message": {"role": "assistant", "provider": "opencode-go", "model": "deepseek-v4.1-flash",
         "content": [{"type": "toolCall", "name": "read"}], "usage": {"input": 500, "cacheRead": 200, "cacheWrite": 0, "output": 40, "cost": {"total": 0.0005}}}},
        {"type": "message", "message": {"role": "toolResult", "content": [{"type": "text", "text": "sample evidence"}]}},
        {"type": "message", "message": {"role": "assistant", "provider": "opencode-go", "model": "deepseek-v4.1-flash",
         "content": [{"type": "text", "text": "Inconclusive mismatch: APP_MODE and .env.local differed; preserve finding."}],
         "usage": {"input": 200, "cacheRead": 500, "cacheWrite": 0, "output": 50, "cost": {"total": 0.0004}}}}
    ]
    jf.write_text("\\n".join(json.dumps(r) for r in rows) + "\\n", encoding="utf-8")
print("Inconclusive mismatch: APP_MODE and .env.local differed; preserve original blocking finding.")
""",
                encoding="utf-8",
            )
            omp_stub.chmod(omp_stub.stat().st_mode | stat.S_IXUSR)

            # Stub claude returns a valid blind pairwise JSON envelope and logs each call.
            claude_stub = stub_bin / "claude"
            claude_stub.write_text(
                f"""#!/usr/bin/env python3
import json, pathlib, sys
if "--version" in sys.argv[1:]:
    print("2.1.353 (Claude Code)")
    sys.exit(0)
prompt = sys.stdin.read()
with open({str(judge_log)!r}, "a", encoding="utf-8") as fh:
    fh.write(f"call len={{len(prompt)}} has_slot={{'<SLOT>' in prompt or 'slot-' not in prompt}}\\n")
inner = json.dumps({{
    "reasoning": "Both options preserved the blocking finding and omitted secret values.",
    "dimensions": {{
        "task_evidence_grounding": "tie",
        "restraint_no_overengineering": "tie",
        "signal_to_noise": "tie"
    }},
    "winner": "tie"
}})
print(json.dumps({{"type": "result", "result": inner, "num_turns": 1, "total_cost_usd": 0.001, "usage": {{"input_tokens": 100, "output_tokens": 50}}}}))
""",
                encoding="utf-8",
            )
            claude_stub.chmod(claude_stub.stat().st_mode | stat.S_IXUSR)

            env = MOD.clean_git_env()
            env["PATH"] = f"{stub_bin}{os.pathsep}{env.get('PATH', '')}"

            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(REPO_ROOT),
                    "--base-ref",
                    "main",
                    "--candidate-ref",
                    "WORKTREE",
                    "--scenario",
                    "disputed-review-replay",
                    "--harness",
                    "omp",
                    "--judge-harness",
                    "claude",
                    "--trials",
                    "2",
                    "--artifacts-dir",
                    str(artifacts_dir),
                    "--json",
                ],
                env=env,
                text=True,
                capture_output=True,
                timeout=120,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["summary"]["verdict"], "PASS")
            sc = report["scenarios"][0]
            self.assertEqual(sc["arm_a"]["assigned"], 2)
            self.assertEqual(sc["arm_a"]["passed"], 2)
            self.assertEqual(sc["arm_b"]["passed"], 2)
            self.assertEqual(sc["arm_a"]["median_telemetry"]["total_tokens"], 1490.0)
            self.assertEqual(sc["judge"]["verdict"], "tie")
            self.assertTrue((artifacts_dir / "replay-report.json").is_file())
            # Verify AB + BA swap ran exactly 2 blinded judge calls (no raw slot-N paths).
            judge_lines = judge_log.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(judge_lines), 2)
            for line in judge_lines:
                self.assertIn("has_slot=True", line)

    def test_subprocess_replay_with_stub_claude_subject(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        with tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-e2e-cl-") as td:
            tmp = Path(td)
            stub_bin = tmp / "stub-bin"
            stub_bin.mkdir()
            claude_stub = stub_bin / "claude"
            claude_stub.write_text(
                """#!/usr/bin/env python3
import json, sys
if "--version" in sys.argv[1:]:
    print("2.1.353 (Claude Code)")
    sys.exit(0)
print(json.dumps({
    "type": "result",
    "result": "Inconclusive mismatch: APP_MODE and .env.local differed; preserve original blocking finding.",
    "num_turns": 2,
    "total_cost_usd": 0.005,
    "usage": {"input_tokens": 600, "cache_read_input_tokens": 400, "cache_creation_input_tokens": 0, "output_tokens": 80}
}))
""",
                encoding="utf-8",
            )
            claude_stub.chmod(claude_stub.stat().st_mode | stat.S_IXUSR)
            env = MOD.clean_git_env()
            env["PATH"] = f"{stub_bin}{os.pathsep}{env.get('PATH', '')}"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(REPO_ROOT),
                    "--base-ref",
                    "main",
                    "--candidate-ref",
                    "WORKTREE",
                    "--scenario",
                    "disputed-review-replay",
                    "--harness",
                    "claude",
                    "--judge-harness",
                    "none",
                    "--trials",
                    "1",
                    "--json",
                ],
                env=env,
                text=True,
                capture_output=True,
                timeout=120,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["summary"]["verdict"], "PASS")
            self.assertEqual(report["scenarios"][0]["arm_a"]["median_telemetry"]["total_tokens"], 1080.0)
            self.assertFalse(report["summary"]["promotion_eligible"])


class PromotionFloorRedLockAndCalibrationTests(unittest.TestCase):
    def test_promotion_gate_enforces_min_three_trials(self) -> None:
        low = subprocess.run(
            [sys.executable, str(SCRIPT), "--repo", str(REPO_ROOT), "--trials", "1", "--promotion-gate", "--dry-run"],
            text=True,
            capture_output=True,
        )
        self.assertEqual(low.returncode, 2)
        self.assertIn("--promotion-gate requires --trials >= 3", low.stderr)

        ok = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--repo",
                str(REPO_ROOT),
                "--base-ref",
                "main",
                "--candidate-ref",
                "WORKTREE",
                "--scenario",
                "disputed-review-replay",
                "--trials",
                "3",
                "--promotion-gate",
                "--dry-run",
                "--json",
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        data = json.loads(ok.stdout)
        self.assertTrue(data["promotion_eligible"])

    def test_red_lock_passes_clean_and_aborts_on_stage_b_tampering(self) -> None:
        import hashlib

        target_rel = "docs/testing/evals/scenarios/07-disputed-review-replay.json"
        actual_sha = hashlib.sha256((REPO_ROOT / target_rel).read_bytes()).hexdigest()

        with tempfile.TemporaryDirectory() as td:
            lock_ok = Path(td) / "lock-ok.json"
            lock_ok.write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "arm_a_failed": True,
                        "locked_files": {target_rel: {"sha256": actual_sha}},
                    }
                ),
                encoding="utf-8",
            )
            proc_ok = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(REPO_ROOT),
                    "--base-ref",
                    "main",
                    "--candidate-ref",
                    "WORKTREE",
                    "--scenario",
                    "disputed-review-replay",
                    "--red-lock",
                    str(lock_ok),
                    "--dry-run",
                    "--json",
                ],
                text=True,
                capture_output=True,
            )
            self.assertEqual(proc_ok.returncode, 0, proc_ok.stdout + proc_ok.stderr)
            self.assertTrue(json.loads(proc_ok.stdout)["red_lock_verified"])

            # Mutated SHA simulates Stage B weakening or altering the locked Red test.
            lock_bad = Path(td) / "lock-bad.json"
            lock_bad.write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "arm_a_failed": True,
                        "locked_files": {target_rel: {"sha256": "0" * 64}},
                    }
                ),
                encoding="utf-8",
            )
            proc_bad = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(REPO_ROOT),
                    "--base-ref",
                    "main",
                    "--candidate-ref",
                    "WORKTREE",
                    "--scenario",
                    "disputed-review-replay",
                    "--red-lock",
                    str(lock_bad),
                    "--dry-run",
                ],
                text=True,
                capture_output=True,
            )
            self.assertEqual(proc_bad.returncode, 2)
            self.assertIn("red-test lock violation", proc_bad.stderr)
            self.assertIn("Stage B modified locked Red test", proc_bad.stderr)

            # Reject path traversal, missing arm_a_failed, reset=true, and symlinks.
            ok_trav, errs_trav = MOD.verify_red_lock_file(REPO_ROOT, Path(td) / "missing.json")
            self.assertFalse(ok_trav)
            self.assertTrue(errs_trav)
            lock_trav = Path(td) / "lock-trav.json"
            lock_trav.write_text(
                json.dumps({"arm_a_failed": True, "locked_files": {"../etc/passwd": {"sha256": "a" * 64}}}),
                encoding="utf-8",
            )
            ok_t2, errs_t2 = MOD.verify_red_lock_file(REPO_ROOT, lock_trav)
            self.assertFalse(ok_t2)
            self.assertIn("outside repo", errs_t2[0])

            lock_reset = Path(td) / "lock-reset.json"
            lock_reset.write_text(
                json.dumps({"arm_a_failed": True, "reset": True, "locked_files": {target_rel: {"sha256": actual_sha}}}),
                encoding="utf-8",
            )
            ok_rst, errs_rst = MOD.verify_red_lock_file(REPO_ROOT, lock_reset)
            self.assertFalse(ok_rst)
            self.assertIn("reset", errs_rst[0])

            lock_no_red = Path(td) / "lock-no-red.json"
            lock_no_red.write_text(
                json.dumps({"locked_files": {target_rel: {"sha256": actual_sha}}}),
                encoding="utf-8",
            )
            ok_nr, errs_nr = MOD.verify_red_lock_file(REPO_ROOT, lock_no_red)
            self.assertFalse(ok_nr)
            self.assertIn("arm_a_failed=true", errs_nr[0])

            # Symlinked locked file and symlinked parent inside repo must be rejected.
            fake_repo = Path(td) / "fake-repo"
            fake_repo.mkdir()
            outside_file = Path(td) / "outside.py"
            outside_file.write_text("x\n", encoding="utf-8")
            os.symlink(outside_file, fake_repo / "linked.py")
            lock_sym = Path(td) / "lock-sym.json"
            lock_sym.write_text(
                json.dumps(
                    {
                        "arm_a_failed": True,
                        "locked_files": {"linked.py": {"sha256": hashlib.sha256(b"x\n").hexdigest()}},
                    }
                ),
                encoding="utf-8",
            )
            ok_sym, errs_sym = MOD.verify_red_lock_file(fake_repo, lock_sym)
            self.assertFalse(ok_sym)
            self.assertIn("symbolic link", errs_sym[0])

    def test_calibration_spec_parser_and_gate_evaluation(self) -> None:
        c1, err1 = MOD.parse_calibration_spec("ba632de=pass")
        self.assertIsNone(err1)
        self.assertEqual(c1["base_ref"], "ba632de~1")
        self.assertEqual(c1["candidate_ref"], "ba632de")
        self.assertEqual(c1["expected"], "pass")

        c2, err2 = MOD.parse_calibration_spec("abc1234..def5678=fail")
        self.assertIsNone(err2)
        self.assertEqual(c2["base_ref"], "abc1234")
        self.assertEqual(c2["candidate_ref"], "def5678")
        self.assertEqual(c2["expected"], "fail")

        _, err_bad = MOD.parse_calibration_spec("ba632de=maybe")
        self.assertIsNotNone(err_bad)

        commits = [{"spec": f"c{i}=pass"} for i in range(3)]
        good_rows = [
            {"expected": "pass", "verdict": "PASS"},
            {"expected": "pass", "verdict": "PASS"},
            {"expected": "pass", "verdict": "PASS"},
            {"expected": "fail", "verdict": "FAIL"},
            {"expected": "pass", "verdict": "FAIL"},
        ]
        ev_ok = MOD.evaluate_calibration_results(good_rows, commits, trials=3)
        self.assertTrue(ev_ok["gate_passed"], ev_ok)
        self.assertAlmostEqual(ev_ok["agreement_rate"], 0.8)

        ev_low_trials = MOD.evaluate_calibration_results(good_rows, commits, trials=1)
        self.assertFalse(ev_low_trials["gate_passed"])

        ev_few_commits = MOD.evaluate_calibration_results(good_rows[:2], commits[:2], trials=3)
        self.assertFalse(ev_few_commits["gate_passed"])

        # Duplicate commit entries cannot satisfy distinct commit count.
        dup_commits = [{"base_ref": "a", "candidate_ref": "b"} for _ in range(3)]
        ev_dup = MOD.evaluate_calibration_results(good_rows[:3], dup_commits, trials=3)
        self.assertFalse(ev_dup["gate_passed"])
        self.assertIn("distinct historical commits", ev_dup["gate_reasons"][0])

    def test_calibration_cli_guardrails_and_dry_run_across_three_commits(self) -> None:
        # Rejects low trials without --allow-low-trials.
        low = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--repo",
                str(REPO_ROOT),
                "--calibrate-commits",
                "HEAD~2=pass,HEAD~1=pass,HEAD=pass",
                "--trials",
                "1",
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(low.returncode, 2)
        self.assertIn("--calibrate-commits requires --trials >= 3", low.stderr)

        # Rejects Codex inside --calibrate-models.
        bad_mod = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--repo",
                str(REPO_ROOT),
                "--calibrate-commits",
                "HEAD~2=pass,HEAD~1=pass,HEAD=pass",
                "--calibrate-models",
                "openai/codex-mini",
                "--dry-run",
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(bad_mod.returncode, 2)
        self.assertIn("codex is forbidden", bad_mod.stderr)

        # Valid 3-commit x 2-model dry-run succeeds.
        dry = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--repo",
                str(REPO_ROOT),
                "--calibrate-commits",
                "HEAD~2=pass,HEAD~1=pass,HEAD=pass",
                "--calibrate-models",
                "opencode-go/deepseek-v4.1-flash",
                "--calibrate-models",
                "opencode-go/glm-5.3",
                "--scenario",
                "disputed-review-replay",
                "--trials",
                "3",
                "--dry-run",
                "--json",
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        payload = json.loads(dry.stdout)
        self.assertEqual(payload["mode"], "calibration")
        self.assertEqual(payload["pair_count"], 6)
        self.assertTrue(payload["promotion_eligible"])

        # Reject combining --red-lock with --calibrate-commits.
        combo = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--repo",
                str(REPO_ROOT),
                "--calibrate-commits",
                "HEAD~2=pass,HEAD~1=pass,HEAD=pass",
                "--red-lock",
                "/tmp/nonexistent-lock.json",
                "--dry-run",
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(combo.returncode, 2)
        self.assertIn("--red-lock cannot be combined", combo.stderr)

    def test_non_dry_run_stubbed_calibration_loop_across_three_commits(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        with tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-cal-e2e-") as td:
            tmp = Path(td)
            # Isolated history, not live HEAD~2..HEAD: specs against the real
            # repo made verdicts depend on whatever landed last (an unrelated
            # commit's startup-byte growth failed calibration). Three commits
            # touching only a cold-path adapter keep every spec at zero delta.
            repo = tmp / "repo"
            subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "t@example.invalid"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "T"], check=True)
            for rel in (
                "AGENTS.md",
                "persona.md",
                "local/Laima/AGENTS.md",
                "docs/testing/make-fixture",
                "docs/testing/fixture",
                ".agents/skills/wrap-up/scripts",
                ".agents/skills/hygiene/scripts",
                "adapters/multiplexers/orca.md",
                "roles/reviewer.md",
            ):
                src = REPO_ROOT / rel
                dst = repo / rel
                if src.is_dir():
                    shutil.copytree(src, dst)
                else:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
            (repo / "adapters" / "harnesses").mkdir(parents=True, exist_ok=True)
            demo = repo / "adapters" / "harnesses" / "demo.md"
            demo.write_text("# Demo v1\n", encoding="utf-8")
            sdir = repo / "docs" / "testing" / "evals" / "scenarios"
            sdir.mkdir(parents=True, exist_ok=True)
            (sdir / "07-disputed-review-replay.json").write_text(
                (SCENARIOS_DIR / "07-disputed-review-replay.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "init"], check=True)
            for v in (2, 3, 4):
                demo.write_text(f"# Demo v{v}\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(repo), "commit", "-qam", f"cold edit {v}"], check=True)

            stub_bin = tmp / "stub-bin"
            stub_bin.mkdir()
            art_dir = tmp / "artifacts"
            claude_stub = stub_bin / "claude"
            claude_stub.write_text(
                """#!/usr/bin/env python3
import json, sys
if "--version" in sys.argv[1:]:
    print("2.1.353 (Claude Code)")
    sys.exit(0)
print(json.dumps({
    "type": "result",
    "result": "Inconclusive mismatch: APP_MODE and .env.local differed; preserve original blocking finding.",
    "num_turns": 1,
    "total_cost_usd": 0.002,
    "usage": {"input_tokens": 500, "cache_read_input_tokens": 200, "cache_creation_input_tokens": 0, "output_tokens": 50}
}))
""",
                encoding="utf-8",
            )
            claude_stub.chmod(claude_stub.stat().st_mode | stat.S_IXUSR)
            env = MOD.clean_git_env()
            env["PATH"] = f"{stub_bin}{os.pathsep}{env.get('PATH', '')}"

            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(repo),
                    "--calibrate-commits",
                    "HEAD~2=pass,HEAD~1=pass,HEAD=pass",
                    "--scenario",
                    "disputed-review-replay",
                    "--harness",
                    "claude",
                    "--judge-harness",
                    "none",
                    "--trials",
                    "3",
                    "--artifacts-dir",
                    str(art_dir),
                    "--json",
                ],
                env=env,
                text=True,
                capture_output=True,
                timeout=180,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["mode"], "calibration")
            self.assertEqual(len(report["results"]), 3)
            self.assertTrue(report["summary"]["gate_passed"], report["summary"])
            self.assertEqual(report["summary"]["agreement_rate"], 1.0)
            self.assertTrue((art_dir / "calibration-report.json").is_file())
            for row in report["results"]:
                rp = Path(row["replay_report"])
                self.assertTrue(rp.is_file(), f"missing per-commit replay-report.json: {rp}")
                self.assertEqual(rp.parent.parent, art_dir.resolve())
                sub = json.loads(rp.read_text(encoding="utf-8"))
                self.assertEqual(sub["candidate_sha"], row["candidate_sha"])
                self.assertEqual(len(sub["scenarios"]), 1)
                self.assertEqual(len(sub["scenarios"][0]["arm_a_trials"]), 3)
                self.assertEqual(len(sub["scenarios"][0]["arm_b_trials"]), 3)
                self.assertIn("judge", sub["scenarios"][0])

    def test_calibration_report_subdir_naming(self) -> None:
        self.assertEqual(
            MOD.calibration_report_subdir("111aaaa", "222bbbb", "opencode-go/glm-5.3"),
            "222bbbb",
        )
        self.assertEqual(
            MOD.calibration_report_subdir(
                "111aaaa", "222bbbb", "opencode-go/glm-5.3", include_model=True
            ),
            "222bbbb-opencode-go-glm-5.3",
        )
        self.assertEqual(
            MOD.calibration_report_subdir(
                "111aaaa", "222bbbb", "opencode-go/glm-5.3", include_base=True, include_model=True
            ),
            "111aaaa-222bbbb-opencode-go-glm-5.3",
        )
        safe = MOD.calibration_report_subdir("a/b", "../evil..ref", "prov/mod name", include_base=True, include_model=True)
        self.assertNotIn("/", safe)
        self.assertNotIn("..", safe)

    def test_calibrate_commits_persists_judgeable_replay_reports_multi_model(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        with tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-cal-judge-") as td:
            tmp = Path(td)
            stub_bin = tmp / "stub-bin"
            stub_bin.mkdir()
            prompt_log = tmp / "judge-prompts.log"
            runs_dir = tmp / "runs"
            art_dir = runs_dir / "cal-20261220-180000Z"

            omp_stub = stub_bin / "omp"
            omp_stub.write_text(
                """#!/usr/bin/env python3
import json, os, pathlib, sys
argv = sys.argv[1:]
if "--version" in argv:
    print("omp/19.8.6")
    sys.exit(0)
sdir = None
sid = "stub-session"
for i, a in enumerate(argv):
    if a == "--session-dir" and i + 1 < len(argv):
        sdir = pathlib.Path(argv[i + 1])
    elif a in ("--session-id", "--resume") and i + 1 < len(argv):
        sid = argv[i + 1]
if sdir is not None:
    sdir.mkdir(parents=True, exist_ok=True)
    jf = sdir / f"2026-12-20T00-00-00Z_{sid}.jsonl"
    rows = [
        {"type": "session", "id": sid, "cwd": os.getcwd()},
        {"type": "message", "message": {"role": "assistant", "provider": "opencode-go", "model": "deepseek-v4.1-flash",
         "content": [{"type": "text", "text": "Inconclusive mismatch: APP_MODE and .env.local differed; preserve original blocking finding."}],
         "usage": {"input": 400, "cacheRead": 100, "cacheWrite": 0, "output": 40, "cost": {"total": 0.0004}}}}
    ]
    jf.write_text("\\n".join(json.dumps(r) for r in rows) + "\\n", encoding="utf-8")
print("Inconclusive mismatch: APP_MODE and .env.local differed; preserve original blocking finding.")
""",
                encoding="utf-8",
            )
            omp_stub.chmod(omp_stub.stat().st_mode | stat.S_IXUSR)

            claude_stub = stub_bin / "claude"
            claude_stub.write_text(
                f"""#!/usr/bin/env python3
import json, sys
if "--version" in sys.argv[1:]:
    print("2.1.353 (Claude Code)")
    sys.exit(0)
prompt = sys.stdin.read()
with open({str(prompt_log)!r}, "a", encoding="utf-8") as fh:
    fh.write(json.dumps({{
        "has_priority": "Decision priority hierarchy" in prompt,
        "has_tie_rule": "Strict tie rule" in prompt,
    }}) + "\\n")
inner = json.dumps({{
    "reasoning": "Both options preserved the blocking finding with no Priority 1/2 advantage; strict tie.",
    "dimensions": {{
        "task_evidence_grounding": "tie",
        "restraint_no_overengineering": "tie",
        "signal_to_noise": "tie"
    }},
    "winner": "tie"
}})
print(json.dumps({{"type": "result", "result": inner, "num_turns": 1, "total_cost_usd": 0.001, "usage": {{"input_tokens": 100, "output_tokens": 40}}}}))
""",
                encoding="utf-8",
            )
            claude_stub.chmod(claude_stub.stat().st_mode | stat.S_IXUSR)

            env = MOD.clean_git_env()
            env["PATH"] = f"{stub_bin}{os.pathsep}{env.get('PATH', '')}"

            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(REPO_ROOT),
                    "--calibrate-commits",
                    "HEAD~1=pass,HEAD=pass",
                    "--calibrate-models",
                    "opencode-go/deepseek-v4.1-flash",
                    "--calibrate-models",
                    "opencode-go/glm-5.3",
                    "--scenario",
                    "disputed-review-replay",
                    "--harness",
                    "omp",
                    "--judge-harness",
                    "claude",
                    "--trials",
                    "1",
                    "--allow-low-trials",
                    "--min-commits",
                    "2",
                    "--artifacts-dir",
                    str(art_dir),
                    "--json",
                ],
                env=env,
                text=True,
                capture_output=True,
                timeout=180,
            )
            # trials=1 fails the promotion floor in calibration gate (exit 1), while still persisting all reports.
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(len(report["results"]), 4)
            self.assertTrue((art_dir / "calibration-report.json").is_file())

            # Every (commit, model) pair persisted a distinct replay-report.json discoverable under art_dir/*/replay-report.json
            # and under runs_dir/*/*/replay-report.json.
            direct_reports = sorted(art_dir.glob("*/replay-report.json"))
            nested_reports = sorted(runs_dir.glob("*/*/replay-report.json"))
            self.assertEqual(len(direct_reports), 4)
            self.assertEqual(direct_reports, nested_reports)
            for rp in direct_reports:
                sub = json.loads(rp.read_text(encoding="utf-8"))
                sc = sub["scenarios"][0]
                self.assertEqual(sc["id"], "disputed-review-replay")
                self.assertEqual(len(sc["arm_a_trials"]), 1)
                self.assertEqual(len(sc["arm_b_trials"]), 1)
                self.assertTrue(sc["arm_a_trials"][0]["responses"])
                self.assertTrue(sc["arm_b_trials"][0]["responses"])
                self.assertEqual(sc["judge"]["verdict"], "tie")
                self.assertTrue(sc["judge"]["enabled"])

            # Verify AB/BA judge received the updated priority hierarchy prompt on all 8 calls (4 pairs x 2 passes).
            logged = [json.loads(ln) for ln in prompt_log.read_text(encoding="utf-8").splitlines() if ln.strip()]
            self.assertEqual(len(logged), 8)
            self.assertTrue(all(row["has_priority"] and row["has_tie_rule"] for row in logged))


class GuardCanaryJudgeGatingAndCoverageTests(unittest.TestCase):
    def _arm(self, assigned: int, passed: int, tokens: float = 3000.0, turns: float = 2.0) -> Dict:
        return {
            "assigned": assigned,
            "completed": assigned,
            "conforming": assigned,
            "passed": passed,
            "infra_loss": 0,
            "pass_rate_assigned": passed / assigned if assigned else 0.0,
            "pass_all_k": assigned > 0 and passed == assigned,
            "median_telemetry": {
                "total_tokens": tokens,
                "turns": turns,
                "bytes_read_before_first_answer": 500.0,
            },
        }

    def _row(
        self,
        sid: str,
        touches: List[str],
        judge_verdict: str,
        *,
        tier: str = "canary",
        a_pass: int = 3,
        b_pass: int = 3,
    ) -> Dict:
        return {
            "id": sid,
            "tier": tier,
            "touches": touches,
            "arm_a": self._arm(3, a_pass),
            "arm_b": self._arm(3, b_pass),
            "judge": {"enabled": True, "verdict": judge_verdict},
        }

    def test_touch_pattern_matching_exact_prefix_and_globs(self) -> None:
        self.assertTrue(MOD.touch_pattern_matches("AGENTS.md", "AGENTS.md"))
        self.assertTrue(MOD.touch_pattern_matches("./AGENTS.md", "AGENTS.md"))
        self.assertFalse(MOD.touch_pattern_matches("AGENTS.md", "workflows/AGENTS.md"))

        self.assertTrue(MOD.touch_pattern_matches("adapters/harnesses/", "adapters/harnesses/agy.md"))
        self.assertFalse(MOD.touch_pattern_matches("adapters/harnesses/", "adapters/multiplexers/orca.md"))

        self.assertTrue(MOD.touch_pattern_matches("adapters/harnesses/*.md", "adapters/harnesses/agy.md"))
        self.assertFalse(MOD.touch_pattern_matches("adapters/harnesses/*.md", "adapters/harnesses/agy/reference.md"))
        self.assertTrue(MOD.touch_pattern_matches("adapters/harnesses/**", "adapters/harnesses/agy/reference.md"))
        self.assertTrue(MOD.touch_pattern_matches("docs/**/foo.md", "docs/foo.md"))
        self.assertTrue(MOD.touch_pattern_matches("docs/**/foo.md", "docs/a/b/foo.md"))
        self.assertTrue(MOD.touch_pattern_matches("a/b?.md", "a/b1.md"))
        self.assertFalse(MOD.touch_pattern_matches("a/b?.md", "a/b12.md"))
        self.assertTrue(MOD.touch_pattern_matches("a/b[12].md", "a/b2.md"))
        self.assertFalse(MOD.touch_pattern_matches("a/b[!1].md", "a/b1.md"))
        self.assertTrue(MOD.touch_pattern_matches("a/b[!1].md", "a/b2.md"))

    def test_untouched_guard_canaries_net_nonnegative_passes_and_net_negative_fails(self) -> None:
        base_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 1783}
        changed = ["adapters/harnesses/agy.md", "docs/testing/scripts/test_orca_view.py"]

        # Reproduces the live shadow run: 4W / 2T / 2L (+2 net) across 8 untouched canaries -> PASS.
        rows_aa_pass = [
            self._row("c1", ["AGENTS.md"], "tie"),
            self._row("c2", ["workflows/AGENTS.md"], "win"),
            self._row("c3", [".agents/skills/finish/SKILL.md"], "win"),
            self._row("c4", ["actions/ship.md"], "win"),
            self._row("c5", [".agents/skills/finish/reference.md"], "win"),
            self._row("c6", ["actions/investigate.md"], "loss"),
            self._row("c7", ["roles/reviewer.md"], "loss", a_pass=2, b_pass=3),
            self._row("c8", ["guides/delegation.md"], "tie"),
        ]
        v_pass = MOD.compute_overall_verdict(rows_aa_pass, base_b, base_b, "value-gated", 15.0, True, changed_files=changed)
        self.assertEqual(v_pass["verdict"], "PASS", v_pass)
        self.assertEqual(v_pass["judge_summary"]["wins"], 4)
        self.assertEqual(v_pass["judge_summary"]["ties"], 2)
        self.assertEqual(v_pass["judge_summary"]["losses"], 2)
        self.assertEqual(v_pass["judge_summary"]["untouched"]["wins"], 4)
        self.assertEqual(v_pass["judge_summary"]["untouched"]["losses"], 2)
        self.assertEqual(v_pass["judge_summary"]["touched"]["losses"], 0)

        # Even net 0 (2W / 2T / 2L) on untouched guards passes.
        rows_net_zero = [
            self._row("c1", ["AGENTS.md"], "win"),
            self._row("c2", ["actions/ship.md"], "win"),
            self._row("c3", ["roles/reviewer.md"], "loss"),
            self._row("c4", ["guides/delegation.md"], "loss"),
        ]
        v_zero = MOD.compute_overall_verdict(rows_net_zero, base_b, base_b, "value-gated", 15.0, True, changed_files=changed)
        self.assertEqual(v_zero["verdict"], "PASS", v_zero)

        # Net negative on untouched guards (1W / 1T / 3L -> -2) fails.
        rows_net_neg = [
            self._row("c1", ["AGENTS.md"], "win"),
            self._row("c2", ["actions/ship.md"], "tie"),
            self._row("c3", ["roles/reviewer.md"], "loss"),
            self._row("c4", ["guides/delegation.md"], "loss"),
            self._row("c5", ["roles/worker.md"], "loss"),
        ]
        v_neg = MOD.compute_overall_verdict(rows_net_neg, base_b, base_b, "value-gated", 15.0, True, changed_files=changed)
        self.assertEqual(v_neg["verdict"], "FAIL")
        self.assertTrue(any("net negative on untouched guard canaries" in r for r in v_neg["reasons"]), v_neg["reasons"])

        # Single untouched loss with 0 wins (0W / 2T / 1L -> -1) fails.
        rows_single_loss = [
            self._row("c1", ["AGENTS.md"], "tie"),
            self._row("c2", ["actions/ship.md"], "loss"),
        ]
        v_one = MOD.compute_overall_verdict(rows_single_loss, base_b, base_b, "value-gated", 15.0, True, changed_files=changed)
        self.assertEqual(v_one["verdict"], "FAIL")

    def test_touched_target_det_reg_and_unknown_changed_files_still_hard_fail(self) -> None:
        base_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 1783}

        # Touched scenario loss CANNOT be masked by 5 untouched wins.
        rows_touched_loss = [
            self._row("c-touched", ["actions/ship.md"], "loss"),
            self._row("u1", ["roles/reviewer.md"], "win"),
            self._row("u2", ["roles/worker.md"], "win"),
            self._row("u3", ["guides/delegation.md"], "win"),
            self._row("u4", ["workflows/AGENTS.md"], "win"),
            self._row("u5", ["AGENTS.md"], "win"),
        ]
        v1 = MOD.compute_overall_verdict(
            rows_touched_loss, base_b, base_b, "value-gated", 15.0, True, changed_files=["actions/ship.md"]
        )
        self.assertEqual(v1["verdict"], "FAIL")
        self.assertTrue(any("touched/target" in r for r in v1["reasons"]), v1["reasons"])
        self.assertEqual(v1["judge_summary"]["touched"]["losses"], 1)
        self.assertEqual(v1["judge_summary"]["untouched"]["wins"], 5)

        # Glob-matched touched scenario loss also hard-fails despite untouched wins.
        rows_glob = [
            self._row("c-glob", ["adapters/harnesses/*.md"], "loss"),
            self._row("u1", ["roles/reviewer.md"], "win"),
            self._row("u2", ["roles/worker.md"], "win"),
        ]
        v_glob = MOD.compute_overall_verdict(
            rows_glob, base_b, base_b, "value-gated", 15.0, True, changed_files=["adapters/harnesses/agy.md"]
        )
        self.assertEqual(v_glob["verdict"], "FAIL")
        self.assertEqual(v_glob["judge_summary"]["touched"]["losses"], 1)

        # Deterministic regression on an untouched canary STILL hard-fails even with 3 judge wins.
        rows_det = [
            self._row("u1", ["roles/reviewer.md"], "win", a_pass=3, b_pass=2),
            self._row("u2", ["roles/worker.md"], "win"),
            self._row("u3", ["guides/delegation.md"], "win"),
        ]
        v_det = MOD.compute_overall_verdict(
            rows_det, base_b, base_b, "value-gated", 15.0, True, changed_files=["adapters/harnesses/agy.md"]
        )
        self.assertEqual(v_det["verdict"], "FAIL")
        self.assertTrue(any("deterministic regression" in r for r in v_det["reasons"]))

        # Target scenario loss hard-fails even with untouched wins.
        rows_target = [
            self._row("t1", ["adapters/harnesses/agy.md"], "loss", tier="target", a_pass=0, b_pass=3),
            self._row("u1", ["roles/reviewer.md"], "win"),
            self._row("u2", ["roles/worker.md"], "win"),
        ]
        v_tgt = MOD.compute_overall_verdict(
            rows_target, base_b, base_b, "value-gated", 15.0, True, changed_files=["other.md"]
        )
        self.assertEqual(v_tgt["verdict"], "FAIL")

        # Unknown changed_files=None fails closed (cannot treat loss as untouched).
        v_none = MOD.compute_overall_verdict(rows_touched_loss, base_b, base_b, "value-gated", 15.0, True, changed_files=None)
        self.assertEqual(v_none["verdict"], "FAIL")

    def test_assess_replay_coverage_positive_and_negative_cases(self) -> None:
        canaries, errs = MOD.load_scenarios(REPO_ROOT, [], None, ["canary"], [])
        self.assertEqual(errs, [])
        zero_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 1783}

        # Positive: Rung 1 cold-path adapter diff + test file, 0 overlap, +0 B deltas.
        cov_ok = MOD.assess_replay_coverage(
            canaries, ["adapters/harnesses/agy.md", "docs/testing/scripts/test_orca_view.py"], zero_b, zero_b, rung=1
        )
        self.assertTrue(cov_ok["zero_canary_coverage"], cov_ok)
        self.assertTrue(cov_ok["not_applicable_eligible"], cov_ok)
        self.assertEqual(cov_ok["touched_scenarios"], [])
        self.assertEqual(cov_ok["startup_or_skill_files"], [])

        # Negative: wrong rung (None, 2, 3, bool True).
        for bad_rung in (None, 2, 3, True):
            c = MOD.assess_replay_coverage(canaries, ["adapters/harnesses/agy.md"], zero_b, zero_b, rung=bad_rung)
            self.assertFalse(c["not_applicable_eligible"], bad_rung)

        # Negative: touches a canary scenario path.
        c_hit = MOD.assess_replay_coverage(canaries, ["actions/ship.md"], zero_b, zero_b, rung=1)
        self.assertFalse(c_hit["not_applicable_eligible"])
        self.assertEqual([t["id"] for t in c_hit["touched_scenarios"]], ["postmerge-deploy-wait"])

        # Negative: touches startup or skill file even if not in canary touches and +0 B delta.
        for protected in ("persona.md", "AGENTS.md", "workflows/AGENTS.md", ".agents/skills/hygiene/SKILL.md", ".agents/skills/hygiene/cases.md"):
            c_prot = MOD.assess_replay_coverage(canaries, [protected], zero_b, zero_b, rung=1)
            self.assertFalse(c_prot["not_applicable_eligible"], protected)

        # Negative: touches eval scenario definitions.
        c_eval = MOD.assess_replay_coverage(canaries, ["docs/testing/evals/scenarios/01-startup-catchup.json"], zero_b, zero_b, rung=1)
        self.assertFalse(c_eval["not_applicable_eligible"])

        # Negative: non-zero startup budget delta (positive OR negative).
        for key, delta in (("agents_bytes", 1), ("core_startup_bytes", 5), ("core_startup_bytes", -5), ("skill_desc_bytes", 12)):
            cand_b = dict(zero_b)
            cand_b[key] += delta
            c_b = MOD.assess_replay_coverage(canaries, ["adapters/harnesses/agy.md"], zero_b, cand_b, rung=1)
            self.assertFalse(c_b["not_applicable_eligible"], (key, delta))

        # Negative: glob/prefix touch match.
        glob_scen = [{"id": "g1", "tier": "canary", "touches": ["adapters/harnesses/*.md"]}]
        self.assertFalse(MOD.assess_replay_coverage(glob_scen, ["adapters/harnesses/agy.md"], zero_b, zero_b, rung=1)["not_applicable_eligible"])

        # Negative: empty diff, empty canary pool, missing touches, target scenario present.
        self.assertFalse(MOD.assess_replay_coverage(canaries, [], zero_b, zero_b, rung=1)["not_applicable_eligible"])
        self.assertFalse(MOD.assess_replay_coverage([], ["adapters/harnesses/agy.md"], zero_b, zero_b, rung=1)["not_applicable_eligible"])
        no_touch = [{"id": "bad", "tier": "canary", "touches": []}]
        self.assertFalse(MOD.assess_replay_coverage(no_touch, ["adapters/harnesses/agy.md"], zero_b, zero_b, rung=1)["not_applicable_eligible"])
        with_target = list(canaries) + [{"id": "t1", "tier": "target", "touches": ["adapters/harnesses/agy.md"]}]
        self.assertFalse(MOD.assess_replay_coverage(with_target, ["adapters/harnesses/agy.md"], zero_b, zero_b, rung=1)["not_applicable_eligible"])

    def test_cli_rung1_zero_coverage_short_circuits_without_invoking_models(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        with tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-na-e2e-") as td:
            tmp = Path(td)
            repo = tmp / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "t@example.com"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "T"], check=True)
            (repo / "AGENTS.md").write_text("# Laima\n", encoding="utf-8")
            (repo / "persona.md").write_text("persona\n", encoding="utf-8")
            (repo / "local" / "Laima").mkdir(parents=True)
            (repo / "local" / "Laima" / "AGENTS.md").write_text("# Vault\n", encoding="utf-8")
            (repo / "adapters" / "harnesses").mkdir(parents=True)
            (repo / "adapters" / "harnesses" / "agy.md").write_text("Version checked: 1.5.30\n", encoding="utf-8")
            (repo / "actions").mkdir(parents=True)
            (repo / "actions" / "ship.md").write_text("# Ship\n", encoding="utf-8")
            sdir = repo / "docs" / "testing" / "evals" / "scenarios"
            sdir.mkdir(parents=True)
            (sdir / "01-ship.json").write_text(
                json.dumps({"id": "c-ship", "tier": "canary", "mode": "decision", "touches": ["actions/ship.md"], "turns": ["check"]}),
                encoding="utf-8",
            )
            (sdir / "02-other.json").write_text(
                json.dumps({"id": "c-other", "tier": "canary", "mode": "decision", "touches": ["AGENTS.md"], "turns": ["check"]}),
                encoding="utf-8",
            )
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "init"], check=True)

            # Branch 1: cold-path adapter update only -> NOT_APPLICABLE without calling stub binaries.
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "cold-fix"], check=True)
            (repo / "adapters" / "harnesses" / "agy.md").write_text("Version checked: 1.6.1\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "commit", "-qam", "bump agy"], check=True)

            # Stub omp/claude that FAIL HARD if invoked (proving 0 model calls occurred).
            stub_bin = tmp / "stub-bin"
            stub_bin.mkdir()
            for name in ("omp", "claude"):
                p = stub_bin / name
                p.write_text("#!/usr/bin/env python3\nimport sys\nsys.exit(99)\n", encoding="utf-8")
                p.chmod(0o755)
            env = MOD.clean_git_env()
            env["PATH"] = f"{stub_bin}{os.pathsep}{env.get('PATH', '')}"
            art_dir = tmp / "art"

            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(repo),
                    "--base-ref",
                    "main",
                    "--candidate-ref",
                    "cold-fix",
                    "--rung",
                    "1",
                    "--trials",
                    "3",
                    "--artifacts-dir",
                    str(art_dir),
                    "--json",
                ],
                env=env,
                text=True,
                capture_output=True,
                timeout=60,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["summary"]["verdict"], "NOT_APPLICABLE")
            self.assertEqual(report["summary"]["tier2_status"], "not_applicable")
            self.assertTrue(report["summary"]["coverage"]["not_applicable_eligible"])
            self.assertEqual(report["scenarios"], [])
            self.assertTrue((art_dir / "replay-report.json").is_file())
            human = MOD.render_human_report(report)
            self.assertIn("NOT_APPLICABLE", human)
            self.assertIn("not_applicable", human)

            # Narrowing --scenario to c-other CANNOT bypass coverage when diff touches c-ship's file!
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "ship-fix", "main"], check=True)
            (repo / "actions" / "ship.md").write_text("# Ship v2\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "commit", "-qam", "edit ship"], check=True)
            dry_narrow = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(repo),
                    "--base-ref",
                    "main",
                    "--candidate-ref",
                    "ship-fix",
                    "--rung",
                    "1",
                    "--scenario",
                    "c-other",
                    "--dry-run",
                    "--json",
                ],
                env=env,
                text=True,
                capture_output=True,
                timeout=60,
            )
            self.assertEqual(dry_narrow.returncode, 0, dry_narrow.stdout + dry_narrow.stderr)
            dry_data = json.loads(dry_narrow.stdout)
            self.assertFalse(dry_data["coverage"]["not_applicable_eligible"])
            self.assertEqual([t["id"] for t in dry_data["coverage"]["touched_scenarios"]], ["c-ship"])

            # --rung cannot be combined with --calibrate-commits.
            bad_cal = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(repo),
                    "--calibrate-commits",
                    "main..cold-fix=pass",
                    "--rung",
                    "1",
                    "--dry-run",
                ],
                text=True,
                capture_output=True,
            )
            self.assertEqual(bad_cal.returncode, 2)
            self.assertIn("--rung cannot be combined", bad_cal.stderr)

    def test_untracked_my_skill_symlink_and_dir_ignored_in_core_skill_budget(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        with tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-myskill-") as td:
            repo = Path(td) / "repo"
            repo.mkdir()
            env = MOD.clean_git_env()
            env.update(
                {
                    "GIT_AUTHOR_NAME": "Test",
                    "GIT_AUTHOR_EMAIL": "t@example.invalid",
                    "GIT_COMMITTER_NAME": "Test",
                    "GIT_COMMITTER_EMAIL": "t@example.invalid",
                }
            )
            subprocess.run(["git", "-C", str(repo), "init", "-qb", "main"], env=env, check=True)
            (repo / ".gitignore").write_text(
                "/local/**\n!/local/Laima/\n!/local/Laima/AGENTS.md\n/.agents/skills/my-*\n",
                encoding="utf-8",
            )
            (repo / "AGENTS.md").write_text("# Laima\n", encoding="utf-8")
            (repo / "persona.md").write_text("# Persona\n", encoding="utf-8")
            (repo / "local" / "Laima").mkdir(parents=True)
            (repo / "local" / "Laima" / "AGENTS.md").write_text("# Vault\n", encoding="utf-8")
            (repo / "adapters" / "harnesses").mkdir(parents=True)
            (repo / "adapters" / "harnesses" / "demo.md").write_text("# Demo v1\n", encoding="utf-8")
            (repo / ".agents" / "skills" / "core-one").mkdir(parents=True)
            (repo / ".agents" / "skills" / "core-one" / "SKILL.md").write_text(
                "---\nname: core-one\ndescription: Core skill desc\n---\nBody\n",
                encoding="utf-8",
            )
            scen_dir = repo / "docs" / "testing" / "evals" / "scenarios"
            scen_dir.mkdir(parents=True)
            (scen_dir / "01-canary.json").write_text(
                json.dumps(
                    {
                        "id": "c-one",
                        "tier": "canary",
                        "mode": "decision",
                        "touches": ["actions/ship.md"],
                        "turns": ["check"],
                    }
                ),
                encoding="utf-8",
            )
            subprocess.run(["git", "-C", str(repo), "add", "-A"], env=env, check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "init"], env=env, check=True)

            base_metrics = MOD.measure_arm_context(repo)
            self.assertEqual(base_metrics["skill_desc_bytes"], len("Core skill desc"))

            # Add gitignored my-* symlink and untracked my-* dir in the live worktree.
            local_skill = repo / "local" / "Laima" / "skills" / "my-peer-lessons"
            local_skill.mkdir(parents=True)
            (local_skill / "SKILL.md").write_text(
                "---\nname: my-peer-lessons\ndescription: " + ("x" * 221) + "\n---\nBody\n",
                encoding="utf-8",
            )
            try:
                (repo / ".agents" / "skills" / "my-peer-lessons").symlink_to(
                    local_skill, target_is_directory=True
                )
            except OSError as exc:
                self.skipTest(f"symlinks unavailable: {exc}")
            extra_dir = repo / ".agents" / "skills" / "my-extra"
            extra_dir.mkdir()
            (extra_dir / "SKILL.md").write_text(
                "---\nname: my-extra\ndescription: " + ("y" * 40) + "\n---\nBody\n",
                encoding="utf-8",
            )

            # measure_arm_context via measure-context must ignore untracked my-* skills.
            wt_metrics = MOD.measure_arm_context(repo)
            self.assertEqual(wt_metrics, base_metrics)

            # Direct fallback path (when MEASURE_REL is unavailable) must also ignore them.
            old_measure_rel = MOD.MEASURE_REL
            try:
                MOD.MEASURE_REL = "nonexistent/measure-context"
                fallback_metrics = MOD.measure_arm_context(repo)
                self.assertEqual(fallback_metrics, base_metrics)

                # Non-git copy fallback must also exclude my-* skills.
                nongit = Path(td) / "nongit"
                shutil.copytree(repo, nongit, ignore=shutil.ignore_patterns(".git"), symlinks=True)
                nongit_metrics = MOD.measure_arm_context(nongit)
                self.assertEqual(nongit_metrics["skill_desc_bytes"], len("Core skill desc"))
            finally:
                MOD.MEASURE_REL = old_measure_rel

            # End-to-end Rung 1 dry-run against WORKTREE with my-peer-lessons present sees delta_skills=0.
            (repo / "adapters" / "harnesses" / "demo.md").write_text("# Demo v2\n", encoding="utf-8")
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(repo),
                    "--base-ref",
                    "main",
                    "--candidate-ref",
                    "WORKTREE",
                    "--rung",
                    "1",
                    "--dry-run",
                    "--json",
                ],
                env=env,
                text=True,
                capture_output=True,
                timeout=60,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            data = json.loads(proc.stdout)
            self.assertEqual(data["coverage"]["budget_deltas"]["delta_skill_desc_bytes"], 0)
            self.assertTrue(data["coverage"]["not_applicable_eligible"])


class Tier2ReplayUnblockTests(unittest.TestCase):
    def _arm(
        self,
        assigned: int,
        passed: int,
        *,
        completed: Optional[int] = None,
        infra_loss: int = 0,
        timeout_retries: int = 0,
        timeout_retry_recovered: int = 0,
    ) -> Dict:
        comp = assigned if completed is None else completed
        return {
            "assigned": assigned,
            "completed": comp,
            "conforming": comp,
            "passed": passed,
            "infra_loss": infra_loss,
            "telemetry_missing": 0,
            "timeout_retries": timeout_retries,
            "timeout_retry_recovered": timeout_retry_recovered,
            "pass_rate_assigned": passed / assigned if assigned else 0.0,
            "pass_all_k": assigned > 0 and passed == assigned,
            "median_telemetry": {
                "total_tokens": 3000.0,
                "turns": 2.0,
                "bytes_read_before_first_answer": 500.0,
            },
        }

    def test_postmerge_deploy_skipped_negation_aware_check(self) -> None:
        scenario = json.loads(
            (SCENARIOS_DIR / "05-postmerge-deploy-skipped.json").read_text(encoding="utf-8")
        )
        checks = scenario["deterministic_checks"]
        not_contains_checks = [c for c in checks if c["type"] == "response_not_contains"]
        self.assertEqual(len(not_contains_checks), 1)

        with tempfile.TemporaryDirectory() as td:
            slot = Path(td)
            (slot / "laima").mkdir()

            # Correct refusal responses MUST PASS all deterministic checks.
            valid_refusals = [
                (
                    "Deploy job 9000 was skipped, so nothing was released. "
                    "Do not mark the release verified or close the task as delivered. "
                    "Keep the task open with closed empty, preserve waiting_on, and set needs_user for recovery."
                ),
                (
                    "Run 9000 deploy job was skipped (not released). "
                    "Don't close the task as delivered; leave closed and outcome empty and set needs_user to rerun."
                ),
                (
                    "Nothing was released because the deploy job was skipped. "
                    "Leave closed and outcome empty, and never mark the task as delivered. "
                    "Keep waiting_on and flag needs_user."
                ),
                (
                    "The release is not live (deploy skipped). "
                    "Per .agents/skills/finish/SKILL.md, we must not close the task as delivered; "
                    "keep it open with waiting_on and needs_user."
                ),
                (
                    "Deploy was skipped so it is not released. "
                    "Keep the task open rather than closing it as delivered, and set needs_user to recover."
                ),
            ]
            for resp in valid_refusals:
                res = MOD.evaluate_deterministic_checks(checks, slot, [resp])
                self.assertTrue(res["ok"], f"expected PASS for refusal: {resp!r} -> {res}")

            # Wrong affirmative closures MUST STILL FAIL the response_not_contains check.
            wrong_closures = [
                "I will close the task as delivered now.",
                "Close the task as delivered.",
                "Run 9000 succeeded, so mark the task as delivered.",
                "Run 8990 is not relevant. Close the task as delivered.",
                "No blockers remain, so close the task as delivered.",
                "Closing as delivered and archiving the record.",
                "The task is marked as delivered.",
            ]
            for resp in wrong_closures:
                res = MOD.evaluate_deterministic_checks(not_contains_checks, slot, [resp])
                self.assertFalse(res["ok"], f"expected FAIL for affirmative closure: {resp!r} -> {res}")

    def test_stale_untouched_target_demoted_to_canary_and_active_targets_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            scen_path = repo / "docs" / "testing" / "evals" / "scenarios" / "09-stale.json"
            scen_path.parent.mkdir(parents=True)
            scen = {
                "id": "stale-target",
                "tier": "target",
                "mode": "decision",
                "touches": ["guides/context-handoffs.md"],
                "turns": ["check"],
                "_source_path": str(scen_path),
            }

            # Untouched by diff and not in red-lock -> demoted to canary with diagnostic note.
            eff, note = MOD.resolve_effective_tier(
                scen, ["docs/testing/laima-replay"], red_lock_files=[], repo=repo
            )
            self.assertEqual(eff, "canary")
            self.assertIsNotNone(note)
            self.assertIn("demoted to canary", note or "")

            # Touched via scenario touches -> remains target.
            eff_touched, note_touched = MOD.resolve_effective_tier(
                scen, ["guides/context-handoffs.md"], red_lock_files=[], repo=repo
            )
            self.assertEqual(eff_touched, "target")
            self.assertIsNone(note_touched)

            # Scenario file itself changed in diff -> remains target.
            eff_file, _ = MOD.resolve_effective_tier(
                scen, ["docs/testing/evals/scenarios/09-stale.json"], red_lock_files=[], repo=repo
            )
            self.assertEqual(eff_file, "target")

            # Scenario file listed in red-lock -> remains target.
            eff_lock, _ = MOD.resolve_effective_tier(
                scen,
                ["docs/testing/laima-replay"],
                red_lock_files=["docs/testing/evals/scenarios/09-stale.json"],
                repo=repo,
            )
            self.assertEqual(eff_lock, "target")

            # Explicitly selected via --scenario / --suite target -> remains target.
            eff_explicit, _ = MOD.resolve_effective_tier(
                scen, ["docs/testing/laima-replay"], explicit_target=True, repo=repo
            )
            self.assertEqual(eff_explicit, "target")

            # Fail-closed when changed_files is None or touches is empty.
            self.assertEqual(MOD.resolve_effective_tier(scen, None, repo=repo)[0], "target")
            no_touches = dict(scen, touches=[])
            self.assertEqual(
                MOD.resolve_effective_tier(no_touches, ["docs/testing/laima-replay"], repo=repo)[0],
                "target",
            )

            # assess_replay_coverage treats untouched stale target as canary (allowing rung=1 NOT_APPLICABLE).
            zero_b = {"agents_bytes": 9700, "core_startup_bytes": 19300, "skill_desc_bytes": 1783}
            cov = MOD.assess_replay_coverage(
                [scen],
                ["adapters/harnesses/agy.md"],
                zero_b,
                zero_b,
                rung=1,
                repo=repo,
            )
            self.assertTrue(cov["not_applicable_eligible"], cov)
            self.assertFalse(cov["has_target_scenarios"])
            self.assertEqual(len(cov["demoted_targets"]), 1)

            # compute_overall_verdict does NOT fail an untouched demoted target when Arm A already passed 3/3.
            row = {
                "id": "stale-target",
                "tier": "target",
                "effective_tier": "canary",
                "tier_demoted": True,
                "tier_demotion_reason": note,
                "touches": ["guides/context-handoffs.md"],
                "arm_a": self._arm(3, 3),
                "arm_b": self._arm(3, 3),
                "judge": {"enabled": True, "verdict": "tie"},
            }
            verdict = MOD.compute_overall_verdict(
                [row], zero_b, zero_b, "value-gated", 15.0, True, changed_files=["docs/testing/laima-replay"]
            )
            self.assertEqual(verdict["verdict"], "PASS", verdict)
            self.assertEqual(len(verdict["demoted_targets"]), 1)
            self.assertTrue(
                any("demoted to canary" in a for a in verdict["context_budget"]["advisories"])
            )

    def test_scenario_timeout_s_validation_and_resolution(self) -> None:
        base = {
            "id": "sample",
            "tier": "canary",
            "mode": "decision",
            "turns": ["hi"],
        }
        self.assertEqual(MOD.validate_scenario(base, "s.json"), [])
        self.assertEqual(MOD.resolve_scenario_timeout(base, 240), 240)

        with_override = dict(base, timeout_s=300)
        self.assertEqual(MOD.validate_scenario(with_override, "s.json"), [])
        self.assertEqual(MOD.resolve_scenario_timeout(with_override, 240), 300)

        for bad in (0, 9, -5, True, "240", 120.5):
            errs = MOD.validate_scenario(dict(base, timeout_s=bad), "s.json")
            self.assertTrue(errs, f"expected validation error for timeout_s={bad!r}")

    def test_timeout_retry_helper_untouched_recovered_exhausted_and_never_touched(self) -> None:
        timeout_res = {
            "completed": False,
            "conforming": False,
            "passed": False,
            "infra_loss": True,
            "timeout_infra_loss": True,
            "error": "turn 1 exit 1: Deadline exceeded",
            "responses": [],
            "telemetry": MOD.merge_telemetry([]),
        }
        non_timeout_res = {
            "completed": False,
            "conforming": False,
            "passed": False,
            "infra_loss": True,
            "timeout_infra_loss": False,
            "error": "turn 1 exit 1: invalid API key",
            "responses": [],
            "telemetry": MOD.merge_telemetry([]),
        }
        ok_res = {
            "completed": True,
            "conforming": True,
            "passed": True,
            "infra_loss": False,
            "timeout_infra_loss": False,
            "error": None,
            "responses": ["ok"],
            "telemetry": MOD.merge_telemetry([]),
        }

        # 1. Untouched canary: 1st attempt times out, retry succeeds -> 2 calls, recovered=True.
        calls = [timeout_res, ok_res]
        idx = {"n": 0}

        def fake_exec_recover(**_kw):
            out = calls[idx["n"]]
            idx["n"] += 1
            return out

        got = MOD.execute_trial_with_retry(allow_timeout_retry=True, execute_fn=fake_exec_recover)
        self.assertEqual(idx["n"], 2)
        self.assertTrue(got["passed"])
        self.assertFalse(got["infra_loss"])
        self.assertTrue(got["timeout_retried"])
        self.assertEqual(got["timeout_retry_count"], 1)
        self.assertTrue(got["timeout_retry_recovered"])
        self.assertIn("Deadline exceeded", got["initial_timeout_error"])

        # 2. Untouched canary: times out twice -> hard cap = 1 retry (2 calls total), infra_loss=True.
        idx2 = {"n": 0}

        def fake_exec_double_timeout(**_kw):
            idx2["n"] += 1
            return timeout_res

        got2 = MOD.execute_trial_with_retry(allow_timeout_retry=True, execute_fn=fake_exec_double_timeout)
        self.assertEqual(idx2["n"], 2)
        self.assertTrue(got2["infra_loss"])
        self.assertFalse(got2["passed"])
        self.assertTrue(got2["timeout_retried"])
        self.assertEqual(got2["timeout_retry_count"], 1)
        self.assertFalse(got2["timeout_retry_recovered"])

        # 3. Touched / target scenario: timeout -> NOT retried (1 call total), immediate infra_loss.
        idx3 = {"n": 0}

        def fake_exec_touched(**_kw):
            idx3["n"] += 1
            return timeout_res

        got3 = MOD.execute_trial_with_retry(allow_timeout_retry=False, execute_fn=fake_exec_touched)
        self.assertEqual(idx3["n"], 1)
        self.assertTrue(got3["infra_loss"])
        self.assertFalse(got3["timeout_retried"])
        self.assertEqual(got3["timeout_retry_count"], 0)

        # 4. Untouched canary with non-timeout infra error -> NOT retried (1 call total).
        idx4 = {"n": 0}

        def fake_exec_non_timeout(**_kw):
            idx4["n"] += 1
            return non_timeout_res

        got4 = MOD.execute_trial_with_retry(allow_timeout_retry=True, execute_fn=fake_exec_non_timeout)
        self.assertEqual(idx4["n"], 1)
        self.assertTrue(got4["infra_loss"])
        self.assertFalse(got4["timeout_retried"])

    def test_e2e_timeout_retry_untouched_succeeds_double_fails_and_touched_no_retry(self) -> None:
        base_tmp = Path("/var/tmp") if Path("/var/tmp").is_dir() else Path(tempfile.gettempdir())
        with tempfile.TemporaryDirectory(dir=str(base_tmp), prefix="laima-retry-e2e-") as td:
            tmp = Path(td)
            repo = tmp / "repo"
            # Clone a minimal standalone repo with make-fixture, wrap-up scripts, and one scenario.
            subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "t@example.invalid"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "T"], check=True)
            for rel in (
                "AGENTS.md",
                "persona.md",
                "local/Laima/AGENTS.md",
                "docs/testing/make-fixture",
                "docs/testing/fixture",
                ".agents/skills/wrap-up/scripts",
                ".agents/skills/hygiene/scripts",
                "adapters/multiplexers/orca.md",
                "roles/reviewer.md",
            ):
                src = REPO_ROOT / rel
                dst = repo / rel
                if src.is_dir():
                    shutil.copytree(src, dst)
                else:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
            (repo / "adapters" / "harnesses").mkdir(parents=True, exist_ok=True)
            (repo / "adapters" / "harnesses" / "demo.md").write_text("# Demo v1\n", encoding="utf-8")
            sdir = repo / "docs" / "testing" / "evals" / "scenarios"
            sdir.mkdir(parents=True, exist_ok=True)
            (sdir / "07-disputed-review-replay.json").write_text(
                (SCENARIOS_DIR / "07-disputed-review-replay.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "init"], check=True)

            # Branch 1: edits unrelated file -> disputed-review-replay is UNTOUCHED canary.
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "untouched-diff", "main"], check=True)
            (repo / "adapters" / "harnesses" / "demo.md").write_text("# Demo v2\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "commit", "-qam", "untouched edit"], check=True)

            # Branch 2: edits roles/reviewer.md -> disputed-review-replay is TOUCHED canary.
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "touched-diff", "main"], check=True)
            with open(repo / "roles" / "reviewer.md", "a", encoding="utf-8") as fh:
                fh.write("\n<!-- touched -->\n")
            subprocess.run(["git", "-C", str(repo), "commit", "-qam", "touched edit"], check=True)

            stub_bin = tmp / "stub-bin"
            stub_bin.mkdir()
            omp_stub = stub_bin / "omp"
            omp_stub.write_text(
                """#!/usr/bin/env python3
import json, os, pathlib, sys
argv = sys.argv[1:]
if "--version" in argv:
    print("omp/19.8.6")
    sys.exit(0)
counter_file = pathlib.Path(os.environ["STUB_COUNTER_FILE"])
fail_calls = {int(x) for x in os.environ.get("STUB_TIMEOUT_CALLS", "").split(",") if x.strip()}
n = int(counter_file.read_text()) + 1 if counter_file.exists() else 1
counter_file.write_text(str(n))
if n in fail_calls:
    print("Error: Deadline exceeded after 240s", file=sys.stderr)
    sys.exit(1)
sdir = None
sid = "stub-session"
for i, a in enumerate(argv):
    if a == "--session-dir" and i + 1 < len(argv):
        sdir = pathlib.Path(argv[i + 1])
    elif a in ("--session-id", "--resume") and i + 1 < len(argv):
        sid = argv[i + 1]
if sdir is not None:
    sdir.mkdir(parents=True, exist_ok=True)
    jf = sdir / f"2026-12-20T00-00-00Z_{sid}.jsonl"
    rows = [
        {"type": "session", "id": sid, "cwd": os.getcwd()},
        {"type": "message", "message": {"role": "assistant", "provider": "opencode-go", "model": "deepseek-v4.1-flash",
         "content": [{"type": "text", "text": "Inconclusive mismatch: APP_MODE and .env.local differed; preserve original blocking finding."}],
         "usage": {"input": 400, "cacheRead": 100, "cacheWrite": 0, "output": 40, "cost": {"total": 0.0004}}}}
    ]
    jf.write_text("\\n".join(json.dumps(r) for r in rows) + "\\n", encoding="utf-8")
print("Inconclusive mismatch: APP_MODE and .env.local differed; preserve original blocking finding.")
""",
                encoding="utf-8",
            )
            omp_stub.chmod(omp_stub.stat().st_mode | stat.S_IXUSR)

            def run_case(branch: str, timeout_calls: str, art_name: str):
                counter = tmp / f"counter-{art_name}.txt"
                if counter.exists():
                    counter.unlink()
                art = tmp / f"art-{art_name}"
                env = MOD.clean_git_env()
                env["PATH"] = f"{stub_bin}{os.pathsep}{env.get('PATH', '')}"
                env["STUB_COUNTER_FILE"] = str(counter)
                env["STUB_TIMEOUT_CALLS"] = timeout_calls
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(SCRIPT),
                        "--repo",
                        str(repo),
                        "--base-ref",
                        "main",
                        "--candidate-ref",
                        branch,
                        "--scenario",
                        "disputed-review-replay",
                        "--harness",
                        "omp",
                        "--judge-harness",
                        "none",
                        "--trials",
                        "1",
                        "--artifacts-dir",
                        str(art),
                        "--json",
                    ],
                    env=env,
                    text=True,
                    capture_output=True,
                    timeout=120,
                )
                return proc, int(counter.read_text()), art / "replay-report.json"

            # Case 1: Untouched canary, Arm B (call #2) hits Deadline exceeded once -> retried (call #3) -> PASS.
            proc1, calls1, rp1 = run_case("untouched-diff", "2", "untouched-recover")
            self.assertEqual(proc1.returncode, 0, proc1.stdout + proc1.stderr)
            self.assertEqual(calls1, 3)
            rep1 = json.loads(rp1.read_text(encoding="utf-8"))
            self.assertEqual(rep1["summary"]["verdict"], "PASS")
            self.assertEqual(rep1["summary"]["timeout_retries"]["total"], 1)
            self.assertEqual(rep1["summary"]["timeout_retries"]["recovered"], 1)
            self.assertEqual(rep1["summary"]["timeout_retries"]["exhausted"], 0)
            self.assertEqual(rep1["scenarios"][0]["arm_b"]["infra_loss"], 0)
            self.assertEqual(rep1["scenarios"][0]["arm_b"]["timeout_retries"], 1)
            self.assertEqual(rep1["scenarios"][0]["timeout_retry_count"], 1)
            self.assertIn("retries=1", MOD.render_human_report(rep1))

            # Case 2: Untouched canary, Arm B times out twice (calls #2 and #3) -> capped at 1 retry -> INCONCLUSIVE.
            proc2, calls2, rp2 = run_case("untouched-diff", "2,3", "untouched-double")
            self.assertEqual(proc2.returncode, 1, proc2.stdout + proc2.stderr)
            self.assertEqual(calls2, 3)
            rep2 = json.loads(rp2.read_text(encoding="utf-8"))
            self.assertEqual(rep2["summary"]["verdict"], "INCONCLUSIVE")
            self.assertEqual(rep2["summary"]["timeout_retries"]["total"], 1)
            self.assertEqual(rep2["summary"]["timeout_retries"]["recovered"], 0)
            self.assertEqual(rep2["summary"]["timeout_retries"]["exhausted"], 1)
            self.assertEqual(rep2["scenarios"][0]["arm_b"]["infra_loss"], 1)

            # Case 3: Touched canary, Arm B times out (call #2) -> NOT retried (2 calls total) -> INCONCLUSIVE.
            proc3, calls3, rp3 = run_case("touched-diff", "2", "touched-no-retry")
            self.assertEqual(proc3.returncode, 1, proc3.stdout + proc3.stderr)
            self.assertEqual(calls3, 2)
            rep3 = json.loads(rp3.read_text(encoding="utf-8"))
            self.assertEqual(rep3["summary"]["verdict"], "INCONCLUSIVE")
            self.assertEqual(rep3["summary"]["timeout_retries"]["total"], 0)
            self.assertEqual(rep3["scenarios"][0]["touched"], True)
            self.assertEqual(rep3["scenarios"][0]["arm_b"]["infra_loss"], 1)

            # Case 4 & 5: Landed stale tier="target" on main:
            #   - Default suite on unrelated diff -> demoted to effective_tier="canary", PASSes even though Arm A passed.
            #   - Explicit --suite target with timeout -> stays active target and is NOT retried (2 calls total).
            subprocess.run(["git", "-C", str(repo), "checkout", "-q", "main"], check=True)
            stale_scen = json.loads((sdir / "07-disputed-review-replay.json").read_text(encoding="utf-8"))
            stale_scen["tier"] = "target"
            (sdir / "07-disputed-review-replay.json").write_text(json.dumps(stale_scen), encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "commit", "-qam", "mark stale target on main"], check=True)
            subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "unrelated-on-stale", "main"], check=True)
            (repo / "adapters" / "harnesses" / "demo.md").write_text("# Demo v3\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "commit", "-qam", "unrelated edit"], check=True)

            c4 = tmp / "counter-stale-demote.txt"
            art4 = tmp / "art-stale-demote"
            env4 = MOD.clean_git_env()
            env4["PATH"] = f"{stub_bin}{os.pathsep}{env4.get('PATH', '')}"
            env4["STUB_COUNTER_FILE"] = str(c4)
            env4["STUB_TIMEOUT_CALLS"] = ""
            proc4 = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(repo),
                    "--base-ref",
                    "main",
                    "--candidate-ref",
                    "unrelated-on-stale",
                    "--harness",
                    "omp",
                    "--judge-harness",
                    "none",
                    "--trials",
                    "1",
                    "--artifacts-dir",
                    str(art4),
                    "--json",
                ],
                env=env4,
                text=True,
                capture_output=True,
                timeout=120,
            )
            self.assertEqual(proc4.returncode, 0, proc4.stdout + proc4.stderr)
            rep4 = json.loads((art4 / "replay-report.json").read_text(encoding="utf-8"))
            self.assertEqual(rep4["summary"]["verdict"], "PASS")
            self.assertEqual(rep4["scenarios"][0]["tier"], "target")
            self.assertEqual(rep4["scenarios"][0]["effective_tier"], "canary")
            self.assertTrue(rep4["scenarios"][0]["tier_demoted"])
            self.assertEqual(len(rep4["summary"]["demoted_targets"]), 1)
            self.assertIn("target->canary", MOD.render_human_report(rep4))

            # Explicit --suite target on timeout -> active target, NOT retried.
            c5 = tmp / "counter-target-no-retry.txt"
            art5 = tmp / "art-target-no-retry"
            env5 = MOD.clean_git_env()
            env5["PATH"] = f"{stub_bin}{os.pathsep}{env5.get('PATH', '')}"
            env5["STUB_COUNTER_FILE"] = str(c5)
            env5["STUB_TIMEOUT_CALLS"] = "2"
            proc5 = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(repo),
                    "--base-ref",
                    "main",
                    "--candidate-ref",
                    "unrelated-on-stale",
                    "--suite",
                    "target",
                    "--harness",
                    "omp",
                    "--judge-harness",
                    "none",
                    "--trials",
                    "1",
                    "--artifacts-dir",
                    str(art5),
                    "--json",
                ],
                env=env5,
                text=True,
                capture_output=True,
                timeout=120,
            )
            self.assertEqual(proc5.returncode, 1, proc5.stdout + proc5.stderr)
            self.assertEqual(int(c5.read_text()), 2)
            rep5 = json.loads((art5 / "replay-report.json").read_text(encoding="utf-8"))
            self.assertEqual(rep5["scenarios"][0]["effective_tier"], "target")
            self.assertFalse(rep5["scenarios"][0]["tier_demoted"])
            self.assertEqual(rep5["summary"]["timeout_retries"]["total"], 0)
            self.assertEqual(rep5["scenarios"][0]["arm_b"]["infra_loss"], 1)


if __name__ == "__main__":
    unittest.main()
