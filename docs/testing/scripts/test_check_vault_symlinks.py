"""check-vault follows no symbolic link inside the vault, in any mode.

Each case replaces one vault entry by a link to a twin outside the vault that holds a canary. check-vault then runs
under an audit hook that records every file it opens and every folder it lists. A pass needs three things: no
recorded path resolves outside the vault's own files, the canary never reaches the output, and every mode whose
scan covers the entry says so and fails.
"""

from __future__ import annotations

import contextlib
import io
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_check_vault import FIXED_NOW, SCRIPT, _make_clean_vault  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[3]
CANARY = "CANARY-7f3a"
FOLDER = "2026-12-03-folder"

# Runs check-vault in this interpreter (runpy, fresh globals per run) with
# every open and folder listing written to a log. The audit hook is
# installed once per process; it records only while a traced() run holds
# the log cell, and ignores everything else. The logged path keeps ".."
# as given, joined onto the current directory.
_AUDIT_LOG: List = [None]
_AUDIT_INSTALLED = False


def _audit_hook(event, args) -> None:
    fh = _AUDIT_LOG[0]
    if fh is None or event not in ("open", "os.listdir", "os.scandir"):
        return
    try:
        if args and isinstance(args[0], (str, bytes, os.PathLike)):
            fh.write(event + "\t" + os.path.join(os.getcwd(), os.fsdecode(args[0])) + "\n")
            fh.flush()
    except Exception:
        pass

MODES: Dict[str, Tuple[str, ...]] = {
    "plain": (),
    "archive": ("--include-archive",),
    "reconcile": ("--reconcile",),
    "all-logs": ("--all-logs",),
    "structure": ("--structure", "--include-archive"),
}
EVERY = tuple(MODES)
ARCHIVE = ("archive", "reconcile", "structure")
LAIMA = ("plain", "archive", "reconcile", "all-logs", "structure")
# Vault entry to replace by a link, and the modes whose scan covers it and so must name it and fail.
CASES: Dict[str, Sequence[str]] = {
    "Laima": EVERY,
    "work": EVERY,
    "Laima/index.md": LAIMA,
    "Laima/setup.md": LAIMA,
    "Laima/log": LAIMA,
    "Laima/log/2026-12-03.md": LAIMA,
    "Laima/user.md": ("structure",),
    "work/2026-12-02-parked.md": EVERY,
    f"work/{FOLDER}": EVERY,
    f"work/{FOLDER}/{FOLDER}.md": EVERY,
    "work/archive": ARCHIVE,
    "work/archive/2026-11": ARCHIVE,
    "work/archive/2026-11/2026-11-29-done.md": ARCHIVE,
}
# Entries only --structure visits: it lists each as a link and reads nothing behind it.
LISTED = ("Laima/projects", "Laima/projects/demo.md", "Laima/knowledge/lesson.md", f"work/{FOLDER}/message-work-r1.md")


def make_vault(root: Path) -> Path:
    vault = root / "vault"
    vault.mkdir()
    _make_clean_vault(vault)
    for name in ("setup", "user"):
        shutil.copy(REPO_ROOT / "templates" / f"{name}.md", vault / "Laima" / f"{name}.md")
    for rel, text in (("Laima/projects/demo.md", "---\nproject: demo\n---\n"), ("Laima/knowledge/lesson.md", "x\n")):
        (vault / rel).parent.mkdir(parents=True, exist_ok=True)
        (vault / rel).write_text(text, encoding="utf-8")
    folder = vault / "work" / FOLDER
    folder.mkdir()
    record = (vault / "work/2026-12-01-later.md").read_text(encoding="utf-8").replace("2026-12-01-later", FOLDER)
    (folder / f"{FOLDER}.md").write_text(record, encoding="utf-8")
    (folder / "message-work-r1.md").write_text(f"[report {FOLDER} work] done\n", encoding="utf-8")
    return vault


def link_out(vault: Path, outside: Path, rel: str) -> None:
    """Move the entry outside the vault, give the twin a canary and leave a link in its place."""
    twin = outside / rel
    twin.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(vault / rel), str(twin))
    if twin.is_dir():
        (twin / f"{CANARY}-name.md").write_text(f"- 12:xx {CANARY}-text\n", encoding="utf-8")
    else:
        with open(twin, "a", encoding="utf-8") as handle:
            handle.write(f"\n- 12:xx {CANARY}-text\n")
    os.symlink(twin, vault / rel)


