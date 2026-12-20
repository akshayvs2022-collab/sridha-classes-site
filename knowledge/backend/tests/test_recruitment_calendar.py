"""Regression tests for the UKSSSC application deadline calendar."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]
PAGE = ROOT / "uksssc-recruitment-calendar.html"


class UKSSSCRecruitmentCalendarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PAGE.read_text(encoding="utf-8")
        cls.home = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")

    def test_all_four_official_advertisement_date_pages_are_linked(self):
        for number in (84, 85, 86, 87):
            self.assertIn(f"Important_Dates.aspx?id={number}", self.html)
            self.assertIn(f"विज्ञापन {number}/2026", self.html)

    def test_application_deadlines_and_correction_windows_are_present(self):
        expected = (
            "2026-12-30", "2027-01-02",
            "2026-12-31", "2027-01-06",
            "2027-01-07", "2027-01-13",
            "2027-01-10", "2027-01-15",
        )
        for date in expected:
            self.assertIn(f'datetime="{date}"', self.html)

    def test_page_discloses_verification_date_and_official_source_priority(self):
        self.assertIn("20 दिसंबर 2026", self.html)
        self.assertIn("आधिकारिक पोर्टल", self.html)
        self.assertIn("मूल विज्ञापन", self.html)

    def test_calendar_is_discoverable_from_homepage_and_sitemap(self):
        self.assertIn("uksssc-recruitment-calendar.html", self.home)
        self.assertIn("uksssc-recruitment-calendar.html", self.sitemap)

    def test_exam_dates_are_not_inferred_from_application_deadlines(self):
        self.assertIn("परीक्षा की तिथि", self.html)
        self.assertIn("अनुमानित न करें", self.html)


if __name__ == "__main__":
    unittest.main()
