from pathlib import Path
import tempfile
import unittest

from check_internal_links import check_site


class InternalLinkCheckerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "assets").mkdir()
        (self.root / "notes" / "polity").mkdir(parents=True)
        (self.root / "index.html").write_text(
            '<h1 id="top">Home</h1><a href="/notes/polity/page.html">Notes</a>',
            encoding="utf-8",
        )
        (self.root / "assets" / "site.css").write_text("body {}", encoding="utf-8")
        self.nested_page = self.root / "notes" / "polity" / "page.html"
        self.nested_page.write_text(
            '<link href="/assets/site.css"><a href="../../index.html?from=notes#top">Home</a>',
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_root_and_nested_relative_paths_resolve(self):
        pages, checked, issues = check_site(self.root)
        self.assertEqual(pages, 2)
        self.assertEqual(checked, 3)
        self.assertEqual(issues, [])

    def test_reports_missing_local_target(self):
        self.nested_page.write_text("<p>Nested page</p>", encoding="utf-8")
        (self.root / "index.html").write_text('<a href="missing.html">Missing</a>', encoding="utf-8")
        _, _, issues = check_site(self.root)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].target, "missing.html")

    def test_ignores_external_urls_and_accepts_existing_fragment(self):
        self.nested_page.write_text("<p>Nested page</p>", encoding="utf-8")
        (self.root / "index.html").write_text(
            '<h2 id="top">Top</h2><a href="https://example.com/page">External</a><a href="#top">Top</a>',
            encoding="utf-8",
        )
        _, checked, issues = check_site(self.root)
        self.assertEqual(checked, 2)
        self.assertEqual(issues, [])

    def test_reports_missing_fragment_target(self):
        self.nested_page.write_text("<p>Nested page</p>", encoding="utf-8")
        (self.root / "index.html").write_text('<a href="#not-here">Broken jump</a>', encoding="utf-8")
        _, _, issues = check_site(self.root)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].reason, "fragment target does not exist")

    def test_accepts_legacy_named_anchor(self):
        self.nested_page.write_text(
            '<a href="../../index.html#legacy-section">Legacy</a>', encoding="utf-8"
        )
        (self.root / "index.html").write_text('<a name="legacy-section"></a>', encoding="utf-8")
        _, _, issues = check_site(self.root)
        self.assertEqual(issues, [])

    def test_rejects_paths_that_escape_site_root(self):
        self.nested_page.write_text("<p>Nested page</p>", encoding="utf-8")
        (self.root / "index.html").write_text('<a href="../../outside.html">Outside</a>', encoding="utf-8")
        _, _, issues = check_site(self.root)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].reason, "path escapes the site root")


if __name__ == "__main__":
    unittest.main()
