"""Subprocess tests for check-vault knowledge-note freshness, verification, and deprecation checks."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import List

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / ".agents" / "skills" / "wrap-up" / "scripts" / "check-vault"
FIXED_NOW = "2026-12-19 12:00"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def fresh_vault(root: Path) -> Path:
    vault = root / "local"
    for guide in (
        "Laima/AGENTS.md",
        "Laima/knowledge/AGENTS.md",
        "Laima/log/AGENTS.md",
        "Laima/projects/AGENTS.md",
        "work/AGENTS.md",
    ):
        write(vault / guide, (REPO_ROOT / "local" / guide).read_text(encoding="utf-8"))
    templates = REPO_ROOT / "templates"
    for name in ("index", "user", "persona", "setup"):
        write(vault / "Laima" / f"{name}.md", (templates / f"{name}.md").read_text(encoding="utf-8"))
    write(vault / "Laima/projects/registry.md", (templates / "registry.md").read_text(encoding="utf-8"))
    (vault / "work").mkdir(parents=True, exist_ok=True)
    (vault / "Laima/log").mkdir(parents=True, exist_ok=True)
    return vault


def run_vault(vault: Path, *args: str, now: str = FIXED_NOW) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["LAIMA_CLOCK_NOW"] = now
    cmd = [sys.executable, str(SCRIPT), "--vault", str(vault), "--roles-dir", str(REPO_ROOT / "roles"), *args]
    return subprocess.run(cmd, env=env, text=True, capture_output=True)


def lines_for_rule(result: subprocess.CompletedProcess, rule: str) -> List[str]:
    return [ln for ln in result.stdout.splitlines() if f": {rule} — " in ln]


class KnowledgeFrontmatterTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.vault = fresh_vault(Path(self._tmp.name))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_valid_optional_fields_and_wikilinks_pass_strict(self) -> None:
        write(
            self.vault / "Laima/knowledge/fresh-tool.md",
            '---\ntopic: example tool\nupdated: 2026-12-15\norigin: external\n'
            'source: "[[2026-12-15-tool-eval]]"\nverified: 2026-12-15\n'
            'stale_after: 2026-12-19\nstatus: active\n---\nSee [[other-note]].\n',
        )
        write(
            self.vault / "Laima/knowledge/future-tool.md",
            '---\ntopic: future tool\nupdated: 2026-12-10\norigin: external\n'
            'source: "https://example.com/docs"\nverified: 2026-12-12\n'
            'stale_after: 2027-01-15\n---\nStill fresh.\n',
        )
        write(
            self.vault / "Laima/index.md",
            "## Knowledge\n- [[fresh-tool]]\n- [[future-tool]]\n",
        )
        res = run_vault(self.vault, "--structure", "--strict")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("OK (0 errors, 0 warnings)", res.stdout)

    def test_stale_after_warns_deterministically_when_past_today(self) -> None:
        write(
            self.vault / "Laima/knowledge/aging-api.md",
            '---\ntopic: aging api\nupdated: 2026-11-01\norigin: external\n'
            'source: "[[2026-11-01-api]]"\nstale_after: 2026-12-18\n---\nDetails.\n',
        )
        # Non-strict: warning is non-blocking (exit 0).
        res = run_vault(self.vault)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        hits = lines_for_rule(res, "stale-knowledge")
        self.assertEqual(len(hits), 1, res.stdout)
        self.assertIn("Laima/knowledge/aging-api.md", hits[0])
        self.assertIn("2026-12-18", hits[0])
        # Strict: warning exits 1.
        self.assertEqual(run_vault(self.vault, "--strict").returncode, 1)
        # On the stale_after date itself it is not stale yet.
        on_day = run_vault(self.vault, "--strict", now="2026-12-18 23:59")
        self.assertEqual(on_day.returncode, 0, on_day.stdout)

    def test_updated_newer_than_verified_warns_for_scalar_and_okf_mapping(self) -> None:
        write(
            self.vault / "Laima/knowledge/scalar-ver.md",
            '---\ntopic: scalar\nupdated: 2026-12-18\nverified: 2026-12-10\norigin: task\n---\nBody.\n',
        )
        write(
            self.vault / "Laima/knowledge/inline-map.md",
            '---\ntopic: inline\nupdated: 2026-12-18\nverified: {by: "human:alice", at: "2026-12-12"}\n---\nBody.\n',
        )
        write(
            self.vault / "Laima/knowledge/block-map.md",
            '---\ntopic: block\nupdated: 2026-12-18\nverified:\n  by: human:alice\n  at: 2026-12-18\n---\nBody.\n',
        )
        res = run_vault(self.vault)
        self.assertEqual(res.returncode, 0, res.stdout)
        hits = lines_for_rule(res, "unverified-knowledge")
        self.assertEqual(len(hits), 2, res.stdout)
        joined = "\n".join(hits)
        self.assertIn("scalar-ver.md", joined)
        self.assertIn("inline-map.md", joined)
        self.assertNotIn("block-map.md", joined)

    def test_deprecated_note_suppresses_staleness_and_orphan_but_warns_if_indexed(self) -> None:
        write(
            self.vault / "Laima/knowledge/new-note.md",
            '---\ntopic: new\nupdated: 2026-12-19\norigin: task\n---\nReplacement.\n',
        )
        write(
            self.vault / "Laima/knowledge/old-note.md",
            '---\ntopic: old\nupdated: 2026-12-18\nverified: 2026-11-01\nstale_after: 2026-12-01\n'
            'status: deprecated\nsuperseded_by: "[[new-note]]"\n---\nRetired.\n',
        )
        # Properly unlinked from index.md: zero warnings even under --structure --strict.
        write(self.vault / "Laima/index.md", "## Knowledge\n- [[new-note]]\n")
        clean = run_vault(self.vault, "--structure", "--strict")
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertEqual(lines_for_rule(clean, "stale-knowledge"), [])
        self.assertEqual(lines_for_rule(clean, "unverified-knowledge"), [])
        self.assertEqual(lines_for_rule(clean, "orphan-note"), [])

        # Still linked from index.md: warns deprecated-in-index with superseded_by hint.
        write(self.vault / "Laima/index.md", "## Knowledge\n- [[new-note]]\n- [[old-note]]\n")
        indexed = run_vault(self.vault)
        dep_hits = lines_for_rule(indexed, "deprecated-in-index")
        self.assertEqual(len(dep_hits), 1, indexed.stdout)
        self.assertIn("old-note.md", dep_hits[0])
        self.assertIn("[[new-note]]", dep_hits[0])

    def test_malformed_frontmatter_and_invalid_values_warn(self) -> None:
        write(self.vault / "Laima/knowledge/unclosed.md", "---\ntopic: broken\n")
        write(
            self.vault / "Laima/knowledge/bad-fields.md",
            "---\ntopic: first\ntopic: dup\nupdated: 12/19/2026\nstale_after: 2026-02-30\n"
            "verified: yesterday\nstatus: archived\nnot_a_key_value_line\n---\nBody.\n",
        )
        write(self.vault / "Laima/knowledge/no-frontmatter.md", "Plain legacy note.\n")
        res = run_vault(self.vault)
        self.assertEqual(res.returncode, 0, res.stdout)
        hits = lines_for_rule(res, "knowledge-frontmatter")
        joined = "\n".join(hits)
        self.assertIn("unclosed.md", joined)
        self.assertIn('duplicate frontmatter key "topic"', joined)
        self.assertIn("invalid updated date", joined)
        self.assertIn("invalid stale_after date", joined)
        self.assertIn("invalid verified date", joined)
        self.assertIn("invalid status", joined)
        self.assertIn("malformed frontmatter line", joined)
        self.assertNotIn("no-frontmatter.md", joined)

    def test_symlinked_knowledge_note_is_never_followed(self) -> None:
        outside = Path(self._tmp.name) / "outside.md"
        write(outside, "---\ntopic: CANARY-SECRET\nstale_after: 2020-01-01\n---\nCANARY-BODY\n")
        os.symlink(outside, self.vault / "Laima/knowledge/linked.md")
        res = run_vault(self.vault)
        self.assertEqual(res.returncode, 1, res.stdout)
        self.assertIn("ERROR Laima/knowledge/linked.md: incomplete-scan", res.stdout)
        self.assertNotIn("CANARY", res.stdout + res.stderr)


if __name__ == "__main__":
    unittest.main()
