"""Render one markdown post into the site's plain-HTML post template.

    python scripts/build_post.py posts/<slug>.md            # writes blog/<slug>/index.html
    python scripts/build_post.py drafts/<slug>.md --preview # writes _preview/<slug>/index.html

Without --preview the post must have `status: published`, no `blocked:` items, and must pass
scripts/lint_prose.py; otherwise nothing is written. --preview renders anything, drafts included,
into `_preview/`, which git ignores, so a draft never lands in the published tree.

The script does not edit index.html. It prints the Writing-list line to paste there by hand.
Needs one package: markdown==3.10 (see requirements.txt).
"""

from __future__ import annotations

import argparse
import html
import re
import subprocess
import sys
from pathlib import Path

import markdown

sys.path.insert(0, str(Path(__file__).resolve().parent))
from postlib import read_post  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "post.html"
SITE = "https://dorukdumlu.com"


def render_body(md_text: str) -> str:
    out = markdown.markdown(md_text, extensions=["tables", "fenced_code", "toc"])
    # The existing post wraps each table so wide tables scroll on a phone.
    out = out.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    # Lint suppression comments are for the source only.
    out = re.sub(r"\n?<!-- lint: [^>]*-->", "", out)
    return out


def render_toc(body_html: str) -> str:
    """A list of the post's sections, shown beside the text on wide screens."""
    items = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body_html)
    if len(items) < 3:
        return ""
    links = "\n".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in items)
    # The side list needs a wide screen; below that the same list opens from a line above the text.
    return (
        f'<nav class="toc" aria-label="Sections"><p>In this post</p><ol>\n{links}\n</ol></nav>\n'
        f'<details class="toc-m"><summary>In this post</summary><ol>\n{links}\n</ol></details>'
    )


def render_related(slugs) -> str:
    """Front matter `related:` slugs, as links under the text. The titles come from the built pages."""
    if not slugs:
        return ""
    items = []
    for slug in slugs:
        page = ROOT / "blog" / slug / "index.html"
        title = re.search(r'<meta property="og:title" content="([^"]*)"', page.read_text(encoding="utf-8")).group(1)
        items.append(f'<li><a href="/blog/{slug}/">{title}</a></li>')
    return '<nav class="related" aria-labelledby="next"><h2 id="next">Read next</h2><ul>\n' + "\n".join(items) + "\n</ul></nav>"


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


def render_stats(stats) -> str:
    """Front matter `stats:` lines, "value | label", as a row of numbers under the summary."""
    if not stats:
        return ""
    cells = []
    for line in stats[:4]:
        value, _, label = (x.strip() for x in line.partition("|"))
        cells.append(f"<div><dt>{html.escape(label)}</dt><dd>{html.escape(value)}</dd></div>")
    return '<dl class="stats">' + "".join(cells) + "</dl>"


def reading_minutes(md_text: str) -> int:
    text = re.sub(r"```.*?```|<!--.*?-->|<(svg|script|style)\b.*?</\1>|<[^>]+>", " ", md_text, flags=re.S)
    words = len(re.findall(r"\w+", text))
    return max(1, round(words / 230))


def render(post) -> str:
    meta = post.meta
    url = f"{SITE}/blog/{meta['slug']}/"
    body = mark_turkish(render_body(post.body).strip())
    values = {
        "title": html.escape(meta["title"], quote=True),
        # The meta description is what search results show, cut near 160 characters. A post can give a
        # shorter `description:`; the page itself still opens with the full summary.
        "description": html.escape(meta.get("description") or meta["summary"], quote=True),
        "summary": html.escape(meta["summary"], quote=True),
        "url": url,
        # drawn by build_og.py; a post without its own picture shares the general one
        "image": f"{SITE}/assets/og/{meta['slug']}.png"
        if (ROOT / "assets" / "og" / f"{meta['slug']}.png").is_file()
        else f"{SITE}/assets/og.png",
        "date": html.escape(meta["date"]),
        "body": body,
        "toc": render_toc(body),
        "stats": render_stats(meta.get("stats")),
        "related": render_related(meta.get("related")),
        "minutes": str(reading_minutes(post.body)),
    }
    page = TEMPLATE.read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    return page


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
    print("Add this line to the Writing list in index.html:")
    print(
        f'<li><a href="/blog/{slug}/">{html.escape(post.meta["title"], quote=True)}</a> '
        f'<span class="muted">· {post.meta["date"]}</span></li>'
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
