"""Environment-backed, read-only tool adapters for the SRIDHA Grafana MCP server."""
from __future__ import annotations

import os

from app.grafana_connection import diagnose_grafana_connection
from app.grafana_readonly import read_grafana_resource

_ALLOWED = frozenset({"dashboards", "alerts", "datasources"})


def connection_status() -> dict:
    """Check Grafana service-account authentication without returning secrets."""
    return diagnose_grafana_connection()


def list_resource(resource: str) -> dict:
    """List allowlisted Grafana metadata. No arbitrary URL or path is accepted."""
    if resource not in _ALLOWED:
        return {"status": "invalid_resource"}
    return read_grafana_resource(
        resource=resource,
        base_url=os.getenv("GRAFANA_URL", ""),
        token=os.getenv("GRAFANA_SERVICE_ACCOUNT_TOKEN", ""),
    )


def list_dashboards() -> dict:
    """List up to 100 dashboard metadata records."""
    return list_resource("dashboards")


def list_alerts() -> dict:
    """List up to 100 alert-rule metadata records."""
    return list_resource("alerts")


def list_datasources() -> dict:
    """List up to 100 data-source metadata records, excluding URLs and secrets."""
    return list_resource("datasources")
