"""Dated one-line answer at the top of every game status page."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import build  # noqa: E402


def data(verdict, fws, **extra):
    return {"verdict": verdict, "game": {"latest_patch": {"label": "1.2"}},
            "frameworks": [{"name": n, "short": n, "status": st} for n, st in fws], **extra}


class TestQuickAnswer(unittest.TestCase):
    def test_each_verdict_has_an_actionable_sentence(self):
        g = {"slug": "x", "name": "X"}
        self.assertIn("safe to update", build.quick_answer(g, data("Safe", [("A", "Safe")])))
        self.assertIn("probably safe", build.quick_answer(g, data("Likely safe", [("A", "Likely safe")])))
        self.assertIn("wait a few days", build.quick_answer(g, data("Just patched, wait", [("A", "Just patched, wait")])))
        s = build.quick_answer(g, data("Not ported yet", [("Script Hook V", "Not ported yet"), ("ASI", "Safe")]))
        self.assertTrue(s.startswith("Script Hook V doesn’t support 1.2"), s)
        self.assertIn("Don’t update", build.quick_answer(g, data("Breakage reported", [("A", "Breakage reported"), ("B", "Breakage reported")])))

    def test_date_prefers_hand_check(self):
        self.assertEqual(build.answer_date({"last_verified": "2026-12-12", "generated_at": "2026-12-13T01:00:00Z"}), "Dec 12, 2026")
        self.assertEqual(build.answer_date({"generated_at": "2026-12-03T01:00:00Z"}), "Dec 3, 2026")


if __name__ == "__main__":
    unittest.main()
