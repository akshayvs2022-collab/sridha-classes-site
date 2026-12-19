"""Guard the production-adjacent workflows against mutable third-party action tags."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[3]
EXPECTED_PINS = {
    ".github/workflows/knowledge-batch.yml": {
        "actions/checkout": "3d3c42e5aac5ba805825da76410c181273ba90b1",
        "actions/setup-python": "6d4fd22b20465ccc0f7354476588e8df7c9ca0e0",
    },
    ".github/workflows/supabase-migrations.yml": {
        "actions/checkout": "3d3c42e5aac5ba805825da76410c181273ba90b1",
    },
}


class WorkflowActionPinTests(unittest.TestCase):

    def test_supabase_credentials_are_scoped_to_validation_and_worker_steps(self):
        content = (ROOT / ".github/workflows/knowledge-batch.yml").read_text(encoding="utf-8")
        job_header = content.split("jobs:", 1)[1].split("steps:", 1)[0]
        self.assertNotRegex(job_header, r"secrets\.SUPABASE_(?:URL|ANON_KEY|SERVICE_ROLE_KEY)")

        expected_steps = (
            "Validate required secrets",
            "Process one queued document",
            "Run approved-source metadata mobilization once",
            "Run InfoManager specialist batch in dependency order",
        )
        for step_name in expected_steps:
            pattern = r"(?ms)^      - name: " + re.escape(step_name) + r"\n(?P<body>.*?)(?=^      - |\Z)"
            match = re.search(pattern, content)
            self.assertIsNotNone(match, "Missing workflow step: " + step_name)
            for secret_name in ("SUPABASE_URL", "SUPABASE_ANON_KEY", "SUPABASE_SERVICE_ROLE_KEY"):
                expected = secret_name + ": " + "$" + "{{ secrets." + secret_name + " }}"
                self.assertIn(
                    expected,
                    match.group("body"),
                    secret_name + " must be scoped to " + step_name,
                )

        self.assertEqual(len(re.findall(r"\$\{\{\s*secrets\.SUPABASE_", content)), 12)

    def test_actions_use_verified_immutable_release_commits(self):
        for relative_path, expected in EXPECTED_PINS.items():
            with self.subTest(workflow=relative_path):
                content = (ROOT / relative_path).read_text(encoding="utf-8")
                actual = {}
                for line in content.splitlines():
                    match = re.match(r"\s*(?:-\s*)?uses:\s*([^\s#]+)(?:\s+#\s*(v[^\s]+))?\s*$", line)
                    if not match:
                        continue
                    action_ref, release = match.groups()
                    action, separator, revision = action_ref.rpartition("@")
                    self.assertTrue(separator, f"Missing action revision: {action_ref}")
                    self.assertRegex(
                        revision,
                        r"^[0-9a-f]{40}$",
                        f"{action} must use a full immutable commit SHA",
                    )
                    self.assertTrue(release, f"{action} must retain a readable release comment")
                    actual[action] = revision
                self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
