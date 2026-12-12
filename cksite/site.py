"""Site assembly: classify, render every page, write files."""
from __future__ import annotations

import shutil
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

from . import pages
from .config import Config
from .layout import Context, SeriesGroup
from .mascot import favicon_svg
from .videos import Video, classify

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


def make_context(config: Config, videos: list[Video]) -> Context:
    """Group videos by series, dropping series that have no videos."""
    buckets: dict[str, list[Video]] = {s.slug: [] for s in config.all_series()}
    for v in videos:
        buckets[classify(v.raw_title, config).slug].append(v)
    groups: list[SeriesGroup] = []
    for s in config.all_series():
        if buckets[s.slug]:
            groups.append(SeriesGroup(series=s, videos=buckets[s.slug], fig=len(groups) + 1))
    return Context(config=config, videos=videos, groups=groups)


def _write(out: Path, rel: str, content: str) -> None:
    target = out / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def sitemap_xml(ctx: Context) -> str:
    """Sitemap of every indexable page, with lastmod where dates are known."""
    entries: list[tuple[str, str | None]] = []
    newest = ctx.videos[0].published if ctx.videos and ctx.videos[0].published else None
    entries.append(("/", newest.strftime("%Y-%m-%d") if newest else None))
    entries.append(("/about/", None))
    for g in ctx.groups:
        dated = [v.published for v in g.videos if v.published]
        entries.append((g.path, max(dated).strftime("%Y-%m-%d") if dated else None))
    for v in ctx.videos:
        entries.append((v.path, v.published.strftime("%Y-%m-%d") if v.published else None))
    rows = []
    for path, lastmod in entries:
        lm = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
        rows.append(f"  <url><loc>{xml_escape(ctx.url(path))}</loc>{lm}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def build_site(config: Config, videos: list[Video], out: str | Path) -> list[str]:
    """Render the whole site into ``out``; returns the relative HTML paths written."""
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    ctx = make_context(config, videos)

    written: list[str] = []

    def page(rel: str, html: str) -> None:
        _write(out, rel, html)
        written.append(rel)

    page("index.html", pages.home(ctx))
    page("about/index.html", pages.about(ctx))
    for g in ctx.groups:
        page(f"series/{g.series.slug}/index.html", pages.series_page(ctx, g))
    for v in ctx.videos:
        page(f"videos/{v.id}/index.html", pages.video(ctx, v))
    page("404.html", pages.not_found(ctx))

    _write(out, "sitemap.xml", sitemap_xml(ctx))
    _write(out, "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {ctx.url('/sitemap.xml')}\n")
    shutil.copytree(STATIC_DIR, out / "assets")
    _write(out, "assets/favicon.svg", favicon_svg())
    return written
