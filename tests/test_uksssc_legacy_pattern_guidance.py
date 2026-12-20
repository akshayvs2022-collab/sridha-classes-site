"""Regression tests for role-specific UKSSSC exam-pattern guidance on legacy pages."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class LegacyUkssscPatternGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notes = (ROOT / "uksssc-notes.html").read_text(encoding="utf-8")
        cls.pyq = (ROOT / "uksssc-pyq.html").read_text(encoding="utf-8")

    def test_legacy_notes_page_does_not_claim_a_universal_pattern(self):
        for unsupported in ("100 प्रश्न / 100 अंक", "समय: 2 घंटे", "प्रत्येक गलत उत्तर पर 1/4 अंक", "एकल प्रश्नपत्र, छह विषय"):
            with self.subTest(unsupported=unsupported):
                self.assertNotIn(unsupported, self.notes)

    def test_pyq_page_does_not_recommend_a_universal_time_or_penalty(self):
        for unsupported in ("100 प्रश्न / 100 अंक", "समय: 2 घंटे", "प्रत्येक गलत उत्तर पर 1/4 अंक", "100 प्रश्न, 2 घंटे", "1/4 अंक का नुकसान"):
            with self.subTest(unsupported=unsupported):
                self.assertNotIn(unsupported, self.pyq)

    def test_both_pages_link_to_official_post_specific_sources(self):
        for page in (self.notes, self.pyq):
            self.assertIn("https://sssc.uk.gov.in/recruitment-notification/", page)
            self.assertIn("https://sssc.uk.gov.in/document-category/syllabus/", page)
            self.assertIn("नवीनतम आधिकारिक", page)

    def test_pages_preserve_existing_content_and_navigation(self):
        self.assertIn('href="notes.html"', self.notes)
        self.assertIn("उत्तराखंड सामान्य ज्ञान", self.notes)
        self.assertIn("पद-विशिष्ट प्रश्नपत्र", self.pyq)
        self.assertIn("UKPSC PYQ", self.pyq)


if __name__ == "__main__":
    unittest.main()
