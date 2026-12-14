"""Administrator-only, read-only Grafana diagnostics and resource metadata."""
from fastapi import APIRouter, Depends, HTTPException

from .config import settings
from .grafana_connection import diagnose_grafana_connection
from .grafana_readonly import read_grafana_resource
from .security import require_staff

router = APIRouter(prefix="/api/v1/admin/grafana", tags=["admin-grafana"])


def _require_admin(staff):
    if staff.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Administrator role required")


def _credentials():
    return (
        settings.grafana_url,
        settings.grafana_service_account_token.get_secret_value(),
    )


@router.get("/connection")
def grafana_connection_status(staff=Depends(require_staff)):
    _require_admin(staff)
    base_url, token = _credentials()
    return diagnose_grafana_connection(
        base_url=base_url,
        service_account_token=token,
    )


@router.get("/dashboards")
def grafana_dashboards(staff=Depends(require_staff)):
    _require_admin(staff)
    base_url, token = _credentials()
    return read_grafana_resource("dashboards", base_url, token)


@router.get("/alerts")
def grafana_alert_rules(staff=Depends(require_staff)):
    _require_admin(staff)
    base_url, token = _credentials()
    return read_grafana_resource("alerts", base_url, token)


@router.get("/datasources")
def grafana_datasources(staff=Depends(require_staff)):
    _require_admin(staff)
    base_url, token = _credentials()
    return read_grafana_resource("datasources", base_url, token)
