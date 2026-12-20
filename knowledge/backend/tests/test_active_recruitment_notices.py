"""Regression checks for current UKSSSC recruitment-date notices."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]


class ActiveRecruitmentNoticeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = (ROOT / "current-affairs.html").read_text(encoding="utf-8")

    def test_lists_only_verified_current_advertisements(self):
        for ad in ("84/UKSSSC/2026", "85/UKSSSC/2026", "86/UKSSSC/2026", "87/UKSSSC/2026"):
            with self.subTest(ad=ad):
                self.assertIn(ad, self.page)

    def test_official_deadlines_are_visible(self):
        for deadline in ("31 दिसंबर 2026", "7 जनवरी 2027", "10 जनवरी 2027"):
            with self.subTest(deadline=deadline):
                self.assertIn(deadline, self.page)

    def test_each_notice_links_to_its_official_date_page(self):
        for ad_id in ("84", "85", "86", "87"):
            with self.subTest(ad_id=ad_id):
                self.assertIn(
                    f"Important_Dates.aspx?id={ad_id}",
                    self.page,
                )
        self.assertIn(
            "https://www.ukssscrecruitment.in/UKSSSC_PAGES/Advertisements.aspx",
            self.page,
        )
        self.assertIn("https://ukssscrecruitment.in/PDF_Documents/Adv_84.pdf", self.page)

    def test_advertisement_84_deadline_conflict_is_not_hidden(self):
        self.assertIn("25 दिसंबर 2026", self.page)
        self.assertIn("30 दिसंबर 2026", self.page)
        self.assertIn("तिथि में विसंगति", self.page)
        self.assertIn("सुरक्षित अंतिम तिथि", self.page)

    def test_notice_warns_candidates_to_read_full_advertisement(self):
        self.assertIn("पूरा विज्ञापन पढ़ें", self.page)
        self.assertIn("पात्रता या परीक्षा-पैटर्न का विकल्प नहीं", self.page)


if __name__ == "__main__":
    unittest.main()