def traced(root: Path, script: Path, *args: str, cwd: Optional[Path] = None) -> Tuple[subprocess.CompletedProcess, List[str]]:
    """A script's result and the paths it opened or listed that resolve into the folder outside the vault."""
    global _AUDIT_INSTALLED
    log = root / "audit.log"
    log.write_text("", encoding="utf-8")
    if not _AUDIT_INSTALLED:
        sys.addaudithook(_audit_hook)
        _AUDIT_INSTALLED = True
    out, err = io.StringIO(), io.StringIO()
    old_argv, old_cwd = sys.argv, os.getcwd()
    fh = log.open("a", encoding="utf-8")  # cell still None: this open is not logged
    rc = 0
    try:
        sys.argv = [str(script), *args]
        if cwd is not None:
            os.chdir(cwd)
        with patch.dict(os.environ, {"LAIMA_CLOCK_NOW": FIXED_NOW}):
            _AUDIT_LOG[0] = fh
            try:
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    runpy.run_path(str(script), run_name="__main__")
            except SystemExit as exc:
                rc = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
                if isinstance(exc.code, str):
                    err.write(exc.code + "\n")
            finally:
                _AUDIT_LOG[0] = None
    finally:
        _AUDIT_LOG[0] = None
        fh.close()
        sys.argv = old_argv
        os.chdir(old_cwd)
    done = subprocess.CompletedProcess([str(script), *args], rc, out.getvalue(), err.getvalue())
    outside = os.path.realpath(root / "outside")
    touched = []
    for line in log.read_text(encoding="utf-8").splitlines():
        event, path = line.split("\t", 1)
        if os.path.realpath(path) == outside or os.path.realpath(path).startswith(outside + os.sep):
            touched.append(f"{event} {os.path.relpath(path, os.path.dirname(outside))}")
    return done, touched


class SymlinkTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(os.path.realpath(self._tmp.name))
        self.vault = make_vault(self.root)
        self.outside = self.root / "outside"
        self.outside.mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def check_vault(self, *args: str) -> Tuple[subprocess.CompletedProcess, List[str]]:
        return traced(self.root, SCRIPT, "--vault", str(self.vault), "--roles-dir", str(REPO_ROOT / "roles"), *args)

    def run_modes(self, rel: str, modes: Dict[str, Tuple[str, ...]]) -> Dict[str, subprocess.CompletedProcess]:
        results = {}
        for mode, args in modes.items():
            done, touched = self.check_vault(*args)
            text = done.stdout + done.stderr
            self.assertEqual(touched, [], f"{rel}, {mode}: read or listed outside the vault\n{text}")
            self.assertNotIn(CANARY, text, f"{rel}, {mode}: the canary reached the output")
            self.assertNotIn("Traceback", text, f"{rel}, {mode}")
            results[mode] = done
        return results

    def test_the_fixture_is_clean_and_the_tracer_sees_a_read_and_a_listing_through_a_link(self) -> None:
        for mode, args in MODES.items():
            done, touched = self.check_vault(*args)
            self.assertEqual((done.returncode, touched), (0, []), f"{mode}\n{done.stdout}{done.stderr}")
        # The control: a script that does follow links is caught, by read and by listing.
        link_out(self.vault, self.outside, "Laima/index.md")
        link_out(self.vault, self.outside, "Laima/log")
        follower = self.root / "follower.py"
        follower.write_text("import os, sys\nopen(sys.argv[1]).read()\nos.listdir(sys.argv[2])\n", encoding="utf-8")
        _, touched = traced(self.root, follower, str(self.vault / "Laima/index.md"), str(self.vault / "Laima/log"))
        self.assertEqual(touched, ["open vault/Laima/index.md", "os.listdir vault/Laima/log"])

    def test_no_mode_follows_a_link_in_its_scan_and_each_says_so(self) -> None:
        for rel, failing in CASES.items():
            with self.subTest(entry=rel):
                self.tearDown()
                self.setUp()
                link_out(self.vault, self.outside, rel)
                for mode, done in self.run_modes(rel, MODES).items():
                    text = done.stdout + done.stderr
                    if mode in failing:
                        self.assertNotEqual(done.returncode, 0, f"{rel}, {mode}: passed over a link\n{text}")
                        self.assertIn(rel.split("/")[-1], text, f"{rel}, {mode}: the link is not named\n{text}")

    def test_structure_lists_links_it_does_not_scan(self) -> None:
        for rel in LISTED:
            with self.subTest(entry=rel):
                self.tearDown()
                self.setUp()
                link_out(self.vault, self.outside, rel)
                results = self.run_modes(rel, MODES)
                self.assertIn(f"symlink — 1 symbolic links, not followed or read: {rel}", results["structure"].stdout)

    def test_a_linked_record_named_on_the_command_line_is_refused(self) -> None:
        rel = "work/2026-12-02-parked.md"
        link_out(self.vault, self.outside, rel)
        for args in (("--record", str(self.vault / rel)), ("--vault", str(self.vault), "--record", str(self.vault / rel))):
            done, touched = traced(self.root, SCRIPT, *args)
            self.assertEqual(touched, [], done.stdout + done.stderr)
            self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertNotIn(CANARY, done.stdout + done.stderr)

    def test_a_record_behind_a_linked_folder_is_refused_however_it_is_named(self) -> None:
        flat, parked = "work/archive/2026-11/2026-11-29-done.md", "work/2026-12-02-parked.md"
        for link, record in (
            (f"work/{FOLDER}", f"work/{FOLDER}/{FOLDER}.md"),  # the task folder
            ("work/archive/2026-11", flat),  # an archive month
            ("work/archive", flat),
            ("work", parked),
            ("Laima/knowledge", "Laima/knowledge/lesson.md"),  # no record's place, but inside the vault all the same
            (f"work/{FOLDER}", f"work/{FOLDER}/../2026-12-02-parked.md"),  # ".." resolves from the link's target
            (f"work/{FOLDER}", f"work/{FOLDER}/fixture/work/2026-12-02-parked.md"),  # a vault kept inside a task
        ):
            with self.subTest(link=link, record=record):
                self.tearDown()
                self.setUp()
                shutil.copy(self.vault / parked, self.outside / "twin.md")
                for name in ("Laima", "work"):
                    (self.vault / "work" / FOLDER / "fixture" / name).mkdir(parents=True)
                shutil.copy(self.vault / parked, self.vault / "work" / FOLDER / "fixture" / parked)
                link_out(self.vault, self.outside, link)
                if ".." in record:
                    shutil.move(str(self.outside / "twin.md"), str(self.outside / parked))
                named = str(self.vault / record)
                runs = {
                    "with --vault": traced(self.root, SCRIPT, "--vault", str(self.vault), "--record", named),
                    "without --vault": traced(self.root, SCRIPT, "--record", named),
                    "relative": traced(self.root, SCRIPT, "--record", f"vault/{record}", cwd=self.root),
                }
                for how, (done, touched) in runs.items():
                    text = done.stdout + done.stderr
                    self.assertEqual(touched, [], f"{how}: read outside the vault\n{text}")
                    self.assertEqual(done.returncode, 2, f"{how}\n{text}")
                    self.assertIn("symbolic link", done.stderr)
                    self.assertNotIn(CANARY, text)

    def test_records_on_ordinary_paths_are_still_read(self) -> None:
        records = (f"work/{FOLDER}/{FOLDER}.md", "work/2026-12-02-parked.md", "work/archive/2026-11/2026-11-29-done.md")
        # Three ways to the same vault whose links are not the vault's own: the temporary folder as the system
        # names it (behind /var on macOS), a link above the vault, and the vault's root as a link, as a local/
        # that points at a notes folder elsewhere.
        above = self.root.parent / (self.root.name + "-via")
        os.symlink(self.root, above)
        self.addCleanup(os.unlink, above)
        os.symlink(self.vault, self.root / "local")
        ways = {"real": self.vault, "system": Path(self._tmp.name) / "vault", "link above": above / "vault",
                "linked root": self.root / "local"}
        for way, vault in ways.items():
            for rel in records:
                runs = {
                    "with --vault": traced(self.root, SCRIPT, "--vault", str(vault), "--record", str(vault / rel)),
                    "without --vault": traced(self.root, SCRIPT, "--record", str(vault / rel)),
                    "other spelling of --vault": traced(self.root, SCRIPT, "--vault", str(self.vault), "--record", str(vault / rel)),
                    "relative": traced(self.root, SCRIPT, "--record", f"{vault.name}/{rel}", cwd=vault.parent),
                }
                for how, (done, _) in runs.items():
                    with self.subTest(way=way, record=rel, how=how):
                        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                        self.assertIn("OK (0 errors", done.stdout)
        # Outside any vault a linked folder is the user's own, even one named work: read as before.
        for name in ("loose", "work"):
            notes = self.outside / name
            notes.mkdir()
            shutil.copy(self.vault / "work/2026-12-02-parked.md", notes / "2026-12-02-parked.md")
            (self.root / "desk").mkdir(exist_ok=True)
            os.symlink(notes, self.root / "desk" / name)
            done, _ = traced(self.root, SCRIPT, "--record", str(self.root / "desk" / name / "2026-12-02-parked.md"))
            self.assertEqual(done.returncode, 0, name + done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
