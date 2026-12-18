from pathlib import Path
import tempfile
import unittest

from check_accessibility import audit_site


class AccessibilityAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write_page(self, content):
        (self.root / "index.html").write_text(content, encoding="utf-8")

    def test_accepts_title_h1_alt_and_wrapped_or_explicit_labels(self):
        self.write_page(
            '<html><head><title>Accessible page</title></head><body><h1>Home</h1>'
            '<img src="photo.jpg" alt=""><label>Name<input id="name"></label>'
            '<label for="email">Email</label><input id="email"></body></html>'
        )
        pages, issues = audit_site(self.root)
        self.assertEqual(pages, 1)
        self.assertEqual(issues, [])

    def test_reports_missing_title_h1_alt_and_form_label(self):
        self.write_page('<html><body><img src="photo.jpg"><input id="email"></body></html>')
        _, issues = audit_site(self.root)
        messages = [issue.message for issue in issues]
        self.assertTrue(any("document <title>" in message for message in messages))
        self.assertTrue(any("<h1>" in message for message in messages))
        self.assertTrue(any("alt attribute" in message for message in messages))
        self.assertTrue(any("<input>" in message for message in messages))

    def test_accepts_aria_names_and_ignores_hidden_inputs(self):
        self.write_page(
            '<title>Account</title><h1>Account</h1>'
            '<input type="hidden" name="csrf"><input aria-label="Search">'
            '<select aria-labelledby="exam-label"></select>'
        )
        _, issues = audit_site(self.root)
        self.assertEqual(issues, [])

    def test_empty_title_is_reported(self):
        self.write_page('<title>   </title><h1>Heading</h1>')
        _, issues = audit_site(self.root)
        self.assertTrue(any("document <title>" in issue.message for issue in issues))


if __name__ == "__main__":
    unittest.main()
