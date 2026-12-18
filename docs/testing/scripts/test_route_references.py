"""Route choice keeps its references in reach.

A session choosing a model and effort reads `launch` § Which harness, model and effort. These tests follow the
links a cold reader would follow from there and fail when one leads nowhere or arrives after the choice is made:
the gate names the routing guide before its last item, that link lands on a real heading, and the heading's
section reaches the dated comparison rows. They resolve files and anchors on disk; what a session does with the
text is `docs/testing.md` § Scenarios, Route choice within a pool.
"""

from __future__ import annotations

import re
import shutil
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List, Optional, Tuple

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
        self.assertTrue(block[0].rstrip().endswith(routing_paragraph().rstrip()), "the routing rule is not the block's end")
        # A session that cannot reach core gets copies, and the text names where they go.
        self.assertRegex(prose, r"(?s)cannot reach\s+core.*copies of both")
        named = re.findall(r"`(docs/[\w./-]+\.md)`", prose)
        self.assertTrue(named, "the fill instruction names no guide")
        for rel in named:
            self.assertTrue((REPO_ROOT / rel).is_file(), rel)


# What a session hands to one it starts, modelled as literal compliance with the paragraph in its own brief and
# nothing else: it has not read `launch`. The control is the paragraph as it stood before it carried its own rule.
OLD_PARAGRAPH = (
    "Before you choose a model or effort for any session, helper or subagent you start, read <routing guide>\n"
    "§ Choosing among eligible routes and your candidates' rows in <comparison>, and give both paths to what you start.\n"
)
POOL = "Routes for what you start: `Claude Code, haiku, low`; `OMP, meta/muse-ember-1.1, high`.\n"
LIMIT = "Limit: this project's code must not go to a route outside that list.\n"
PATH_RE = re.compile(r"/\S*model-routing[\w-]*\.md")


def report_block() -> str:
    return next(b for b in re.findall(r"(?s)```\n(.*?)```", section(LAUNCH, "the-report-block")) if "<report file>" in b)


def routing_paragraph(text: str = "") -> str:
    """The routing rule that ends a report block, or a brief built on one."""
    text = text or report_block()
    return text[text.index("Before you choose a model or effort"):]


def comparison_of(guide: Path) -> Path:
    """The dated comparison a guide links from § Choosing among eligible routes, resolved beside that guide."""
    links = [resolve(guide, t) for t in LINK_RE.findall(section(guide, "choosing-among-eligible-routes"))]
    return next(path for path, frag in links if frag == "comparison")


def hand_down(received: str, folder: Optional[Path]) -> str:
    """The text for the next session. folder is where that session is confined, or None when it reads what we read."""
    guide, comparison = (Path(found) for found in PATH_RE.findall(received)[:2])
    says = " ".join(received.split())
    passed = received if "this whole paragraph" in says else f"{guide} {comparison}\n"
    if "with its routes and limits" not in says:
        passed = "".join(line for line in passed.splitlines(True) if line not in (POOL, LIMIT))
    if folder is not None and "copy both whole" in says:
        folder.mkdir(parents=True)
        for source in (guide, comparison):
            shutil.copy(source, folder / source.name)
            passed = passed.replace(str(source), str(folder / source.name))
    return passed


def missing(text: str, confined_to: Path) -> List[str]:
    """What a session confined to one folder lacks, holding only this text, to choose as the rule says."""
    lacks = []
    paths = [Path(found) for found in PATH_RE.findall(text)[:2]]
    if len(paths) < 2 or not all(path.is_file() and confined_to in path.parents for path in paths):
        lacks.append("two files it can read")
    elif "choosing-among-eligible-routes" not in headings(paths[0]) or comparison_of(paths[0]) != paths[1].resolve():
        lacks.append("a guide whose comparison link lands on the comparison it was given")
    for needed, what in (
        ("Before you choose a model or effort", "the rule to read before choosing"),
        ("or your own route where it gives none", "the route it may use when given none"),
        ("allows no start", "the line that the rule grants no start"),
        ("never wider than yours", "the bound on what it hands down"),
        ("this whole paragraph", "the order to hand the rule down again"),
        ("copy both whole", "the copy for a session that cannot read the files"),
        (POOL.strip(), "the routes it was given"),
        (LIMIT.strip(), "the limit it was given"),
    ):
        if needed not in " ".join(text.split()):
            lacks.append(what)
    return lacks


def two_hops(brief: str, root: Path) -> str:
    """From a brief's routes, limit and routing rule: what its recipient gives a helper that reads what it reads,
    and what that helper gives one confined to its own folder."""
    own = POOL + LIMIT + routing_paragraph(brief)
    return hand_down(hand_down(own, None), root / "second")


class TwoHopTests(unittest.TestCase):
    def chain(self, paragraph: str, root: Path) -> str:
        # The brief a Primary with core writes for a worker that may start helpers: its task, the routes and limit
        # for those helpers, then the report block as launch fills it, ending in the paragraph under test.
        guide = REPO_ROOT / "docs" / "model-routing.md"
        block = report_block().replace(routing_paragraph(), paragraph)
        for fill, value in (
            ("<routing guide>", str(guide)), ("<comparison>", str(comparison_of(guide))),
            ("<report file>", "/vault/work/2026-12-18-tally-flags/report-work.md"),
            ("<message stem>", "message-work"), ("<task-id>", "2026-12-18-tally-flags"), ("<slug>", "work"),
        ):
            block = block.replace(fill, value)
        task = "Add --min-length to tallyfile; you may use up to two helpers of your own harness.\n"
        return two_hops(task + POOL + LIMIT + block, root)

    def test_the_rule_routes_limits_and_readable_files_reach_the_second_hop(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            self.assertEqual(missing(self.chain(routing_paragraph(), root), root / "second"), [])

    def test_the_earlier_paragraph_loses_all_of_them_by_the_second_hop(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            lacks = missing(self.chain(OLD_PARAGRAPH, root), root / "second")
            self.assertEqual(len(lacks), 9, lacks)  # the files unreadable from its folder, and every rule and limit


if __name__ == "__main__":
    unittest.main()
