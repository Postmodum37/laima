"""Primary rollover: the typed route in local/Laima/primary-address, its sole writer and its late readers."""

from __future__ import annotations

import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_check_vault import _make_clean_vault, _run_vault  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "launch" / "scripts" / "primary-address"
SET_UP = REPO_ROOT / ".agents" / "skills" / "set-up" / "SKILL.md"
WORKER_WAIT = REPO_ROOT / "adapters" / "multiplexers" / "rex" / "scripts" / "worker-wait"
OPEN_TASKS = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts" / "open-tasks"
SEEDS = REPO_ROOT / "docs" / "testing" / "fixture" / "seeds"
TASK = "2026-12-03-rollover"
OLD = "codex:01a282fd-fe80-7293-872c-a3d51615662b"
NEW = "wait:herdr:t42"
RECORD = f"""---
id: {TASK}
project: none
workflow: build
opened: 2026-12-03 10:00
closed:
outcome:
sessions: ["claude:lead-1"]
source: the user
---
## Asked
Synthetic.
## Timeline
- 10:05 lead launched (address t7), report report-lead.md, messages message-lead-r<n>.md
- 10:40 message-lead-r1.md received: question answered
## Decisions
"""
# A transport stub: logs its argv and stdin, answers as FAKE_<NAME>_OUT says, exits FAKE_<NAME>_RC.
STUB = """#!/bin/sh
name=$(basename "$0")
{ printf '%s' "$name"; for a in "$@"; do printf ' [%s]' "$a"; done; printf '\\n'; } >> "$FAKE_LOG"
case " $* " in *' - '*) cat >> "$FAKE_LOG" ;; esac
upper=$(printf '%s' "$name" | tr a-z A-Z)
eval "out=\\${FAKE_${upper}_OUT:-}"; eval "rc=\\${FAKE_${upper}_RC:-0}"
printf '%s' "$out"
exit "$rc"
"""


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.vault = self.tmp / "local"
        _make_clean_vault(self.vault)
        self.laima = self.vault / "Laima"
        self.folder = self.vault / "work" / TASK
        self.folder.mkdir()
        (self.folder / f"{TASK}.md").write_text(RECORD, encoding="utf-8")
        (self.folder / "brief-lead.md").write_text("brief\n", encoding="utf-8")
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        for name in ("codex", "cmux", "orca"):
            (self.bin / name).write_text(STUB, encoding="utf-8")
            (self.bin / name).chmod(0o755)
        self.log = self.tmp / "transport.log"
        self.env = dict(os.environ, PATH=f"{self.bin}:{os.environ['PATH']}", FAKE_LOG=str(self.log))

    def run_pa(self, *args: str, env: Optional[dict] = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), *args], text=True, capture_output=True,
                              env=env or self.env)

    def route_file(self) -> Path:
        return self.laima / "primary-address"

    def publish(self, n: int, slug: str = "lead", folder: Optional[Path] = None, status: str = "done") -> Path:
        folder = folder or self.folder
        task = folder.name
        tmp = folder / f"message-{slug}-r{n}.md.tmp"
        tmp.write_text(f"[report {task} {slug}] {status}\nSynthetic.\nEvidence: none\nNeeds: nothing\n",
                       encoding="utf-8")
        final = folder / f"message-{slug}-r{n}.md"
        self.assertFalse(final.exists())
        tmp.rename(final)
        return final

    def transports(self) -> str:
        return self.log.read_text(encoding="utf-8") if self.log.exists() else ""


