"""Unit tests for tools/pattern_search.py (stdlib unittest)."""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "tools" / "pattern_search.py"


def run(*args):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )


class PatternSearchTests(unittest.TestCase):
    def test_classes_lists_eight_classes(self):
        r = run("classes")
        self.assertEqual(r.returncode, 0)
        for cls in (
            "vault-accounting",
            "lending",
            "flash-loan",
            "oracle",
            "access-control",
            "signature",
            "reentrancy",
            "rounding-precision",
        ):
            self.assertIn(cls, r.stdout)

    def test_list_shows_all_patterns(self):
        r = run("list")
        self.assertEqual(r.returncode, 0)
        lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
        expected = len(list((ROOT / "patterns").glob("*.md")))
        self.assertEqual(len(lines), expected)

    def test_list_class_filter(self):
        r = run("list", "--class", "flash-loan")
        self.assertEqual(r.returncode, 0)
        lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
        expected = sum(
            1
            for p in (ROOT / "patterns").glob("*.md")
            if "Class: flash-loan" in p.read_text()
        )
        self.assertEqual(len(lines), expected)
        self.assertTrue(all("[flash-loan]" in ln for ln in lines))

    def test_search_finds_donation(self):
        r = run("search", "donation")
        self.assertEqual(r.returncode, 0)
        self.assertIn("01", r.stdout)

    def test_search_no_match_exit_1(self):
        r = run("search", "zzz-no-such-keyword-zzz")
        self.assertEqual(r.returncode, 1)

    def test_show_by_id(self):
        r = run("show", "07")
        self.assertEqual(r.returncode, 0)
        self.assertIn("arbitrary call", r.stdout.lower())
        self.assertIn("Root cause", r.stdout)

    def test_show_unknown_exit_1(self):
        r = run("show", "99")
        self.assertEqual(r.returncode, 1)

    def test_every_pattern_has_required_sections(self):
        for path in sorted((ROOT / "patterns").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            for section in ("## Root cause", "## Detection", "## PoC sketch", "## Fix", "## Audit checklist"):
                self.assertIn(section, text, f"{path.name} missing {section}")


if __name__ == "__main__":
    unittest.main()
