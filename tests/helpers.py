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
from cksite.videos import Video, load_videos, parse_date  # noqa: E402


def config(**overrides) -> Config:
    from dataclasses import replace
    return replace(load_config(ROOT / "site.config.json"), **overrides)


def real_videos(cfg: Config) -> list[Video]:
    return load_videos(ROOT / "data" / "videos.json", cfg.hidden_ids)


def build(cfg: Config, videos: list[Video], out: Path) -> list[str]:
    return build_site(cfg, videos, out)


def video(id_: str, title: str, kind: str = "video", published: str | None = "2026-01-01T00:00:00Z",
          duration: int | None = 61, description: str = "") -> Video:
    return Video(id=id_, raw_title=title, kind=kind, published=parse_date(published),
                 duration_seconds=duration, description=description)
