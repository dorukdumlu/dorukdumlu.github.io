# dorukdumlu.com

Plain HTML, served by GitHub Pages at https://dorukdumlu.com. Pushing to `main` publishes.

## Domain and DNS

- `dorukdumlu.com` is registered at Cloudflare Registrar (personal account, auto-renew on). Cloudflare is
  also the DNS host.
- The `CNAME` file in this repo holds `dorukdumlu.com`; GitHub Pages reads it as the custom domain.
  The repo setting Settings → Pages → Custom domain shows the same name, with "Enforce HTTPS" on.
- DNS records at Cloudflare, all **DNS only** (grey cloud). Proxied records stop GitHub from issuing the
  HTTPS certificate.

  | Type  | Name  | Content                                                         |
  |-------|-------|-----------------------------------------------------------------|
  | A     | `@`   | 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153 |
  | AAAA  | `@`   | 2606:50c0:8000::153, 2606:50c0:8001::153, 2606:50c0:8002::153, 2606:50c0:8003::153 |
  | CNAME | `www` | `dorukdumlu.github.io`                                          |
  | TXT   | `_github-pages-challenge-dorukdumlu` | value from GitHub → Settings → Pages → Verified domains |

- `https://dorukdumlu.github.io/<path>` redirects (301) to `https://dorukdumlu.com/<path>`, so old post
  links keep working. `scripts/build_post.py` writes canonical and `og:url` links with
  `SITE = "https://dorukdumlu.com"`.
- Check after a DNS or Pages change:

      curl -sI https://dorukdumlu.com/blog/one-dot-three-bugs/            # 200
      curl -sI https://dorukdumlu.github.io/blog/one-dot-three-bugs/      # 301 to dorukdumlu.com

## Writing a post

Posts are written in markdown and rendered into one HTML template, `templates/post.html`. Only Python and one
package are needed:

    pip install -r requirements.txt          # markdown==3.10

Drafts and the post backlog (`PLAN.md`) live in a separate private repo, cloned here as `drafts/`
(ignored by this repo). Published sources go in `posts/`.

1. Write the draft in `drafts/<slug>.md` with front matter (see `scripts/postlib.py`), `status: draft`. `part`,
   `went_in` and `came_out` fill the lists and the share picture: where in the pipeline it goes wrong, what the
   machine was given, what came back.
2. Check it: `python scripts/lint_prose.py`. Rules: [STYLE.md](STYLE.md).
3. Look at it: `python scripts/build_post.py drafts/<slug>.md --preview`, then open
   `_preview/<slug>/index.html`. `_preview/` is not committed.
4. To publish: move it to `posts/<slug>.md`, set `status: published`, empty `blocked:`, then
   `python scripts/build_post.py posts/<slug>.md`. It refuses drafts, blocked posts and lint failures and
   writes `blog/<slug>/index.html`.
5. Rebuild the lists, feed and sitemap: `python scripts/build_index.py`. It reads every `blog/<slug>/index.html`
   and `posts/<slug>.md` and writes `blog/index.html`, `feed.xml`, `sitemap.xml` and the list in `index.html`
   between the two `writing` comments. The posts under "Start here" are the `START` list in that script; the first
   three are also on the home page.
6. Check everything: `python scripts/check_site.py`. It finds links, sounds and sections that do not exist and
   pages that were not rebuilt. `--external` also opens every outside link.

`related:` in the front matter lists the slugs shown under "Read next". After a change to `templates/post.html`,
rebuild every post; `check_site.py` names the ones that are out of date.

Every post, the blog index and the case study have their own share picture in `assets/og/`, drawn with Chrome by
`python scripts/build_og.py` from `templates/og-page.html`. For a new post run `build_post.py`, `build_og.py`, then
`build_post.py` again. After a change to a title, `went_in` or `came_out` run `build_og.py <slug>`. The first page
and the CV share `assets/og.png`: `build_og.py home`, from `templates/og.html`.

## How the pages look

One stylesheet, `assets/site.css`, and one script, `assets/site.js`, for every page. Two pages add to them: the home
page (next section), and the voice demo (`work/voice-demo/`) with the few rules a live call needs in the page itself.

- One line runs down every page: names, times and buttons to its left, sound and words to its right.
- Pink means wrong and nothing else.
- Literata is a person: my text, and words somebody said. Atkinson Hyperlegible Next is a machine: what a
  recognizer wrote or a voice read, and everything that names or labels. Atkinson Hyperlegible Mono is code.
- A post opens with the thing itself: the sound, the number or the bytes. That opening is
  `posts/figures/<slug>.html`. A figure inside the text is a line `<!-- figure: name -->` in the markdown and a file
  `posts/figures/<name>.html`.
- A sound is an element with `data-src`; `assets/site.js` says what the other `data-` attributes mean. Its picture
  is drawn by `python scripts/build_sound_picture.py` (needs numpy, Pillow and ffmpeg).
- `scripts/typeset.py` curls the quotes and keeps a number on one line with its unit in posts and lists. It changes
  no word. `index.html`, the case study, the voice demo, the CV and `404.html` are written by hand, quotes and all.

After a change to a file in `assets/`, raise the `?v=` in every page that loads it.

### The moving dots on the home page

`assets/field.js` draws one field of dots over the page: 9,000 of them, 6,200 on a phone. It uses WebGL, or a plain
canvas where there is none. `assets/home.css` leaves the room for it. The dots of the big "3." (`assets/home.js`: one
for each ordinal I tested) fly down the page and take the shape of the thing being read. With reduced motion on they
fade from one shape to the next.

- `data-dots` marks the places where the dots may stand, `data-show` the things in a column beside such a place.
- `data-show="two"` needs no code. `data-in` and `data-out` are the words before and after; `|` starts a new line.
  `data-wrong` is the side in pink. `data-picture` shows a part of a sound picture instead of `data-in`.
- The three posts there are written by `build_index.py` from `went_in`, `came_out`, `picture`, `hear` and `caption` in
  the post's header.
- The canvas sits inside the part of the page whose dots it draws, and moves to the next one with them. Do not fix it
  to the window: a phone scrolls the page before the script draws, and the dots shake (they did, on 29 December).
- On a phone nothing holds still: each thing has its picture above its words (`.slot`), both scroll together, and the
  dots fly on behind the words. A scene starts when its place is well inside the window, or a quick thumb misses it.
  Look at 390 by 664, which is what Safari leaves of an iPhone, not at 390 by 844.

The fonts in `assets/fonts/` are subsets served from here, under the SIL Open Font License
([assets/fonts/OFL.txt](assets/fonts/OFL.txt)). `zero.woff2` holds one character: Atkinson's zero without its slash.
Syne is used by the printed CV.

## The CV

The CV is one source, `cv/index.html`, which is both the web page and the print layout. After an edit,
serve the site on port 8137 (`python -m http.server 8137`) and print it to PDF with headless Edge:

    msedge --headless=new --no-pdf-header-footer --virtual-time-budget=5000 \
           --print-to-pdf=cv/Doruk_Dumlu_CV.pdf http://localhost:8137/cv/

Use a fresh `--user-data-dir` (or a `?t=<random>` query) so Edge does not print a cached copy. It must stay
one A4 page.

Tests: `python -m unittest discover -s scripts -v`.

