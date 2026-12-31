"""Draw the share pictures, 1200x630: assets/og/<slug>.png for every post, the list of posts and the case study, and
assets/og.png for the first page and the CV.

    python scripts/build_og.py                 # only the missing ones
    python scripts/build_og.py --all           # all of them again
    python scripts/build_og.py tts-numbers     # one, after its title changed

The title comes from the built page, so run build_post.py first. A new post gets its picture in three steps:
build_post.py, build_og.py, then build_post.py again to point the page at the picture.
Under the title stands what went in and what came out, from the front matter of posts/<slug>.md. Needs Chrome or Edge
on this machine.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_index import TURKISH_TITLE, Entry, pair, read_entries  # noqa: E402
from typeset import typeset  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
ASSETS = ROOT / "assets"
HOME = "home"  # assets/og.png
# Pages that are not posts: name of the picture, label in the corner, title, what went in, what came out
PAGES = {
    "blog": (
        "Writing", "What goes wrong when a phone agent speaks Turkish, measured",
        "2450.75 TL", "[wrong] iki yüz kırk beş bin yetmiş beş | 245,075",
    ),
    "yazilar": (
        "Yazılar", TURKISH_TITLE,
        "2450.75 TL", "[wrong] iki yüz kırk beş bin yetmiş beş | 245.075",
    ),
    "phone-survey-agent": ("Ipsos", "A phone-survey voice agent, from the SIP trunk to production", "", ""),
}
CALL = '<div class="wide"><img src="/assets/sound/ece-tv.webp" alt=""></div>'  # under the case study's title
BROWSERS = [
    "google-chrome", "chromium", "msedge", "chrome",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def pages(root: Path = ROOT) -> dict[str, str]:
    """Every picture to draw: name -> the page it is taken of."""
    template = (TEMPLATES / "og-page.html").read_text(encoding="utf-8")

    def page(label: str, title: str, sides: str, picture: str = "") -> str:
        parts = {"label": html.escape(label), "title": typeset(title), "pair": typeset(sides), "picture": picture}
        return re.sub(r"\{\{(label|title|pair|picture)\}\}", lambda m: parts[m.group(1)], template)

    found = {HOME: (TEMPLATES / "og.html").read_text(encoding="utf-8")}
    for name, (label, title, went_in, came_out) in PAGES.items():
        sides = pair(Entry(name, title, "", "", went_in=went_in, came_out=came_out))
        found[name] = page(label, html.escape(title), sides, "" if went_in else CALL)
    for e in read_entries(root):
        found[e.slug] = page(e.part or "Writing", e.title, pair(e))
    return found


def picture_path(name: str) -> Path:
    return ASSETS / "og.png" if name == HOME else ASSETS / "og" / f"{name}.png"


def browser() -> str:
    for name in BROWSERS:
        path = shutil.which(name) or (name if Path(name).is_file() else None)
        if path:
            return path
    raise SystemExit("no Chrome or Edge found")


def draw(exe: str, name: str, page: str) -> None:
    head, start, rest = page.partition("<style>")  # the comment above it names the same places
    rest = rest.replace("{{css}}", (ASSETS / "site.css").read_text(encoding="utf-8"))
    rest = rest.replace("{{js}}", (ASSETS / "home.js").read_text(encoding="utf-8"))
    page = re.sub(r"""(["'(])/assets/""", lambda m: f"{m.group(1)}{ASSETS.as_uri()}/", head + start + rest)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        source = Path(tmp) / "og.html"
        source.write_text(page, encoding="utf-8")
        subprocess.run(
            [exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
             f"--user-data-dir={tmp}/profile", "--window-size=1200,630", "--virtual-time-budget=4000",
             f"--screenshot={picture_path(name)}", source.as_uri()],
            check=True, capture_output=True, timeout=60,
        )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args(argv)
    wanted = pages()
    if unknown := set(args.slugs) - set(wanted):
        print(f"no such page: {', '.join(sorted(unknown))}", file=sys.stderr)
        return 2
    if args.slugs:
        wanted = {s: wanted[s] for s in args.slugs}
    elif not args.all:
        wanted = {s: v for s, v in wanted.items() if not picture_path(s).is_file()}
    (ASSETS / "og").mkdir(parents=True, exist_ok=True)
    exe = browser() if wanted else ""
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda item: draw(exe, *item), wanted.items()))
    print(f"drew {len(wanted)}: {', '.join(sorted(wanted)) or 'nothing missing'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
