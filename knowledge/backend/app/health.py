"""Dependency health checks; never return secrets or raw connection errors."""
from fastapi import APIRouter
from .security import admin_client
router=APIRouter(tags=["health"])

@router.get("/ready")
def ready():
    try:
        admin_client().table("domains").select("id").limit(1).execute()
        return {"status":"ready","database":"connected"}
    except Exception:
        return {"status":"degraded","database":"unavailable"}
