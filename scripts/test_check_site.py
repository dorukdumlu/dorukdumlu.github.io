import tempfile
import unittest
from pathlib import Path

import build_post
import check_site


class CheckFilesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.put("assets/a.mp3", "")
        self.put("blog/one/index.html", '<h2 id="fix">Fix</h2>')

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, text):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def problems(self, page):
        self.put("index.html", page)
        return check_site.check_files(self.root)[0]

    def test_good_links_pass(self):
        page = '<a href="/blog/one/#fix">x</a><a href="blog/one/">y</a><button data-src="/assets/a.mp3"></button>'
        self.assertEqual(self.problems(page), [])

    def test_missing_page_sound_and_section(self):
        page = '<a href="/blog/two/">x</a><button data-src="/assets/b.mp3"></button><a href="/blog/one/#nope">y</a>'
        self.assertEqual(
            self.problems(page),
            [
                "index.html: no file for /blog/two/",
                "index.html: no file for /assets/b.mp3",
                "index.html: no section for /blog/one/#nope",
            ],
        )

    def test_letter_case_counts_as_on_the_server(self):
        self.assertEqual(self.problems('<audio src="/assets/A.mp3">'), ["index.html: no file for /assets/A.mp3"])

    def test_outside_links_are_collected_not_checked(self):
        self.put("index.html", '<a href="https://example.com/a#b">x</a>')
        self.assertEqual(check_site.check_files(self.root), ([], {"https://example.com/a": "index.html"}))


class ReadingMinutesTest(unittest.TestCase):
    def test_a_drawing_is_not_read(self):
        words = "word " * 460
        drawing = "<svg>" + '<rect x="1.5" y="2.5"/>' * 500 + "</svg>"
        self.assertEqual(build_post.reading_minutes(words), 2)
        self.assertEqual(build_post.reading_minutes(words + drawing + "<!-- a note -->"), 2)


class MarkTurkishTest(unittest.TestCase):
    def test_quoted_turkish_only(self):
        self.assertEqual(
            build_post.mark_turkish('<p>It says "Kartınız" and "yes".</p>'),
            '<p>It says "<span lang="tr">Kartınız</span>" and "yes".</p>',
        )

    def test_code_and_attributes_are_left_alone(self):
        for s in ['<pre><code>x = "ışık"</code></pre>', '<code>"ışık"</code>', '<a title="ışık">x</a>']:
            self.assertEqual(build_post.mark_turkish(s), s)


if __name__ == "__main__":
    unittest.main()
