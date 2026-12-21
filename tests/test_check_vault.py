"""Subprocess tests for .agents/skills/wrap-up/scripts/check-vault."""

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
from typing import Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts" / "check-vault"


def _run_vault(
    vault: Optional[Path],
    *args: str,
    direct: bool = False,
) -> subprocess.CompletedProcess:
    cmd: List[str] = [str(SCRIPT)] if direct else [sys.executable, str(SCRIPT)]
    if vault is not None:
        cmd.extend(["--vault", str(vault)])
    cmd.extend(args)
    return subprocess.run(cmd, text=True, capture_output=True)


def _make_clean_vault(root: Path) -> None:
    (root / "work" / "archive" / "2026-11").mkdir(parents=True)
    (root / "Laima" / "log").mkdir(parents=True)
    (root / "Laima" / "index.md").write_text("# Index\n\nClean vault.\n", encoding="utf-8")

    # 1. Open active task with answered multi-line Q&A and CRLF frontmatter.
    (root / "work" / "2026-12-03-active.md").write_bytes(
        (
            "---\r\n"
            "id: 2026-12-03-active\r\n"
            "project: demo\r\n"
            "workflow: build\r\n"
            "opened: 2026-12-03 10:00\r\n"
            "not_before:\r\n"
            "due:\r\n"
            "waiting_on:\r\n"
            "needs_user:\r\n"
            "closed:\r\n"
            "outcome:\r\n"
            "branch: feat/demo\r\n"
            "pr:\r\n"
            "worktree:\r\n"
            'sessions: ["codex:abc123"]\r\n'
            "source: the user\r\n"
            "---\r\n"
            "## Asked\r\n"
            "Build it.\r\n"
            "## Timeline\r\n"
            "- 10:00 opened\r\n"
            "- 10:05 builder launched (codex:abc123, address t1)\r\n"
            "## Questions and answers\r\n"
            "- 10:30 Q: Approve plan?\r\n"
            '  A (10:35): "Yes"\r\n'
            "## Follow-ups\r\n"
        ).encode("utf-8")
    )

    # 2. Parked task with no needs_user.
    (root / "work" / "2026-12-02-parked.md").write_text(
        "---\n"
        "id: 2026-12-02-parked\n"
        "project: demo\n"
        "workflow: investigate\n"
        "opened: 2026-12-02 09:00\n"
        "not_before:\n"
        "due:\n"
        "waiting_on:\n"
        "needs_user:\n"
        "closed:\n"
        "outcome:\n"
        "worktree:\n"
        "sessions: []\n"
        "---\n"
        "## Timeline\n"
        "- 09:00 opened\n"
        "## Questions and answers\n"
        "- 09:10 Q: Continue now?\n"
        "## Follow-ups\n"
        "parked: user resumes after release\n",
        encoding="utf-8",
    )

    # 3. Future not_before task.
    (root / "work" / "2026-12-01-later.md").write_text(
        "---\n"
        "id: 2026-12-01-later\n"
        "project: demo\n"
        "workflow: build\n"
        "opened: 2026-12-01 09:00\n"
        "not_before: 2026-12-10\n"
        "needs_user:\n"
        "closed:\n"
        "outcome:\n"
        "worktree:\n"
        "sessions: []\n"
        "---\n"
        "## Timeline\n"
        "- 09:00 opened\n"
        "## Questions and answers\n"
        "## Follow-ups\n",
        encoding="utf-8",
    )

    # 4. Archived closed record in matching YYYY-MM folder.
    (root / "work" / "archive" / "2026-11" / "2026-11-29-done.md").write_text(
        "---\n"
        "id: 2026-11-29-done\n"
        "project: demo\n"
        "workflow: build\n"
        "opened: 2026-11-29 10:00\n"
        "needs_user:\n"
        "closed: 2026-11-29 12:00\n"
        "outcome: delivered\n"
        "worktree:\n"
        'sessions: ["claude:999"]\n'
        "---\n"
        "## Timeline\n"
        "- 10:00 opened\n"
        "- 10:05 builder launched (claude:999)\n"
        "## Questions and answers\n"
        "## Follow-ups\n",
        encoding="utf-8",
    )

    # 5. Clean daily log.
    (root / "Laima" / "log" / "2026-12-03.md").write_text(
        "- 10:00 [[2026-12-03-active]] opened — build task\n"
        "- 10:05 [[2026-12-03-active]] launched — builder started (builder codex:abc123) → t1\n"
        "- 10:25 [[2026-12-03-active]] handed-off — build verified (builder codex:abc123) → abcdef1; held t1 until review\n"
        "- 10:30 [[2026-12-03-active]] asked — approve plan?\n"
        "- 10:35 [[2026-12-03-active]] answered — approved; released t1\n",
        encoding="utf-8",
    )


