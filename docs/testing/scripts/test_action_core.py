"""Tests for the action-first core: actions: records, five roles and the legacy setup upgrade."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
CHECK_VAULT = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts" / "check-vault"
OPEN_TASKS = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts" / "open-tasks"
ROLES_DIR = REPO_ROOT / "roles"
FIXTURE_SETUP = REPO_ROOT / "docs" / "testing" / "fixture" / "local" / "Laima" / "setup.md"
FIXED_NOW = "2026-12-03 18:00"

LEGACY_ROLES = """| Role | Usual | Raised | When the usual provider is running short |
|-|-|-|-|
| Laima | Claude Code, opus, high | | |
| planner | Claude Code, opus, high | Claude Code, fable, high | Codex, gpt-6.2-sol, high |
| builder | Codex, gpt-6.2-sol, high | Claude Code, opus, high | Claude Code, opus, high |
| lead | | | |
| investigator | Claude Code, opus, high | | Codex, gpt-6.2-sol, high |
| researcher | Codex, gpt-6.2-sol, medium | | Claude Code, opus, high |
| advisor (on request) | The provider the main session did not use: opus or gpt-6.2-sol, high | | |
| reviewer | The provider the builder did not use: opus or gpt-6.2-sol, high | | A new session on the builder's provider |
"""


def run_vault(*args: str) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["LAIMA_CLOCK_NOW"] = FIXED_NOW
    return subprocess.run(
        [sys.executable, str(CHECK_VAULT), *args], env=env, text=True, capture_output=True
    )


def write_record(path: Path, steps_line: str, outcome: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "---\n"
        f"id: {path.stem}\n"
        f"{steps_line}\n"
        "opened: 2026-12-03 10:00\n"
        "closed: 2026-12-03 11:00\n"
        f"outcome: {outcome}\n"
        "worktree:\n"
        "sessions: []\n"
        "---\n",
        encoding="utf-8",
    )


def make_vault(root: Path, roles_table: str) -> Path:
    vault = root / "vault"
    (vault / "work" / "archive").mkdir(parents=True)
    (vault / "Laima" / "log").mkdir(parents=True)
    (vault / "Laima" / "setup.md").write_text(
        "---\nupdated: 2026-12-03\n---\n# Setup\n\n## Roles\n" + roles_table + "\n## Workspaces\n",
        encoding="utf-8",
    )
    return vault


def fixture_roles_table() -> str:
    text = FIXTURE_SETUP.read_text(encoding="utf-8")
    section = text.split("## Roles\n", 1)[1].split("\n## ", 1)[0]
    return "\n".join(ln for ln in section.splitlines() if ln.startswith("|")) + "\n"


class ActionsFrontmatterTests(unittest.TestCase):
    def test_read_only_actions_closed_delivered_warn(self) -> None:
        cases = (
            ("actions: [investigate, plan]", True),
            ("actions: research", True),
            ("actions: explore, verify", True),
            ("actions: [plan, build, review, verify, ship]", False),
            ("actions: [triage]", False),
            # actions: wins over a stale legacy workflow: line.
            ("actions: [build]\nworkflow: investigate", False),
            ("workflow: investigate", True),
            ("workflow: planned-build", False),
            # A block list reads like the inline form.
            ("workflow: build\nactions:\n  - investigate\n  - plan", True),
            ("workflow: investigate\nactions:\n  - build", False),
        )
        with tempfile.TemporaryDirectory() as td:
            for i, (steps, warns) in enumerate(cases):
                with self.subTest(steps=steps):
                    rec = Path(td) / "work" / f"2026-12-03-case{i}.md"
                    write_record(rec, steps, "delivered")
                    res = run_vault("--record", str(rec))
                    self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                    self.assertEqual("workflow-outcome-mismatch" in res.stdout, warns, res.stdout)
                    answered = Path(td) / "work" / f"2026-12-03-ans{i}.md"
                    write_record(answered, steps, "answered")
                    self.assertNotIn("workflow-outcome-mismatch", run_vault("--record", str(answered)).stdout)

    def test_open_tasks_prints_workflow_then_differing_actions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            for tid, line in (
                ("2026-12-01-new-style", "actions: [plan, build]"),
                ("2026-12-01-old-style", "workflow: investigate"),
                ("2026-12-01-both", "workflow: build\nactions: [investigate]"),
                ("2026-12-01-block", "workflow: build\nactions:\n  - investigate\n  - plan"),
            ):
                (work / f"{tid}.md").write_text(
                    f"---\nid: {tid}\nproject: demo\n{line}\nopened: 2026-12-01 10:00\n"
                    "closed:\noutcome:\nsessions: []\n---\n",
                    encoding="utf-8",
                )
            proc = subprocess.run([str(OPEN_TASKS), str(work)], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("2026-12-01-new-style  demo, [plan, build]", proc.stdout)  # no workflow: line
            self.assertIn("2026-12-01-old-style  demo, investigate", proc.stdout)
            # Neither field hides the other.
            self.assertIn("2026-12-01-both  demo, build [investigate]", proc.stdout)
            self.assertIn("2026-12-01-block  demo, build [investigate, plan]", proc.stdout)


class LegacySetupUpgradeTests(unittest.TestCase):
    def test_core_has_exactly_five_postures(self) -> None:
        names = sorted(p.stem for p in ROLES_DIR.glob("*.md") if p.name != "AGENTS.md")
        self.assertEqual(names, ["advisor", "fast-worker", "lead", "reviewer", "worker"])

    def test_legacy_setup_flags_retired_rows_until_upgraded(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = make_vault(Path(td), LEGACY_ROLES)
            res = run_vault("--vault", str(vault), "--roles-dir", str(ROLES_DIR), "--strict")
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            for role, target in (
                ("builder", "worker"),
                ("planner", "worker (plan)"),
                ("investigator", "worker (investigate)"),
                ("researcher", "worker (research)"),
            ):
                self.assertIn(f'retired role "{role}" still has a row in "## Roles" (now "{target}")', res.stdout)
            self.assertIn('core role "worker"', res.stdout)
            self.assertIn('core role "fast-worker"', res.stdout)

    def test_upgraded_fixture_setup_keeps_every_choice_and_passes(self) -> None:
        upgraded = fixture_roles_table()
        legacy_cells = {}
        for line in LEGACY_ROLES.splitlines()[2:]:
            cells = [c.strip() for c in line.strip("|").split("|")]
            legacy_cells[cells[0]] = cells[1:]
        new_cells = {}
        for line in upgraded.splitlines()[2:]:
            cells = [c.strip() for c in line.strip("|").split("|")]
            new_cells[cells[0]] = cells[1:]
        mapping = {
            "builder": "worker",
            "planner": "worker (plan)",
            "investigator": "worker (investigate)",
            "researcher": "worker (research)",
        }
        for old, cells in legacy_cells.items():
            with self.subTest(row=old):
                self.assertEqual(new_cells[mapping.get(old, old)], cells)
        self.assertEqual(new_cells["fast-worker"], ["", "", ""])
        self.assertEqual(new_cells["lead"], ["", "", ""])
        with tempfile.TemporaryDirectory() as td:
            vault = make_vault(Path(td), upgraded)
            res = run_vault("--vault", str(vault), "--roles-dir", str(ROLES_DIR), "--strict")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


    def test_qualified_legacy_rows_flag_until_migrated_with_cells_kept(self) -> None:
        legacy = LEGACY_ROLES + (
            "| investigator (bounded sweep) | Codex, gpt-6.2-sol, medium | | |\n"
            "| researcher (bounded gatherer) | Codex, gpt-6.2-mini, low | | Claude Code, sonnet, medium |\n"
        )
        migrated = fixture_roles_table() + (
            "| worker (investigate, bounded sweep) | Codex, gpt-6.2-sol, medium | | |\n"
            "| worker (research, bounded gatherer) | Codex, gpt-6.2-mini, low | | Claude Code, sonnet, medium |\n"
        )
        with tempfile.TemporaryDirectory() as td:
            only_qualified = "\n".join(
                ln for ln in legacy.splitlines()
                if not re.match(r"\| (planner|builder|investigator|researcher) \|", ln)
            ) + "\n"
            res = run_vault("--vault", str(make_vault(Path(td) / "a", only_qualified)),
                            "--roles-dir", str(ROLES_DIR), "--strict")
            self.assertEqual(res.returncode, 1, res.stdout)
            self.assertIn('retired role "investigator"', res.stdout)
            self.assertIn('retired role "researcher"', res.stdout)
            res = run_vault("--vault", str(make_vault(Path(td) / "b", migrated)),
                            "--roles-dir", str(ROLES_DIR), "--strict")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        # set-up names the qualified form, so following it reaches the passing table.
        setup_skill = (REPO_ROOT / ".agents" / "skills" / "set-up" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("`investigator (bounded sweep)` becomes `worker (investigate, bounded sweep)`", setup_skill)


class CoreReferenceTests(unittest.TestCase):
    STALE = re.compile(r"roles/(builder|planner|investigator|researcher)\.md|§ The brief item|`launch` item 8")

    def test_instruction_files_point_to_no_retired_paths(self) -> None:
        files = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "ls-files", "*.md", "*.toml"],
            text=True, capture_output=True, check=True,
        ).stdout.split()
        hits = []
        for rel in files:
            # local/Laima/ names the user's own workflows/ folder, which stays supported.
            if rel.startswith("docs/testing/") or rel == "docs/model-routing-2026-12.md":
                continue
            for n, line in enumerate((REPO_ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
                if self.STALE.search(line):
                    hits.append(f"{rel}:{n}: {line.strip()}")
        self.assertEqual(hits, [])

    def test_workflows_orchestrate_actions_and_roles(self) -> None:
        wf_dir = REPO_ROOT / "workflows"
        index = (wf_dir / "AGENTS.md").read_text(encoding="utf-8")
        actions = {p.stem for p in (REPO_ROOT / "actions").glob("*.md") if p.name != "AGENTS.md"}
        roles = {p.stem for p in ROLES_DIR.glob("*.md") if p.name != "AGENTS.md"}
        # Every legacy workflow: value stays a real workflow, so old records keep resolving.
        for legacy in ("answer", "investigate", "research", "build", "planned-build", "review"):
            self.assertTrue((wf_dir / f"{legacy}.md").is_file(), legacy)
        for wf in sorted(wf_dir.glob("*.md")):
            if wf.name == "AGENTS.md":
                continue
            text = wf.read_text(encoding="utf-8")
            with self.subTest(workflow=wf.name):
                self.assertIn(f"`{wf.name}`", index)
                for head in ("**Use when**", "**Steps**", "**Done when**"):
                    self.assertIn(head, text)
                for named in re.findall(r"`([a-z-]+)`", text):
                    if named in actions | roles | {"answered", "delivered", "finish"} or named.endswith(".md"):
                        continue
                    self.fail(f"{wf.name} names unknown action or role `{named}`")
        self.assertIn("workflows/AGENTS.md", (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8"))

    @staticmethod
    def led_actions(text: str) -> list:
        """The action each numbered step leads with, in step order."""
        steps = text.split("**Steps**", 1)[1].split("**Done when**", 1)[0]
        return re.findall(r"(?m)^[0-9]+\. `([a-z-]+)`", steps)

    def test_a_workflow_is_an_answer_exactly_when_its_steps_change_nothing(self) -> None:
        # check-vault judges a closed record's outcome from workflow: through NON_DELIVERY_WORKFLOWS, and from
        # actions: through READ_ONLY_ACTIONS. A workflow whose steps lead with read-only actions only must be in
        # the first set, and one that leads with build, ship or triage must not, or the two fields disagree.
        loader = importlib.machinery.SourceFileLoader("check_vault_sets", str(CHECK_VAULT))
        cv = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        kept, sys.dont_write_bytecode = sys.dont_write_bytecode, True  # no __pycache__ beside the script
        try:
            loader.exec_module(cv)
        finally:
            sys.dont_write_bytecode = kept
        for wf in sorted((REPO_ROOT / "workflows").glob("*.md")):
            if wf.name == "AGENTS.md":
                continue
            text = wf.read_text(encoding="utf-8")
            led = self.led_actions(text)
            with self.subTest(workflow=wf.name, led=led):
                self.assertTrue(set(led) <= set(cv.READ_ONLY_ACTIONS) | {"build", "ship", "triage"}, led)
                changes_nothing = all(a in cv.READ_ONLY_ACTIONS for a in led)
                self.assertEqual(wf.stem in cv.NON_DELIVERY_WORKFLOWS, changes_nothing)
                done_when = text.split("**Done when**", 1)[1]
                self.assertEqual("`answered`" in done_when, changes_nothing)

    def test_no_workflow_ships_before_review_and_verify_or_builds_before_its_plan(self) -> None:
        for wf in sorted((REPO_ROOT / "workflows").glob("*.md")):
            if wf.name == "AGENTS.md":
                continue
            led = self.led_actions(wf.read_text(encoding="utf-8"))
            with self.subTest(workflow=wf.name, led=led):
                for before, after in (("review", "ship"), ("verify", "ship"), ("plan", "build")):
                    if before in led and after in led:
                        self.assertLess(led.index(before), led.index(after))
                if "ship" in led:
                    self.assertTrue({"review", "verify"} <= set(led), "a workflow ships without review and verify")

    def test_every_action_and_guide_is_reachable_from_root(self) -> None:
        root = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        index = (REPO_ROOT / "actions" / "AGENTS.md").read_text(encoding="utf-8")
        for action in sorted((REPO_ROOT / "actions").glob("*.md")):
            if action.name != "AGENTS.md":
                self.assertIn(f"`{action.name}`", index, action.name)
        for guide in ("briefing", "delegation"):
            self.assertIn(f"guides/{guide}.md", root)
        linked = "".join(
            p.read_text(encoding="utf-8")
            for p in list((REPO_ROOT / "guides").glob("*.md")) + list((REPO_ROOT / "actions").glob("*.md"))
            + list((REPO_ROOT / ".agents" / "skills" / "launch").glob("*.md"))
        )
        for guide in ("verification", "context-handoffs"):
            self.assertIn(f"{guide}.md", linked)


if __name__ == "__main__":
    unittest.main()
