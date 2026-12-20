"""Regression tests for exam-pattern guidance shown on the public homepage."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]


class HomepageExamPatternGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.homepage = (ROOT / "index.html").read_text(encoding="utf-8")

    def test_uksssc_does_not_claim_one_pattern_for_all_group_c_posts(self):
        self.assertNotIn("एकल वस्तुनिष्ठ प्रश्नपत्र: 100 प्रश्न / 100 अंक", self.homepage)
        self.assertNotIn("एकल वस्तुनिष्ठ प्रश्नपत्र — 100 प्रश्न / 100 अंक", self.homepage)
        self.assertIn("पद तथा विज्ञापन के अनुसार बदलते हैं", self.homepage)

    def test_uksssc_links_to_official_recruitment_and_syllabus_pages(self):
        self.assertIn('href="https://sssc.uk.gov.in/recruitment-notification/"', self.homepage)
        self.assertIn('href="https://sssc.uk.gov.in/document-category/syllabus/"', self.homepage)

    def test_ukpsc_csAT_is_identified_as_qualifying(self):
        self.assertIn("न्यूनतम 33% अर्हकारी अंक", self.homepage)
        self.assertIn("मेरिट के लिए Paper I (सामान्य अध्ययन) के अंक गिने जाते हैं", self.homepage)
        self.assertIn("https://psc.uk.gov.in/public/uploads/recruitment/1597460630.pdf", self.homepage)


if __name__ == "__main__":
    unittest.main()
