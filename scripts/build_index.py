"""Write the blog index, the list on the home page, the RSS feed and the sitemap from the built posts.

    python scripts/build_index.py

Reads every blog/<slug>/index.html (title from og:title, summary from the meta description, date from
article:published_time), and posts/<slug>.md for the part of the pipeline and for what went in and what came out.
Writes blog/index.html (the English posts), yazilar/index.html (the Turkish ones), feed.xml and sitemap.xml, and the
list between the two "writing" comments in index.html.
Run it after build_post.py.
"""

from __future__ import annotations

import html
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_post import alternates, language_switch, MONTHS, SHARED_IN_TURKISH, in_turkish  # noqa: E402
from postlib import read_post  # noqa: E402
from typeset import typeset  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://dorukdumlu.com"
# Cloudflare Web Analytics beacon; the token is public (it ships in every page).
ANALYTICS = (
    '<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" '
    "data-cf-beacon='{\"token\": \"3a0946388c7f445d8ddcd58e72b1080e\"}'></script>"
)
PAGES = ["/", "/work/phone-survey-agent/", "/work/voice-demo/", "/cv/", "/blog/", "/yazilar/"]  # non-post pages for the sitemap
# The posts a newcomer should open first, above the others. The first three are also on the home page.
START = ["asr-nonspeech-streaming", "esl-content-length-bytes", "tts-numbers", "one-dot-three-bugs"]
ON_HOME = 3
HOME_LIST = re.compile(r"(<!-- writing: [^>]*-->\n)[\s\S]*?(?=<!-- /writing -->)")
WORDS = "no one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()


@dataclass
class Entry:
    slug: str
    title: str  # HTML-escaped, as in the page
    summary: str  # HTML-escaped, as in the page
    date: str  # YYYY-MM-DD
    minutes: str = ""  # reading time, when the page shows one
    part: str = ""  # where in the pipeline it goes wrong
    went_in: str = ""  # what the machine was given: "text | gloss" with flags, see postlib.py
    came_out: str = ""  # what came back
    picture: str = ""  # home page: the picture of the sound that went in, and the part of it to show
    hear: str = ""  # home page: "file | seconds | from to | label | small label"
    caption: str = ""  # home page: a line under the summary, when there is nothing to hear
    lang: str = "en"  # "tr" for a post written in Turkish
    translation: str = ""  # slug of the same post in the other language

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
        minutes = re.search(r"<span>(\d+)(?: |&nbsp;|\xa0)(?:min|dk)</span>", page)
        source = root / "posts" / f"{page_path.parent.name}.md"
        meta = read_post(source).meta if source.is_file() else {}
        entries.append(
            Entry(
                slug=page_path.parent.name,
                title=_meta(page, "property", "og:title"),
                summary=_meta(page, "name", "description"),
                date=_meta(page, "property", "article:published_time"),
                minutes=minutes.group(1) if minutes else "",
                part=meta.get("part", ""),
                went_in=meta.get("went_in", ""),
                came_out=meta.get("came_out", ""),
                picture=meta.get("picture", ""),
                hear=meta.get("hear", ""),
                caption=meta.get("caption", ""),
                lang=meta.get("lang", "en"),
                translation=meta.get("translation", ""),
            )
        )
    return sorted(entries, key=lambda e: (e.date, e.slug), reverse=True)


def word(n: int) -> str:
    return WORDS[n] if n < len(WORDS) else str(n)


def _said(line: str) -> str:
    """One side of a pair, "[flag] text | gloss"."""
    flags = re.match(r"(?:\[(?:person|wrong|en)\] *)*", line).group(0)
    text, _, gloss = (x.strip() for x in line[len(flags) :].partition("|"))
    look = " ".join(c for c, flag in (("x", "[wrong]"), ("hu", "[person]")) if flag in flags)
    small = f"<small>{gloss}</small>" if gloss else ""
    lang = "en" if "[en]" in flags else "tr"
    shown = f' class="{look}"' if look else ""
    return f'<span{shown}><b lang="{lang}">{text}</b>{small}</span>'


def pair(e: Entry) -> str:
    """What went in and what came out, side by side."""
    return _said(e.went_in) + _said(e.came_out) if e.went_in else ""


