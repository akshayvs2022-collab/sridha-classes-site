"""Allowlisted, bounded, read-only Grafana resource readers."""
from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen


MAX_RESPONSE_BYTES = 1_000_000
TIMEOUT_SECONDS = 8.0

_ENDPOINTS = {
    "dashboards": ("/api/search", {"type": "dash-db", "limit": "100"}),
    "alerts": ("/api/v1/provisioning/alert-rules", {}),
    "datasources": ("/api/datasources", {}),
}

_FIELDS = {
    "dashboards": ("uid", "title", "uri", "url", "type", "tags", "folderUid", "folderTitle"),
    "alerts": ("uid", "title", "ruleGroup", "folderUID", "for", "condition", "labels", "annotations", "updated"),
    "datasources": ("id", "uid", "name", "type", "access", "url", "isDefault", "readOnly"),
}


def _safe_base_url(base_url: str) -> bool:
    parsed = urlparse(base_url)
    return parsed.scheme == "https" and bool(parsed.netloc) and not parsed.username and not parsed.password


def _request_json(base_url: str, token: str, path: str, params: dict | None = None) -> tuple[int, object]:
    url = base_url.rstrip("/") + path
    if params:
        url += "?" + urlencode(params)
    request = Request(
        url,
        headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/json",
            "User-Agent": "SRIDHA-Grafana-Access-Bridge/1.0",
        },
        method="GET",
    )
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        if response.status != 200:
            raise RuntimeError("unexpected_status")
        raw = response.read(MAX_RESPONSE_BYTES + 1)
    if len(raw) > MAX_RESPONSE_BYTES:
        raise ValueError("response_too_large")
    return 200, json.loads(raw.decode("utf-8"))


def read_grafana_resource(resource: str, base_url: str, token: str) -> dict:
    """Return only allowlisted metadata; never expose Grafana response bodies or secrets."""
    if resource not in _ENDPOINTS:
        return {"status": "invalid_resource"}
    if not base_url or not token:
        return {"status": "not_configured"}
    if not _safe_base_url(base_url):
        return {"status": "invalid_configuration", "reason": "GRAFANA_URL_must_be_https_without_embedded_credentials"}

    path, params = _ENDPOINTS[resource]
    try:
        _, payload = _request_json(base_url, token, path, params)
        if not isinstance(payload, list):
            return {"status": "unexpected_response", "resource": resource}
        items = []
        for entry in payload[:100]:
            if not isinstance(entry, dict):
                continue
            safe = {field: entry[field] for field in _FIELDS[resource] if field in entry}
            items.append(safe)
        return {"status": "ok", "resource": resource, "count": len(items), "items": items}
    except HTTPError as exc:
        if exc.code == 401:
            return {"status": "authentication_failed", "http_status": 401}
        if exc.code == 403:
            return {"status": "permission_denied", "http_status": 403}
        if exc.code == 404:
            return {"status": "endpoint_not_found", "http_status": 404}
        return {"status": "http_error", "http_status": exc.code}
    except (TimeoutError, URLError):
        return {"status": "unreachable", "reason": "network_or_timeout"}
    except ValueError:
        return {"status": "invalid_or_oversized_response"}
    except Exception:
        return {"status": "diagnostic_error", "reason": "unexpected_internal_error"}
