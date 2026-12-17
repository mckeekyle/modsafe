"""A failed silverlock.org fetch reuses the last good reading instead of flipping Safe -> Likely safe."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import update  # noqa: E402


class TestOfficialFallback(unittest.TestCase):
    FW = {"id": "f4se", "official_page": "https://f4se.silverlock.org/"}
    GOOD = {"runtime": "1.11.240", "build": "0.7.9", "supports_current": True, "page": "https://f4se.silverlock.org/"}

    def test_fetch_failure_uses_fallback(self):
        with mock.patch.object(update, "http_get_text", side_effect=OSError("timeout")):
            self.assertEqual(update.official_support(self.FW, {"tag_name": "v0.7.9"}, None, self.GOOD), self.GOOD)
            self.assertIsNone(update.official_support(self.FW, {"tag_name": "v0.7.9"}, None))

    def test_unparseable_page_uses_fallback(self):
        with mock.patch.object(update, "http_get_text", return_value="<html>maintenance</html>"):
            self.assertEqual(update.official_support(self.FW, {"tag_name": "v0.7.9"}, None, self.GOOD), self.GOOD)

    def test_last_official_needs_same_patch_and_tag(self):
        data = {"game": {"latest_patch": {"label": "U1", "published_at": "2026-08-18T00:00:00Z"}},
                "frameworks": [{"id": "f4se", "release_tag": "v0.7.9", "official": self.GOOD}]}
        latest = {"label": "U1", "published_at": "2026-08-18T00:00:00Z"}
        with mock.patch.object(update.Path, "read_text", return_value=__import__("json").dumps(data)):
            self.assertEqual(update.last_official("fallout-4", "f4se", latest, {"tag_name": "v0.7.9"}), self.GOOD)
            self.assertIsNone(update.last_official("fallout-4", "f4se", latest, {"tag_name": "v0.8.0"}))
            self.assertIsNone(update.last_official("fallout-4", "f4se", {**latest, "label": "U2"}, {"tag_name": "v0.7.9"}))


if __name__ == "__main__":
    unittest.main()
