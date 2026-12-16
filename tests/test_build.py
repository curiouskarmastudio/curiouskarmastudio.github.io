"""Build-level tests: structure, SEO tags, escaping, sitemap, Instagram."""
from __future__ import annotations

import json
import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from tests.helpers import build, config, fixture_videos, video


class _Scan(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.h1 = 0
        self.ld: list[str] = []
        self._in_ld = False
        self.metas: list[dict] = []
        self.links: list[dict] = []
        self.in_head = False
        self.gtm_in_head = False
        self.noscript_gtm = False
        self._in_noscript = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "head":
            self.in_head = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "link":
            self.links.append(a)
        elif tag == "noscript":
            self._in_noscript = True
        elif tag == "iframe" and self._in_noscript and "GTM-PRCVF5GR" in a.get("src", ""):
            self.noscript_gtm = True
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in_ld = True
            self.ld.append("")

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
        elif tag == "script":
            self._in_ld = False
        elif tag == "noscript":
            self._in_noscript = False

    def handle_data(self, data):
        if self._in_ld:
            self.ld[-1] += data
        elif self.in_head and "GTM-PRCVF5GR" in data:
            self.gtm_in_head = True


def scan(path: Path) -> tuple[_Scan, str]:
    text = path.read_text(encoding="utf-8")
    s = _Scan()
    s.feed(text)
    return s, text


class BuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls._tmp.name)
        cls.cfg = config(ga4_id="G-VJYPNY3L2Y")
        cls.videos = fixture_videos()
        cls.pages = build(cls.cfg, cls.videos, cls.out)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_expected_pages_exist(self):
        self.assertIn("index.html", self.pages)
        self.assertIn("404.html", self.pages)
        self.assertIn("about/index.html", self.pages)
        for v in self.videos:
            self.assertIn(f"videos/{v.id}/index.html", self.pages)
        for name in ("sitemap.xml", "robots.txt", "assets/site.css", "assets/site.js", "assets/favicon.svg"):
            self.assertTrue((self.out / name).exists(), name)

    def test_every_page_has_required_tags(self):
        for rel in self.pages:
            with self.subTest(page=rel):
                s, text = scan(self.out / rel)
                self.assertTrue(text.startswith("<!DOCTYPE html>\n<html lang=\"en\">"))
                self.assertTrue(s.gtm_in_head, "GTM snippet in head")
                self.assertTrue(s.noscript_gtm, "GTM noscript iframe")
                self.assertEqual(s.h1, 1)
                self.assertTrue(any(m.get("name") == "google-site-verification"
                                    and m.get("content") == self.cfg.google_site_verification for m in s.metas))
                self.assertTrue(any(l.get("rel") == "canonical" and l.get("href", "").startswith("https://")
                                    for l in s.links))
                self.assertTrue(any(m.get("property") == "og:title" for m in s.metas))
                self.assertTrue(any(m.get("name") == "twitter:card" for m in s.metas))
                self.assertEqual(text.count("googletagmanager.com/gtag/js?id=G-VJYPNY3L2Y"), 1)
                self.assertEqual(text.count("gtag('config','G-VJYPNY3L2Y')"), 1)

    def test_no_gtag_when_ga4_id_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            cfg = config(ga4_id="")
            pages = build(cfg, self.videos, out)
            for rel in pages:
                text = (out / rel).read_text(encoding="utf-8")
                self.assertNotIn("gtag/js", text, rel)
                self.assertNotIn("gtag(", text, rel)
                self.assertIn("GTM-PRCVF5GR", text, rel)

    def test_ga4_id_validation(self):
        from cksite.config import load_config
        base = json.loads((Path(__file__).resolve().parent.parent / "site.config.json").read_text())
        for bad in ("UA-1", "G-abc", "G-", "G-A B"):
            with tempfile.TemporaryDirectory() as tmp:
                p = Path(tmp) / "c.json"
                p.write_text(json.dumps({**base, "ga4_id": bad}))
                with self.assertRaises(ValueError, msg=bad):
                    load_config(p)

    def test_unique_titles_and_descriptions(self):
        titles, descs = set(), set()
        for rel in self.pages:
            s, text = scan(self.out / rel)
            t = re.search(r"<title>(.*?)</title>", text).group(1)
            d = next(m["content"] for m in s.metas if m.get("name") == "description")
            self.assertNotIn(t, titles, rel)
            self.assertNotIn(d, descs, rel)
            titles.add(t)
            descs.add(d)

    def test_json_ld_parses(self):
        for rel in self.pages:
            s, _ = scan(self.out / rel)
            for block in s.ld:
                json.loads(block)
        s, _ = scan(self.out / "videos/LONGVID0001/index.html")
        types = [json.loads(b)["@type"] for b in s.ld]
        self.assertEqual(types, ["VideoObject", "BreadcrumbList"])
        vo = json.loads(s.ld[0])
        self.assertEqual(vo["duration"], "PT8M36S")
        self.assertEqual(vo["uploadDate"], "2026-03-02T10:00:00Z")
        self.assertTrue(vo["thumbnailUrl"].startswith("https://i.ytimg.com/vi/"))

    def test_json_ld_omits_duration_when_unknown(self):
        s, _ = scan(self.out / "videos/NODURVID001/index.html")
        types = [json.loads(b)["@type"] for b in s.ld]
        self.assertEqual(types, ["VideoObject", "BreadcrumbList"])
        vo = json.loads(s.ld[0])
        self.assertNotIn("duration", vo)
        self.assertEqual(vo["name"], "Video without duration")

    def test_sitemap_lists_every_page_and_only_https_site_urls(self):
        xml = (self.out / "sitemap.xml").read_text(encoding="utf-8")
        locs = re.findall(r"<loc>(.*?)</loc>", xml)
        base = self.cfg.site_url
        for loc in locs:
            self.assertTrue(loc.startswith(base), loc)
            self.assertTrue(loc.startswith("https://"))
        for rel in self.pages:
            if rel == "404.html":
                continue
            url = base + "/" + rel.removesuffix("index.html")
            self.assertIn(url, locs, rel)
        self.assertEqual(len(locs), len(self.pages) - 1)
        robots = (self.out / "robots.txt").read_text()
        self.assertIn("Allow: /", robots)
        self.assertIn(f"Sitemap: {base}/sitemap.xml", robots)

    def test_no_bear_and_bunny(self):
        for rel in self.pages:
            self.assertNotIn("Bear & Bunny", (self.out / rel).read_text(encoding="utf-8"))
            self.assertNotIn("Bear &amp; Bunny", (self.out / rel).read_text(encoding="utf-8"))

    def test_instagram_absent_when_empty(self):
        cfg = config(instagram_url="")
        with tempfile.TemporaryDirectory() as tmp:
            pages = build(cfg, fixture_videos(), Path(tmp))
            for rel in pages:
                text = (Path(tmp) / rel).read_text(encoding="utf-8").lower()
                self.assertNotIn("instagram", text, rel)

    def test_instagram_present_when_set(self):
        url = "https://www.instagram.com/curiouskarma/"
        cfg = config(instagram_url=url)
        with tempfile.TemporaryDirectory() as tmp:
            build(cfg, fixture_videos(), Path(tmp))
            home =(Path(tmp) / "index.html").read_text(encoding="utf-8")
            self.assertIn(url, home)
            self.assertIn("Follow on Instagram", home)
            self.assertIn(url, (Path(tmp) / "about/index.html").read_text(encoding="utf-8"))

    def test_hidden_ids_not_published(self):
        from cksite.videos import load_videos
        hidden = "LONGVID0001"
        cfg = config(hidden_ids=frozenset({hidden}))
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "videos.json"
            data.write_text(json.dumps([
                {"id": v.id, "title": v.raw_title, "kind": v.kind,
                 "published": v.published.isoformat() if v.published else None,
                 "duration_seconds": v.duration_seconds, "description": v.description}
                for v in self.videos]), encoding="utf-8")
            loaded = load_videos(data, cfg.hidden_ids)
            self.assertNotIn(hidden, [v.id for v in loaded])
            pages = build(cfg, loaded, Path(tmp) / "site")
            self.assertNotIn(f"videos/{hidden}/index.html", pages)

    def test_html_escaping(self):
        nasty = 'Who Invented <script>alert("x")</script> & \'quotes\' </script>'
        vids = [video("abc123XYZ_-", nasty, description='Line <b>one</b>\n\nTwo "q"')]
        with tempfile.TemporaryDirectory() as tmp:
            build(self.cfg, vids, Path(tmp))
            for rel in ("videos/abc123XYZ_-/index.html", "index.html"):
                text = (Path(tmp) / rel).read_text(encoding="utf-8")
                text = re.sub(r'<script type="application/ld\+json">.*?</script>', "", text, flags=re.S)
                self.assertNotIn("<script>alert", text)
                self.assertIn("&lt;script&gt;alert(&quot;x&quot;)", text)
            page = (Path(tmp) / "videos/abc123XYZ_-/index.html").read_text(encoding="utf-8")
            s, _ = scan(Path(tmp) / "videos/abc123XYZ_-/index.html")
            self.assertEqual(json.loads(s.ld[0])["name"], nasty)
            self.assertNotIn("</script>alert", page)
            self.assertIn("<\\/script>", page)
            self.assertNotIn("<b>one</b>", page)

    def test_facade_and_hashtag_stripping(self):
        vids = [video("sh0rtVid_01", "Funny short #shorts", kind="short")]
        with tempfile.TemporaryDirectory() as tmp:
            build(self.cfg, vids, Path(tmp))
            page = (Path(tmp) / "videos/sh0rtVid_01/index.html").read_text(encoding="utf-8")
            self.assertIn("<h1 class=\"scribble\"><span>Funny short</span></h1>", page)
            self.assertIn('data-video-id="sh0rtVid_01"', page)
            self.assertIn("Watch on YouTube", page)
            self.assertIn("data-subscribe", page)

    def test_site_js_events(self):
        js = (self.out / "assets/site.js").read_text()
        self.assertIn("dataLayer.push({ event: 'subscribe_click'", js)
        self.assertIn("dataLayer.push({ event: 'video_play'", js)
        self.assertNotIn("gtag('event'", js)
        self.assertIn("youtube-nocookie.com/embed/", js)


if __name__ == "__main__":
    unittest.main()
