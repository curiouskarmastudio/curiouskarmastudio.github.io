"""Feed parsing and merging tests (no network)."""
from __future__ import annotations

import copy
import unittest

from tests import helpers  # noqa: F401  (sets sys.path)
import fetch_feed

FIXTURE = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015" xmlns:media="http://search.yahoo.com/mrss/" xmlns="http://www.w3.org/2005/Atom">
 <entry>
  <id>yt:video:NEWVIDEO001</id><yt:videoId>NEWVIDEO001</yt:videoId>
  <title>Brand new long video</title>
  <link rel="alternate" href="https://www.youtube.com/watch?v=NEWVIDEO001"/>
  <published>2026-12-13T10:00:00+00:00</published>
  <media:group><media:title>x</media:title><media:description>Fresh description.</media:description></media:group>
 </entry>
 <entry>
  <id>yt:video:NEWSHORT001</id><yt:videoId>NEWSHORT001</yt:videoId>
  <title>Quick one</title>
  <link rel="alternate" href="https://www.youtube.com/shorts/NEWSHORT001"/>
  <published>2026-12-13T09:00:00+00:00</published>
  <media:group><media:description></media:description></media:group>
 </entry>
 <entry>
  <id>yt:video:TAGSHORT002</id><yt:videoId>TAGSHORT002</yt:videoId>
  <title>Tagged #Shorts</title>
  <link rel="alternate" href="https://www.youtube.com/watch?v=TAGSHORT002"/>
  <published>2026-12-13T08:00:00+00:00</published>
  <media:group><media:description>d</media:description></media:group>
 </entry>
 <entry>
  <id>yt:video:OLDVIDEO001</id><yt:videoId>OLDVIDEO001</yt:videoId>
  <title>Renamed title</title>
  <link rel="alternate" href="https://www.youtube.com/watch?v=OLDVIDEO001"/>
  <published>2026-12-01T10:00:00+00:00</published>
  <media:group><media:description>Updated text</media:description></media:group>
 </entry>
</feed>
"""

EXISTING = [
    {"id": "OLDVIDEO001", "title": "Old title", "kind": "video", "published": None,
     "duration_seconds": 300, "description": ""},
    {"id": "GONEFROMFEED", "title": "Not in feed anymore", "kind": "short", "published": None,
     "duration_seconds": None, "description": ""},
]


class FeedTests(unittest.TestCase):
    def test_parse(self):
        items = {i["id"]: i for i in fetch_feed.parse_feed(FIXTURE)}
        self.assertEqual(len(items), 4)
        self.assertEqual(items["NEWVIDEO001"]["kind"], "video")
        self.assertEqual(items["NEWVIDEO001"]["description"], "Fresh description.")
        self.assertEqual(items["NEWSHORT001"]["kind"], "short")
        self.assertEqual(items["TAGSHORT002"]["kind"], "short")
        self.assertEqual(items["OLDVIDEO001"]["published"], "2026-12-01T10:00:00+00:00")

    def test_merge(self):
        before = copy.deepcopy(EXISTING)
        merged = fetch_feed.merge(EXISTING, fetch_feed.parse_feed(FIXTURE))
        self.assertEqual(EXISTING, before, "input must not be mutated")
        by_id = {v["id"]: v for v in merged}
        self.assertEqual(len(merged), 5)
        self.assertIn("NEWVIDEO001", by_id)
        self.assertIsNone(by_id["NEWVIDEO001"]["duration_seconds"])
        self.assertIn("GONEFROMFEED", by_id, "nothing is ever deleted")
        old = by_id["OLDVIDEO001"]
        self.assertEqual(old["title"], "Renamed title")
        self.assertEqual(old["description"], "Updated text")
        self.assertEqual(old["published"], "2026-12-01T10:00:00+00:00")
        self.assertEqual(old["duration_seconds"], 300, "existing duration kept")

    def test_merge_idempotent(self):
        once = fetch_feed.merge(EXISTING, fetch_feed.parse_feed(FIXTURE))
        twice = fetch_feed.merge(once, fetch_feed.parse_feed(FIXTURE))
        self.assertEqual(once, twice)


if __name__ == "__main__":
    unittest.main()
