"""Video model, loading, sorting and series classification."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .config import Config, Series

_HASHTAG = re.compile(r"\s*#\w+")
_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def clean_title(title: str) -> str:
    """Remove hashtags such as ``#shorts`` from a title for display."""
    cleaned = _HASHTAG.sub("", title).strip()
    return re.sub(r"\s{2,}", " ", cleaned) or title.strip()


def parse_date(value: str | None) -> datetime | None:
    """Parse an ISO-8601 timestamp into an aware UTC datetime."""
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


@dataclass(frozen=True)
class Video:
    """One YouTube upload (long-form video or Short)."""

    id: str
    raw_title: str
    kind: str
    published: datetime | None
    duration_seconds: int | None
    description: str
    order: int = 0

    @property
    def title(self) -> str:
        return clean_title(self.raw_title)

    @property
    def is_short(self) -> bool:
        return self.kind == "short"

    @property
    def path(self) -> str:
        return f"/videos/{self.id}/"

    @property
    def watch_url(self) -> str:
        return f"https://www.youtube.com/watch?v={self.id}"

    @property
    def embed_url(self) -> str:
        return f"https://www.youtube-nocookie.com/embed/{self.id}"

    @property
    def thumb_url(self) -> str:
        return f"https://i.ytimg.com/vi/{self.id}/hqdefault.jpg"

    @property
    def date_label(self) -> str:
        """Human date like ``Dec 12, 2026`` or empty if unknown."""
        p = self.published
        return f"{_MONTHS[p.month - 1]} {p.day}, {p.year}" if p else ""

    @property
    def duration_label(self) -> str:
        """``m:ss`` / ``h:mm:ss`` or empty if unknown."""
        s = self.duration_seconds
        if s is None:
            return ""
        h, rem = divmod(s, 3600)
        m, sec = divmod(rem, 60)
        return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"

    @property
    def iso_duration(self) -> str | None:
        """ISO 8601 duration (``PT8M36S``) or None if unknown."""
        s = self.duration_seconds
        if s is None:
            return None
        h, rem = divmod(s, 3600)
        m, sec = divmod(rem, 60)
        return "PT" + (f"{h}H" if h else "") + (f"{m}M" if m else "") + f"{sec}S"

    def paragraphs(self) -> list[str]:
        """Description split into non-empty paragraphs."""
        return [p.strip() for p in re.split(r"\n\s*\n", self.description or "")
                if p.strip()]


def sort_videos(videos: Iterable[Video]) -> list[Video]:
    """Newest first where the date is known, then the rest in seed order."""
    items = list(videos)
    dated = sorted((v for v in items if v.published),
                   key=lambda v: (v.published, -v.order), reverse=True)
    undated = sorted((v for v in items if not v.published), key=lambda v: v.order)
    return dated + undated


def load_videos(path: str | Path, hidden: Iterable[str] = ()) -> list[Video]:
    """Load ``videos.json``, drop hidden ids and return them sorted."""
    hidden_ids = set(hidden)
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    out: list[Video] = []
    for i, item in enumerate(raw):
        if item["id"] in hidden_ids:
            continue
        out.append(Video(
            id=item["id"],
            raw_title=item["title"],
            kind="short" if item.get("kind") == "short" else "video",
            published=parse_date(item.get("published")),
            duration_seconds=item.get("duration_seconds"),
            description=item.get("description") or "",
            order=i,
        ))
    return sort_videos(out)


def _keyword_re(keyword: str) -> re.Pattern[str]:
    # Whole-word match that tolerates a plural suffix ("agent" ~ "agents").
    return re.compile(r"(?<!\w)" + re.escape(keyword.lower()) + r"(?:s|es)?(?!\w)")


def classify(title: str, config: Config) -> Series:
    """Return the first series whose keyword matches ``title`` (case-insensitive)."""
    text = clean_title(title).lower()
    for series in config.series:
        if any(_keyword_re(k).search(text) for k in series.keywords):
            return series
    return config.fallback_series
