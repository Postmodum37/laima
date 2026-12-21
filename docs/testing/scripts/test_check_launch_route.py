"""check-launch-route: missing/mismatched route blocks deny before dispatch.

Synthetic cores and records only; no live agents. The hook adapter consumes
Codex PreToolUse JSON on stdin and answers allow (no output) or the proven
``hookSpecificOutput`` deny; the direct adapter returns exit 0/2/3/4.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "launch" / "scripts" / "check-launch-route"
TASK = "2026-12-21-demo"

COMPARISON = """# Comparison (synthetic)

AA Intelligence Index v5.0.2 weights every eval equally.

| Row | Model and effort | AA | USD per task | Minutes |
|---:|---|---:|---:|---:|
| 1 | Muse Ember 1.1 (Max) | 41 | $0.0773 ($0.08) | 10.0 |
| 4 | DeepSeek V4.1 Flash 1214 (Max - 3rd-party) | 41 | By host ($0.32-$0.36) | 11.0 |
| 10 | Claude Haiku 5.5 (Max) | 37 | $1.87 | 14.9 |

### Additional effort options

| Model and effort | AA | USD per task | Minutes |
|---|---:|---:|---:|
| Claude Opus 5.5 (Med / High / xHigh) | 48 / 52 / 58 | $2.45 / $3.46 / $6.05 | 6.8 / 9.0 / 15.4 |
| Claude Haiku 5.5 (Low / Med / High) | 19 / 25 / 30 | $0.12 / $0.34 / $0.66 | 2.1 / 3.9 / 6.2 |

### Addendum

AA moved to Intelligence Index v5.1 in December 2026, so these rows cannot be
compared with the v5.0.2 rows above:

| Model and effort | AA v5.1 | USD per task | Minutes |
|---|---:|---:|---:|
| Muse Ember 1.1 (Max) | 37 | $0.0882 | 8.2 |
"""

VALID_ENTRY = """## Decisions

- Route (fast-worker): chosen `omp meta/muse-ember-1.1 max` - mechanical slice
  - Weighed (AA v5.0.2): `Muse Ember 1.1@max` (`41`, `$0.0773`); `DeepSeek-V4.1-Flash@max` (`41`, `$0.36`); `Claude Haiku 5.5@high` (`30`, `$0.66`); `Claude Opus 5.5@high` (`52`, `$3.46`)
"""

NOAA_ENTRY = """## Decisions

- Route (worker): chosen `omp meta/muse-ember-1.1 high` - no AA high row
  - Weighed (pilot): `Muse Ember 1.1@high` (no-aa-row@high; pilot=omp-2026-12-18 (18/18, 13.3s med, $0.03188); nearest-aa=max (v5.0.2 41/$0.0773)); `DeepSeek-V4.1-Flash@high` (no-aa-row@high; pilot=omp-2026-12-18 (18/18, 8.3s med); nearest-aa=max (v5.0.2 41/$0.36))
