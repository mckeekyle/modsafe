"""GTA V Enhanced: "not listed by the author" isn't "doesn't run". Hand-checked player reports, tied to one build."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import build  # noqa: E402
import mods as mods_mod  # noqa: E402
from games import GAMES  # noqa: E402
from status_logic import V_LIKELY, V_NOT_PORTED, V_SAFE, V_WAIT, apply_build_drift, apply_unlisted_reports  # noqa: E402

REP = {"2": {"reason": "r", "note": "n", "checked": "2026-12-28", "sources": ["https://x"]}}


class TestUnlistedReports(unittest.TestCase):
    def go(self, status, build_, reports=REP):
        return apply_unlisted_reports({"status": status, "reason": "x"}, supported=["1"], current={"enhanced": build_}, reports=reports)

    def test_only_not_ported_on_the_reported_build(self):
        self.assertEqual(self.go(V_NOT_PORTED, "2")["status"], V_LIKELY)
        self.assertEqual(self.go(V_NOT_PORTED, "3")["status"], V_NOT_PORTED)  # next build: lapses by itself
        self.assertEqual(self.go(V_NOT_PORTED, "2", None)["status"], V_NOT_PORTED)
        self.assertEqual(self.go(V_WAIT, "2")["status"], V_WAIT)
        self.assertEqual(self.go(V_SAFE, "1")["status"], V_SAFE)

    def test_unrecorded_steam_build_still_holds(self):
        v = apply_build_drift(self.go(V_NOT_PORTED, "2"), [{"edition": "enhanced", "buildid": "9", "recorded": "8", "published_at": "2027-01-01T00:00:00Z"}])
        self.assertEqual(v["status"], V_WAIT)


class TestEnhancedModsPage(unittest.TestCase):
    def setUp(self):
        self.g = next(g for g in GAMES if g["slug"] == "gta-v-enhanced")
        self.mods = mods_mod.load_mods("gta-v-enhanced")
        self.d = json.loads((ROOT / "data/games/gta-v-enhanced.json").read_text(encoding="utf-8"))
        b = self.mods["mods"][0]["build_check"]["build"]
        self.d["game"]["latest_patch"].update(version=b, label=f"Build {b}")

    def test_checks_are_sourced(self):
        for m in self.mods["mods"]:
            c = m["build_check"]
            self.assertIn(c["status"], mods_mod.CHECK_STATUS)
            self.assertTrue(c["sources"] and all(s["url"].startswith("https://") for s in c["sources"]), m["id"])

    def test_grouped_while_current(self):
        html = build.build_mods_page(self.g, self.d, self.mods)
        for h in ("Reported working", "Works for some, not for others", "Reported broken", "The short answer"):
            self.assertIn(h, html)
        for m in self.mods["mods"]:
            self.assertEqual(html.count(f'id="mod-{m["id"]}"'), 1)
        self.assertIn("GTA V Enhanced mods on build 1.0.1158.16: which ones work?", html)

    def test_lapses_on_a_new_build(self):
        d = copy.deepcopy(self.d)
        d["game"]["latest_patch"].update(version="1.0.9999.1", label="Build 1.0.9999.1")
        html = build.build_mods_page(self.g, d, self.mods)
        self.assertNotIn("Reported working", html)
        self.assertNotIn("which ones work?", html.split("</title>")[0])
        self.assertIsNone(mods_mod.build_check(self.mods["mods"][0], d))

    def test_partly_checked_lists_are_not_grouped(self):
        games = {g["slug"]: d for g, d in build.load_games()}
        for g in GAMES:
            m = mods_mod.load_mods(g["slug"])
            if not m:
                continue
            for x in m["mods"]:
                c = x.get("build_check")
                if c:
                    self.assertTrue(c["sources"] and c["text"] and c["checked"] and c["status"] in mods_mod.CHECK_STATUS, x["id"])
            if g["slug"] != "gta-v-enhanced":
                self.assertFalse(build.checked_groups(games[g["slug"]], m), g["slug"])

    def test_withdrawn_verdict_is_not_unsafe_time(self):
        import history_stats
        log = [{"at": "2026-11-08T00:00:00Z", "verdict": V_NOT_PORTED, "patch": "p"}, {"at": "2026-12-28T00:00:00Z", "verdict": V_LIKELY, "patch": "p"}]
        self.assertEqual(len(history_stats.unsafe_stretches(log)), 1)
        log[0]["withdrawn"] = "why"
        self.assertEqual(history_stats.unsafe_stretches(log), [])

    def test_guide_links_and_italics_render(self):
        self.assertIn('<a href="/a/">x</a>', mods_mod.md_to_html("See [x](/a/)."))
        self.assertIn("<em>Enhanced</em>", mods_mod.md_to_html("marked *Enhanced* now"))
        self.assertEqual(mods_mod.md_plain("*A* and **B** 2 * 3"), "A and B 2 * 3")


if __name__ == "__main__":
    unittest.main()
