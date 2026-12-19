"""Guard the production-adjacent workflows against mutable third-party action tags."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[3]
EXPECTED_PINS = {
    ".github/workflows/knowledge-batch.yml": {
        "actions/checkout": "11d5960a326750d5838078e36cf38b85af677262",
        "actions/setup-python": "a26af69be951a213d495a4c3e4e4022e16d87065",
    },
    ".github/workflows/supabase-migrations.yml": {
        "actions/checkout": "11d5960a326750d5838078e36cf38b85af677262",
    },
}


class WorkflowActionPinTests(unittest.TestCase):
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
