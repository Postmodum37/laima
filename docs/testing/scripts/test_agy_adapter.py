"""Deterministic checks for adapters/harnesses/agy.md (agy >= 1.6.1).

Verifies the Antigravity CLI harness adapter keeps the required fixed H2
structure, metadata lines, resolving relative links, and 1.6.1-current
version/flag/hook/trust-prompt facts.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from typing import Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
AGY_ADAPTER = REPO_ROOT / "adapters" / "harnesses" / "agy.md"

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


class AgyAdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = AGY_ADAPTER.read_text(encoding="utf-8")

    def test_version_checked_at_least_1_6_1(self) -> None:
        m_line = re.search(r"^Version checked:\s*(.+)$", self.text, re.MULTILINE)
        self.assertIsNotNone(m_line, "missing Version checked: header")
        assert m_line is not None
        m_ver = SEMVER_RE.search(m_line.group(1))
        self.assertIsNotNone(m_ver, f"no semver in Version checked line: {m_line.group(1)!r}")
        assert m_ver is not None
        version = tuple(int(part) for part in m_ver.groups())
        self.assertGreaterEqual(
            version,
            (1, 6, 1),
            f"adapters/harnesses/agy.md Version checked is {version}, expected >= (1, 6, 1)",
        )

    def test_fixed_harness_headings_and_metadata(self) -> None:
        h2s = re.findall(r"^##\s+(.+)$", self.text, re.MULTILINE)
        self.assertEqual(h2s, REQUIRED_H2_HEADINGS)
        for prefix in ("Version checked:", "Release notes:", "Tool guide:"):
            self.assertRegex(self.text, rf"(?m)^{re.escape(prefix)}\s+\S+")
        self.assertLess(
            len(self.text.encode("utf-8")),
            24000,
            "adapters/harnesses/agy.md must stay under agy's 24,000-byte per-file cutoff",
        )

    def test_trust_prompt_reflects_1_5_32_wait_behavior(self) -> None:
        # 1.5.32 fixed -i/--prompt-interactive so it waits for workspace trust and exits without
        # running the prompt if declined rather than running behind an unanswered trust prompt.
        norm_all = _norm(self.text)
        self.assertNotIn(
            "runs behind an unanswered trust prompt",
            norm_all,
            "stale pre-1.5.32 trust-prompt behavior still documented in agy.md",
        )
        self.assertNotRegex(
            norm_all,
            r"because\s+`?-i`?\s+runs behind it",
            "stale pre-1.5.32 Gotchas trust-prompt rationale still documented in agy.md",
        )
        launch = _norm(_section(AGY_ADAPTER, "launch-with-a-brief"))
        gotchas = _norm(_section(AGY_ADAPTER, "gotchas"))
        self.assertIn("trustedworkspaces", launch)
        self.assertRegex(launch, r"`-i`\s+waits for[^.;]*trust")
        self.assertRegex(gotchas, r"`-i`\s+waits for[^.;]*trust")

    def test_model_default_effort_and_plugin_hooks_gotcha(self) -> None:
        launch = _norm(_section(AGY_ADAPTER, "launch-with-a-brief"))
        # 1.5.31: omitting --effort with --model uses the family's saved or server-configured default.
        self.assertRegex(
            launch,
            r"without\s+`--effort`[^.;]*default",
            "Launch with a brief must document --model default effort when --effort is omitted (1.5.31+)",
        )
        # 1.6.1: Agent Plugins 1.1.0 portable hooks.json runs in local sessions (not --remote-agent)
        # and is not listed in /hooks.
        gotchas = _section(AGY_ADAPTER, "gotchas")
        self.assertIn("hooks.json", gotchas)
        self.assertIn("--remote-agent", gotchas)
        self.assertIn("/hooks", gotchas)

    def test_relative_links_and_anchors_resolve(self) -> None:
        links = LINK_RE.findall(self.text)
        self.assertTrue(links, "expected relative links in adapters/harnesses/agy.md")
        for target in links:
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            rel_path, _, anchor = target.partition("#")
            dest = (AGY_ADAPTER.parent / rel_path).resolve() if rel_path else AGY_ADAPTER
            with self.subTest(target=target):
                self.assertTrue(dest.is_file(), f"broken link target: {target}")
                if anchor:
                    self.assertIn(anchor, _headings(dest), f"missing anchor #{anchor} in {dest.name}")


if __name__ == "__main__":
    unittest.main()
