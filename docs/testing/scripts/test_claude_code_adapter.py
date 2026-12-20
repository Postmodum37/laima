"""Deterministic checks for adapters/harnesses/claude-code.md (Claude Code >= 2.1.353).

Verifies the Claude Code harness adapter keeps the required fixed H2 structure,
metadata lines, resolving relative links, and 2.1.353-current version,
CLAUDE_CONFIG_DIR, trust-dialog, sleep-backgrounding, and settings-precedence facts.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from typing import Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
CLAUDE_ADAPTER = REPO_ROOT / "adapters" / "harnesses" / "claude-code.md"

REQUIRED_H2_HEADINGS = [
    "Launch with a brief",
    "Instruction files it loads",
    "Session id",
    "Resume from a session id",
    "Transcripts",
    "How a worker reports back",
    "Remaining usage",
    "Gotchas",
]

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
SEMVER_RE = re.compile(r"\b(\d+)\.(\d+)\.(\d+)\b")


def _slug(heading: str) -> str:
    text = re.sub(r"`", "", heading.strip().lower())
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def _headings(path: Path) -> Dict[str, Tuple[int, int]]:
    found: Dict[str, Tuple[int, int]] = {}
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            found[_slug(m.group(2))] = (idx, len(m.group(1)))
    return found


def _section(path: Path, anchor: str) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    start, level = _headings(path)[anchor]
    body: List[str] = []
    for line in lines[start + 1 :]:
        m = re.match(r"^(#{1,6})\s", line)
        if m and len(m.group(1)) <= level:
            break
        body.append(line)
    return "\n".join(body)


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


class ClaudeCodeAdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = CLAUDE_ADAPTER.read_text(encoding="utf-8")

    def test_version_checked_at_least_2_1_353(self) -> None:
        m_line = re.search(r"^Version checked:\s*(.+)$", self.text, re.MULTILINE)
        self.assertIsNotNone(m_line, "missing Version checked: header")
        assert m_line is not None
        m_ver = SEMVER_RE.search(m_line.group(1))
        self.assertIsNotNone(m_ver, f"no semver in Version checked line: {m_line.group(1)!r}")
        assert m_ver is not None
        version = tuple(int(part) for part in m_ver.groups())
        self.assertGreaterEqual(
            version,
            (2, 1, 353),
            f"adapters/harnesses/claude-code.md Version checked is {version}, expected >= (2, 1, 353)",
        )

    def test_fixed_harness_headings_and_metadata(self) -> None:
        h2s = re.findall(r"^##\s+(.+)$", self.text, re.MULTILINE)
        self.assertEqual(h2s, REQUIRED_H2_HEADINGS)
        for prefix in ("Version checked:", "Release notes:", "Tool guide:"):
            self.assertRegex(self.text, rf"(?m)^{re.escape(prefix)}\s+\S+")
        self.assertLess(
            len(self.text.encode("utf-8")),
            24000,
            "adapters/harnesses/claude-code.md must stay under agy's 24,000-byte per-file cutoff",
        )

    def test_trust_dialog_reflects_2_1_353_simplification(self) -> None:
        # 2.1.353 changed the folder trust dialog to show only the folder/repository,
        # one warning, and a docs link instead of listing rules, hooks, and settings files.
        gotchas = _norm(_section(CLAUDE_ADAPTER, "gotchas"))
        self.assertNotIn(
            "warns where the folder's hooks are declared",
            gotchas,
            "stale pre-2.1.353 trust-dialog hooks list behavior still documented in claude-code.md",
        )
        self.assertRegex(
            gotchas,
            r"shows only the folder or repository[^.]*docs link",
            "Gotchas must document 2.1.353 simplified trust dialog (folder/repo, warning, docs link)",
        )

    def test_long_sleep_reflects_2_1_349_background_behavior(self) -> None:
        # 2.1.349 changed commands with a long sleep to run instead of being blocked,
        # moving to the background at their timeout or when a message arrives.
        gotchas = _norm(_section(CLAUDE_ADAPTER, "gotchas"))
        self.assertNotIn(
            "is refused in the foreground",
            gotchas,
            "stale pre-2.1.349 foreground sleep refusal still documented in claude-code.md",
        )
        self.assertRegex(
            gotchas,
            r"long\s+`sleep`[^.]*background",
            "Gotchas must document 2.1.349+ long sleep backgrounding behavior",
        )
        self.assertIn(
            "`launch` step 7",
            gotchas,
            "Gotchas must keep the Laima launch step 7 rule for report/event waits",
        )

    def test_disable_all_hooks_precedence_reflects_2_1_353(self) -> None:
        # 2.1.353 changed disableAllHooks, disableSkillShellExecution, and
        # "skipWebFetchPreflight": false in user settings to win over .claude/settings.json
        # (but not over .claude/settings.local.json).
        gotchas = _norm(_section(CLAUDE_ADAPTER, "gotchas"))
        self.assertIn("`disableallhooks`", gotchas)
        self.assertIn("`disableskillshellexecution`", gotchas)
        self.assertIn("skipwebfetchpreflight", gotchas)
        self.assertRegex(
            gotchas,
            r"`disableallhooks`[^.;]*user settings\s+win over\s+`\.claude/settings\.json`[^.;]*not over\s+`\.claude/settings\.local\.json`",
            "Gotchas must document 2.1.353 user-over-project precedence for disableAllHooks",
        )

    def test_claude_config_dir_isolation_reflects_2_1_347(self) -> None:
        # 2.1.347 breaking change: setting CLAUDE_CONFIG_DIR stops loading ~/.claude
        # instructions unless imported or linked.
        instructions = _norm(_section(CLAUDE_ADAPTER, "instruction-files-it-loads"))
        self.assertIn("`claude_config_dir`", instructions)
        self.assertRegex(
            instructions,
            r"`claude_config_dir`[^.;]*`~/\.claude`\s+instructions\s+stop\s+loading",
            "Instruction files it loads must document 2.1.347 CLAUDE_CONFIG_DIR isolation",
        )

    def test_relative_links_and_anchors_resolve(self) -> None:
        for target in LINK_RE.findall(self.text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            rel_path, _, anchor = target.partition("#")
            dest = (CLAUDE_ADAPTER.parent / rel_path).resolve() if rel_path else CLAUDE_ADAPTER
            with self.subTest(target=target):
                self.assertTrue(dest.is_file(), f"broken link target: {target}")
                if anchor:
                    self.assertIn(anchor, _headings(dest), f"missing anchor #{anchor} in {dest.name}")


if __name__ == "__main__":
    unittest.main()
