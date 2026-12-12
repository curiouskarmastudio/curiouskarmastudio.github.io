"""Renderers for each page type. Each returns the full HTML document."""
from __future__ import annotations

from .layout import (Context, SeriesGroup, YT_ICON, instagram_link,
                     render_page, subscribe_link)
from .markup import esc
from .mascot import bolt_svg
from .videos import Video


def _meta(v: Video) -> str:
    bits = [b for b in ("Short" if v.is_short else "", v.date_label,
                        "" if v.is_short else v.duration_label) if b]
    return " · ".join(bits)


def thumb(v: Video, css: str = "") -> str:
    """Lazy-loaded hotlinked YouTube thumbnail with descriptive alt text."""
    return (f'<img class="{esc(css)}" src="{esc(v.thumb_url)}" width="480" height="360" '
            f'loading="lazy" decoding="async" alt="Thumbnail for the video: {esc(v.title)}">')


def card(v: Video, label: str = "") -> str:
    """Patent-sheet style card for a long video."""
    lab = f'<span class="sheet-label">{esc(label)}</span>' if label else ""
    return (f'<article class="sheet"><a href="{esc(v.path)}">'
            f'<div class="sheet-fig">{thumb(v)}{lab}</div>'
            f'<div class="sheet-body"><h3>{esc(v.title)}</h3>'
            f'<p class="meta">{esc(_meta(v))}</p></div></a></article>')


def short_card(v: Video) -> str:
    """Tall card used in the horizontal Shorts strip."""
    return (f'<li class="short"><a href="{esc(v.path)}">{thumb(v)}'
            f'<span class="short-title">{esc(v.title)}</span></a></li>')


def _grid(items: list[Video]) -> str:
    cards = "".join(card(v, f"Fig. {i}") for i, v in enumerate(items, 1))
    return f'<div class="grid">{cards}</div>'


def _heading(text: str, hid: str = "") -> str:
    ident = f' id="{esc(hid)}"' if hid else ""
    return f'<h2 class="scribble"{ident}><span>{esc(text)}</span></h2>'


def _shorts_strip(shorts: list[Video], title: str = "Shorts") -> str:
    if not shorts:
        return ""
    items = "".join(short_card(v) for v in shorts)
    return (f'<section class="band" aria-labelledby="shorts-h">'
            f'{_heading(title, "shorts-h")}'
            f'<ul class="strip" tabindex="0" aria-label="Shorts, scroll sideways">{items}</ul></section>')


# --------------------------------------------------------------------- home
def home(ctx: Context) -> str:
    cfg = ctx.config
    ig = instagram_link(cfg)
    hero = f"""<section class="hero">
<div class="hero-copy">
<p class="eyebrow">Lab notebook No. 01</p>
<h1>{esc(cfg.site_name)}</h1>
<p class="lede">{esc(cfg.tagline)}</p>
<div class="cta-row">{subscribe_link(cfg, "hero", "Subscribe on YouTube", "btn btn-primary btn-big")}{ig}</div>
<div class="avatar-line"><img class="avatar" src="{esc(cfg.avatar_url)}" width="72" height="72" alt="{esc(cfg.site_name)} channel avatar" loading="eager">
<span>New stories every week on the channel.</span></div>
</div>
<div class="hero-art">{bolt_svg()}<p class="caption">Fig. 0 &mdash; Bolt, lab assistant. Handle with curiosity.</p></div>
</section>"""
    sections = []
    for g in ctx.groups:
        newest = g.videos[:4]
        sections.append(
            f'<section class="series-block" aria-labelledby="s-{esc(g.series.slug)}">'
            f'<p class="fig">Fig. {g.fig}</p>'
            f'{_heading(g.series.name, "s-" + g.series.slug)}'
            f'<p class="blurb">{esc(g.series.blurb)}</p>'
            f'{_grid(newest)}'
            f'<p class="more"><a href="{esc(g.path)}">All {len(g.videos)} in {esc(g.series.name)} &rarr;</a></p></section>')
    longs = [v for v in ctx.videos if not v.is_short][:6]
    shorts = [v for v in ctx.videos if v.is_short][:20]
    latest = (f'<section class="band" aria-labelledby="latest-h">'
              f'{_heading("Latest long videos", "latest-h")}{_grid(longs)}</section>'
              if longs else "")
    body = hero + "".join(sections) + latest + _shorts_strip(shorts)
    sd = [{"@context": "https://schema.org", "@type": "WebSite", "name": cfg.site_name,
           "url": ctx.url("/"), "description": cfg.tagline},
          {"@context": "https://schema.org", "@type": "Organization", "name": cfg.site_name,
           "url": ctx.url("/"), "logo": cfg.avatar_url,
           "sameAs": [u for u in (cfg.youtube_url, cfg.instagram_url) if u]}]
    return render_page(ctx, title=cfg.site_name,
                       description=f"{cfg.tagline} Watch Bolt the AI robot, Who Invented It? and AI explained simply.",
                       path="/", body=body, structured=sd)


