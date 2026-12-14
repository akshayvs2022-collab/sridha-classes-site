# SRIDHA Grafana Access Bridge — M1

## Current integration boundary

The existing GitHub Actions workflow sends operational events and worker snapshots to Grafana Loki using:
- `GRAFANA_LOKI_URL`
- `GRAFANA_LOKI_USER`
- `GRAFANA_LOKI_TOKEN`

Those credentials are for Loki ingestion. They are not treated as Grafana HTTP API credentials.

## Separate read-only API authentication

The bridge uses:
- `GRAFANA_URL`: Grafana Cloud stack base URL, e.g. `https://<stack>.grafana.net`
- `GRAFANA_SERVICE_ACCOUNT_TOKEN`: a Grafana service-account token with the minimum `orgs:read` permission needed for the diagnostic request.

Do not reuse or rename the Loki push token. Store the service-account token only in a trusted secret store or server environment. Never place it in browser JavaScript, commit it, or paste it into chat.

## M1 diagnostic

`app/grafana_connection.py` performs one read-only `GET /api/org` request. It returns only a sanitized status:
- `not_configured`
- `invalid_configuration`
- `connected`
- `authentication_failed` (HTTP 401)
- `permission_denied` (HTTP 403)
- `endpoint_not_found` (HTTP 404)
- `unreachable`

It never returns the token, response body, organization name, or raw exception text. No dashboard, alert, data-source, or Loki data is changed or queried in M1.

## Local verification

From repository root:
```powershell
py -m unittest knowledge.backend.tests.test_grafana_connection -v
```

## Next milestones

- M2: server-side secret loading, permission validation, token rotation guidance.
- M3: allowlisted read-only Grafana APIs (dashboards, alert rules, data sources).
- M4: supported MCP integration, if an available host connector can be installed and authorized.
- M5: scheduled diagnostics and recovery signals.

A repository bridge does not itself grant ChatGPT a new connector. M4 requires a supported MCP/connector host and explicit authorization.
