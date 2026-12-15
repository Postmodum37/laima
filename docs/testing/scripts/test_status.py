"""Subprocess tests for .agents/skills/wrap-up/scripts/status."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts" / "status"


def stamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%d %H:%M")


class StatusTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.work = self.root / "work"
        self.work.mkdir()
        self.folders = self.root / "task-folders"
        self.folders.mkdir()
        self.now = datetime.now().replace(second=0, microsecond=0)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write_record(
        self,
        task_id: str,
        fields: Optional[Dict[str, str]] = None,
    ) -> Path:
        path = self.work / f"{task_id}.md"
        merged: Dict[str, str] = {
            "id": task_id,
            "project": "demo",
            "workflow": "build",
            "opened": stamp(self.now - timedelta(days=3)),
            "not_before": "",
            "due": "",
            "waiting_on": "",
            "needs_user": "",
            "closed": "",
            "outcome": "",
            "worktree": "",
            "sessions": "[]",
        }
        if fields:
            merged.update(fields)
        lines = ["---"] + [f"{key}: {value}" for key, value in merged.items()] + ["---", ""]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def fake_hc(self, name: str, body: str) -> Path:
        path = self.root / name
        path.write_text("#!/usr/bin/env python3\n" + body, encoding="utf-8")
        path.chmod(0o755)
        return path

    def hc_json(self, terminals: List[Dict[str, str]]) -> Path:
        payload = json.dumps({"terminals": terminals})
        return self.fake_hc("hc-ok", f"import sys; sys.stdout.write({payload!r})\n")

    def run_status(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [str(SCRIPT), *args], text=True, capture_output=True, timeout=60
        )

    def default_args(self, hc: Path) -> List[str]:
        return [str(self.work), "--hc", str(hc), "--task-folders", str(self.folders)]

    def seed_counts(self) -> None:
        self.write_record(
            "2020-01-01-overdue",
            {
                "due": stamp(self.now - timedelta(days=1)),
                "needs_user": stamp(self.now - timedelta(days=1)),
            },
        )
        self.write_record(
            "2020-01-02-arrived",
            {"not_before": stamp(self.now.replace(hour=0, minute=0))},
        )
        self.write_record("2020-01-03-open")
        self.write_record(
            "2020-01-04-closed",
            {"closed": stamp(self.now), "outcome": "delivered"},
        )

    def add_report(self, task_id: str, filename: str) -> None:
        reports = self.folders / task_id / "reports"
        reports.mkdir(parents=True, exist_ok=True)
        (reports / filename).write_text("report\n", encoding="utf-8")

    def test_combined_sections(self) -> None:
        self.seed_counts()
        (self.work / "2020-01-05-empty.md").write_text("", encoding="utf-8")
        self.add_report("2020-01-01-overdue", "report-a.md")
        self.add_report("2020-01-01-overdue", "report-b.md")
        self.add_report("2020-01-01-overdue", "notes.md")
        self.add_report("2020-01-03-open", "report-c.md")
        self.add_report("2020-01-04-closed", "report-z.md")
        hc = self.hc_json(
            [
                {
                    "address": "t2",
                    "name": "worker-one",
                    "agent": "omp",
                    "state": "live",
                    "status": "working",
                },
                {"address": "t1", "agent": "zsh", "state": "live"},
            ]
        )
        proc = self.run_status(*self.default_args(hc))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = proc.stdout
        self.assertIn("sessions: 2 live via hc (1 working; 1 no-status; 1 named)", out)
        self.assertIn("t2 worker-one omp live working", out)
        self.assertIn(
            "tasks: needs-user 1; overdue 1; due-today 0; arrived 1; open 1; "
            "waiting 0; later 0; unreadable 1",
            out,
        )
        self.assertIn("needs-user: 2020-01-01-overdue", out)
        self.assertIn("reports: pending unknown", out)
        self.assertIn("report files for open tasks: 3 in 2 folder(s)", out)
        self.assertNotIn("2020-01-04-closed", out)

    def test_hc_not_found_is_unknown_not_error(self) -> None:
        self.seed_counts()
        proc = self.run_status(
            str(self.work),
            "--hc",
            str(self.root / "nope" / "hc"),
            "--task-folders",
            str(self.folders),
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("sessions: unknown: hc not found", proc.stdout)
        self.assertIn("needs-user 1;", proc.stdout)

    def test_hc_failure_is_unknown_not_error(self) -> None:
        self.seed_counts()
        hc = self.fake_hc("hc-bad", "import sys; sys.stderr.write('boom\\n'); sys.exit(3)\n")
        proc = self.run_status(*self.default_args(hc))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("sessions: unknown: hc ls failed (exit 3): boom", proc.stdout)

    def test_hc_garbage_output_is_unknown(self) -> None:
        self.seed_counts()
        hc = self.fake_hc("hc-garbage", "import sys; sys.stdout.write('not json\\n')\n")
        proc = self.run_status(*self.default_args(hc))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("sessions: unknown: hc ls output not understood", proc.stdout)

    def test_missing_work_dir_is_unknown_not_error(self) -> None:
        hc = self.hc_json([])
        proc = self.run_status(
            str(self.work / "nope"),
            "--hc",
            str(hc),
            "--task-folders",
            str(self.folders),
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("sessions: 0 live via hc", proc.stdout)
        self.assertIn("tasks: unknown: open-tasks failed", proc.stdout)
        self.assertIn("reports: unknown: open tasks unknown", proc.stdout)

    def test_missing_task_folders_is_unknown_not_error(self) -> None:
        self.seed_counts()
        hc = self.hc_json([])
        proc = self.run_status(
            str(self.work),
            "--hc",
            str(hc),
            "--task-folders",
            str(self.root / "no-folders"),
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("reports: unknown: task folders not found", proc.stdout)

    def test_empty_vault_zero_counts(self) -> None:
        hc = self.hc_json([])
        proc = self.run_status(*self.default_args(hc))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(
            "tasks: needs-user 0; overdue 0; due-today 0; arrived 0; open 0; "
            "waiting 0; later 0; unreadable 0",
            proc.stdout,
        )
        self.assertIn("needs-user: none", proc.stdout)
        self.assertIn("report files for open tasks: 0 in 0 folder(s)", proc.stdout)

    def test_help_documents_format_and_exits(self) -> None:
        proc = self.run_status("--help")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("--hc", proc.stdout)
        self.assertIn("--task-folders", proc.stdout)
        self.assertIn("Exit codes", proc.stdout)

    def test_extra_args_exit_2(self) -> None:
        proc = self.run_status(str(self.work), str(self.work))
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
