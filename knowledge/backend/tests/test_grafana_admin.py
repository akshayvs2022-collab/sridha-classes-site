import os
import unittest
from unittest.mock import patch

# Keep route unit tests independent from deployment-only Supabase secrets.
os.environ.setdefault("SUPABASE_URL", "https://example.supabase.co")
os.environ.setdefault("SUPABASE_ANON_KEY", "test-anon-key")
os.environ.setdefault("SUPABASE_SERVICE_ROLE_KEY", "test-service-role-key")

from fastapi import HTTPException
from pydantic import SecretStr

from knowledge.backend.app import grafana_admin
from knowledge.backend.app.config import settings


class GrafanaAdminRouteTests(unittest.TestCase):
    def setUp(self):
        settings.grafana_url = "https://example.grafana.net"
        settings.grafana_service_account_token = SecretStr("do-not-return-this-token")

    def test_non_admin_is_forbidden_on_every_endpoint(self):
        for endpoint in (
            grafana_admin.grafana_connection_status,
            grafana_admin.grafana_dashboards,
            grafana_admin.grafana_alert_rules,
            grafana_admin.grafana_datasources,
        ):
            with self.assertRaises(HTTPException) as caught:
                endpoint({"id": "staff-1", "role": "editor"})
            self.assertEqual(caught.exception.status_code, 403)

    def test_admin_connection_receives_secret_only_server_side(self):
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

    def test_admin_resource_endpoints_use_fixed_allowlist(self):
        for endpoint, resource in (
            (grafana_admin.grafana_dashboards, "dashboards"),
            (grafana_admin.grafana_alert_rules, "alerts"),
            (grafana_admin.grafana_datasources, "datasources"),
        ):
            with patch.object(grafana_admin, "read_grafana_resource", return_value={"status": "ok"}) as reader:
                result = endpoint({"id": "admin-1", "role": "admin"})
            self.assertEqual(result, {"status": "ok"})
            reader.assert_called_once_with(resource, "https://example.grafana.net", "do-not-return-this-token")

    def test_all_routes_are_get_only(self):
        expected = {
            "/api/v1/admin/grafana/connection",
            "/api/v1/admin/grafana/dashboards",
            "/api/v1/admin/grafana/alerts",
            "/api/v1/admin/grafana/datasources",
        }
        actual = {
            route.path for route in grafana_admin.router.routes
            if getattr(route, "methods", None) == {"GET"}
        }
        self.assertTrue(expected.issubset(actual))
        for route in grafana_admin.router.routes:
            if route.path in expected:
                self.assertEqual(route.methods, {"GET"})


if __name__ == "__main__":
    unittest.main()
