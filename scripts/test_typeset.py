import html
import re
import unittest
from pathlib import Path

from postlib import read_post
from typeset import JOINER, NBSP, typeset

ROOT = Path(__file__).resolve().parent.parent


def words(page: str) -> str:
    """What a reader reads, with every quote and every space made plain."""
    text = html.unescape(re.sub(r"<[^>]+>", " ", page)).replace(JOINER, "").replace(NBSP, " ")
    text = text.translate(str.maketrans("“”‘’", "\"\"''"))
    return " ".join(text.split())


class Typeset(unittest.TestCase):
    def test_quotes_curl_but_not_in_code(self):
        self.assertEqual(
            typeset('<p>It says "üç", Deepgram\'s "3."</p><pre><code>x = "3."</code></pre>'),
            '<p>It says “üç”, Deepgram’s “3.”</p><pre class="s"><code>x = "3."</code></pre>',
        )
        self.assertEqual(typeset('<p><b>"evet"</b></p>'), "<p><b>“evet”</b></p>")

    def test_a_number_keeps_its_unit(self):
        self.assertEqual(typeset("<p>1.3 s, 26 of 112 and 249,90 lira</p>"),
                         "<p>1.3&nbsp;s, 26&nbsp;of&nbsp;112 and 249,90&nbsp;lira</p>")

    def test_an_ordinal_keeps_its_word_and_a_full_stop_does_not(self):
        self.assertIn("3.&nbsp;taksiti", typeset("<p>Kartınızın 3. taksiti</p>"))
        self.assertNotIn("&nbsp;", typeset("<p>It wrote 2. The caller said twelve.</p>"))

    def test_number_columns_and_wide_tables(self):
        def table(*rows):
            cells = ["".join(f"<{t}>{c}</{t}>" for c in r) for t, r in zip(["th"] + ["td"] * 9, rows)]
            return '<div class="table"><table>' + "".join(f"<tr>{c}</tr>" for c in cells) + "</table></div>"

        narrow = typeset(table(["Model", "Wrong"], ["Flash", "44"], ["v3", "3"]))
        self.assertEqual(narrow.count('class="n"'), 3)
        self.assertNotIn("data-l", narrow)
        wide = typeset(table(["Sound", "a", "b", "c"], ["cough", "1", "2", "3"]))
        self.assertIn('<td data-l="b" class="n">2</td>', re.sub(r' role="\w+"', "", wide))
        self.assertIn('role="table"', wide)

    def test_no_word_and_no_number_changes_in_a_post(self):
        import build_post

        for source in sorted((ROOT / "posts").glob("*.md")):
            body = build_post.render_body(read_post(source).body)
            self.assertEqual(words(typeset(body)), words(body), source.name)


if __name__ == "__main__":
    unittest.main()
