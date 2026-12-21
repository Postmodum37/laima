"""Tests for docs/testing/laima-eval.

Integration tests run the real script against a synthetic fake repo (stub
check-core/check-vault/open-tasks/make-fixture and a copy of the real
measure-context), so Gate 4 never recurses into this suite. Tier 5B tests
use a local http.server stub; no real network calls are made.
"""

from __future__ import annotations

import atexit
import contextlib
import importlib.machinery
import io
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / "docs" / "testing" / "laima-eval"
MEASURE_SRC = (
    REPO_ROOT / ".agents" / "skills" / "hygiene" / "scripts" / "measure-context"
)


CHECK_CORE_SRC = (
    REPO_ROOT / ".agents" / "skills" / "authoring" / "scripts" / "check-core"
)


_MOD = None


def load_module():
    global _MOD
    if _MOD is not None:
        return _MOD
    loader = importlib.machinery.SourceFileLoader("laima_eval", str(SCRIPT))
    spec = importlib.util.spec_from_loader("laima_eval", loader)
    mod = importlib.util.module_from_spec(spec)
    kept, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = kept
    _MOD = mod
    return mod


CHECK_CORE_STUB = '''#!/usr/bin/env python3
import json, os, subprocess, sys
from pathlib import Path
argv = sys.argv[1:]
repo = Path(__file__).resolve().parents[4]
if "--repo" in argv:
    idx = argv.index("--repo")
    if idx + 1 < len(argv):
        repo = Path(argv[idx + 1])
(repo.parent / "check-core-argv.json").write_text(json.dumps(argv), encoding="utf-8")
if os.environ.get("FAKE_CHECK_CORE_EXIT") == "1":
    print("ERROR fake: boom - broken")
    print("FAIL (1 error(s), 0 warning(s))")
    sys.exit(1)
allow_dirty = "--allow-dirty" in argv or "--files-only" in argv
if not allow_dirty:
    st = subprocess.run(
        ["git", "-C", str(repo), "status", "--porcelain"],
        text=True,
        capture_output=True,
    )
    if st.stdout.strip():
        print("ERROR working-tree: dirty-tree — uncommitted changes present")
        print("FAIL (1 error(s), 0 warning(s))")
        sys.exit(1)
print("PASS (0 error(s), 0 warning(s))")
'''

CHECK_VAULT_STUB = '''#!/usr/bin/env python3
import sys
from pathlib import Path
repo = Path(__file__).resolve().parents[4]
control = repo.parent / "check-vault-output.txt"
if not control.is_file():
    control = repo / "check-vault-output.txt"
if not control.is_file():
    control = None
if control is None:
    print("OK (0 errors, 0 warnings)")
    sys.exit(0)
text = control.read_text()
print(text, end="" if text.endswith("\\n") else "\\n")
sys.exit(1 if "ERROR" in text else 0)
'''

OPEN_TASKS_STUB = '''#!/usr/bin/env python3
import os, sys
from pathlib import Path
needs = "--needs-user" in sys.argv
name = "fake-open-tasks-needs-user.txt" if needs else "fake-open-tasks.txt"
err_name = "fake-open-tasks-needs-user-stderr.txt" if needs else "fake-open-tasks-stderr.txt"
repo = Path(__file__).resolve().parents[4]
control = repo.parent / name
if not control.is_file():
    control = repo / name
if control.is_file():
    sys.stdout.write(control.read_text())
err_control = repo.parent / err_name
if err_control.is_file():
    sys.stderr.write(err_control.read_text())
if os.environ.get("FAKE_OPEN_TASKS_EXIT") == "1":
    sys.exit(1)
'''

MAKE_FIXTURE_STUB = '''#!/usr/bin/env python3
import os, sys
from pathlib import Path
home = Path(os.environ["LAIMA_TESTING_HOME"])
slot = home / "slot-99"
local = slot / "laima" / "local"
(local / "work").mkdir(parents=True, exist_ok=True)
(local / "Laima").mkdir(parents=True, exist_ok=True)
for rel in ("persona.md", "user.md", "setup.md", "index.md"):
    (local / "Laima" / rel).write_text("# canned\\n", encoding="utf-8")
print(slot)
'''


def skill_files(name: str, marker: str = "") -> Dict[str, str]:
    return {
        f".agents/skills/{name}/SKILL.md": (
            f"---\nname: {name}\n"
            f"description: Use for {name} tasks.{marker}\n---\nBody for {name}.\n"
        ),
        f".agents/skills/{name}/cases.md": (
            f"# Trigger cases: {name}\n\n"
            "Should start the skill:\n\n"
            f'- "{name} task one."\n'
            f'- "{name} task two."\n'
            f'- "{name} task three."\n\n'
            "Near misses, with what handles each:\n\n"
            f'- "other near one" \u2192 `other`.\n'
            f'- "other near two" \u2192 `other`.\n'
            f'- "unrelated thing" \u2192 Answer workflow.\n'
        ),
    }


_TEMPLATE_ROOT = None


class FakeRepo:
    """A synthetic repo, copied per test from one template built per process.

    Building the template costs a git init+commit; every test then gets a
    pristine copytree (its .git and files byte-identical) instead of paying
    that again. The template itself is never mutated: tests write only to
    their own copy and to control files beside it under self.root.
    """

    def __init__(self, root: Path) -> None:
        global _TEMPLATE_ROOT
        self.root = root
        self.repo = root / "repo"
        self.home = root / "home"
        if _TEMPLATE_ROOT is None:
            # Global set only after a successful build; atexit removes the
            # template at process exit instead of leaking it per run.
            tmp = Path(tempfile.mkdtemp(prefix="laima-eval-template-"))
            template = object.__new__(FakeRepo)
            template.root = tmp
            template.repo = tmp / "repo"
            template.home = tmp / "home"
            template.home.mkdir(parents=True)
            try:
                template.build()
            except BaseException:
                shutil.rmtree(tmp, ignore_errors=True)
                raise
            atexit.register(shutil.rmtree, tmp, ignore_errors=True)
            _TEMPLATE_ROOT = tmp
        shutil.copytree(_TEMPLATE_ROOT / "repo", self.repo, symlinks=True)
        self.home.mkdir(parents=True)

    def write(self, rel: str, text: str, executable: bool = False) -> Path:
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        if executable:
            path.chmod(0o755)
        return path

    def build(self) -> None:
        agents = (
            "# Laima\n\n## Skills\n\n"
            "| When | Skill |\n|-|-|\n"
            "| Alpha tasks | `alpha` |\n"
            "| Beta tasks | `beta` |\n"
            "| Authoring tasks | `authoring` |\n"
            "| Hygiene tasks | `hygiene` |\n"
            "| Wrap-up tasks | `wrap-up` |\n\n"
            "## Other\n\nText.\n"
        )
        self.write(".gitignore", "__pycache__/\n*.pyc\n")
        self.write("AGENTS.md", agents)
        self.write("persona.md", "Persona.\n")
        self.write("local/Laima/AGENTS.md", "Local guide.\n")
        for name in ("alpha", "beta", "authoring", "hygiene", "wrap-up"):
            for rel, text in skill_files(name).items():
                self.write(rel, text)
        self.write(
            ".agents/skills/authoring/scripts/check-core", CHECK_CORE_STUB, True
        )
        self.write(".agents/skills/wrap-up/scripts/check-vault", CHECK_VAULT_STUB, True)
        self.write(".agents/skills/wrap-up/scripts/open-tasks", OPEN_TASKS_STUB, True)
        self.write("docs/testing/make-fixture", MAKE_FIXTURE_STUB, True)
        self.write(
            ".agents/skills/hygiene/scripts/measure-context",
            MEASURE_SRC.read_text(encoding="utf-8"),
            True,
        )
        self.write("adapters/harnesses/tool.md", "# Tool\n")
        self.write("adapters/multiplexers/tool.md", "# Tool\n")
        self.write(
            "docs/testing/scripts/test_fake.py",
            "import unittest\n\n"
            "class FakeTests(unittest.TestCase):\n"
            "    def test_ok(self):\n        self.assertTrue(True)\n",
        )
        self.git("init", "-b", "main", "-q")
        self.git("config", "user.email", "t@example.invalid")
        self.git("config", "user.name", "Tester")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "init")

    def git(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["git", "-C", str(self.repo), *args], text=True, capture_output=True, check=True
        )

    def run_eval(
        self, *extra: str, env_extra: Optional[Dict[str, str]] = None
    ) -> subprocess.CompletedProcess:
        env = os.environ.copy()
        for key in list(env):
            if key.startswith("LAIMA_EVAL_") or key == "FREEHAND_PRE_BASH_GUARD":
                del env[key]
        if env_extra:
            env.update(env_extra)
        cmd = [
            sys.executable,
            str(SCRIPT),
            "--repo",
            str(self.repo),
            "--home",
            str(self.home),
            "--base-ref",
            "main",
            "--json",
            *extra,
        ]
        return subprocess.run(cmd, text=True, capture_output=True, env=env)

    def payload(self, *extra: str, env_extra: Optional[Dict[str, str]] = None) -> Dict:
        proc = self.run_eval(*extra, env_extra=env_extra)
        return proc, json.loads(proc.stdout)


class LaimaEvalIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.fake = FakeRepo(Path(self._tmp.name))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_happy_path_fixture_vault(self) -> None:
        proc, data = self.fake.payload()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(data["ok"])
        self.assertEqual(data["base_ref"], "main")
        self.assertEqual(
            set(data["gates"]), {"core", "budget", "vault", "tests", "triggers"}
        )
        budget = data["gates"]["budget"]
        self.assertEqual(budget["delta_core_startup_bytes"], 0)
        self.assertIsNone(budget["waiver"])
        vault = data["gates"]["vault"]
        self.assertEqual(vault["mode"], "fixture")
        self.assertEqual(vault["errors"], 0)
        self.assertEqual(vault["non_archive_warnings"], 0)
        self.assertEqual(vault["needs_archive_warnings"], 0)
        tests = data["gates"]["tests"]
        self.assertGreaterEqual(tests["total_run"], 1)
        trig = data["gates"]["triggers"]
        self.assertTrue(trig["lint_ok"], trig)
        self.assertFalse(trig["eval_run"])
        self.assertEqual(trig["skills"], 5)
        self.assertEqual(trig["cases_pos"], 15)
        self.assertEqual(trig["cases_neg"], 15)

    def test_cli_usage_errors_exit_2(self) -> None:
        cases = [
            ["--repo", str(Path(self._tmp.name) / "nope")],
            ["--repo", str(self.fake.repo), "--vault", str(Path(self._tmp.name) / "nope")],
            [
                "--repo",
                str(self.fake.repo),
                "--base-ref",
                "no-such-ref",
            ],
            [
                "--repo",
                str(self.fake.repo),
                "--triggers-base-compare",
            ],
            ["--repo", str(self.fake.repo), "--triggers"],
            ["--repo", str(self.fake.repo), "--bogus-flag"],
        ]
        for argv in cases:
            with self.subTest(argv=argv):
                env = os.environ.copy()
                for key in list(env):
                    if key.startswith("LAIMA_EVAL_"):
                        del env[key]
                proc = subprocess.run(
                    [sys.executable, str(SCRIPT), *argv],
                    text=True,
                    capture_output=True,
                    env=env,
                )
                self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)

    def test_gate1_core_fail(self) -> None:
        proc, data = self.fake.payload(env_extra={"FAKE_CHECK_CORE_EXIT": "1"})
        self.assertEqual(proc.returncode, 1)
        self.assertFalse(data["ok"])
        self.assertFalse(data["gates"]["core"]["ok"])
        self.assertGreaterEqual(data["gates"]["core"]["errors"], 1)

    def test_budget_positive_delta_fails_without_waiver_passes_with(self) -> None:
        persona = self.fake.repo / "persona.md"
        persona.write_text(persona.read_text() + "Extra growth line.\n")

        # Without --allow-dirty, dirty work fails core independently of budget waiver.
        proc, data = self.fake.payload()
        self.assertEqual(proc.returncode, 1)
        self.assertFalse(data["gates"]["core"]["ok"])
        self.assertFalse(data["gates"]["budget"]["ok"])
        self.assertGreater(data["gates"]["budget"]["delta_core_startup_bytes"], 0)

        proc, data = self.fake.payload("--allow-budget-growth", "test waiver")
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertFalse(data["gates"]["core"]["ok"])
        self.assertTrue(data["gates"]["budget"]["ok"])
        self.assertEqual(data["gates"]["budget"]["waiver"], "test waiver")

        proc, data = self.fake.payload(
            "--allow-dirty", "--allow-budget-growth", "test waiver"
        )
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertTrue(data["gates"]["core"]["ok"])
        self.assertTrue(data["gates"]["budget"]["ok"])
        self.assertEqual(data["gates"]["budget"]["waiver"], "test waiver")

    def test_budget_negative_delta_passes(self) -> None:
        persona = self.fake.repo / "persona.md"
        persona.write_text("P.\n")
        budget = self.budget_gate()
        self.assertTrue(budget["ok"], budget)
        self.assertLess(budget["delta_core_startup_bytes"], 0)

    def test_budget_ceiling_enforced_even_with_waiver(self) -> None:
        agents = self.fake.repo / "AGENTS.md"
        agents.write_text(agents.read_text() + "x\n" * 12000)
        budget = self.budget_gate(waiver="test waiver")
        self.assertFalse(budget["ok"])
        self.assertTrue(any("AGENTS.md" in v for v in budget["violations"]))

    def test_adapter_warn_and_fail(self) -> None:
        tool = self.fake.repo / "adapters" / "harnesses" / "tool.md"
        tool.write_text("x" * 21000)
        budget = self.budget_gate()
        self.assertTrue(
            any("adapter warning" in w for w in budget["warnings"]), budget["warnings"]
        )
        self.assertTrue(budget["ok"])

        tool.write_text("x" * 25000)
        budget = self.budget_gate(waiver="w")
        self.assertFalse(budget["ok"])

    def make_live_vault(self) -> Path:
        vault = Path(self._tmp.name) / "livevault"
        (vault / "work").mkdir(parents=True)
        (vault / "Laima").mkdir(parents=True)
        (vault / "Laima" / "index.md").write_text("# Index\n")
        for rel in ("persona.md", "user.md", "setup.md"):
            (vault / "Laima" / rel).write_text("small\n")
        return vault

    # In-process gate calls for tests that assert one gate's dict: the same
    # gate functions main() runs, minus the other four gates' subprocesses.
    # Full-payload subprocess coverage stays in the happy-path, core-fail,
    # budget-waiver, relative-path, argv-forwarding and real-check-core
    # tests, plus the trigger tests named there.
    def vault_gate(
        self, vault: Path, strict: bool = False, env_extra: Optional[Dict[str, str]] = None
    ) -> Dict:
        mod = load_module()
        with patch.dict(os.environ, env_extra or {}, clear=False):
            return mod.gate_vault(self.fake.repo, mod.VaultContext("live", vault, strict))

    def resolved_vault_gate(self) -> Dict:
        mod = load_module()
        ctx = mod.resolve_vault(self.fake.repo, None, False)
        try:
            return mod.gate_vault(self.fake.repo, ctx)
        finally:
            ctx.cleanup()

    def budget_gate(
        self, waiver: Optional[str] = None, vault: Optional[Path] = None
    ) -> Dict:
        mod = load_module()
        ctx = mod.resolve_vault(self.fake.repo, vault, False)
        try:
            return mod.gate_budget(
                self.fake.repo, self.fake.home, "main", ctx.path, ctx.mode, waiver
            )
        finally:
            ctx.cleanup()

    def run_tests_gate(self, extra=()) -> Dict:
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("FREEHAND_PRE_BASH_GUARD", None)
            return load_module().gate_tests(self.fake.repo, list(extra), "main")

    def test_vault_live_needs_archive_warn_passes_unless_strict(self) -> None:
        vault = self.make_live_vault()
        (self.fake.root / "check-vault-output.txt").write_text(
            "WARN work/old.md: needs-archive \u2014 closed today\n"
            "OK (0 errors, 1 warnings)\n"
        )
        proc, data = self.fake.payload("--vault", str(vault))
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(data["gates"]["vault"]["mode"], "live")
        self.assertEqual(data["gates"]["vault"]["needs_archive_warnings"], 1)
        self.assertTrue(data["gates"]["vault"]["ok"])

        proc, data = self.fake.payload("--vault", str(vault), "--vault-strict")
        self.assertEqual(proc.returncode, 1)
        self.assertFalse(data["gates"]["vault"]["ok"])

    def test_vault_live_non_archive_warn_and_error_fail(self) -> None:
        vault = self.make_live_vault()
        (self.fake.root / "check-vault-output.txt").write_text(
            "WARN work/x.md: unanswered-question \u2014 Q open\nOK (0 errors, 1 warnings)\n"
        )
        gate = self.vault_gate(vault)
        self.assertFalse(gate["ok"], gate)
        self.assertEqual(gate["non_archive_warnings"], 1)

        (self.fake.root / "check-vault-output.txt").write_text(
            "ERROR work/x.md: id-mismatch \u2014 bad\nFAIL (1 errors, 0 warnings)\n"
        )
        gate = self.vault_gate(vault)
        self.assertFalse(gate["ok"], gate)
        self.assertEqual(gate["errors"], 1)

    def test_vault_open_tasks_unreadable_and_ghost_id_fail(self) -> None:
        vault = self.make_live_vault()
        (vault / "work" / "2020-01-01-real.md").write_text("record\n")
        (self.fake.root / "check-vault-output.txt").write_text("OK (0 errors, 0 warnings)\n")
        (self.fake.root / "fake-open-tasks.txt").write_text(
            "unreadable  work/bad.md  (empty file)\n"
        )
        gate = self.vault_gate(vault)
        self.assertFalse(gate["ok"], gate)
        self.assertFalse(gate["open_tasks_ok"])

        (self.fake.root / "fake-open-tasks.txt").write_text("")
        (self.fake.root / "fake-open-tasks-needs-user.txt").write_text(
            "2020-01-01-real\n2020-01-01-ghost\n"
        )
        gate = self.vault_gate(vault)
        self.assertFalse(gate["ok"], gate)
        self.assertFalse(gate["open_tasks_ok"])
        self.assertEqual(gate["needs_user_count"], 2)

    def test_vault_vacuous_output_fails_closed(self) -> None:
        vault = self.make_live_vault()
        (self.fake.root / "check-vault-output.txt").write_text("no report\n")
        gate = self.vault_gate(vault)
        self.assertFalse(gate["ok"], gate)
        self.assertTrue(
            any("summary" in f or "footer" in f for f in gate["findings"]), gate["findings"]
        )

    def test_vault_footer_must_be_last_line_and_ok(self) -> None:
        vault = self.make_live_vault()
        control = self.fake.root / "check-vault-output.txt"
        control.write_text(
            "OK (0 errors, 0 warnings)\nchecker stopped before vault walk\n"
        )
        gate = self.vault_gate(vault)
        self.assertFalse(gate["ok"], gate)

        control.write_text("FAIL (0 errors, 0 warnings)\n")
        gate = self.vault_gate(vault)
        self.assertFalse(gate["ok"], gate)
        self.assertTrue(
            any("status FAIL" in f for f in gate["findings"]), gate["findings"]
        )

    def test_vault_missing_check_vault_fails(self) -> None:
        vault = self.make_live_vault()
        (self.fake.repo / ".agents/skills/wrap-up/scripts/check-vault").unlink()
        gate = self.vault_gate(vault)
        self.assertFalse(gate["ok"], gate)
        self.assertTrue(
            any("missing" in f for f in gate["findings"]), gate["findings"]
        )

    def test_vault_crashed_check_vault_fails_closed(self) -> None:
        vault = self.make_live_vault()
        crash = self.fake.repo / ".agents/skills/wrap-up/scripts/check-vault"
        crash.write_text(
            "#!/usr/bin/env python3\nraise RuntimeError('boom crash')\n"
        )
        crash.chmod(0o755)
        gate = self.vault_gate(vault)
        self.assertFalse(gate["ok"], gate)
        self.assertTrue(
            any("exited" in f or "boom" in f for f in gate["findings"]), gate["findings"]
        )

    def test_vault_rule_parsing_ignores_detail_text(self) -> None:
        vault = self.make_live_vault()
        (self.fake.root / "check-vault-output.txt").write_text(
            "WARN work/x.md: unanswered-question \u2014 mentions needs-archive here\n"
            "OK (0 errors, 1 warnings)\n"
        )
        gate = self.vault_gate(vault)
        self.assertFalse(gate["ok"], gate)
        self.assertEqual(gate["non_archive_warnings"], 1)
        self.assertEqual(gate["needs_archive_warnings"], 0)
        self.assertFalse(gate["ok"])

    def test_relative_paths_resolve_against_caller_cwd(self) -> None:
        ext = Path(self._tmp.name) / "exttests"
        ext.mkdir()
        (ext / "test_ext.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n"
            "    def test_x(self):\n        self.assertTrue(True)\n"
        )
        env = os.environ.copy()
        for key in list(env):
            if key.startswith("LAIMA_EVAL_"):
                del env[key]
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--repo",
                "repo",
                "--home",
                "home",
                "--base-ref",
                "main",
                "--extra-tests",
                "exttests",
                "--json",
            ],
            cwd=self._tmp.name,
            text=True,
            capture_output=True,
            env=env,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        data = json.loads(proc.stdout)
        self.assertTrue(data["ok"], data["gates"]["tests"])

    def test_extra_tests_missing_and_empty_fail(self) -> None:
        gate = self.run_tests_gate([Path(self._tmp.name) / "missing-tests"])
        self.assertFalse(gate["ok"], gate)

        empty = Path(self._tmp.name) / "empty-tests"
        empty.mkdir()
        gate = self.run_tests_gate([empty])
        self.assertFalse(gate["ok"], gate)

    def test_extra_tests_passing_dir(self) -> None:
        extra = Path(self._tmp.name) / "more-tests"
        extra.mkdir()
        (extra / "test_more.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n"
            "    def test_x(self):\n        self.assertEqual(1, 1)\n"
        )
        gate = self.run_tests_gate([extra])
        self.assertTrue(gate["ok"], gate)
        self.assertGreaterEqual(gate["total_run"], 2)

    def test_freehand_guard_flag_refused_and_env_ignored(self) -> None:
        guard = Path(self._tmp.name) / "guard.py"
        guard.write_text("# guard\n")
        # An explicit validation request is refused (exit 2), never accepted unchecked.
        proc = self.fake.run_eval("--allow-dirty", "--freehand-guard", str(guard))
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        self.assertIn("--freehand-guard is retired", proc.stderr)
        # The ambient env var alone no longer changes the gate.
        proc, data = self.fake.payload(
            "--allow-dirty", env_extra={"FREEHAND_PRE_BASH_GUARD": str(guard)}
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(data["gates"]["tests"]["ok"])

    def test_gate_core_forwards_range_and_allow_dirty_separately(self) -> None:
        proc, data = self.fake.payload()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        argv = json.loads((self.fake.root / "check-core-argv.json").read_text())
        self.assertIn("--range", argv)
        self.assertIn("main..HEAD", argv)
        self.assertNotIn("--files-only", argv)
        self.assertNotIn("--allow-dirty", argv)
        self.assertFalse(data["gates"]["budget"]["committed_growth_covered"])
        self.assertTrue(
            any("committed core growth" in w for w in data["gates"]["budget"]["warnings"]),
            data["gates"]["budget"]["warnings"],
        )

        proc2, _data2 = self.fake.payload("--allow-dirty")
        self.assertEqual(proc2.returncode, 0, proc2.stdout + proc2.stderr)
        argv2 = json.loads((self.fake.root / "check-core-argv.json").read_text())
        self.assertIn("--range", argv2)
        self.assertIn("main..HEAD", argv2)
        self.assertIn("--allow-dirty", argv2)
        self.assertNotIn("--files-only", argv2)

    def test_real_check_core_unpublished_main_and_explicit_base(self) -> None:
        # Install the real check-core and make FakeRepo satisfy all core invariants.
        self.fake.write(
            ".agents/skills/authoring/scripts/check-core",
            CHECK_CORE_SRC.read_text(encoding="utf-8"),
            True,
        )
        agents = (
            "# Laima\n\n"
            "## Folder map\n\n"
            "| Path | Holds |\n|-|-|\n"
            "| `local/Laima/` \u2605 | Guide |\n\n"
            "## Skills\n\n"
            "| When | Skill |\n|-|-|\n"
            "| Alpha tasks | `alpha` |\n"
            "| Beta tasks | `beta` |\n"
            "| Authoring tasks | `authoring` |\n"
            "| Hygiene tasks | `hygiene` |\n"
            "| Wrap-up tasks | `wrap-up` |\n"
        )
        self.fake.write("AGENTS.md", agents)
        claude_skills = self.fake.repo / ".claude" / "skills"
        claude_skills.mkdir(parents=True, exist_ok=True)
        for name in ("alpha", "beta", "authoring", "hygiene", "wrap-up"):
            skill_md = self.fake.repo / ".agents" / "skills" / name / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8")
                + "\nVerified: 2026-01-01, Codex 0.170.0.\n",
                encoding="utf-8",
            )
            os.symlink(f"../../.agents/skills/{name}", claude_skills / name)
        self.fake.git("add", "-A")
        self.fake.git(
            "commit",
            "-q",
            "-m",
            "core: align fixture with real check-core\n\n"
            "Prepares a clean pinned main commit.\n\n"
            "Checks: unit fixture.\n",
        )
        base_sha = self.fake.git("rev-parse", "HEAD").stdout.strip()
        self.fake.git("update-ref", "refs/remotes/origin/main", base_sha)

        # Add an unpublished commit on main with committed startup growth.
        persona = self.fake.repo / "persona.md"
        persona.write_text(persona.read_text(encoding="utf-8") + "More persona prose.\n")
        self.fake.git("add", "persona.md")
        self.fake.git(
            "commit",
            "-q",
            "-m",
            "persona: add unpublished growth on main\n\n"
            "Tests implicit upstream base resolution.\n\n"
            "Checks: unit fixture.\n",
        )

        # Implicit base on unpublished main resolves to origin/main and catches committed growth.
        env = os.environ.copy()
        for key in list(env):
            if key.startswith("LAIMA_EVAL_") or key == "FREEHAND_PRE_BASH_GUARD":
                del env[key]
        implicit = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--repo",
                str(self.fake.repo),
                "--home",
                str(self.fake.home),
                "--json",
            ],
            text=True,
            capture_output=True,
            env=env,
        )
        self.assertEqual(implicit.returncode, 1, implicit.stdout + implicit.stderr)
        idata = json.loads(implicit.stdout)
        self.assertEqual(idata["base_ref"], "origin/main")
        self.assertTrue(idata["gates"]["core"]["ok"], idata["gates"]["core"])
        self.assertTrue(idata["gates"]["budget"]["committed_growth_covered"])
        self.assertGreater(idata["gates"]["budget"]["delta_core_startup_bytes"], 0)
        self.assertFalse(idata["gates"]["budget"]["ok"])

        # Explicit --base-ref main preserves worktree comparison and reports missing committed coverage.
        proc_exp, edata = self.fake.payload()
        self.assertEqual(proc_exp.returncode, 0, proc_exp.stdout + proc_exp.stderr)
        self.assertEqual(edata["base_ref"], "main")
        self.assertFalse(edata["gates"]["budget"]["committed_growth_covered"])
        self.assertEqual(edata["gates"]["budget"]["delta_core_startup_bytes"], 0)
        self.assertTrue(
            any("committed core growth" in w for w in edata["gates"]["budget"]["warnings"]),
            edata["gates"]["budget"]["warnings"],
        )

        # Explicit --base-ref main still detects worktree startup growth under --allow-dirty.
        orig_persona = persona.read_text(encoding="utf-8")
        persona.write_text(orig_persona + "Worktree draft growth.\n")
        try:
            proc_wt, wtdata = self.fake.payload("--allow-dirty")
            self.assertEqual(proc_wt.returncode, 1, proc_wt.stdout + proc_wt.stderr)
            self.assertGreater(wtdata["gates"]["budget"]["delta_core_startup_bytes"], 0)
            self.assertFalse(wtdata["gates"]["budget"]["ok"])
        finally:
            persona.write_text(orig_persona)

        # A bad commit on unpublished main still fails core even when --allow-dirty is set.
        (self.fake.repo / "adapters" / "harnesses" / "tool.md").write_text("# Tool updated\n")
        self.fake.git("add", "adapters/harnesses/tool.md")
        self.fake.git("commit", "-q", "-m", "bad commit without area or checks")
        bad_implicit = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--repo",
                str(self.fake.repo),
                "--home",
                str(self.fake.home),
                "--allow-dirty",
                "--allow-budget-growth",
                "w",
                "--json",
            ],
            text=True,
            capture_output=True,
            env=env,
        )
        self.assertEqual(bad_implicit.returncode, 1, bad_implicit.stdout + bad_implicit.stderr)
        bdata = json.loads(bad_implicit.stdout)
        self.assertEqual(bdata["base_ref"], "origin/main")
        self.assertFalse(bdata["gates"]["core"]["ok"])
        self.assertTrue(
            any("checks-missing" in f or "subject-area" in f for f in bdata["gates"]["core"]["findings"]),
            bdata["gates"]["core"]["findings"],
        )

    def test_open_tasks_unreadable_slug_passes_and_stderr_preferred(self) -> None:
        vault = self.make_live_vault()
        (vault / "work" / "2026-01-01-fix-unreadable.md").write_text("record\n")
        (self.fake.root / "check-vault-output.txt").write_text("OK (0 errors, 0 warnings)\n")
        (self.fake.root / "fake-open-tasks.txt").write_text(
            "open       2026-01-01-fix-unreadable  none, build\n"
        )
        (self.fake.root / "fake-open-tasks-needs-user.txt").write_text(
            "2026-01-01-fix-unreadable\n"
        )
        gate = self.vault_gate(vault)
        self.assertTrue(gate["ok"], gate)
        self.assertTrue(gate["open_tasks_ok"])
        self.assertEqual(gate["needs_user_count"], 1)

        # On nonzero exit, stderr is preferred over ordinary stdout rows and partial count is kept.
        (self.fake.root / "fake-open-tasks-stderr.txt").write_text(
            "open-tasks: cannot read work/dangling.md\n"
        )
        (self.fake.root / "fake-open-tasks-needs-user-stderr.txt").write_text(
            "open-tasks: cannot read work/dangling.md\n"
        )
        gate = self.vault_gate(vault, env_extra={"FAKE_OPEN_TASKS_EXIT": "1"})
        self.assertFalse(gate["ok"], gate)
        self.assertFalse(gate["open_tasks_ok"])
        self.assertEqual(gate["needs_user_count"], 1)
        self.assertTrue(
            any("cannot read work/dangling.md" in f for f in gate["findings"]),
            gate["findings"],
        )

    def test_missing_core_and_vault_startup_files_fail(self) -> None:
        # 1. Explicit incomplete --vault (only Laima/index.md) fails both budget and vault.
        partial = Path(self._tmp.name) / "partial-vault"
        (partial / "work").mkdir(parents=True)
        (partial / "Laima").mkdir(parents=True)
        (partial / "Laima" / "index.md").write_text("# Index\n")
        budget = self.budget_gate(vault=partial)
        self.assertFalse(budget["ok"], budget)
        self.assertIsNone(budget["vault_startup_bytes"])
        self.assertTrue(
            any("missing vault startup file: Laima/setup.md" in v for v in budget["violations"]),
            budget["violations"],
        )
        gate = self.vault_gate(partial)
        self.assertFalse(gate["ok"], gate)
        self.assertTrue(
            any("missing vault startup file: Laima/setup.md" in f for f in gate["findings"]),
            gate["findings"],
        )

        # 2. Partially populated auto-detected local/ missing index.md does NOT fall back to fixture.
        local = self.fake.repo / "local"
        (local / "work").mkdir(parents=True, exist_ok=True)
        for rel in ("persona.md", "user.md", "setup.md"):
            (local / "Laima" / rel).write_text("content\n")
        gate = self.resolved_vault_gate()
        self.assertEqual(gate["mode"], "live", gate)
        self.assertFalse(gate["ok"], gate)
        budget = self.budget_gate()
        self.assertFalse(budget["ok"], budget)
        self.assertTrue(
            any("missing vault startup file: Laima/index.md" in v for v in budget["violations"]),
            budget["violations"],
        )

        # 3. Missing core startup file (persona.md) fails budget instead of reporting a negative delta.
        for rel in ("persona.md", "user.md", "setup.md"):
            (local / "Laima" / rel).unlink()
        (self.fake.repo / "persona.md").unlink()
        budget = self.budget_gate()
        self.assertFalse(budget["ok"], budget)
        self.assertIsNone(budget["delta_core_startup_bytes"])
        self.assertTrue(
            any("missing core startup file: persona.md" in v for v in budget["violations"]),
            budget["violations"],
        )

    def test_all_skipped_suite_fails_and_mixed_passes(self) -> None:
        all_skip = Path(self._tmp.name) / "all-skipped-tests"
        all_skip.mkdir()
        (all_skip / "test_only_skip.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n"
            "    def test_s(self):\n        self.skipTest('skipped')\n"
        )
        gate = self.run_tests_gate([all_skip])
        self.assertFalse(gate["ok"], gate)
        extra_suite = [s for s in gate["suites"] if s["name"].startswith("extra:")][0]
        self.assertFalse(extra_suite["ok"])
        self.assertIn("skipped", extra_suite.get("error", ""))

        # Adding one real passing test turns it into a valid mixed suite.
        (all_skip / "test_real.py").write_text(
            "import unittest\nclass T2(unittest.TestCase):\n"
            "    def test_ok(self):\n        self.assertTrue(True)\n"
        )
        gate = self.run_tests_gate([all_skip])
        self.assertTrue(gate["ok"], gate)


