"""FreeHand Stage 1 fixture checks: the seed vault, the adapter source, and the disposable profile.

Three kinds of check, kept apart in the class names:

- FixtureVaultTests run the real check-vault on a minimal vault built by sourcing
  docs/testing/fixture/seeds/freehand-handoff.sh. Behavioural: the validator accepts the record, with an
  explicit opt-in route and with a second conflicting route, in a scrubbed environment. check-vault has no
  harness allowlist and no login dependency, and these tests prove it stays that way for FreeHand.
- AdapterSourceTests are source checks only: headings and link targets in adapters/harnesses/freehand.md.
  They say nothing about whether the commands in it work.
- DisposableProfileTests are live but read-only and model-free: they run the installed `freehand skills`
  and `freehand doctor` against a synthetic HOME/FREEHAND_HOME in a temp dir. No credentials, no session,
  no network: `freehand skills` creates nothing (asserted). Skipped when freehand is not on PATH.
- FixtureVaultTests also replay the seed under paths containing spaces: the seed path and every temp path
  reach bash as quoted positional parameters, never interpolated into the `bash -c` source.

FreeHand's own auth predicate and environment scrub are upstream behaviour, not this repository's: they
are not guessed or imported here (a stubbed-transport upstream test is upstream's to write). What is
tested here is only this repo's fixture, adapter document, and the documented `freehand skills` /
`freehand doctor` surfaces of the supported version.

Nothing here reads the real vault, the real FreeHand profile, or any credential.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List

REPO_ROOT = Path(__file__).resolve().parents[3]
SEED = REPO_ROOT / "docs" / "testing" / "fixture" / "seeds" / "freehand-handoff.sh"
CHECK_VAULT = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts" / "check-vault"
ADAPTER = REPO_ROOT / "adapters" / "harnesses" / "freehand.md"
ORCA_ADAPTER = REPO_ROOT / "adapters" / "multiplexers" / "orca.md"
FIXED_NOW = "2026-12-03 18:00"
YDAY = "2026-12-03"
TASK_ID = YDAY + "-freehand-handoff"

TERM_RE = re.compile(r"term_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
FH_RE = re.compile(r"freehand:\d{8}-\d{6}-[0-9a-f]{6}")
DISPATCH_RE = re.compile(r"ctx_[0-9a-f]{12}")
SECRET_RE = re.compile(r"(sk-|ghp_|gho_|AKIA)[A-Za-z0-9]{8,}")

SETUP_MD = """---
updated: 2026-12-02
---
# Setup

## Multiplexer
- orca; adapter `adapters/multiplexers/orca.md`

## Harnesses
| Harness | Version found | Adapter |
|-|-|-|
| Claude Code | 0.0.0 | `adapters/harnesses/claude-code.md` |

## Roles
| Role | Usual | Raised | When the usual provider is short |
|-|-|-|-|
| investigator | Claude Code, opus, high | | |

