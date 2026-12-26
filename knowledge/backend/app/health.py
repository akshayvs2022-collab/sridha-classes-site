"""Dependency health checks; never return secrets or raw connection errors."""
import logging
import re

from fastapi import APIRouter
from .security import admin_client

logger = logging.getLogger(__name__)
router = APIRouter(tags=["health"])


@router.get("/ready")
def ready():
    try:
        admin_client().table("domains").select("id").limit(1).execute()
        return {"status": "ready", "database": "connected"}
    except Exception as exc:
        # Log only the exception class and a tightly sanitized provider code.
        # Never log exception text, request headers, URLs, or credentials.
        raw_code = getattr(exc, "code", None)
        safe_code = None
        if raw_code is not None:
            candidate = str(raw_code)
            if re.fullmatch(r"[A-Za-z0-9_-]{1,32}", candidate):
                safe_code = candidate
        logger.error(
            "Supabase readiness check failed; exception_type=%s provider_code=%s",
            type(exc).__name__,
            safe_code or "unavailable",
        )
        return {"status": "degraded", "database": "unavailable"}