# -------------------------------------------------------------------- video
def _facade(v: Video) -> str:
    cls = "player player-short" if v.is_short else "player"
    return (f'<div class="{cls}" data-player>'
            f'<button type="button" class="facade" data-video-id="{esc(v.id)}" '
            f'data-video-title="{esc(v.title)}" aria-label="Play video: {esc(v.title)}">'
            f'<img src="{esc(v.thumb_url)}" width="480" height="360" loading="lazy" decoding="async" '
            f'alt="Thumbnail for the video: {esc(v.title)}">'
            '<span class="play" aria-hidden="true"><svg viewBox="0 0 24 24" width="34" height="34">'
            '<path fill="currentColor" d="M8 5v14l11-7z"/></svg></span></button></div>')


def video(ctx: Context, v: Video) -> str:
    cfg = ctx.config
    g = ctx.group_of(v)
    related = [x for x in g.videos if x.id != v.id][:6]
    desc_html = "".join(f'<p>{esc(p).replace(chr(10), "<br>")}</p>' for p in v.paragraphs())
    desc_block = f'<div class="prose">{desc_html}</div>' if desc_html else ""
    rel_html = ""
    if related:
        rel_html = (f'<section class="band" aria-labelledby="rel-h">'
                    f'{_heading("More from " + g.series.name, "rel-h")}'
                    f'{_grid(related)}</section>')
    body = f"""<nav class="crumbs" aria-label="Breadcrumb"><ol>
<li><a href="/">Home</a></li><li><a href="{esc(g.path)}">{esc(g.series.name)}</a></li>
<li aria-current="page">{esc(v.title)}</li></ol></nav>
<article class="video-page">
<p class="fig">{esc(g.series.name)}{(" · " + esc(v.date_label)) if v.date_label else ""}</p>
<h1 class="scribble"><span>{esc(v.title)}</span></h1>
{_facade(v)}
{desc_block}
<div class="cta-row"><a class="btn btn-ghost" href="{esc(v.watch_url)}" target="_blank" rel="noopener">{YT_ICON}<span>Watch on YouTube</span></a>
{subscribe_link(cfg, "video-page")}</div>
</article>
{rel_html}"""
    desc = v.paragraphs()[0] if v.paragraphs() else (
        f"Watch “{v.title}” from {cfg.site_name}, part of {g.series.name}. {g.series.blurb}")
    video_ld: dict = {
        "@context": "https://schema.org", "@type": "VideoObject",
        "name": v.title, "description": " ".join(v.description.split()) or v.title,
        "thumbnailUrl": v.thumb_url, "embedUrl": v.embed_url, "contentUrl": v.watch_url,
    }
    if v.published:
        video_ld["uploadDate"] = v.published.strftime("%Y-%m-%dT%H:%M:%SZ")
    if v.iso_duration:
        video_ld["duration"] = v.iso_duration
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": ctx.url("/")},
        {"@type": "ListItem", "position": 2, "name": g.series.name, "item": ctx.url(g.path)},
        {"@type": "ListItem", "position": 3, "name": v.title, "item": ctx.url(v.path)}]}
    return render_page(ctx, title=v.title, description=desc, path=v.path, body=body,
                       image=v.thumb_url, og_type="video.other", structured=[video_ld, crumbs])


