import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import build_index


def page(title, summary, date):
    return (
        f'<meta name="description" content="{summary}">\n'
        f'<meta property="og:title" content="{title}">\n'
        f'<meta property="article:published_time" content="{date}">\n'
    )


class BuildIndexTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        for slug, title, date in [
            ("old", "Old &quot;3.&quot; post", "2026-12-01"),
            ("new", "New post", "2026-12-14"),
        ]:
            d = root / "blog" / slug
            d.mkdir(parents=True)
            (d / "index.html").write_text(page(title, "A &amp; B", date), encoding="utf-8")
        self.entries = build_index.read_entries(root)

    def tearDown(self):
        self.tmp.cleanup()

    def test_newest_first(self):
        self.assertEqual([e.slug for e in self.entries], ["new", "old"])

    def test_feed_is_valid_xml_and_unescapes_once(self):
        channel = ET.fromstring(build_index.feed(self.entries)).find("channel")
        titles = [i.findtext("title") for i in channel.findall("item")]
        self.assertEqual(titles, ["New post", 'Old "3." post'])
        self.assertEqual(channel.find("item").findtext("description"), "A & B")

    def test_sitemap_lists_pages_and_posts(self):
        root = ET.fromstring(build_index.sitemap(self.entries))
        locs = [u.findtext("{http://www.sitemaps.org/schemas/sitemap/0.9}loc") for u in root]
        self.assertIn("https://dorukdumlu.com/", locs)
        self.assertIn("https://dorukdumlu.com/blog/old/", locs)

    def test_a_pair_shows_who_said_it_and_what_is_wrong(self):
        said = build_index._said
        self.assertEqual(said("[person] onu | that one"), '<span class="hu"><b lang="tr">onu</b><small>that one</small></span>')
        self.assertEqual(said("[wrong] 10 | ten"), '<span class="x"><b lang="tr">10</b><small>ten</small></span>')
        self.assertEqual(said("[en] a cough"), '<span><b lang="en">a cough</b></span>')

    def test_home_list_is_written_between_its_marks(self):
        slugs = build_index.START[: build_index.ON_HOME + 1]
        entries = [build_index.Entry(s, f"Post {s}", "Sum", "2026-12-14") for s in slugs]
        page = "<p>before</p>\n<!-- writing: x -->\nold\n<!-- /writing -->\n<p>after</p>"
        new = build_index.home(page, entries)
        for slug in slugs[:-1]:
            self.assertIn(f'href="/blog/{slug}/"', new)
        self.assertNotIn(f'href="/blog/{slugs[-1]}/"', new)  # only the first ones
        self.assertNotIn("old", new)
        self.assertIn("All four posts", new)
        self.assertTrue(new.startswith("<p>before</p>") and new.endswith("<p>after</p>"))
        self.assertEqual(build_index.home(new, entries), new)

    def test_a_post_on_the_home_page_says_what_to_draw(self):
        e = build_index.Entry("x", "T", "Sum", "2026-12-14", went_in="[en] a cough", came_out="[wrong] evet | yes",
                              picture="/a.webp 0 .4", hear="/a.wav | 5 | 0 2.1 | Hear it | heard as “evet”")
        scene = build_index._scene(e)
        self.assertIn('data-in="a cough" data-out="evet" data-wrong="out" data-picture="/a.webp 0 .4"', scene)
        self.assertIn('data-src="/a.wav" data-t0="0" data-d="5" data-a="0" data-b="2.1"', scene)
        plain = build_index._scene(build_index.Entry("x", "T", "Sum", "2026-12-14", went_in='<i class="x">3.</i> taksit | y', came_out="z", caption="Cap"))
        self.assertIn('data-in="3. taksit" data-out="z">', plain)
        self.assertIn('<p class="cap">Cap</p>', plain)

    def test_missing_meta_is_an_error(self):
        d = Path(self.tmp.name) / "blog" / "broken"
        d.mkdir()
        (d / "index.html").write_text("<title>x</title>", encoding="utf-8")
        with self.assertRaises(ValueError):
            build_index.read_entries(Path(self.tmp.name))

    def test_each_language_has_its_own_list(self):
        tr = build_index.Entry("bir", "T", "Sum", "2026-12-31", minutes="4", lang="tr", translation="one")
        en = build_index.Entry("one", "T", "Sum", "2026-12-31", minutes="4", translation="bir")
        alone = build_index.Entry("two", "T", "Sum", "2026-12-30")
        english, turkish = build_index.blog_index([tr, en, alone]), build_index.turkish_index([tr, en, alone])
        self.assertIn('href="/blog/one/"', english)
        self.assertNotIn('href="/blog/bir/"', english)
        self.assertIn('href="/blog/bir/"', turkish)
        self.assertNotIn('href="/blog/one/"', turkish)
        self.assertIn("31 Aralık, 4 dk", turkish.replace("&nbsp;", " "))
        self.assertIn("1 yazı daha var", turkish.replace("&nbsp;", " "))
        self.assertIn('<html lang="tr">', turkish)
        for page in (english, turkish):
            self.assertIn('hreflang="tr" href="https://dorukdumlu.com/yazilar/"', page)
            self.assertIn('hreflang="x-default" href="https://dorukdumlu.com/blog/"', page)
        self.assertIn("<dc:language>tr</dc:language>", build_index.feed([tr]))


if __name__ == "__main__":
    unittest.main()
