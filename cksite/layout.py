"""Shared page chrome: <head>, header, footer, GTM, social tags."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .config import Config, Series
from .markup import esc, jsonld, truncate
from .mascot import bolt_icon
from .videos import Video

FONTS_URL = ("https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800"
             "&family=Space+Grotesk:wght@400;500;700&display=swap")

YT_ICON = ('<svg class="icon" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false">'
           '<path fill="currentColor" d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12 31 31 0 0 0 1 16.8a3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1c.4-1.600.5-3.200.5-4.800s-.1-3.200-.5-4.800zM9.800 15V9l5.200 3z"/></svg>')
IG_ICON = ('<svg class="icon" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false">'
           '<path fill="none" stroke="currentColor" stroke-width="2" d="M7 3h10a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4z"/>'
           '<circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/>'
           '<circle cx="17.500" cy="6.500" r="1.200" fill="currentColor"/></svg>')


@dataclass
class SeriesGroup:
    """A series together with its (sorted) videos and its figure number."""

    series: Series
    videos: list[Video]
    fig: int

    @property
    def path(self) -> str:
        return f"/series/{self.series.slug}/"


@dataclass
class Context:
    """Everything page renderers need."""

    config: Config
    videos: list[Video]
    groups: list[SeriesGroup]

    def group_of(self, video: Video) -> SeriesGroup:
        for g in self.groups:
            if video in g.videos:
                return g
        raise KeyError(video.id)

    def url(self, path: str) -> str:
        return self.config.base + path


def gtm_head(gtm_id: str) -> str:
    g = esc(gtm_id)
    return ("<!-- Google Tag Manager -->\n"
            "<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':\n"
            "new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],\n"
            "j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=\n"
            "'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);\n"
            f"}})(window,document,'script','dataLayer','{g}');</script>\n"
            "<!-- End Google Tag Manager -->")


def ga4_head(ga4_id: str) -> str:
    """Direct gtag.js snippet; empty when no GA4 id is configured."""
    if not ga4_id:
        return ""
    g = esc(ga4_id)
    return ("\n<!-- Google Analytics 4 -->\n"
            f'<script async src="https://www.googletagmanager.com/gtag/js?id={g}"></script>\n'
            "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
            f"gtag('js',new Date());gtag('config','{g}');</script>\n"
            "<!-- End Google Analytics 4 -->")


def gtm_noscript(gtm_id: str) -> str:
    g = esc(gtm_id)
    return ("<!-- Google Tag Manager (noscript) -->\n"
            f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={g}" '
            'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>\n'
            "<!-- End Google Tag Manager (noscript) -->")


def subscribe_link(cfg: Config, location: str, label: str = "Subscribe on YouTube",
                   css: str = "btn btn-primary") -> str:
    """A subscribe link instrumented for the dataLayer via data attributes."""
    return (f'<a class="{esc(css)}" href="{esc(cfg.subscribe_url)}" target="_blank" rel="noopener" '
            f'data-subscribe data-location="{esc(location)}">{YT_ICON}<span>{esc(label)}</span></a>')


def instagram_link(cfg: Config, css: str = "btn btn-ghost", label: str = "Follow on Instagram") -> str:
    """Instagram link; empty string unless ``instagram_url`` is configured."""
    if not cfg.instagram_url:
        return ""
    return (f'<a class="{esc(css)}" href="{esc(cfg.instagram_url)}" target="_blank" '
            f'rel="noopener me">{IG_ICON}<span>{esc(label)}</span></a>')


def _header(ctx: Context) -> str:
    cfg = ctx.config
    links = "".join(f'<li><a href="{esc(g.path)}">{esc(g.series.name)}</a></li>'
                    for g in ctx.groups)
    return (
        '<a class="skip" href="#main">Skip to content</a>\n'
        '<header class="site-header"><div class="wrap bar">'
        f'<a class="brand" href="/">{bolt_icon(38)}<span>{esc(cfg.site_name)}</span></a>'
        f'<nav aria-label="Main"><ul>{links}<li><a href="/about/">About</a></li></ul></nav>'
        f'{subscribe_link(cfg, "header", "Subscribe", "btn btn-small")}'
        '</div></header>'
    )


def _footer(ctx: Context) -> str:
    cfg = ctx.config
    ig = instagram_link(cfg, "social-link", "Instagram")
    return (
        '<footer class="site-footer"><div class="wrap foot">'
        f'<p class="foot-name">{esc(cfg.site_name)}</p>'
        f'<p class="muted">{esc(cfg.tagline)}</p>'
        '<ul class="social">'
        f'<li><a class="social-link" href="{esc(cfg.youtube_url)}" target="_blank" rel="noopener me">{YT_ICON}<span>YouTube</span></a></li>'
        + (f'<li>{ig}</li>' if ig else '')
        + f'<li><a class="social-link" href="/about/"><span>About</span></a></li></ul>'
        f'<p class="fine">&copy; {esc(cfg.site_name)}. Videos play from YouTube.</p>'
        '</div></footer>'
    )


def render_page(ctx: Context, *, title: str, description: str, path: str, body: str,
                image: str | None = None, og_type: str = "website",
                structured: Sequence[dict] = (), noindex: bool = False) -> str:
    """Wrap ``body`` (trusted, already-escaped markup) in the full document."""
    cfg = ctx.config
    full_title = title if title == cfg.site_name else f"{title} | {cfg.site_name}"
    desc = truncate(description, 160)
    canonical = ctx.url(path)
    img = image or cfg.avatar_url
    card = "summary_large_image" if image else "summary"
    ld = "\n".join(jsonld(d) for d in structured)
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}<link rel="canonical" href="{esc(canonical)}">
<meta name="google-site-verification" content="{esc(cfg.google_site_verification)}">
<meta name="theme-color" content="#17123d">
<meta property="og:site_name" content="{esc(cfg.site_name)}">
<meta property="og:type" content="{esc(og_type)}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(img)}">
<meta name="twitter:card" content="{card}">
<meta name="twitter:title" content="{esc(full_title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{esc(img)}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{esc(FONTS_URL)}">
<link rel="stylesheet" href="/assets/site.css">
{gtm_head(cfg.gtm_id)}{ga4_head(cfg.ga4_id)}
{ld}
</head>
<body>
{gtm_noscript(cfg.gtm_id)}
{_header(ctx)}
<main id="main" class="wrap">
{body}
</main>
{_footer(ctx)}
<script src="/assets/site.js" defer></script>
</body>
</html>
"""
