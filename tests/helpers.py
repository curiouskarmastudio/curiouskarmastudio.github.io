"""Shared test helpers."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from cksite.config import Config, load_config  # noqa: E402
from cksite.site import build_site  # noqa: E402
from cksite.videos import Video, parse_date, sort_videos  # noqa: E402


def config(**overrides) -> Config:
    from dataclasses import replace
    return replace(load_config(ROOT / "site.config.json"), **overrides)


def fixture_videos() -> list[Video]:
    """Small fixed video list for build tests; independent of data/videos.json.

    Returns a fresh list each call, sorted newest first like the real loader.
    """
    return sort_videos([
        video("LONGVID0001", "Long video #ai", kind="video",
              published="2026-03-02T10:00:00Z", duration=516,
              description="First paragraph of the long video.\n\nSecond paragraph."),
        video("NODURVID001", "Video without duration", kind="video",
              published="2026-02-01T10:00:00Z", duration=None),
        video("SHORTVID001", "Short clip #shorts", kind="short",
              published="2026-01-15T10:00:00Z", duration=45),
    ])


def build(cfg: Config, videos: list[Video], out: Path) -> list[str]:
    return build_site(cfg, videos, out)


def video(id_: str, title: str, kind: str = "video", published: str | None = "2026-01-01T00:00:00Z",
          duration: int | None = 61, description: str = "") -> Video:
    return Video(id=id_, raw_title=title, kind=kind, published=parse_date(published),
                 duration_seconds=duration, description=description)
