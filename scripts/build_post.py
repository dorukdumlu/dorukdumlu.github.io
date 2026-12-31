"""Render one markdown post into the site's plain-HTML post template.

    python scripts/build_post.py posts/<slug>.md            # writes blog/<slug>/index.html
    python scripts/build_post.py drafts/<slug>.md --preview # writes _preview/<slug>/index.html

Without --preview the post must have `status: published`, no `blocked:` items, and must pass
scripts/lint_prose.py; otherwise nothing is written. --preview renders anything, drafts included,
into `_preview/`, which git ignores, so a draft never lands in the published tree.

The picture a post opens with is posts/figures/<slug>.html. A line `<!-- figure: name -->` in the text puts
posts/figures/<name>.html there. scripts/typeset.py sets the quotes, the numbers and the tables.
Needs one package: markdown==3.10 (see requirements.txt).
"""

from __future__ import annotations

import argparse
import html
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import markdown

sys.path.insert(0, str(Path(__file__).resolve().parent))
from postlib import read_post  # noqa: E402
from typeset import typeset  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "post.html"
FIGURES = ROOT / "posts" / "figures"
SITE = "https://dorukdumlu.com"


def render_body(md_text: str) -> str:
    out = markdown.markdown(md_text, extensions=["tables", "fenced_code", "toc"])
    # The existing post wraps each table so wide tables scroll on a phone.
    out = out.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    # Lint suppression comments are for the source only.
    out = re.sub(r"\n?<!-- lint: [^>]*-->", "", out)
    return re.sub(r"<!-- figure: ([a-z0-9-]+) -->", lambda m: figure(m.group(1)), out)


def figure(name: str) -> str:
    return (FIGURES / f"{name}.html").read_text(encoding="utf-8").strip()


def render_toc(body_html: str) -> str:
    """The post's sections, as list items for the list beside the text and the folded one on phones."""
    items = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body_html)
    return "\n".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in items)


def render_related(slugs, lang: str = "en") -> str:
    """Front matter `related:` slugs, as links under the text. The titles come from the built pages."""
    if not slugs:
        return ""
    items = []
    for slug in slugs:
        page = ROOT / "blog" / slug / "index.html"
        title = re.search(r'<meta property="og:title" content="([^"]*)"', page.read_text(encoding="utf-8")).group(1)
        other = re.search(r'<html lang="(\w+)">', page.read_text(encoding="utf-8")).group(1)
        mark = f' lang="{other}" hreflang="{other}"' if other != lang else ""
        items.append(f'<li><a href="/blog/{slug}/"{mark}>{title}</a></li>')
    name = "Sıradaki yazılar" if lang == "tr" else "Read next"
    return f'<nav class="ax next"><b class="side">{name}</b><ul>\n' + "\n".join(items) + "\n</ul></nav>"


# Letters that Turkish has and the other languages quoted in the posts do not (ç, ö and ü are shared).
TURKISH = re.compile("[ğışĞİŞ]")


def mark_turkish(body_html: str) -> str:
    """Put lang="tr" on quoted Turkish, so a screen reader switches voice. Code is left alone."""
    skip = 0
    out = []
    for part in re.split(r"(<[^>]+>)", body_html):
        tag = re.match(r"<(/?)(pre|code|script|style|svg)\b", part)
        if tag:
            skip += -1 if tag.group(1) else 1
        elif not part.startswith("<") and not skip:
            part = re.sub(
                r'"[^"]+"',
                lambda m: f'"<span lang="tr">{m[0][1:-1]}</span>"' if TURKISH.search(m[0]) else m[0],
                part,
            )
        out.append(part)
    return "".join(out)


def alternates(pages: dict[str, str]) -> str:
    """Tell search engines which address holds which language. `pages` is language -> path; English is the fallback."""
    links = [*sorted(pages.items()), ("x-default", pages["en"])]
    return "".join(f'\n<link rel="alternate" hreflang="{code}" href="{SITE}{path}">' for code, path in links)


def language_switch(lang: str, pages: dict[str, str]) -> str:
    """The line above the title that leads to the same page in the other language."""
    names = {"en": "English", "tr": "Türkçe"}
    items = [
        f'<span lang="{code}" aria-current="true">{name}</span>'
        if code == lang
        else f'<a href="{pages[code]}" lang="{code}" hreflang="{code}">{name}</a>'
        for code, name in names.items()
    ]
    return f'<p class="lng">{"".join(items)}</p>\n'


# The words around the text on a Turkish page: first the ones the list of posts has too, then the post's own.
SHARED_IN_TURKISH = {
    '<html lang="en">': '<html lang="tr">',
    'href="/blog/"': 'href="/yazilar/"',
    ">Work</a>": ">Çalışmalar</a>",
    ">Writing</a>": ">Yazılar</a>",
    ">Email</a>": ">E-posta</a>",
    ">Talk to an agent</a>": ">Asistanla konuşun</a>",
    ">All posts</a>": ">Bütün yazılar</a>",
    "If yours reads Turkish wrong, <a href=\"mailto:dorukdumlu@gmail.com\">send me the sentence</a>.":
        "Sizinki Türkçeyi yanlış okuyorsa <a href=\"mailto:dorukdumlu@gmail.com\">cümleyi bana gönderin</a>.",
}
IN_TURKISH = {
    '<meta property="og:type" content="article">': '<meta property="og:type" content="article">\n<meta property="og:locale" content="tr_TR">',
    "{{minutes}} min": "{{minutes}} dk",
    'aria-label="In this post"': 'aria-label="Bu yazıda"',
    "<p>In this post</p>": "<p>Bu yazıda</p>",
    "<summary>In this post</summary>": "<summary>Bu yazıda</summary>",
    "I build voice agents that speak Turkish. You can <a href=\"/work/voice-demo/\">talk to one</a>.":
        "Türkçe konuşan sesli asistanlar geliştiriyorum. <a href=\"/work/voice-demo/\">Biriyle konuşabilirsiniz</a>.",
}
MONTHS = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()


