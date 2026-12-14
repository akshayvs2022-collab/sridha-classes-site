import unittest
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError, URLError

from knowledge.backend.app.grafana_connection import diagnose_grafana_connection


class GrafanaConnectionTests(unittest.TestCase):
    def test_missing_configuration_is_reported_without_network(self):
        with patch.dict("os.environ", {}, clear=True), patch(
            "knowledge.backend.app.grafana_connection.urlopen"
        ) as open_url:
            result = diagnose_grafana_connection()
        self.assertEqual(result["status"], "not_configured")
        self.assertEqual(set(result["missing"]), {"GRAFANA_URL", "GRAFANA_SERVICE_ACCOUNT_TOKEN"})
        open_url.assert_not_called()

    def test_requires_https_and_rejects_embedded_credentials(self):
        result = diagnose_grafana_connection("http://grafana.example.com", "secret")
        self.assertEqual(result["status"], "invalid_configuration")
        result = diagnose_grafana_connection("https://user:pass@grafana.example.com", "secret")
        self.assertEqual(result["status"], "invalid_configuration")

    def test_success_is_read_only_and_does_not_return_org_data(self):
        response = MagicMock()
        response.status = 200
        response.__enter__.return_value = response
        with patch("knowledge.backend.app.grafana_connection.urlopen", return_value=response) as open_url:
            result = diagnose_grafana_connection("https://example.grafana.net/", "never-return-this")
        self.assertEqual(result["status"], "connected")
        request = open_url.call_args.args[0]
        self.assertEqual(request.full_url, "https://example.grafana.net/api/org")
        self.assertEqual(request.get_method(), "GET")
        self.assertNotIn("never-return-this", str(result))

    def test_401_and_403_are_distinguished(self):
        for code, expected in [(401, "authentication_failed"), (403, "permission_denied")]:
            error = HTTPError("https://example.grafana.net/api/org", code, "denied", {}, None)
            with patch("knowledge.backend.app.grafana_connection.urlopen", side_effect=error):
                result = diagnose_grafana_connection("https://example.grafana.net", "secret")
            self.assertEqual(result["status"], expected)
            self.assertNotIn("secret", str(result))

    def test_network_error_is_sanitized(self):
        with patch("knowledge.backend.app.grafana_connection.urlopen", side_effect=URLError("secret details")):
            result = diagnose_grafana_connection("https://example.grafana.net", "secret")
        self.assertEqual(result, {"status": "unreachable", "reason": "network_or_timeout"})
        self.assertNotIn("secret", str(result))


if __name__ == "__main__":
    unittest.main()