# ------------------------------------------------------------------- series
def series_page(ctx: Context, g: SeriesGroup) -> str:
    cfg = ctx.config
    longs = [v for v in g.videos if not v.is_short]
    shorts = [v for v in g.videos if v.is_short]
    body = f"""<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li>
<li aria-current="page">{esc(g.series.name)}</li></ol></nav>
<header class="page-head"><p class="fig">Fig. {g.fig}</p>
<h1 class="scribble"><span>{esc(g.series.name)}</span></h1>
<p class="lede">{esc(g.series.blurb)}</p>
<div class="cta-row">{subscribe_link(cfg, "series-page")}</div></header>"""
    if longs:
        body += f'<section class="band">{_heading("Videos")}{_grid(longs)}</section>'
    body += _shorts_strip(shorts)
    return render_page(ctx, title=g.series.name,
                       description=f"{g.series.blurb} {len(g.videos)} videos and Shorts from {cfg.site_name}.",
                       path=g.path, body=body,
                       structured=[{"@context": "https://schema.org", "@type": "BreadcrumbList",
                                    "itemListElement": [
                                        {"@type": "ListItem", "position": 1, "name": "Home", "item": ctx.url("/")},
                                        {"@type": "ListItem", "position": 2, "name": g.series.name,
                                         "item": ctx.url(g.path)}]}])


# -------------------------------------------------------------------- about
def about(ctx: Context) -> str:
    cfg = ctx.config
    by = {g.series.slug: g for g in ctx.groups}

    def link(slug: str, label: str) -> str:
        g = by.get(slug)
        return f'<a href="{esc(g.path)}">{esc(label)}</a>' if g else esc(label)

    body = f"""<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li>
<li aria-current="page">About</li></ol></nav>
<header class="page-head"><p class="fig">Sheet A</p>
<h1 class="scribble"><span>About {esc(cfg.site_name)}</span></h1>
<p class="lede">{esc(cfg.tagline)}</p></header>
<div class="prose about">
<p>{esc(cfg.site_name)} is a small YouTube channel run on curiosity. We dig up the stories behind
the things you use every day, and we explain how modern AI actually works, without the jargon.</p>
<h2 class="scribble"><span>The two shows</span></h2>
<p><strong>{link("who-invented", "Who Invented It?")}</strong> chases the real, surprising and often
funny origins of everyday things, then checks whether the famous story is even true.</p>
<p><strong>{link("bolt", "Bolt the AI Robot")}</strong> follows a well-meaning AI robot who takes every
instruction far too literally, with predictably chaotic results.</p>
<p>Between episodes, {link("ai-explained", "AI Explained Simply")} breaks down tools like ChatGPT and AI
agents in plain English.</p>
<p>Every video plays straight from YouTube, so the best way to never miss one is to subscribe.</p>
</div>
<div class="cta-row">{subscribe_link(cfg, "about", "Subscribe on YouTube", "btn btn-primary btn-big")}{instagram_link(cfg)}</div>"""
    return render_page(ctx, title="About",
                       description=f"About {cfg.site_name}: funny, surprising stories about AI and everyday inventions, "
                                   "featuring Who Invented It? and Bolt the AI Robot.",
                       path="/about/", body=body)


def not_found(ctx: Context) -> str:
    cfg = ctx.config
    body = f"""<section class="hero hero-404"><div class="hero-copy"><p class="eyebrow">Error 404</p>
<h1 class="scribble"><span>This page wandered off</span></h1>
<p class="lede">Bolt looked everywhere and followed the directions very literally. No luck.</p>
<div class="cta-row"><a class="btn btn-primary" href="/">Back to the lab</a>{subscribe_link(cfg, "404", "Subscribe on YouTube", "btn btn-ghost")}</div></div>
<div class="hero-art">{bolt_svg("Bolt looking confused")}</div></section>"""
    return render_page(ctx, title="Page not found", description="That page could not be found. Head back to the home page for the latest stories.",
                       path="/404.html", body=body, noindex=True)
