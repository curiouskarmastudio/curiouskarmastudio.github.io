#!/usr/bin/env python3
"""Build the Curious Karma Studio static site into ``_site/``."""
from __future__ import annotations

import argparse
from pathlib import Path

from cksite.config import load_config
from cksite.site import build_site
from cksite.videos import load_videos

ROOT = Path(__file__).resolve().parent


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(ROOT / "_site"), help="output directory")
    ap.add_argument("--config", default=str(ROOT / "site.config.json"))
    ap.add_argument("--data", default=str(ROOT / "data" / "videos.json"))
    args = ap.parse_args(argv)

    config = load_config(args.config)
    videos = load_videos(args.data, config.hidden_ids)
    pages = build_site(config, videos, args.out)
    print(f"Built {len(pages)} pages from {len(videos)} videos into {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
