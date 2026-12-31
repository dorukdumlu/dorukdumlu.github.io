"""Check the built site before a push: links, sounds, section links, and pages that were not rebuilt.

    python scripts/check_site.py              # files in this repo, about a second
    python scripts/check_site.py --external   # also opens every outside link

Exits 1 and prints one line per problem:
- a link, image, script, font or sound that points at a file this repo does not have,
- a #section link with no such id on the page,
- a page of posts/<slug>.md that differs from what build_post.py would write now,
- blog/index.html, yazilar/index.html, the list on the home page, feed.xml or sitemap.xml that differ from what
  build_index.py would write now,
- a post whose `translation:` is not there, is in the same language, or does not name it back,
- with --external, an outside link that does not open.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://dorukdumlu.com"
SKIP = {"_preview", "templates", "figures", "drafts", ".git", "node_modules"}
# href, src, data-src and friends, plus the share image and canonical address in the head
ATTR = re.compile(r'\s(?:href|src|poster|data-src|data-[a-z-]*(?:audio|src))="([^"]*)"')
META = re.compile(r'<meta property="og:(?:image|url)" content="([^"]*)"')
CSS_URL = re.compile(r"""url\(\s*['"]?([^'")]+)['"]?\s*\)""")
# Sites that answer a script with an error although the page opens in a browser.
BLOCKS_SCRIPTS = (401, 403, 405, 429, 999)
REFUSED = "refused"


def files(root: Path, suffix: str) -> list[Path]:
    return [p for p in sorted(root.rglob(f"*{suffix}")) if not SKIP & set(p.relative_to(root).parts)]


def page_url(root: Path, path: Path) -> str:
    rel = path.relative_to(root).as_posix()
    return f"{SITE}/" + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)


def target(root: Path, url: str) -> Path | None:
    """The file GitHub Pages serves for an address on this site, matching upper and lower case as it does."""
    path = root
    parts = [p for p in unquote(urlsplit(url).path).split("/") if p]
    for part in parts:
        if not path.is_dir() or part not in {p.name for p in path.iterdir()}:
            return None
        path = path / part
    if path.is_dir():
        path = path / "index.html"
    return path if path.is_file() else None


def ids(text: str) -> set[str]:
    return {html.unescape(i) for i in re.findall(r'\sid="([^"]+)"', text)}


def references(text: str, is_css: bool) -> list[str]:
    found = CSS_URL.findall(text)
    if not is_css:
        found += ATTR.findall(text) + META.findall(text)
    return [html.unescape(u) for u in found]


def check_files(root: Path) -> tuple[list[str], dict[str, str]]:
    problems, outside = [], {}
    for path in files(root, ".html") + files(root, ".css"):
        text = path.read_text(encoding="utf-8")
        name = path.relative_to(root).as_posix()
        for ref in dict.fromkeys(references(text, path.suffix == ".css")):
            if not ref or ref.startswith(("mailto:", "tel:", "data:", "javascript:")) or "${" in ref:
                continue
            url = urljoin(page_url(root, path), ref)
            if not url.startswith(SITE + "/") and url != SITE:
                if url.startswith("http"):
                    outside.setdefault(url.split("#")[0], name)
                continue
            found = target(root, url)
            if found is None:
                problems.append(f"{name}: no file for {ref}")
            elif (anchor := unquote(urlsplit(url).fragment)) and found.suffix == ".html":
                if anchor not in ids(found.read_text(encoding="utf-8")):
                    problems.append(f"{name}: no section for {ref}")
    return problems, outside


def check_built(root: Path) -> list[str]:
    import build_index
    import build_post
    from postlib import read_post

    def differs(path: Path, text: str) -> bool:
        return not path.is_file() or path.read_text(encoding="utf-8").replace("\r\n", "\n") != text

    problems = []
    for source in sorted((root / "posts").glob("*.md")):
        post = read_post(source)
        if post.errors:
            problems += [f"posts/{source.name}: {e}" for e in post.errors]
        elif differs(root / "blog" / post.meta["slug"] / "index.html", build_post.render(post)):
            problems.append(f"blog/{post.meta['slug']}/: run build_post.py posts/{source.name}")
    entries = build_index.read_entries(root)
    for name, text in [
        ("blog/index.html", build_index.blog_index(entries)),
        ("yazilar/index.html", build_index.turkish_index(entries)),
        ("index.html", build_index.home((root / "index.html").read_text(encoding="utf-8"), entries)),
        ("feed.xml", build_index.feed(entries)),
        ("sitemap.xml", build_index.sitemap(entries)),
    ]:
        if differs(root / name, text):
            problems.append(f"{name}: run build_index.py")
    by_slug = {e.slug: e for e in entries}
    for e in entries:
        other = by_slug.get(e.translation)
        if e.translation and (other is None or other.lang == e.lang or other.translation != e.slug):
            problems.append(f"posts/{e.slug}.md: translation: {e.translation} must exist, in the other language, and name it back")
    for slug in build_index.START:
        if not (root / "blog" / slug / "index.html").is_file():
            problems.append(f"build_index.py START: no post at blog/{slug}/")
    return problems


def open_outside(url: str) -> str | None:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
    error = ""
    for _ in range(2):  # one retry, for a slow answer
        try:
            with urllib.request.urlopen(request, timeout=15):
                return None
        except urllib.error.HTTPError as e:
            if e.code in BLOCKS_SCRIPTS:
                return REFUSED
            error = str(e.code)
        except OSError as e:
            error = str(e)
    return error


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--external", action="store_true", help="also open every outside link")
    args = ap.parse_args(argv)

    problems, outside = check_files(ROOT)
    problems += check_built(ROOT)
    if args.external:
        with ThreadPoolExecutor(16) as pool:
            for (url, name), error in zip(outside.items(), pool.map(open_outside, outside)):
                if error == REFUSED:
                    print(f"look by hand: {url} refuses scripts")
                elif error:
                    problems.append(f"{name}: {url} does not open ({error})")
    for p in problems:
        print(p)
    checked = f", {len(outside)} outside links" if args.external else ""
    print(f"{len(problems)} problems in {len(files(ROOT, '.html'))} pages{checked}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
