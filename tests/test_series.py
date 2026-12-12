"""Series classification and video model tests."""
from __future__ import annotations

import unittest

from cksite.videos import clean_title, sort_videos
from tests.helpers import config, video


class ClassifyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = config()

    def slug(self, title: str) -> str:
        from cksite.videos import classify
        return classify(title, self.cfg).slug

    def test_examples(self):
        cases = {
            "Who Invented the Credit Card? The Dinner That Never Happened": "who-invented",
            "NORAD Santa Tracker Started With a Wrong Number": "who-invented",
            "AI Agents Explained Simply: Bolt Hires 5 AI Agents (Gone Wrong Ep 1)": "bolt",
            "I Asked My AI to Wrap the Presents": "bolt",
            "ChatGPT Memory Explained: Why AI Forgets Your Rules": "ai-explained",
            "Can AI Tell When It's Being Tested?": "ai-explained",
            "Google Pillowfort: Make a Game With AI": "ai-explained",
            "Knitting a scarf": "more",
            "WHO INVENTED zero": "who-invented",
        }
        for title, expected in cases.items():
            with self.subTest(title=title):
                self.assertEqual(self.slug(title), expected)

    def test_whole_word_matching(self):
        self.assertEqual(self.slug("An airplane landed"), "more")

    def test_first_match_wins(self):
        self.assertEqual(self.slug("History of AI"), "who-invented")


class VideoModelTests(unittest.TestCase):
    def test_clean_title(self):
        self.assertEqual(clean_title("Funny cat #shorts"), "Funny cat")
        self.assertEqual(clean_title("A #Shorts #ai b"), "A b")

    def test_iso_duration(self):
        self.assertEqual(video("a", "t", duration=516).iso_duration, "PT8M36S")
        self.assertEqual(video("a", "t", duration=3725).iso_duration, "PT1H2M5S")
        self.assertEqual(video("a", "t", duration=45).iso_duration, "PT45S")
        self.assertIsNone(video("a", "t", duration=None).iso_duration)

    def test_sort_newest_first_then_seed_order(self):
        a = video("a", "A", published="2026-01-01T00:00:00Z")
        b = video("b", "B", published="2026-02-01T00:00:00Z")
        from dataclasses import replace
        c = replace(video("c", "C", published=None), order=1)
        d = replace(video("d", "D", published=None), order=2)
        self.assertEqual([v.id for v in sort_videos([d, a, c, b])], ["b", "a", "c", "d"])


if __name__ == "__main__":
    unittest.main()
