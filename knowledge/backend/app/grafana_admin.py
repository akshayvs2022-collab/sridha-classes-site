"""Administrator-only, read-only Grafana connection diagnostics."""
from fastapi import APIRouter, Depends, HTTPException

from .config import settings
from .grafana_connection import diagnose_grafana_connection
from .security import require_staff

router = APIRouter(prefix="/api/v1/admin/grafana", tags=["admin-grafana"])


@router.get("/connection")
def grafana_connection_status(staff=Depends(require_staff)):
    # Keep the diagnostic restricted to the platform administrator role.
    if staff.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Administrator role required")

    return diagnose_grafana_connection(
        base_url=settings.grafana_url,
        service_account_token=settings.grafana_service_account_token.get_secret_value(),
    )
