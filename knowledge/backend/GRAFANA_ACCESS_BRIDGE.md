# SRIDHA Grafana Access Bridge — M2

## Current integration boundary

The existing GitHub Actions workflow sends operational events and worker snapshots to Grafana Loki using:
- `GRAFANA_LOKI_URL`
- `GRAFANA_LOKI_USER`
- `GRAFANA_LOKI_TOKEN`

Those credentials are for Loki ingestion. They are not Grafana HTTP API credentials.

## Separate read-only API authentication

The backend uses:
- `GRAFANA_URL`: Grafana Cloud stack base URL, e.g. `https://<stack>.grafana.net`
- `GRAFANA_SERVICE_ACCOUNT_TOKEN`: a Grafana service-account token with the minimum `orgs:read` permission for `GET /api/org`.

These values are read only by the trusted FastAPI server. The token is represented as a Pydantic `SecretStr` in settings and is never returned by the endpoint. Do not reuse or rename the Loki push token. Never put the service-account token in browser JavaScript, commit it, or paste it into chat.

## M2 administrator diagnostic endpoint

- Method: `GET`
- Path: `/api/v1/admin/grafana/connection`
- Authentication: Supabase Bearer access token, validated using the existing server-side Supabase Auth user lookup.
- Authorization: only users whose server-side `user_roles.role` is exactly `admin`.
- Behavior: one read-only Grafana `GET /api/org` request; no dashboard, alert, data-source, or Loki changes.

Non-admin staff receive HTTP 403. Missing Grafana settings return a sanitized `not_configured` status. The endpoint does not return tokens, organization metadata, response bodies, or raw exception text.

## Local verification

From repository root:
```powershell
py -m unittest discover -s knowledge/backend/tests -v
```

## Milestones

- M1: read-only Grafana API diagnostic function and unit tests.
- M2: secret-safe server settings and administrator-only diagnostic endpoint.
- M3: allowlisted read-only Grafana APIs (dashboards, alert rules, data sources).
- M4: supported MCP integration, only if an available host connector can be installed and authorized.
- M5: scheduled diagnostics and recovery signals.

A repository bridge does not itself grant ChatGPT a new connector. M4 requires a supported MCP/connector host and explicit authorization.