class RouteFileTest(Base):
    def test_set_then_show_check(self) -> None:
        self.assertEqual(self.run_pa("show", "--vault", str(self.vault)).returncode, 3)
        done = self.run_pa("set", "--vault", str(self.vault), OLD, "--expect", "none")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.route_file().read_text(encoding="ascii"), OLD + "\n")
        self.assertEqual(stat.S_IMODE(self.route_file().stat().st_mode), 0o600)
        self.assertEqual(list(self.laima.glob("*.tmp")) + list(self.laima.glob(".*.tmp")), [])
        show = self.run_pa("show", "--vault", str(self.vault))
        self.assertEqual((show.returncode, show.stdout), (0, OLD + "\n"))
        self.assertEqual(self.run_pa("check", "--vault", str(self.vault), OLD).returncode, 0)
        deposed = self.run_pa("check", "--vault", str(self.vault), NEW)
        self.assertEqual(deposed.returncode, 5)
        self.assertIn(OLD, deposed.stderr)

    def test_every_scheme_parses(self) -> None:
        for route in (OLD, "wait:herdr:t42", "wait:block:b-9f2", "cmux:3F2504E0-4F89-11D3-9A0C-0305E82C3301",
                      "orca:chat:sess_1a2b", "orca:term:term_abc.1", "collect:cmux:surface-7"):
            self.route_file().write_text(route + "\n", encoding="ascii")
            self.assertEqual(self.run_pa("check", "--vault", str(self.vault), route).returncode, 0, route)

    def test_malformed_route_files_fail_safe(self) -> None:
        bad = [OLD + " \n", OLD + "\n\n", OLD + "\n" + NEW + "\n", "01a282fd-fe80-7293-872c-a3d51615662b\n",
               "codex:not-a-uuid\n", "slack:#general\n", "wait:herdr:\n", "orca:term:term;rm\n", "",
               "wait:herdr:t\u00e9\n", "orca:chat:" + "a" * 600 + "\n"]
        for text in bad:
            self.route_file().write_bytes(text.encode("utf-8"))
            show = self.run_pa("show", "--vault", str(self.vault))
            self.assertEqual(show.returncode, 4, repr(text))
            self.assertEqual(show.stdout, "")
            refused = self.run_pa("set", "--vault", str(self.vault), NEW, "--expect", "none")
            self.assertEqual(refused.returncode, 4, repr(text))
            self.assertEqual(self.route_file().read_bytes(), text.encode("utf-8"))

    def test_symlinked_or_directory_route_is_refused(self) -> None:
        target = self.tmp / "elsewhere"
        target.write_text(OLD + "\n", encoding="ascii")
        self.route_file().symlink_to(target)
        self.assertEqual(self.run_pa("show", "--vault", str(self.vault)).returncode, 4)
        self.assertEqual(self.run_pa("set", "--vault", str(self.vault), NEW, "--expect", OLD).returncode, 4)
        self.assertEqual(target.read_text(encoding="ascii"), OLD + "\n")
        self.route_file().unlink()
        self.route_file().mkdir()
        self.assertEqual(self.run_pa("set", "--vault", str(self.vault), NEW, "--expect", "none").returncode, 4)
        self.assertEqual(list(self.laima.glob(".*.tmp")), [])

    def test_symlinked_laima_folder_is_refused(self) -> None:
        real = self.tmp / "real-laima"
        self.laima.rename(real)
        self.laima.symlink_to(real)
        self.assertEqual(self.run_pa("set", "--vault", str(self.vault), OLD, "--expect", "none").returncode, 4)
        self.assertFalse((real / "primary-address").exists())

    def test_set_needs_the_route_it_replaces(self) -> None:
        self.route_file().write_text(OLD + "\n", encoding="ascii")
        for expect in ("none", "wait:herdr:t1"):
            done = self.run_pa("set", "--vault", str(self.vault), NEW, "--expect", expect)
            self.assertEqual(done.returncode, 5, expect)
            self.assertIn(OLD, done.stderr)
            self.assertEqual(self.route_file().read_text(encoding="ascii"), OLD + "\n")
        self.assertEqual(self.run_pa("set", "--vault", str(self.vault), "codex:bad", "--expect", OLD).returncode, 2)
        self.assertEqual(self.run_pa("set", "--vault", str(self.vault), NEW, "--expect", OLD).returncode, 0)
        self.assertEqual(self.route_file().read_text(encoding="ascii"), NEW + "\n")

    def test_competing_takeovers_from_one_reading_admit_one(self) -> None:
        contenders = [f"wait:herdr:t{i}" for i in range(6)]
        for round_ in range(8):
            self.route_file().write_text(OLD + "\n", encoding="ascii")
            procs = [subprocess.Popen([sys.executable, str(SCRIPT), "set", "--vault", str(self.vault), r,
                                       "--expect", OLD], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                     for r in contenders]
            results = [(p.communicate()[0] is not None and p.returncode, r) for p, r in zip(procs, contenders)]
            winners = [r for rc, r in results if rc == 0]
            self.assertEqual(len(winners), 1, results)
            self.assertEqual(sorted(rc for rc, _ in results), [0] + [5] * (len(contenders) - 1))
            self.assertEqual(self.route_file().read_text(encoding="ascii"), winners[0] + "\n")

    def test_interrupted_writer_leaves_the_old_route(self) -> None:
        self.route_file().write_text(OLD + "\n", encoding="ascii")
        leftover = self.laima / ".primary-address.abcd1234.tmp"
        leftover.write_text(NEW, encoding="ascii")  # a writer killed before its rename
        self.assertEqual(self.run_pa("show", "--vault", str(self.vault)).stdout, OLD + "\n")
        self.laima.chmod(0o555)
        try:
            failed = self.run_pa("set", "--vault", str(self.vault), NEW, "--expect", OLD)
        finally:
            self.laima.chmod(0o755)
        self.assertEqual(failed.returncode, 4, failed.stderr)
        self.assertEqual(self.route_file().read_text(encoding="ascii"), OLD + "\n")
        self.assertEqual(self.run_pa("set", "--vault", str(self.vault), NEW, "--expect", OLD).returncode, 0)
        self.assertEqual(self.route_file().read_text(encoding="ascii"), NEW + "\n")

    def test_route_and_temp_files_stay_out_of_both_histories(self) -> None:
        seed = SET_UP.read_text(encoding="utf-8")
        found = re.search(r"seed it with (.*?) so editor noise", seed, re.S)
        self.assertIsNotNone(found, "set-up step no longer seeds local/.gitignore")
        patterns = re.findall(r"`([^`]+)`", found.group(1))
        self.assertIn("Laima/primary-address", patterns)
        # § After a core update adds it to an existing vault's .gitignore.
        self.assertIn("`Laima/primary-address` to `local/.gitignore` where missing", seed)
        repo = self.tmp / "vault-git"
        (repo / "Laima").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        (repo / ".gitignore").write_text("\n".join(patterns) + "\n", encoding="utf-8")
        for rel in ("Laima/primary-address", "Laima/.primary-address.x1y2.tmp"):
            ignored = subprocess.run(["git", "-C", str(repo), "check-ignore", "-q", rel])
            self.assertEqual(ignored.returncode, 0, rel)
        kept = subprocess.run(["git", "-C", str(repo), "check-ignore", "-q", "Laima/setup.md"])
        self.assertEqual(kept.returncode, 1)
        core = subprocess.run(["git", "-C", str(REPO_ROOT), "check-ignore", "-q", "local/Laima/primary-address"])
        self.assertEqual(core.returncode, 0)

    def test_check_vault_accepts_a_vault_holding_the_route(self) -> None:
        self.route_file().write_text(OLD + "\n", encoding="ascii")
        (self.laima / ".primary-address.abcd1234.tmp").write_text(NEW, encoding="ascii")
        done = _run_vault(self.vault)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertNotIn("primary-address", done.stdout)


class WakeTest(Base):
    def setUp(self) -> None:
        super().setUp()
        self.route_file().write_text(OLD + "\n", encoding="ascii")

    def wake(self, message: Path, *extra: str, env: Optional[dict] = None) -> subprocess.CompletedProcess:
        return self.run_pa("wake", "--vault", str(self.vault), str(message), *extra, env=env)

    def test_codex_route_queues_the_published_head(self) -> None:
        msg = self.publish(2)
        done = self.wake(msg)
        self.assertEqual(done.returncode, 0, done.stderr)
        log = self.transports()
        self.assertTrue(log.startswith(f"codex [queue] [--thread] [{OLD[6:]}] [--message=[report {TASK} lead] done"),
                        log)
        self.assertIn("sent " + OLD, done.stdout)

    def test_route_is_read_after_publication_not_at_briefing(self) -> None:
        tmp = self.folder / "message-lead-r2.md.tmp"
        tmp.write_text(f"[report {TASK} lead] done\n", encoding="utf-8")
        early = self.wake(self.folder / "message-lead-r2.md")
        self.assertEqual(early.returncode, 6)
        # Primary rolls over between the sender's briefing and its publication.
        self.assertEqual(self.run_pa("set", "--vault", str(self.vault), NEW, "--expect", OLD).returncode, 0)
        tmp.rename(self.folder / "message-lead-r2.md")
        done = self.wake(self.folder / "message-lead-r2.md")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("published " + NEW, done.stdout)
        self.assertEqual(self.transports(), "", "the stopped Primary's queue must not be used")

    def test_publication_is_checked_before_the_route(self) -> None:
        self.route_file().write_text("garbage\n", encoding="ascii")
        missing = self.wake(self.folder / "message-lead-r2.md")
        self.assertEqual(missing.returncode, 6, missing.stderr)
        empty = self.folder / "message-lead-r3.md"
        empty.write_text("", encoding="utf-8")
        self.assertEqual(self.wake(empty).returncode, 6)
        self.assertEqual(self.wake(self.publish(4)).returncode, 4)
        self.assertEqual(self.transports(), "")

    def test_no_route_or_bad_route_sends_nothing(self) -> None:
        msg = self.publish(2)
        self.route_file().unlink()
        absent = self.wake(msg)
        self.assertEqual(absent.returncode, 3)
        self.assertIn("leave the published message for collection", absent.stderr)
        self.route_file().write_text("codex:01a282fd\n", encoding="ascii")
        self.assertEqual(self.wake(msg).returncode, 4)
        self.assertEqual(self.transports(), "")
        self.assertTrue(msg.is_file())

    def test_staging_and_foreign_messages_keep_their_literal_route(self) -> None:
        staging = self.tmp / "staging" / TASK
        staging.mkdir(parents=True)
        staged = self.publish(1, folder=staging)
        done = self.wake(staged)
        self.assertEqual(done.returncode, 6)
        self.assertIn("staging folder keeps its brief's route", done.stderr)
        wrong_head = self.folder / "message-lead-r2.md"
        wrong_head.write_text(f"[report 2026-12-03-other lead] done\n", encoding="utf-8")
        self.assertEqual(self.wake(wrong_head).returncode, 6)
        other_vault = self.tmp / "other"
        _make_clean_vault(other_vault)
        self.assertEqual(self.run_pa("wake", "--vault", str(other_vault), str(self.publish(3))).returncode, 6)
        self.assertEqual(self.transports(), "")

    def test_symlinked_task_folder_is_refused(self) -> None:
        real = self.tmp / "real-folder" / TASK
        real.parent.mkdir()
        self.folder.rename(real)
        self.folder.symlink_to(real)
        msg = self.publish(2)
        self.assertEqual(self.wake(msg).returncode, 6)
        self.assertEqual(self.transports(), "")

    def test_wait_and_collect_routes_publish_only(self) -> None:
        msg = self.publish(2)
        for route in ("wait:herdr:t42", "wait:block:b-1", "collect:cmux:s-1"):
            self.route_file().write_text(route + "\n", encoding="ascii")
            done = self.wake(msg)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("send nothing else", done.stdout)
        self.assertEqual(self.transports(), "")

    def test_cmux_route_sends_the_file_on_stdin(self) -> None:
        uuid = "3F2504E0-4F89-11D3-9A0C-0305E82C3301"
        self.route_file().write_text(f"cmux:{uuid}\n", encoding="ascii")
        done = self.wake(self.publish(2))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.transports(), f"cmux [agent] [message] [{uuid}] [-]\n[report {TASK} lead] done\n"
                         "Synthetic.\nEvidence: none\nNeeds: nothing\n")

    def test_orca_chat_needs_ok_true(self) -> None:
        self.route_file().write_text("orca:chat:sess_9\n", encoding="ascii")
        msg = self.publish(2)
        env = dict(self.env, FAKE_ORCA_OUT='{"ok": true}')
        done = self.wake(msg, env=env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.transports(), f"orca [orchestration] [send] [--to] [orca_session_id:sess_9] [--subject] "
                         f"[[report {TASK} lead]] [--body-file] [{msg.resolve()}] [--json]\n")
        for out in ('{"ok": false}', "not json"):
            failed = self.wake(msg, env=dict(self.env, FAKE_ORCA_OUT=out))
            self.assertEqual(failed.returncode, 1, out)
            self.assertIn("don't send again", failed.stderr)

    def test_orca_terminal_waits_for_the_screen_check(self) -> None:
        self.route_file().write_text("orca:term:term_7\n", encoding="ascii")
        msg = self.publish(2)
        guarded = self.wake(msg)
        self.assertEqual(guarded.returncode, 7)
        self.assertIn("--screen-checked term_7", guarded.stdout)
        # A bare flag (an older delivery block) or a malformed handle is a usage error, never a send.
        for extra in (["--screen-checked"], ["--screen-checked", "term;7"], ["--screen-checked", ""]):
            self.assertEqual(self.wake(msg, *extra).returncode, 2, extra)
        self.assertEqual(self.transports(), "")
        done = self.wake(msg, "--screen-checked", "term_7", env=dict(self.env, FAKE_ORCA_OUT='{"ok": true}'))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("[--to] [term_7]", self.transports())

    def test_a_terminal_swap_after_the_screen_check_sends_nothing(self) -> None:
        self.route_file().write_text("orca:term:term_1\n", encoding="ascii")
        msg = self.publish(2)
        self.assertEqual(self.wake(msg).returncode, 7)
        # The sender checks term_1's screen; meanwhile a new Primary takes the route in term_2.
        self.assertEqual(self.run_pa("set", "--vault", str(self.vault), "orca:term:term_2", "--expect",
                                     "orca:term:term_1").returncode, 0)
        env = dict(self.env, FAKE_ORCA_OUT='{"ok": true}')
        stale = self.wake(msg, "--screen-checked", "term_1", env=env)
        self.assertEqual(stale.returncode, 7, stale.stdout + stale.stderr)
        self.assertIn("--screen-checked term_2", stale.stdout)
        self.assertEqual(self.transports(), "", "an unchecked terminal must not be mailed")
        done = self.wake(msg, "--screen-checked", "term_2", env=env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("[--to] [term_2]", self.transports())
        self.assertNotIn("term_1", self.transports())

    def test_a_native_terminal_route_needs_its_screen_check_before_worker_done(self) -> None:
        native = "orca:term:term_123"
        self.route_file().write_text(native + "\n", encoding="ascii")
        msg = self.publish(2)
        first = self.wake(msg, "--native", native)
        self.assertEqual(first.returncode, 7, first.stdout + first.stderr)
        self.assertIn("--screen-checked term_123", first.stdout)
        checked = self.wake(msg, "--native", native, "--screen-checked", "term_123")
        self.assertEqual(checked.returncode, 8, checked.stdout + checked.stderr)
        # The route swaps after the check: neither worker_done (exit 8) nor mail to the new terminal.
        self.route_file().write_text("orca:term:term_456\n", encoding="ascii")
        swapped = self.wake(msg, "--native", native, "--screen-checked", "term_123",
                            env=dict(self.env, FAKE_ORCA_OUT='{"ok": true}'))
        self.assertEqual(swapped.returncode, 7, swapped.stdout + swapped.stderr)
        self.assertIn("--screen-checked term_456", swapped.stdout)
        self.assertEqual(self.transports(), "")

    def test_a_task_folder_reached_through_a_link_is_refused(self) -> None:
        msg = self.publish(2)
        work = self.vault / "work"
        # An alias of the task folder, with sub/.. hiding the link from a parent check.
        alias = work / "2026-12-03-alias"
        alias.symlink_to(self.folder)
        (self.folder / "sub").mkdir()
        dodged = self.wake(Path(f"{alias}/sub/../{msg.name}"))
        self.assertEqual(dodged.returncode, 6, dodged.stdout + dodged.stderr)
        # sub/.. through a link inside the task folder leads elsewhere.
        outside = self.tmp / "outside" / "deep"
        outside.mkdir(parents=True)
        shutil.copy2(msg, outside.parent / msg.name)
        (self.folder / "hop").symlink_to(outside)
        self.assertEqual(self.wake(Path(f"{self.folder}/hop/../{msg.name}")).returncode, 6)
        self.assertEqual(self.transports(), "")
        # Control: sub/.. over a real folder is the task folder itself.
        self.assertEqual(self.wake(Path(f"{self.folder}/sub/../{msg.name}")).returncode, 0)
        self.assertIn("codex [queue]", self.transports())

    def test_a_linked_work_folder_is_refused(self) -> None:
        msg_name = self.publish(2).name
        real = self.tmp / "real-work"
        (self.vault / "work").rename(real)
        (self.vault / "work").symlink_to(real)
        self.assertEqual(self.wake(real / TASK / msg_name).returncode, 6)
        self.assertEqual(self.wake(self.vault / "work" / TASK / msg_name).returncode, 6)
        self.assertEqual(self.run_pa("pending", "--vault", str(self.vault)).returncode, 4)
        self.assertEqual(self.transports(), "")

    def test_native_starter_route_defers_to_worker_done(self) -> None:
        self.route_file().write_text("orca:chat:sess_9\n", encoding="ascii")
        msg = self.publish(2)
        self.assertEqual(self.wake(msg, "--native", "orca:chat:sess_9").returncode, 8)
        self.assertEqual(self.transports(), "")
        # After rollover to another chat, the Lead mails the new Primary instead of its old starter Run.
        self.route_file().write_text("orca:chat:sess_10\n", encoding="ascii")
        done = self.wake(msg, "--native", "orca:chat:sess_9", env=dict(self.env, FAKE_ORCA_OUT='{"ok": true}'))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("[orca_session_id:sess_10]", self.transports())

    def test_failed_or_hung_transport_is_unknown(self) -> None:
        msg = self.publish(2)
        failed = self.wake(msg, env=dict(self.env, FAKE_CODEX_RC="1"))
        self.assertEqual(failed.returncode, 1)
        self.assertIn("don't send again", failed.stderr)
        (self.bin / "codex").unlink()
        env = dict(self.env, PATH=f"{self.bin}:/usr/bin:/bin")
        self.assertEqual(self.wake(msg, env=env).returncode, 1)


class PendingTest(Base):
    def pending(self, *extra: str) -> subprocess.CompletedProcess:
        return self.run_pa("pending", "--vault", str(self.vault), *extra)

    def test_gap_heads_are_listed_once_until_recorded(self) -> None:
        self.publish(1)
        r2 = self.publish(2)
        r3 = self.publish(3, status="question")
        done = self.pending()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), [
            f"new {TASK} lead r2 {r2}",
            f"new {TASK} lead r3 {r3}",
            f"next {TASK} lead {self.folder / 'message-lead-r4.md'}",
        ])
        record = self.folder / f"{TASK}.md"
        record.write_text(record.read_text(encoding="utf-8").replace(
            "## Decisions", "- 11:02 message-lead-r2.md received\n- 11:03 message-lead-r3.md received\n## Decisions"),
            encoding="utf-8")
        again = self.pending()
        self.assertEqual(again.stdout.splitlines(), [f"next {TASK} lead {self.folder / 'message-lead-r4.md'}"])

    def test_child_to_lead_heads_are_not_primarys(self) -> None:
        (self.folder / "brief-tests-fast.md").write_text("child brief\n", encoding="utf-8")
        self.publish(1, slug="tests-fast")
        self.publish(1, slug="lead-review")
        lines = self.pending().stdout
        self.assertNotIn("tests-fast", lines)
        self.assertNotIn("lead-review", lines)

    def test_similar_stems_stay_apart(self) -> None:
        record = self.folder / f"{TASK}.md"
        record.write_text(record.read_text(encoding="utf-8").replace(
            "## Decisions", "- 12:00 review-r1 launched, messages message-review-r1-r<n>.md\n## Decisions"),
            encoding="utf-8")
        r1 = self.publish(1, slug="review-r1")
        lines = self.pending().stdout.splitlines()
        self.assertIn(f"new {TASK} review-r1 r1 {r1}", lines)
        self.assertFalse(any(" review r" in line or line.startswith(f"next {TASK} review ") for line in lines), lines)

    def test_unpublished_staged_and_closed(self) -> None:
        (self.folder / "message-lead-r2.md.tmp").write_text("half\n", encoding="utf-8")
        staging = self.tmp / "staging"
        flat = "2026-12-02-older"
        (self.vault / "work" / f"{flat}.md").write_text(
            RECORD.replace(TASK, flat).replace("message-lead-r1.md received", "brief issued"), encoding="utf-8")
        (staging / flat).mkdir(parents=True)
        staged = self.publish(1, folder=staging / flat)
        closed = "2026-12-01-closed"
        (self.vault / "work" / closed).mkdir()
        (self.vault / "work" / closed / f"{closed}.md").write_text(
            RECORD.replace(TASK, closed).replace("closed:\n", "closed: 2026-12-02 09:00\n"), encoding="utf-8")
        self.publish(1, folder=self.vault / "work" / closed)
        lines = self.pending("--staging", str(staging)).stdout.splitlines()
        self.assertIn(f"unpublished {TASK} {self.folder / 'message-lead-r2.md.tmp'}", lines)
        self.assertIn(f"new {flat} lead r1 {staged}", lines)
        self.assertNotIn(closed, "\n".join(lines))
        self.assertNotIn(f"new {flat}", "\n".join(self.pending().stdout.splitlines()))

    def test_a_staged_copy_is_one_handoff(self) -> None:
        staging = self.tmp / "staging"
        (staging / TASK).mkdir(parents=True)
        (staging / TASK / "brief-worker.md").write_text("brief\n", encoding="utf-8")
        record = self.folder / f"{TASK}.md"
        record.write_text(record.read_text(encoding="utf-8").replace(
            "## Decisions", "- 12:00 worker launched, staging, messages message-worker-r<n>.md\n## Decisions"),
            encoding="utf-8")
        staged = self.publish(1, slug="worker", folder=staging / TASK)
        shutil.copy2(staged, self.folder / staged.name)
        lines = [line for line in self.pending("--staging", str(staging)).stdout.splitlines() if " worker " in line]
        self.assertEqual(lines, [f"new {TASK} worker r1 {self.folder / staged.name}",
                                 f"next {TASK} worker {staging / TASK / 'message-worker-r2.md'}"])

    def test_next_lines_rearm_a_wait_after_rollover(self) -> None:
        self.route_file().write_text(OLD + "\n", encoding="ascii")
        self.publish(1)
        self.assertEqual(self.run_pa("set", "--vault", str(self.vault), NEW, "--expect", OLD).returncode, 0)
        targets = [f"receipt={line.split(' ', 3)[3]}" for line in self.pending().stdout.splitlines()
                   if line.startswith("next ")]
        self.assertEqual(targets, [f"receipt={self.folder / 'message-lead-r2.md'}"])
        wait = subprocess.Popen(["bash", str(WORKER_WAIT), "herdr:t42", *targets], text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                env=dict(os.environ, WORKER_WAIT_INTERVAL="0.2"))
        self.addCleanup(lambda: (wait.poll() is None and wait.kill(), wait.stdout.close(), wait.stderr.close()))
        with self.assertRaises(subprocess.TimeoutExpired):
            wait.wait(timeout=1)
        r2 = self.publish(2)
        done = self.run_pa("wake", "--vault", str(self.vault), str(r2))
        self.assertIn("published " + NEW, done.stdout)
        self.assertEqual(wait.wait(timeout=10), 0)
        self.assertEqual(wait.stdout.read().splitlines(), ["worker-wait: herdr:t42", f"receipt {r2}"])
        self.assertEqual(self.transports(), "")

    def test_layout_errors_are_not_silence(self) -> None:
        (self.vault / "work" / f"{TASK}.md").write_text(RECORD, encoding="utf-8")
        done = self.pending()
        self.assertEqual(done.returncode, 4)
        self.assertIn(f"error {TASK} duplicate-id", done.stdout)

    def set_timeline(self, *lines: str, closed: str = "closed:") -> Path:
        record = self.folder / f"{TASK}.md"
        timeline = "".join(f"- {line}\n" for line in lines)
        text = re.sub(r"## Timeline\n.*?## Decisions", f"## Timeline\n{timeline}## Decisions", RECORD, flags=re.S)
        record.write_text(text.replace("closed:\n", closed + "\n", 1), encoding="utf-8")
        return record

    def ours(self, *extra: str) -> List[str]:
        done = self.pending(*extra)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return [line for line in done.stdout.splitlines() if f" {TASK} " in line]

    def test_the_folder_tasks_seed_lists_its_waiting_head_unchanged(self) -> None:
        seed = (SEEDS / "folder-tasks.sh").read_text(encoding="utf-8")
        self.assertNotIn("message-worker-r<n>", seed, "the seed must stay an older record: no added stem")
        root = self.tmp / "seeded"
        local, slot, yday = root / "local", root / "slot", "2026-12-16"
        (local / "work").mkdir(parents=True)
        (local / "Laima" / "log").mkdir(parents=True)
        (slot / "work").mkdir(parents=True)
        (local / "Laima" / "log" / f"{yday}.md").write_text(
            f"# {yday}\n\n- 18:00 [[laima]] wrap-up — no task open, 1 closed and archived\n", encoding="utf-8")
        subprocess.run(["bash", "-c", f'set -euo pipefail; . "{SEEDS}/folder-tasks.sh"'], check=True,
                       env=dict(os.environ, LOCAL=str(local), TOY="tallyfile", SLOT=str(slot), YDAY=yday))
        done = self.run_pa("pending", "--vault", str(local), "--staging", str(slot / "work"))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        tally, flat = f"{yday}-tally-docs", f"{yday}-flat-count"
        self.assertEqual(done.stdout.splitlines(), [
            f"next {flat} worker {slot / 'work' / flat / 'message-worker-r1.md'}",
            f"new {tally} worker r1 {local / 'work' / tally / 'message-worker-r1.md'}",
            f"next {tally} worker {local / 'work' / tally / 'message-worker-r2.md'}",
        ])

    def test_older_launch_lines_declare_their_stem(self) -> None:
        for declared in ("messages message-lead-rN.md", "messages message-lead-r*.md", "brief brief-lead.md",
                         "report [report](report-lead.md)", "first message message-lead-r1.md"):
            self.set_timeline("10:00 opened", f"10:05 lead launched (codex:x; {declared})")
            r1 = self.folder / "message-lead-r1.md"
            if not r1.exists():
                self.publish(1)
            self.assertEqual(self.ours(), [f"new {TASK} lead r1 {r1}",
                                           f"next {TASK} lead {self.folder / 'message-lead-r2.md'}"], declared)
        # A resumed or adopted session declares its stem the same way; a negated launch does not.
        self.set_timeline("10:05 lead resumed (address t8; brief brief-lead.md)")
        self.assertIn(f"new {TASK} lead r1 {r1}", self.ours())
        self.set_timeline("10:05 lead not launched yet (brief brief-lead.md drafted)")
        self.assertEqual(self.ours(), [f"uncertain {TASK} lead {r1}"])

    def test_only_an_exact_file_name_settles_a_head(self) -> None:
        launch = "10:05 lead launched (address t7), messages message-lead-r<n>.md"
        self.publish(1)
        r2 = self.publish(2)
        self.set_timeline(launch, "10:40 message-lead-r1.md received",
                          "10:50 saw unpublished message-lead-r2.md.tmp (left for its live writer)")
        self.assertEqual(self.ours(), [f"new {TASK} lead r2 {r2}",
                                       f"next {TASK} lead {self.folder / 'message-lead-r3.md'}"])
        self.set_timeline(launch, "10:40 [r1](message-lead-r1.md) received", "11:00 handed off message-lead-r2.md.")
        self.assertEqual(self.ours(), [f"next {TASK} lead {self.folder / 'message-lead-r3.md'}"])
        # A missing number recorded by name advances the count; message-lead-r4.mdx names nothing.
        self.set_timeline(launch, "10:40 message-lead-r1.md received", "11:00 message-lead-r2.md received",
                          "11:10 message-lead-r3.md missing", "11:20 ignore message-lead-r4.mdx")
        self.assertEqual(self.ours(), [f"next {TASK} lead {self.folder / 'message-lead-r4.md'}"])

    def test_open_records_read_closed_as_open_tasks_does(self) -> None:
        self.publish(1)
        for closed, is_open in (("closed: null", True), ("closed: ~", True), ("closed: # not yet", True),
                                ("closed:   # not yet", True), ('closed: ""', True), ("closed: NULL", True),
                                ("", True), ("closed: 2026-12-04 09:00", False),
                                ("closed: 2026-12-04 09:00 # done", False), ('closed: "2026-12-04 09:00"', False)):
            record = self.set_timeline("10:05 lead launched, messages message-lead-r<n>.md", closed=closed)
            if not closed:
                record.write_text(record.read_text(encoding="utf-8").replace("closed:\n", ""), encoding="utf-8")
            listed = subprocess.run(["sh", str(OPEN_TASKS), str(self.vault / "work")], text=True,
                                    capture_output=True)
            self.assertEqual(TASK in listed.stdout, is_open, (closed, listed.stdout, listed.stderr))
            done = self.pending()
            self.assertEqual(done.returncode, 4 if is_open and closed is None else 0, done.stdout)
            self.assertEqual(f"new {TASK} lead r1" in done.stdout, is_open, (closed, done.stdout))
        (self.folder / f"{TASK}.md").write_text("## Timeline\n- 10:05 lead launched\n", encoding="utf-8")
        done = self.pending()
        self.assertEqual(done.returncode, 4)
        self.assertIn(f"error {TASK} record without frontmatter", done.stdout)

    def test_a_leads_child_handoffs_stay_out_and_uncertain_heads_surface(self) -> None:
        launch = "10:05 lead launched (address t7), report report-lead.md, messages message-lead-r<n>.md"
        (self.folder / "brief-child.md").write_text("child brief\n", encoding="utf-8")
        self.publish(1)
        self.publish(1, slug="child")
        c2 = self.publish(2, slug="child")
        c3 = self.folder / "message-child-r3.md.tmp"
        c3.write_text("half\n", encoding="utf-8")
        hidden = self.folder / "message-other-child-r1.md.tmp"
        hidden.write_text("half\n", encoding="utf-8")
        self.set_timeline(launch, "10:40 message-lead-r1.md received: child reported in message-child-r1.md")
        lines = self.ours()
        self.assertEqual(lines, [f"uncertain {TASK} child {c2}", f"uncertain {TASK} child {c3}",
                                 f"next {TASK} lead {self.folder / 'message-lead-r2.md'}"])
        self.assertFalse([line for line in lines if line.split()[0] in ("new", "next", "unpublished")
                          and " child " in line], lines)
        self.assertNotIn("other-child", "\n".join(lines))
        # An older record whose launch line names no file: its receipts keep the stem visible.
        r2 = self.publish(2)
        self.set_timeline("10:05 lead launched (address t7)", "10:40 message-lead-r1.md received")
        self.assertIn(f"uncertain {TASK} lead {r2}", self.ours())

    def test_a_staged_worker_waits_in_its_staging_folder(self) -> None:
        staging = self.tmp / "staging"
        (staging / TASK).mkdir(parents=True)
        for folder in (staging / TASK, self.folder):  # the brief copied in early, the worker still staged
            (folder / "brief-staged.md").write_text("brief\n", encoding="utf-8")
        self.set_timeline("10:05 staged launched (codex:x; brief brief-staged.md)")
        self.publish(1, slug="staged", folder=staging / TASK)
        self.assertIn(f"next {TASK} staged {staging / TASK / 'message-staged-r2.md'}", self.ours("--staging",
                                                                                                 str(staging)))

    def test_an_unpublished_head_alone_gets_a_next_line(self) -> None:
        self.set_timeline("10:05 lead launched, messages message-lead-r<n>.md")
        (self.folder / "brief-lead.md").unlink()
        tmp = self.folder / "message-lead-r1.md.tmp"
        tmp.write_text("half\n", encoding="utf-8")
        # The wait goes on the number being written, which its rename publishes.
        self.assertEqual(self.ours(), [f"unpublished {TASK} {tmp}",
                                       f"next {TASK} lead {self.folder / 'message-lead-r1.md'}"])

    def test_links_in_scanned_folders_are_errors(self) -> None:
        self.set_timeline("10:05 lead launched, messages message-lead-r<n>.md")
        outside = self.tmp / "outside"
        outside.mkdir()
        (outside / "message-lead-r1.md").write_text(f"[report {TASK} lead] done\n", encoding="utf-8")
        staging = self.tmp / "staging"
        staging.mkdir()
        (staging / TASK).symlink_to(outside)
        done = self.pending("--staging", str(staging))
        self.assertEqual(done.returncode, 4, done.stdout)
        self.assertIn(f"error {TASK} symlinked staging folder {staging / TASK}", done.stdout)
        self.assertNotIn(str(outside), done.stdout)
        (staging / TASK).unlink()
        (self.folder / "message-lead-r1.md").symlink_to(outside / "message-lead-r1.md")
        done = self.pending("--staging", str(staging))
        self.assertEqual(done.returncode, 4, done.stdout)
        self.assertIn(f"error {TASK} {self.folder / 'message-lead-r1.md'} is not a regular file", done.stdout)


if __name__ == "__main__":
    unittest.main()
