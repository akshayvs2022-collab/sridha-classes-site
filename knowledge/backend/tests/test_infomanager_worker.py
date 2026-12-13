import unittest
from knowledge.backend.app.infomanager_worker import TEAMS,stable_hash,norm,DOMAIN_KEYWORDS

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

if __name__=="__main__":
    unittest.main()
