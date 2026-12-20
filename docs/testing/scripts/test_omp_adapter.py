"""Deterministic checks for adapters/harnesses/omp.md (OMP >= 19.8.6).

Verifies the OMP harness adapter keeps the required fixed H2 structure,
metadata lines, resolving relative links and core repo paths, and
19.8.6-current version, subagent thinking cap, print-mode --wait-async,
Spotlight experiment opt-in, and MCP namespaceThreshold facts.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from typing import Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
OMP_ADAPTER = REPO_ROOT / "adapters" / "harnesses" / "omp.md"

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


class OmpAdapterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = OMP_ADAPTER.read_text(encoding="utf-8")

    def test_version_checked_at_least_19_8_6(self) -> None:
        m_line = re.search(r"^Version checked:\s*(.+)$", self.text, re.MULTILINE)
        self.assertIsNotNone(m_line, "missing Version checked: header")
        assert m_line is not None
        m_ver = SEMVER_RE.search(m_line.group(1))
        self.assertIsNotNone(m_ver, f"no semver in Version checked line: {m_line.group(1)!r}")
        assert m_ver is not None
        version = tuple(int(part) for part in m_ver.groups())
        self.assertGreaterEqual(
            version,
            (19, 8, 6),
            f"adapters/harnesses/omp.md Version checked is {version}, expected >= (19, 8, 6)",
        )

    def test_fixed_harness_headings_and_metadata(self) -> None:
        h2s = re.findall(r"^##\s+(.+)$", self.text, re.MULTILINE)
        self.assertEqual(h2s, REQUIRED_H2_HEADINGS)
        for prefix in ("Version checked:", "Release notes:", "Tool guide:"):
            self.assertRegex(self.text, rf"(?m)^{re.escape(prefix)}\s+\S+")
        self.assertLess(
            len(self.text.encode("utf-8")),
            24000,
            "adapters/harnesses/omp.md must stay under agy's 24,000-byte per-file cutoff",
        )

    def test_subagent_thinking_cap_and_wait_async_reflect_19_8_6(self) -> None:
        # 19.8.6: subagents never think harder than their spawning parent (unless tagged ^model:level
        # or the subagent model's lowest effort is higher); -p --wait-async waits for background jobs.
        launch = _norm(_section(OMP_ADAPTER, "launch-with-a-brief"))
        self.assertIn("`--wait-async`", launch)
        self.assertIn("`--max-time`", launch)
        self.assertRegex(
            launch,
            r"subagents[^.]*(?:never think harder|capped)[^.]*parent",
            "Launch with a brief must document 19.8.6 parent thinking-level cap on subagents",
        )
        self.assertIn("^model:level", launch)

    def test_spotlight_opt_in_and_mcp_namespace_reflect_19_8_2_to_19_8_3(self) -> None:
        # 19.8.3: Stencil Spotlight compaction/find/spot require spotlight.experiment.enabled.
        # 19.8.2: MCP servers above mcp.namespaceThreshold (12 tools) collapse to mcp-<server>.
        gotchas = _norm(_section(OMP_ADAPTER, "gotchas"))
        self.assertIn("`spotlight.experiment.enabled`", gotchas)
        self.assertIn("`mcp.namespacethreshold`", gotchas)
        self.assertIn("`mcp-<server>`", gotchas)
        self.assertIn("12", gotchas)

    def test_relative_links_and_core_paths_resolve(self) -> None:
        links = LINK_RE.findall(self.text)
        self.assertTrue(links, "expected relative links in adapters/harnesses/omp.md")
        for target in links:
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            rel_path, _, anchor = target.partition("#")
            dest = (OMP_ADAPTER.parent / rel_path).resolve() if rel_path else OMP_ADAPTER
            with self.subTest(target=target):
                self.assertTrue(dest.is_file(), f"broken link target: {target}")
                if anchor:
                    self.assertIn(anchor, _headings(dest), f"missing anchor #{anchor} in {dest.name}")
        for rel in sorted(set(BACKTICK_PATH_RE.findall(self.text))):
            with self.subTest(path=rel):
                self.assertTrue((REPO_ROOT / rel).is_file(), f"missing referenced repo file: {rel}")


if __name__ == "__main__":
    unittest.main()
