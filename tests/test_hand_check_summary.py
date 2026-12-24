"""A hand-check can carry its own top line, for breakage that didn't start with the current patch."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import build  # noqa: E402


def data(*fws):
    return {"verdict": "Breakage reported", "frameworks": list(fws), "game": {"latest_patch": {"label": "SteamOS 3.9.10"}}}


def fw(name, summary=None):
    return {"name": name, "short": name, "status": "Breakage reported", "hand_check": {"summary": summary} if summary else {}}


class TestHandCheckSummary(unittest.TestCase):
    def test_summary_replaces_generic_line(self):
        d = data(fw("Decky", "Broken since Dec 16."))
        self.assertEqual(build.quick_answer({}, d), "Broken since Dec 16.")
        self.assertIn("Broken since Dec 16.", build.verdict_sentence({}, d))
        self.assertNotIn("after SteamOS 3.9.10", build.verdict_sentence({}, d))

    def test_generic_line_without_summary_or_with_two(self):
        self.assertIn("broke after SteamOS 3.9.10", build.quick_answer({}, data(fw("Decky"))))
        self.assertIn("broke after SteamOS 3.9.10", build.quick_answer({}, data(fw("A", "x"), fw("B"))))


if __name__ == "__main__":
    unittest.main()
