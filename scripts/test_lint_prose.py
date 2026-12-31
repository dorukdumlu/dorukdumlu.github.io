"""Tests for lint_prose.py and build_post.py. Run: python -m unittest discover -s scripts -v"""

import sys
import re
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_post  # noqa: E402
import lint_prose as L  # noqa: E402
from postlib import read_post  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

FRONT = textwrap.dedent(
    """\
    ---
    title: Test
    date: 2026-12-08
    slug: test-post
    status: draft
    summary: A test.
    no_repro: test fixture
    ---
    """
)
LIMITS = "\n\n## Limits\n\nThe sample is 3 of 30 clips.\n"


def lint_md(body: str, front: str = FRONT, limits: str = LIMITS):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "post.md"
        p.write_text(front + body + limits, encoding="utf-8")
        return L.lint_markdown(p, L.load_banned())


def lint_html(html: str):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "page.html"
        p.write_text(html, encoding="utf-8")
        return L.lint_html(p, L.load_banned())


def rules(findings):
    return sorted({f.rule for f in findings})


class CleanText(unittest.TestCase):
    def test_plain_first_person_passes(self):
        body = (
            "I listened to a random sample of 30 automatic labels. In 27 of the 30 clips the numbers were right.\n\n"
            "## What the check found\n\nIn 3 of 30 clips (10%) I could not tell what the caller said.\n"
        )
        self.assertEqual(lint_md(body), [])


class Rules(unittest.TestCase):
    def test_em_dash(self):
        self.assertIn("em-dash", rules(lint_md("The rule passed — every time.\n")))

    def test_en_dash_in_range_is_fine(self):
        self.assertEqual(lint_md("Pages 21–49 are references.\n"), [])

    def test_banned_word_and_line_number(self):
        f = lint_md("First line.\n\nWe delve into the data.\n")
        banned = [x for x in f if x.rule == "banned"]
        self.assertEqual(len(banned), 1)
        self.assertEqual(banned[0].line, 11)  # 8 front-matter lines, "First line." is line 9

    def test_banned_phrase_with_curly_apostrophe(self):
        self.assertIn("banned", rules(lint_md("It’s worth noting that turbo was right.\n")))

    def test_banned_regex_signposting(self):
        self.assertIn("banned", rules(lint_md("Three findings stood out.\n")))

    def test_not_just_but(self):
        self.assertIn("not-just-but", rules(lint_md("It is not just slow but wrong.\n")))

    def test_question_heading_and_rhetorical_opener(self):
        f = rules(lint_md("## Does it help?\n\nWhy would it fail? It fails on noise.\n"))
        self.assertIn("question-heading", f)
        self.assertIn("rhetorical-opener", f)

    def test_summary_heading(self):
        self.assertIn("summary-section", rules(lint_md("## Conclusion\n\nIt worked on 3 of 4.\n")))

    def test_bold_lead_in_ok_inline_bold_flagged(self):
        self.assertEqual(lint_md("**What to check:** run ten sentences.\n"), [])
        self.assertIn("bold-claim", rules(lint_md("The parser is **always wrong** on this line.\n")))

    def test_emoji(self):
        self.assertIn("emoji", rules(lint_md("It worked \U0001F680.\n")))

    def test_adjective_triplet(self):
        self.assertIn("triplet", rules(lint_md("The tool is reliable, scalable, and efficient.\n")))

    def test_long_sentence(self):
        long = " ".join(["word"] * 31) + ".\n"
        self.assertIn("long-sentence", rules(lint_md(long)))
        self.assertEqual(lint_md(" ".join(["word"] * 30) + ".\n"), [])

    def test_long_paragraph(self):
        self.assertIn("long-paragraph", rules(lint_md("One. Two. Three. Four. Five. Six. Seven.\n")))

    def test_bare_percent(self):
        self.assertIn("bare-percent", rules(lint_md("The error rate was 10%.\n")))
        self.assertEqual(lint_md("3 of 30 is 10%.\n"), [])
        self.assertEqual(lint_md("Turbo got 48/51. That is 94%.\n"), [])

    def test_confidence_level_is_not_a_bare_percent(self):
        self.assertEqual(lint_md("3 of 30 (Wilson 95% interval 3.5% to 25.6%).\n"), [])

    def test_code_links_and_tables_are_skipped(self):
        body = (
            "Run `delve --robust` and see [the repo](https://example.com/delve-robust).\n\n"
            "| a | b |\n|---|---|\n| crucial — x | 10% |\n\n"
            "```\nleverage — 50%\n```\n"
        )
        self.assertEqual(lint_md(body), [])

    def test_allow_comment(self):
        body = "<!-- lint: allow banned -- quoted from a source -->\nWe delve into it.\n"
        self.assertEqual(lint_md(body), [])

    def test_quoted_turkish_ordinal_does_not_split(self):
        spans = list(L.sentences('It reads "3. Lig" as a new sentence. Then it stops.'))
        self.assertEqual(len(spans), 2)


