"""/guides/cyberpunk-2077-mods-not-working/: live versions, patch-specific text only while that patch is current (no network)."""
import copy
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import build  # noqa: E402
import cp_fix  # noqa: E402


def ver(t):
    return tuple(int(x) for x in re.findall(r"\d+", t))


def page(version, label):
    games = copy.deepcopy(build.load_games())
    data = next(x for g, x in games if g["slug"] == cp_fix.SLUG)
    data["game"]["latest_patch"].update(version=version, label=label)
    return build.build_cp_fix_guide(games), data


class TestCpFixGuide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = cp_fix.load()
        cls.html, cls.data = page(cls.d["patch"], f"Patch {cls.d['patch']}")

    def test_all_six_tools_with_live_versions(self):
        fws = cp_fix.frameworks(self.d, self.data)
        self.assertEqual(len(fws), 6)
        self.assertEqual({f["id"] for f in fws}, {f["id"] for f in self.data["frameworks"] if f.get("tracked", True)})
        for f in fws:
            self.assertIn(f["release_tag"], self.html)
            if f["id"] in self.d["first_support"]:
                self.assertGreaterEqual(ver(f["release_tag"]), ver(self.d["first_support"][f["id"]]), f["id"])
                self.assertLess(ver(self.d["last_for_previous"][f["id"]]), ver(self.d["first_support"][f["id"]]), f["id"])

    def test_head_and_anchors(self):
        for h in (self.html, page("9.9", "Patch 9.9")[0]):
            self.assertLessEqual(len(re.search(r"<title>([^<]+)</title>", h).group(1)), build.TITLE_MAX)
            desc = re.search(r'<meta name="description" content="([^"]+)"', h).group(1)
            self.assertTrue(80 <= len(desc) <= 160, len(desc))
            self.assertIn(f'<link rel="canonical" href="{build.SITE_URL}{cp_fix.PATH}">', h)
            ids = set(re.findall(r'id="([^"]+)"', h))
            for a in re.findall(r'href="#([^"]+)"', h):
                self.assertIn(a, ids)

    def test_newer_patch_hides_old_facts(self):
        self.assertIn('id="known"', self.html)
        self.assertIn("2_5_old", self.html)
        h = page("9.9", "Patch 9.9")[0]
        self.assertNotIn('id="known"', h)
        self.assertNotIn("2_5_old", h)
        self.assertNotIn("Versions made", h)
        self.assertIn("Patch 9.9 is newer than this guide", h)

    def test_linked_from_site(self):
        games = {g["slug"]: (g, x) for g, x in build.load_games()}
        self.assertIn(cp_fix.PATH, build.sitemap_urls())
        self.assertIn(f'href="{cp_fix.PATH}"', build.build_guides_index())
        g, x = games[cp_fix.SLUG]
        for kind in ("status", "mods", "install", "history"):
            self.assertIn(f'href="{cp_fix.PATH}"', build.related_links(g, x, kind))
        self.assertEqual(build.cp_fix_callout("skyrim-se"), "")


if __name__ == "__main__":
    unittest.main()