def _write_record(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


class CheckVaultTests(unittest.TestCase):
    def test_cross_archive_duplicate_id_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            active = root / "work/2026-12-03-active.md"
            archived = root / "work/archive/2026-12" / active.name
            _write_record(archived, active.read_text(encoding="utf-8"))
            res = _run_vault(root, "--include-archive")
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertIn("duplicate-id", res.stdout)

    def test_clean_vault_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            res = _run_vault(vault, "--include-archive", direct=True)
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            self.assertIn("OK (0 errors, 0 warnings)", res.stdout)

    def test_placeholder_times_in_record_index_and_log(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            rec = vault / "work" / "2026-12-03-active.md"
            rec.write_text(
                rec.read_text(encoding="utf-8") + "- 17:3x approximate step\n",
                encoding="utf-8",
            )
            res1 = _run_vault(vault)
            self.assertEqual(res1.returncode, 1)
            self.assertIn("placeholder-time", res1.stdout)

        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            (vault / "Laima" / "index.md").write_text(
                "# Index\nUpdated 14:XX.\n", encoding="utf-8"
            )
            res2 = _run_vault(vault)
            self.assertEqual(res2.returncode, 1)
            self.assertIn("Laima/index.md:2: placeholder-time", res2.stdout)

        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            log = vault / "Laima" / "log" / "2026-12-03.md"
            log.write_text(
                log.read_text(encoding="utf-8")
                + "- 11:00 [[laima]] wrap-up — checked around 17:3x\n",
                encoding="utf-8",
            )
            res3 = _run_vault(vault)
            self.assertEqual(res3.returncode, 1)
            self.assertIn("Laima/log/2026-12-03.md:6: placeholder-time", res3.stdout)

    def test_ratios_and_hex_are_not_placeholder_times(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            rec = vault / "work" / "2026-12-03-active.md"
            rec.write_text(rec.read_text(encoding="utf-8") + "Scaled 1:1x, then 100:1xy at 10:0x1f.\n", encoding="utf-8")
            res = _run_vault(vault, "--strict")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_stale_needs_user_on_closed_archived_record(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "archive" / "2026-11" / "2026-11-29-pilot.md",
                "---\n"
                "id: 2026-11-29-pilot\n"
                "opened: 2026-11-29 10:00\n"
                'needs_user: "2026-11-29 19:20 — Grade pilot"\n'
                "closed: 2026-11-29 19:27\n"
                "outcome: delivered\n"
                "worktree:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "## Questions and answers\n"
                "## Follow-ups\n",
            )
            res = _run_vault(vault, "--include-archive")
            self.assertEqual(res.returncode, 1)
            self.assertIn("stale-needs-user", res.stdout)

    def test_stale_needs_user_on_parked_and_fence_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-parked-bad.md",
                "---\n"
                "id: 2026-12-03-parked-bad\n"
                "opened: 2026-12-03 10:00\n"
                'needs_user: "2026-12-03 10:05 — Pick option"\n'
                "closed:\n"
                "outcome:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "## Questions and answers\n"
                "- 10:05 Q: Pick option?\n"
                "## Follow-ups\n"
                "- parked: user checks next week\n",
            )
            res = _run_vault(vault)
            self.assertEqual(res.returncode, 1)
            self.assertIn("stale-needs-user", res.stdout)

            # parked: inside a fenced block or HTML comment must NOT trigger stale-needs-user.
            _write_record(
                vault / "work" / "2026-12-03-parked-bad.md",
                "---\n"
                "id: 2026-12-03-parked-bad\n"
                "opened: 2026-12-03 10:00\n"
                'needs_user: "2026-12-03 10:05 — Pick option"\n'
                "closed:\n"
                "outcome:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "## Questions and answers\n"
                "- 10:05 Q: Pick option?\n"
                "## Follow-ups\n"
                "```markdown\n"
                "parked: example only\n"
                "```\n"
                "<!--\n"
                "parked: commented out\n"
                "-->\n",
            )
            ok = _run_vault(vault)
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

    def test_needs_user_allowed_beside_future_not_before_but_needs_a_question(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-future.md",
                "---\n"
                "id: 2026-12-03-future\n"
                "opened: 2026-12-03 10:00\n"
                "not_before: 2099-12-10\n"
                'needs_user: "2026-12-03 10:05 — Pick region"\n'
                "closed:\n"
                "outcome:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "## Questions and answers\n"
                "- 10:05 Q: Pick region?\n"
                "## Follow-ups\n",
            )
            res = _run_vault(vault, "--strict")
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-noq.md",
                "---\n"
                "id: 2026-12-03-noq\n"
                "opened: 2026-12-03 10:00\n"
                'needs_user: "2026-12-03 10:05 — Ghost question"\n'
                "closed:\n"
                "outcome:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "## Questions and answers\n"
                "## Follow-ups\n",
            )
            res = _run_vault(vault)
            self.assertEqual(res.returncode, 1)
            self.assertIn("needs-user-no-question", res.stdout)

    def test_unanswered_trailing_q_warns_and_multiline_shared_a_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-shared.md",
                "---\n"
                "id: 2026-12-03-shared\n"
                "opened: 2026-12-03 10:00\n"
                "needs_user:\n"
                "closed:\n"
                "outcome:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "## Questions and answers\n"
                '- 10:05 Q: First?  A (10:06): "Yes"\n'
                "- 10:10 Q1: Choice A?\n"
                "- 10:10 Q2: Choice B?\n"
                '  A (10:15): "A=1, B=2"\n'
                "## Follow-ups\n",
            )
            ok = _run_vault(vault, "--strict")
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

            # Now append an unanswered Q with empty needs_user -> WARN.
            rec = vault / "work" / "2026-12-03-shared.md"
            rec.write_text(
                rec.read_text(encoding="utf-8").replace(
                    "## Follow-ups\n",
                    "- 10:20 Q: Merge now?\n## Follow-ups\n",
                ),
                encoding="utf-8",
            )
            warn = _run_vault(vault)
            self.assertEqual(warn.returncode, 0, msg=warn.stdout + warn.stderr)
            self.assertIn("WARN  work/2026-12-03-shared.md: unanswered-question", warn.stdout)

            strict = _run_vault(vault, "--strict")
            self.assertEqual(strict.returncode, 1)

    def test_earlier_unanswered_q_not_cleared_by_later_inline_answer(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            rec = vault / "work" / "2026-12-03-batch.md"
            _write_record(
                rec,
                "---\n"
                "id: 2026-12-03-batch\n"
                "opened: 2026-12-03 10:00\n"
                "needs_user:\n"
                "closed:\n"
                "outcome:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "## Questions and answers\n"
                "- 10:05 Q1: First choice?\n"
                '- 10:10 Q2: Second choice?  A (10:15): "Yes"\n'
                "## Follow-ups\n",
            )
            warn = _run_vault(vault)
            self.assertEqual(warn.returncode, 0, msg=warn.stdout + warn.stderr)
            self.assertIn("WARN  work/2026-12-03-batch.md: unanswered-question", warn.stdout)
            strict = _run_vault(vault, "--strict")
            self.assertEqual(strict.returncode, 1)

            # A later Q3 + separate A discharges Q3 only, leaving abandoned Q1 flagged.
            rec.write_text(
                rec.read_text(encoding="utf-8").replace(
                    "## Follow-ups\n",
                    '- 10:20 Q3: Third?\n  A (10:25): "Done"\n## Follow-ups\n',
                ),
                encoding="utf-8",
            )
            warn2 = _run_vault(vault)
            self.assertEqual(warn2.returncode, 0, msg=warn2.stdout + warn2.stderr)
            self.assertIn("WARN  work/2026-12-03-batch.md: unanswered-question", warn2.stdout)
            strict2 = _run_vault(vault, "--strict")
            self.assertEqual(strict2.returncode, 1)

            # A future not_before does not excuse a question without its cue; parking the task does.
            rec.write_text(
                rec.read_text(encoding="utf-8").replace(
                    "needs_user:\n",
                    "not_before: 2099-12-10\nneeds_user:\n",
                ),
                encoding="utf-8",
            )
            self.assertIn("unanswered-question", _run_vault(vault).stdout)
            rec.write_text(rec.read_text(encoding="utf-8") + "parked: user resumes after release\n", encoding="utf-8")
            deferred = _run_vault(vault, "--strict")
            self.assertEqual(deferred.returncode, 0, msg=deferred.stdout + deferred.stderr)

    def test_answered_question_with_leftover_cue_warns(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            rec = vault / "work" / "2026-12-03-cue.md"
            head = (
                "---\nid: 2026-12-03-cue\nopened: 2026-12-03 10:00\n"
                'needs_user: "2026-12-03 10:05 — Pick"\nclosed:\nsessions: []\n---\n## Questions and answers\n'
            )
            for qa, warns in (
                ('- 10:05 Q: Pick?  A (10:06): "Yes"\n', True),
                ('- 10:05 Q: Pick?\n  A (10:06): "Yes"\n', True),
                ('- 10:05 Q1: Pick?  A (10:06): "Yes"\n- 10:07 Q2: Merge?\n', False),
            ):
                with self.subTest(qa=qa):
                    _write_record(rec, head + qa)
                    res = _run_vault(vault)
                    self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                    self.assertEqual("WARN  work/2026-12-03-cue.md: answered-needs-user" in res.stdout, warns, res.stdout)

    def test_invalid_dates_are_errors(self) -> None:
        bad = (
            ("due", "Friday"),
            ("not_before", "tomorrow"),
            ("not_before", "2026-12-21T09:00"),
            ("closed", "yes"),
            ("opened", "2026-02-30"),
            ("opened", "2026-12-03 24:00"),
            ("due", "2026-12-3"),
            ("due", "2026-12-03 9:00"),
            ("due", "2026-12-03 09:00 or so"),
        )
        good = ("", "2026-12-03", "2026-12-03 09:00", '"2026-12-03 09:00"', "2028-02-29", "~", "2026-12-03 # local")
        with tempfile.TemporaryDirectory() as td:
            rec = Path(td) / "2026-12-03-dates.md"

            def check(key: str, value: str) -> str:
                fields = {"id": rec.stem, "opened": "2026-12-03 10:00", key: value}
                if key == "closed" and value not in ("", "~"):
                    fields["outcome"] = "answered"
                _write_record(rec, "---\n" + "".join(f"{k}: {v}\n" for k, v in fields.items()) + "---\n")
                return _run_vault(None, "--record", str(rec)).stdout

            for key, value in bad:
                with self.subTest(key=key, value=value):
                    self.assertIn(f'invalid-date — {key} "{value}"', check(key, value))
            for key in ("opened", "not_before", "due", "closed"):
                for value in good:
                    with self.subTest(key=key, value=value):
                        self.assertIn("(0 errors", check(key, value))

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root reads unreadable folders")
    def test_unreadable_work_folder_is_an_incomplete_scan(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            (vault / "work").chmod(0o311)
            try:
                res = _run_vault(vault)
            finally:
                (vault / "work").chmod(0o755)
            self.assertEqual((res.returncode, res.stderr), (1, ""))
            self.assertEqual(res.stdout.count("ERROR work: incomplete-scan"), 1, res.stdout)

    def test_undated_work_entries_warn(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            work = vault / "work"
            (work / "AGENTS.md").write_text("# Guide\n", encoding="utf-8")
            (work / ".DS_Store").write_text("", encoding="utf-8")
            self.assertEqual(_run_vault(vault, "--strict").returncode, 0)
            _write_record(work / "fix-login" / "fix-login.md", "---\nid: fix-login\n---\n")
            (work / "notes.md").write_text("Loose\n", encoding="utf-8")
            res = _run_vault(vault)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("WARN  work/fix-login: undated-entry", res.stdout)
            self.assertIn("WARN  work/notes.md: undated-entry", res.stdout)
            self.assertIn("(0 errors, 2 warnings)", res.stdout)

    def test_frontmatter_and_lifecycle_errors(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            # 1. Missing frontmatter.
            _write_record(vault / "work" / "2026-12-03-nofm.md", "# No frontmatter\n")
            # 2. id != filename.
            _write_record(
                vault / "work" / "2026-12-03-wrongid.md",
                "---\nid: 2026-12-03-other\nopened: 2026-12-03 10:00\nsessions: []\n---\n",
            )
            # 3. closed without outcome + worktree still set.
            _write_record(
                vault / "work" / "2026-12-03-noout.md",
                "---\n"
                "id: 2026-12-03-noout\n"
                "closed: 2026-12-03 12:00\n"
                "outcome:\n"
                "worktree: /tmp/wt\n"
                "sessions: []\n"
                "---\n",
            )
            # 4. invalid outcome.
            _write_record(
                vault / "work" / "2026-12-03-badout.md",
                "---\n"
                "id: 2026-12-03-badout\n"
                "closed: 2026-12-03 12:00\n"
                "outcome: shipped\n"
                "worktree:\n"
                "sessions: []\n"
                "---\n",
            )
            # 5. outcome without closed.
            _write_record(
                vault / "work" / "2026-12-03-outonly.md",
                "---\n"
                "id: 2026-12-03-outonly\n"
                "closed:\n"
                "outcome: delivered\n"
                "sessions: []\n"
                "---\n",
            )
            # 6. archived in wrong month.
            _write_record(
                vault / "work" / "archive" / "2026-11" / "2026-12-01-wrongmonth.md",
                "---\n"
                "id: 2026-12-01-wrongmonth\n"
                "closed: 2026-12-01 12:00\n"
                "outcome: delivered\n"
                "worktree:\n"
                "sessions: []\n"
                "---\n",
            )

            res = _run_vault(vault, "--include-archive")
            self.assertEqual(res.returncode, 1)
            for rule in (
                "frontmatter",
                "id-mismatch",
                "closed-outcome",
                "closed-worktree",
                "invalid-outcome",
                "outcome-unclosed",
                "archive-month",
                "needs-archive",
            ):
                self.assertIn(rule, res.stdout, msg=f"missing rule {rule} in:\n{res.stdout}")

    def test_misplaced_q_in_timeline_and_missing_session_id(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-misplaced.md",
                "---\n"
                "id: 2026-12-03-misplaced\n"
                "opened: 2026-12-03 10:00\n"
                "closed:\n"
                "outcome:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "- 10:05 builder launched (address t1)\n"
                "- 12:11 Q: merge #287?\n"
                "## Questions and answers\n"
                "## Follow-ups\n",
            )
            res = _run_vault(vault)
            self.assertEqual(res.returncode, 1)
            self.assertIn("misplaced-question", res.stdout)
            self.assertIn("missing-session-id", res.stdout)

    def test_daily_log_format_order_and_event(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            (vault / "Laima" / "log" / "2026-12-03.md").write_text(
                "- '22:06' [['2026-12-03-active']] opened — shell quoted\n"
                "- 10:10 [[2026-12-03-active]] closed — invalid event\n"
                "- 10:05 [[2026-12-03-active]] opened — out of order\n",
                encoding="utf-8",
            )
            res = _run_vault(vault)
            self.assertEqual(res.returncode, 1)
            for rule in ("log-format", "log-event", "log-order"):
                self.assertIn(rule, res.stdout, msg=f"missing rule {rule} in:\n{res.stdout}")

    def test_log_days_and_all_logs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            (vault / "Laima" / "log" / "2026-11-24.md").write_text(
                "- '22:06' [['2026-11-24-old']] opened — shell quoted\n",
                encoding="utf-8",
            )
            (vault / "Laima" / "log" / "2026-11-28.md").write_text(
                "- 10:00 [[2026-11-28-old]] handed-off — done (worker claude:123) → abc\n",
                encoding="utf-8",
            )
            (vault / "Laima" / "log" / "2026-12-02.md").write_text(
                "- 09:00 [[laima]] wrap-up — clean\n",
                encoding="utf-8",
            )
            ok = _run_vault(vault, "--log-days", "2")
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

            ok3 = _run_vault(vault, "--log-days", "3", "--strict")
            self.assertEqual(ok3.returncode, 0, msg=ok3.stdout + ok3.stderr)

            all_res = _run_vault(vault, "--all-logs")
            self.assertEqual(all_res.returncode, 1)
            self.assertIn("2026-11-24.md:1: log-format", all_res.stdout)

    def test_record_flag_checks_single_file_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            # Break the daily log; --record on a clean record should still exit 0.
            (vault / "Laima" / "log" / "2026-12-03.md").write_text(
                "not a valid log line\n", encoding="utf-8"
            )
            rec = vault / "work" / "2026-12-03-active.md"
            res = _run_vault(None, "--record", str(rec))
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_yaml_block_list_sessions_and_archived_unclosed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-blocklist.md",
                "---\n"
                "id: 2026-12-03-blocklist\n"
                "opened: 2026-12-03 10:00\n"
                "sessions:\n"
                "  - codex:abc123\n"
                "---\n"
                "## Timeline\n"
                "- 10:05 builder launched (codex:abc123)\n"
                "## Questions and answers\n"
                "## Follow-ups\n",
            )
            ok = _run_vault(vault)
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

            _write_record(
                vault / "work" / "archive" / "2026-11" / "2026-11-28-open.md",
                "---\n"
                "id: 2026-11-28-open\n"
                "opened: 2026-11-28 10:00\n"
                "closed:\n"
                "outcome:\n"
                "sessions: []\n"
                "---\n",
            )
            bad = _run_vault(vault, "--include-archive")
            self.assertEqual(bad.returncode, 1)
            self.assertIn("archive-unclosed", bad.stdout)

    def test_unarchived_closed_record_warns_and_fails_strict(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-closed.md",
                "---\n"
                "id: 2026-12-03-closed\n"
                "opened: 2026-12-03 10:00\n"
                "closed: 2026-12-03 12:00\n"
                "outcome: delivered\n"
                "worktree:\n"
                "sessions: []\n"
                "---\n",
            )
            warn = _run_vault(vault)
            self.assertEqual(warn.returncode, 0, msg=warn.stdout + warn.stderr)
            self.assertIn("WARN  work/2026-12-03-closed.md: needs-archive", warn.stdout)

            strict = _run_vault(vault, "--strict")
            self.assertEqual(strict.returncode, 1)

    def test_daily_log_invalid_clock_time_and_quoted_link(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            (vault / "Laima" / "log" / "2026-12-03.md").write_text(
                "- 25:99 [[laima]] wrap-up — impossible clock\n"
                "- 10:00 [['2026-12-03-active']] opened — quoted id\n",
                encoding="utf-8",
            )
            res = _run_vault(vault)
            self.assertEqual(res.returncode, 1)
            self.assertIn("log-time", res.stdout)
            self.assertIn("log-format", res.stdout)

    def test_parked_asterisk_alias_and_frontmatter_comments(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-star.md",
                "---\n"
                "id: 2026-12-03-star\n"
                "opened: 2026-12-03 10:00 # local\n"
                "not_before: null  # none yet\n"
                'waiting_on: "pull request #12"\n'
                'needs_user: "2026-12-03 10:05 — Stale cue"\n'
                "closed: ~\n"
                "outcome:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "## Questions and answers\n"
                "- 10:05 Q: Decide?\n"
                "## Follow-ups\n"
                "* parked: user resumes after holiday\n",
            )
            res = _run_vault(vault)
            self.assertEqual(res.returncode, 1)
            self.assertIn("stale-needs-user", res.stdout)

    def test_negative_and_pending_launch_wording_do_not_false_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-pending.md",
                "---\n"
                "id: 2026-12-03-pending\n"
                "opened: 2026-12-03 10:00\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened; no worker launched yet\n"
                "- 10:05 builder launched (address t1, brief pending)\n"
                "- 10:06 reviewer launched (address t2, session id pending)\n"
                "## Questions and answers\n"
                "## Follow-ups\n",
            )
            ok = _run_vault(vault, "--strict")
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

    def test_option_label_a_colon_not_mistaken_for_inline_answer(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-option.md",
                "---\n"
                "id: 2026-12-03-option\n"
                "opened: 2026-12-03 10:00\n"
                "needs_user:\n"
                "closed:\n"
                "outcome:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "## Questions and answers\n"
                "- 10:20 Q: Should we ship option A: on Friday?\n"
                "## Follow-ups\n",
            )
            warn = _run_vault(vault)
            self.assertEqual(warn.returncode, 0, msg=warn.stdout + warn.stderr)
            self.assertIn("WARN  work/2026-12-03-option.md: unanswered-question", warn.stdout)
            strict = _run_vault(vault, "--strict")
            self.assertEqual(strict.returncode, 1)

    def test_empty_dir_rejected_and_unrelated_archive_ancestor_not_misclassified(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # Existing empty dir without work/ and Laima/ -> exit 2.
            empty_dir = Path(td) / "empty"
            empty_dir.mkdir()
            res_empty = _run_vault(empty_dir)
            self.assertEqual(res_empty.returncode, 2, msg=res_empty.stdout + res_empty.stderr)
            self.assertIn("check-vault:", res_empty.stderr)

            # Vault stored under an unrelated ancestor folder named "archive".
            nested_vault = Path(td) / "archive" / "my-vault"
            _make_clean_vault(nested_vault)
            ok_vault = _run_vault(nested_vault, "--strict")
            self.assertEqual(ok_vault.returncode, 0, msg=ok_vault.stdout + ok_vault.stderr)

            rec = nested_vault / "work" / "2026-12-03-active.md"
            ok_rec = _run_vault(None, "--record", str(rec), "--strict")
            self.assertEqual(ok_rec.returncode, 0, msg=ok_rec.stdout + ok_rec.stderr)

    def test_usage_and_missing_paths_exit_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            r1 = _run_vault(Path(td) / "nonexistent")
            self.assertEqual(r1.returncode, 2)
            self.assertIn("check-vault:", r1.stderr)

            r2 = _run_vault(None, "--record", str(Path(td) / "missing.md"))
            self.assertEqual(r2.returncode, 2)
            self.assertIn("check-vault:", r2.stderr)

            vault = Path(td)
            _make_clean_vault(vault)
            r3 = _run_vault(vault, "--log-days", "-1")
            self.assertEqual(r3.returncode, 2)
            self.assertIn("check-vault:", r3.stderr)

    def test_closed_pending_id_and_empty_sessions_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            # 1. Closed unarchived record with pending launch and empty sessions -> both errors.
            rec_both = vault / "work" / "2026-12-03-pending-closed.md"
            _write_record(
                rec_both,
                "---\n"
                "id: 2026-12-03-pending-closed\n"
                "workflow: build\n"
                "opened: 2026-12-03 10:00\n"
                "closed: 2026-12-03 11:00\n"
                "outcome: delivered\n"
                "worktree:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "- 10:05 builder launched (id pending, address t1)\n"
                "## Questions and answers\n"
                "## Follow-ups\n",
            )
            res = _run_vault(None, "--record", str(rec_both))
            self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
            self.assertIn("pending-id-closed", res.stdout)
            self.assertIn("missing-session-id", res.stdout)

            # 2. Closed unarchived record with populated sessions but leftover id pending -> pending-id-closed only.
            rec_pending_only = vault / "work" / "2026-12-03-pending-only.md"
            _write_record(
                rec_pending_only,
                "---\n"
                "id: 2026-12-03-pending-only\n"
                "workflow: build\n"
                "opened: 2026-12-03 10:00\n"
                "closed: 2026-12-03 11:00\n"
                "outcome: delivered\n"
                "worktree:\n"
                'sessions: ["codex:abc"]\n'
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "- 10:05 builder launched (id pending)\n"
                "## Questions and answers\n"
                "## Follow-ups\n",
            )
            res2 = _run_vault(None, "--record", str(rec_pending_only))
            self.assertEqual(res2.returncode, 1, msg=res2.stdout + res2.stderr)
            self.assertIn("pending-id-closed", res2.stdout)
            self.assertNotIn("missing-session-id", res2.stdout)

            # 2b. The pending id left in sessions itself, inline or as a block list; fine while the task is open.
            text = rec_pending_only.read_text(encoding="utf-8").replace("launched (id pending)", "launched (codex)")
            for sessions in ('sessions: ["codex:id pending"]', "sessions:\n  - codex:id pending"):
                with self.subTest(sessions=sessions):
                    pending = text.replace('sessions: ["codex:abc"]', sessions)
                    _write_record(rec_pending_only, pending)
                    res2b = _run_vault(None, "--record", str(rec_pending_only))
                    self.assertEqual(res2b.returncode, 1, msg=res2b.stdout + res2b.stderr)
                    self.assertIn("pending-id-closed", res2b.stdout)
                    _write_record(
                        rec_pending_only,
                        pending.replace("closed: 2026-12-03 11:00\noutcome: delivered", "closed:\noutcome:"),
                    )
                    self.assertEqual(_run_vault(None, "--record", str(rec_pending_only)).returncode, 0)

            # 3. Closed unarchived record with negative launch, non-launch resolution note, and fenced id pending -> clean.
            rec_clean = vault / "work" / "2026-12-03-no-worker.md"
            _write_record(
                rec_clean,
                "---\n"
                "id: 2026-12-03-no-worker\n"
                "workflow: answer\n"
                "opened: 2026-12-03 10:00\n"
                "closed: 2026-12-03 10:15\n"
                "outcome: answered\n"
                "worktree:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened; no worker launched\n"
                "- 10:10 note: earlier id pending resolved without launch\n"
                "```\n"
                "- 10:05 builder launched (id pending)\n"
                "```\n"
                "## Questions and answers\n"
                "## Follow-ups\n",
            )
            res3 = _run_vault(None, "--record", str(rec_clean))
            self.assertEqual(res3.returncode, 0, msg=res3.stdout + res3.stderr)
            self.assertNotIn("pending-id-closed", res3.stdout)
            self.assertNotIn("missing-session-id", res3.stdout)

            # 4. Legacy archived record with id pending and empty sessions -> exempt under --include-archive --strict.
            rec_both.unlink()
            rec_pending_only.unlink()
            rec_clean.unlink()
            _write_record(
                vault / "work" / "archive" / "2026-11" / "2026-11-20-legacy.md",
                "---\n"
                "id: 2026-11-20-legacy\n"
                "workflow: build\n"
                "opened: 2026-11-20 10:00\n"
                "closed: 2026-11-20 11:00\n"
                "outcome: delivered\n"
                "worktree:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:05 builder launched (id pending)\n",
            )
            res_arch = _run_vault(vault, "--include-archive", "--strict")
            self.assertEqual(res_arch.returncode, 0, msg=res_arch.stdout + res_arch.stderr)

    def test_tasks_dir_flags_stale_closed_task_folders(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vault = root / "vault"
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-closed-unarch.md",
                "---\n"
                "id: 2026-12-03-closed-unarch\n"
                "workflow: build\n"
                "opened: 2026-12-03 10:00\n"
                "closed: 2026-12-03 11:00\n"
                "outcome: delivered\n"
                "worktree:\n"
                'sessions: ["codex:1"]\n'
                "---\n",
            )
            tasks_dir = root / "tasks"
            (tasks_dir / "2026-12-03-active").mkdir(parents=True)  # open -> ok
            (tasks_dir / "2026-12-03-closed-unarch").mkdir(parents=True)  # closed unarchived -> stale
            (tasks_dir / "2026-11-29-done").mkdir(parents=True)  # closed archived -> stale
            (tasks_dir / "unrelated-folder").mkdir(parents=True)  # no record -> ignored
            (tasks_dir / "2026-11-29-done.txt").write_text("file\n", encoding="utf-8")  # file -> ignored

            # Without --tasks-dir, stale folders are not checked.
            no_flag = _run_vault(vault)
            self.assertNotIn("stale-task-dir", no_flag.stdout)

            # With --tasks-dir (even without --include-archive), both closed dirs warn.
            warn_res = _run_vault(vault, "--tasks-dir", str(tasks_dir))
            self.assertEqual(warn_res.returncode, 0, msg=warn_res.stdout + warn_res.stderr)
            self.assertIn("WARN  tasks/2026-11-29-done: stale-task-dir", warn_res.stdout)
            self.assertIn("WARN  tasks/2026-12-03-closed-unarch: stale-task-dir", warn_res.stdout)
            self.assertNotIn("2026-12-03-active", warn_res.stdout)
            self.assertNotIn("unrelated-folder", warn_res.stdout)

            # Under --strict, stale-task-dir fails exit 1.
            strict_res = _run_vault(vault, "--tasks-dir", str(tasks_dir), "--strict")
            self.assertEqual(strict_res.returncode, 1)

            # Usage errors: missing dir and combined with --record.
            missing = _run_vault(vault, "--tasks-dir", str(root / "no-such-dir"))
            self.assertEqual(missing.returncode, 2)
            combo = _run_vault(
                None,
                "--record",
                str(vault / "work" / "2026-12-03-active.md"),
                "--tasks-dir",
                str(tasks_dir),
            )
            self.assertEqual(combo.returncode, 2)

    def test_workflow_outcome_mismatch_warns_on_non_delivery_workflows(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)

            for wf in ("investigate", "research", "review", "answer"):
                with self.subTest(workflow=wf):
                    rec = vault / "work" / f"2026-12-03-{wf}.md"
                    _write_record(
                        rec,
                        "---\n"
                        f"id: 2026-12-03-{wf}\n"
                        f"workflow: {wf}\n"
                        "opened: 2026-12-03 10:00\n"
                        "closed: 2026-12-03 11:00\n"
                        "outcome: delivered\n"
                        "worktree:\n"
                        "sessions: []\n"
                        "---\n",
                    )
                    res = _run_vault(None, "--record", str(rec))
                    self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
                    self.assertIn("workflow-outcome-mismatch", res.stdout)
                    strict = _run_vault(None, "--record", str(rec), "--strict")
                    self.assertEqual(strict.returncode, 1)
                    rec.unlink()

            # Valid combinations must not warn on workflow-outcome-mismatch.
            for wf, outcome in (
                ("build", "delivered"),
                ("planned-build", "delivered"),
                ("investigate", "answered"),
                ("research", "dropped"),
                ("review", "failed"),
            ):
                with self.subTest(workflow=wf, outcome=outcome):
                    rec = vault / "work" / f"2026-12-03-{wf}-{outcome}.md"
                    _write_record(
                        rec,
                        "---\n"
                        f"id: 2026-12-03-{wf}-{outcome}\n"
                        f"workflow: {wf}\n"
                        "opened: 2026-12-03 10:00\n"
                        "closed: 2026-12-03 11:00\n"
                        f"outcome: {outcome}\n"
                        "worktree:\n"
                        "sessions: []\n"
                        "---\n",
                    )
                    res = _run_vault(None, "--record", str(rec))
                    self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
                    self.assertNotIn("workflow-outcome-mismatch", res.stdout)
                    rec.unlink()

            # Historical archived record with investigate + delivered stays exempt under --include-archive --strict.
            _write_record(
                vault / "work" / "archive" / "2026-11" / "2026-11-24-legacy-inv.md",
                "---\n"
                "id: 2026-11-24-legacy-inv\n"
                "workflow: investigate\n"
                "opened: 2026-11-24 10:00\n"
                "closed: 2026-11-24 11:00\n"
                "outcome: delivered\n"
                "worktree:\n"
                "sessions: []\n"
                "---\n",
            )
            res_arch = _run_vault(vault, "--include-archive", "--strict")
            self.assertEqual(res_arch.returncode, 0, msg=res_arch.stdout + res_arch.stderr)

    def test_actions_frontmatter_read_only_warns_on_delivered(self) -> None:
        # actions: is judged through READ_ONLY_ACTIONS and wins over a stale
        # workflow: line; the workflow: forms beside them are the legacy path.
        cases = (
            ("actions: [investigate, plan]", True),
            ("actions: research", True),
            ("actions: explore, verify", True),
            ("actions: [plan, build, review, verify, ship]", False),
            ("actions: [triage]", False),
            ("actions: [build]\nworkflow: investigate", False),
            ("workflow: investigate", True),
            ("workflow: planned-build", False),
            ("workflow: build\nactions:\n  - investigate\n  - plan", True),
            ("workflow: investigate\nactions:\n  - build", False),
        )
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            for i, (steps, warns) in enumerate(cases):
                with self.subTest(steps=steps):
                    rec = vault / "work" / f"2026-12-03-act{i}.md"
                    _write_record(
                        rec,
                        "---\n"
                        f"id: 2026-12-03-act{i}\n"
                        f"{steps}\n"
                        "opened: 2026-12-03 10:00\n"
                        "closed: 2026-12-03 11:00\n"
                        "outcome: delivered\n"
                        "worktree:\n"
                        "sessions: []\n"
                        "---\n",
                    )
                    res = _run_vault(None, "--record", str(rec))
                    self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                    self.assertEqual("workflow-outcome-mismatch" in res.stdout, warns, res.stdout)
                    # An answered outcome never warns, whatever the steps say.
                    _write_record(
                        rec,
                        rec.read_text(encoding="utf-8").replace(
                            "outcome: delivered", "outcome: answered"
                        ),
                    )
                    self.assertNotIn(
                        "workflow-outcome-mismatch", _run_vault(None, "--record", str(rec)).stdout
                    )
                    rec.unlink()

    def test_retired_role_rows_flag_until_migrated(self) -> None:
        header = "| Role or step | Usual | Raised | Fallback |\n|-|-|-|-|\n"
        core_rows = (
            "| Laima | claude, opus, high | | |\n"
            "| fast-worker | | | |\n"
            "| lead | | | |\n"
            "| reviewer | claude, opus, high | | |\n"
        )
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            setup_md = vault / "Laima" / "setup.md"
            retired = (
                "---\nupdated: 2026-12-03\n---\n# Setup\n\n## Roles\n" + header + core_rows
                + "| builder | codex, gpt, high | | |\n| planner | claude, opus, high | | |\n"
                + "| investigator | codex, gpt, high | | |\n| researcher | codex, gpt, high | | |\n"
                + "| investigator (bounded sweep) | codex, gpt, medium | | |\n"
                + "| researcher (bounded gatherer) | codex, gpt, low | | |\n"
            )
            setup_md.write_text(retired, encoding="utf-8")
            res = _run_vault(vault, "--strict")
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertIn('retired role "builder" still has a row in "## Roles" (now "worker")', res.stdout)
            self.assertIn('retired role "planner" still has a row in "## Roles" (now "worker (plan)")', res.stdout)
            self.assertIn('retired role "investigator"', res.stdout)
            self.assertIn('retired role "researcher"', res.stdout)
            migrated = (
                "---\nupdated: 2026-12-03\n---\n# Setup\n\n## Roles\n" + header + core_rows
                + "| worker | codex, gpt, high | | |\n| worker (plan) | claude, opus, high | | |\n"
                + "| worker (investigate, bounded sweep) | codex, gpt, medium | | |\n"
                + "| worker (research, bounded gatherer) | codex, gpt, low | | |\n"
            )
            setup_md.write_text(migrated, encoding="utf-8")
            res = _run_vault(vault, "--strict")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_missing_role_row_checks_setup_roles_table(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            setup_md = vault / "Laima" / "setup.md"

            # 1. Missing setup.md -> clean (no warning).
            res_missing_setup = _run_vault(vault, "--strict")
            self.assertEqual(res_missing_setup.returncode, 0, msg=res_missing_setup.stdout + res_missing_setup.stderr)

            # 2. Empty ## Roles section (no table) -> clean.
            setup_md.write_text(
                "---\nupdated: 2026-12-03\n---\n# Setup\n\n## Roles\n\n## Workspaces\n",
                encoding="utf-8",
            )
            res_empty_roles = _run_vault(vault, "--strict")
            self.assertEqual(res_empty_roles.returncode, 0, msg=res_empty_roles.stdout + res_empty_roles.stderr)

            # 3. Missing core role row ("lead") -> WARN and fails --strict.
            setup_md.write_text(
                "---\n"
                "updated: 2026-12-03\n"
                "core_rev: abc1234\n"
                "---\n"
                "# Setup\n\n"
                "## Roles\n"
                "| Role or step | Usual | Raised | Fallback |\n"
                "|-|-|-|-|\n"
                "| Laima | claude, opus, high | | |\n"
                "| advisor (on request) | codex, gpt, high | | |\n"
                "| Worker (routine) | codex, gpt, high | | |\n"
                "| fast-worker | | | |\n"
                "| reviewer | claude, opus, high | | |\n",
                encoding="utf-8",
            )
            warn = _run_vault(vault)
            self.assertEqual(warn.returncode, 0, msg=warn.stdout + warn.stderr)
            self.assertIn("WARN  Laima/setup.md: missing-role-row", warn.stdout)
            self.assertIn('core role "lead"', warn.stdout)
            self.assertIn("set-up § After a core update", warn.stdout)
            self.assertNotIn("advisor", warn.stdout)
            self.assertNotIn('"worker"', warn.stdout)

            strict = _run_vault(vault, "--strict")
            self.assertEqual(strict.returncode, 1, msg=strict.stdout + strict.stderr)

            # 4. --record skips the setup.md role check (even when vault setup.md omits core roles).
            rec = vault / "work" / "2026-12-03-active.md"
            rec_res = _run_vault(vault, "--record", str(rec), "--strict")
            self.assertEqual(rec_res.returncode, 0, msg=rec_res.stdout + rec_res.stderr)
            self.assertNotIn("missing-role-row", rec_res.stdout)

            # 5. All core roles present (case-insensitive, parenthetical suffixes, bold/backticks) -> passes --strict.
            setup_md.write_text(
                "---\n"
                "updated: 2026-12-03\n"
                "core_rev: abc1234\n"
                "---\n"
                "# Setup\n\n"
                "## Roles\n"
                "Intro prose.\n\n"
                "| Role or step | Usual | Raised | Fallback |\n"
                "|-|-|-|-|\n"
                "| Laima | claude, opus, high | | |\n"
                "| advisor (on request) | codex, gpt, high | | |\n"
                "| **worker** (routine) | codex, gpt, high | | |\n"
                "| fast-worker | | | |\n"
                "| `Lead` | | | |\n"
                "| reviewer (cold) | claude, opus, high | | |\n"
                "\n- **Mode:** bypass.\n",
                encoding="utf-8",
            )
            ok = _run_vault(vault, "--strict")
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)
            self.assertNotIn("missing-role-row", ok.stdout)

            # 6. Prefix lookalike ("leader") does not satisfy "lead", and fenced tables are ignored.
            setup_md.write_text(
                "---\n"
                "updated: 2026-12-03\n"
                "---\n"
                "# Setup\n\n"
                "## Roles\n"
                "```markdown\n"
                "| Role | Usual |\n"
                "|-|-|\n"
                "| lead | claude |\n"
                "```\n\n"
                "| Role or step | Usual |\n"
                "|-|-|\n"
                "| advisor | codex |\n"
                "| worker | codex |\n"
                "| fast-worker | codex |\n"
                "| leader | claude |\n"
                "| reviewer | claude |\n",
                encoding="utf-8",
            )
            lookalike = _run_vault(vault, "--strict")
            self.assertEqual(lookalike.returncode, 1, msg=lookalike.stdout + lookalike.stderr)
            self.assertIn('core role "lead"', lookalike.stdout)

    def test_documented_pending_log_inspection_finds_untracked_and_staged_checkpoints(self) -> None:
        wrap_skill = (SCRIPT.parents[1] / "SKILL.md").read_text(encoding="utf-8")
        step8 = wrap_skill.split("8. **Log**", 1)[1].split("9. **Commit", 1)[0]
        status_match = re.search(r"`(git -C local status [^`]+)`", step8)
        diff_match = re.search(r"`(git -C local diff [^`]+)`", step8)
        self.assertIsNotNone(status_match, "Step 8 must document the git status command for pending logs")
        self.assertIsNotNone(diff_match, "Step 8 must document the git diff command for pending logs")
        status_args = status_match.group(1).split()[3:]  # drop `git -C local`
        diff_args = diff_match.group(1).split()[3:]

        log_event = SCRIPT.parent / "log-event"

        def run_git(vault: Path, *args: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                ["git", "-C", str(vault), *args],
                check=True,
                capture_output=True,
                text=True,
            )

        def log_at(vault: Path, when: str, *args: str) -> None:
            subprocess.run(
                [sys.executable, str(log_event), "--vault", str(vault), *args],
                env=dict(os.environ, LAIMA_CLOCK_NOW=when),
                check=True,
                capture_output=True,
                text=True,
            )

        def inspect_pending(vault: Path) -> tuple[str, list[str]]:
            st_out = run_git(vault, *status_args).stdout
            df_out = run_git(vault, *diff_args).stdout
            lines = [
                ln[1:] for ln in df_out.splitlines() if ln.startswith("+") and not ln.startswith("+++")
            ]
            for row in st_out.splitlines():
                if row.startswith("?? "):
                    rel = row[3:].strip()
                    p = vault / rel
                    if p.is_file():
                        lines.extend(p.read_text(encoding="utf-8").splitlines())
            return st_out, lines

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)

            # 1. Brand-new first daily log (Laima/log/ not yet tracked): interrupted before and after git add -A,
            # retried across midnight (23:59 -> 00:01).
            v1 = root / "first_day"
            (v1 / "work").mkdir(parents=True)
            (v1 / "Laima").mkdir(parents=True)
            (v1 / "Laima" / "index.md").write_text("---\nconsolidated: never\n---\n# Index\n", encoding="utf-8")
            run_git(v1, "init", "-q")
            run_git(v1, "config", "user.name", "Test")
            run_git(v1, "config", "user.email", "test@example.com")
            run_git(v1, "add", "-A")
            run_git(v1, "commit", "-qm", "init")

            log_at(v1, "2026-12-15 23:59", "laima", "wrap-up", "open=0 archived=1")
            st_untracked, lines_untracked = inspect_pending(v1)
            self.assertIn("?? Laima/log/2026-12-15.md", st_untracked)
            self.assertTrue(any("23:59 [[laima]] wrap-up" in ln for ln in lines_untracked), lines_untracked)

            run_git(v1, "add", "-A")
            _, lines_staged_new = inspect_pending(v1)
            self.assertTrue(any("23:59 [[laima]] wrap-up" in ln for ln in lines_staged_new), lines_staged_new)
            strict_new = _run_vault(v1, "--include-archive", "--strict")
            self.assertEqual(strict_new.returncode, 0, msg=strict_new.stdout + strict_new.stderr)

            # Seal once; repeat inspection sees nothing and keeps HEAD, log bytes and event count unchanged.
            run_git(v1, "commit", "-qm", "wrap-up 2026-12-16 00:01")
            head1 = run_git(v1, "rev-parse", "HEAD").stdout.strip()
            log1_path = v1 / "Laima" / "log" / "2026-12-15.md"
            bytes1 = log1_path.read_bytes()
            st_clean, lines_clean = inspect_pending(v1)
            self.assertEqual((st_clean.strip(), lines_clean), ("", []))
            self.assertEqual(run_git(v1, "rev-parse", "HEAD").stdout.strip(), head1)
            self.assertEqual(log1_path.read_bytes(), bytes1)
            self.assertEqual(log1_path.read_text(encoding="utf-8").count("[[laima]] wrap-up"), 1)

            # 2. Existing tracked daily log with a 23:59 append: interrupted before and after git add -A.
            log_at(v1, "2026-12-15 23:59", "laima", "wrap-up", "open=0 archived=2")
            _, lines_unstaged_mod = inspect_pending(v1)
            self.assertTrue(any("archived=2" in ln for ln in lines_unstaged_mod), lines_unstaged_mod)

            run_git(v1, "add", "-A")
            _, lines_staged_mod = inspect_pending(v1)
            self.assertTrue(any("archived=2" in ln for ln in lines_staged_mod), lines_staged_mod)
            strict_mod = _run_vault(v1, "--include-archive", "--strict")
            self.assertEqual(strict_mod.returncode, 0, msg=strict_mod.stdout + strict_mod.stderr)

    def test_workflow_actions_match_check_vault_sets(self) -> None:
        # check-vault judges a closed record's outcome from workflow: through
        # NON_DELIVERY_WORKFLOWS and from actions: through READ_ONLY_ACTIONS,
        # so a workflow must be in the first set exactly when every action its
        # steps lead with is read-only, and its Done when must agree.
        loader = importlib.machinery.SourceFileLoader("check_vault_sets", str(SCRIPT))
        cv = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        kept, sys.dont_write_bytecode = sys.dont_write_bytecode, True
        try:
            loader.exec_module(cv)
        finally:
            sys.dont_write_bytecode = kept
        text = (REPO_ROOT / "core" / "workflows.md").read_text(encoding="utf-8")
        sections = re.split(r"(?m)^##\s+", text)[1:]
        seen: set[str] = set()
        for sec in sections:
            head, body = sec.split("\n", 1)
            m = re.search(r"\(`([a-z-]+)`\)", head)
            self.assertIsNotNone(m, f"workflow heading missing (`<name>`): {head}")
            name = m.group(1)
            seen.add(name)
            done = body.split("**Done when:**", 1)[1]
            with self.subTest(workflow=name):
                self.assertEqual(name in cv.NON_DELIVERY_WORKFLOWS, "`answered`" in done)
        self.assertEqual(
            seen,
            {"answer", "investigate", "research", "build", "planned-build", "review", "incident"},
        )

    def test_preview_multiline_q_waiting_and_answered(self) -> None:
        # A delegation preview is an indented multiline block under its Q line;
        # waiting it stays listed by open-tasks and clean, answered it stops.
        task = "2026-12-03-preview"
        block = (
            "- 10:02 Q: Delegation preview: approve, adjust, solo or cancel?\n"
            "  **Outcome.** Findings only; no fix.\n"
            "  | Who | Route |\n"
            "  |-|-|\n"
            "  | lead | harness-a, model-x, high |\n"
        )

        def record(needs_user: str, qa: str) -> str:
            return (
                "---\n"
                f"id: {task}\nproject: none\nworkflow: investigate\n"
                "opened: 2026-12-03 10:00\n"
                f"needs_user: {needs_user}\nclosed:\noutcome:\nsessions: []\n---\n"
                "## Timeline\n- 10:00 opened\n"
                f"## Questions and answers\n{qa}## Follow-ups\n"
            )

        def needs_user_listing(work: Path) -> str:
            proc = subprocess.run(
                [str(SCRIPT.parent / "open-tasks"), "--needs-user", str(work)],
                text=True, capture_output=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return proc.stdout

        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            folder = vault / "work" / task
            folder.mkdir()
            path = folder / f"{task}.md"
            path.write_text(record('"2026-12-03 10:02 — Approve delegation preview"', block), encoding="utf-8")
            res = _run_vault(None, "--record", str(path), "--strict")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertNotIn("WARN", res.stdout)
            self.assertIn(task, needs_user_listing(vault / "work"))
            path.write_text(record("", block + '  A (10:09): "Ok, do the structure you proposed."\n'), encoding="utf-8")
            res = _run_vault(None, "--record", str(path), "--strict")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertNotIn("WARN", res.stdout)
            self.assertNotIn(task, needs_user_listing(vault / "work"))
            # Negative: cue cleared with no answer is flagged on the same block.
            path.write_text(record("", block), encoding="utf-8")
            res = _run_vault(None, "--record", str(path))
            self.assertIn("unanswered-question", res.stdout + res.stderr)
            # Revised: the latest Q block is the waiting one.
            revised = block.replace("10:02 Q:", "10:10 Q:")
            qa = block + '  A (10:08): "Adjust the route."\n' + revised
            path.write_text(record('"2026-12-03 10:10 — Approve delegation preview"', qa), encoding="utf-8")
            res = _run_vault(None, "--record", str(path), "--strict")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertNotIn("WARN", res.stdout)
            self.assertIn(task, needs_user_listing(vault / "work"))

    def test_edited_skill_links_resolve(self) -> None:
        skills_root = REPO_ROOT / ".agents" / "skills"
        link_re = re.compile(r"\[[^\]]+\]\(([^)#:\s]+\.md)(?:#([^)\s]+))?\)")

        def heading_slugs(path: Path) -> set[str]:
            slugs = set()
            for m in re.finditer(r"(?m)^#{1,6}\s+(.+)$", path.read_text(encoding="utf-8")):
                s = re.sub(r"[`*_]", "", m.group(1).strip().lower())
                s = re.sub(r"[^a-z0-9\s-]", "", s)
                slugs.add(re.sub(r"\s+", "-", s).strip("-"))
            return slugs

        for skill_name, rel_file in (
            ("wrap-up", "SKILL.md"),
            ("wrap-up", "reference.md"),
            ("consolidate", "SKILL.md"),
            ("hygiene", "SKILL.md"),
        ):
            src = skills_root / skill_name / rel_file
            text = src.read_text(encoding="utf-8")
            bases = [src.parent]
            claude_dir = REPO_ROOT / ".claude" / "skills" / skill_name
            if claude_dir.exists():
                bases.append(claude_dir)
            for target_rel, anchor in link_re.findall(text):
                for base in bases:
                    resolved = (base / target_rel).resolve()
                    self.assertTrue(resolved.is_file(), f"broken link {target_rel} from {base / rel_file}")
                    if anchor:
                        self.assertIn(anchor, heading_slugs(resolved), f"missing #{anchor} in {resolved}")

        for src in (
            [skills_root / "launch" / "SKILL.md"]
            + sorted((REPO_ROOT / "adapters" / "harnesses").glob("*.md"))
        ):
            for target_rel, anchor in link_re.findall(src.read_text(encoding="utf-8")):
                resolved = (src.parent / target_rel).resolve()
                self.assertTrue(resolved.is_file(), f"broken link {target_rel} from {src}")
                if anchor:
                    self.assertIn(anchor, heading_slugs(resolved), f"missing #{anchor} in {resolved}")

        agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for target_rel, anchor in re.findall(r"`(\.agents/skills/[^`#:\s]+\.md)(?:#([^`\s]+))?`", agents_text):
            resolved = (REPO_ROOT / target_rel).resolve()
            self.assertTrue(resolved.is_file(), f"broken link {target_rel} from AGENTS.md")
            if anchor:
                self.assertIn(anchor, heading_slugs(resolved), f"missing #{anchor} in {resolved}")


if __name__ == "__main__":
    unittest.main()
