"""Local stdio MCP server exposing only SRIDHA's read-only Grafana tools.

Run from knowledge/backend with:
    python -m app.grafana_mcp_server

Configure GRAFANA_URL and GRAFANA_SERVICE_ACCOUNT_TOKEN in the local process
environment. Never use the Loki ingestion token here.
"""
from mcp.server.fastmcp import FastMCP

from app.grafana_mcp_tools import (
    connection_status,
    list_alerts,
    list_dashboards,
    list_datasources,
)

mcp = FastMCP("SRIDHA Grafana Read-only Bridge")


@mcp.tool()
def grafana_connection_status() -> dict:
    """Verify Grafana API authentication using a read-only request."""
    return connection_status()


@mcp.tool()
def grafana_list_dashboards() -> dict:
    """List dashboard metadata only; dashboard models and queries are excluded."""
    return list_dashboards()


@mcp.tool()
def grafana_list_alerts() -> dict:
    """List alert-rule metadata only; expressions and annotations are excluded."""
    return list_alerts()


@mcp.tool()
def grafana_list_datasources() -> dict:
    """List data-source metadata only; URLs and secure configuration are excluded."""
    return list_datasources()


if __name__ == "__main__":
    mcp.run(transport="stdio")