def _when(e: Entry, page_lang: str = "en") -> str:
    day = datetime.strptime(e.date, "%Y-%m-%d")
    if page_lang == "tr":
        return f"{day.day} {MONTHS[day.month - 1]}" + (f", {e.minutes} dk" if e.minutes else "")
    return f"{day.day} {day:%B}" + (f", {e.minutes} min" if e.minutes else "")


def _word(line: str) -> str:
    """The bare words of one side of a pair."""
    return re.sub(r"<[^>]+>|\[(?:person|wrong|en)\] *", "", line).partition("|")[0].strip()


def _scene(e: Entry) -> str:
    """A post on the home page: assets/field.js draws what went in and what came out beside it."""
    wrong = ' data-wrong="out"' if "[wrong]" in e.came_out else ""
    picture = f' data-picture="{e.picture}"' if e.picture else ""
    under = f'<p class="cap">{e.caption}</p>' if e.caption else ""
    if e.hear:
        src, length, part, label, small = (x.strip() for x in e.hear.split("|"))
        a, b = part.split()
        under = (
            f'<div class="pr" data-src="{src}" data-t0="0" data-d="{length}" data-a="{a}" data-b="{b}">'
            f'<button type="button" class="pl" aria-pressed="false"><span>{label}<small>{small}</small></span></button></div>'
        )
    return (
        f'<li data-show="two" data-in="{_word(e.went_in)}" data-out="{_word(e.came_out)}"{wrong}{picture}>'
        f'<div class="slot" data-dots="flow"></div>'
        f'<p class="k">{html.escape(e.part)}, {_when(e)}</p>\n'
        f'<h3><a href="/blog/{e.slug}/">{e.title}</a></h3>\n<p>{e.summary}</p>{under}</li>'
    )


def _row(e: Entry, page_lang: str = "en") -> str:
    when = _when(e, page_lang)
    sides = f'<span class="io">{pair(e)}</span>' if e.went_in else ""
    return (
        f'<li><a class="ax" href="/blog/{e.slug}/"><span class="side"><span>{html.escape(e.part)}</span><span>{when}</span></span>\n'
        f'<span class="p3"><span class="w"><b>{e.title}</b><small>{e.summary}</small></span>{sides}</span></a></li>'
    )


def listing(entries: list[Entry], name: str = "", columns: str = "", page_lang: str = "en") -> str:
    head = f'<li class="ax hd"><b class="side">{name}</b><span class="p3"><span></span><span>{columns}</span></span></li>'
    return "\n".join(['<ol class="tb">', head, *(_row(e, page_lang) for e in entries), "</ol>"])


def _start(entries: list[Entry]) -> list[Entry]:
    by_slug = {e.slug: e for e in entries}
    return [by_slug[s] for s in START if s in by_slug]


def home(page: str, entries: list[Entry]) -> str:
    """The home page with its list of posts written again."""
    scenes = "\n".join(map(_scene, _start(entries)[:ON_HOME]))
    english = sum(e.lang == "en" for e in entries)
    new = f'<ol>\n{scenes}\n<li class="end"><a href="/blog/">All {word(english)} posts</a></li>\n</ol>\n'
    return HOME_LIST.sub(lambda m: m.group(1) + typeset(new), page)


LISTS = {"en": "/blog/", "tr": "/yazilar/"}  # the list of posts in each language


def blog_index(entries: list[Entry]) -> str:
    """The list of the English posts."""
    entries = [e for e in entries if e.lang == "en"]
    start = _start(entries)
    others = [e for e in entries if e not in start]
    lists = listing(start, "Start here", "What went in, what came out")
    lists += "\n" + listing(others, f"The other {word(len(others))}")
    switch = language_switch("en", LISTS)
    body = typeset(f'{switch}<h1 class="ttl">What goes wrong when a phone agent speaks Turkish, measured</h1>\n{lists}')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Writing · Doruk Dumlu</title>
