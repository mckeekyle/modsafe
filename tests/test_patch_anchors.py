"""Each patch has its own anchored section on the game's history page, linked from /patches/ and the home list."""
from __future__ import annotations

import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import build  # noqa: E402
import patches  # noqa: E402


def game_data():
    fw = [{"id": "a", "name": "Alpha", "short": "A", "status": "Safe", "tracked": True, "sensitive": True}]
    hist = [{"label": "Patch 2.51", "version": "2.51", "published_at": "2026-12-08T10:00:00Z", "url": "u1", "title": "t1", "frameworks": fw},
            {"label": "Patch 2.5", "version": "2.5", "published_at": "2026-10-22T10:00:00Z", "url": "u2", "title": "t2", "frameworks": fw}]
    g = {"slug": "x-game", "name": "X Game", "short": "X"}
    d = {"verdict": "Safe", "frameworks": fw, "history": hist, "verdict_log": [],
         "game": {"latest_patch": dict(hist[0])}}
    return g, d


class TestPatchAnchors(unittest.TestCase):
    def test_anchor_is_stable(self):
        self.assertEqual(patches.patch_anchor({"version": "2.51", "label": "Patch 2.51"}), "patch-2.51")

    def test_rows_link_to_history_sections(self):
        g, d = game_data()
        items = patches.collect_patches([(g, d)], now=datetime(2026, 12, 13, tzinfo=timezone.utc))
        self.assertEqual([i["anchor"] for i in items], ["patch-2.51", "patch-2.5"])
        html = build.patch_rows(items, now=datetime(2026, 12, 13, tzinfo=timezone.utc))
        self.assertIn('href="/x-game/history/#patch-2.51"', html)

    def test_history_page_has_question_sections(self):
        g, d = game_data()
        html = build.build_game_history(g, d)
        self.assertIn('id="patch-2.51"', html)
        self.assertIn("Is X Game Patch 2.51 safe for mods?", html)
        self.assertIn("What to do:", html)


if __name__ == "__main__":
    unittest.main()