class TestSelectionTests(unittest.TestCase):
    """Selector triggers plus the actual selected/full execution paths."""

    def test_optional_modules_for(self) -> None:
        mod = load_module()
        cases = {
            "README.md": set(),
            "docs/testing/evals/scenarios/01-startup-catchup.json": {"test_laima_replay"},
            ".agents/skills/hygiene/scripts/measure-context": {"test_laima_eval", "test_laima_replay"},
            ".agents/skills/wrap-up/scripts/check-vault": {"test_make_fixture"},
            ".agents/skills/wrap-up/scripts/open-tasks": {"test_make_fixture"},
            ".agents/skills/wrap-up/scripts/log-event": set(),
            ".agents/skills/launch/scripts/primary-address": set(),
            ".agents/skills/authoring/scripts/check-core": {"test_check_core", "test_laima_eval"},
            "docs/testing/laima-eval": {"test_laima_eval"},
            "docs/testing/make-fixture": {"test_make_fixture", "test_laima_replay"},
            "docs/testing/fixture/seeds/busy-day.sh": {"test_make_fixture", "test_laima_replay"},
            "adapters/multiplexers/orca/scripts/orca-view": {"test_orca_view"},
            "adapters/multiplexers/herdr/scripts/child-run": {"test_herdr_events_once"},
            # Exact-file triggers do not bleed onto siblings.
            ".agents/skills/hygiene/scripts/measure-context-x": set(),
            "docs/testing/laima-eval.bak": set(),
            ".agents/skills/launch/scripts/primary-address-x": set(),
        }
        for path, expected in cases.items():
            with self.subTest(path=path):
                self.assertEqual(mod.optional_modules_for(path), expected)

    STUB = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n"

    def _git(self, repo: Path, *args: str) -> None:
        subprocess.run(
            ["git", "-C", str(repo), *args], check=True, capture_output=True, text=True
        )

    def _mini_repo(self, root: Path) -> Path:
        repo = root / "repo"
        scripts = repo / "docs/testing/scripts"
        scripts.mkdir(parents=True)
        for name in ("test_check_vault", "test_orca_view", "test_laima_eval"):
            (scripts / f"{name}.py").write_text(self.STUB)
        (repo / "adapters/multiplexers/orca/scripts").mkdir(parents=True)
        (repo / "adapters/multiplexers/orca/scripts/orca-view").write_text("# stub\n")
        (repo / "README.md").write_text("# mini\n")
        self._git(repo, "init", "-b", "main", "-q")
        self._git(repo, "config", "user.email", "t@example.invalid")
        self._git(repo, "config", "user.name", "Tester")
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-q", "-m", "init")
        return repo

    def _reset(self, repo: Path) -> None:
        self._git(repo, "reset", "--hard", "-q", "HEAD")
        self._git(repo, "clean", "-fdq")

    def test_select_paths_on_mini_repo(self) -> None:
        mod = load_module()
        with tempfile.TemporaryDirectory() as td:
            repo = self._mini_repo(Path(td))
            scripts = repo / "docs/testing/scripts"

            def select(**kw) -> Optional[List[str]]:
                return mod.select_test_modules(repo, "HEAD", scripts, **kw)

            # Clean tree with base == HEAD has no change context: full discovery.
            self.assertIsNone(select())
            self.assertIsNone(select(all_tests=True))

            (repo / "README.md").write_text("# mini\nchanged\n")
            self.assertEqual(select(), ["test_check_vault"])
            self._reset(repo)

            orca = repo / "adapters/multiplexers/orca/scripts/orca-view"
            orca.write_text("# stub\nchanged\n")
            self.assertEqual(select(), ["test_check_vault", "test_orca_view"])
            self._reset(repo)

            # Renaming a script away still selects its tests (old path survives).
            self._git(repo, "mv", "adapters/multiplexers/orca/scripts/orca-view", "docs-old.py")
            self.assertEqual(select(), ["test_check_vault", "test_orca_view"])
            self._reset(repo)

            # A new top-level module always runs; no maintained roster needed.
            (scripts / "test_new_unknown.py").write_text(self.STUB)
            self.assertEqual(select(), ["test_check_vault", "test_new_unknown"])
            self._reset(repo)

            for rel in (
                "docs/testing/scripts/helper.py",
                "docs/testing/scripts/sub/test_nested.py",
                "adapters/multiplexers/cmux/scripts/foo",
                ".agents/skills/launch/scripts/primary-address-x",
            ):
                with self.subTest(untracked=rel):
                    target = repo / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text("# x\n")
                    self.assertIsNone(select())
                    self._reset(repo)

    def test_gate_tests_selected_mode_executes_modules(self) -> None:
        mod = load_module()
        with tempfile.TemporaryDirectory() as td:
            repo = self._mini_repo(Path(td))
            orca = repo / "adapters/multiplexers/orca/scripts/orca-view"
            orca.write_text("# stub\nchanged\n")
            gate = mod.gate_tests(repo, [], "HEAD")
            self.assertEqual(gate["mode"], "selected", gate)
            self.assertEqual(gate["selected"], ["test_check_vault", "test_orca_view"], gate)
            self.assertTrue(gate["ok"], gate)
            self.assertEqual(gate["total_run"], 2, gate)

            # A failing selected module fails the gate (not a silent pass).
            (repo / "docs/testing/scripts/test_orca_view.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(False)\n"
            )
            gate = mod.gate_tests(repo, [], "HEAD")
            self.assertEqual(gate["mode"], "selected", gate)
            self.assertFalse(gate["ok"], gate)
            self.assertGreaterEqual(gate["suites"][0]["failures"], 1, gate)


