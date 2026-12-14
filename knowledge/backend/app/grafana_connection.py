"""Read-only Grafana Cloud connection diagnostics.

Uses a Grafana service-account token, never the Loki push token.
Secrets are read from the process environment and are never returned.
"""
from __future__ import annotations

import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


def diagnose_grafana_connection(
    base_url: str | None = None,
    service_account_token: str | None = None,
    timeout_seconds: float = 8.0,
) -> dict:
    """Check Grafana HTTP API auth with GET /api/org; performs no writes."""
    base_url = (base_url if base_url is not None else os.getenv("GRAFANA_URL", "")).strip()
    token = service_account_token if service_account_token is not None else os.getenv("GRAFANA_SERVICE_ACCOUNT_TOKEN", "")

    if not base_url or not token:
        missing = []
        if not base_url:
            missing.append("GRAFANA_URL")
        if not token:
            missing.append("GRAFANA_SERVICE_ACCOUNT_TOKEN")
        return {"status": "not_configured", "missing": missing, "capability": "read_only_diagnostics"}

    parsed = urlparse(base_url)
    if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
        return {"status": "invalid_configuration", "reason": "GRAFANA_URL_must_be_https_without_embedded_credentials"}

    url = base_url.rstrip("/") + "/api/org"
    request = Request(
        url,
        headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/json",
            "User-Agent": "SRIDHA-Grafana-Access-Bridge/1.0",
        },
        method="GET",
    )
    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            if response.status != 200:
                return {"status": "unexpected_response", "http_status": response.status}
            # Do not return organization metadata; only confirm auth worked.
            return {"status": "connected", "http_status": 200, "authentication": "service_account_token", "capability": "read_only_diagnostics"}
    except HTTPError as exc:
        if exc.code == 401:
            status, reason = "authentication_failed", "token_rejected_or_expired"
        elif exc.code == 403:
            status, reason = "permission_denied", "token_valid_but_missing_org_read_permission"
        elif exc.code == 404:
            status, reason = "endpoint_not_found", "check_grafana_base_url"
        else:
            status, reason = "http_error", "grafana_returned_http_error"
        return {"status": status, "http_status": exc.code, "reason": reason}
    except (TimeoutError, URLError):
        return {"status": "unreachable", "reason": "network_or_timeout"}
    except Exception:
        return {"status": "diagnostic_error", "reason": "unexpected_internal_error"}
