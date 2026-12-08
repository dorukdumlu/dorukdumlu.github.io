# dorukdumlu.github.io

Plain HTML, served by GitHub Pages. Pushing to `main` publishes.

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

Tests: `python -m unittest discover -s scripts -v`.

