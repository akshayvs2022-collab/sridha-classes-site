# SRIDHA Grafana Access Bridge — M4

## Current integration boundary

GitHub Actions sends operational events and worker snapshots to Grafana Loki using:
- `GRAFANA_LOKI_URL`
- `GRAFANA_LOKI_USER`
- `GRAFANA_LOKI_TOKEN`

Those credentials are for Loki ingestion. They are not Grafana HTTP API credentials.

## Server-side Grafana API authentication

The trusted backend and local MCP process read:
- `GRAFANA_URL`: HTTPS Grafana Cloud stack base URL.
- `GRAFANA_SERVICE_ACCOUNT_TOKEN`: Grafana service-account token.

Never put this token in browser JavaScript, source control, logs, or chat. Do not reuse the Loki push token. Grant the service account only the read permissions needed for inventory.

## Existing administrator-only FastAPI endpoints

All endpoints require a Supabase Bearer access token and a server-side role lookup. Only `user_roles.role = admin` is accepted.

| Method | Path | Operation |
|---|---|---|
| GET | `/api/v1/admin/grafana/connection` | Read-only `GET /api/org` auth check |
| GET | `/api/v1/admin/grafana/dashboards` | Dashboard metadata |
| GET | `/api/v1/admin/grafana/alerts` | Alert-rule metadata |
| GET | `/api/v1/admin/grafana/datasources` | Data-source metadata |

## Local MCP server (M4)

A local stdio MCP server is provided at `app/grafana_mcp_server.py`. It exposes exactly four read-only tools:
- `grafana_connection_status`
- `grafana_list_dashboards`
- `grafana_list_alerts`
- `grafana_list_datasources`

It calls the same bounded allowlisted readers as the FastAPI bridge. There is no arbitrary URL/path argument, no write tool, and no telemetry query tool. Dashboard models, alert expressions/annotations, data-source URLs and secure configuration are excluded by the existing field allowlist. Each resource response is capped at 1 MB and 100 items.

### Run locally

From `knowledge/backend` after installing `requirements.txt`:

```powershell
$env:GRAFANA_URL = "https://YOUR-STACK.grafana.net"
$env:GRAFANA_SERVICE_ACCOUNT_TOKEN = "SET-IN-LOCAL-SECRET-STORE"
python -m app.grafana_mcp_server
```

Configure the MCP client to launch this process using stdio, with its working directory set to `knowledge/backend`. Pass the two environment variables through the MCP client's protected environment/secret facility; do not commit a `.env` file containing real credentials. The command above is a local process configuration example, not a hosted deployment.

## Security boundary and limitations

- stdio is intended for a local MCP host that the user controls; it is not an internet-facing HTTP service.
- The MCP server has no independent user-login layer. Local process access is controlled by the host OS and MCP client configuration.
- ChatGPT does not automatically gain access when this code is committed. A compatible MCP host must be configured and explicitly authorized.
- No Grafana token is included in this repository and no live Grafana API connection is claimed.
- The tools expose inventory metadata only, not logs, metrics, dashboard query data or alert history.

## Verification

From repository root:

```powershell
py -m unittest discover -s knowledge/backend/tests -v
```

The MCP adapter tests mock Grafana HTTP access. A successful CI run verifies code/tests, not the user's live Grafana token or local MCP host setup.

## Milestones

- M1: read-only Grafana API diagnostic function and unit tests.
- M2: secret-safe server settings and administrator-only diagnostic endpoint.
- M3: bounded allowlisted read-only dashboards, alert rules, and data-source metadata endpoints.
- M4: local stdio MCP server and four read-only tools; host connection remains a user-side configuration step.
- M5: scheduled diagnostics and recovery signals.
