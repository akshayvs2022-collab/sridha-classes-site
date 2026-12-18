"""Static regression checks for the Tailscale-only local web server.

These tests protect the documented network boundary by checking that both
supported Python launch paths bind to the detected Tailscale IPv4 address.
They do not replace a live Windows/Tailscale integration test.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "start-private.ps1"


class PrivateServerBindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SCRIPT.read_text(encoding="utf-8")

    def test_server_requires_a_tailscale_ipv4_address(self):
        self.assertIn('& $tailscale.Source ip -4', self.source)
        self.assertRegex(
            self.source,
            r"100\\\.(?:6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])",
        )

    def test_py_launcher_binds_to_detected_tailscale_ip(self):
        self.assertIn('"--bind", $ip', self.source)
        self.assertIn('& $python.Source @pythonArgs', self.source)

    def test_python_fallback_binds_to_detected_tailscale_ip(self):
        self.assertIn('& $python.Source -m http.server 8000 --bind $ip', self.source)

    def test_server_never_uses_wildcard_bind(self):
        self.assertNotRegex(self.source, r"--bind\\s+(?:0\\.0\\.0\\.0|\\*)")
        self.assertNotIn('--bind "0.0.0.0"', self.source)

    def test_printed_address_uses_the_detected_tailscale_ip(self):
        self.assertIn('http://$($ip):8000', self.source)


if __name__ == "__main__":
    unittest.main()
