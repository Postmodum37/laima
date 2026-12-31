"""Subprocess tests for .agents/skills/wrap-up/scripts/open-tasks."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts" / "open-tasks"


def stamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%d %H:%M")


class OpenTasksTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.work = Path(self._tmp.name) / "work"
        self.work.mkdir()
        self.now = datetime.now().replace(second=0, microsecond=0)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write_record(
        self,
        task_id: str,
        fields: Optional[Dict[str, str]] = None,
        body: str = "",
        raw: Optional[str] = None,
    ) -> Path:
        path = self.work / f"{task_id}.md"
        if raw is not None:
            path.write_text(raw, encoding="utf-8")
            return path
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
        lines = ["---"] + [f"{key}: {value}" for key, value in merged.items()] + ["---", body]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def run_open(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([str(SCRIPT), *args], text=True, capture_output=True)

    def default_lines(self) -> List[str]:
        proc = self.run_open(str(self.work))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return [ln for ln in proc.stdout.splitlines() if ln.strip()]

    def test_old_records_with_an_actions_line_read_cleanly(self) -> None:
        # Records written before the field was dropped keep their actions: line; every script ignores it.
        def run(script: str, *args: str) -> subprocess.CompletedProcess:
            return subprocess.run([str(SCRIPT.parent / script), *args], text=True, capture_output=True)

        (self.work.parent / "Laima" / "log").mkdir(parents=True)
        for n, line in enumerate(("actions: [investigate, plan]", "actions:\n  - investigate\n  - plan")):
            tid = f"2026-12-01-old-{n}"
            record = self.write_record(
                tid,
                raw=(
                    f"---\nid: {tid}\nproject: demo\nworkflow: build\n{line}\nopened: 2026-12-01 10:00\n"
                    "closed:\noutcome:\nsessions:\n  - agent:1\n---\n## Timeline\n- 10:00 opened\n"
                ),
            )
            with self.subTest(line=line):
                shown = [ln for ln in self.default_lines() if tid in ln]
                self.assertEqual([ln.split(tid)[1].strip() for ln in shown], ["demo, build"])
                summary = self.run_open("--summary", str(self.work)).stdout
                self.assertRegex(summary, rf"{tid}  demo, build .*sessions agent:1\n")
                logged = run("log-event", "--vault", str(self.work.parent), "--timeline", "worker checked", tid, "handed-off", "done")
                self.assertEqual(logged.returncode, 0, logged.stderr)
                text = record.read_text(encoding="utf-8")
                self.assertIn(f"\n{line}\n", text)
                self.assertIn("worker checked", text)
                closed = text.replace("closed:\noutcome:", "closed: 2026-12-01 11:00\noutcome: delivered")
                for state, rules in ((text, []), (closed, ["needs-archive"])):
                    record.write_text(state, encoding="utf-8")
                    check = run("check-vault", "--record", str(record))
                    self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
                    found = [ln.split(".md: ")[1].split(" ")[0] for ln in check.stdout.splitlines()[:-1]]
                    self.assertEqual(found, rules, check.stdout)

    def test_summary_lists_open_sizes_and_real_parks_without_history(self) -> None:
        task = "2020-01-01-one"
        record = self.write_record(task, {"sessions": "\n  - agent:1", "needs_user": "choose"},
                                   "## Timeline\n- old " + "x" * 8000 + "\n## Follow-ups\n- parked: after café" + "\nignored" * 60)
        folder = self.work / task
        folder.mkdir()
        record.rename(folder / record.name)
        record = folder / record.name
        self.write_record("2020-01-02-two", {"closed": "2020-01-02"}, "hidden")
        flat = self.write_record("2020-01-03-three", {"not_before": "2099-01-01"},
                                 "## Follow-ups\n~~~\nparked: example\n~~~")
        flat.write_bytes(flat.read_bytes().rstrip())
        proc = self.run_open("--summary", str(self.work))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(proc.stdout.splitlines()), 2)
        self.assertIn(f"{record.stat().st_size} B", proc.stdout)
        self.assertIn(f"{flat.stat().st_size} B", proc.stdout)
        self.assertIn("parked: after café", proc.stdout)
        self.assertIn("sessions agent:1", proc.stdout)
        self.assertNotIn("agent:1", self.run_open(str(self.work)).stdout)
        self.assertNotIn("example", proc.stdout)
        self.assertNotIn("old", proc.stdout)
        self.assertNotIn("two", proc.stdout)
        self.assertIn("later", proc.stdout)

    def test_empty_dir_message(self) -> None:
        proc = self.run_open(str(self.work))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(f"no task records in {self.work}", proc.stdout)

    def test_default_scan_ranking(self) -> None:
        today = self.now.strftime("%Y-%m-%d")
        yesterday = stamp(self.now - timedelta(days=1))
        tomorrow_stamp = stamp(self.now + timedelta(days=1))
        self.write_record("2020-01-01-later", {"not_before": tomorrow_stamp})
        self.write_record("2020-01-02-waiting", {"waiting_on": "the builder"})
        self.write_record(
            "2020-01-03-arrived", {"not_before": stamp(self.now.replace(hour=0, minute=0))}
        )
        self.write_record("2020-01-04-open")
        self.write_record("2020-01-05-duetoday", {"due": today})
        self.write_record("2020-01-06-overdue", {"due": yesterday})
        self.write_record(
            "2020-01-07-closed",
            {"due": yesterday, "closed": stamp(self.now), "outcome": "delivered"},
        )

        lines = self.default_lines()

        ids = [ln.split()[1] for ln in lines]
        self.assertEqual(
            ids,
            [
                "2020-01-06-overdue",
                "2020-01-05-duetoday",
                "2020-01-03-arrived",
                "2020-01-04-open",
                "2020-01-02-waiting",
                "2020-01-01-later",
            ],
        )
        states = [ln.split()[0] for ln in lines]
        self.assertEqual(
            states, ["overdue", "due-today", "arrived", "open", "waiting", "later"]
        )
        self.assertNotIn("closed", proc_text(lines))

    def test_malformed_dates_list_first_as_bad_date(self) -> None:
        bad = ['"2099-01-01', "TBD", "2099-13-45", "2099-02-29", "2099-04-31", "2099-1-1", "2099-01-01 24:00", "2099-01-01 9:00"]
        good = ["2099-01-01", '"2099-01-01"', "2096-02-29", "2099-01-01 23:59", "2099-01-01 # one space"]
        self.write_record("2020-01-01-overdue", {"due": "2020-01-01"})
        for field in ("due", "not_before"):
            for value in bad + good:
                with self.subTest(field=field, value=value):
                    record = self.write_record("2020-01-02-date", {field: value})
                    lines = self.default_lines()
                    ids = [ln.split()[1] for ln in lines]
                    if value in bad:
                        self.assertEqual(ids, ["2020-01-02-date", "2020-01-01-overdue"])
                        self.assertTrue(lines[0].startswith("bad-date "), lines[0])
                        self.assertIn(value, lines[0])
                    else:
                        self.assertEqual(ids[0], "2020-01-01-overdue")
                        self.assertNotIn("bad-date", "\n".join(lines))
                    check = subprocess.run(
                        [str(SCRIPT.parent / "check-vault"), "--record", str(record)], text=True, capture_output=True
                    )
                    self.assertEqual("invalid-date" in check.stdout, value in bad, check.stdout)
        self.assertRegex(self.run_open("--summary", str(self.work)).stdout, r"overdue .*2020-01-01-overdue")

    def test_bad_date_shows_in_orient_and_ignores_closed_records(self) -> None:
        self.write_record("2020-01-01-bad", {"not_before": "soon", "due": "2020-01-01"})
        self.write_record("2020-01-02-closed", {"due": "TBD", "closed": "2020-01-02", "outcome": "dropped"})
        proc = self.run_open("--orient", str(self.work))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertRegex(proc.stdout, r"## Open tasks\nbad-date   2020-01-01-bad .*not before soon  due 2020-01-01")
        self.assertNotIn("closed", proc.stdout)

    def test_needs_user_ordering_and_exclusions(self) -> None:
        future = stamp(self.now + timedelta(days=2))
        self.write_record(
            "2020-02-01-due-later",
            {"needs_user": stamp(self.now), "due": stamp(self.now + timedelta(days=5))},
        )
        self.write_record(
            "2020-02-02-due-soon",
            {"needs_user": stamp(self.now), "due": stamp(self.now + timedelta(days=1))},
        )
        self.write_record(
            "2020-02-03-nodue-old",
            {"needs_user": stamp(self.now - timedelta(days=2))},
        )
        self.write_record(
            "2020-02-04-nodue-new",
            {"needs_user": stamp(self.now - timedelta(days=1))},
        )
        self.write_record(
            "2020-02-05-closed",
            {
                "needs_user": stamp(self.now - timedelta(days=3)),
                "closed": stamp(self.now),
                "outcome": "answered",
            },
        )
        self.write_record(
            "2020-02-06-future",
            {"needs_user": f"{stamp(self.now - timedelta(days=3))} — Pick region", "not_before": future},
        )
        self.write_record(
            "2020-02-07-parked",
            {"needs_user": stamp(self.now - timedelta(days=3))},
            body="## Follow-ups\nparked: later\n",
        )
        self.write_record(
            "2020-02-08-parked-bullet",
            {"needs_user": stamp(self.now - timedelta(days=3))},
            body="## Follow-ups\n- parked: later\n",
        )

        proc = self.run_open("--needs-user", str(self.work))

        self.assertEqual(proc.returncode, 0, proc.stderr)
        soon, later = stamp(self.now + timedelta(days=1)), stamp(self.now + timedelta(days=5))
        self.assertEqual(
            proc.stdout.splitlines(),
            [
                f"2020-02-02-due-soon  due {soon}  {stamp(self.now)}  (no question line)",
                f"2020-02-01-due-later  due {later}  {stamp(self.now)}  (no question line)",
                f"2020-02-06-future  {stamp(self.now - timedelta(days=3))} — Pick region  (no question line)",
                f"2020-02-03-nodue-old  {stamp(self.now - timedelta(days=2))}  (no question line)",
                f"2020-02-04-nodue-new  {stamp(self.now - timedelta(days=1))}  (no question line)",
            ],
        )

    def test_needs_user_lists_each_open_question(self) -> None:
        self.write_record(
            "2020-02-01-two",
            {"opened": "2020-02-01 09:00", "due": "2020-02-10", "needs_user": "cue"},
            body="## Questions and answers\n"
            "- 10:05 Q (for 2020-02-09): Ship?\n"
            "  > A quoted draft\n"
            '- 10:06 Q: Answered below?\n  > Draft\n  A (10:07): "Yes"\n  A (10:08): "Yes, and soon"\n'
            '- 10:09 Q: Answered in line?  A (10:10): "No"\n'
            "- 2020-02-02 08:00 Q2: Merge?\n- Q: No time?\n"
            "## Decisions\n- 11:00 Q: Not a question here?\n",
        )
        self.write_record("2020-02-01-cue", {"needs_user": "2020-02-01 07:00 — Only a cue"})
        rows = [
            "2020-02-01-two  due 2020-02-10  2020-02-01 09:00 — No time?",
            "2020-02-01-two  due 2020-02-10  2020-02-01 10:05 — (for 2020-02-09): Ship?",
            "2020-02-01-two  due 2020-02-10  2020-02-02 08:00 — Merge?",
            "2020-02-01-cue  2020-02-01 07:00 — Only a cue  (no question line)",
        ]
        listed, orient = (self.run_open(view, str(self.work)) for view in ("--needs-user", "--orient"))
        self.assertEqual(listed.stdout.splitlines(), rows)
        self.assertIn("## Waiting on you\n" + "\n".join(rows) + "\n", orient.stdout)
        for proc in (listed, orient):
            self.assertIn("give the user each waiting row as its own bullet", proc.stderr)

    def test_parked_only_under_followups_heading(self) -> None:
        asked = stamp(self.now - timedelta(days=1))
        self.write_record(
            "2020-03-01-fenced",
            {"needs_user": asked},
            body="## Follow-ups\n```\nparked: not real\n```\n",
        )
        self.write_record(
            "2020-03-02-commented",
            {"needs_user": asked},
            body="## Follow-ups\n<!-- parked: not real -->\n",
        )
        self.write_record(
            "2020-03-03-other-heading",
            {"needs_user": asked},
            body="## Notes\nparked: not real\n",
        )
        self.write_record(
            "2020-03-04-then-other",
            {"needs_user": asked},
            body="## Follow-ups\nSome text.\n## Notes\nparked: not real\n",
        )

        proc = self.run_open("--needs-user", str(self.work))

        self.assertEqual(proc.returncode, 0, proc.stderr)
        got = {ln.split()[0] for ln in proc.stdout.splitlines()}
        self.assertEqual(
            got,
            {
                "2020-03-01-fenced",
                "2020-03-02-commented",
                "2020-03-03-other-heading",
                "2020-03-04-then-other",
            },
        )

    def test_frontmatter_quotes_nulls_and_comments(self) -> None:
        yesterday = (self.now - timedelta(days=1)).strftime("%Y-%m-%d")
        self.write_record(
            "2020-04-01-nulls",
            {"waiting_on": "null", "due": "~", "not_before": '""'},
        )
        self.write_record(
            "2020-04-02-quoted-wait",
            {"waiting_on": '"pull request #12"'},
        )
        self.write_record(
            "2020-04-03-trailing-comment",
            {"waiting_on": "the builder  # note"},
        )
        self.write_record(
            "2020-04-04-hash-value",
            {"waiting_on": "pull request #12"},
        )
        self.write_record(
            "2020-04-05-due-comment",
            {"due": f"{yesterday} # past due"},
        )
        self.write_record(
            "2020-04-06-single-quoted",
            {"waiting_on": "'the reviewer'"},
        )

        lines = self.default_lines()
        by_id = {}
        for ln in lines:
            parts = ln.split(None, 2)
            by_id[parts[1]] = ln

        self.assertIn("open", by_id["2020-04-01-nulls"])
        self.assertNotIn("waiting on", by_id["2020-04-01-nulls"])
        self.assertIn("waiting on pull request #12", by_id["2020-04-02-quoted-wait"])
        self.assertIn("waiting on the builder", by_id["2020-04-03-trailing-comment"])
        self.assertNotIn("# note", by_id["2020-04-03-trailing-comment"])
        self.assertIn("waiting on pull request #12", by_id["2020-04-04-hash-value"])
        self.assertTrue(by_id["2020-04-05-due-comment"].startswith("overdue"))
        self.assertNotIn("# past due", by_id["2020-04-05-due-comment"])
        self.assertIn("waiting on the reviewer", by_id["2020-04-06-single-quoted"])

    def test_unreadable_records(self) -> None:
        (self.work / "2020-05-01-empty.md").write_text("", encoding="utf-8")
        (self.work / "2020-05-02-no-frontmatter.md").write_text(
            "# Title\n\nNo frontmatter.\n", encoding="utf-8"
        )
        self.write_record("2020-05-03-good", {"needs_user": stamp(self.now)})

        proc = self.run_open(str(self.work))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("unreadable", proc.stdout)
        self.assertIn("empty file", proc.stdout)
        self.assertIn("no frontmatter", proc.stdout)
        self.assertIn("2020-05-03-good", proc.stdout)

        proc2 = self.run_open("--needs-user", str(self.work))
        self.assertEqual(proc2.returncode, 0, proc2.stderr)
        self.assertEqual(
            proc2.stdout.splitlines(),
            [f"2020-05-03-good  {stamp(self.now)}  (no question line)"],
        )
        self.assertNotIn("unreadable", proc2.stdout)

    def test_extra_args_exit_2(self) -> None:
        proc = self.run_open(str(self.work), str(self.work))
        self.assertEqual(proc.returncode, 2)
        self.assertIn("Usage", proc.stderr)

    def test_missing_dir_nonzero(self) -> None:
        proc = self.run_open(str(self.work / "nope"))
        self.assertNotEqual(proc.returncode, 0)

    def test_orient_combines_summary_waiting_and_log_tail(self) -> None:
        yesterday = (self.now - timedelta(days=1)).strftime("%Y-%m-%d")
        today = self.now.strftime("%Y-%m-%d")
        tomorrow = (self.now + timedelta(days=1)).strftime("%Y-%m-%d")
        asked_early = stamp(self.now - timedelta(hours=2))
        asked_late = stamp(self.now - timedelta(hours=1))

        self.write_record(
            "2020-06-01-due-wait",
            {"due": yesterday, "needs_user": asked_late, "sessions": '["claude:s1"]'},
        )
        self.write_record(
            "2020-06-02-open-wait",
            {"needs_user": asked_early},
        )
        self.write_record(
            "2020-06-03-future-wait",
            {"not_before": tomorrow, "needs_user": asked_early},
        )
        self.write_record(
            "2020-06-04-parked",
            {"needs_user": asked_early},
            body="## Follow-ups\nparked: user resumes later\n",
        )

        # No log yet -> Today's log reports none.
        proc0 = self.run_open("--orient", str(self.work))
        self.assertEqual(proc0.returncode, 0, proc0.stderr)
        self.assertIn("## Open tasks\n", proc0.stdout)
        self.assertIn("2020-06-01-due-wait", proc0.stdout)
        self.assertIn("sessions [\"claude:s1\"]", proc0.stdout)
        self.assertIn("parked: user resumes later", proc0.stdout)
        self.assertIn(
            f"## Waiting on you\n2020-06-01-due-wait  due {yesterday}  {asked_late}  (no question line)\n"
            f"2020-06-02-open-wait  {asked_early}  (no question line)\n"
            f"2020-06-03-future-wait  {asked_early}  (no question line)\n\n",
            proc0.stdout,
        )
        self.assertIn(f"## Today's log ({today})\nnone\n", proc0.stdout)

        # Only older logs -> the newest one, with its own date.
        log_dir = self.work.parent / "Laima" / "log"
        log_dir.mkdir(parents=True)
        (log_dir / "AGENTS.md").write_text("# Guide\n", encoding="utf-8")
        (log_dir / "2020-01-01.md").write_text("# 2020-01-01\n\n- 09:00 oldest\n", encoding="utf-8")
        (log_dir / f"{yesterday}.md").write_text(f"# {yesterday}\n\n- 17:00 [[laima]] wrap-up — evening\n", encoding="utf-8")
        before = self.run_open("--orient", str(self.work))
        self.assertEqual(before.returncode, 0, before.stderr)
        self.assertTrue(
            before.stdout.endswith(f"\n## Latest log ({yesterday})\n# {yesterday}\n\n- 17:00 [[laima]] wrap-up — evening\n"),
            before.stdout,
        )

        # Log with >20 lines -> tails last 20 lines and notes total count.
        log_lines = [f"# {today}", ""] + [f"- 10:{i:02d} [[laima]] set-up — entry {i}" for i in range(1, 25)]
        (log_dir / f"{today}.md").write_text("\n".join(log_lines) + "\n", encoding="utf-8")

        proc1 = self.run_open("--orient", str(self.work))
        self.assertEqual(proc1.returncode, 0, proc1.stderr)
        self.assertIn(f"## Today's log ({today}, last 20 of 26 lines)\n", proc1.stdout)
        self.assertNotIn("entry 4\n", proc1.stdout)
        self.assertIn("entry 5\n", proc1.stdout)
        self.assertIn("entry 24\n", proc1.stdout)

    def test_orient_lists_messages_left_by_bots(self) -> None:
        self.assertNotIn("Left for you", self.run_open("--orient", str(self.work)).stdout)
        inbox = self.work.parent / "inbox"
        inbox.mkdir()
        (inbox / "2020-01-01-083000-morning.md").write_text("x\n", encoding="utf-8")
        (inbox / "half-written.tmp").write_text("x\n", encoding="utf-8")
        proc = self.run_open("--orient", str(self.work))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("inbox/2020-01-01-083000-morning.md\n\n## Today's log", proc.stdout)
        self.assertNotIn("half-written", proc.stdout)

    def test_orient_quiet_vault_still_shows_today_log_and_refuses_symlink(self) -> None:
        today = self.now.strftime("%Y-%m-%d")
        log_dir = self.work.parent / "Laima" / "log"
        log_dir.mkdir(parents=True)
        log_file = log_dir / f"{today}.md"
        log_file.write_text(f"# {today}\n\n- 09:00 [[laima]] wrap-up — quiet\n", encoding="utf-8")

        proc = self.run_open("--orient", str(self.work))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(f"## Open tasks\nno task records in {self.work}\n", proc.stdout)
        self.assertIn("## Waiting on you\nnone\n", proc.stdout)
        self.assertIn("- 09:00 [[laima]] wrap-up — quiet\n", proc.stdout)

        # Symlinked daily log is refused without leaking its contents.
        secret = self.work.parent / "secret.md"
        secret.write_text("SECRET-CANARY\n", encoding="utf-8")
        log_file.unlink()
        log_file.symlink_to(secret)
        bad = self.run_open("--orient", str(self.work))
        self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
        self.assertIn("refusing symlink", bad.stderr)
        self.assertNotIn("SECRET-CANARY", bad.stdout)

        # So is a symlink picked as the newest older log.
        log_file.unlink()
        (log_dir / "2020-01-01.md").symlink_to(secret)
        older = self.run_open("--orient", str(self.work))
        self.assertEqual(older.returncode, 1, older.stdout + older.stderr)
        self.assertIn("refusing symlink", older.stderr)
        self.assertNotIn("SECRET-CANARY", older.stdout)

    def test_orient_reads_no_log_names_through_a_linked_folder(self) -> None:
        laima = self.work.parent / "Laima"
        outside = self.work.parent / "outside"
        (outside / "log").mkdir(parents=True)
        (outside / "log" / "2020-01-01.md").write_text("SECRET-CANARY\n", encoding="utf-8")
        for link, target in ((laima / "log", outside / "log"), (laima, outside)):
            with self.subTest(link=link.name):
                link.parent.mkdir(exist_ok=True)
                link.symlink_to(target)
                res = self.run_open("--orient", str(self.work))
                link.unlink()
                if laima.is_dir():
                    laima.rmdir()
                self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
                self.assertIn("refusing symlink", res.stderr)
                self.assertTrue(res.stdout.endswith(f"## Today's log ({self.now:%Y-%m-%d})\nnone\n"), res.stdout)
                self.assertNotIn("2020-01-01", res.stdout + res.stderr)
                self.assertNotIn("SECRET-CANARY", res.stdout + res.stderr)


def proc_text(lines: List[str]) -> str:
    return "\n".join(lines)


if __name__ == "__main__":
    unittest.main()