class Structure(unittest.TestCase):
    def test_missing_limits_and_repro(self):
        front = FRONT.replace("no_repro: test fixture\n", "")
        f = rules(lint_md("I measured it on 3 of 30.\n", front=front, limits=""))
        self.assertIn("limits-section", f)
        self.assertIn("repro-section", f)

    def test_front_matter_errors(self):
        f = rules(lint_md("Text.\n", front="---\ntitle: X\nstatus: maybe\n---\n"))
        self.assertIn("front-matter", f)


class Html(unittest.TestCase):
    def test_visible_text_only(self):
        html = (
            "<html><head><title>delve</title><style>.robust{}</style></head><body>"
            "<p>Plain text with <code>leverage</code>.</p><pre><code>crucial —</code></pre>"
            "<table><tr><td>10%</td></tr></table>"
            "<li><strong>Label.</strong> Body text.</li>"
            "<p>This is <strong>crucial</strong>.</p></body></html>"
        )
        f = lint_html(html)
        self.assertEqual(sorted(x.rule for x in f), ["banned", "bold-claim"])

    def test_existing_post_has_no_style_tells(self):
        """The published reference post may break length rules, but none of the AI tells."""
        f = L.lint_html(ROOT / "blog" / "one-dot-three-bugs" / "index.html", L.load_banned())
        tells = {x.rule for x in f} - {"long-sentence", "long-paragraph", "bare-percent"}
        self.assertEqual(tells, set())


class Build(unittest.TestCase):
    def test_every_post_uses_the_shared_stylesheet(self):
        tpl = (ROOT / "templates" / "post.html").read_text(encoding="utf-8")
        link = re.compile(r'<link rel="stylesheet" href="/assets/site\.css(\?v=\d+)?">')
        self.assertRegex(tpl, link)
        for page in (ROOT / "blog").glob("*/index.html"):
            text = page.read_text(encoding="utf-8")
            self.assertRegex(text, link, page)
            self.assertNotIn("<style>", text, page)

    def test_render_wraps_tables_and_escapes_title(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.md"
            p.write_text(
                FRONT.replace("title: Test", 'title: Says "3."')
                + "| a |\n|---|\n| 1 |\n\n<!-- lint: allow banned -->\nText.\n",
                encoding="utf-8",
            )
            page = build_post.render(read_post(p))
        self.assertIn('<div class="table"><table>', page)
        self.assertIn("<title>Says &quot;3.&quot; · Doruk Dumlu</title>", page)
        self.assertIn('<link rel="canonical" href="https://dorukdumlu.com/blog/test-post/">', page)
        self.assertNotIn("lint:", page)

    def test_draft_is_not_published(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.md"
            p.write_text(FRONT + "Text.\n", encoding="utf-8")
            self.assertEqual(build_post.main([str(p)]), 1)
            self.assertFalse((ROOT / "blog" / "test-post").exists())

    def test_blocked_post_is_not_published(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.md"
            front = FRONT.replace("status: draft", "status: published") + ""
            front = front.replace("---\n", "---\nblocked:\n  - contract check\n", 1)
            p.write_text(front + "Text.\n", encoding="utf-8")
            self.assertEqual(build_post.main([str(p)]), 1)
            self.assertFalse((ROOT / "blog" / "test-post").exists())


class Turkish(unittest.TestCase):
    def test_a_turkish_post_gets_a_turkish_page(self):
        page = build_post.template("tr")
        self.assertIn('<html lang="tr">', page)
        for english in ("In this post", "All posts", " min<", "I build voice agents"):
            self.assertNotIn(english, page)
        self.assertEqual(build_post.long_date("2026-12-31", "tr"), "31 Aralık 2026")

    def test_an_english_page_is_the_template_as_it_is(self):
        self.assertEqual(build_post.template("en"), build_post.TEMPLATE.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