"""


def hc_run(program: str, task: str = TASK, labels: str = "") -> str:
    extra = f" {labels}" if labels else ""
    return (
        "hc run --bg --json --no-parent --name demo-1 --cwd /tmp "
        f"--label laima=1 --label laima.task={task} --label laima.owner=t9{extra} "
        f"-- /usr/bin/env PATH=\"$PATH\" {program}"
    )


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.core = root / "core"
        (self.core / "docs").mkdir(parents=True)
        self.comparison = self.core / "docs" / "model-routing-2026-12.md"
        self.comparison.write_text(COMPARISON, encoding="utf-8")
        self.vault = root / "local"
        self.task_dir = self.vault / "work" / TASK
        self.task_dir.mkdir(parents=True)
        self.record = self.task_dir / f"{TASK}.md"
        self.record.write_text(VALID_ENTRY, encoding="utf-8")

    def env(self, **extra: str) -> dict:
        clean = {k: v for k, v in os.environ.items()
                 if k not in ("LAIMA_SKIP_ROUTE_CHECK", "LAIMA_CORE", "LAIMA_VAULT")}
        clean.update(extra)
        return clean

    def hook(self, command: str, extra_args=(), **env: str) -> subprocess.CompletedProcess:
        payload = json.dumps({
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "permission_mode": "bypassPermissions",
        })
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--hook", "codex", "--core", str(self.core),
             "--vault", str(self.vault), *extra_args],
            input=payload, text=True, capture_output=True, env=self.env(**env))

    def direct(self, harness="omp", model="meta/muse-ember-1.1", effort="max",
               task=TASK, comparison=None, record=None, **env: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--task", task, "--harness", harness,
             "--model", model, "--effort", effort, "--core", str(self.core),
             "--vault", str(self.vault),
             *(["--comparison", str(comparison)] if comparison else []),
             *(["--record", str(record)] if record else [])],
            text=True, capture_output=True, env=self.env(**env))

    def assertAllowed(self, done: subprocess.CompletedProcess) -> None:
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "", done.stdout)

    def assertDenied(self, done: subprocess.CompletedProcess, code: int, needle: str = "") -> None:
        self.assertEqual(done.returncode, 0, done.stderr)
        payload = json.loads(done.stdout)
        output = payload["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "PreToolUse")
        self.assertEqual(output["permissionDecision"], "deny")
        self.assertIn(f"(exit {code})", output["permissionDecisionReason"])
        if needle:
            self.assertIn(needle, output["permissionDecisionReason"])


class HookAllowTest(Base):
    def test_ordinary_shell_and_unlabelled_hc_pass(self) -> None:
        for command in (
            "ls -la && grep -rn 'laima.task=' docs | head",
            "echo 'hc run --label laima=1 --label laima.task=2026-01-01-demo -- claude'",
            "hc ls --json --label laima=1",
            "hc run --bg --name demo zsh",
            "cat <<'EOF'\nhc run --bg --label laima=1 --label laima.task=2026-01-01-demo -- claude\nEOF",
            "sh -c 'hc ls --json'",
        ):
            with self.subTest(command=command[:40]):
                self.assertAllowed(self.hook(command))

    def test_valid_omp_exact_route_launches(self) -> None:
        self.assertAllowed(self.hook(hc_run(
            "omp --model meta/muse-ember-1.1 --thinking max 'Read the brief.'")))

    def test_valid_codex_and_claude_forms(self) -> None:
        self.record.write_text(
            VALID_ENTRY
            + "\n- Route (worker): chosen `codex gpt-6.2-sol high` - codex form\n"
              "  - Weighed (AA v5.0.2): `Muse Ember 1.1@max` (`41`, `$0.0773`); `Claude Opus 5.5@high` (`52`, `$3.46`)\n"
            + "\n- Route (worker): chosen `claude opus high` - literal alias token\n"
              "  - Weighed (AA v5.0.2): `Claude Opus 5.5@high` (`52`, `$3.46`); `Claude Haiku 5.5@high` (`30`, `$0.66`)\n",
            encoding="utf-8")
        self.assertAllowed(self.hook(hc_run(
            "codex --no-daemon -m gpt-6.2-sol -c model_reasoning_effort=high 'Read it.'")))
        self.assertAllowed(self.hook(hc_run(
            "claude --model opus --effort high 'Read it.'")))

    def test_report_working_and_absolute_hc_valid(self) -> None:
        program = (f"'{REPO_ROOT}/adapters/multiplexers/herdr/scripts/report-working' omp -- "
                   "omp --model meta/muse-ember-1.1 --thinking=max")
        self.assertAllowed(self.hook(hc_run(program)))
        absolute = hc_run("omp --model meta/muse-ember-1.1 --thinking max")
        self.assertAllowed(self.hook("/usr/local/bin/" + absolute))

    def test_more_literal_forms(self) -> None:
        self.assertAllowed(self.hook(
            f"hc run --bg --label=laima=1 --label=laima.task={TASK} "
            "-- omp --model=meta/muse-ember-1.1 --thinking=max"))
        self.assertAllowed(self.hook(
            "PATH=/usr/bin:$PATH " + hc_run("omp --model meta/muse-ember-1.1 --thinking max")))
        self.assertAllowed(self.hook(
            "hc run --bg --label laima=1 --label laima.task=" + TASK + " "
            "--label laima.owner=t9 omp --model meta/muse-ember-1.1 --thinking max"))
        self.record.write_text(
            "## Decisions\n\n- Route (worker): chosen `codex gpt-6.2-sol high` - form\n"
            "  - Weighed (AA v5.0.2): `Muse Ember 1.1@max` (`41`, `$0.0773`); `Claude Opus 5.5@high` (`52`, `$3.46`)\n",
            encoding="utf-8")
        self.assertAllowed(self.hook(hc_run("codex --model=gpt-6.2-sol -c=model_reasoning_effort=high")))
        self.record.write_text("## Decisions\n\nNothing.\n", encoding="utf-8")
        self.assertDenied(self.hook("echo \"$(" + hc_run(
            "omp --model meta/muse-ember-1.1 --thinking max") + ")\""), 3)

    def test_lead_child_block_in_report(self) -> None:
        self.record.write_text("## Decisions\n\n- Scope note only.\n", encoding="utf-8")
        (self.task_dir / "report-lead.md").write_text(VALID_ENTRY, encoding="utf-8")
        self.assertAllowed(self.hook(hc_run("omp --model meta/muse-ember-1.1 --thinking max")))


class HookDenyTest(Base):
    def test_missing_entry_missing_flags_and_missing_task(self) -> None:
        self.record.write_text("## Decisions\n\nNothing routed yet.\n", encoding="utf-8")
        self.assertDenied(self.hook(hc_run("omp --model meta/muse-ember-1.1 --thinking max")), 3, "no Route entry")
        self.record.write_text(VALID_ENTRY, encoding="utf-8")
        self.assertDenied(self.hook(hc_run("omp --model meta/muse-ember-1.1")), 2, "explicit effort")
        self.assertDenied(self.hook(hc_run("omp --thinking max")), 2, "explicit model")
        self.assertDenied(self.hook(hc_run("omp --model meta/muse-ember-1.1 --thinking max",
                                           task="")), 2, "laima.task")

    def test_effort_mismatch_and_wrong_cost(self) -> None:
        self.assertDenied(self.hook(hc_run("omp --model meta/muse-ember-1.1 --thinking high")), 4, "does not literally match")
        self.record.write_text(VALID_ENTRY.replace("$0.0773", "$0.99"), encoding="utf-8")
        self.assertDenied(self.hook(hc_run("omp --model meta/muse-ember-1.1 --thinking max")), 4, "does not match an actual")

    def test_one_candidate_needs_drop_or_carveout(self) -> None:
        one = ("## Decisions\n\n- Route (worker): chosen `omp meta/muse-ember-1.1 max` - x\n"
               "  - Weighed (AA v5.0.2): `Muse Ember 1.1@max` (`41`, `$0.0773`)\n")
        self.record.write_text(one, encoding="utf-8")
        self.assertDenied(self.hook(hc_run("omp --model meta/muse-ember-1.1 --thinking max")), 3)
        self.record.write_text(one + "  - Dropped: `claude opus max` (user rule: unavailable here)\n",
                               encoding="utf-8")
        self.assertAllowed(self.hook(hc_run("omp --model meta/muse-ember-1.1 --thinking max")))
        carve = ("## Decisions\n\n- Route (worker): chosen `omp meta/muse-ember-1.1 max` - x\n"
                 "  - Carve-out user-pick (\"use this one\")\n")
        self.record.write_text(carve, encoding="utf-8")
        self.assertAllowed(self.hook(hc_run("omp --model meta/muse-ember-1.1 --thinking max")))

    def test_mixed_versions_and_effort_row_mismatch(self) -> None:
        mixed = VALID_ENTRY.replace(
            "`Claude Opus 5.5@high` (`52`, `$3.46`)",
            "`Muse Ember 1.1@max` (v5.1 `37`, `$0.0882`)")
        self.record.write_text(mixed, encoding="utf-8")
        self.assertDenied(self.hook(hc_run("omp --model meta/muse-ember-1.1 --thinking max")), 4, "mix benchmark versions")

    def test_unsupported_forms_deny(self) -> None:
        self.assertDenied(self.hook(hc_run("node server.js")), 2, "unsupported Laima launch program")
        self.assertDenied(self.hook(
            "herdr-app do terminal.run '{\"argv\":[\"claude\"],\"labels\":{\"laima.task\":" + TASK + "}}'"),
            2, "herdr-app")
        self.record.write_text("## Decisions\n\nNothing.\n", encoding="utf-8")
        self.assertDenied(self.hook("sh -c '" + hc_run("omp --model meta/muse-ember-1.1 --thinking max") + "'"), 3)

    def test_compound_second_launch_gated(self) -> None:
        command = "true && " + hc_run("omp --model meta/muse-ember-1.1 --thinking max", task="2026-12-21-other")
        self.assertDenied(self.hook(command), 2, "no task record")


class BreakGlassTest(Base):
    def test_prefix_assignment_skips_and_appends(self) -> None:
        command = 'LAIMA_SKIP_ROUTE_CHECK="parser bug" ' + hc_run(
            "omp --model meta/muse-ember-1.1 --thinking max", task="2026-12-21-other")
        done = self.hook(command)
        self.assertAllowed(done)
        self.assertIn("break-glass", done.stderr)

    def test_prefix_assignment_appends_to_record(self) -> None:
        command = 'LAIMA_SKIP_ROUTE_CHECK="parser bug" ' + hc_run(
            "omp --model meta/muse-ember-1.1 --thinking max")
        self.assertAllowed(self.hook(command))
        self.assertIn("Route check skipped by break-glass: parser bug",
                      self.record.read_text(encoding="utf-8"))

    def test_direct_env_skips(self) -> None:
        done = self.direct(task="2026-12-21-other", LAIMA_SKIP_ROUTE_CHECK="incident relief")
        self.assertEqual(done.returncode, 0, done.stderr)


class DirectTest(Base):
    def test_noaa_row_with_pilot_and_nearest(self) -> None:
        self.record.write_text(NOAA_ENTRY, encoding="utf-8")
        done = self.direct(model="meta/muse-ember-1.1", effort="high")
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_citing_max_row_for_high_effort_denies(self) -> None:
        entry = ("## Decisions\n\n- Route (worker): chosen `omp meta/muse-ember-1.1 high` - bad cite\n"
                 "  - Weighed (AA v5.0.2): `Muse Ember 1.1@high` (`41`, `$0.0773`); `Claude Opus 5.5@high` (`52`, `$3.46`)\n")
        self.record.write_text(entry, encoding="utf-8")
        done = self.direct(effort="high")
        self.assertEqual(done.returncode, 4, done.stderr)
        self.assertIn("no such effort row", done.stderr)

    def test_incident_fast_path_survives_missing_comparison(self) -> None:
        entry = ("## Decisions\n\n- Route (worker): chosen `omp meta/muse-ember-1.1 max` - relief\n"
                 "  - Carve-out incident-fast-path (\"INC-42\")\n")
        self.record.write_text(entry, encoding="utf-8")
        missing = self.core / "docs" / "absent.md"
        done = self.direct(comparison=missing)
        self.assertEqual(done.returncode, 0, done.stderr)
        # Without the quoted source it is not a valid carve-out.
        self.record.write_text(entry.replace(' ("INC-42")', ""), encoding="utf-8")
        self.assertEqual(self.direct(comparison=missing).returncode, 3)

    def test_symlinked_record_denies(self) -> None:
        target = self.task_dir / "elsewhere.md"
        target.write_text(VALID_ENTRY, encoding="utf-8")
        self.record.unlink()
        self.record.symlink_to(target)
        done = self.direct()
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertIn("symlink", done.stderr)

    def test_real_comparison_rows(self) -> None:
        done = subprocess.run(
            [sys.executable, str(SCRIPT), "--task", TASK, "--harness", "omp",
             "--model", "meta/muse-ember-1.1", "--effort", "max",
             "--vault", str(self.vault)],
            text=True, capture_output=True, env=self.env())
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
