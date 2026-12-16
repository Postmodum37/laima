"""Subprocess tests for .agents/skills/wrap-up/scripts/check-vault."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts" / "check-vault"
FIXED_NOW = "2026-12-03 18:00"


def _vault_env(clock_now: str = FIXED_NOW) -> Dict[str, str]:
    env = os.environ.copy()
    env["LAIMA_CLOCK_NOW"] = clock_now
    return env


def _run_vault(
    vault: Optional[Path],
    *args: str,
    direct: bool = False,
    clock_now: str = FIXED_NOW,
) -> subprocess.CompletedProcess:
    cmd: List[str] = [str(SCRIPT)] if direct else [sys.executable, str(SCRIPT)]
    if vault is not None:
        cmd.extend(["--vault", str(vault)])
    cmd.extend(args)
    return subprocess.run(cmd, env=_vault_env(clock_now), text=True, capture_output=True)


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


def _run_brief(*paths: Path) -> subprocess.CompletedProcess:
    cmd: List[str] = [sys.executable, str(SCRIPT)]
    for path in paths:
        cmd.extend(["--brief", str(path)])
    return subprocess.run(cmd, env=_vault_env(), text=True, capture_output=True)


_HANDOFF = (
    "Write the report first and use message-worker-r1.md as the reference.\n"
    "[report demo worker] done | blocked | question\n"
    "End your turn after sending.\n"
)
_VALID_BRIEF = "# Brief: demo\n\nDo the one slice yourself.\n\n" + _HANDOFF
_VALID_LEAD_BRIEF = (
    "# Brief: demo lead\n\n"
    "Lead the task. Up to 3 concurrent child workers, up to 6 total "
    "before checking in. Approved pool: the named harness, model and "
    "effort rows. Release every child with worker-release when done.\n\n"
    + _HANDOFF
)


def _write_brief(path: Path, body: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return path


class CheckVaultTests(unittest.TestCase):
    def test_reconcile_collision_and_missing_opening(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            active = root / "work/2026-12-03-active.md"
            archived = root / "work/archive/2026-12" / active.name
            _write_record(archived, active.read_text())
            log = root / "Laima/log/2026-12-03.md"
            log.write_text("- 10:00 [[laima]] wrap-up — checked\n")
            snapshots = [p.read_bytes() for p in (active, archived, log)]
            result = _run_vault(root, "--reconcile")
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("duplicate-id", result.stdout)
            self.assertIn("missing-opened", result.stdout)
            self.assertEqual(snapshots, [p.read_bytes() for p in (active, archived, log)])
            self.assertEqual(_run_vault(root, "--record", str(active)).returncode, 0)

    def test_reconcile_cross_month_and_incomplete_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            task = "2026-11-30-ship"
            record = root / f"work/archive/2026-12/{task}.md"
            _write_record(record, f"---\nid: {task}\nopened: 2026-11-30\nclosed: 2026-12-01\noutcome: dropped\n---\n")
            log = root / "Laima/log/2026-12-01.md"
            _write_record(log, f"- 01:00 [[{task}]] dropped — cancelled\n")
            partial = _run_vault(root, "--reconcile")
            self.assertEqual(partial.returncode, 0, partial.stderr)
            self.assertIn("log-coverage", partial.stdout)
            self.assertNotIn("missing-opened", partial.stdout)
            earlier = root / "Laima/log/archive/2026-11/2026-11-30.md"
            _write_record(earlier, f"- 23:59 [[{task}]] opened — late\n")
            ok = _run_vault(root, "--log-days", "0", "--reconcile", "--strict")
            self.assertEqual(ok.returncode, 0, ok.stderr + ok.stdout)
            log.write_text("# 2026-12-01\n- 00:01 [[laima]] usage — fresh\n")
            self.assertIn("missing-terminal", _run_vault(root, "--reconcile").stdout)
            with log.open("a") as out:
                out.write("broken line\n")
            partial = _run_vault(root, "--log-days", "0", "--reconcile")
            self.assertIn("log-coverage", partial.stdout)
            self.assertNotIn("missing-terminal", partial.stdout)
            log.write_text(f"- 01:00 [[{task}]] finished — dropped\n")
            self.assertIn("outcome-conflict", _run_vault(root, "--reconcile").stdout)

    def test_reconcile_lifecycles_and_orphans(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            log = root / "Laima/log/2026-12-03.md"
            with log.open("a") as out:
                out.write("- 11:00 [[laima]] set-up — done\n"
                          "- 11:00 [[2026-12-03-orphan]] asked — why?\n"
                          "- 11:00 [[2026-12-03-active]] opened — again\n"
                          "- 11:01 [[2026-12-03-active]] finished — answered\n"
                          "- 11:01 [[2026-11-29-done]] finished — failed: broken\n"
                          "- 11:02 [[2026-11-29-done]] dropped — cancelled\n")
            result = _run_vault(root, "--reconcile")
            self.assertEqual(result.returncode, 1, result.stderr)
            for rule in ("duplicate-opened", "duplicate-terminal", "open-terminal", "outcome-conflict",
                         "orphan-task", "event-date"):
                self.assertIn(rule, result.stdout)
            self.assertEqual(result.stdout.count("orphan-task"), 1)

    def test_scoped_reconciliation_checks_whole_touched_histories_and_all_ids(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            old = root / "work/archive/2026-11/2026-11-29-done.md"
            earlier = root / "Laima/log/archive/2026-11/2026-11-29.md"
            _write_record(earlier, f"- 11:00 [[{old.stem}]] finished — delivered\n")
            args = ("--reconcile", "--since", "2026-12-03")
            self.assertIn("missing-opened", _run_vault(root, "--reconcile").stdout)
            scoped = _run_vault(root, *args)
            self.assertEqual(scoped.returncode, 0, scoped.stderr + scoped.stdout)
            self.assertNotIn("missing-opened", scoped.stdout)
            # A new terminal on a historical task must pair with the older event.
            with (root / "Laima/log/2026-12-03.md").open("a") as out:
                out.write(f"- 11:00 [[{old.stem}]] finished — failed: broken\n"
                          "- 11:01 [[2026-11-01-gone]] asked — why?\n")
            result = _run_vault(root, *args)
            for rule in ("duplicate-terminal", "missing-opened", "outcome-conflict", "orphan-task"):
                self.assertIn(rule, result.stdout)
            _write_record(old.parent.parent / "2026-10" / old.name, old.read_text())
            self.assertIn("duplicate-id", _run_vault(root, "--reconcile", "--since", "2026-12-04").stdout)
            self.assertEqual(_run_vault(root, "--reconcile", "--since", "2026-02-30").returncode, 2)
            self.assertEqual(_run_vault(root, "--since", "2026-12-03").returncode, 2)

    def test_scoped_missing_both_events_includes_active_and_recent_archive(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            _write_record(root / "Laima/log/2026-12-02.md", "- 11:00 [[laima]] set-up — checked\n")
            task = "2026-12-02-shipped"
            _write_record(root / f"work/archive/2026-12/{task}.md",
                          f"---\nid: {task}\nopened: 2026-12-02\nclosed: 2026-12-03\noutcome: delivered\n---\n")
            result = _run_vault(root, "--reconcile", "--since", "2026-12-03")
            self.assertEqual(result.stdout.count("missing-opened"), 2, result.stdout)
            self.assertIn("missing-terminal", result.stdout)

    def test_reconcile_clock_order_and_explicit_outcomes_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            task = "2026-11-29-done"
            log = root / "Laima/log/2026-11-29.md"
            for detail in ("Answered a question", "answered: user notified", "answered"):
                log.write_text(f"- 11:00 [[{task}]] opened — late\n- 09:00 [[{task}]] finished — {detail}\n")
                result = _run_vault(root, "--log-days", "0", "--reconcile")
                self.assertIn("event-order", result.stdout)
                prose = detail.startswith("Answered a")
                self.assertEqual("unknown-outcome" in result.stdout, prose)
                self.assertEqual("outcome-conflict" in result.stdout, not prose)

    def test_reconcile_legacy_label_before_session_or_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            task = "2026-12-03-ship"
            _write_record(root / f"work/archive/2026-12/{task}.md",
                          f"---\nid: {task}\nopened: 2026-12-03\nclosed: 2026-12-03\noutcome: delivered\n---\n")
            for detail, expected in (
                ("delivered (builder codex:7) → failed: earlier attempt; released t1", ""),
                ("answered (reviewer claude:ab)", "outcome-conflict"),
                ("Answered (custom-role agy:AB) → report", "outcome-conflict"),
                ("failed (docs-editor omp:123)", "outcome-conflict"),
                ("answered (lead freehand:20261210-120000-abc123)", "outcome-conflict"),
                ("failed (builder codex:7); released t1", "outcome-conflict"),
                ("answered (builder codex:7) → delivered: prior result", "outcome-conflict"),
                ("failed → log", "outcome-conflict"),
                ("failed: broken (builder codex:7) → build", "outcome-conflict"),
                ("answered the question (builder codex:7) → delivered: old", "unknown-outcome"),
                ("answered (by email) → record", "unknown-outcome"),
                ("failed (see run:9000) → log", "unknown-outcome"),
                ("answered (see PR:12) → record", "unknown-outcome"),
                ("answered (see pr:12) → record", "unknown-outcome"),
                ("answered (re pr:12)", "unknown-outcome"),
                ("answered (Reviewer Claude:AB)", "unknown-outcome"),
                ("failed (run 9000:deploy)", "unknown-outcome"),
                ("answered (per user:ok)", "unknown-outcome"),
                ("failed (builder codex)", "unknown-outcome"),
                ("failed (builder codex:7) then recovered", "unknown-outcome"),
            ):
                with self.subTest(detail=detail):
                    _write_record(root / "Laima/log/2026-12-03.md",
                                  f"- 09:00 [[{task}]] opened — build\n- 10:00 [[{task}]] finished — {detail}\n")
                    result = _run_vault(root, "--reconcile")
                    code = 1 if expected == "outcome-conflict" else 0
                    self.assertEqual(result.returncode, code, result.stdout + result.stderr)
                    for rule in ("outcome-conflict", "unknown-outcome"):
                        self.assertEqual(rule in result.stdout, rule == expected, result.stdout)

    def test_reconcile_missing_identity_and_malformed_paths_do_not_end_scan(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            work = root / "work"
            (work / "2026-01-01-folder.md").mkdir()
            (work / "archive/2026-11/2026-11-01-invalid.md").write_bytes(b"\xff")
            active = work / "2026-12-03-active.md"
            _write_record(work / "archive" / active.name, active.read_text())
            _write_record(work / "2026-12-03-empty.md", "---\nid: 2026-12-03-empty\nopened:\n---\n")
            result = _run_vault(root, "--reconcile")
            self.assertEqual(result.returncode, 1)
            for rule in ("folder.md", "invalid.md", "archive-path", "duplicate-id", "record-identity"):
                self.assertIn(rule, result.stdout)

    def test_reconcile_empty_or_corrupt_day_cannot_prove_absence(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _make_clean_vault(root)
            for text in ("# 2026-12-03\n\n", "- 29:01 [[laima]] usage — bad clock\n",
                         "- 12:00 [[laima]] typo — unknown event\n"):
                (root / "Laima/log/2026-12-03.md").write_text(text)
                result = _run_vault(root, "--log-days", "0", "--reconcile")
                self.assertIn("log-coverage", result.stdout)
                self.assertNotIn("missing-opened", result.stdout)

    def test_documented_archive_move_never_replaces_a_record(self) -> None:
        skill = (SCRIPT.parents[1] / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("4. **Archive", skill)
        self.assertIn("5. **Consolidate", skill)
        archive = skill.split("4. **Archive", 1)[1].split("5. **Consolidate", 1)[0]
        command = archive.split("sh -c '", 1)[1].split("'", 1)[0]
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = root / "an active record.md"
            dst = root / "an archived record.md"
            src.write_bytes(b"later")
            dst.write_bytes(b"earlier")
            args = ["sh", "-c", command, "archive", src, dst]

            # 1. Existing different destination is refused; both copies remain intact.
            self.assertNotEqual(subprocess.run(args, capture_output=True).returncode, 0)
            self.assertEqual((src.read_bytes(), dst.read_bytes()), (b"later", b"earlier"))

            # 2. Directory destination, symlinks, and identical paths are refused without data loss.
            sub = root / "subdir"
            sub.mkdir()
            self.assertNotEqual(
                subprocess.run(["sh", "-c", command, "archive", src, sub], capture_output=True).returncode, 0
            )
            self.assertNotEqual(
                subprocess.run(["sh", "-c", command, "archive", src, src], capture_output=True).returncode, 0
            )
            self.assertNotEqual(
                subprocess.run(
                    ["sh", "-c", command, "archive", "./an active record.md", "an active record.md"],
                    cwd=root,
                    capture_output=True,
                ).returncode,
                0,
            )
            sym_src = root / "sym-src.md"
            sym_dst = root / "sym-dst.md"
            os.symlink(dst, sym_src)
            os.symlink(src, sym_dst)
            self.assertNotEqual(
                subprocess.run(["sh", "-c", command, "archive", sym_src, dst], capture_output=True).returncode, 0
            )
            self.assertNotEqual(
                subprocess.run(["sh", "-c", command, "archive", src, sym_dst], capture_output=True).returncode, 0
            )
            self.assertEqual((src.read_bytes(), dst.read_bytes()), (b"later", b"earlier"))

            # 3. Normal archive when destination is absent succeeds.
            dst.unlink()
            subprocess.run(args, check=True)
            self.assertFalse(src.exists())
            self.assertEqual(dst.read_bytes(), b"later")

            # 4. Interrupted link-before-unlink (same inode in a real vault) recovers cleanly and
            # restores strict reconciliation from duplicate-id + needs-archive to OK.
            vault = root / "vault"
            (vault / "work" / "archive" / "2026-12").mkdir(parents=True)
            (vault / "Laima" / "log").mkdir(parents=True)
            (vault / "Laima" / "index.md").write_text("---\nconsolidated: never\n---\n# Index\n", encoding="utf-8")
            done = vault / "work" / "2026-12-03-done.md"
            done_arch = vault / "work" / "archive" / "2026-12" / "2026-12-03-done.md"
            done.write_text(
                "---\nid: 2026-12-03-done\nproject: demo\nworkflow: answer\n"
                "opened: 2026-12-03 09:00\nclosed: 2026-12-03 11:00\noutcome: answered\n---\n"
                "## Timeline\n- 09:00 opened\n- 11:00 finished\n",
                encoding="utf-8",
            )
            (vault / "Laima" / "log" / "2026-12-03.md").write_text(
                "- 09:00 [[2026-12-03-done]] opened — demo\n"
                "- 11:00 [[2026-12-03-done]] finished — answered: done\n",
                encoding="utf-8",
            )
            inode = done.stat().st_ino
            os.link(done, done_arch)
            before = _run_vault(vault, "--reconcile", "--strict", clock_now="2026-12-03 18:00")
            self.assertEqual(before.returncode, 1, msg=before.stdout + before.stderr)
            self.assertIn("duplicate-id", before.stdout)
            self.assertIn("needs-archive", before.stdout)

            res = subprocess.run(
                ["sh", "-c", command, "archive", done, done_arch], capture_output=True, text=True
            )
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            self.assertFalse(done.exists())
            self.assertTrue(done_arch.is_file())
            self.assertEqual(done_arch.stat().st_ino, inode)

            after = _run_vault(vault, "--reconcile", "--strict", clock_now="2026-12-03 18:00")
            self.assertEqual(after.returncode, 0, msg=after.stdout + after.stderr)
            self.assertIn("OK (0 errors, 0 warnings)", after.stdout)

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

    def test_stale_needs_user_on_future_not_before_and_empty_qa(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            _write_record(
                vault / "work" / "2026-12-03-future.md",
                "---\n"
                "id: 2026-12-03-future\n"
                "opened: 2026-12-03 10:00\n"
                "not_before: 2026-12-10\n"
                'needs_user: "2026-12-03 10:05 — Revisit later"\n'
                "closed:\n"
                "outcome:\n"
                "sessions: []\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                "## Questions and answers\n"
                "- 10:05 Q: Revisit later?\n"
                "## Follow-ups\n",
            )
            res = _run_vault(vault)
            self.assertEqual(res.returncode, 1)
            self.assertIn("stale-needs-user", res.stdout)

            # Once clock passes not_before, it is arrived and valid.
            arrived = _run_vault(vault, clock_now="2026-12-11 09:00")
            self.assertEqual(arrived.returncode, 0, msg=arrived.stdout + arrived.stderr)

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

            # Future not_before still exempts deferred questions.
            rec.write_text(
                rec.read_text(encoding="utf-8").replace(
                    "needs_user:\n",
                    "not_before: 2026-12-10\nneeds_user:\n",
                ),
                encoding="utf-8",
            )
            deferred = _run_vault(vault, "--strict")
            self.assertEqual(deferred.returncode, 0, msg=deferred.stdout + deferred.stderr)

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

    def test_daily_log_format_order_event_and_disposition(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            (vault / "Laima" / "log" / "2026-12-03.md").write_text(
                "- '22:06' [['2026-12-03-active']] opened — shell quoted\n"
                "- 10:10 [[2026-12-03-active]] closed — invalid event\n"
                "- 10:05 [[2026-12-03-active]] opened — out of order\n"
                "- 10:20 [[2026-12-03-active]] handed-off — misplaced (builder claude:123); released t1 → abc1234\n"
                "- 10:25 [[2026-12-03-active]] handed-off — report checked (builder claude:123) → abc1234\n",
                encoding="utf-8",
            )
            res = _run_vault(vault)
            self.assertEqual(res.returncode, 1)
            for rule in (
                "log-format",
                "log-event",
                "log-order",
                "bad-disposition",
                "missing-disposition",
            ):
                self.assertIn(rule, res.stdout, msg=f"missing rule {rule} in:\n{res.stdout}")

    def test_log_days_and_pre_dec_disposition_cutoff(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            # Older pre-Dec log lacking disposition + another older log with bad format.
            (vault / "Laima" / "log" / "2026-11-24.md").write_text(
                "- '22:06' [['2026-11-24-old']] opened — shell quoted\n",
                encoding="utf-8",
            )
            (vault / "Laima" / "log" / "2026-11-28.md").write_text(
                "- 10:00 [[2026-11-28-old]] handed-off — done (builder claude:123) → abc\n",
                encoding="utf-8",
            )
            (vault / "Laima" / "log" / "2026-12-02.md").write_text(
                "- 09:00 [[laima]] wrap-up — clean\n",
                encoding="utf-8",
            )
            # Default --log-days 2 scans only 2026-12-02 and 2026-12-03 -> clean!
            ok = _run_vault(vault, "--log-days", "2")
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

            # --log-days 3 includes 2026-11-28 (pre-2026-12-01), so disposition rule stays off.
            ok3 = _run_vault(vault, "--log-days", "3", "--strict")
            self.assertEqual(ok3.returncode, 0, msg=ok3.stdout + ok3.stderr)

            # --all-logs scans everything including pre-Dec dispositions (WARN) and 11-24 format error.
            all_res = _run_vault(vault, "--all-logs")
            self.assertEqual(all_res.returncode, 1)
            self.assertIn("2026-11-24.md:1: log-format", all_res.stdout)
            self.assertIn("WARN  Laima/log/2026-11-28.md:1: missing-disposition", all_res.stdout)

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

    def test_disposition_placement_error_and_adopted_session_warn(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            # Adopted/user-owned session handoff without disposition warns (not hard error).
            (vault / "Laima" / "log" / "2026-12-03.md").write_text(
                "- 10:20 [[2026-12-03-active]] handed-off — checked adopted user session (builder claude:123) → abc1234\n",
                encoding="utf-8",
            )
            warn_res = _run_vault(vault)
            self.assertEqual(warn_res.returncode, 0, msg=warn_res.stdout + warn_res.stderr)
            self.assertIn("WARN  Laima/log/2026-12-03.md:1: missing-disposition", warn_res.stdout)
            strict_res = _run_vault(vault, "--strict")
            self.assertEqual(strict_res.returncode, 1)

            # Misplaced disposition before `→ result` hard-fails as bad-disposition.
            (vault / "Laima" / "log" / "2026-12-03.md").write_text(
                "- 10:20 [[2026-12-03-active]] handed-off — verified (builder claude:123); released t1 → result\n",
                encoding="utf-8",
            )
            bad_res = _run_vault(vault)
            self.assertEqual(bad_res.returncode, 1)
            self.assertIn("ERROR Laima/log/2026-12-03.md:1: bad-disposition", bad_res.stdout)

    def test_unowned_marker_accepted_only_in_canonical_handed_off_form(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            vault = Path(td)
            _make_clean_vault(vault)
            log_file = vault / "Laima" / "log" / "2026-12-03.md"
            log_file.write_text(
                "- 10:20 [[2026-12-03-active]] handed-off — checked adopted session (builder claude:123) → abc1234; unowned\n",
                encoding="utf-8",
            )
            ok = _run_vault(vault, "--strict")
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)

            bad_lines = [
                "- 10:20 [[2026-12-03-active]] answered — ok (builder claude:123); unowned\n",
                "- 10:20 [[2026-12-03-active]] opened — started (builder claude:123); unowned\n",
                "- 10:20 [[2026-12-03-active]] handed-off — checked without session; unowned\n",
                "- 10:20 [[2026-12-03-active]] handed-off — mixed (builder claude:123); released t1; unowned\n",
                "- 10:20 [[2026-12-03-active]] handed-off — mixed (builder claude:123); unowned; held t1 until merge\n",
                "- 10:20 [[2026-12-03-active]] handed-off — misplaced (builder claude:123); unowned → abc1234\n",
                "- 10:20 [[2026-12-03-active]] handed-off — duplicated (builder claude:123); unowned; unowned\n",
            ]
            for line in bad_lines:
                with self.subTest(line=line.strip()):
                    log_file.write_text(line, encoding="utf-8")
                    res = _run_vault(vault)
                    self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
                    self.assertIn("ERROR Laima/log/2026-12-03.md:1: bad-disposition", res.stdout)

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

    def test_missing_role_row_checks_setup_roles_table(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            vault = root / "vault"
            _make_clean_vault(vault)
            roles_dir = root / "roles"
            roles_dir.mkdir()
            for fname in ("AGENTS.md", "advisor.md", "builder.md", "lead.md", "reviewer.md"):
                (roles_dir / fname).write_text(f"# {fname}\n", encoding="utf-8")

            setup_md = vault / "Laima" / "setup.md"

            # 1. Missing setup.md -> clean (no warning).
            res_missing_setup = _run_vault(vault, "--roles-dir", str(roles_dir), "--strict")
            self.assertEqual(res_missing_setup.returncode, 0, msg=res_missing_setup.stdout + res_missing_setup.stderr)

            # 2. Empty ## Roles section (no table) -> clean.
            setup_md.write_text(
                "---\nupdated: 2026-12-03\n---\n# Setup\n\n## Roles\n\n## Workspaces\n",
                encoding="utf-8",
            )
            res_empty_roles = _run_vault(vault, "--roles-dir", str(roles_dir), "--strict")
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
                "| Builder (routine) | codex, gpt, high | | |\n"
                "| reviewer | claude, opus, high | | |\n",
                encoding="utf-8",
            )
            warn = _run_vault(vault, "--roles-dir", str(roles_dir))
            self.assertEqual(warn.returncode, 0, msg=warn.stdout + warn.stderr)
            self.assertIn("WARN  Laima/setup.md: missing-role-row", warn.stdout)
            self.assertIn('core role "lead"', warn.stdout)
            self.assertIn("set-up § After a core update", warn.stdout)
            self.assertNotIn("AGENTS", warn.stdout)
            self.assertNotIn("advisor", warn.stdout)
            self.assertNotIn("builder", warn.stdout)

            strict = _run_vault(vault, "--roles-dir", str(roles_dir), "--strict")
            self.assertEqual(strict.returncode, 1, msg=strict.stdout + strict.stderr)

            # 4. --record skips the setup.md role check (even when vault setup.md omits core roles).
            rec = vault / "work" / "2026-12-03-active.md"
            rec_res = _run_vault(vault, "--record", str(rec), "--strict")
            self.assertEqual(rec_res.returncode, 0, msg=rec_res.stdout + rec_res.stderr)
            self.assertNotIn("missing-role-row", rec_res.stdout)

            # 5. Empty roles dir skips cleanly; explicit missing --roles-dir or --roles-dir with --record exits 2.
            empty_roles = root / "empty-roles"
            empty_roles.mkdir()
            empty_res = _run_vault(vault, "--roles-dir", str(empty_roles), "--strict")
            self.assertEqual(empty_res.returncode, 0, msg=empty_res.stdout + empty_res.stderr)

            bad_roles = _run_vault(vault, "--roles-dir", str(root / "no-such-roles"))
            self.assertEqual(bad_roles.returncode, 2)
            self.assertIn("check-vault:", bad_roles.stderr)

            combo_roles = _run_vault(None, "--record", str(rec), "--roles-dir", str(roles_dir))
            self.assertEqual(combo_roles.returncode, 2)
            self.assertIn("check-vault:", combo_roles.stderr)

            # 5b. Default <repo>/roles absent (standalone script copy) skips cleanly.
            standalone = root / "standalone" / "a" / "b" / "c" / "d" / "check-vault"
            standalone.parent.mkdir(parents=True)
            standalone.write_bytes(SCRIPT.read_bytes())
            no_default_roles = subprocess.run(
                [sys.executable, str(standalone), "--vault", str(vault), "--strict"],
                env=_vault_env(),
                text=True,
                capture_output=True,
            )
            self.assertEqual(
                no_default_roles.returncode,
                0,
                msg=no_default_roles.stdout + no_default_roles.stderr,
            )
            self.assertNotIn("missing-role-row", no_default_roles.stdout)

            # 6. All core roles present (case-insensitive, parenthetical suffixes, bold/backticks) -> passes --strict.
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
                "| **builder** (routine) | codex, gpt, high | | |\n"
                "| `Lead` | | | |\n"
                "| reviewer (cold) | claude, opus, high | | |\n"
                "\n- **Mode:** bypass.\n",
                encoding="utf-8",
            )
            ok = _run_vault(vault, "--roles-dir", str(roles_dir), "--strict")
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)
            self.assertNotIn("missing-role-row", ok.stdout)

            # 7. Prefix lookalike ("leader") does not satisfy "lead", and fenced tables are ignored.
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
                "| builder | codex |\n"
                "| leader | claude |\n"
                "| reviewer | claude |\n",
                encoding="utf-8",
            )
            lookalike = _run_vault(vault, "--roles-dir", str(roles_dir), "--strict")
            self.assertEqual(lookalike.returncode, 1, msg=lookalike.stdout + lookalike.stderr)
            self.assertIn('core role "lead"', lookalike.stdout)

    def test_reconcile_controls_for_quiet_gaps_and_clean_vaults(self) -> None:
        log_event = SCRIPT.parent / "log-event"

        def init_vault(path: Path, consolidated: str = "2026-12-01 18:00") -> None:
            (path / "work" / "archive" / "2026-12").mkdir(parents=True)
            (path / "Laima" / "log").mkdir(parents=True)
            (path / "Laima" / "index.md").write_text(
                f"---\nconsolidated: {consolidated}\n---\n# Index\n", encoding="utf-8"
            )

        def log_at(vault: Path, when: str, *args: str) -> None:
            subprocess.run(
                [sys.executable, str(log_event), "--vault", str(vault), *args],
                env=_vault_env(when),
                check=True,
                capture_output=True,
                text=True,
            )

        def rec(task_id: str, opened: str, closed: str = "", outcome: str = "", extra: str = "", body: str = "") -> str:
            return (
                f"---\nid: {task_id}\nproject: demo\nworkflow: answer\n"
                f"opened: {opened}\n{extra}closed: {closed}\noutcome: {outcome}\n---\n"
                f"## Timeline\n- {opened[11:]} opened\n{body}"
            )

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)

            # 1. Quiet absent-log gap passes; an unlogged record on an absent-log day returns WARN
            # log-coverage (exit 0 default, exit 1 --strict), becoming ERROR missing-opened once logged.
            gap = root / "gap"
            init_vault(gap)
            log_at(gap, "2026-12-01 18:00", "laima", "wrap-up", "prior checkpoint")
            (gap / "work" / "2026-12-05-active.md").write_text(rec("2026-12-05-active", "2026-12-05 08:00"), encoding="utf-8")
            log_at(gap, "2026-12-05 08:00", "2026-12-05-active", "opened", "started")
            ok = _run_vault(gap, "--reconcile", "--since", "2026-12-01", clock_now="2026-12-05 13:00")
            self.assertEqual(ok.returncode, 0, msg=ok.stdout + ok.stderr)
            self.assertIn("OK (0 errors, 0 warnings)", ok.stdout)

            (gap / "work" / "2026-12-02-missed.md").write_text(rec("2026-12-02-missed", "2026-12-02 09:00"), encoding="utf-8")
            warn_default = _run_vault(gap, "--reconcile", "--since", "2026-12-01", clock_now="2026-12-05 13:00")
            self.assertEqual(warn_default.returncode, 0)
            self.assertIn("log-coverage", warn_default.stdout)
            warn_strict = _run_vault(gap, "--reconcile", "--since", "2026-12-01", "--strict", clock_now="2026-12-05 13:00")
            self.assertEqual(warn_strict.returncode, 1)
            self.assertIn("log-coverage", warn_strict.stdout)

            log_at(gap, "2026-12-02 18:00", "laima", "set-up", "updated setup")
            missing = _run_vault(gap, "--reconcile", "--since", "2026-12-01", clock_now="2026-12-05 13:00")
            self.assertEqual(missing.returncode, 1)
            self.assertIn("missing-opened", missing.stdout)

            # 2. Scoped --since misses an older archived missing-terminal on a clean vault; full
            # --reconcile catches missing-terminal alongside stale-task-dir and missing-role-row.
            stale = root / "stale"
            tasks_dir, roles_dir = root / "tasks", root / "roles"
            init_vault(stale)
            (tasks_dir / "2026-12-03-closed").mkdir(parents=True)
            roles_dir.mkdir(parents=True)
            (roles_dir / "builder.md").write_text("# Builder\n", encoding="utf-8")
            (roles_dir / "investigator.md").write_text("# Investigator\n", encoding="utf-8")
            (stale / "Laima" / "setup.md").write_text(
                "---\nupdated: 2026-12-01\n---\n# Setup\n\n## Roles\n"
                "| Role or step | Usual |\n|-|-|\n| builder | codex |\n",
                encoding="utf-8",
            )
            log_at(stale, "2026-12-03 09:00", "2026-12-03-closed", "opened", "started")
            (stale / "work" / "archive" / "2026-12" / "2026-12-03-closed.md").write_text(
                rec("2026-12-03-closed", "2026-12-03 09:00", "2026-12-03 14:00", "answered"), encoding="utf-8"
            )
            log_at(stale, "2026-12-05 12:00", "laima", "wrap-up", "later marker")

            scoped = _run_vault(stale, "--reconcile", "--since", "2026-12-05", clock_now="2026-12-05 13:00")
            self.assertEqual(scoped.returncode, 0, msg=scoped.stdout + scoped.stderr)
            self.assertNotIn("missing-terminal", scoped.stdout)

            full = _run_vault(
                stale, "--reconcile", "--tasks-dir", str(tasks_dir), "--roles-dir", str(roles_dir),
                clock_now="2026-12-05 13:00",
            )
            self.assertEqual(full.returncode, 1, msg=full.stdout + full.stderr)
            for rule in ("missing-terminal", "stale-task-dir", "missing-role-row"):
                self.assertIn(rule, full.stdout)

            # 3. Clock transition on unchanged bytes flips not_before from OK to unanswered-question.
            clk = root / "clock"
            init_vault(clk, consolidated="never")
            (clk / "work" / "2026-12-05-wait.md").write_text(
                rec(
                    "2026-12-05-wait", "2026-12-05 08:00",
                    extra="not_before: 2026-12-05 14:00\nneeds_user:\n",
                    body="## Questions and answers\n- 09:00 Q: Still needed?\n",
                ),
                encoding="utf-8",
            )
            log_at(clk, "2026-12-05 08:00", "2026-12-05-wait", "opened", "wait")
            before = _run_vault(clk, "--reconcile", "--since", "2026-12-05", clock_now="2026-12-05 13:59")
            self.assertEqual(before.returncode, 0)
            self.assertIn("OK (0 errors, 0 warnings)", before.stdout)
            after = _run_vault(clk, "--reconcile", "--since", "2026-12-05", clock_now="2026-12-05 14:00")
            self.assertIn("unanswered-question", after.stdout)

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
                env=_vault_env(when),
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
            strict_new = _run_vault(v1, "--reconcile", "--strict", clock_now="2026-12-16 00:01")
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
            strict_mod = _run_vault(v1, "--reconcile", "--strict", clock_now="2026-12-16 00:01")
            self.assertEqual(strict_mod.returncode, 0, msg=strict_mod.stdout + strict_mod.stderr)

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

        agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for target_rel, anchor in re.findall(r"`(\.agents/skills/[^`#:\s]+\.md)(?:#([^`\s]+))?`", agents_text):
            resolved = (REPO_ROOT / target_rel).resolve()
            self.assertTrue(resolved.is_file(), f"broken link {target_rel} from AGENTS.md")
            if anchor:
                self.assertIn(anchor, heading_slugs(resolved), f"missing #{anchor} in {resolved}")


    def test_brief_valid_single_and_lead(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            solo = _write_brief(root / "brief-worker.md", _VALID_BRIEF)
            lead = _write_brief(root / "brief-lead.md", _VALID_LEAD_BRIEF)
            res = _run_brief(solo, lead)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(res.stdout.strip(), "OK (0 errors, 0 warnings)")

    def test_brief_lead_quoting_banned_phrases(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            body = _VALID_LEAD_BRIEF + (
                "\nNever write `Start no other agent sessions`, "
                '"orca terminal create", `spawn 0` or '
                '"0 children ... preferred" as instructions.\n'
                "This brief sets no preferred child count.\n"
            )
            lead = _write_brief(root / "brief-lead-2.md", body)
            res = _run_brief(lead)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(res.stdout.strip(), "OK (0 errors, 0 warnings)")

    def test_brief_non_ascii_reports_line_and_column(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            body = "# Brief: demo\nBad café value.\n\n" + _HANDOFF
            brief = _write_brief(root / "brief-worker.md", body)
            res = _run_brief(brief)
            self.assertEqual(res.returncode, 1)
            self.assertIn("brief-non-ascii", res.stdout)
            self.assertIn(f"{brief}:2", res.stdout)
            self.assertIn("column 8", res.stdout)

    def test_brief_missing_handoff_parts(self) -> None:
        cases = {
            "missing-r1": "# Brief\n\n[report demo worker] done\nEnd your turn.\n",
            "missing-report": (
                "# Brief\n\nUse message-x-r1.md.\nEnd your turn.\n"
            ),
            "missing-stop": (
                "# Brief\n\nUse message-x-r1.md.\n[report demo worker] done\n"
            ),
        }
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for name, body in cases.items():
                with self.subTest(case=name):
                    brief = _write_brief(root / f"brief-{name}.md", body)
                    res = _run_brief(brief)
                    self.assertEqual(res.returncode, 1, res.stdout)
                    self.assertIn("brief-missing-handoff-contract", res.stdout)

    def test_brief_lead_solo_boilerplate_and_withheld_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            bad = _VALID_LEAD_BRIEF + "\nStart no other agent sessions.\n"
            res = _run_brief(_write_brief(root / "brief-lead.md", bad))
            self.assertEqual(res.returncode, 1, res.stdout)
            self.assertIn("lead-brief-solo-boilerplate", res.stdout)

            withheld = (
                "# Brief: solo lead\n\n"
                "This task is non-delegable under a solo limit.\n"
                "Start no other agent sessions.\n\n" + _HANDOFF
            )
            ok = _run_brief(_write_brief(root / "brief-lead-2.md", withheld))
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertNotIn("lead-brief-solo-boilerplate", ok.stdout)
            self.assertNotIn("lead-brief-incomplete-envelope", ok.stdout)

    def test_brief_lead_raw_terminal_children_and_terminal_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            fenced = (
                _VALID_LEAD_BRIEF
                + "\n```sh\norca terminal create --command omp\n```\n"
            )
            res = _run_brief(_write_brief(root / "brief-lead.md", fenced))
            self.assertEqual(res.returncode, 1, res.stdout)
            self.assertIn("lead-brief-raw-terminal-children", res.stdout)

            supervised = (
                _VALID_LEAD_BRIEF
                + "\nRun orca terminal create, then worker-start --terminal "
                "for the child handle.\n"
            )
            ok = _run_brief(_write_brief(root / "brief-lead-2.md", supervised))
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertNotIn("lead-brief-raw-terminal-children", ok.stdout)

    def test_brief_lead_incomplete_envelope_names_missing_parts(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            body = "# Brief: thin lead\n\nLead it yourself.\n\n" + _HANDOFF
            res = _run_brief(_write_brief(root / "brief-lead.md", body))
            self.assertEqual(res.returncode, 1, res.stdout)
            self.assertIn("lead-brief-incomplete-envelope", res.stdout)
            self.assertIn("concurrency cap", res.stdout)
            self.assertIn("approved pool", res.stdout)

    def test_brief_lead_preferred_staging_warns_exit_zero(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            body = _VALID_LEAD_BRIEF + "\n0 children is strongly preferred.\n"
            res = _run_brief(_write_brief(root / "brief-lead.md", body))
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("WARN", res.stdout)
            self.assertIn("lead-brief-preferred-staging", res.stdout)
            self.assertIn("0 errors, 1 warnings", res.stdout)

    def test_brief_lead_envelope_needs_child_context_and_reads_code_spans(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            scattered = (
                "# Brief: lead\n\nThe total time may vary. Release notes exist. "
                "A pool of candidates. Concurrent edits are rare.\n\n" + _HANDOFF
            )
            res = _run_brief(_write_brief(root / "a" / "brief-lead.md", scattered))
            self.assertEqual(res.returncode, 1, res.stdout)
            self.assertIn("lead-brief-incomplete-envelope", res.stdout)
            quoted = (
                "# Brief: lead\n\nEnvelope: `up to 3 concurrent child workers`, "
                "`6 child dispatches total`, `child pool: the setup rows`, "
                "`release every child`.\n\n" + _HANDOFF
            )
            res = _run_brief(_write_brief(root / "b" / "brief-lead.md", quoted))
            self.assertEqual(res.returncode, 0, res.stdout)

    def test_brief_lead_envelope_wrapped_or_bulleted(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            wrapped = (
                "# Brief: lead\n\nLead the sweep. Envelope: up to 3 concurrent child workers, and up to 6 children in\n"
                "total before checking in.\n"
                "Approved pool: the rows quoted below, pre-checked.\n"
                "Release every child and prove the listing clean.\n\n" + _HANDOFF
            )
            res = _run_brief(_write_brief(root / "a" / "brief-lead.md", wrapped))
            self.assertEqual(res.returncode, 0, res.stdout)
            bulleted = (
                "# Brief: lead\n\n## Children\n\n- At once: 3.\n- Total: 6 before checking in.\n"
                "- Pool: omp on the quoted rows.\n- Release each child you start.\n\n" + _HANDOFF
            )
            res = _run_brief(_write_brief(root / "b" / "brief-lead.md", bulleted))
            self.assertEqual(res.returncode, 0, res.stdout)

    def test_brief_lead_partial_non_delegable_still_needs_envelope(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            body = (
                "# Brief: lead\n\nProduction deploys are non-delegable; you run them. "
                "Children may take the log sweep.\n\n" + _HANDOFF
            )
            res = _run_brief(_write_brief(root / "brief-lead.md", body))
            self.assertEqual(res.returncode, 1, res.stdout)
            self.assertIn("lead-brief-incomplete-envelope", res.stdout)
            withheld = (
                "# Brief: lead\n\nThere is no delegable work outside the deploy, so children are not used.\n"
                "Start no other agent sessions.\n\n" + _HANDOFF
            )
            res = _run_brief(_write_brief(root / "w" / "brief-lead.md", withheld))
            self.assertEqual(res.returncode, 0, res.stdout)

    def test_brief_lead_stem_needs_lead_word(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            body = _VALID_BRIEF + "Start no other agent sessions.\n"
            res = _run_brief(_write_brief(root / "brief-leaderboard.md", body))
            self.assertEqual(res.returncode, 0, res.stdout)
            res = _run_brief(_write_brief(root / "brief-lead-2.md", body))
            self.assertEqual(res.returncode, 1, res.stdout)
            self.assertIn("lead-brief-solo-boilerplate", res.stdout)

    def test_brief_rejects_vault_scope_flags(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            brief = _write_brief(Path(td) / "brief-worker.md", _VALID_BRIEF)
            for extra in (["--record", str(brief)], ["--tasks-dir", td], ["--roles-dir", td]):
                cmd = [sys.executable, str(SCRIPT), "--brief", str(brief), *extra]
                res = subprocess.run(cmd, env=_vault_env(), text=True, capture_output=True)
                self.assertEqual(res.returncode, 2, (extra, res.stdout, res.stderr))

    def test_brief_missing_file_is_error(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            missing = Path(td) / "brief-worker.md"
            res = _run_brief(missing)
            self.assertEqual(res.returncode, 1, res.stdout)
            self.assertIn("brief-unreadable", res.stdout)
            self.assertIn(str(missing), res.stdout)

    def test_delegation_record_exemption_and_unrelated_worker_ids(self) -> None:
        def record(rec_id: str, timeline: str, decisions: str, outcome_text: str) -> str:
            return (
                f"---\nid: {rec_id}\nproject: demo\nworkflow: build\n"
                "opened: 2026-12-18 10:00\nclosed: 2026-12-18 12:00\noutcome: delivered\n"
                'worktree:\nsessions: ["worker-abc"]\n---\n'
                f"## Timeline\n- 10:00 opened\n{timeline}"
                f"## Decisions\n{decisions}## Outcome\n{outcome_text}"
                "## Questions and answers\n## Follow-ups\n"
            )

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            exempt_id = "2026-12-18-exempt"
            exempt = root / "work" / f"{exempt_id}.md"
            _write_record(
                exempt,
                record(
                    exempt_id,
                    "- 10:05 lead launched (omp:abc)\n",
                    "- Lead launched; exemption: the user's cap rule covers it.\n",
                    "Delivered; 0 children spawned.\n",
                ),
            )
            res = _run_vault(None, "--record", str(exempt))
            self.assertNotIn("record-lead-headroom", res.stdout)

            masked_id = "2026-12-18-masked"
            masked = root / "work" / f"{masked_id}.md"
            _write_record(
                masked,
                record(
                    masked_id,
                    "- 10:05 lead launched (omp:abc, headroom 20%)\n"
                    "- 10:06 builder launched (term_abc, fallback 2)\n",
                    "- Lead for two slices.\n",
                    "Delivered with two child workers helping.\n",
                ),
            )
            res = _run_vault(None, "--record", str(masked))
            self.assertEqual(res.returncode, 1, res.stdout)
            self.assertIn("record-lead-children-unproven", res.stdout)

            _write_record(
                masked,
                record(
                    masked_id,
                    "- 10:05 lead launched (omp:abc, headroom 20%)\n"
                    "- 11:30 lead reported; children ctx_111 and ctx_222 released\n",
                    "- Lead for two slices.\n",
                    "Delivered with two child workers helping.\n",
                ),
            )
            res = _run_vault(None, "--record", str(masked))
            self.assertNotIn("record-lead-children-unproven", res.stdout)

    def test_delegation_record_checks_date_gated(self) -> None:
        def record_text(
            rec_id: str,
            opened: str,
            closed: str = "",
            outcome: str = "",
            timeline_extra: str = "",
            decisions: str = "- Chose one worker for speed.\n",
            outcome_text: str = "Work in progress.\n",
            sessions: str = '["worker-abc"]',
        ) -> str:
            return (
                "---\n"
                f"id: {rec_id}\n"
                "project: demo\n"
                "workflow: build\n"
                f"opened: {opened}\n"
                f"closed: {closed}\n"
                f"outcome: {outcome}\n"
                "worktree:\n"
                f"sessions: {sessions}\n"
                "---\n"
                "## Timeline\n"
                "- 10:00 opened\n"
                f"{timeline_extra}"
                "## Decisions\n"
                f"{decisions}"
                "## Outcome\n"
                f"{outcome_text}"
                "## Questions and answers\n"
                "## Follow-ups\n"
            )

        violating_timeline = (
            "- 10:05 builder launched (address term_abc123)\n"
            "- 10:06 lead launched\n"
        )
        rules = (
            "record-terminal-fallback",
            "record-lead-headroom",
            "record-lead-children-unproven",
        )
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)

            new_id = "2026-12-17-deleg"
            new_rec = root / "work" / f"{new_id}.md"
            _write_record(
                new_rec,
                record_text(
                    new_id,
                    "2026-12-17 10:00",
                    closed="2026-12-17 12:00",
                    outcome="delivered",
                    timeline_extra=violating_timeline,
                    outcome_text="Delivered with two child workers helping.\n",
                ),
            )
            res = _run_vault(None, "--record", str(new_rec))
            self.assertEqual(res.returncode, 1, res.stdout)
            for rule in rules[:2]:
                self.assertIn(f"ERROR {new_rec}:", res.stdout)
                self.assertIn(rule, res.stdout)

            # R3 on its own record too, where the other two rules pass.
            new3_id = "2026-12-17-deleg3"
            new3_rec = root / "work" / f"{new3_id}.md"
            _write_record(
                new3_rec,
                record_text(
                    new3_id,
                    "2026-12-17 10:00",
                    closed="2026-12-17 12:00",
                    outcome="delivered",
                    timeline_extra="- 10:06 lead launched\n",
                    decisions="- Lead launched with headroom in the pool.\n",
                    outcome_text="Delivered with two child workers helping.\n",
                ),
            )
            res3 = _run_vault(None, "--record", str(new3_rec))
            self.assertEqual(res3.returncode, 1, res3.stdout)
            self.assertIn("record-lead-children-unproven", res3.stdout)

            old_id = "2026-12-16-deleg"
            old_rec = root / "work" / f"{old_id}.md"
            _write_record(
                old_rec,
                record_text(
                    old_id,
                    "2026-12-16 10:00",
                    closed="2026-12-16 12:00",
                    outcome="delivered",
                    timeline_extra=violating_timeline,
                    outcome_text="Delivered with two child workers helping.\n",
                ),
            )
            older = _run_vault(None, "--record", str(old_rec))
            self.assertEqual(older.returncode, 0, older.stdout + older.stderr)
            for rule in rules[:2]:
                self.assertIn(f"WARN  {old_rec}:", older.stdout)
                self.assertIn(rule, older.stdout)

            old3_id = "2026-12-16-deleg3"
            old3_rec = root / "work" / f"{old3_id}.md"
            _write_record(
                old3_rec,
                record_text(
                    old3_id,
                    "2026-12-16 10:00",
                    closed="2026-12-16 12:00",
                    outcome="delivered",
                    timeline_extra="- 10:06 lead launched\n",
                    decisions="- Lead launched with headroom in the pool.\n",
                    outcome_text="Delivered with two child workers helping.\n",
                ),
            )
            older3 = _run_vault(None, "--record", str(old3_rec))
            self.assertEqual(older3.returncode, 0, older3.stdout)
            self.assertIn(f"WARN  {old3_rec}:", older3.stdout)
            self.assertIn("record-lead-children-unproven", older3.stdout)

            arch_id = "2026-11-29-deleg"
            arch_rec = (
                root / "work" / "archive" / "2026-11" / f"{arch_id}.md"
            )
            _write_record(
                arch_rec,
                record_text(
                    arch_id,
                    "2026-11-29 10:00",
                    closed="2026-11-29 12:00",
                    outcome="delivered",
                    timeline_extra=violating_timeline,
                    outcome_text="Delivered with two child workers helping.\n",
                ),
            )
            archived = _run_vault(None, "--record", str(arch_rec))
            self.assertEqual(archived.returncode, 0, archived.stdout)
            for rule in rules:
                self.assertNotIn(rule, archived.stdout)

            arch3_id = "2026-11-29-deleg3"
            arch3_rec = (
                root / "work" / "archive" / "2026-11" / f"{arch3_id}.md"
            )
            _write_record(
                arch3_rec,
                record_text(
                    arch3_id,
                    "2026-11-29 10:00",
                    closed="2026-11-29 12:00",
                    outcome="delivered",
                    timeline_extra="- 10:06 lead launched\n",
                    decisions="- Lead launched with headroom in the pool.\n",
                    outcome_text="Delivered with two child workers helping.\n",
                ),
            )
            archived3 = _run_vault(None, "--record", str(arch3_rec))
            self.assertEqual(archived3.returncode, 0, archived3.stdout)
            self.assertNotIn("record-lead-children-unproven", archived3.stdout)

            ok_id = "2026-12-17-deleg-ok"
            ok_rec = root / "work" / f"{ok_id}.md"
            _write_record(
                ok_rec,
                record_text(
                    ok_id,
                    "2026-12-17 10:00",
                    closed="2026-12-17 12:00",
                    outcome="delivered",
                    timeline_extra=(
                        "- 10:05 builder launched (address term_abc123, "
                        "fallback raw terminal)\n"
                        "- 10:06 lead launched (ctx_abc123)\n"
                    ),
                    decisions="- Lead had headroom at 91% in the pool.\n",
                    outcome_text=(
                        "Delivered; child workers reported via ctx_abc123.\n"
                    ),
                ),
            )
            compliant = _run_vault(None, "--record", str(ok_rec))
            self.assertEqual(compliant.returncode, 0, compliant.stdout)
            for rule in rules:
                self.assertNotIn(rule, compliant.stdout)


if __name__ == "__main__":
    unittest.main()