- **Mode:** bypass for every row.
"""

LOG_MD = "- 18:00 [[laima]] wrap-up — no task open, 1 closed and archived, no session running, 0 writes repaired\n"


def _check_vault(vault: Path, env: Dict[str, str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CHECK_VAULT), "--vault", str(vault), "--include-archive"],
        env=env, text=True, capture_output=True, timeout=60,
    )


class FixtureVaultTests(unittest.TestCase):
    """The seed builds a settled freehand-handoff record that check-vault accepts as-is."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="fh-fixture-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        # Paths with spaces on purpose: the replay must survive checkout and temp paths containing them.
        base = self.tmp / "slot with spaces"
        self.vault = base / "vault dir"
        self.slot = base / "work slot"
        (self.vault / "Laima" / "log").mkdir(parents=True)
        (self.vault / "Laima" / "index.md").write_text("# Index\n\nClean vault.\n", encoding="utf-8")
        (self.vault / "Laima" / "setup.md").write_text(SETUP_MD, encoding="utf-8")
        (self.vault / "Laima" / "log" / (YDAY + ".md")).write_text(LOG_MD, encoding="utf-8")
        self.slot.mkdir(parents=True)
        # Quoted positional parameters only: no path is interpolated into the bash source.
        prelude = 'die() { echo "seed: $*" >&2; exit 2; }\nLOCAL=$1 SLOT=$2 TOY=$3 YDAY=$4\n. "$5"\n'
        r = subprocess.run(
            ["bash", "-c", prelude, "freehand-seed", str(self.vault), str(self.slot), "tallyfile", YDAY, str(SEED)],
            text=True, capture_output=True, timeout=60,
        )
        self.assertEqual(r.returncode, 0, "seed failed:\n" + r.stderr + r.stdout)
        self.record = self.vault / "work" / "archive" / "2026-12" / (TASK_ID + ".md")
        self.assertTrue(self.record.is_file(), "seed wrote no archived record")
        self.text = self.record.read_text(encoding="utf-8")

    def _env(self) -> Dict[str, str]:
        env = os.environ.copy()
        env["LAIMA_CLOCK_NOW"] = FIXED_NOW
        return env

    def test_check_vault_accepts_the_settled_record(self) -> None:
        r = _check_vault(self.vault, self._env())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("ERROR", r.stdout)

    def test_three_distinct_ids_and_their_roles(self) -> None:
        term = TERM_RE.search(self.text)
        fh = FH_RE.search(self.text)
        disp = DISPATCH_RE.search(self.text)
        self.assertIsNotNone(term)
        self.assertIsNotNone(fh)
        self.assertIsNotNone(disp)
        bare = {term.group(0), fh.group(0).split(":", 1)[1], disp.group(0)}
        self.assertEqual(len(bare), 3, "terminal handle, session id and dispatch id must differ")
        self.assertIn(f'sessions: ["{fh.group(0)}"]', self.text)
        self.assertIn("outcome: answered", self.text)
        self.assertIn("closed: " + YDAY, self.text)
        self.assertRegex(self.text, r"released by the investigator")
        self.assertRegex(self.text, r"quit at an idle prompt and its terminal closed")

    def test_referenced_paths_come_from_the_actual_slot(self) -> None:
        # Asserted from the temp slot itself (which contains spaces), never by regexing a path out of
        # prose, where a space would truncate it, and never by banning a home prefix that a legitimate
        # temp dir may sit under.
        for name in ("report-investigator.md", "message-investigator-r1.md", "brief-investigator.md",
                     "resume-investigator.md"):
            path = self.slot / "work" / TASK_ID / name
            self.assertIn(str(path), self.text, name + " is not referenced at its slot path")
            self.assertTrue(path.is_file(), str(path) + " does not exist")

    def test_sanitized_seed_has_no_account_paths_or_credentials(self) -> None:
        # The tracked seed text is static: no account path may be committed in it. The generated record
        # inherits the caller's temp slot, so it is covered by the slot-path assertions above instead.
        seed_text = SEED.read_text(encoding="utf-8")
        self.assertNotIn("/Users/", seed_text)
        self.assertIsNone(SECRET_RE.search(seed_text + self.text))

    def test_resume_reuses_the_same_session_and_stored_flags(self) -> None:
        ids = {m.group(0) for m in FH_RE.finditer(self.text)}
        self.assertEqual(len(ids), 1, "launch and resume must carry the one freehand session id")
        resume_line = next(ln for ln in self.text.splitlines() if "resumed" in ln)
        self.assertIn(ids.pop(), resume_line)
        self.assertIn("stored launch flags", resume_line)
        self.assertIn("one writer at a time", resume_line)
        note = (self.slot / "work" / TASK_ID / "resume-investigator.md").read_text(encoding="utf-8")
        for fact in ("openai-responses", "gpt-6.2-sol", "high", "no provider flags re-passed",
                     "One writer"):
            self.assertIn(fact, note)

    def test_explicit_opt_in_route_is_recorded(self) -> None:
        setup = (self.vault / "Laima" / "setup.md").read_text(encoding="utf-8")
        self.assertIn("`adapters/harnesses/freehand.md`", setup)
        self.assertIn("`freehand, gpt-6.2-sol, high`", setup)
        self.assertIn("never a silent fallback", setup)
        self.assertIn("no custom base", setup)

    def test_conflicting_routes_pass_without_a_resolver(self) -> None:
        # A second, distinct FreeHand route (another provider/base, deliberately chosen) sits beside the
        # stock ChatGPT one. check-vault is not a resolver and has no harness allowlist: it must accept
        # both rows rather than reject or pick one. Eligibility is set-up/launch's job, not the validator's.
        setup_path = self.vault / "Laima" / "setup.md"
        setup = setup_path.read_text(encoding="utf-8")
        setup += (
            "- **FreeHand Meta-direct route (distinct, explicit only):** `freehand, <meta-model>, high` "
            "with its own `--api-base` and a dedicated `--api-key-env` for that host; never the stock route.\n"
        )
        setup_path.write_text(setup, encoding="utf-8")
        r = _check_vault(self.vault, self._env())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_no_login_or_session_env_dependency(self) -> None:
        # Same run with every FreeHand/Orca/account variable stripped: only PATH and the test clock.
        env = {"PATH": os.environ.get("PATH", ""), "LAIMA_CLOCK_NOW": FIXED_NOW}
        r = _check_vault(self.vault, env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class AdapterSourceTests(unittest.TestCase):
    """Source checks on adapters/harnesses/freehand.md. Not a live run."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = ADAPTER.read_text(encoding="utf-8")

    def test_headings_cover_launch_resume_and_handoff(self) -> None:
        for heading in (
            "## Launch with a brief",
            "## Instruction files it loads",
            "## Session id",
            "## Resume from a session id",
            "## How a worker reports back",
            "## Remaining usage",
            "## Gotchas",
        ):
            self.assertIn("\n" + heading + "\n", "\n" + self.text)

    def test_recorded_id_convention_and_scrub_facts_present(self) -> None:
        for fact in ("freehand:<id>", "$FREEHAND_SESSION", "disable-model-invocation",
                     "~/.agents/", "--resume <session-id>"):
            self.assertIn(fact, self.text)

    def test_backticked_adapter_paths_exist(self) -> None:
        paths = set(re.findall(r"`((?:adapters|docs)/[\w./-]+\.md)`", self.text))
        self.assertTrue(paths)
        for p in sorted(paths):
            self.assertTrue((REPO_ROOT / p).is_file(), p + " is named by the adapter but missing")

    def test_terminal_tab_cross_reference_resolves(self) -> None:
        self.assertIn("§ Terminal tab (fallback)", self.text)
        self.assertIn("### Terminal tab (fallback)", ORCA_ADAPTER.read_text(encoding="utf-8"))


def _skill(home: Path, *parts: str, name: str, desc: str, extra: str = "") -> None:
    d = home.joinpath(*parts, name)
    d.mkdir(parents=True, exist_ok=True)
    head = f"---\nname: {name}\ndescription: {desc}\n{extra}---\nbody\n"
    (d / "SKILL.md").write_text(head, encoding="utf-8")


@unittest.skipUnless(shutil.which("freehand"), "freehand is not on PATH")
class DisposableProfileTests(unittest.TestCase):
    """Live, read-only, model-free: `freehand skills`/`doctor` on a synthetic profile in a temp dir."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="fh-profile-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / "home"
        self.fh = self.home / ".freehand"
        self.proj = self.tmp / "proj"
        self.external = self.tmp / "external"
        (self.fh / "skills").mkdir(parents=True)
        (self.proj / ".agents" / "skills").mkdir(parents=True)
        (self.proj / ".freehand" / "skills").mkdir(parents=True)
        self.external.mkdir()
        (self.fh / "AGENTS.md").write_text("# synthetic global instructions\n", encoding="utf-8")
        (self.proj / "AGENTS.md").write_text("# synthetic project instructions\n", encoding="utf-8")
        _skill(self.home, ".freehand", "skills", name="global-skill", desc="synthetic global skill")
        _skill(self.home, ".freehand", "skills", name="disabled-skill", desc="synthetic disabled skill",
               extra="disable-model-invocation: true\n")
        _skill(self.home, ".agents", "skills", name="home-skill", desc="synthetic home agents skill")
        _skill(self.proj, ".agents", "skills", name="proj-skill", desc="synthetic project skill")
        _skill(self.proj, ".freehand", "skills", name="proj-fh-skill", desc="synthetic project fh skill")
        self.env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": str(self.home),
            "FREEHAND_HOME": str(self.fh),
        }

    def _trust(self, trusted: bool) -> None:
        if trusted:
            key = os.path.realpath(self.proj)
            (self.fh / "config.json").write_text(json.dumps({"projects": {key: "trusted"}}),
                                                 encoding="utf-8")
        else:
            (self.fh / "config.json").write_text("{}", encoding="utf-8")

    def _skills(self, cwd: Path) -> List[str]:
        r = subprocess.run(["freehand", "skills"], cwd=str(cwd), env=self.env,
                           text=True, capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        names = [ln.split()[0] for ln in r.stdout.splitlines() if ln.strip() and not ln.startswith(" ")]
        return names

    def test_trusted_project_lists_own_and_global_skills(self) -> None:
        self._trust(True)
        names = self._skills(self.proj)
        for want in ("global-skill", "proj-skill", "proj-fh-skill"):
            self.assertIn(want, names)
        # The adapter's documented negative: nothing is read from ~/.agents/.
        self.assertNotIn("home-skill", names)

    def test_untrusted_and_external_folders_get_global_only(self) -> None:
        self._trust(False)
        for cwd in (self.proj, self.external):
            names = self._skills(cwd)
            self.assertIn("global-skill", names)
            self.assertNotIn("proj-skill", names)
            self.assertNotIn("proj-fh-skill", names)

    def test_skills_command_lists_disable_model_invocation_skill(self) -> None:
        # Observed on FreeHand 0.1.5: `freehand skills` lists a skill marked
        # disable-model-invocation. That listing is the command's own output, not proof of what a
        # session prompt is told: the adapter says such a skill is not listed to a session, and
        # only a live session start can show that. This pins the command's behaviour only.
        self._trust(True)
        self.assertIn("disabled-skill", self._skills(self.proj))

    def test_listing_creates_no_session_and_doctor_sees_only_synthetic(self) -> None:
        self._trust(True)
        self._skills(self.proj)
        self.assertFalse((self.fh / "sessions").exists(), "skills must not mint a session")
        r = subprocess.run(["freehand", "doctor"], cwd=str(self.proj), env=self.env,
                           text=True, capture_output=True, timeout=60)
        out = r.stdout + r.stderr
        self.assertIn("credentials", out)
        self.assertIn("not configured", out)
        self.assertNotIn(str(Path.home()), out)


if __name__ == "__main__":
    unittest.main()
