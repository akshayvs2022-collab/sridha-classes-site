import unittest
from knowledge.backend.app.infomanager_worker import TEAMS,stable_hash,norm,DOMAIN_KEYWORDS,classify_text

class InfoManagerUnitTests(unittest.TestCase):
    def test_all_six_specialist_teams_exist(self):
        self.assertEqual(len(TEAMS),6)
        self.assertIn("database_structuring",TEAMS)
        self.assertIn("rights_provenance",TEAMS)

    def test_normalization_collapses_whitespace(self):
        self.assertEqual(norm("  global   knowledge  "), "global knowledge")

    def test_stable_hash_is_repeatable(self):
        item={"title":"Open mathematics resource","description":"Algebra and calculus"}
        self.assertEqual(stable_hash(item),stable_hash(item))
        self.assertEqual(len(stable_hash(item)),64)

    def test_taxonomy_uses_existing_knowledge_domains(self):
        self.assertIn("mathematics",DOMAIN_KEYWORDS)
        self.assertIn("natural-sciences",DOMAIN_KEYWORDS)
        self.assertIn("history-civilizations",DOMAIN_KEYWORDS)
        self.assertEqual(len(DOMAIN_KEYWORDS),12)

    def test_hindi_classification_detects_mathematics(self):
        result=classify_text("बीजगणित और गणित के समीकरण")
        self.assertEqual(result["domain_id"],"mathematics")
        self.assertFalse(result["needs_human_review"])

    def test_ambiguous_or_unknown_text_goes_to_human_review(self):
        result=classify_text("A general note with no subject evidence")
        self.assertIsNone(result["domain_id"])
        self.assertTrue(result["needs_human_review"])

    def test_competing_domains_are_not_forced_into_one_label(self):
        result=classify_text("History and mathematics research")
        self.assertTrue(result["needs_human_review"])

if __name__=="__main__":
    unittest.main()
