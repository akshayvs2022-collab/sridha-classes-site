import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

from knowledge.backend.app.grafana_readonly import read_grafana_resource


class GrafanaReadonlyTests(unittest.TestCase):
    def test_unknown_resource_is_rejected_without_network(self):
        with patch("knowledge.backend.app.grafana_readonly.urlopen") as open_url:
            result = read_grafana_resource("users", "https://example.grafana.net", "secret")
        self.assertEqual(result["status"], "invalid_resource")
        open_url.assert_not_called()

    def test_dashboard_request_is_get_and_only_allowlisted_fields_return(self):
        payload = [{"uid": "d1", "title": "Ops", "url": "/d/d1", "tags": ["ops"], "data": "sensitive"}]
        response = MagicMock()
        response.status = 200
        response.read.return_value = json.dumps(payload).encode()
        response.__enter__.return_value = response
        with patch("knowledge.backend.app.grafana_readonly.urlopen", return_value=response) as open_url:
            result = read_grafana_resource("dashboards", "https://example.grafana.net", "secret")
        request = open_url.call_args.args[0]
        self.assertEqual(request.get_method(), "GET")
        self.assertIn("/api/search?", request.full_url)
        self.assertEqual(result["items"], [{"uid": "d1", "title": "Ops", "url": "/d/d1", "tags": ["ops"]}])
        self.assertNotIn("sensitive", str(result))
        self.assertNotIn("secret", str(result))

    def test_alerts_and_datasources_use_fixed_paths(self):
        payload = [{"uid": "x", "title": "Example", "secret": "never-return"}]
        for resource, path in [("alerts", "/api/v1/provisioning/alert-rules"), ("datasources", "/api/datasources")]:
            response = MagicMock()
            response.status = 200
            response.read.return_value = json.dumps(payload).encode()
            response.__enter__.return_value = response
            with patch("knowledge.backend.app.grafana_readonly.urlopen", return_value=response) as open_url:
                result = read_grafana_resource(resource, "https://example.grafana.net", "secret")
            self.assertIn(path, open_url.call_args.args[0].full_url)
            self.assertNotIn("never-return", str(result))

    def test_https_required(self):
        self.assertEqual(
            read_grafana_resource("dashboards", "http://example.grafana.net", "secret")["status"],
            "invalid_configuration",
        )

    def test_401_and_403_are_sanitized(self):
        for code, status in [(401, "authentication_failed"), (403, "permission_denied")]:
            error = HTTPError("https://example.grafana.net/api/search", code, "secret", {}, None)
            with patch("knowledge.backend.app.grafana_readonly.urlopen", side_effect=error):
                result = read_grafana_resource("dashboards", "https://example.grafana.net", "secret")
            self.assertEqual(result["status"], status)
            self.assertNotIn("secret", str(result))

    def test_response_size_is_bounded(self):
        response = MagicMock()
        response.status = 200
        response.read.return_value = b"x" * 1_000_001
        response.__enter__.return_value = response
        with patch("knowledge.backend.app.grafana_readonly.urlopen", return_value=response):
            result = read_grafana_resource("dashboards", "https://example.grafana.net", "secret")
        self.assertEqual(result["status"], "invalid_or_oversized_response")


if __name__ == "__main__":
    unittest.main()
