import unittest
from knowledge.backend.app.mobilization_worker import _rss_items,_sitemap_items,_api_items,_validate_url

class MobilizationParserTests(unittest.TestCase):
    def test_rss_extracts_metadata_only(self):
        raw=b"""<rss><channel><item><title>Open paper</title><link>https://example.org/paper/1</link><guid>paper-1</guid><description>Abstract</description></item></channel></rss>"""
        items=_rss_items(raw)
        self.assertEqual(len(items),1)
        self.assertEqual(items[0]["title"],"Open paper")
        self.assertEqual(items[0]["external_id"],"paper-1")

    def test_atom_feed(self):
        raw=b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Research item</title><id>id-2</id><link href="https://example.org/2"/></entry></feed>"""
        items=_rss_items(raw)
        self.assertEqual(items[0]["url"],"https://example.org/2")

    def test_sitemap_extracts_locations(self):
        raw=b"""<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.org/a</loc><lastmod>2026-01-01</lastmod></url></urlset>"""
        items=_sitemap_items(raw)
        self.assertEqual(items[0]["url"],"https://example.org/a")

    def test_api_items_accepts_common_envelope(self):
        items=_api_items(b'{"items":[{"id":"x","title":"A","url":"https://example.org/a"}]}')
        self.assertEqual(items[0]["external_id"],"x")

    def test_rejects_non_https(self):
        with self.assertRaises(ValueError):
            _validate_url("http://example.org/feed","example.org")

    def test_rejects_host_mismatch(self):
        with self.assertRaises(ValueError):
            _validate_url("https://evil.example/feed","example.org")

if __name__=="__main__":
    unittest.main()
