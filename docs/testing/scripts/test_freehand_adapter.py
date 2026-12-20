"""Deterministic checks for adapters/harnesses/freehand.md (FreeHand >= 0.1.6).

Verifies the FreeHand harness adapter keeps the required fixed H2 structure,
metadata lines, resolving repository path/link references, and 0.1.6-current
version, custom api_base/key/redirect, max_cost_usd unknown-spending,
Anthropic cache_keepalive_s, and HTTP MCP redirect facts.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from typing import Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
FREEHAND_ADAPTER = REPO_ROOT / "adapters" / "harnesses" / "freehand.md"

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
BACKTICK_PATH_RE = re.compile(r"`((?:adapters|docs|roles|actions|guides|workflows)/[\w./-]+\.md)`")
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


class FreeHandAdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = FREEHAND_ADAPTER.read_text(encoding="utf-8")

    def test_version_checked_at_least_0_1_6(self) -> None:
        m_line = re.search(r"^Version checked:\s*(.+)$", self.text, re.MULTILINE)
        self.assertIsNotNone(m_line, "missing Version checked: header")
        assert m_line is not None
        m_ver = SEMVER_RE.search(m_line.group(1))
        self.assertIsNotNone(m_ver, f"no semver in Version checked line: {m_line.group(1)!r}")
        assert m_ver is not None
        version = tuple(int(part) for part in m_ver.groups())
        self.assertGreaterEqual(
            version,
            (0, 1, 6),
            f"adapters/harnesses/freehand.md Version checked is {version}, expected >= (0, 1, 6)",
        )

    def test_fixed_harness_headings_and_metadata(self) -> None:
        h2s = re.findall(r"^##\s+(.+)$", self.text, re.MULTILINE)
        self.assertEqual(h2s, REQUIRED_H2_HEADINGS)
        for prefix in ("Version checked:", "Release notes:", "Tool guide:"):
            self.assertRegex(self.text, rf"(?m)^{re.escape(prefix)}\s+\S+")
        self.assertLess(
            len(self.text.encode("utf-8")),
            24000,
            "adapters/harnesses/freehand.md must stay under agy's 24,000-byte per-file cutoff",
        )

    def test_custom_api_base_and_no_redirects_reflect_0_1_6(self) -> None:
        # 0.1.6 (#498, #803): custom api_base no longer falls back to the provider's default key
        # (OPENAI_API_KEY / ANTHROPIC_API_KEY), and model/auth requests do not follow HTTP redirects.
        launch = _norm(_section(FREEHAND_ADAPTER, "launch-with-a-brief"))
        self.assertNotIn(
            "sends the provider's default key",
            launch,
            "stale pre-0.1.6 default-key fallback to custom api_base still documented in freehand.md",
        )
        self.assertRegex(
            launch,
            r"`--api-base`[^.]*(?:no longer|does not)[^.]*(?:default key|provider's)",
            "Launch with a brief must document 0.1.6 removal of default-key fallback for custom --api-base",
        )
        self.assertIn("`--api-key-env", launch)
        self.assertRegex(
            launch,
            r"redirect",
            "Launch with a brief must document 0.1.6 no-redirect policy for model/auth API endpoints",
        )

    def test_budget_gate_and_cache_keepalive_reflect_0_1_6(self) -> None:
        # 0.1.6 (#675, #715): max_cost_usd stops before the next call when past spending is unknown
        # (and 0 prevents the first call); Anthropic cache_keepalive_s defaults to 240s paid refreshes.
        gotchas = _norm(_section(FREEHAND_ADAPTER, "gotchas"))
        self.assertNotIn(
            "ineffective at an unknown price",
            gotchas,
            "stale pre-0.1.6 max_cost_usd unknown-price claim still documented in freehand.md",
        )
        self.assertRegex(
            gotchas,
            r"`max_cost_usd`[^.;]*stops[^.;]*unknown",
            "Gotchas must document 0.1.6 max_cost_usd stopping when past spending is unknown",
        )
        self.assertIn("`cache_keepalive_s`", gotchas)
        self.assertIn("240", gotchas)

    def test_http_mcp_no_redirects_and_chatgpt_routing_reflect_0_1_6(self) -> None:
        # 0.1.6 (#588): HTTP MCP servers must use their final URL (no redirects).
        # ChatGPT explicit auth: chatgpt still precedes the official-base check; drop stale 0.1.5 tag.
        gotchas = _norm(_section(FREEHAND_ADAPTER, "gotchas"))
        self.assertNotIn(
            "before the 0.1.5 official-base check",
            gotchas,
            "stale 0.1.5 version tag still in ChatGPT credential routing gotcha",
        )
        self.assertIn("official-base check", gotchas)
        self.assertRegex(
            gotchas,
            r"http mcp[^.;]*redirect",
            "Gotchas must document 0.1.6 no-redirect policy for HTTP MCP servers",
        )

    def test_repo_paths_and_links_resolve(self) -> None:
        paths = sorted(set(BACKTICK_PATH_RE.findall(self.text)))
        self.assertTrue(paths, "expected backticked repo paths in adapters/harnesses/freehand.md")
        for rel in paths:
            with self.subTest(path=rel):
                self.assertTrue((REPO_ROOT / rel).is_file(), f"missing referenced repo file: {rel}")
        for target in LINK_RE.findall(self.text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            rel_path, _, anchor = target.partition("#")
            dest = (FREEHAND_ADAPTER.parent / rel_path).resolve() if rel_path else FREEHAND_ADAPTER
            with self.subTest(target=target):
                self.assertTrue(dest.is_file(), f"broken link target: {target}")
                if anchor:
                    self.assertIn(anchor, _headings(dest), f"missing anchor #{anchor} in {dest.name}")


if __name__ == "__main__":
    unittest.main()
