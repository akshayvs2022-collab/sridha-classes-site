"""Tests for the read-only Grafana MCP adapters."""
import os
import unittest
from unittest.mock import patch

from knowledge.backend.app import grafana_mcp_tools as tools


class GrafanaMcpToolsTests(unittest.TestCase):
    @patch("knowledge.backend.app.grafana_mcp_tools.diagnose_grafana_connection")
    def test_connection_status_delegates_without_exposing_env(self, diagnostic):
        diagnostic.return_value = {"status": "connected"}
        self.assertEqual(tools.connection_status(), {"status": "connected"})
        diagnostic.assert_called_once_with()

    @patch.dict(os.environ, {"GRAFANA_URL": "https://example.grafana.net", "GRAFANA_SERVICE_ACCOUNT_TOKEN": "test-token"})
    @patch("app.grafana_mcp_tools.read_grafana_resource")
    def test_resource_uses_server_environment(self, reader):
        reader.return_value = {"status": "ok", "items": []}
        self.assertEqual(tools.list_dashboards()["status"], "ok")
        reader.assert_called_once_with(
            resource="dashboards",
            base_url="https://example.grafana.net",
            token="test-token",
        )

    @patch("app.grafana_mcp_tools.read_grafana_resource")
    def test_unknown_resource_rejected_before_network(self, reader):
        self.assertEqual(tools.list_resource("../../api/admin"), {"status": "invalid_resource"})
        reader.assert_not_called()

    @patch.dict(os.environ, {}, clear=True)
    @patch("app.grafana_mcp_tools.read_grafana_resource")
    def test_datasource_tool_does_not_invent_credentials(self, reader):
        reader.return_value = {"status": "not_configured"}
        self.assertEqual(tools.list_datasources()["status"], "not_configured")
        reader.assert_called_once_with(resource="datasources", base_url="", token="")


if __name__ == "__main__":
    unittest.main()
