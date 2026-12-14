# SRIDHA Grafana Access Bridge — M3

## Current integration boundary

GitHub Actions sends operational events and worker snapshots to Grafana Loki using:
- `GRAFANA_LOKI_URL`
- `GRAFANA_LOKI_USER`
- `GRAFANA_LOKI_TOKEN`

Those credentials are for Loki ingestion. They are not Grafana HTTP API credentials.

## Server-side Grafana API authentication

The trusted FastAPI backend reads:
- `GRAFANA_URL`: HTTPS Grafana Cloud stack base URL.
- `GRAFANA_SERVICE_ACCOUNT_TOKEN`: Grafana service-account token.

The token is represented as Pydantic `SecretStr`. Never put it in browser JavaScript, source control, logs, or chat. Do not reuse the Loki push token.

Grafana service-account tokens inherit the permissions assigned to their service account. Grant only read access required for the resources enabled below. Grafana permissions can be scoped by RBAC and folder/data-source resources; verify the token's effective permissions in Grafana before expecting every resource to be visible.

## Administrator-only endpoints

All endpoints require a Supabase Bearer access token and a server-side role lookup. Only `user_roles.role = admin` is accepted. Editors and reviewers receive HTTP 403.

| Method | Path | Operation |
|---|---|---|
| GET | `/api/v1/admin/grafana/connection` | Read-only `GET /api/org` auth check |
| GET | `/api/v1/admin/grafana/dashboards` | Read dashboard metadata via `GET /api/search?type=dash-db&limit=100` |
| GET | `/api/v1/admin/grafana/alerts` | Read alert-rule metadata via `GET /api/v1/provisioning/alert-rules` |
| GET | `/api/v1/admin/grafana/datasources` | Read data-source metadata via `GET /api/datasources` |

The resource reader:
- Uses a fixed internal allowlist; callers cannot supply arbitrary Grafana paths.
- Makes GET requests only.
- Caps each response at 1 MB and returns at most 100 items.
- Returns only explicit metadata fields; it omits dashboard model/query payloads, alert expressions, data-source secure configuration and secrets.
- Sanitizes 401, 403, 404, network and unexpected responses.
- Does not create, update, delete, query, or provision Grafana resources.

These are metadata inventory endpoints, not telemetry query endpoints. The legacy Grafana HTTP API paths are used here because they provide the established list operations for these resource types; review Grafana's API migration guidance before changing them to newer API groups.

## Verification

From repository root:
```powershell
py -m unittest discover -s knowledge/backend/tests -v
```

CI runs compile checks and the backend unit-test suite on every relevant push.

## Milestones

- M1: read-only Grafana API diagnostic function and unit tests.
- M2: secret-safe server settings and administrator-only diagnostic endpoint.
- M3: bounded allowlisted read-only dashboards, alert rules, and data-source metadata endpoints.
- M4: supported MCP integration, only if an available host connector can be installed and authorized.
- M5: scheduled diagnostics and recovery signals.

A repository bridge does not itself grant ChatGPT a new Grafana connector. M4 requires a supported MCP/connector host and explicit authorization.
