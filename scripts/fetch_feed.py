#!/usr/bin/env python3
"""Merge the channel's public YouTube Atom feed into ``data/videos.json``.

``parse_feed`` and ``merge`` are pure (testable with a fixture string);
``main`` is a thin network wrapper that exits non-zero on failure without
touching the data file.
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
FEED_URL = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}


def _text(entry: ET.Element, path: str) -> str:
    node = entry.find(path, NS)
    return (node.text or "").strip() if node is not None and node.text else ""


def parse_feed(xml_text: str) -> list[dict[str, Any]]:
    """Parse Atom XML into video dicts (id, title, kind, published, description)."""
    root = ET.fromstring(xml_text)
    items: list[dict[str, Any]] = []
    for entry in root.findall("atom:entry", NS):
        vid = _text(entry, "yt:videoId")
        if not vid:
            continue
        title = _text(entry, "atom:title")
        link = entry.find("atom:link", NS)
        href = link.get("href", "") if link is not None else ""
        is_short = "/shorts/" in href or "#shorts" in title.lower()
        items.append({
            "id": vid,
            "title": title,
            "kind": "short" if is_short else "video",
            "published": _text(entry, "atom:published") or None,
            "description": _text(entry, "media:group/media:description"),
        })
    return items


def merge(existing: list[dict[str, Any]], fetched: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Add new ids, refresh title/description/published of known ones, never delete.

    Existing ``kind`` and ``duration_seconds`` are preserved. New items are
    placed first, in feed order (newest first).
    """
    result = [dict(v) for v in existing]
    index = {v["id"]: v for v in result}
    new_items: list[dict[str, Any]] = []
    for f in fetched:
        cur = index.get(f["id"])
        if cur is None:
            item = {"id": f["id"], "title": f["title"], "kind": f["kind"],
                    "published": f["published"], "duration_seconds": None,
                    "description": f["description"]}
            index[f["id"]] = item
            new_items.append(item)
        else:
            cur["title"] = f["title"] or cur.get("title", "")
            cur["description"] = f["description"] if f["description"] else cur.get("description", "")
            cur["published"] = f["published"] or cur.get("published")
    return new_items + result


def main(argv: list[str] | None = None) -> int:
    data_path = Path(argv[0]) if argv else ROOT / "data" / "videos.json"
    config = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
    url = FEED_URL.format(channel_id=config["channel_id"])
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            xml_text = resp.read().decode("utf-8")
        fetched = parse_feed(xml_text)
    except (urllib.error.URLError, OSError, ET.ParseError, UnicodeDecodeError) as exc:
        print(f"fetch_feed: failed: {exc}", file=sys.stderr)
        return 1
    existing = json.loads(data_path.read_text(encoding="utf-8"))
    merged = merge(existing, fetched)
    if merged != existing:
        data_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"fetch_feed: {len(fetched)} in feed, {len(merged) - len(existing)} new, {len(merged)} total")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
