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

Posts are written in markdown and rendered into the same HTML template as the existing post
(`templates/post.html`, copied from `blog/one-dot-three-bugs/index.html`). Only Python and one package
are needed:

    pip install -r requirements.txt          # markdown==3.10

Drafts and the post backlog (`PLAN.md`) live in a separate private repo, cloned here as `drafts/`
(ignored by this repo). Published sources go in `posts/`.

1. Write the draft in `drafts/<slug>.md` with front matter (see `scripts/postlib.py`), `status: draft`.
2. Check it: `python scripts/lint_prose.py`. Rules: [STYLE.md](STYLE.md).
3. Look at it: `python scripts/build_post.py drafts/<slug>.md --preview`, then open
   `_preview/<slug>/index.html`. `_preview/` is not committed.
4. To publish: move it to `posts/<slug>.md`, set `status: published`, empty `blocked:`, then
   `python scripts/build_post.py posts/<slug>.md`. It refuses drafts, blocked posts and lint failures,
   writes `blog/<slug>/index.html`, and prints the line to add to the Writing list in `index.html`.

5. Rebuild the index, feed and sitemap: `python scripts/build_index.py`. It reads every
   `blog/<slug>/index.html` and writes `blog/index.html`, `feed.xml` and `sitemap.xml`. The four posts under
   "Start here" are the `START` list in that script; keep them the same as the Writing list in `index.html`.
6. Check everything: `python scripts/check_site.py`. It finds links, sounds and sections that do not exist and
   pages that were not rebuilt. `--external` also opens every outside link.

`related:` in the front matter lists the slugs shown under "Read next". After a change to `templates/post.html`,
rebuild every post; `check_site.py` names the ones that are out of date.

Posts, the blog index and `404.html` share `assets/post.css`. The share image `assets/og.png` is
rendered from `templates/og.html` (the render command is in that file). Every post, the blog index and
the case study have their own image in `assets/og/`, drawn with Chrome by `python scripts/build_og.py` from the page's
title. For a new post run `build_post.py`, `build_og.py`, then `build_post.py` again. After a title change run
`build_og.py <slug>`.

The CV is one source, `cv/index.html`, which is both the web page and the print layout. After an edit,
serve the site on port 8137 (`python -m http.server 8137`) and print it to PDF with headless Edge:

    msedge --headless=new --no-pdf-header-footer --virtual-time-budget=5000 \
           --print-to-pdf=cv/Doruk_Dumlu_CV.pdf http://localhost:8137/cv/

Use a fresh `--user-data-dir` (or a `?t=<random>` query) so Edge does not print a cached copy. It must stay
one A4 page.

Tests: `python -m unittest discover -s scripts -v`.

