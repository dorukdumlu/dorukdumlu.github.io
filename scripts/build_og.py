"""Draw a share image for every post, the blog index and the case study: assets/og/<slug>.png, 1200x630.

    python scripts/build_og.py                 # only the missing ones
    python scripts/build_og.py --all           # all of them again
    python scripts/build_og.py tts-numbers     # one, after its title changed

The title comes from the built page, so run build_post.py first. A new post gets its picture in three steps:
build_post.py, build_og.py, then build_post.py again to point the page at the picture.
Needs Chrome or Edge on this machine; the general image assets/og.png is still made by hand from templates/og.html.
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "og-page.html"
OUT = ROOT / "assets" / "og"
# Pages that are not posts: name of the picture, label in the corner, title
PAGES = {
    "blog": ("Writing", "What goes wrong when a phone agent speaks Turkish, measured"),
    "phone-survey-agent": ("Case study", "A phone-survey voice agent, from the SIP trunk to production"),
}
BROWSERS = [
    "google-chrome", "chromium", "msedge", "chrome",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def titles(root: Path = ROOT) -> dict[str, tuple[str, str]]:
    """Every picture to draw: slug -> (label, title as HTML)."""
    found = {slug: (label, html.escape(title)) for slug, (label, title) in PAGES.items()}
    for page in sorted((root / "blog").glob("*/index.html")):
        title = re.search(r'<meta property="og:title" content="([^"]*)"', page.read_text(encoding="utf-8")).group(1)
        found[page.parent.name] = ("Writing", title)
    return found


def browser() -> str:
    for name in BROWSERS:
        path = shutil.which(name) or (name if Path(name).is_file() else None)
        if path:
            return path
    raise SystemExit("no Chrome or Edge found")


def draw(exe: str, slug: str, label: str, title: str) -> None:
    page = TEMPLATE.read_text(encoding="utf-8").replace("{{label}}", label).replace("{{title}}", title)
    page = page.replace("../assets/", (ROOT / "assets").as_uri() + "/")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        source = Path(tmp) / "og.html"
        source.write_text(page, encoding="utf-8")
        subprocess.run(
            [exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
             f"--user-data-dir={tmp}/profile", "--window-size=1200,630", "--virtual-time-budget=4000",
             f"--screenshot={OUT / (slug + '.png')}", source.as_uri()],
            check=True, capture_output=True, timeout=60,
        )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args(argv)
    wanted = titles()
    if unknown := set(args.slugs) - set(wanted):
        print(f"no such page: {', '.join(sorted(unknown))}", file=sys.stderr)
        return 2
    if args.slugs:
        wanted = {s: wanted[s] for s in args.slugs}
    elif not args.all:
        wanted = {s: v for s, v in wanted.items() if not (OUT / f"{s}.png").is_file()}
    OUT.mkdir(parents=True, exist_ok=True)
    exe = browser() if wanted else ""
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda item: draw(exe, item[0], *item[1]), wanted.items()))
    print(f"drew {len(wanted)}: {', '.join(sorted(wanted)) or 'nothing missing'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
