import unittest
from unittest.mock import patch

from fastapi import HTTPException
from pydantic import SecretStr

from knowledge.backend.app import grafana_admin
from knowledge.backend.app.config import settings


class GrafanaAdminRouteTests(unittest.TestCase):
    def test_non_admin_is_forbidden(self):
        with self.assertRaises(HTTPException) as caught:
            grafana_admin.grafana_connection_status({"id": "staff-1", "role": "editor"})
        self.assertEqual(caught.exception.status_code, 403)

    def test_admin_receives_sanitized_diagnostic(self):
        settings.grafana_url = "https://example.grafana.net"
        settings.grafana_service_account_token = SecretStr("do-not-return-this-token")
        expected = {
            "status": "connected",
            "http_status": 200,
            "authentication": "service_account_token",
            "capability": "read_only_diagnostics",
        }
        with patch.object(grafana_admin, "diagnose_grafana_connection", return_value=expected) as diagnose:
            result = grafana_admin.grafana_connection_status({"id": "admin-1", "role": "admin"})
        self.assertEqual(result, expected)
        diagnose.assert_called_once_with(
            base_url="https://example.grafana.net",
            service_account_token="do-not-return-this-token",
        )
        self.assertNotIn("do-not-return-this-token", str(result))

    def test_diagnostic_route_is_read_only_get(self):
        route = next(
            item for item in grafana_admin.router.routes
            if getattr(item, "path", None) == "/api/v1/admin/grafana/connection"
        )
        self.assertEqual(route.methods, {"GET"})


if __name__ == "__main__":
    unittest.main()
