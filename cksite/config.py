"""Site configuration loading."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Series:
    """A content series; titles are matched against its keywords."""

    slug: str
    name: str
    blurb: str
    keywords: tuple[str, ...] = ()


@dataclass(frozen=True)
class Config:
    """Typed view of ``site.config.json``."""

    site_url: str
    site_name: str
    tagline: str
    channel_id: str
    youtube_url: str
    subscribe_url: str
    avatar_url: str
    gtm_id: str
    google_site_verification: str
    series: tuple[Series, ...]
    fallback_series: Series
    instagram_url: str = ""
    hidden_ids: frozenset[str] = field(default_factory=frozenset)

    @property
    def base(self) -> str:
        """Site URL without trailing slash."""
        return self.site_url.rstrip("/")

    def all_series(self) -> tuple[Series, ...]:
        """Rule series followed by the fallback."""
        return self.series + (self.fallback_series,)


def _series(raw: dict[str, Any]) -> Series:
    return Series(
        slug=raw["slug"],
        name=raw["name"],
        blurb=raw.get("blurb", ""),
        keywords=tuple(raw.get("keywords", ())),
    )


def load_config(path: str | Path) -> Config:
    """Read and validate the JSON config file at ``path``."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return Config(
        site_url=raw["site_url"],
        site_name=raw["site_name"],
        tagline=raw["tagline"],
        channel_id=raw["channel_id"],
        youtube_url=raw["youtube_url"],
        subscribe_url=raw["subscribe_url"],
        instagram_url=raw.get("instagram_url", "") or "",
        avatar_url=raw["avatar_url"],
        gtm_id=raw["gtm_id"],
        google_site_verification=raw["google_site_verification"],
        series=tuple(_series(s) for s in raw.get("series", ())),
        fallback_series=_series(
            raw.get("fallback_series")
            or {"slug": "more", "name": "More", "blurb": ""}
        ),
        hidden_ids=frozenset(raw.get("hidden_ids", ())),
    )
