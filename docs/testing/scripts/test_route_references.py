"""Route choice keeps its references in reach.

A session choosing a model and effort reads `launch` § Which harness, model and effort. These tests follow the
links a cold reader would follow from there and fail when one leads nowhere or arrives after the choice is made:
the gate names the routing guide before its last item, that link lands on a real heading, and the heading's
section reaches the dated comparison rows. They resolve files and anchors on disk; what a session does with the
text is `docs/testing.md` § Scenarios, Route choice within a pool.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from typing import Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
LAUNCH = REPO_ROOT / ".agents" / "skills" / "launch" / "SKILL.md"
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def slug(heading: str) -> str:
    text = re.sub(r"`", "", heading.strip().lower())
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def headings(path: Path) -> Dict[str, Tuple[int, int]]:
    """Anchor -> (line index, level) for every heading of a Markdown file."""
    found = {}
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            found[slug(m.group(2))] = (n, len(m.group(1)))
    return found


def section(path: Path, anchor: str) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    start, level = headings(path)[anchor]
    body: List[str] = []
    for line in lines[start + 1:]:
        m = re.match(r"^(#{1,6})\s", line)
        if m and len(m.group(1)) <= level:
            break
        body.append(line)
    return "\n".join(body)


def resolve(source: Path, target: str) -> Tuple[Path, str]:
    path, _, frag = target.partition("#")
    return ((source.parent / path).resolve() if path else source), frag


def gate_items() -> List[str]:
    """The numbered items of § Which harness, model and effort, in order."""
    items: List[str] = []
    for line in section(LAUNCH, "which-harness-model-and-effort").splitlines():
        if re.match(r"^\d+\.\s", line):
            items.append(line)
        elif items and (line.startswith("   ") or not line.strip()):
            items[-1] += "\n" + line
    return items


class RouteReferenceTests(unittest.TestCase):
    def guide_links(self) -> List[Tuple[int, str]]:
        return [
            (n, target)
            for n, item in enumerate(gate_items(), 1)
            for target in LINK_RE.findall(item)
            if resolve(LAUNCH, target)[0].name == "model-routing.md"
        ]

    def test_gate_reaches_the_guide_before_it_reports_the_choice(self) -> None:
        items = gate_items()
        self.assertGreaterEqual(len(items), 3, "§ Which harness, model and effort lost its ordered items")
        links = self.guide_links()
        self.assertTrue(links, "no item of the gate links the routing guide")
        first_item, target = links[0]
        # The last item reports a choice already made; a pointer there arrives too late to inform it.
        self.assertLess(first_item, len(items), f"the guide is first linked in the gate's last item: {target}")
        dest, frag = resolve(LAUNCH, target)
        self.assertTrue(dest.is_file(), target)
        self.assertTrue(frag, f"{target} names no section, so the reader lands on the whole guide")
        self.assertIn(frag, headings(dest), f"{target}: no such heading in {dest.name}")

    def test_the_guide_section_reaches_the_comparison_rows(self) -> None:
        links = self.guide_links()
        self.assertTrue(links, "no item of the gate links the routing guide")
        guide, frag = resolve(LAUNCH, links[0][1])
        self.assertIn(frag, headings(guide), f"no heading #{frag} in {guide.name}")
        reached = []
        for target in LINK_RE.findall(section(guide, frag)):
            dest, anchor = resolve(guide, target)
            if dest.suffix != ".md" or dest == guide or not anchor:
                continue
            self.assertTrue(dest.is_file(), target)
            self.assertIn(anchor, headings(dest), f"{target}: no such heading in {dest.name}")
            # A comparison is a table with score rows under that heading, not a bare title.
            rows = [ln for ln in section(dest, anchor).splitlines() if re.match(r"^\|.*\|\s*\d+\s*\|", ln)]
            if rows:
                reached.append(target)
        self.assertTrue(reached, f"#{frag} links no section that holds comparison rows")

    def test_brief_and_delegation_guides_point_at_files_that_exist(self) -> None:
        # A Lead and a worker get these pointers through a brief; one that leads nowhere is found only in use.
        for rel in ("guides/briefing.md", "guides/delegation.md", "roles/lead.md"):
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
            pointers = re.findall(r"`((?:docs|guides|roles|actions|workflows)/[\w./-]+\.md)`", text)
            self.assertTrue(pointers, f"{rel} names no file: this test would pass on nothing")
            for named in pointers:
                with self.subTest(file=rel, pointer=named):
                    self.assertTrue((REPO_ROOT / named).is_file(), f"{rel} points to missing {named}")

    def test_every_brief_gets_both_references_through_the_report_block(self) -> None:
        # The report block is the one part of a brief copied whole for every role, so the two references ride in
        # it; the text above the block must say what fills them, and that guide must exist.
        text = section(LAUNCH, "the-report-block")
        fenced = re.findall(r"(?s)```\n(.*?)```", text)
        block = [b for b in fenced if "<report file>" in b]
        self.assertEqual(len(block), 1, "§ The report block lost its template")
        prose = text.replace(block[0], "")
        for fill in ("<routing guide>", "<comparison>"):
            with self.subTest(fill=fill):
                self.assertIn(fill, block[0], f"the template no longer carries {fill}")
                self.assertIn(f"`{fill}`", prose, f"nothing says what fills {fill}")
        # The recipient is told to hand both on, or a helper's helper starts without them.
        handed_on = [line for line in block[0].splitlines() if "<comparison>" in line and "what you start" in line]
        self.assertTrue(handed_on, "the template no longer tells the recipient to pass the references on")
        # A session that cannot reach core gets copies, and the text names where they go.
        self.assertRegex(prose, r"(?s)cannot reach\s+core.*copies of both")
        named = re.findall(r"`(docs/[\w./-]+\.md)`", prose)
        self.assertTrue(named, "the fill instruction names no guide")
        for rel in named:
            self.assertTrue((REPO_ROOT / rel).is_file(), rel)


if __name__ == "__main__":
    unittest.main()