def in_turkish(page: str, words: dict[str, str]) -> str:
    """The page with its words in Turkish. A word that is no longer on the page stops the build."""
    for english, turkish in words.items():
        if english not in page:
            raise ValueError(f"the page no longer has {english!r}; change its Turkish too")
        page = page.replace(english, turkish)
    return page


def template(lang: str) -> str:
    page = TEMPLATE.read_text(encoding="utf-8")
    return in_turkish(page, SHARED_IN_TURKISH | IN_TURKISH) if lang == "tr" else page


def long_date(date: str, lang: str = "en") -> str:
    d = datetime.strptime(date, "%Y-%m-%d")
    if lang == "tr":
        return f"{d.day} {MONTHS[d.month - 1]} {d.year}"
    return f"{d.day} {d:%B %Y}"


def reading_minutes(md_text: str) -> int:
    text = re.sub(r"```.*?```|<!--.*?-->|<(svg|script|style)\b.*?</\1>|<[^>]+>", " ", md_text, flags=re.S)
    words = len(re.findall(r"\w+", text))
    return max(1, round(words / 230))


def render(post) -> str:
    meta = post.meta
    url = f"{SITE}/blog/{meta['slug']}/"
    lang = meta.get("lang", "en")
    body = render_body(post.body).strip()
    if lang == "en":
        body = mark_turkish(body)
    pages = {}
    if other := meta.get("translation"):
        pages = {lang: f"/blog/{meta['slug']}/", "tr" if lang == "en" else "en": f"/blog/{other}/"}
    has_opening = (FIGURES / f"{meta['slug']}.html").is_file()
    values = {
        "title": html.escape(meta["title"], quote=True),
        # The meta description is what search results show, cut near 160 characters. A post can give a
        # shorter `description:`; the page itself still opens with the full summary.
        "description": html.escape(meta.get("description") or meta["summary"], quote=True),
        "summary": html.escape(meta["summary"], quote=True),
        "url": url,
        "alternates": alternates(pages) if pages else "",
        "switch": language_switch(lang, pages) if pages else "",
        # drawn by build_og.py; a post without its own picture shares the general one
        "image": f"{SITE}/assets/og/{meta['slug']}.png"
        if (ROOT / "assets" / "og" / f"{meta['slug']}.png").is_file()
        else f"{SITE}/assets/og.png",
        "date": html.escape(meta["date"]),
        "long_date": long_date(meta["date"], lang),
        "part": html.escape(meta.get("part", "")),
        "opening": figure(meta["slug"]) if has_opening else "",
        "body": body,
        "toc": render_toc(body),
        "related": render_related(meta.get("related"), lang),
        "minutes": str(reading_minutes(post.body)),
    }
    page = template(lang)
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    head, start, rest = page.partition("<body>")
    return head + start + typeset(rest)


def write(path: Path, page: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # The existing pages use CRLF; keep new pages the same.
    path.write_bytes(page.replace("\n", "\r\n").encode("utf-8"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path)
    ap.add_argument("--preview", action="store_true", help="render into _preview/ (drafts allowed)")
    args = ap.parse_args(argv)

    post = read_post(args.source)
    if post.errors:
        for e in post.errors:
            print(f"{args.source}: {e}", file=sys.stderr)
        return 2

    slug = post.meta["slug"]
    for other in post.meta.get("related", []):
        if not (ROOT / "blog" / other / "index.html").is_file():
            print(f"{args.source}: related: no post at blog/{other}/", file=sys.stderr)
            return 2
    if args.preview:
        out = ROOT / "_preview" / slug / "index.html"
        write(out, render(post))
        print(f"preview: {out}")
        return 0

    if post.meta["status"] != "published":
        print(f"{args.source}: status is '{post.meta['status']}', not 'published'. Use --preview.", file=sys.stderr)
        return 1
    if post.meta.get("blocked"):
        print(f"{args.source}: blocked:", file=sys.stderr)
        for item in post.meta["blocked"]:
            print(f"  - {item}", file=sys.stderr)
        return 1
    if args.source.resolve().is_relative_to(ROOT / "drafts"):
        print(f"{args.source}: move a published post out of drafts/ into posts/ first.", file=sys.stderr)
        return 1
    lint = subprocess.run([sys.executable, str(ROOT / "scripts" / "lint_prose.py"), str(args.source)])
    if lint.returncode != 0:
        print("lint failed; nothing written.", file=sys.stderr)
        return 1

    out = ROOT / "blog" / slug / "index.html"
    write(out, render(post))
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