class TriggerUnitTests(unittest.TestCase):
    def test_clean_prompt_and_case_parsing(self) -> None:
        mod = load_module()
        text = (
            "Should start the skill:\n\n"
            '- "Do the thing." (hint that must not leak)\n'
            "- Do a thing without quotes (note)\n"
            '- "Close that tab." about a thing\n'
            '- "Third." -> step 4 only.\n\n'
            "Near misses, with what handles each:\n\n"
            '- "Not this." \u2192 `other`.\n'
            '- "Also not." \u2192 Answer workflow.\n'
            '- Plain near miss \u2192 adapter.\n'
        )
        pos, neg, violations = mod.parse_cases_text(text, "alpha")
        self.assertEqual(violations, [])
        self.assertEqual(
            [c["prompt"] for c in pos],
            ["Do the thing.", "Do a thing without quotes", "Close that tab.", "Third."],
        )
        self.assertEqual(neg[0]["handler"], "`other`.")
        self.assertEqual(neg[2]["prompt"], "Plain near miss")

    def test_lint_counts_and_handler_required(self) -> None:
        mod = load_module()
        text = (
            "Should start the skill:\n\n"
            '- "One."\n- "Two."\n\n'
            "Near misses, with what handles each:\n\n"
            '- "Near one."\n'
            '- "Near two." \u2192 `other`.\n'
            '- "Near three." \u2192 `other`.\n'
        )
        _pos, _neg, violations = mod.parse_cases_text(text, "alpha")
        self.assertTrue(any("positive" in v for v in violations), violations)
        self.assertTrue(any("handler" in v for v in violations), violations)

    def test_extract_predicted_fences(self) -> None:
        mod = load_module()
        self.assertEqual(mod.extract_predicted('```json\n{"skill": "alpha"}\n```'), "alpha")
        self.assertEqual(mod.extract_predicted('{"skill": "none"}'), "none")
        self.assertEqual(mod.extract_predicted("no json here"), "none")

    def test_parse_check_vault_exact_rule(self) -> None:
        mod = load_module()
        errors, non_archive, needs_archive, unstructured = mod.parse_check_vault(
            "WARN work/x.md: unanswered-question \u2014 mentions needs-archive\n"
            "WARN work/old.md: needs-archive \u2014 closed today\n"
            "ERROR work/y.md: id-mismatch \u2014 bad\n"
            "OK (1 errors, 2 warnings)\n"
        )
        self.assertEqual((errors, non_archive, needs_archive), (1, 1, 1))
        self.assertEqual(unstructured, 0)

    def test_folded_and_literal_description_parsing(self) -> None:
        mod = load_module()
        folded = "---\nname: x\ndescription: >-\n  folded one\n  folded two\n---\nBody\n"
        self.assertEqual(mod.parse_description(folded), "folded one folded two")
        literal = "---\nname: x\ndescription: |-\n  line one\n  line two\n---\n"
        self.assertEqual(mod.parse_description(literal), "line one\nline two")
        plain_fold = "---\nname: x\ndescription: >\n  a b\n  c\n---\n"
        self.assertEqual(mod.parse_description(plain_fold), "a b c")

        # Folded block scalar with blank paragraph matches check-core and measure-context.
        second_para = "a" * 860
        folded_blank_sample = (
            "---\nname: x\ndescription: >-\n  Use when first.\n\n"
            f"  {second_para}\n---\nBody\n"
        )
        mc_loader = importlib.machinery.SourceFileLoader("mc_blank_para", str(MEASURE_SRC))
        mc_spec = importlib.util.spec_from_loader("mc_blank_para", mc_loader)
        mc_mod = importlib.util.module_from_spec(mc_spec)
        cc_path = REPO_ROOT / ".agents" / "skills" / "authoring" / "scripts" / "check-core"
        cc_loader = importlib.machinery.SourceFileLoader("cc_blank_para", str(cc_path))
        cc_spec = importlib.util.spec_from_loader("cc_blank_para", cc_loader)
        cc_mod = importlib.util.module_from_spec(cc_spec)
        kept, sys.dont_write_bytecode = sys.dont_write_bytecode, True
        try:
            mc_loader.exec_module(mc_mod)
            cc_loader.exec_module(cc_mod)
        finally:
            sys.dont_write_bytecode = kept

        eval_desc = mod.parse_description(folded_blank_sample)
        mc_desc = mc_mod.parse_description(folded_blank_sample)
        cc_desc = (cc_mod.parse_frontmatter(folded_blank_sample)[0] or {}).get("description", "")
        self.assertEqual(eval_desc, cc_desc)
        self.assertEqual(mc_desc, cc_desc)
        self.assertEqual(len(eval_desc.encode("utf-8")), 876)
        self.assertEqual(len(mc_desc.encode("utf-8")), 876)
        self.assertEqual(len(cc_desc.encode("utf-8")), 876)

    def test_skills_table_bounded_by_next_heading_and_skill_column(self) -> None:
        mod = load_module()
        no_table = "## Skills\nNo table here\n## Other\n| Instruction | `hygiene` |\n"
        self.assertEqual(mod.skills_table_section(no_table), "")
        self.assertFalse(mod.skill_in_table("", "hygiene"))
        wrong_column = (
            "| When | Skill |\n|-|-|\n| `hygiene` tasks | `alpha` |\n"
        )
        self.assertFalse(mod.skill_in_table(wrong_column, "hygiene"))
        self.assertTrue(mod.skill_in_table(wrong_column, "alpha"))
        indented_heading = "## Skills\n\n  ## Other\n| When | Skill |\n|-|-|\n| x | `hygiene` |\n"
        self.assertEqual(mod.skills_table_section(indented_heading), "")
        self.assertFalse(mod.skill_in_table("", "hygiene"))
        no_skill_header = "| When | Other |\n|-|-|\n| x | `hygiene` |\n"
        self.assertFalse(mod.skill_in_table(no_skill_header, "hygiene"))

    def test_skills_table_excludes_trailing_prose(self) -> None:
        mod = load_module()
        text = (
            "# X\n\n## Skills\n\n| When | Skill |\n|-|-|\n| A | `alpha` |\n\n"
            "Trailing prose mentioning `gamma` and `beta`.\n\n## Next\n\n| `delta` |\n"
        )
        section = mod.skills_table_section(text)
        self.assertIn("`alpha`", section)
        self.assertNotIn("gamma", section)
        self.assertNotIn("beta", section)
        self.assertNotIn("delta", section)
        self.assertEqual(
            mod.extract_redirect_target("see `beta` now", ["alpha", "beta"]), "beta"
        )

    def test_parse_suite_output(self) -> None:
        mod = load_module()
        parsed = mod.parse_suite_output("Ran 12 tests in 0.1s\nOK (skipped=2)\n")
        self.assertEqual(parsed, {"run": 12, "skipped": 2, "failures": 0, "errors": 0})
        parsed = mod.parse_suite_output(
            "Ran 3 tests\nFAILED (failures=1, errors=1, skipped=1)\n"
        )
        self.assertEqual(parsed, {"run": 3, "skipped": 1, "failures": 1, "errors": 1})


class StubHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silence
        pass

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) or b"{}"
        server = self.server
        if not hasattr(server, "seen"):
            server.seen = []
        try:
            body = json.loads(raw)
        except ValueError:
            body = {}
        server.seen.append((self.path, body))
        if not hasattr(server, "auth_seen"):
            server.auth_seen = []
        server.auth_seen.append(self.headers.get("Authorization"))
        custom = getattr(server, "custom", None)
        if custom is not None:
            status, payload = custom(self.path, body)
            data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path.endswith("/chat/completions"):
            if getattr(server, "responses_only", False):
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b'{"error": "nope"}')
                return
            prompt = body["messages"][-1]["content"]
            system = body["messages"][0]["content"]
            pred = server.predict(prompt, system)
            payload = {"choices": [{"message": {"content": json.dumps({"skill": pred})}}]}
        elif self.path.endswith("/responses"):
            prompt = body.get("input", "")
            system = body.get("instructions", "")
            pred = server.predict(prompt, system)
            payload = {
                "output": [
                    {"content": [{"type": "output_text", "text": json.dumps({"skill": pred})}]}
                ]
            }
        else:
            self.send_response(404)
            self.end_headers()
            return
        data = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def default_predict(prompt: str, system: str) -> str:
    first = prompt.split(" ", 1)[0]
    if first in ("alpha", "beta", "authoring", "hygiene", "wrap-up"):
        return first
    return "none"


class TriggerEvalTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.fake = FakeRepo(Path(self._tmp.name))
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), StubHandler)
        self.server.daemon_threads = True
        self.server.predict = default_predict
        self.server.responses_only = False
        self.server.custom = None
        self.server.seen = []
        self.server.auth_seen = []
        self.thread = threading.Thread(
            target=lambda: self.server.serve_forever(poll_interval=0.05), daemon=True
        )
        self.thread.start()
        self.base_url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self._tmp.cleanup()

    def run_triggers(self, *, base_compare: bool = False, concurrency: int = 2) -> Dict:
        # In-process gate_triggers with the opts the same-named CLI flags
        # build. CLI routing for --triggers-base-compare itself is covered
        # by the subprocess payload in test_flake_vote_in_base_compare;
        # test_triggers_chat_completions_pass, the omitted-key and
        # missing-key tests, and the text-mode test stay subprocesses too.
        opts: Dict = {
            "triggers": True,
            "base_compare": base_compare,
            "api_base": self.base_url,
            "model": "test-model",
            "api_key": "test-key",
            "concurrency": concurrency,
            "reasoning_effort": "minimal",
        }
        return load_module().gate_triggers(self.fake.repo, "main", opts)

    def test_triggers_chat_completions_pass(self) -> None:
        proc, data = self.fake.payload(
            "--triggers",
            "--triggers-api-base",
            self.base_url,
            "--triggers-model",
            "test-model",
            "--triggers-concurrency",
            "2",
            env_extra={
                "LAIMA_EVAL_API_KEY_ENV": "LAIMA_EVAL_TEST_KEY",
                "LAIMA_EVAL_TEST_KEY": "test-key",
            },
        )
        self.assertEqual(proc.returncode, 0, proc.stdout)
        trig = data["gates"]["triggers"]
        self.assertTrue(trig["eval_run"])
        self.assertEqual(trig["accuracy"], 1.0)
        self.assertEqual(trig["misses"], [])
        self.assertEqual(trig["protocol_errors"], 0)
        chat_bodies = [b for p, b in self.server.seen if p.endswith("/chat/completions")]
        self.assertTrue(chat_bodies)
        self.assertEqual(chat_bodies[0].get("reasoning_effort"), "minimal")
        self.assertEqual(chat_bodies[0].get("max_tokens"), 1024)

    def test_triggers_responses_fallback(self) -> None:
        self.server.responses_only = True
        trig = self.run_triggers()
        self.assertTrue(trig["ok"], trig)
        self.assertEqual(trig["accuracy"], 1.0)

    def test_triggers_flake_defense_majority(self) -> None:
        calls: Dict[str, int] = {}

        def flaky(prompt: str, system: str) -> str:
            calls[prompt] = calls.get(prompt, 0) + 1
            if prompt == "alpha task one." and calls[prompt] == 1:
                return "beta"
            return default_predict(prompt, system)

        self.server.predict = flaky
        trig = self.run_triggers()
        self.assertTrue(trig["ok"], trig)
        self.assertEqual(trig["accuracy"], 1.0)
        self.assertEqual(calls.get("alpha task one."), 3)

    def test_triggers_threshold_fail_and_misses(self) -> None:
        self.server.predict = lambda prompt, system: "none"
        trig = self.run_triggers()
        self.assertFalse(trig["ok"], trig)
        self.assertLess(trig["accuracy"], 0.95)
        self.assertTrue(trig["misses"])
        for miss in trig["misses"]:
            for key in ("skill", "kind", "expected", "predicted", "prompt"):
                self.assertIn(key, miss)

    def test_http403_is_protocol_error_never_none(self) -> None:
        self.server.custom = lambda path, body: (403, {"error": "forbidden"})
        trig = self.run_triggers()
        self.assertFalse(trig["ok"], trig)
        self.assertGreaterEqual(trig["protocol_errors"], 1)
        self.assertGreater(trig["invalid_attempts"], trig["protocol_errors"])
        self.assertEqual(trig["accuracy"], 0.0)
        for miss in trig["misses"]:
            self.assertIsNone(miss["predicted"])
            self.assertTrue(
                any("403" in (a["error"] or "") for a in miss["attempts"]), miss
            )

    def test_malformed_json_is_protocol_error(self) -> None:
        self.server.custom = lambda path, body: (200, b"not json at all")
        trig = self.run_triggers()
        self.assertFalse(trig["ok"], trig)
        self.assertGreaterEqual(trig["protocol_errors"], 1)
        self.assertEqual(trig["accuracy"], 0.0)

    def test_length_null_then_incomplete_is_protocol_error(self) -> None:
        def custom(path, body):
            if path.endswith("/chat/completions"):
                return 200, {
                    "choices": [
                        {"finish_reason": "length", "message": {"content": None}}
                    ]
                }
            return 200, {"status": "incomplete", "output": []}

        self.server.custom = custom
        trig = self.run_triggers()
        self.assertFalse(trig["ok"], trig)
        self.assertGreaterEqual(trig["protocol_errors"], 1)
        self.assertEqual(trig["accuracy"], 0.0)
        self.assertTrue(
            any(p.endswith("/responses") for p, _b in self.server.seen),
            "length-truncated chat must fall back to /responses",
        )

    def test_out_of_catalog_label_is_protocol_error(self) -> None:
        def custom(path, body):
            return 200, {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps({"skill": "not-in-catalog"})
                        }
                    }
                ]
            }

        self.server.custom = custom
        trig = self.run_triggers()
        self.assertFalse(trig["ok"], trig)
        self.assertGreaterEqual(trig["protocol_errors"], 1)
        self.assertEqual(trig["accuracy"], 0.0)

    def test_real_none_is_valid_and_passes_near_misses(self) -> None:
        def custom(path, body):
            return 200, {
                "choices": [
                    {"message": {"content": json.dumps({"skill": "none"})}}
                ]
            }

        self.server.custom = custom
        trig = self.run_triggers()
        self.assertFalse(trig["ok"], trig)  # positives fail, accuracy < 0.95
        self.assertEqual(trig["protocol_errors"], 0)
        self.assertTrue(trig["misses"])
        self.assertTrue(all(m["kind"] == "positive" for m in trig["misses"]))

    def test_reasoning_effort_400_retries_without_field(self) -> None:
        def custom(path, body):
            if "reasoning_effort" in body:
                return 400, {"error": "unknown field reasoning_effort"}
            prompt = body["messages"][-1]["content"]
            return 200, {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {"skill": default_predict(prompt, "")}
                            )
                        }
                    }
                ]
            }

        self.server.custom = custom
        trig = self.run_triggers()
        self.assertTrue(trig["ok"], trig)
        self.assertEqual(trig["accuracy"], 1.0)

    def test_omitted_api_key_env_works_unauthenticated(self) -> None:
        proc, data = self.fake.payload(
            "--triggers",
            "--triggers-api-base",
            self.base_url,
            "--triggers-model",
            "test-model",
            "--triggers-concurrency",
            "2",
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(data["gates"]["triggers"]["accuracy"], 1.0)
        self.assertTrue(self.server.auth_seen)
        self.assertTrue(all(a is None for a in self.server.auth_seen))

    def test_named_missing_api_key_env_exits_2(self) -> None:
        proc = self.fake.run_eval(
            "--triggers",
            "--triggers-api-base",
            self.base_url,
            "--triggers-model",
            "test-model",
            "--triggers-api-key-env",
            "LAIMA_EVAL_UNSET_VAR_XYZ",
        )
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)

    def test_flake_vote_on_pass_condition_unit(self) -> None:
        mod = load_module()
        seq = ["hygiene", "authoring", "none"]
        calls: List[str] = []

        def predict(prompt: str, system: str) -> str:
            label = seq[len(calls) % len(seq)]
            calls.append(label)
            return label

        self.server.predict = predict
        case = {
            "skill": "hygiene",
            "kind": "near-miss",
            "prompt": "hygiene near thing",
            "handler": "`authoring`",
        }
        records = mod.score_cases(
            [case], "system", self.base_url, "test-model", "k", 1,
            {"none", "hygiene", "authoring"}, "minimal",
        )
        record = records[mod.case_id(case)]
        self.assertTrue(record["passed"])
        self.assertEqual(record["predicted"], "authoring")
        self.assertEqual(
            [a["predicted"] for a in record["attempts"]],
            ["hygiene", "authoring", "none"],
        )
        accuracy, misses, redirects = mod.evaluate_predictions(
            [case], records, ["hygiene", "authoring"]
        )
        self.assertEqual(accuracy, 1.0)
        self.assertEqual(misses, [])
        self.assertEqual(redirects, [])

    def test_flake_vote_in_base_compare(self) -> None:
        cases_path = (
            self.fake.repo / ".agents" / "skills" / "hygiene" / "cases.md"
        )
        cases_path.write_text(
            cases_path.read_text().replace(
                '"other near one"', '"hygiene near special"', 1
            )
        )
        seq = ["hygiene", "authoring", "none"]
        counts: Dict[str, int] = {}

        def predict(prompt: str, system: str) -> str:
            if prompt.startswith("hygiene near special"):
                n = counts.get(prompt, 0)
                counts[prompt] = n + 1
                return seq[n % len(seq)]
            return default_predict(prompt, system)

        self.server.predict = predict
        proc, data = self.fake.payload(
            "--allow-dirty",
            "--triggers",
            "--triggers-api-base",
            self.base_url,
            "--triggers-model",
            "test-model",
            "--triggers-base-compare",
            env_extra={
                "LAIMA_EVAL_API_KEY_ENV": "LAIMA_EVAL_TEST_KEY",
                "LAIMA_EVAL_TEST_KEY": "test-key",
            },
        )
        self.assertEqual(proc.returncode, 0, proc.stdout)
        trig = data["gates"]["triggers"]
        self.assertEqual(trig["base_accuracy"], 1.0)
        retried = [
            r for r in trig["retried_cases"] if r["prompt"] == "hygiene near special"
        ]
        self.assertTrue(retried, trig["retried_cases"])
        self.assertEqual(
            [a["predicted"] for a in retried[0]["attempts"]],
            ["hygiene", "authoring", "none"],
        )
        self.assertTrue(retried[0]["passed"])

    def test_invalid_envelopes_and_truncated_replies_are_protocol_errors(self) -> None:
        cases = {
            "truncated json": (
                200,
                {"choices": [{"message": {"content": '{"skill":"none"'}}]},
            ),
            "finish length parseable": (
                200,
                {
                    "choices": [
                        {
                            "finish_reason": "length",
                            "message": {"content": '{"skill":"none"}'},
                        }
                    ]
                },
            ),
            "finish content_filter": (
                200,
                {
                    "choices": [
                        {
                            "finish_reason": "content_filter",
                            "message": {"content": '{"skill":"none"}'},
                        }
                    ]
                },
            ),
            "body list": (200, []),
            "choices true": (200, {"choices": True}),
        }
        for label, response in cases.items():
            with self.subTest(label=label):
                self.server.custom = lambda path, body, r=response: r
                trig = self.run_triggers()
                self.assertFalse(trig["ok"], trig)
                self.assertGreaterEqual(trig["protocol_errors"], 1, label)
                self.assertEqual(trig["accuracy"], 0.0, label)

    def test_split_vote_is_unsettled_protocol_error(self) -> None:
        mod = load_module()
        state = {"n": 0}

        def custom(path, body):
            state["n"] += 1
            if state["n"] == 1:
                return 403, {"error": "forbidden"}
            label = ["none", "hygiene"][state["n"] - 2]
            return 200, {
                "choices": [
                    {"message": {"content": json.dumps({"skill": label})}}
                ]
            }

        self.server.custom = custom
        case = {
            "skill": "hygiene",
            "kind": "near-miss",
            "prompt": "split vote thing",
            "handler": "`authoring`",
        }
        records = mod.score_cases(
            [case], "system", self.base_url, "test-model", "k", 1,
            {"none", "hygiene", "authoring"}, "minimal",
        )
        record = records[mod.case_id(case)]
        self.assertFalse(record["passed"])
        self.assertTrue(record["protocol_error"])
        self.assertIsNotNone(record["error"])
        self.assertEqual(record["invalid_attempts"], 1)
        self.assertEqual(
            [a["predicted"] for a in record["attempts"]],
            [None, "none", "hygiene"],
        )

    def test_recovered_transient_failure_passes_gate(self) -> None:
        lock = threading.Lock()
        state = {"first": True}

        def custom(path, body):
            with lock:
                if state["first"]:
                    state["first"] = False
                    return 500, {"error": "transient"}
            prompt = body["messages"][-1]["content"]
            return 200, {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {"skill": default_predict(prompt, "")}
                            )
                        }
                    }
                ]
            }

        self.server.custom = custom
        trig = self.run_triggers()
        self.assertTrue(trig["ok"], trig)
        self.assertEqual(trig["protocol_errors"], 0)
        self.assertEqual(trig["invalid_attempts"], 1)

    def test_responses_malformed_output_envelope_is_protocol_error(self) -> None:
        for bad_output in (True, 42):
            with self.subTest(output=bad_output):
                def custom(path, body, bad=bad_output):
                    if path.endswith("/chat/completions"):
                        return 404, {"error": "no chat here"}
                    return 200, {"status": "completed", "output": bad}

                self.server.custom = custom
                trig = self.run_triggers()
                self.assertFalse(trig["ok"], trig)
                self.assertGreaterEqual(trig["protocol_errors"], 1)
                self.assertEqual(trig["accuracy"], 0.0)

    def test_triggers_base_compare_regression(self) -> None:
        # Passes when base and current agree.
        trig = self.run_triggers(base_compare=True)
        self.assertTrue(trig["ok"], trig)
        self.assertEqual(trig.get("base_accuracy"), 1.0)

        # Current descriptions carry a marker; stub predicts wrong only then.
        skill_md = self.fake.repo / ".agents" / "skills" / "alpha" / "SKILL.md"
        skill_md.write_text(
            skill_md.read_text().replace("alpha tasks.", "alpha tasks. CURRENTMARKER")
        )

        def marker_predict(prompt: str, system: str) -> str:
            if "CURRENTMARKER" in system and prompt.startswith("alpha"):
                return "beta"
            return default_predict(prompt, system)

        self.server.predict = marker_predict
        trig = self.run_triggers(base_compare=True)
        self.assertFalse(trig["ok"], trig)
        self.assertEqual(trig["base_accuracy"], 1.0)
        self.assertLess(trig["accuracy"], 1.0)
        self.assertTrue(trig["regressions"])

    def test_duplicate_normalized_case_ids_rejected_before_scoring(self) -> None:
        cases_path = self.fake.repo / ".agents" / "skills" / "alpha" / "cases.md"
        cases_path.write_text(
            cases_path.read_text().replace('"alpha task two."', '"alpha   task  one."', 1),
            encoding="utf-8",
        )
        trig = self.run_triggers(concurrency=1)
        self.assertFalse(trig["ok"], trig)
        self.assertFalse(trig["lint_ok"])
        self.assertFalse(trig["eval_run"])
        self.assertNotIn("arms", trig)
        self.assertTrue(any("duplicate positive case" in v for v in trig["violations"]), trig)
        self.assertEqual(self.server.seen, [])

    def test_missing_api_envelope_vs_malformed_model_text_on_both_paths(self) -> None:
        scenarios = [
            ("chat-missing-message", False, (200, {"choices": [{}]}), "infra"),
            ("chat-empty-dict-content", False, (200, {"choices": [{"message": {"content": {}}}]}), "infra"),
            (
                "chat-bad-json-text",
                False,
                (200, {"choices": [{"message": {"content": "not json"}}]}),
                "non_conforming",
            ),
            ("responses-empty-object", True, (200, {}), "infra"),
            (
                "responses-bad-json-text",
                True,
                (
                    200,
                    {
                        "status": "completed",
                        "output": [
                            {"content": [{"type": "output_text", "text": "not json"}]}
                        ],
                    },
                ),
                "non_conforming",
            ),
        ]
        for label, use_responses, bad_resp, expected_kind in scenarios:
            with self.subTest(label=label):
                def custom(path, body, resp_mode=use_responses, bad=bad_resp):
                    if resp_mode and path.endswith("/chat/completions"):
                        return 404, {"error": "no chat"}
                    prompt = body.get("input", "") if resp_mode else body["messages"][-1]["content"]
                    if prompt == "alpha task one.":
                        return bad
                    pred = default_predict(prompt, "")
                    if resp_mode:
                        return 200, {
                            "status": "completed",
                            "output": [
                                {
                                    "content": [
                                        {
                                            "type": "output_text",
                                            "text": json.dumps({"skill": pred}),
                                        }
                                    ]
                                }
                            ],
                        }
                    return 200, {
                        "choices": [{"message": {"content": json.dumps({"skill": pred})}}]
                    }

                self.server.custom = custom
                trig = self.run_triggers()
                self.assertFalse(trig["ok"], trig)
                arm = trig["arms"]["candidate"]
                self.assertEqual(arm["assigned"], 30)
                self.assertEqual(arm["passed"], 29)
                self.assertEqual(arm["failed"], 0)
                if expected_kind == "infra":
                    self.assertEqual(arm["completed"], 29)
                    self.assertEqual(arm["conforming"], 29)
                    self.assertEqual(arm["infra_loss"], 1)
                    self.assertEqual(arm["non_conforming"], 0)
                else:
                    self.assertEqual(arm["completed"], 30)
                    self.assertEqual(arm["conforming"], 29)
                    self.assertEqual(arm["infra_loss"], 0)
                    self.assertEqual(arm["non_conforming"], 1)
                self.assertEqual(trig["misses"][0]["loss_kind"], expected_kind)

        # Narrow dictionary text adapter shape remains accepted without relaxing empty dicts.
        def dict_text_ok(path, body):
            prompt = body["messages"][-1]["content"]
            pred = default_predict(prompt, "")
            content = {"text": json.dumps({"skill": pred})} if prompt == "alpha task one." else json.dumps({"skill": pred})
            return 200, {"choices": [{"message": {"content": content}}]}

        self.server.custom = dict_text_ok
        trig = self.run_triggers()
        self.assertTrue(trig["ok"], trig)
        self.assertEqual(trig["arms"]["candidate"]["passed"], 30)
        self.assertEqual(trig["arms"]["candidate"]["infra_loss"], 0)
        self.assertEqual(trig["invalid_attempts"], 0)

    def test_tied_survivor_only_rejected_and_base_infra_loss_held(self) -> None:
        skill_md = self.fake.repo / ".agents" / "skills" / "alpha" / "SKILL.md"
        skill_md.write_text(
            skill_md.read_text().replace("alpha tasks.", "alpha tasks. CURRENTMARKER"),
            encoding="utf-8",
        )

        # Tied 29/30: candidate has 29/29 = 100% survivor-only pass rate, ITT >= 0.95,
        # and zero regressions against base (29/30), yet 1 infra loss still fails closed.
        def tied_drop(path, body):
            system = body["messages"][0]["content"]
            prompt = body["messages"][-1]["content"]
            if "CURRENTMARKER" in system:
                if prompt == "alpha task one.":
                    return 503, {"error": "outage"}
                pred = default_predict(prompt, system)
            else:
                pred = "none" if prompt == "alpha task one." else default_predict(prompt, system)
            return 200, {"choices": [{"message": {"content": json.dumps({"skill": pred})}}]}

        self.server.custom = tied_drop
        trig = self.run_triggers(base_compare=True)
        self.assertFalse(trig["ok"], trig)
        self.assertEqual(trig["missing_treatment"], "all_assigned_fail_closed")
        cand = trig["arms"]["candidate"]
        base = trig["arms"]["base"]
        self.assertEqual(cand["passed"], 29)
        self.assertEqual(cand["completed"], 29)
        self.assertEqual(cand["infra_loss"], 1)
        self.assertGreater(cand["passed"] / cand["completed"], base["accuracy"])
        self.assertEqual(cand["accuracy"], base["accuracy"])
        self.assertEqual(trig["regressions"], [])

        # Unbalanced infra loss in base prevents candidate from claiming a clean 30/30 win.
        def base_drop(path, body):
            system = body["messages"][0]["content"]
            prompt = body["messages"][-1]["content"]
            if "CURRENTMARKER" not in system and prompt == "alpha task one.":
                return 503, {"error": "base outage"}
            pred = default_predict(prompt, system)
            return 200, {"choices": [{"message": {"content": json.dumps({"skill": pred})}}]}

        self.server.custom = base_drop
        trig2 = self.run_triggers(base_compare=True)
        self.assertFalse(trig2["ok"], trig2)
        self.assertEqual(trig2["arms"]["candidate"]["passed"], 30)
        self.assertEqual(trig2["arms"]["base"]["infra_loss"], 1)
        self.assertEqual(trig2["base_protocol_errors"], 1)

    def test_mixed_outcomes_and_mixed_vote_sequences(self) -> None:
        lock = threading.Lock()
        counts: Dict[str, int] = {}

        def custom(path, body):
            prompt = body["messages"][-1]["content"]
            with lock:
                n = counts.get(prompt, 0) + 1
                counts[prompt] = n
            if prompt == "alpha task one.":
                return 503, {"error": "outage"}
            if prompt == "alpha task two.":
                return 200, {"choices": [{"message": {"content": '{"skill":"not-in-catalog"}'}}]}
            if prompt == "alpha task three.":
                return 200, {"choices": [{"message": {"content": '{"skill":"none"}'}}]}
            # Mixed-vote 1: 503 then two passes -> settled pass (not a lost case).
            if prompt == "beta task one.":
                if n == 1:
                    return 503, {"error": "transient"}
                return 200, {"choices": [{"message": {"content": '{"skill":"beta"}'}}]}
            # Mixed-vote 2: 503 then two malformed outputs -> non_conforming with matching error.
            if prompt == "beta task two.":
                if n == 1:
                    return 503, {"error": "transient"}
                return 200, {"choices": [{"message": {"content": "not json"}}]}
            # Mixed-vote 3: 503, valid pass, valid fail -> infra loss with outage error.
            if prompt == "beta task three.":
                if n == 1:
                    return 503, {"error": "split-outage"}
                pred = "beta" if n == 2 else "none"
                return 200, {"choices": [{"message": {"content": json.dumps({"skill": pred})}}]}
            pred = default_predict(prompt, "")
            return 200, {"choices": [{"message": {"content": json.dumps({"skill": pred})}}]}

        self.server.custom = custom
        trig = self.run_triggers()
        self.assertFalse(trig["ok"], trig)
        arm = trig["arms"]["candidate"]
        self.assertEqual(
            arm,
            {
                "assigned": 30,
                "completed": 28,
                "conforming": 26,
                "passed": 25,
                "failed": 1,
                "non_conforming": 2,
                "infra_loss": 2,
                "accuracy": 25 / 30,
            },
        )
        self.assertEqual(trig["protocol_errors"], 4)
        self.assertEqual(trig["invalid_attempts"], 11)
        misses_by_prompt = {m["prompt"]: m for m in trig["misses"]}
        self.assertNotIn("beta task one.", misses_by_prompt)
        self.assertEqual(misses_by_prompt["beta task two."]["loss_kind"], "non_conforming")
        self.assertEqual(misses_by_prompt["beta task two."]["error"], "unparseable model output")
        self.assertEqual(misses_by_prompt["beta task three."]["loss_kind"], "infra")
        self.assertEqual(misses_by_prompt["beta task three."]["error"], "chat http 503")
        self.assertIsNone(misses_by_prompt["alpha task three."]["loss_kind"])

        # Text-mode summary reports missing treatment and per-arm ITT counts.
        counts.clear()
        text_proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--repo",
                str(self.fake.repo),
                "--home",
                str(self.fake.home),
                "--base-ref",
                "main",
                "--triggers",
                "--triggers-api-base",
                self.base_url,
                "--triggers-model",
                "test-model",
                "--triggers-concurrency",
                "1",
            ],
            text=True,
            capture_output=True,
            env={
                **{k: v for k, v in os.environ.items() if not k.startswith("LAIMA_EVAL_")},
                "LAIMA_EVAL_API_KEY_ENV": "LAIMA_EVAL_TEST_KEY",
                "LAIMA_EVAL_TEST_KEY": "test-key",
            },
        )
        self.assertEqual(text_proc.returncode, 1, text_proc.stdout)
        self.assertIn("missing_treatment=all_assigned_fail_closed", text_proc.stdout)
        self.assertIn(
            "arm candidate: assigned=30 completed=28 conforming=26 passed=25 "
            "failed=1 non_conforming=2 infra_loss=2",
            text_proc.stdout,
        )

        # Missing record unit check + routine non-trigger eval omits arm overhead.
        mod = load_module()
        missing_arm = mod.summarize_arm(
            [{"skill": "alpha", "kind": "positive", "prompt": "alpha task one."}], {}
        )
        self.assertEqual(missing_arm["infra_loss"], 1)
        self.assertEqual(missing_arm["completed"], 0)
        routine_proc, routine_data = self.fake.payload()
        self.assertEqual(routine_proc.returncode, 0, routine_proc.stdout)
        self.assertNotIn("arms", routine_data["gates"]["triggers"])


