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

    def test_advertisement_84_corrigendum_supersedes_original_deadline(self):
        self.assertIn("8 दिसंबर – 30 दिसंबर 2026", self.page)
        self.assertIn("31 दिसंबर 2026 – 2 जनवरी 2027", self.page)
        self.assertIn("20261204656404950.pdf", self.page)
        self.assertNotIn("सुरक्षित अंतिम तिथि", self.page)
        self.assertNotIn("तिथि में विसंगति", self.page)

    def test_advertisement_84_secretariat_guard_vacancies_are_revised(self):
        self.assertIn("54 पद घटाकर 44", self.page)
        self.assertIn("1,694 से संशोधित होकर 1,684", self.page)
        self.assertIn("202612161817547785.pdf", self.page)

    def test_latest_document_scrutiny_notice_links_to_official_pdf(self):
        self.assertIn("17 दिसंबर 2026 — अभिलेख सन्निरीक्षा", self.page)
        self.assertIn("कनिष्ठ कैमरामैन", self.page)
        self.assertIn("पर्यटक अधिकारी", self.page)
        self.assertIn(
            "https://cdnbbsr.s3waas.gov.in/s34ffd0e19d2069412274bd3025b0e176c/uploads/2026/12/202612171372033686.pdf",
            self.page,
        )
        self.assertIn("पदवार तिथि, समय, स्थान और आवश्यक दस्तावेज़", self.page)

    def test_notice_warns_candidates_to_read_full_advertisement(self):
        self.assertIn("पूरा विज्ञापन पढ़ें", self.page)
        self.assertIn("पात्रता या परीक्षा-पैटर्न का विकल्प नहीं", self.page)

    def test_admit_card_notice_links_to_official_notice_and_index(self):
        self.assertIn("11 दिसंबर 2026 — प्रवेश-पत्र संबंधी विज्ञप्ति", self.page)
        self.assertIn("कनिष्ठ सहायक", self.page)
        self.assertIn("आशुलिपिक ग्रेड-1", self.page)
        self.assertIn("202612111233926644.pdf", self.page)
        self.assertIn("https://sssc.uk.gov.in/document-category/admit-card-links/", self.page)


if __name__ == "__main__":
    unittest.main()
