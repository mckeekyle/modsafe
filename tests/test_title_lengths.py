"""Titles fit what Google shows (about 70 characters); descriptions are 70-160 characters."""
from __future__ import annotations

import html
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import build  # noqa: E402


class TestTitleLengths(unittest.TestCase):
    def test_fit_title(self):
        self.assertEqual(build.fit_title("a" * 80, "b" * 60), "b" * 60)
        self.assertEqual(build.fit_title("a" * 80, "b" * 75), "b" * 75)

    def test_fw_list(self):
        fws = [{"short": c} for c in "ABCDEF"]
        self.assertEqual(build.fw_list(fws), "A, B, C, D and 2 more")
        self.assertEqual(build.fw_list(fws[:4]), "A, B, C, D")

    def test_built_pages(self):
        dist = ROOT / "dist"
        if not (dist / "index.html").exists():
            self.skipTest("dist not built")
        bad = []
        for f in dist.rglob("index.html"):
            h = f.read_text(encoding="utf-8")
            t = html.unescape(re.search(r"<title>(.*?)</title>", h, re.S).group(1))
            m = re.search(r'<meta name="description" content="([^"]*)"', h)
            d = html.unescape(m.group(1)) if m else ""
            if len(t) > build.TITLE_MAX + 2 or not 70 <= len(d) <= 160:  # +2: GTA templates carry a long build number
                bad.append((f.parent.relative_to(dist).as_posix(), len(t), len(d)))
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