class RunSuiteTimeoutTests(unittest.TestCase):
    """A suite that outlives its timeout fails its gate in structured form:
    run_suite returns the failure with a bounded evidence tail, and main()
    reports it (reason plus tail) in both JSON and text modes while the
    other gates still run. The slow module prints twenty flushed lines at
    import, so the 15-line tail provably keeps the last line and drops the
    first. main() takes no timeout flag, so the run_suite seam is wrapped
    to a 2s budget; the wrapper also records the timeout gate_tests
    passes through, which must be the 600s default."""

    SLOW_MODULE = (
        "import time, unittest\n"
        + "".join(f"print('slow-line-{i:02d}', flush=True)\n" for i in range(20))
        + "class T(unittest.TestCase):\n"
        "    def test_slow(self):\n"
        "        time.sleep(30)\n"
    )

    def assert_timeout_tail(self, tail: str) -> None:
        self.assertIn("slow-line-19", tail)
        self.assertNotIn("slow-line-00", tail)
        self.assertLessEqual(len(tail.splitlines()), 15)

    def test_run_suite_timeout_is_structured_failure(self) -> None:
        mod = load_module()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            suite_dir = root / "suite"
            suite_dir.mkdir()
            (suite_dir / "test_slow.py").write_text(self.SLOW_MODULE, encoding="utf-8")
            res = mod.run_suite("slow", suite_dir, root, timeout=1)
            self.assertFalse(res["ok"], res)
            self.assertEqual(res["error"], "timeout after 1s")
            self.assert_timeout_tail(res["output_tail"])

    def _main_with_slow_core(self, extra_argv: List[str]) -> Tuple[int, str, List]:
        mod = load_module()
        with tempfile.TemporaryDirectory() as td:
            fake = FakeRepo(Path(td))
            scripts = fake.repo / "docs" / "testing" / "scripts"
            (scripts / "test_slow.py").write_text(self.SLOW_MODULE, encoding="utf-8")
            seen: List = []
            orig = mod.run_suite

            def bounded(name, start_dir, cwd, env=None, timeout=600, modules=None):
                seen.append(timeout)
                return orig(
                    name, start_dir, cwd, env=env, timeout=2, modules=modules
                )

            out = io.StringIO()
            with patch.object(mod, "run_suite", bounded):
                with contextlib.redirect_stdout(out):
                    rc = mod.main(
                        [
                            "--repo",
                            str(fake.repo),
                            "--home",
                            str(fake.home),
                            "--allow-dirty",  # the slow test file is uncommitted
                            *extra_argv,
                        ]
                    )
            return rc, out.getvalue(), seen

    def test_main_json_timeout_is_structured_and_other_gates_survive(self) -> None:
        rc, out, seen = self._main_with_slow_core(["--json"])
        self.assertEqual(rc, 1)
        self.assertEqual(seen, [600])
        data = json.loads(out)
        self.assertFalse(data["ok"])
        self.assertTrue(data["gates"]["core"]["ok"], data["gates"]["core"])
        self.assertTrue(data["gates"]["budget"]["ok"], data["gates"]["budget"])
        self.assertTrue(data["gates"]["vault"]["ok"], data["gates"]["vault"])
        self.assertFalse(data["gates"]["tests"]["ok"])
        suite = data["gates"]["tests"]["suites"][0]
        self.assertEqual(suite["error"], "timeout after 2s")
        self.assert_timeout_tail(suite["output_tail"])

    def test_main_text_timeout_shows_reason_and_tail(self) -> None:
        rc, out, seen = self._main_with_slow_core([])
        self.assertEqual(rc, 1)
        self.assertEqual(seen, [600])
        self.assertIn("error: timeout after 2s", out)
        self.assertIn("slow-line-19", out)


