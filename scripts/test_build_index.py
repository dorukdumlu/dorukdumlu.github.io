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

    def test_missing_meta_is_an_error(self):
        d = Path(self.tmp.name) / "blog" / "broken"
        d.mkdir()
        (d / "index.html").write_text("<title>x</title>", encoding="utf-8")
        with self.assertRaises(ValueError):
            build_index.read_entries(Path(self.tmp.name))


if __name__ == "__main__":
    unittest.main()
