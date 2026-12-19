"""/guides/eu4-mods/: one-time EU4 guide; every claim on the page must match its data (no network)."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import build  # noqa: E402
import eu4  # noqa: E402


class TestEu4Guide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = eu4.load()
        cls.html = build.build_eu4_guide(build.load_games())

    def test_evidence_matches_dates(self):
        p = self.d["final_patch"]
        ids = [m["id"] for m in eu4.mods(self.d)] + [m["id"] for m in self.d["outdated"]]
        self.assertEqual(len(ids), len(set(ids)))
        for m in eu4.mods(self.d):
            self.assertIn(m["claim"], ("1.37.5", "1.37", "updated"), m["name"])
            # "updated" means after the final patch; a named version needs an update since 1.37 launched
            self.assertGreaterEqual(m["updated"], p["date"] if m["claim"] in ("updated", p["version"]) else p["series_date"], m["name"])
        for m in self.d["outdated"]:
            self.assertLess(m["updated"], p["series_date"], m["name"])

    def test_page(self):
        h = self.html
        title = re.search(r"<title>([^<]+)</title>", h).group(1)
        self.assertLessEqual(len(title), build.TITLE_MAX, title)
        desc = re.search(r'<meta name="description" content="([^"]+)"', h).group(1)
        self.assertTrue(80 <= len(desc) <= 160, len(desc))
        self.assertIn(f'<link rel="canonical" href="{build.SITE_URL}{eu4.PATH}">', h)
        self.assertIn("Steam Workshop listing", h)
        for m in eu4.mods(self.d) + self.d["outdated"]:
            self.assertIn(eu4.workshop_url(m["id"]), h)
        ids = set(re.findall(r'id="([^"]+)"', h))
        for a in re.findall(r'href="#([^"]+)"', h):
            self.assertIn(a, ids)

    def test_wired_in(self):
        self.assertIn(eu4.PATH, build.sitemap_urls())
        self.assertIn(f'href="{eu4.PATH}"', build.build_guides_index())
        games = build.load_games()
        self.assertIn(eu4.PATH, build.build_llms_index(games))
        self.assertIn(eu4.PATH, build.build_llms_txt(games))
        eu5 = next((g, d) for g, d in games if g["slug"] == "europa-universalis-v")
        self.assertIn(f'href="{eu4.PATH}"', build.build_game_page(*eu5))


if __name__ == "__main__":
    unittest.main()
