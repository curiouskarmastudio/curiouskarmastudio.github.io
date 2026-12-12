# Curious Karma Studio site

Static site generator (Python 3 standard library only) for the YouTube channel
"Curious Karma Studio". Output goes to `_site/` and is deployed to GitHub Pages.

## How it is built

- `data/videos.json` is the content source (id, title, kind, published, duration_seconds, description).
- `site.config.json` holds site settings, series rules, GTM id and hidden ids.
- `python3 build.py [--out DIR]` renders the home page, `/videos/<id>/`, `/series/<slug>/`,
  `/about/`, `404.html`, `sitemap.xml` and `robots.txt`, and copies `static/` to `assets/`.
- Code lives in `cksite/` (config, videos + series matching, layout, pages, mascot SVG, site assembly).
- Series are matched case-insensitively on whole words in the title; the first rule that matches wins,
  otherwise the fallback series is used. Hashtags like `#shorts` are stripped from displayed titles only.

Run tests: `python3 -m unittest discover -s tests -v`

## Daily update

`.github/workflows/site.yml` runs on push to `main`, manually, and daily at 03:30 UTC. It runs the tests,
runs `scripts/fetch_feed.py` (merges the channel's public Atom feed into `data/videos.json`: adds new
videos, refreshes title/description/date, never deletes, keeps durations), commits the data file if it
changed (with `[skip ci]`, since the same run builds and deploys), builds, and deploys to Pages.
A feed failure does not fail the run. Durations are not in the feed; add `duration_seconds` to
`data/videos.json` by hand for rich-result metadata.

## Settings

- Instagram: set `instagram_url` in `site.config.json`. All Instagram buttons/links/icons render only when it is non-empty.
- Hide a video: add its id to `hidden_ids` in `site.config.json`. It is not rendered or listed in the sitemap.
- Analytics: all GA4 tracking lives in GTM container `GTM-PRCVF5GR`. Page views come from the "GA4 - Google tag" on Initialization - All Pages. `assets/site.js` pushes `subscribe_click` (with `location`) and `video_play` (with `video_id`) to `dataLayer` only, and GTM sends them via the "GA4 - subscribe_click" and "GA4 - video_play" event tags (Custom Event triggers).
  `ga4_id` in `site.config.json` stays empty: the direct gtag snippet is off. Only set `ga4_id` if GTM is removed, otherwise page views double count.
  Never re-add gtag event calls in `site.js`, or data double counts.
