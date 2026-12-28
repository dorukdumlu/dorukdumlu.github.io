"""Write the blog index, the RSS feed and the sitemap from the built posts.

    python scripts/build_index.py

Reads every blog/<slug>/index.html (title from og:title, summary from the meta description, date from
article:published_time), newest first, and writes blog/index.html, feed.xml and sitemap.xml.
Run it after build_post.py. Standard library only.
"""

from __future__ import annotations

import html
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://dorukdumlu.com"
# Cloudflare Web Analytics beacon; the token is public (it ships in every page).
ANALYTICS = (
    '<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" '
    "data-cf-beacon='{\"token\": \"3a0946388c7f445d8ddcd58e72b1080e\"}'></script>"
)
PAGES = ["/", "/work/phone-survey-agent/", "/work/voice-demo/", "/cv/", "/blog/"]  # non-post pages for the sitemap
# The posts a newcomer should open first, above the dated list. Same four as the Writing list on the home page.
START = [
    ("asr-nonspeech-streaming", "Turn-taking"),
    ("esl-content-length-bytes", "Telephony"),
    ("tts-numbers", "Text to speech"),
    ("one-dot-three-bugs", "The whole pipeline"),
]


@dataclass
class Entry:
    slug: str
    title: str  # HTML-escaped, as in the page
    summary: str  # HTML-escaped, as in the page
    date: str  # YYYY-MM-DD
    minutes: str = ""  # reading time, when the page shows one

    @property
    def url(self) -> str:
        return f"{SITE}/blog/{self.slug}/"


def _meta(page: str, attr: str, name: str) -> str:
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)"', page)
    if not m:
        raise ValueError(f"missing meta {name}")
    return m.group(1)


def read_entries(root: Path = ROOT) -> list[Entry]:
    entries = []
    for page_path in sorted((root / "blog").glob("*/index.html")):
        page = page_path.read_text(encoding="utf-8")
        minutes = re.search(r"(\d+) min read", page)
        entries.append(
            Entry(
                slug=page_path.parent.name,
                title=_meta(page, "property", "og:title"),
                summary=_meta(page, "name", "description"),
                date=_meta(page, "property", "article:published_time"),
                minutes=minutes.group(1) if minutes else "",
            )
        )
    return sorted(entries, key=lambda e: (e.date, e.slug), reverse=True)


def blog_index(entries: list[Entry]) -> str:
    by_slug = {e.slug: e for e in entries}
    start = "\n".join(
        f'<li><a href="/blog/{slug}/"><span>{topic}</span>{by_slug[slug].title}</a></li>'
        for slug, topic in START
        if slug in by_slug
    )
    items = "\n".join(
        f'<li><p class="when"><time datetime="{e.date}">{e.date}</time>{f" · {e.minutes} min read" if e.minutes else ""}</p><a href="/blog/{e.slug}/">{e.title}</a><p>{e.summary}</p></li>'
        for e in entries
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Writing · Doruk Dumlu</title>
<meta name="description" content="Write-ups of Turkish voice-agent bugs I found and fixed, with the measurements behind them.">
<link rel="canonical" href="{SITE}/blog/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Doruk Dumlu">
<meta property="og:title" content="Writing · Doruk Dumlu">
<meta property="og:description" content="Write-ups of Turkish voice-agent bugs I found and fixed, with the measurements behind them.">
<meta property="og:url" content="{SITE}/blog/">
<meta property="og:image" content="{SITE}/assets/og/blog.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="color-scheme" content="dark">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="Doruk Dumlu" href="/feed.xml">
<link rel="preload" href="/assets/fonts/syne-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/fonts/syne.css">
<link rel="stylesheet" href="/assets/post.css?v=5">
</head>
<body>
<header class="top">
<a class="mark" href="/"><span class="dd" aria-hidden="true">DD</span><span class="vh">Doruk Dumlu, home: </span><span class="lbl">Writing</span></a>
<a class="lbl" href="/feed.xml">RSS</a>
</header>
<div class="hero">
<p class="kicker">{len(entries)} posts</p>
<h1>What goes wrong when a phone agent speaks Turkish, measured</h1>
</div>
<main class="post">
<h2 id="start">Start here</h2>
<ul class="start" aria-labelledby="start">
{start}
</ul>
<h2 id="all">All posts</h2>
<ol class="posts">
{items}
</ol>
</main>
<footer class="site"><a href="/">Doruk Dumlu</a><a href="/feed.xml">RSS</a><a href="https://github.com/dorukdumlu">GitHub</a><a href="mailto:dorukdumlu@gmail.com">dorukdumlu@gmail.com</a></footer>
{ANALYTICS}
</body>
</html>
"""


def _rfc822(date: str) -> str:
    d = datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return d.strftime("%a, %d %b %Y 00:00:00 +0000")


def feed(entries: list[Entry]) -> str:
    def text(s: str) -> str:  # page values are HTML-escaped; RSS wants them escaped exactly once
        return html.escape(html.unescape(s), quote=False)

    items = "\n".join(
        f"""<item>
<title>{text(e.title)}</title>
<link>{e.url}</link>
<guid>{e.url}</guid>
<pubDate>{_rfc822(e.date)}</pubDate>
<description>{text(e.summary)}</description>
</item>"""
        for e in entries
    )
    updated = _rfc822(entries[0].date) if entries else ""
    return f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
<title>Doruk Dumlu</title>
<link>{SITE}/</link>
<atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>
<description>Turkish voice agents: what breaks, what I measured, what I fixed.</description>
<language>en</language>
<lastBuildDate>{updated}</lastBuildDate>
{items}
</channel>
</rss>
"""


def sitemap(entries: list[Entry]) -> str:
    urls = [f"<url><loc>{SITE}{p}</loc></url>" for p in PAGES]
    urls += [f"<url><loc>{e.url}</loc><lastmod>{e.date}</lastmod></url>" for e in entries]
    body = "\n".join(urls)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{body}
</urlset>
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))


def main() -> int:
    entries = read_entries()
    write(ROOT / "blog" / "index.html", blog_index(entries))
    write(ROOT / "feed.xml", feed(entries))
    write(ROOT / "sitemap.xml", sitemap(entries))
    print(f"wrote blog/index.html, feed.xml, sitemap.xml ({len(entries)} posts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
