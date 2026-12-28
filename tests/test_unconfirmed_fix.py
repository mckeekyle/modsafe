"""A new release must not silently erase a hand-checked breakage warning (CET 1.40.0, 2026-12-28)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import build  # noqa: E402
from status_logic import apply_hand_checks  # noqa: E402

CHECK = {"framework": "cet", "patch_label": "Patch 2.51", "status": "Breakage reported", "text": "Crashes.",
         "release_at_check": "2026-12-14T15:09:31Z", "checked": "2026-12-27", "sources": ["https://example.com/1"]}


def fw(status="Safe", released="2026-12-28T11:56:34Z"):
    return {"id": "cet", "name": "Cyber Engine Tweaks", "short": "CET", "status": status, "reason": "r.",
            "release_tag": "v1.40.0", "release_published_at": released}


def run(f, label="Patch 2.51", **check):
    return apply_hand_checks([f], {"label": label}, [{**CHECK, **check}])[0]


class TestUnconfirmedFix(unittest.TestCase):
    def test_new_release_caps_at_likely_safe(self):
        out = run(fw())
        self.assertEqual(out["status"], "Likely safe")
        self.assertIn("v1.40.0", out["unconfirmed_fix"]["note"])
        self.assertNotIn("hand_check", out)

    def test_never_raises_a_verdict(self):
        self.assertEqual(run(fw("Breakage reported"))["status"], "Breakage reported")

    def test_same_release_keeps_the_warning(self):
        self.assertEqual(run(fw(released=CHECK["release_at_check"]))["status"], "Breakage reported")

    def test_new_patch_or_other_kind_of_check_still_expires(self):
        self.assertNotIn("unconfirmed_fix", run(fw(), label="Patch 2.52"))
        out = run(fw(), status="Not ported yet")
        self.assertEqual(out["status"], "Safe")
        self.assertNotIn("unconfirmed_fix", out)

    def test_page_does_not_claim_no_breakage(self):
        d = {"verdict": "Likely safe", "frameworks": [run(fw())], "game": {"latest_patch": {"label": "Patch 2.51"}}}
        for line in (build.quick_answer({}, d), build.verdict_sentence({}, d)):
            self.assertIn("hasn’t confirmed", line)
            self.assertNotIn("No breakage", line)
            self.assertNotIn("No sign of trouble", line)


if __name__ == "__main__":
    unittest.main()
