import unittest
from knowledge.backend.app.worker_security import ephemeral_worker_id,redact_text,redact_url

class WorkerSecurityTests(unittest.TestCase):
    def test_worker_ids_are_random_and_do_not_expose_hostnames(self):
        first=ephemeral_worker_id("mobilizer")
        second=ephemeral_worker_id("mobilizer")
        self.assertTrue(first.startswith("mobilizer-"))
        self.assertNotEqual(first,second)
        self.assertNotIn("localhost",first)

    def test_redacts_bearer_tokens_and_secret_assignments(self):
        value=redact_text("Authorization: Bearer abc.def token=private123")
        self.assertNotIn("abc.def",value)
        self.assertNotIn("private123",value)
        self.assertIn("%5BREDACTED%5D",value)

    def test_redacts_sensitive_url_query_parameters(self):
        value=redact_url("https://example.org/feed?api_key=abc&lang=hi")
        self.assertNotIn("abc",value)
        self.assertIn("[REDACTED]",value)
        self.assertIn("lang=hi",value)

if __name__=="__main__":
    unittest.main()
