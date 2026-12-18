"""Regression tests for the private site's crawler policy."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PrivateCrawlerPolicyTests(unittest.TestCase):
    def test_robots_disallows_all_crawlers_and_does_not_publish_sitemap(self):
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        directives = [line.strip().lower() for line in robots.splitlines() if line.strip()]

        self.assertIn("user-agent: *", directives)
        self.assertIn("disallow: /", directives)
        self.assertNotIn("allow: /", directives)
        self.assertFalse(any(line.startswith("sitemap:") for line in directives))

    def test_readme_explains_robots_is_not_access_control(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("not access control", readme.lower())
        self.assertIn("tailscale network access is the privacy boundary", readme.lower())


if __name__ == "__main__":
    unittest.main()