<meta name="description" content="Write-ups of Turkish voice-agent bugs I found and fixed, with the measurements behind them.">
<link rel="canonical" href="{SITE}/blog/">{alternates(LISTS)}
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
<link rel="preload" href="/assets/fonts/atkinson-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/literata-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=1">
</head>
<body>
<header class="top"><a href="/">Doruk Dumlu</a><nav><a href="/work/phone-survey-agent/">Work</a><a href="/blog/" aria-current="page">Writing</a><a href="/cv/">CV</a><a href="mailto:dorukdumlu@gmail.com">Email</a></nav></header>
<main>
{body}
</main>
<footer class="ax"><ul class="side"><li><a href="/work/voice-demo/">Talk to an agent</a></li><li><a href="/blog/">All posts</a></li><li><a href="/feed.xml">RSS</a></li><li><a href="https://github.com/dorukdumlu">GitHub</a></li><li><a href="https://www.linkedin.com/in/doruk-dumlu-2b61b31b5">LinkedIn</a></li><li><a href="mailto:dorukdumlu@gmail.com">dorukdumlu@gmail.com</a></li></ul><p>If yours reads Turkish wrong, <a href="mailto:dorukdumlu@gmail.com">send me the sentence</a>.</p></footer>
{ANALYTICS}
</body>
</html>
"""


# The words of the English list on the Turkish one, beside SHARED_IN_TURKISH.
LIST_IN_TURKISH = {
    "Writing · Doruk Dumlu": "Yazılar · Doruk Dumlu",
    "Write-ups of Turkish voice-agent bugs I found and fixed, with the measurements behind them.":
        "Türkçe konuşan sesli asistanlar üzerine ölçümler: hangi model neyi yanlış yapıyor, nasıl düzelir?",
    f'<link rel="canonical" href="{SITE}/blog/">': f'<link rel="canonical" href="{SITE}/yazilar/">',
    f'<meta property="og:url" content="{SITE}/blog/">': f'<meta property="og:url" content="{SITE}/yazilar/">\n<meta property="og:locale" content="tr_TR">',
    f"{SITE}/assets/og/blog.png": f"{SITE}/assets/og/yazilar.png",
}
TURKISH_TITLE = "Türkçe konuşan telefon asistanlarında neyin ters gittiğini ölçüyorum"


def turkish_index(entries: list[Entry]) -> str:
    """The list of the Turkish posts, on a page like blog/index.html."""
    turkish = [e for e in entries if e.lang == "tr"]
    only_english = sum(e.lang == "en" and not e.translation for e in entries)
    rows = listing(turkish, "Türkçe yazılar", "Giren ve çıkan", "tr")
    more = f'<p class="more">{only_english} yazı daha var, <a href="/blog/" hreflang="en">İngilizce</a>.</p>'
    body = typeset(f'{language_switch("tr", LISTS)}<h1 class="ttl">{TURKISH_TITLE}</h1>\n{rows}\n{more}')
    page = blog_index(entries)
    start, end = page.index("<main>\n") + len("<main>\n"), page.index("\n</main>")
    around = in_turkish(page[:start] + page[end:], SHARED_IN_TURKISH | LIST_IN_TURKISH)
    return around.replace("<main>\n", f"<main>\n{body}")


def _rfc822(date: str) -> str:
    d = datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return d.strftime("%a, %d %b %Y 00:00:00 +0000")


def feed(entries: list[Entry]) -> str:
    def text(s: str) -> str:  # page values are HTML-escaped; RSS wants them escaped exactly once
        return html.escape(html.unescape(s), quote=False)

    def language(e: Entry) -> str:  # the channel says English
        return f"\n<dc:language>{e.lang}</dc:language>" if e.lang != "en" else ""

    items = "\n".join(
        f"""<item>
<title>{text(e.title)}</title>
<link>{e.url}</link>
<guid>{e.url}</guid>
<pubDate>{_rfc822(e.date)}</pubDate>
<description>{text(e.summary)}</description>{language(e)}
</item>"""
        for e in entries
    )
    updated = _rfc822(entries[0].date) if entries else ""
    return f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/">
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
    write(ROOT / "yazilar" / "index.html", turkish_index(entries))
    front = ROOT / "index.html"
    write(front, home(front.read_text(encoding="utf-8"), entries))
    write(ROOT / "feed.xml", feed(entries))
    write(ROOT / "sitemap.xml", sitemap(entries))
    print(f"wrote blog/index.html, yazilar/index.html, index.html, feed.xml, sitemap.xml ({len(entries)} posts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