class NoBytecodeRegressionTests(unittest.TestCase):
    def test_parse_description_writes_no_pycache_in_isolated_repo(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            eval_copy = root / "docs" / "testing" / "laima-eval"
            check_copy = root / ".agents" / "skills" / "authoring" / "scripts" / "check-core"
            eval_copy.parent.mkdir(parents=True)
            check_copy.parent.mkdir(parents=True)
            shutil.copy2(SCRIPT, eval_copy)
            shutil.copy2(CHECK_CORE_SRC, check_copy)

            env = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
            proc = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    (
                        "import importlib.machinery, importlib.util, sys\n"
                        "l = importlib.machinery.SourceFileLoader('le', sys.argv[1])\n"
                        "m = importlib.util.module_from_spec(importlib.util.spec_from_loader('le', l))\n"
                        "sys.dont_write_bytecode = True\n"
                        "l.exec_module(m)\n"
                        "sys.dont_write_bytecode = False\n"
                        "assert m.parse_description('---\\ndescription: Use when testing.\\n---\\n') == 'Use when testing.'\n"
                    ),
                    str(eval_copy),
                ],
                text=True,
                capture_output=True,
                env=env,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(list(root.rglob("__pycache__")), [])
            self.assertEqual(list(root.rglob("*.pyc")), [])

    def test_run_suite_writes_no_pycache_even_with_empty_env_var(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            suite_dir = root / "suite"
            suite_dir.mkdir()
            (suite_dir / "test_noop.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_ok(self):\n"
                "        self.assertTrue(True)\n",
                encoding="utf-8",
            )

            env = dict(os.environ)
            env["PYTHONDONTWRITEBYTECODE"] = ""
            proc = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    (
                        "import importlib.machinery, importlib.util, sys\n"
                        "from pathlib import Path\n"
                        "l = importlib.machinery.SourceFileLoader('le', sys.argv[1])\n"
                        "m = importlib.util.module_from_spec(importlib.util.spec_from_loader('le', l))\n"
                        "sys.dont_write_bytecode = True\n"
                        "l.exec_module(m)\n"
                        "sys.dont_write_bytecode = False\n"
                        "res = m.run_suite('iso', Path(sys.argv[2]), Path(sys.argv[2]))\n"
                        "assert res['ok'] and res['run'] == 1, res\n"
                    ),
                    str(SCRIPT),
                    str(suite_dir),
                ],
                text=True,
                capture_output=True,
                env=env,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(list(root.rglob("__pycache__")), [])
            self.assertEqual(list(root.rglob("*.pyc")), [])


if __name__ == "__main__":
    unittest.main()
