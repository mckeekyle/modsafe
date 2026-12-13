"""/llms.txt follows the llmstxt.org format; the long per-framework version is /llms-full.txt."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import build  # noqa: E402


class TestLlmsIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games_data = list(build.load_games())
        cls.txt = build.build_llms_index(cls.games_data)

    def test_spec_shape(self):
        lines = self.txt.splitlines()
        self.assertTrue(lines[0].startswith("# "))
        self.assertTrue(lines[2].startswith("> "))
        heads = [l for l in lines if l.startswith("#")]
        self.assertEqual(sum(1 for h in heads if h.startswith("# ")), 1)
        self.assertTrue(all(h.startswith("## ") for h in heads[1:]))
        self.assertIn("## Optional", heads)
        first_h2 = next(i for i, l in enumerate(lines) if l.startswith("## "))
        for l in lines[first_h2:]:  # inside sections: only headings, blank lines and "- [name](url)" items
            if l and not l.startswith("## "):
                self.assertRegex(l, r"^- \[[^\]]+\]\(https://[^)\s]+\)", l)

    def test_every_game_and_full_link(self):
        for g, _ in self.games_data:
            self.assertIn(f"({build.SITE_URL}/{g['slug']}/)", self.txt)
        self.assertIn(f"({build.SITE_URL}/llms-full.txt)", self.txt)

    def test_unannounced_build_answer(self):
        d = {"verdict": "Just patched, wait", "frameworks": [{"name": "SE", "short": "SE", "status": "Just patched, wait"}],
             "game": {"latest_patch": {"label": "Update 4.1", "unannounced_update": {"published_at": "2026-12-10T00:00:00Z"}}}}
        self.assertTrue(build.quick_answer({}, d).startswith("Steam shipped a new build on Dec 10, 2026"))


if __name__ == "__main__":
    unittest.main()
