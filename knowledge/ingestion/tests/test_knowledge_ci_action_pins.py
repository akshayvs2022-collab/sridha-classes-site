"""Guard the Knowledge CI action pins and browser-test asset coverage."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = ROOT / ".github" / "workflows" / "knowledge-ci.yml"
EXPECTED_PINS = {
    "actions/checkout": "3d3c42e5aac5ba805825da76410c181273ba90b1",
    "actions/setup-python": "6d4fd22b20465ccc0f7354476588e8df7c9ca0e0",
}
BROWSER_TEST_ASSETS = (
    "assets/test.js",
    "assets/test-runner.js",
    "assets/test-history-ancient-1.js",
)


class KnowledgeCiActionPinTests(unittest.TestCase):
    def test_all_actions_use_the_expected_immutable_release_commits(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        actual = {}
        for line in content.splitlines():
            match = re.match(r"\\s*(?:-\\s*)?uses:\\s*([^\\s#]+)(?:\\s+#\\s*(v[^\\s]+))?\\s*$", line)
            if not match:
                continue
            action_ref, release = match.groups()
            action, separator, revision = action_ref.rpartition("@")
            self.assertTrue(separator, f"Missing action revision: {action_ref}")
            self.assertRegex(revision, r"^[0-9a-f]{40}$", f"{action} must use a full commit SHA")
            self.assertTrue(release, f"{action} must retain a readable release comment")
            actual[action] = revision
        self.assertEqual(actual, EXPECTED_PINS)

    def test_workflow_keeps_read_only_repository_permissions(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        self.assertRegex(content, r"(?m)^permissions:\\n  contents: read\\s*$")

    def test_browser_practice_test_assets_are_checked_for_syntax(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        for asset in BROWSER_TEST_ASSETS:
            with self.subTest(asset=asset):
                self.assertTrue((ROOT / asset).is_file(), f"Missing browser test asset: {asset}")
                self.assertIn(f"node --check {asset}", content)

    def test_ci_does_not_claim_to_run_a_nonexistent_node_test_suite(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        self.assertNotIn("scripts/*.test.cjs", content)
        self.assertNotIn("Run Node regression tests", content)


if __name__ == "__main__":
    unittest.main()
