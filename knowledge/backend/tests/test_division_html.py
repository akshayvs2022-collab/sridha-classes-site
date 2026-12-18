import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

class ScriptCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_script = False
        self.external = False
        self.parts = []
        self.scripts = []
    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.in_script = True
            self.external = any(k == "src" for k, _ in attrs)
            self.parts = []
    def handle_data(self, data):
        if self.in_script and not self.external:
            self.parts.append(data)
    def handle_endtag(self, tag):
        if tag == "script" and self.in_script:
            if not self.external and "".join(self.parts).strip():
                self.scripts.append("".join(self.parts))
            self.in_script = False
            self.external = False

class DivisionHtmlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which("node"):
            raise unittest.SkipTest("Node.js is required for inline JavaScript syntax checks")

    def test_division_status_is_announced_to_assistive_technology(self):
        source = (ROOT / "assets" / "divisions.js").read_text(encoding="utf-8")
        self.assertIn('s.setAttribute("role","status")', source)
        self.assertIn('s.setAttribute("aria-live","polite")', source)
        self.assertIn('s.setAttribute("aria-atomic","true")', source)

    def test_inline_scripts_parse(self):
        pages = ["account.html", "admin-divisions.html", "ai-learning.html", "digital-academy.html", "research-centre.html", "learning-community.html", "knowledge-library.html"]
        for page in pages:
            parser = ScriptCollector()
            parser.feed((ROOT / page).read_text(encoding="utf-8"))
            for index, script in enumerate(parser.scripts):
                with self.subTest(page=page, script=index):
                    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as handle:
                        handle.write(script)
                        handle.flush()
                        result = subprocess.run(["node", "--check", handle.name], capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)

if __name__ == "__main__":
    unittest.main()
